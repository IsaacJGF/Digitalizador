import { z } from "zod";

export const labels = {
  texto_base: "Texto-base",
  enunciado: "Enunciado",
  alternativas: "Alternativas",
  gabarito: "Gabarito",
  imagens: "Imagens",
  formatacao: "Formatação",
  dados_prova: "Dados da prova",
  classificacao: "Conteúdos e tags",
} as const;
export const decisions = {
  conferido_ok: "Conferido — OK",
  precisa_ajuste: "Precisa de ajuste",
  duvida: "Dúvida",
  nao_se_aplica: "Não se aplica",
} as const;
export const modes = {
  pendentes: "Somente pendentes",
  reconferir: "Ajustes a reconferir",
  abertos: "Todos em aberto",
  todos: "Todos os oito critérios",
};
const uuid = z.uuid();
const text = z
  .string()
  .trim()
  .min(1)
  .max(1000)
  .refine((v) => !v.includes("\0"));
const decision = z
  .strictObject({
    status: z.enum(Object.keys(decisions) as (keyof typeof decisions)[]),
    evidencia: text,
    observacao: z
      .string()
      .trim()
      .max(3000)
      .refine((v) => !v.includes("\0"))
      .optional(),
  })
  .superRefine((v, ctx) => {
    if ((v.status === "duvida" || v.status === "precisa_ajuste") && !v.observacao)
      ctx.addIssue({
        code: "custom",
        message: "Informe o motivo da dúvida ou do ajuste.",
        path: ["observacao"],
      });
  });
const reviewItem = z
  .strictObject({
    id: uuid,
    criterios: z.partialRecord(z.enum(Object.keys(labels) as (keyof typeof labels)[]), decision),
    fonte: z.strictObject({
      pdf: text,
      paginas: z.array(z.int().positive()).min(1).max(50),
      gabarito: text.nullable(),
      previa_conferida: z.boolean(),
    }),
  })
  .superRefine(({ criterios: c, fonte: f }, ctx) => {
    if (!Object.keys(c).length) ctx.addIssue({ code: "custom", message: "Sem critérios." });
    if (c.gabarito && !f.gabarito && c.gabarito.status !== "duvida")
      ctx.addIssue({ code: "custom", message: "Sem fonte oficial, registre dúvida no gabarito." });
    if (
      !f.previa_conferida &&
      ((c.formatacao && c.formatacao.status !== "duvida") || c.imagens?.status === "conferido_ok")
    )
      ctx.addIssue({ code: "custom", message: "Confira a prévia ou registre dúvida." });
  });
export const manifest = z
  .strictObject({
    schema_version: z.literal(1),
    lote: uuid,
    itens: z.array(reviewItem).min(1).max(25),
  })
  .refine((v) => new Set(v.itens.map((i) => i.id)).size === v.itens.length, "Questão repetida.");
const lote = z.strictObject({ lote: uuid });
export const command = z.discriminatedUnion("acao", [
  z.strictObject({
    acao: z.literal("criar"),
    ids: z.array(uuid).min(1).max(25),
    modo: z.enum(Object.keys(modes) as (keyof typeof modes)[]),
    externo: z.boolean(),
  }),
  lote.extend({ acao: z.literal("exportar") }),
  lote.extend({ acao: z.literal("consultar") }),
  lote.extend({ acao: z.literal("cancelar") }),
  z.strictObject({ acao: z.literal("validar"), manifesto: manifest }),
  lote.extend({
    acao: z.literal("aplicar"),
    digest: z.string().regex(/^[0-9a-f]{64}$/),
    confirmar: z.literal(true),
  }),
]);
export type Command = z.infer<typeof command>;
export type Criterion = keyof typeof labels;
export type ReviewItem = z.infer<typeof reviewItem>;
export type Identity = {
  id: string;
  numero: string | null;
  ano: string | null;
  prova: string | null;
  instituicao: string | null;
  modalidade: string | null;
  caderno: string | null;
  grupo_id: string | null;
};
export type ExportItem = {
  questao: Identity & Record<string, unknown>;
  avaliar: Criterion[];
  revisao: Record<Criterion, { status: string; observacao: string }>;
};
export type ResultItem = ReviewItem &
  Identity & { antes: ExportItem["revisao"]; estados: Record<Criterion, string> };
type Base = {
  pode_aplicar: boolean;
  schema_version: 1;
  lote: string;
  expira: string;
  externo: boolean;
};
export type Batch = Base &
  (
    | { estado: "exportado"; itens: ExportItem[]; catalogo: unknown }
    | {
        estado: "validado" | "confirmado";
        digest: string;
        itens: ResultItem[];
        confirmado_em?: string;
      }
  );
export function template(batch: Batch & { estado: "exportado" }) {
  return {
    schema_version: 1,
    lote: batch.lote,
    itens: batch.itens.map(({ questao, avaliar }) => ({
      id: questao.id,
      fonte: { pdf: "", paginas: [] as number[], gabarito: null, previa_conferida: false },
      criterios: Object.fromEntries(
        avaliar.map((key) => [key, { status: "", evidencia: "", observacao: "" }]),
      ),
    })),
  };
}
export function report(batch: Batch & { estado: "validado" | "confirmado" }) {
  const items = batch.itens;
  const has = (row: ResultItem, status: string) => Object.values(row.estados).includes(status);
  const pendencias = items.flatMap(({ antes, criterios, estados, ...identity }) => {
    const campos = Object.entries(estados).flatMap(([key, status]) => {
      if (status === "conferido_ok" || status === "nao_se_aplica") return [];
      const k = key as Criterion;
      return [
        {
          criterio: k,
          status,
          observacao: criterios[k]?.observacao || antes[k].observacao,
          evidencia: criterios[k]?.evidencia,
          avaliado: !!criterios[k],
        },
      ];
    });
    return campos.length ? [{ ...identity, campos }] : [];
  });
  return {
    lote: batch.lote,
    estado: batch.estado,
    digest: batch.digest,
    confirmado_em: batch.confirmado_em,
    questoes: items.length,
    confirmadas: batch.estado === "confirmado" ? items.length : 0,
    criterios_avaliados: items.reduce((n, i) => n + Object.keys(i.criterios).length, 0),
    completas: items.length - pendencias.length,
    com_ajuste: items.filter((i) => has(i, "precisa_ajuste")).length,
    com_duvida: items.filter((i) => has(i, "duvida")).length,
    pendencias,
  };
}
