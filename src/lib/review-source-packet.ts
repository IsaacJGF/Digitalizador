import { template, type Batch, type Identity } from "./review-batch";
import {
  library,
  resolveLink,
  pdfFile,
  saveFile,
  sourceKey,
  normalizeSearch,
  type Library,
  type Link,
  type SourceKind,
} from "./review-sources";

export type ExportBatch = Batch & { estado: "exportado" };
function documentFor(data: Library, q: Identity, kind: SourceKind) {
  const link = resolveLink(data, q, kind);
  if (!link) return null;
  const doc = data.docs.find((d) => d.hash === link.hash);
  if (!doc) throw Error("O PDF vinculado não está disponível.");
  return {
    nome: doc.name,
    sha256: doc.hash,
    paginas: link.pages,
    impressa: link.printed || null,
    compartilhado: link.key !== sourceKey(q, kind),
    arquivos: link.pages.map((n) => "paginas/" + doc.hash + "/" + n + ".jpg"),
  };
}
export function packet(batch: ExportBatch, data: Library) {
  const modelo = template(batch);
  const fontes = batch.itens.map(({ questao: q }, i) => {
    const prova = documentFor(data, q, "prova");
    const gabarito = documentFor(data, q, "gabarito");
    const f = modelo.itens[i].fonte;
    if (prova) {
      f.pdf = prova.nome + " [" + prova.sha256 + "]";
      f.paginas = prova.paginas;
    }
    return { id: q.id, grupo_id: q.grupo_id, prova, gabarito };
  });
  return {
    ...batch,
    modelo,
    fontes,
    orientacao:
      "Confira a edição e o conteúdo de cada página. Preencha gabarito apenas após verificar a fonte oficial. As imagens são das páginas originais e não comprovam a prévia do aplicativo.",
  };
}
export function uniquePages(sources: ReturnType<typeof packet>["fontes"]) {
  const unique = new Map<string, Map<number, string>>();
  for (const item of sources)
    for (const doc of [item.prova, item.gabarito]) {
      if (!doc) continue;
      const pages = unique.get(doc.sha256) ?? new Map<number, string>();
      doc.paginas.forEach((page, i) => pages.set(page, doc.arquivos[i]));
      unique.set(doc.sha256, pages);
    }
  return unique;
}
export async function downloadPacket(batch: ExportBatch, progress: (s: string) => void) {
  const result = packet(batch, await library());
  const missing = result.fontes.filter((i) => !i.prova).length;
  if (missing)
    throw Error(
      "Falta vincular a prova de " +
        missing +
        " item(ns). Confira os vínculos ou baixe o JSON sem as páginas.",
    );
  const unique = uniquePages(result.fontes);
  const total = [...unique.values()].reduce((n, m) => n + m.size, 0);
  if (
    !window.confirm(
      "Incluir " +
        total +
        " página(s) inteira(s) no ZIP? Elas podem conter outros itens da mesma prova. Nenhum arquivo será enviado automaticamente.",
    )
  )
    return;
  const [{ default: Zip }, { openPdfDocument, renderOpenPdf }] = await Promise.all([
    import("jszip"),
    import("./pdf-reader"),
  ]);
  const zip = new Zip();
  let n = 0;
  for (const [hash, pages] of unique) {
    const pdf = await openPdfDocument(await pdfFile(hash));
    try {
      for (const [page, path] of pages) {
        progress("Preparando página " + ++n + " de " + total);
        const rendered = await renderOpenPdf(pdf, [page], {
          scale: 3,
          maxPageWidth: 2000,
          imageQuality: 0.96,
        });
        zip.file(path, rendered.imageDataUrl.split(",")[1], { base64: true });
      }
    } finally {
      await pdf.destroy();
    }
  }
  zip.file("auditoria.json", JSON.stringify(result, null, 2));
  zip.file("modelo.json", JSON.stringify(result.modelo, null, 2));
  progress("Montando ZIP…");
  saveFile(
    "fontes-" + batch.lote + ".zip",
    await zip.generateAsync({ type: "blob", streamFiles: true }),
  );
}
export function anchor(text: unknown) {
  if (typeof text !== "string") return "";
  const words = normalizeSearch(text.replace(/<[^>]*>|\[\[img:\d+\]\]|&\w+;/g, " ")).split(" ");
  const phrase = words.slice(0, 12).join(" ");
  return words.length >= 5 && phrase.length >= 26 ? phrase : "";
}
export type Candidate = { item: Identity; link: Link; phrase: string };
export function recordMatches(
  pending: { phrase: string; hits: number[] }[],
  text: string,
  page: number,
) {
  const padded = " " + text + " ";
  for (const c of pending)
    if (c.hits.length < 2 && padded.includes(" " + c.phrase + " ")) c.hits.push(page);
}
export async function candidates(batch: ExportBatch, hash: string, progress: (s: string) => void) {
  const data = await library();
  const pending = batch.itens
    .filter(({ questao }) => !resolveLink(data, questao, "prova"))
    .map(({ questao }) => ({
      item: questao,
      phrase: anchor(questao.enunciado),
      hits: [] as number[],
    }))
    .filter((i) => i.phrase);
  if (!pending.length) return [];
  const { openPdfDocument } = await import("./pdf-reader");
  const pdf = await openPdfDocument(await pdfFile(hash));
  try {
    for (let n = 1; n <= pdf.numPages; n++) {
      if (n === 1 || n % 10 === 0)
        progress("Localizando itens · página " + n + " de " + pdf.numPages);
      const page = await pdf.getPage(n);
      try {
        const text = normalizeSearch(
          (await page.getTextContent()).items.map((i) => ("str" in i ? i.str : "")).join(" "),
        );
        recordMatches(pending, text, n);
      } finally {
        page.cleanup();
      }
    }
  } finally {
    await pdf.destroy();
  }
  return pending
    .filter((c) => c.hits.length === 1)
    .map((c) => ({
      item: c.item,
      phrase: c.phrase,
      link: {
        hash,
        kind: "prova" as const,
        key: sourceKey(c.item, "prova"),
        pages: c.hits,
        printed: "",
      },
    }));
}
