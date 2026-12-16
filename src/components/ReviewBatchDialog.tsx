import { BatchSources } from "@/components/BatchSources";
import { library } from "@/lib/review-sources";
import { packet } from "@/lib/review-source-packet";
import { useState, type ReactNode } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import {
  decisions,
  labels,
  manifest,
  modes,
  report,
  template,
  type Batch,
  type Command,
  type Criterion,
  type Identity,
} from "@/lib/review-batch";

type Row = Pick<Identity, "id" | "prova" | "ano" | "numero" | "instituicao"> & {
  enunciado: string;
};
type Props = {
  items: Row[];
  selectedId: string;
  disabled: boolean;
  preview: (q: Record<string, unknown>, index: number, total: number) => ReactNode;
  onConfirmed: () => void;
};
const storage = "digitalizador.review.batch.v1";
function session() {
  let key = sessionStorage.getItem(storage);
  if (!key) {
    key = Array.from(crypto.getRandomValues(new Uint8Array(32)), (x) =>
      x.toString(16).padStart(2, "0"),
    ).join("");
    sessionStorage.setItem(storage, key);
  }
  return key;
}
function recent(): string[] {
  return JSON.parse(sessionStorage.getItem(storage + ".recent") || "[]");
}
function download(name: string, data: unknown) {
  const a = document.createElement("a");
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
  );
  a.href = url;
  a.download = name + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
}
function title(q: Partial<Identity>) {
  return [
    q.prova,
    q.instituicao,
    q.ano,
    q.modalidade,
    q.caderno,
    q.numero ? "Questão " + q.numero : q.id,
  ]
    .filter(Boolean)
    .join(" · ");
}
export function ReviewBatchDialog({ items, selectedId, disabled, onConfirmed, preview }: Props) {
  const [open, setOpen] = useState(false);
  const [selected, setSelected] = useState<string[]>([]);
  const [mode, setMode] = useState<keyof typeof modes>("pendentes");
  const [external, setExternal] = useState(false);
  const [batch, setBatch] = useState<Batch | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [previous, setPrevious] = useState<string[]>([]);
  const [text, setText] = useState("");
  const [onlyProblems, setOnlyProblems] = useState(false);
  const [approval, setApproval] = useState(false);
  const summary = batch && batch.estado !== "exportado" ? report(batch) : null;
  async function execute(input: Command) {
    if (busy) return;
    setBusy(true);
    setError("");
    setApproval(false);
    try {
      const res = await fetch("/api/review-batch", {
        method: "POST",
        headers: { "content-type": "application/json", "x-review-session": session() },
        body: JSON.stringify(input),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.erro || "Falha ao acessar a revisão.");
      const saved = recent().filter((id) => id !== data.lote);
      if (data.estado !== "cancelado") saved.unshift(data.lote);
      sessionStorage.setItem(storage + ".recent", JSON.stringify(saved.slice(0, 30)));
      setPrevious(saved.slice(0, 30));
      setBatch(data.estado === "cancelado" ? null : data);
      setText("");
      setOnlyProblems(false);
      if (data.estado === "confirmado") onConfirmed();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Consulte o lote antes de repetir a operação.");
    } finally {
      setBusy(false);
    }
  }
  async function downloadJson(model: boolean) {
    if (batch?.estado !== "exportado") return;
    try {
      const result = packet(batch, await library());
      download((model ? "modelo-" : "auditoria-") + batch.lote, model ? result.modelo : result);
    } catch {
      download((model ? "modelo-" : "auditoria-") + batch.lote, model ? template(batch) : batch);
    }
  }
  function validate() {
    setApproval(false);
    try {
      const parsed = manifest.safeParse(JSON.parse(text));
      if (!parsed.success) {
        setError(
          parsed.error.issues
            .slice(0, 4)
            .map((i) => i.path.join(".") + " — " + i.message)
            .join(" | "),
        );
        return;
      }
      if (parsed.data.lote !== batch?.lote) {
        setError("O arquivo pertence a outro lote.");
        return;
      }
      void execute({ acao: "validar", manifesto: parsed.data });
    } catch {
      setError("JSON inválido. Envie apenas o modelo preenchido.");
    }
  }
  return (
    <>
      <Button
        variant="outline"
        disabled={disabled}
        onClick={() => {
          setSelected(items.filter((q) => q.id === selectedId).map((q) => q.id));
          setApproval(false);
          setExternal(false);
          try {
            setPrevious(recent());
          } catch {
            setError("Libere o armazenamento da sessão para retomar lotes.");
          }
          setOpen(true);
        }}
      >
        Revisão por IA
      </Button>
      <Dialog
        open={open}
        onOpenChange={(v) => {
          if (!busy) {
            setOpen(v);
            setApproval(false);
          }
        }}
      >
        <DialogContent className="max-h-[90vh] max-w-4xl overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Revisão por IA</DialogTitle>
            <DialogDescription>
              Compare a prova original e a prévia de cada item. A aprovação altera somente os
              estados e as anotações da revisão.
            </DialogDescription>
          </DialogHeader>
          {error && (
            <p className="break-words text-sm text-destructive" role="alert">
              {error}
            </p>
          )}
          {busy && <p role="status">Processando lote…</p>}
          <fieldset disabled={busy} className="min-w-0 space-y-4 text-sm">
            {!batch ? (
              <>
                {previous.length > 0 && (
                  <details>
                    <summary className="cursor-pointer">Retomar lotes desta aba</summary>
                    {previous.map((id) => (
                      <button
                        type="button"
                        className="block break-all py-2 text-left font-mono text-xs underline"
                        key={id}
                        onClick={() => void execute({ acao: "consultar", lote: id })}
                      >
                        {id}
                      </button>
                    ))}
                  </details>
                )}
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <label>
                    Critérios{" "}
                    <select
                      className="rounded-md border bg-background p-2"
                      value={mode}
                      onChange={(e) => setMode(e.target.value as keyof typeof modes)}
                    >
                      {Object.entries(modes).map(([value, name]) => (
                        <option key={value} value={value}>
                          {name}
                        </option>
                      ))}
                    </select>
                  </label>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() =>
                      setSelected(selected.length === items.length ? [] : items.map((i) => i.id))
                    }
                  >
                    {selected.length === items.length ? "Limpar seleção" : "Selecionar a página"}
                  </Button>
                </div>
                <div className="max-h-72 divide-y overflow-y-auto rounded-lg border">
                  {items.map((q) => (
                    <label className="flex cursor-pointer items-start gap-3 p-3" key={q.id}>
                      <input
                        type="checkbox"
                        className="mt-1"
                        checked={selected.includes(q.id)}
                        onChange={(e) =>
                          setSelected(
                            e.target.checked
                              ? [...selected, q.id]
                              : selected.filter((x) => x !== q.id),
                          )
                        }
                      />
                      <span className="min-w-0">
                        {title(q)}{" "}
                        <span className="text-xs text-muted-foreground">{q.id.slice(0, 8)}</span>
                        <span className="block truncate text-muted-foreground">
                          {q.enunciado.replace(/<[^>]*>/g, " ")}
                        </span>
                      </span>
                    </label>
                  ))}
                </div>
                <label className="flex items-start gap-2">
                  <input
                    type="checkbox"
                    checked={external}
                    onChange={(e) => setExternal(e.target.checked)}
                  />
                  Permitir leitura e propostas pela API autenticada e aprovação pelo GitHub para
                  este lote por até 24 horas.
                </label>
                <p className="text-xs text-muted-foreground">
                  A aprovação pela tela depende da configuração do servidor. Para aprovar pelo
                  GitHub, marque a opção de integração antes de preparar o lote.
                </p>
                <Button
                  disabled={!selected.length}
                  onClick={() =>
                    void execute({ acao: "criar", ids: selected, modo: mode, externo: external })
                  }
                >
                  Preparar lote ({selected.length})
                </Button>
              </>
            ) : (
              <>
                <div className="rounded-lg border bg-muted/30 p-3">
                  <p className="font-medium">
                    {batch.itens.length} questão(ões) ·{" "}
                    {batch.estado === "confirmado"
                      ? "Gravação confirmada"
                      : batch.estado === "validado"
                        ? "Proposta validada, aguardando autorização"
                        : "Lote preparado"}{" "}
                    · {batch.externo ? "API liberada" : "Apenas nesta aba"}
                  </p>
                  <p className="break-all text-xs">
                    Lote {batch.lote} · Expira em {new Date(batch.expira).toLocaleString("pt-BR")}
                  </p>
                  {batch.estado !== "exportado" && (
                    <p className="break-all font-mono text-xs">SHA-256 {batch.digest}</p>
                  )}
                </div>
                <div className="flex flex-wrap gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => void execute({ acao: "consultar", lote: batch.lote })}
                  >
                    Consultar lote
                  </Button>
                  {batch.estado === "exportado" ? (
                    <>
                      <Button size="sm" onClick={() => void downloadJson(false)}>
                        Baixar questões e catálogo
                      </Button>
                      <Button size="sm" variant="outline" onClick={() => void downloadJson(true)}>
                        Baixar modelo JSON
                      </Button>
                    </>
                  ) : (
                    <>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => download("pendencias-" + batch.lote, summary)}
                      >
                        Baixar pendências
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => download("revisao-" + batch.lote, batch)}
                      >
                        Baixar relatório completo
                      </Button>
                    </>
                  )}
                </div>
                {batch.estado === "exportado" ? (
                  <>
                    <BatchSources batch={batch} lock={setBusy} />
                    <p>
                      Envie o pacote e o PDF à IA. Peça que devolva somente o modelo preenchido com
                      as evidências. Confira as prévias abaixo.
                    </p>
                    {batch.itens.map(({ questao: q, avaliar }, index) => (
                      <details key={q.id} className="rounded-md border p-2">
                        <summary className="cursor-pointer">
                          {title(q)} · {avaliar.length} critérios
                        </summary>
                        <p className="py-2 text-xs text-muted-foreground">
                          {q.id} · {avaliar.map((k) => labels[k]).join(", ")}
                        </p>
                        {preview(q, index, batch.itens.length)}
                      </details>
                    ))}
                  </>
                ) : (
                  summary && (
                    <>
                      <p>
                        {summary.criterios_avaliados} critérios avaliados · {summary.completas}{" "}
                        questões completas · {summary.com_ajuste} com ajuste · {summary.com_duvida}{" "}
                        com dúvida
                      </p>
                      <label>
                        <input
                          type="checkbox"
                          checked={onlyProblems}
                          onChange={(e) => setOnlyProblems(e.target.checked)}
                        />{" "}
                        Mostrar somente questões com pendências ({summary.pendencias.length})
                      </label>
                      {batch.itens
                        .filter(
                          (i) => !onlyProblems || summary.pendencias.some((p) => p.id === i.id),
                        )
                        .map((i) => (
                          <details key={i.id} className="rounded-md border p-3">
                            <summary className="cursor-pointer">
                              {title(i)} ·{" "}
                              {summary.pendencias.some((p) => p.id === i.id)
                                ? "Com pendências"
                                : "Completa"}
                            </summary>
                            <p className="my-2 break-words text-xs">
                              {i.id} · {i.fonte.pdf} · p. {i.fonte.paginas.join(", ")} ·{" "}
                              {i.fonte.gabarito || "Sem gabarito oficial"} ·{" "}
                              {i.fonte.previa_conferida ? "Prévia conferida" : "Sem prévia"}
                            </p>
                            {(Object.keys(i.estados) as Criterion[]).map((k) => {
                              const c = i.criterios[k];
                              return (
                                <div key={k} className="break-words border-t py-2">
                                  <strong>{labels[k]}</strong> · {i.antes[k].status}{" "}
                                  {c ? "→ " + decisions[c.status] : "(preservado)"}
                                  {i.antes[k].observacao && (
                                    <p>Nota anterior — {i.antes[k].observacao}</p>
                                  )}
                                  {c && <p>{c.evidencia}</p>}
                                  {c?.observacao && <p>Nova nota — {c.observacao}</p>}
                                </div>
                              );
                            })}
                          </details>
                        ))}
                    </>
                  )
                )}
                {batch.estado !== "confirmado" && (
                  <details open={batch.estado === "exportado"}>
                    <summary className="cursor-pointer font-medium">Importar proposta JSON</summary>
                    <input
                      className="my-3 block w-full"
                      aria-label="Arquivo de auditoria"
                      type="file"
                      accept=".json,application/json"
                      onChange={async (e) => {
                        const f = e.target.files?.[0];
                        setApproval(false);
                        setText("");
                        if (!f) return;
                        if (f.size > 2000000) {
                          setError("O arquivo excede 2 MB.");
                          return;
                        }
                        try {
                          setText(await f.text());
                        } catch {
                          setError("Falha ao ler o arquivo.");
                        }
                      }}
                    />
                    <textarea
                      className="min-h-24 w-full rounded-md border bg-background p-2 font-mono text-xs"
                      placeholder="Ou cole o modelo preenchido"
                      value={text}
                      onChange={(e) => {
                        setApproval(false);
                        setText(e.target.value);
                      }}
                    />
                    <Button size="sm" disabled={!text.trim()} onClick={validate}>
                      Validar sem gravar a revisão
                    </Button>
                  </details>
                )}
                {batch.estado === "validado" && !batch.pode_aplicar && (
                  <p className="rounded-md border p-3">
                    {batch.externo
                      ? "Para aprovar, use o ID e o SHA-256 acima na ação do GitHub “Aprovar lote da Revisão Interna”. Depois, consulte o lote."
                      : "A aprovação pela tela está desabilitada. Para usar o GitHub, crie outro lote com integração liberada."}
                  </p>
                )}
                {batch.estado === "validado" && batch.pode_aplicar && (
                  <div className="space-y-3 rounded-lg border p-3">
                    <label className="block">
                      <input
                        type="checkbox"
                        disabled={!!text || !!error}
                        checked={approval}
                        onChange={(e) => setApproval(e.target.checked)}
                      />{" "}
                      Autorizo esta proposta para as {batch.itens.length} questões do lote.
                    </label>
                    <Button
                      disabled={!approval || !!text || !!error}
                      onClick={() =>
                        void execute({
                          acao: "aplicar",
                          lote: batch.lote,
                          digest: batch.digest,
                          confirmar: true,
                        })
                      }
                    >
                      Aplicar e conferir gravação
                    </Button>
                  </div>
                )}
                <div className="flex flex-wrap justify-between gap-2">
                  <Button
                    variant="outline"
                    onClick={() => {
                      setBatch(null);
                      setApproval(false);
                      setText("");
                      setError("");
                      setExternal(false);
                      setSelected([]);
                    }}
                  >
                    Voltar à seleção
                  </Button>
                  {batch.estado !== "confirmado" && (
                    <Button
                      variant="ghost"
                      onClick={() => {
                        if (window.confirm("Cancelar o lote e revogar o acesso?"))
                          void execute({ acao: "cancelar", lote: batch.lote });
                      }}
                    >
                      Cancelar lote
                    </Button>
                  )}
                </div>
              </>
            )}
          </fieldset>
        </DialogContent>
      </Dialog>
    </>
  );
}
