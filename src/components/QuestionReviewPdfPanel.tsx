import { useEffect, useRef, useState } from "react";
import { ChevronDown, FileText } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { toast } from "sonner";
import {
  addPdf,
  deletePdf,
  legacyPdf,
  library,
  normalizeSearch,
  pageMatches,
  parsePages,
  pdfFile,
  resolveLink,
  restoreMap,
  saveFile,
  saveLinks,
  sourceKey,
  unlink,
  type Library,
  type SourceKind,
  type SourceQuestion,
} from "@/lib/review-sources";
import type { openPdfDocument } from "@/lib/pdf-reader";

type Props = {
  question: SourceQuestion | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
};
const kinds = { prova: "Prova", gabarito: "Gabarito" };
const failure = (err: unknown) =>
  err instanceof Error ? err.message : "Não foi possível abrir a biblioteca local.";
export function QuestionReviewPdfPanel({ question, open, onOpenChange }: Props) {
  return (
    <section
      aria-label="Biblioteca de provas e gabaritos"
      className="min-w-0 rounded-xl border bg-card"
    >
      <button
        type="button"
        aria-expanded={open}
        onClick={() => onOpenChange(!open)}
        className="flex w-full items-center gap-2 p-3 text-left"
      >
        <FileText className="size-5 shrink-0 text-primary" />
        <span className="flex-1 text-sm font-semibold">Prova e gabarito</span>
        <ChevronDown className={"size-4 " + (open ? "rotate-180" : "")} />
      </button>
      {open &&
        (question ? (
          <Sources key={sourceKey(question, "prova")} q={question} />
        ) : (
          <p className="p-3 text-sm">Selecione uma questão na fila.</p>
        ))}
    </section>
  );
}
type Pdf = Awaited<ReturnType<typeof openPdfDocument>>;
function Sources({ q }: { q: SourceQuestion }) {
  const [data, setData] = useState<Library>({ docs: [], links: [] });
  const [legacy, setLegacy] = useState<Awaited<ReturnType<typeof legacyPdf>>>(null);
  const [kind, setKind] = useState<SourceKind>("prova");
  const [id, setId] = useState("");
  const [range, setRange] = useState("");
  const [printed, setPrinted] = useState("");
  const [shared, setShared] = useState(false);
  const [cursor, setCursor] = useState(1);
  const [pdf, setPdf] = useState<Pdf | null>(null);
  const [preview, setPreview] = useState("");
  const [term, setTerm] = useState(() =>
    normalizeSearch((q.enunciado ?? "").replace(/<[^>]*>/g, " "))
      .split(" ")
      .slice(0, 8)
      .join(" "),
  );
  const [matches, setMatches] = useState<number[]>([]);
  const [progress, setProgress] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const searchId = useRef(0);
  const index = useRef(new Map<number, string>());
  const doc = data.docs.find((d) => d.hash === id);
  const link = resolveLink(data, q, kind);
  const group = !!link && link.key !== sourceKey(q, kind);
  const direct = !!link && !group;
  function select(d: Library, k: SourceKind, hash?: string, page?: number) {
    ++searchId.current;
    setMatches([]);
    setProgress("");
    setError("");
    const l = resolveLink(d, q, k);
    const same = l && (!hash || hash === l.hash) ? l : undefined;
    setKind(k);
    setId(hash ?? same?.hash ?? "");
    setShared(false);
    setRange(page ? String(page) : (same?.pages.join(", ") ?? ""));
    setPrinted(same?.printed ?? "");
    setCursor(page ?? same?.pages[0] ?? 1);
  }
  function reload(k: SourceKind, hash?: string, page?: number) {
    return library().then((d) => {
      setData(d);
      select(d, k, hash, page);
    });
  }
  useEffect(() => {
    let alive = true;
    const search = searchId;
    function refresh(event: Event) {
      if ((event as CustomEvent<string[]>).detail?.includes(q.id))
        void reload("prova").catch((e) => setError(failure(e)));
    }
    window.addEventListener("review-source-links", refresh);
    Promise.all([library(), legacyPdf(q.id)])
      .then(([d, l]) => {
        if (!alive) return;
        setLegacy(l);
        setData(d);
        select(d, "prova");
      })
      .catch((e) => {
        if (alive) setError(failure(e));
      });
    return () => {
      alive = false;
      window.removeEventListener("review-source-links", refresh);
      ++search.current;
    };
    // Identity changes remount Sources, so a late lookup cannot select another item.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [q.id]);
  useEffect(() => {
    let active = true;
    let opened: Pdf | undefined;
    index.current.clear();
    setPdf(null);
    setPreview("");
    if (id)
      void (async () => {
        const { openPdfDocument } = await import("@/lib/pdf-reader");
        opened = await openPdfDocument(await pdfFile(id));
        if (active) setPdf(opened);
        else await opened.destroy();
      })().catch((e) => {
        if (active) setError(failure(e));
      });
    return () => {
      active = false;
      if (opened) void opened.destroy();
    };
  }, [id]);
  useEffect(() => {
    let active = true;
    setPreview("");
    if (pdf)
      void import("@/lib/pdf-reader")
        .then((r) =>
          r.renderOpenPdf(pdf, [cursor], { maxPageWidth: 1600, scale: 2.5, imageQuality: 0.95 }),
        )
        .then((result) => {
          if (active) setPreview(result.imageDataUrl);
        })
        .catch((e) => {
          if (active) setError(failure(e));
        });
    return () => {
      active = false;
    };
  }, [pdf, cursor]);
  async function search() {
    if (!pdf || !normalizeSearch(term)) return;
    const token = ++searchId.current;
    setMatches([]);
    setError("");
    const pages: number[] = [];
    try {
      for (let n = 1; n <= pdf.numPages; n++) {
        if (token !== searchId.current) return;
        if (n === 1 || n % 10 === 0) setProgress("Buscando " + n + " / " + pdf.numPages);
        let text = index.current.get(n);
        if (text === undefined) {
          const page = await pdf.getPage(n);
          const content = await page.getTextContent();
          if (token !== searchId.current) return;
          text = content.items.map((i) => ("str" in i ? i.str : "")).join(" ");
          index.current.set(n, text);
        }
        if (pageMatches(text, term)) pages.push(n);
      }
      if (token !== searchId.current) return;
      setMatches(pages);
      if (pages.length === 1) setCursor(pages[0]);
      if (!pages.length)
        setError("Trecho não localizado. Tente menos palavras ou confira o PDF visualmente.");
    } catch (e) {
      if (token === searchId.current) setError(failure(e));
    } finally {
      if (token === searchId.current) setProgress("");
    }
  }
  async function perform(fn: () => Promise<void>) {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      await fn();
    } catch (e) {
      setError(failure(e));
    } finally {
      setBusy(false);
    }
  }
  const setPage = (n: number) => {
    if (doc && Number.isInteger(n) && n > 0 && n <= doc.count) setCursor(n);
  };
  const linkedName = data.docs.find((d) => d.hash === link?.hash)?.name;
  return (
    <fieldset disabled={busy} className="min-w-0 space-y-3 border-t p-3 text-sm">
      <div className="flex gap-2">
        {(["prova", "gabarito"] as const).map((k) => (
          <Button
            type="button"
            size="sm"
            key={k}
            variant={k === kind ? "default" : "outline"}
            aria-pressed={k === kind}
            onClick={() => select(data, k)}
          >
            {kinds[k]}
            {resolveLink(data, q, k) ? " ✓" : ""}
          </Button>
        ))}
      </div>
      <p className="break-words text-xs text-muted-foreground">
        {[q.prova, q.ano, q.instituicao, q.modalidade, q.caderno, q.numero && "Item " + q.numero]
          .filter(Boolean)
          .join(" · ")}
      </p>
      {link && (
        <div className="rounded-md bg-muted p-2 text-xs">
          <p className="break-all">
            {group ? "Referência compartilhada" : "Vínculo individual"} · {linkedName} · PDF{" "}
            {link.pages.join(", ")}
            {link.printed && " · Impresso " + link.printed}
          </p>
          <div className="flex flex-wrap gap-1">
            {link.pages.map((n) => (
              <button
                key={n}
                type="button"
                className="rounded border bg-card px-2 py-1"
                onClick={() => {
                  if (id !== link.hash) select(data, kind);
                  setCursor(n);
                }}
              >
                p. {n}
              </button>
            ))}
          </div>
          <button
            type="button"
            className="mt-1 underline"
            onClick={() =>
              void perform(async () => {
                if (
                  !window.confirm(
                    group ? "Desvincular estas páginas de todo o grupo?" : "Desvincular este item?",
                  )
                )
                  return;
                await unlink(link.key);
                await reload(kind);
              })
            }
          >
            Desvincular {group ? "grupo" : "item"}
          </button>
        </div>
      )}
      <label className="block">
        Arquivo da biblioteca
        <select
          className="mt-1 block w-full min-w-0 rounded border bg-background p-2 text-xs"
          value={id}
          onChange={(e) => select(data, kind, e.target.value)}
        >
          <option value="">Selecione um PDF</option>
          {data.docs.map((d) => (
            <option value={d.hash} key={d.hash}>
              {d.name} · {d.count} p. · {d.hash.slice(0, 8)}
            </option>
          ))}
        </select>
      </label>
      <label className="block cursor-pointer rounded-md border border-dashed p-2 text-center text-xs hover:bg-muted">
        Adicionar PDFs
        <input
          className="sr-only"
          type="file"
          accept=".pdf,application/pdf"
          multiple
          onChange={(e) => {
            const files = Array.from(e.target.files ?? []);
            e.target.value = "";
            if (files.length)
              void perform(async () => {
                let first = "";
                try {
                  for (const file of files) {
                    const d = await addPdf(file);
                    first ||= d.hash;
                  }
                } finally {
                  await reload(kind, first || id);
                }
              });
          }}
        />
      </label>
      {busy && <p role="status">Atualizando biblioteca…</p>}
      {error && (
        <p role="alert" className="break-words text-xs text-destructive">
          {error}
        </p>
      )}
      {legacy && kind === "prova" && !link && (
        <button
          className="break-all text-left text-xs underline"
          type="button"
          onClick={() =>
            void perform(async () => {
              const d = await addPdf(legacy.file);
              await reload(kind, d.hash, legacy.page <= d.count ? legacy.page : 1);
            })
          }
        >
          Recuperar PDF anterior · {legacy.file.name} · p. {legacy.page}
        </button>
      )}
      {doc && (
        <>
          <div className="flex items-center gap-1">
            <Input
              type="search"
              aria-label="Trecho no PDF"
              placeholder="Trecho no PDF"
              value={term}
              onChange={(e) => {
                setTerm(e.target.value);
                setMatches([]);
                ++searchId.current;
                setProgress("");
              }}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  void search();
                }
              }}
            />
            <Button
              type="button"
              size="sm"
              variant="outline"
              disabled={!pdf || !normalizeSearch(term)}
              onClick={() => {
                if (progress) {
                  ++searchId.current;
                  setProgress("");
                } else void search();
              }}
            >
              {progress ? "Parar" : "Localizar"}
            </Button>
          </div>
          {progress && (
            <p role="status" className="text-xs">
              {progress}
            </p>
          )}
          {matches.length > 0 && (
            <div className="flex max-h-24 flex-wrap gap-1 overflow-auto">
              <p className="w-full text-xs">
                Páginas sugeridas. Confira a edição antes de vincular.
              </p>
              {matches.map((n) => (
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  key={n}
                  onClick={() => setPage(n)}
                >
                  {n}
                </Button>
              ))}
            </div>
          )}
          <div className="flex items-center gap-2">
            <Button
              type="button"
              size="sm"
              variant="outline"
              aria-label="Página anterior"
              disabled={cursor <= 1}
              onClick={() => setPage(cursor - 1)}
            >
              −
            </Button>
            <Input
              aria-label="Página em exibição"
              className="w-20"
              type="number"
              min={1}
              max={doc.count}
              value={cursor}
              onChange={(e) => setPage(Number(e.target.value))}
            />
            <span className="text-xs">/ {doc.count}</span>
            <Button
              type="button"
              size="sm"
              variant="outline"
              aria-label="Próxima página"
              disabled={cursor >= doc.count}
              onClick={() => setPage(cursor + 1)}
            >
              +
            </Button>
          </div>
          {preview ? (
            <button
              className="block w-full cursor-zoom-in"
              type="button"
              title="Ampliar página"
              onClick={(e) =>
                e.currentTarget.nextElementSibling instanceof HTMLDialogElement &&
                e.currentTarget.nextElementSibling.showModal()
              }
            >
              <img
                src={preview}
                alt={"Página " + cursor + " de " + doc.name}
                className="w-full border"
              />
            </button>
          ) : (
            <p className="text-xs">Preparando página…</p>
          )}
          <dialog className="m-auto max-h-[94vh] max-w-[96vw] overflow-auto rounded-md bg-card text-foreground backdrop:bg-black/60">
            <form method="dialog" className="sticky top-0 bg-card p-2">
              <Button size="sm">Fechar ampliação</Button>
            </form>
            {preview && (
              <img className="max-w-none" src={preview} alt={"Ampliação da página " + cursor} />
            )}
          </dialog>
          <div className="flex flex-wrap gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setRange(String(cursor))}
            >
              Usar página {cursor}
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setRange((r) => (r ? r + ", " + cursor : String(cursor)))}
            >
              Acrescentar
            </Button>
          </div>
          <label className="block text-xs">
            Páginas físicas do PDF
            <Input
              value={range}
              onChange={(e) => setRange(e.target.value)}
              placeholder="Ex. 14-15, 18"
            />
          </label>
          <label className="block text-xs">
            Página impressa (opcional)
            <Input maxLength={100} value={printed} onChange={(e) => setPrinted(e.target.value)} />
          </label>
          {q.grupo_id?.trim() && !direct && (
            <label className="block text-xs">
              <input
                type="checkbox"
                checked={shared}
                onChange={(e) => setShared(e.target.checked)}
              />{" "}
              Usar para o grupo desta edição e caderno
            </label>
          )}
          <Button
            type="button"
            size="sm"
            disabled={!range.trim() || !preview}
            onClick={() =>
              void perform(async () => {
                const pages = parsePages(range, doc.count);
                const key = sourceKey(q, kind, shared);
                if (
                  data.links.some((l) => l.key === key) &&
                  !window.confirm(
                    "Substituir o vínculo " + (shared ? "do grupo" : "deste item") + "?",
                  )
                )
                  return;
                await saveLinks([{ hash: id, pages, printed: printed.trim(), key, kind }], true);
                await reload(kind);
                toast.success("Vínculo salvo neste navegador.");
              })
            }
          >
            Vincular {kind} {shared ? "ao grupo" : "ao item"}
          </Button>
        </>
      )}
      <details className="text-xs text-muted-foreground">
        <summary className="cursor-pointer">
          Gerenciar biblioteca local ({data.docs.length})
        </summary>
        <p className="my-2">
          Os PDFs ficam neste navegador. Para mudar de computador, adicione os mesmos arquivos e
          importe o mapa de vínculos.
        </p>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            className="underline"
            onClick={() =>
              saveFile(
                "vinculos.json",
                new Blob([JSON.stringify({ versao: 1, ...data }, null, 2)], {
                  type: "application/json",
                }),
              )
            }
          >
            Exportar mapa
          </button>
          <label className="cursor-pointer underline">
            Importar mapa
            <input
              className="sr-only"
              type="file"
              accept=".json"
              onChange={(e) => {
                const f = e.target.files?.[0];
                e.target.value = "";
                if (f)
                  void perform(async () => {
                    await restoreMap(await f.text());
                    await reload(kind);
                    toast.success("Mapa importado.");
                  });
              }}
            />
          </label>
          {doc && (
            <button
              type="button"
              className="text-destructive underline"
              onClick={() =>
                void perform(async () => {
                  const n = data.links.filter((l) => l.hash === doc.hash).length;
                  if (
                    window.confirm(
                      "Remover " + doc.name + " e seus " + n + " vínculo(s) deste navegador?",
                    )
                  ) {
                    await deletePdf(doc.hash);
                    await reload(kind);
                  }
                })
              }
            >
              Remover PDF selecionado
            </button>
          )}
        </div>
      </details>
    </fieldset>
  );
}
