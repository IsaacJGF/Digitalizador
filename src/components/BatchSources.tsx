import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { library, saveLinks, pdfFile, type Library } from "@/lib/review-sources";
import {
  candidates,
  downloadPacket,
  packet,
  type Candidate,
  type ExportBatch,
} from "@/lib/review-source-packet";

export function BatchSources({ batch, lock }: { batch: ExportBatch; lock: (v: boolean) => void }) {
  const [data, setData] = useState<Library>({ docs: [], links: [] });
  const [id, setId] = useState("");
  const [suggested, setSuggested] = useState<Candidate[]>([]);
  const [accepted, setAccepted] = useState<string[]>([]);
  const [image, setImage] = useState("");
  const [message, setMessage] = useState("");
  useEffect(() => {
    let active = true;
    library()
      .then((d) => {
        if (active) setData(d);
      })
      .catch(() => {
        if (active) setMessage("Biblioteca local indisponível. O JSON continua disponível.");
      });
    return () => {
      active = false;
    };
  }, [batch.lote]);
  async function task(job: () => Promise<void>) {
    lock(true);
    setMessage("");
    try {
      await job();
    } catch (e) {
      setMessage(e instanceof Error ? e.message : "Falha ao consultar PDFs.");
    } finally {
      lock(false);
    }
  }
  const sources = packet(batch, data).fontes;
  return (
    <section className="space-y-2 rounded-lg border p-3 text-sm" aria-label="Fontes do lote">
      <p className="font-medium">
        Fontes locais · {sources.filter((i) => i.prova).length}/{sources.length} com prova ·{" "}
        {sources.filter((i) => i.gabarito).length}/{sources.length} com gabarito
      </p>
      <p className="text-xs text-muted-foreground">
        O ZIP contém os JSONs e uma imagem por página vinculada. PDFs e imagens permanecem locais
        até você compartilhar o arquivo.
      </p>
      <Button
        type="button"
        size="sm"
        disabled={sources.some((i) => !i.prova)}
        onClick={() =>
          void task(async () => {
            await downloadPacket(batch, setMessage);
            setMessage("");
          })
        }
      >
        Baixar lote com páginas
      </Button>
      <details>
        <summary className="cursor-pointer">Conferir vínculos e sugerir páginas</summary>
        {sources.map((s, i) => (
          <p key={s.id} className="my-1 break-words text-xs">
            Item {batch.itens[i].questao.numero ?? s.id} ·{" "}
            {s.prova ? s.prova.nome + " · p. " + s.prova.paginas.join(", ") : "Sem prova"} ·{" "}
            {s.gabarito
              ? s.gabarito.nome + " · p. " + s.gabarito.paginas.join(", ")
              : "Sem gabarito"}
          </p>
        ))}
        <p className="my-2 text-xs">
          Busque o início dos enunciados sem vínculo. Confirme apenas correspondências completas, da
          edição e caderno corretos. Para várias páginas, use o painel da questão.
        </p>
        <select
          aria-label="PDF para localizar o lote"
          className="mb-2 w-full rounded border bg-background p-2"
          value={id}
          onChange={(e) => {
            setId(e.target.value);
            setSuggested([]);
            setAccepted([]);
            setImage("");
            setMessage("");
          }}
        >
          <option value="">Escolha uma prova da biblioteca</option>
          {data.docs.map((d) => (
            <option key={d.hash} value={d.hash}>
              {d.name} · {d.hash.slice(0, 8)}
            </option>
          ))}
        </select>
        <Button
          type="button"
          size="sm"
          variant="outline"
          disabled={!id}
          onClick={() =>
            void task(async () => {
              setAccepted([]);
              setSuggested([]);
              setImage("");
              const found = await candidates(batch, id, setMessage);
              setSuggested(found);
              setMessage(
                found.length
                  ? found.length + " sugestão(ões) para conferir."
                  : "Nenhuma correspondência única. Confira os itens sem vínculo no painel individual.",
              );
            })
          }
        >
          Sugerir páginas da prova
        </Button>
        {suggested.map(({ item: q, link, phrase }) => (
          <div key={q.id} className="my-2 border-t pt-2">
            <label>
              <input
                type="checkbox"
                checked={accepted.includes(q.id)}
                onChange={(e) =>
                  setAccepted(
                    e.target.checked ? [...accepted, q.id] : accepted.filter((i) => i !== q.id),
                  )
                }
              />{" "}
              {[q.prova, q.ano, q.modalidade, q.caderno, q.numero].filter(Boolean).join(" · ")} —{" "}
              {phrase}…
            </label>
            <button
              type="button"
              className="ml-2 underline"
              onClick={() =>
                void task(async () => {
                  setImage("");
                  const r = await import("@/lib/pdf-reader");
                  setImage(
                    (await r.renderPdfPagesToImageDataUrl(await pdfFile(id), link.pages))
                      .imageDataUrl,
                  );
                })
              }
            >
              Ver página {link.pages[0]}
            </button>
          </div>
        ))}
        {suggested.length > 0 && (
          <Button
            type="button"
            size="sm"
            disabled={!accepted.length}
            onClick={() =>
              void task(async () => {
                await saveLinks(
                  suggested.filter((i) => accepted.includes(i.item.id)).map((i) => i.link),
                );
                window.dispatchEvent(new CustomEvent("review-source-links", { detail: accepted }));
                setData(await library());
                setSuggested([]);
                setImage("");
                setAccepted([]);
                setMessage("Vínculos salvos.");
              })
            }
          >
            Vincular selecionadas ({accepted.length})
          </Button>
        )}
        {image && <img className="mt-2 w-full" src={image} alt="Página sugerida da prova" />}
      </details>
      {message && (
        <p role="status" className="text-xs">
          {message}
        </p>
      )}
    </section>
  );
}
