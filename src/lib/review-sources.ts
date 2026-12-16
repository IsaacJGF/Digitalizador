import { z } from "zod";
import type { Identity } from "./review-batch";

export type SourceQuestion = Identity & { tipo?: string; enunciado?: string };
export type SourceKind = "prova" | "gabarito";
export type SourceDoc = { hash: string; name: string; count: number; size: number };
const hash = z.string().regex(/^[0-9a-f]{64}$/);
const linkSchema = z.strictObject({
  hash,
  pages: z.array(z.int().positive()).min(1).max(50),
  printed: z.string().max(100),
  key: z.string().min(1).max(3000),
  kind: z.enum(["prova", "gabarito"]),
});
export type Link = z.infer<typeof linkSchema>;
export type Library = { docs: SourceDoc[]; links: Link[] };

export function parsePages(text: string, count: number) {
  const result = new Set<number>();
  for (const segment of text.split(",")) {
    const m = /^\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*$/.exec(segment);
    if (!m) throw Error("Informe páginas como 4, 6-8.");
    const first = Number(m[1]),
      last = Number(m[2] ?? m[1]);
    if (first < 1 || last < first || last > count || last - first >= 50)
      throw Error("Intervalo inválido. Confira as páginas físicas do arquivo.");
    for (let page = first; page <= last; page++) result.add(page);
    if (result.size > 50) throw Error("Use no máximo 50 páginas por vínculo.");
  }
  return [...result].sort((a, b) => a - b);
}

export function sourceKey(q: Identity, kind: SourceKind, shared = false) {
  if (shared && !q.grupo_id?.trim()) throw Error("O item não tem referência compartilhada.");
  return JSON.stringify([
    kind,
    q.instituicao,
    q.prova,
    q.ano,
    q.modalidade,
    q.caderno,
    q.grupo_id,
    ...(shared ? ["grupo"] : ["item", q.id, q.numero]),
  ]);
}
export function resolveLink(library: Library, q: Identity, kind: SourceKind) {
  const direct = library.links.find((l) => l.key === sourceKey(q, kind));
  return (
    direct ??
    (q.grupo_id?.trim() ? library.links.find((l) => l.key === sourceKey(q, kind, true)) : undefined)
  );
}
export function normalizeSearch(s: string) {
  return s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}
export function pageMatches(text: string, term: string) {
  const query = normalizeSearch(term);
  return !!query && (" " + normalizeSearch(text) + " ").includes(" " + query + " ");
}
const database = "digitalizador-review-pdf";
const oldPages = "digitalizador.review-pdf-pages";
const stores = ["documents", "links", "blobs", "files"];
async function transaction<T>(mode: IDBTransactionMode, work: (tx: IDBTransaction) => Promise<T>) {
  const db = await new Promise<IDBDatabase>((resolve, reject) => {
    const r = indexedDB.open(database, 2);
    r.onupgradeneeded = () => {
      for (const name of stores)
        if (!r.result.objectStoreNames.contains(name)) r.result.createObjectStore(name);
    };
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
    r.onblocked = () => reject(Error("Feche outras abas do Digitalizador e recarregue a revisão."));
  });
  try {
    const tx = db.transaction(stores, mode);
    const done = new Promise<void>((resolve, reject) => {
      tx.oncomplete = () => resolve();
      tx.onabort = () => reject(tx.error ?? Error("Operação local cancelada."));
    });
    try {
      const value = await work(tx);
      await done;
      return value;
    } catch (error) {
      try {
        tx.abort();
      } catch {
        /* already closed */
      }
      await done.catch(() => {});
      throw error;
    }
  } finally {
    db.close();
  }
}
function read<T>(r: IDBRequest<T>) {
  return new Promise<T>((resolve, reject) => {
    r.onsuccess = () => resolve(r.result);
    r.onerror = () => reject(r.error);
  });
}
export function library() {
  return transaction("readonly", async (tx) => ({
    docs: await read<SourceDoc[]>(tx.objectStore("documents").getAll()),
    links: await read<Link[]>(tx.objectStore("links").getAll()),
  }));
}
export async function pdfFile(id: string): Promise<File> {
  const file = await transaction("readonly", (tx) =>
    read<File | undefined>(tx.objectStore("blobs").get(id)),
  );
  if (!file) throw Error("Arquivo ausente. Importe novamente o PDF original.");
  return file;
}
export async function addPdf(file: File) {
  const bytes = await file.arrayBuffer();
  if (!new TextDecoder().decode(bytes.slice(0, 1024)).includes("%PDF-"))
    throw Error("Selecione um PDF válido.");
  const id = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");
  const existing = (await library()).docs.find((d) => d.hash === id);
  if (existing) return existing;
  const { readPdfDocumentSummary } = await import("./pdf-reader");
  const { pageCount } = await readPdfDocumentSummary(file, { maxPages: Number.MAX_SAFE_INTEGER });
  const doc = { hash: id, name: file.name, count: pageCount, size: file.size };
  await transaction("readwrite", async (tx) => {
    tx.objectStore("documents").put(doc, id);
    tx.objectStore("blobs").put(file, id);
  });
  return doc;
}
export function deletePdf(id: string) {
  return transaction("readwrite", async (tx) => {
    const store = tx.objectStore("links");
    const links = await read<Link[]>(store.getAll());
    for (const l of links) if (l.hash === id) store.delete(l.key);
    tx.objectStore("documents").delete(id);
    tx.objectStore("blobs").delete(id);
  });
}
export function unlink(key: string) {
  return transaction("readwrite", async (tx) => {
    tx.objectStore("links").delete(key);
  });
}
export function saveLinks(input: Link[], replace = false) {
  return transaction("readwrite", async (tx) => {
    const docs = await read<SourceDoc[]>(tx.objectStore("documents").getAll());
    const store = tx.objectStore("links");
    const existing = new Map((await read<Link[]>(store.getAll())).map((l) => [l.key, l]));
    for (const l of input) {
      linkSchema.parse(l);
      const doc = docs.find((d) => d.hash === l.hash);
      if (!doc)
        throw Error("Importe primeiro os mesmos PDFs do mapa. Nenhum vínculo foi alterado.");
      if (l.pages.some((n) => n > doc.count) || !l.key.startsWith('["' + l.kind + '",'))
        throw Error("Vínculo incompatível com o arquivo.");
      if (!replace && existing.has(l.key)) {
        const old = existing.get(l.key)!;
        if (old.hash !== l.hash || old.printed !== l.printed || old.pages.join() !== l.pages.join())
          throw Error("Conflito com vínculo já salvo. Confira antes de importar.");
      }
      existing.set(l.key, l);
      store.put(l, l.key);
    }
  });
}
export async function restoreMap(text: string) {
  const map = z
    .object({ versao: z.literal(1), links: z.array(linkSchema) })
    .parse(JSON.parse(text));
  await saveLinks(map.links);
}
export async function legacyPdf(id: string) {
  const old = await transaction("readonly", (tx) =>
    read<{ name: string; blob: Blob } | undefined>(tx.objectStore("files").get("original")),
  );
  if (!old?.blob) return null;
  let page = 0;
  try {
    page = Number(JSON.parse(localStorage.getItem(oldPages) ?? "{}")?.[id]);
  } catch {
    /* legacy map unavailable */
  }
  return {
    file: new File([old.blob], old.name, { type: "application/pdf" }),
    page: Number.isInteger(page) && page > 0 ? page : 1,
  };
}

export function saveFile(name: string, blob: Blob) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}
