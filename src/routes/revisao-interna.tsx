import { PageActions, PageHeader } from "@/components/PageHeader";
import { ReviewBatchDialog } from "@/components/ReviewBatchDialog";
import { pageMetadata } from "@/lib/page-metadata";
import { createFileRoute, useBlocker } from "@tanstack/react-router";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import {
  ArrowLeft,
  ArrowRight,
  ChevronDown,
  ClipboardCheck,
  Copy,
  Loader2,
  Pencil,
  Search,
  X,
} from "lucide-react";
import { AppLayout } from "@/components/AppLayout";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { CatalogMultiSelect } from "@/components/CatalogSelect";
import { QuestionReviewPdfPanel } from "@/components/QuestionReviewPdfPanel";
import {
  EditQuestionDialog,
  editDraftToPayload,
  editReferenceToPayload,
  toEditDraft,
  type CatalogItem,
  type EditDraft,
  type EditableQuestion,
} from "@/components/QuestionEditDialog";
import { QuestionPreviewContent } from "@/components/QuestionPreviewDialog";
import type { PreviewQuestion } from "@/components/QuestionPreviewDialog";
import { supabase } from "@/lib/external-database";
import { legacyReferenceToContent } from "@/lib/content-blocks";
import {
  normalizeExtraImages,
  type ExtraImage,
  type ImagePlacementLayout,
} from "@/lib/image-layout";
import { toast } from "sonner";
import { useServerFn } from "@tanstack/react-start";
import {
  getReviewAccess,
  getReviewMetadata,
  getReviewCriterionStats,
  listReviewQueue,
  lockReview,
  saveReviewChecklist,
  unlockReview,
} from "@/lib/review.functions";

const PAGE_SIZE = 25;
const RESTORE_KEY = "digitalizador.revisao-interna.return-state";
const SUMMARY_COLUMNS = [
  "id",
  "numero",
  "ano",
  "prova",
  "instituicao",
  "enunciado",
  "area_geral",
  "conteudo_principal",
  "subconteudo_principal",
  "grupo_id",
  "fonte",
  "referencia_texto",
  "referencia_texto_apos",
  "referencia_fonte",
  "total_criteria",
  "completed_criteria",
  "pending_criteria",
  "attention_criteria",
  "is_complete",
  "adjustment_count",
  "last_adjustment_at",
].join(",");

type CatalogOption = CatalogItem;
type ReviewFilters = { anos: string[]; provas: string[]; instituicoes: string[] };
type ReviewCriterion =
  | "texto_base"
  | "enunciado"
  | "alternativas"
  | "gabarito"
  | "imagens"
  | "formatacao"
  | "dados_prova"
  | "classificacao";
type ReviewStatus =
  | "pendente"
  | "precisa_ajuste"
  | "ajustado_pendente_conferencia"
  | "conferido_ok"
  | "nao_se_aplica"
  | "duvida";
type ReviewQueueMode = "pending" | "needs_adjustment" | "completed" | "all";
type ReviewOpenStatus = Extract<
  ReviewStatus,
  "pendente" | "precisa_ajuste" | "ajustado_pendente_conferencia" | "duvida"
>;
type ReviewCriterionFilter = ReviewCriterion | "all";
type ReviewCriterionStatusFilter = "all_open" | ReviewOpenStatus;
type ReviewCriterionStats = {
  total: number;
  completed: number;
  pending: number;
  needsAdjustment: number;
  byStatus: Record<ReviewStatus, number>;
  byCriterion: Record<ReviewCriterion, Record<ReviewStatus, number>>;
};
type ReviewCheck = {
  question_id: string;
  criterio: ReviewCriterion;
  status: ReviewStatus;
  observacao: string;
  updated_at: string;
};
type ReviewHistoryEntry = {
  id: string;
  question_id: string;
  criterio: ReviewCriterion;
  status_anterior: ReviewStatus | null;
  status_novo: ReviewStatus;
  observacao: string;
  motivo: "manual" | "questao_editada";
  changed_at: string;
};
type ReviewListItem = {
  id: string;
  numero: string | null;
  ano: string | null;
  prova: string | null;
  instituicao: string | null;
  enunciado: string;
  area_geral: string | null;
  conteudo_principal: string | null;
  subconteudo_principal: string | null;
  grupo_id: string | null;
  total_criteria: number;
  completed_criteria: number;
  pending_criteria: number;
  attention_criteria: number;
  is_complete: boolean;
  adjustment_count: number;
  last_adjustment_at: string | null;
};
type ReviewQuestion = PreviewQuestion & {
  numero: string | null;
  caderno: string | null;
  modalidade: string | null;
  id: string;
  ano: string | null;
  prova: string | null;
  instituicao: string | null;
  area_geral: string | null;
  conteudo_principal: string | null;
  subconteudo_principal: string | null;
  conteudos_relacionados: string[];
  tags_livres: string[];
  dificuldade: string | null;
  observacoes: string | null;
  referencia_texto: string | null;
  referencia_texto_apos: string | null;
  referencia_fonte: string | null;
  referencia_imagem: string | null;
  referencia_imagem_pos: string | null;
  referencia_imagem_layout: ImagePlacementLayout | null;
  referencia_imagens_extra: ExtraImage[];
  created_at: string | null;
  updated_at: string | null;
  tem_equacao: boolean;
  tem_imagem: boolean;
  imagem_original_url: string | null;
  grupo_id: string | null;
};

const EMPTY_FILTERS: ReviewFilters = { anos: [], provas: [], instituicoes: [] };
const REVIEW_CRITERIA: Array<{ id: ReviewCriterion; label: string }> = [
  { id: "texto_base", label: "Texto-base" },
  { id: "enunciado", label: "Enunciado" },
  { id: "alternativas", label: "Alternativas" },
  { id: "gabarito", label: "Gabarito" },
  { id: "imagens", label: "Imagens" },
  { id: "formatacao", label: "Formatação" },
  { id: "dados_prova", label: "Dados da prova" },
  { id: "classificacao", label: "Conteúdos e tags" },
];
const REVIEW_OPEN_STATUSES: ReviewOpenStatus[] = [
  "pendente",
  "precisa_ajuste",
  "ajustado_pendente_conferencia",
  "duvida",
];
const REVIEW_OPEN_STATUS_FILTERS: Array<{ value: ReviewOpenStatus; label: string }> = [
  { value: "pendente", label: "Pendente" },
  { value: "precisa_ajuste", label: "Precisa de ajuste" },
  { value: "ajustado_pendente_conferencia", label: "Ajuste feito — falta conferir" },
  { value: "duvida", label: "Dúvida" },
];
const REVIEW_STATUSES: Array<{ value: ReviewStatus; label: string }> = [
  { value: "pendente", label: "Pendente" },
  { value: "precisa_ajuste", label: "Precisa de ajuste" },
  { value: "ajustado_pendente_conferencia", label: "Ajuste feito — falta conferir" },
  { value: "conferido_ok", label: "Conferido — OK" },
  { value: "nao_se_aplica", label: "Não se aplica" },
  { value: "duvida", label: "Dúvida" },
];
const REVIEW_CHOICES = [
  { value: "conferido_ok", short: "OK" },
  { value: "precisa_ajuste", short: "Ajuste" },
  { value: "duvida", short: "Dúvida" },
  { value: "nao_se_aplica", short: "N/A" },
] as const;
const REVIEW_STATUS_LABELS = Object.fromEntries(
  REVIEW_STATUSES.map((status) => [status.value, status.label]),
) as Record<ReviewStatus, string>;

function createEmptyReviewCriterionStats(): ReviewCriterionStats {
  const emptyStatuses = Object.fromEntries(
    REVIEW_STATUSES.map(({ value }) => [value, 0]),
  ) as Record<ReviewStatus, number>;
  return {
    total: 0,
    completed: 0,
    pending: 0,
    needsAdjustment: 0,
    byStatus: { ...emptyStatuses },
    byCriterion: Object.fromEntries(
      REVIEW_CRITERIA.map(({ id }) => [id, { ...emptyStatuses }]),
    ) as Record<ReviewCriterion, Record<ReviewStatus, number>>,
  };
}

export const Route = createFileRoute("/revisao-interna")({
  head: () =>
    pageMetadata(
      "Revisão interna de questões",
      "Confira a fila, os critérios e o histórico de revisão das questões.",
    ),
  component: ReviewWorkspace,
});

function ReviewGate() {
  const checkAccess = useServerFn(getReviewAccess);
  const unlock = useServerFn(unlockReview);
  const lock = useServerFn(lockReview);
  const [state, setState] = useState<"loading" | "locked" | "unlocked">("loading");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    void checkAccess()
      .then((r) => setState(r.unlocked ? "unlocked" : "locked"))
      .catch(() => setState("locked"));
  }, [checkAccess]);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const r = await unlock({ data: { password } });
      if (r.ok) {
        setPassword("");
        setState("unlocked");
      } else setError("Senha incorreta.");
    } catch {
      setError("Não foi possível verificar a senha agora.");
    } finally {
      setBusy(false);
    }
  };

  if (state === "unlocked") {
    return (
      <>
        <ReviewWorkspace />
        <div className="fixed bottom-4 right-4 z-50">
          <Button
            variant="outline"
            size="sm"
            onClick={async () => {
              await lock();
              setState("locked");
            }}
          >
            Sair da revisão
          </Button>
        </div>
      </>
    );
  }
  return (
    <AppLayout>
      <div className="mx-auto mt-16 max-w-sm rounded-lg border bg-card p-6">
        <h1 className="text-lg font-semibold">Revisão interna</h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Digite a senha da equipe para continuar.
        </p>
        {state === "loading" ? (
          <p className="mt-4 text-sm text-muted-foreground">Verificando acesso…</p>
        ) : (
          <form onSubmit={onSubmit} className="mt-4 space-y-3">
            <Input
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Senha"
            />
            {error && <p className="text-sm text-destructive">{error}</p>}
            <Button type="submit" className="w-full" disabled={busy || !password}>
              {busy ? "Verificando…" : "Entrar"}
            </Button>
          </form>
        )}
      </div>
    </AppLayout>
  );
}

function ReviewWorkspace() {
  const fetchQueue = useServerFn(listReviewQueue);
  const fetchCriterionStats = useServerFn(getReviewCriterionStats);
  const fetchMetadata = useServerFn(getReviewMetadata);
  const saveChecklist = useServerFn(saveReviewChecklist);
  const [initialized, setInitialized] = useState(false);
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebouncedValue(query, 350);
  const [filters, setFilters] = useState<ReviewFilters>(EMPTY_FILTERS);
  const filterKey = useMemo(() => JSON.stringify(filters), [filters]);
  const [years, setYears] = useState<CatalogOption[]>([]);
  const [tests, setTests] = useState<CatalogOption[]>([]);
  const [institutions, setInstitutions] = useState<CatalogOption[]>([]);
  const [areas, setAreas] = useState<CatalogItem[]>([]);
  const [contents, setContents] = useState<CatalogItem[]>([]);
  const [subcontents, setSubcontents] = useState<CatalogItem[]>([]);
  const [relatedContents, setRelatedContents] = useState<CatalogItem[]>([]);
  const [tags, setTags] = useState<CatalogItem[]>([]);
  const [items, setItems] = useState<ReviewListItem[]>([]);
  const [selectedId, setSelectedId] = useState("");
  const [question, setQuestion] = useState<ReviewQuestion | null>(null);
  const [editingQuestion, setEditingQuestion] = useState<EditableQuestion | null>(null);
  const [editDraft, setEditDraft] = useState<EditDraft | null>(null);
  const [savingEdit, setSavingEdit] = useState(false);
  const [loadingList, setLoadingList] = useState(false);
  const [loadingQuestion, setLoadingQuestion] = useState(false);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(0);
  const [queueMode, setQueueMode] = useState<ReviewQueueMode>("pending");
  const [pdfExpanded, setPdfExpanded] = useState(false);
  const [criterionFilter, setCriterionFilter] = useState<ReviewCriterionFilter>("all");
  const [criterionStatusFilter, setCriterionStatusFilter] =
    useState<ReviewCriterionStatusFilter>("pendente");
  const [criterionStats, setCriterionStats] = useState<ReviewCriterionStats>(() =>
    createEmptyReviewCriterionStats(),
  );
  const [criterionStatsLoading, setCriterionStatsLoading] = useState(false);
  const [criterionStatsError, setCriterionStatsError] = useState("");
  const [reviewChecks, setReviewChecks] = useState<ReviewCheck[]>([]);
  const [reviewHistory, setReviewHistory] = useState<ReviewHistoryEntry[]>([]);
  const [savedChecks, setSavedChecks] = useState<ReviewCheck[]>([]);
  const [savingReview, setSavingReview] = useState(false);
  const [conflict, setConflict] = useState(false);
  const saveInFlight = useRef(false);
  const dirty = reviewChecks.some(
    (row, i) =>
      row.status !== savedChecks[i]?.status || row.observacao !== savedChecks[i]?.observacao,
  );
  const holdSelection = dirty || savingReview;
  useBlocker({
    shouldBlockFn: () =>
      savingReview || (dirty && !window.confirm("Descartar as alterações da revisão e sair?")),
    enableBeforeUnload: holdSelection,
    disabled: !holdSelection,
  });
  const [reviewMetadataLoading, setReviewMetadataLoading] = useState(false);
  const [reviewRefreshKey, setReviewRefreshKey] = useState(0);
  const [copied, setCopied] = useState(false);
  const pendingPageDirection = useRef<"first" | "last" | null>(null);
  const preferredQuestionId = useRef("");
  const preferredQueueIndex = useRef<number | null>(null);
  const selectedIdRef = useRef("");
  const advanceAfterSave = useRef(false);
  const filterChangeInitialized = useRef(false);
  const reviewMetadataRequestIdRef = useRef(0);

  selectedIdRef.current = selectedId;

  useEffect(() => {
    setPdfExpanded(false);
  }, [queueMode]);

  useEffect(() => {
    try {
      const saved = sessionStorage.getItem(RESTORE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved) as {
          query?: unknown;
          filters?: Partial<ReviewFilters>;
          page?: unknown;
          selectedId?: unknown;
          queueMode?: unknown;
          criterionFilter?: unknown;
          criterionStatusFilter?: unknown;
        };
        if (typeof parsed.query === "string") setQuery(parsed.query);
        if (parsed.filters && typeof parsed.filters === "object") {
          setFilters({
            anos: stringArray(parsed.filters.anos),
            provas: stringArray(parsed.filters.provas),
            instituicoes: stringArray(parsed.filters.instituicoes),
          });
        }
        if (typeof parsed.page === "number" && Number.isInteger(parsed.page) && parsed.page >= 0) {
          setPage(parsed.page);
        }
        if (typeof parsed.selectedId === "string") preferredQuestionId.current = parsed.selectedId;
        if (isReviewQueueMode(parsed.queueMode)) setQueueMode(parsed.queueMode);
        if (isReviewCriterionFilter(parsed.criterionFilter))
          setCriterionFilter(parsed.criterionFilter);
        if (isReviewCriterionStatusFilter(parsed.criterionStatusFilter))
          setCriterionStatusFilter(parsed.criterionStatusFilter);
        sessionStorage.removeItem(RESTORE_KEY);
      }
    } catch (error) {
      console.warn("Não foi possível recuperar o estado da revisão:", error);
      sessionStorage.removeItem(RESTORE_KEY);
    } finally {
      setInitialized(true);
    }
  }, []);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const db = supabase as any;
      const [
        yearResult,
        testResult,
        institutionResult,
        areaResult,
        contentResult,
        subcontentResult,
        relatedResult,
        tagResult,
      ] = await Promise.all([
        db
          .from("questions")
          .select("ano")
          .not("ano", "is", null)
          .order("ano", { ascending: false })
          .limit(3000),
        db.from("catalog_provas").select("id,nome,ativo").order("nome"),
        db.from("catalog_instituicoes").select("id,nome,ativo").order("nome"),
        db.from("catalog_areas").select("id,nome,ativo").order("nome"),
        db.from("catalog_conteudos").select("id,nome,ativo,area_id").order("nome"),
        db.from("catalog_subconteudos").select("id,nome,ativo,conteudo_id").order("nome"),
        db.from("catalog_relacionados").select("id,nome,ativo").order("nome"),
        db.from("catalog_tags").select("id,nome,ativo").order("nome"),
      ]);
      if (cancelled) return;
      const failed = [
        yearResult,
        testResult,
        institutionResult,
        areaResult,
        contentResult,
        subcontentResult,
        relatedResult,
        tagResult,
      ].find((result) => result.error);
      if (failed) {
        console.error("Falha ao carregar opções da revisão:", failed.error);
        toast.error("Não foi possível carregar todas as opções da revisão.");
      }
      const uniqueYearNames = [
        ...new Set(
          ((yearResult.data ?? []) as Array<{ ano?: string | null }>).flatMap((row) =>
            row.ano ? [row.ano] : [],
          ),
        ),
      ].sort((a, b) => b.localeCompare(a, "pt-BR"));
      setYears(uniqueYearNames.map((nome) => ({ id: "ano-" + nome, nome, ativo: true })));
      setTests((testResult.data ?? []) as CatalogOption[]);
      setInstitutions((institutionResult.data ?? []) as CatalogOption[]);
      setAreas((areaResult.data ?? []) as CatalogItem[]);
      setContents((contentResult.data ?? []) as CatalogItem[]);
      setSubcontents((subcontentResult.data ?? []) as CatalogItem[]);
      setRelatedContents((relatedResult.data ?? []) as CatalogItem[]);
      setTags((tagResult.data ?? []) as CatalogItem[]);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    if (!initialized) return;
    if (!filterChangeInitialized.current) {
      filterChangeInitialized.current = true;
      return;
    }
    pendingPageDirection.current = null;
    preferredQuestionId.current = "";
    preferredQueueIndex.current = null;
    advanceAfterSave.current = false;
    setPage(0);
    setSelectedId("");
  }, [debouncedQuery, filterKey, initialized, queueMode, criterionFilter, criterionStatusFilter]);

  useEffect(() => {
    if (!initialized) return;
    let cancelled = false;
    setLoadingList(true);
    void (async () => {
      try {
        let data: Record<string, unknown>[] | null = null;
        let count: number | null = null;
        let error: unknown = null;
        try {
          const result = await fetchQueue({
            data: {
              columns: SUMMARY_COLUMNS.replace(/\s+/g, ""),
              mode: queueMode,
              term: debouncedQuery,
              anos: filters.anos,
              provas: filters.provas,
              instituicoes: filters.instituicoes,
              criterion:
                queueMode === "pending" && criterionFilter !== "all" ? criterionFilter : null,
              criterionStatus: queueMode === "pending" ? criterionStatusFilter : "all_open",
              from: page * PAGE_SIZE,
              to: page * PAGE_SIZE + PAGE_SIZE - 1,
            },
          });
          data = result.rows;
          count = result.count;
        } catch (e) {
          error = e;
        }
        if (cancelled) return;
        if (error) {
          advanceAfterSave.current = false;
          preferredQueueIndex.current = null;
          console.error("Falha ao carregar fila de revisão:", error);
          toast.error("Não foi possível carregar as questões para revisão.");
          setItems([]);
          setTotal(0);
          setSelectedId("");
          return;
        }

        const rows = ((data ?? []) as Array<Partial<ReviewListItem>>).map(normalizeListItem);
        if (rows.length === 0 && (count ?? 0) > 0 && page > 0) {
          setPage(Math.max(0, Math.ceil((count ?? 0) / PAGE_SIZE) - 1));
          return;
        }
        setItems(rows);
        setTotal(count ?? 0);
        const preferred = preferredQuestionId.current;
        const saved = selectedIdRef.current;
        let requestedIndex = preferredQueueIndex.current;
        if (advanceAfterSave.current) {
          advanceAfterSave.current = false;
          // A saved row can leave the filtered queue. Its successor then takes its index.
          const index = rows.findIndex((row) => row.id === saved);
          if (index >= 0) {
            if (index === rows.length - 1 && (page + 1) * PAGE_SIZE < (count ?? 0)) {
              preferredQueueIndex.current = null;
              pendingPageDirection.current = "first";
              setPage(page + 1);
              return;
            }
            requestedIndex = index + 1;
          }
        }
        const target =
          rows.find((item) => item.id === preferred) ??
          (requestedIndex !== null && rows.length > 0
            ? rows[Math.min(requestedIndex, rows.length - 1)]
            : undefined) ??
          rows.find((item) => item.id === saved) ??
          (pendingPageDirection.current === "last" ? rows[rows.length - 1] : rows[0]);
        pendingPageDirection.current = null;
        preferredQuestionId.current = "";
        preferredQueueIndex.current = null;
        setSelectedId(target?.id ?? "");
      } catch (error) {
        if (cancelled) return;
        console.error("Falha inesperada ao carregar fila de revisão:", error);
        toast.error("Ocorreu um erro ao carregar a fila.");
        setItems([]);
        setTotal(0);
        setSelectedId("");
      } finally {
        if (!cancelled) setLoadingList(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [
    initialized,
    page,
    debouncedQuery,
    filters,
    queueMode,
    criterionFilter,
    criterionStatusFilter,
    reviewRefreshKey,
    fetchQueue,
  ]);

  const loadQuestion = useCallback(async (id: string) => {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const { data, error } = await (supabase as any)
      .from("questions")
      .select("*")
      .eq("id", id)
      .single();
    if (error) throw error;
    return normalizeQuestion(data as Record<string, unknown>);
  }, []);

  useEffect(() => {
    if (!selectedId) {
      setQuestion(null);
      return;
    }
    let cancelled = false;
    setQuestion(null);
    setLoadingQuestion(true);
    void loadQuestion(selectedId)
      .then((full) => {
        if (!cancelled) setQuestion(full);
      })
      .catch((error) => {
        if (cancelled) return;
        console.error("Falha ao abrir questão para revisão:", error);
        toast.error("Não foi possível carregar todos os campos da questão.");
      })
      .finally(() => {
        if (!cancelled) setLoadingQuestion(false);
      });
    return () => {
      cancelled = true;
    };
  }, [selectedId, loadQuestion]);

  const loadReviewMetadata = useCallback(
    async (id: string) => {
      const requestId = ++reviewMetadataRequestIdRef.current;
      setReviewMetadataLoading(true);
      try {
        const meta = await fetchMetadata({ data: { questionId: id } });
        if (requestId !== reviewMetadataRequestIdRef.current) return;
        const checks = meta.checks as unknown as ReviewCheck[];
        setReviewChecks(checks);
        setSavedChecks(checks);
        setConflict(false);
        setReviewHistory(meta.history as unknown as ReviewHistoryEntry[]);
      } catch (error) {
        if (requestId !== reviewMetadataRequestIdRef.current) return;
        console.error("Falha ao carregar o histórico da revisão:", error);
        toast.error(
          "Não foi possível carregar o checklist. Verifique se a migração da revisão foi aplicada.",
        );
        setReviewChecks([]);
        setReviewHistory([]);
        setSavedChecks([]);
      } finally {
        if (requestId === reviewMetadataRequestIdRef.current) setReviewMetadataLoading(false);
      }
    },
    [fetchMetadata],
  );

  useEffect(() => {
    if (!selectedId) {
      reviewMetadataRequestIdRef.current += 1;
      setReviewMetadataLoading(false);
      setReviewChecks([]);
      setReviewHistory([]);
      setSavedChecks([]);
      return;
    }
    setConflict(false);
    void loadReviewMetadata(selectedId);
  }, [selectedId, loadReviewMetadata]);

  useEffect(() => {
    if (!initialized) return;
    let cancelled = false;
    setCriterionStatsLoading(true);
    setCriterionStatsError("");
    void fetchCriterionStats({
      data: {
        term: debouncedQuery,
        anos: filters.anos,
        provas: filters.provas,
        instituicoes: filters.instituicoes,
      },
    })
      .then((result) => {
        if (!cancelled) setCriterionStats(result as unknown as ReviewCriterionStats);
      })
      .catch((error) => {
        if (!cancelled) {
          console.error("Falha ao carregar contagens por critério:", error);
          setCriterionStatsError(
            "Não foi possível carregar os indicadores da Revisão Interna. Confira EXTERNAL_SUPABASE_URL e adicione DIGITALIZADOR_SUPABASE_SECRET_KEY nos Secrets do projeto Lovable.",
          );
        }
      })
      .finally(() => {
        if (!cancelled) setCriterionStatsLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [initialized, debouncedQuery, filters, reviewRefreshKey, fetchCriterionStats]);

  const ready =
    reviewChecks.length === REVIEW_CRITERIA.length &&
    !!question?.updated_at &&
    question.id === selectedId &&
    !reviewMetadataLoading &&
    !loadingQuestion &&
    !loadingList &&
    query === debouncedQuery &&
    REVIEW_CRITERIA.every(({ id }) =>
      reviewChecks.some((c) => c.question_id === selectedId && c.criterio === id),
    );

  const changeCheck = (
    id: ReviewCriterion,
    patch: Partial<Pick<ReviewCheck, "status" | "observacao">>,
  ) => {
    setReviewChecks((checks) => checks.map((c) => (c.criterio === id ? { ...c, ...patch } : c)));
  };

  const saveReview = async (advance: boolean) => {
    if (!ready || !dirty || conflict || saveInFlight.current || !question?.updated_at) return;
    saveInFlight.current = true;
    setSavingReview(true);
    try {
      const result = await saveChecklist({
        data: {
          questionId: question.id,
          questionVersion: question.updated_at,
          checks: reviewChecks.map(({ criterio, status, observacao, updated_at }) => ({
            criterio,
            status,
            observacao,
            updated_at,
          })),
        },
      });
      if (result.conflict) {
        setConflict(true);
        return;
      }
      const confirmed = result.checks as ReviewCheck[];
      if (
        confirmed.length !== REVIEW_CRITERIA.length ||
        !reviewChecks.every((draft) =>
          confirmed.some(
            (row) =>
              row.question_id === question.id &&
              row.criterio === draft.criterio &&
              row.status === draft.status &&
              row.observacao === draft.observacao,
          ),
        )
      ) {
        throw new Error("Resultados divergentes na releitura.");
      }
      setSavedChecks(confirmed);
      setReviewChecks(confirmed);
      setReviewHistory(result.history as ReviewHistoryEntry[]);
      preferredQueueIndex.current = selectedIndex;
      preferredQuestionId.current = advance ? "" : question.id;
      advanceAfterSave.current = advance;
      setReviewRefreshKey((key) => key + 1);
      toast.success("Revisão salva e conferida.");
    } catch (error) {
      console.error("Falha ao confirmar revisão:", error);
      toast.error("Não foi possível confirmar a revisão. O rascunho foi mantido.");
    } finally {
      saveInFlight.current = false;
      setSavingReview(false);
    }
  };

  const selectedIndex = items.findIndex((item) => item.id === selectedId);
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const position = page * PAGE_SIZE + Math.max(0, selectedIndex) + 1;
  const stats = {
    total: criterionStats.total,
    completed: criterionStats.completed,
    pending: criterionStats.pending,
    needsAdjustment: criterionStats.needsAdjustment,
  };
  const visibleStatusCounts =
    criterionFilter === "all"
      ? criterionStats.byStatus
      : criterionStats.byCriterion[criterionFilter];
  const openCountForSelection =
    criterionFilter === "all"
      ? criterionStats.pending
      : countReviewStatuses(criterionStats.byCriterion[criterionFilter], REVIEW_OPEN_STATUSES);
  const allCriteriaCount =
    criterionStatusFilter === "all_open"
      ? criterionStats.pending
      : criterionStats.byStatus[criterionStatusFilter];

  const navigateQuestion = (direction: -1 | 1) => {
    if (loadingList || !items.length) return;
    const nextIndex = selectedIndex + direction;
    if (nextIndex >= 0 && nextIndex < items.length) {
      setSelectedId(items[nextIndex].id);
      return;
    }
    if (direction > 0 && page + 1 < totalPages) {
      pendingPageDirection.current = "first";
      setPage((current) => current + 1);
    } else if (direction < 0 && page > 0) {
      pendingPageDirection.current = "last";
      setPage((current) => current - 1);
    }
  };

  const openEditor = () => {
    if (!question) return;
    const editableQuestion = {
      ...question,
      numero: question.numero ?? null,
      disciplina: question.area_geral,
      conteudo: question.conteudo_principal,
      tags: question.tags_livres,
      created_at: question.created_at ?? "",
    } as EditableQuestion;
    setEditingQuestion(editableQuestion);
    setEditDraft(toEditDraft(editableQuestion));
  };

  const closeQuestionEditor = () => {
    setEditingQuestion(null);
    setEditDraft(null);
  };

  const saveQuestionEdit = async () => {
    if (!editingQuestion || !editDraft) return;
    setSavingEdit(true);
    try {
      const questionPayload = editDraftToPayload(editDraft);
      const referencePayload = editReferenceToPayload(editDraft);
      const sharedGroupId = editingQuestion.grupo_id?.trim() ?? "";
      const hasSharedReference = Boolean(sharedGroupId);
      // The review stays mounted; update the item here and refresh its checklist after DB triggers run.
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const db = supabase as any;
      const { data, error } = await db
        .from("questions")
        .update({ ...questionPayload, ...(!hasSharedReference ? referencePayload : {}) })
        .eq("id", editingQuestion.id)
        .select("*")
        .single();
      if (error) {
        console.error("Falha ao salvar edição na Revisão Interna:", error);
        toast.error("Falha ao salvar edição.");
        return;
      }

      if (hasSharedReference) {
        const { error: referenceError } = await db
          .from("questions")
          .update(referencePayload)
          .eq("grupo_id", sharedGroupId);
        if (referenceError) {
          console.error("Falha ao atualizar referência compartilhada:", referenceError);
          toast.error(
            "A questão foi salva, mas a referência compartilhada não foi atualizada. Tente salvar novamente.",
          );
          return;
        }
      }

      const updated = normalizeQuestion({
        ...(data as Record<string, unknown>),
        ...(hasSharedReference ? referencePayload : {}),
      });
      if (selectedIdRef.current === editingQuestion.id) {
        setQuestion(updated);
        await loadReviewMetadata(editingQuestion.id);
      }
      setReviewRefreshKey((value) => value + 1);
      closeQuestionEditor();
      toast.success("Questão atualizada. Você continua na Revisão Interna.");
    } catch (error) {
      console.error("Falha ao salvar edição na Revisão Interna:", error);
      toast.error("Não foi possível salvar a questão.");
    } finally {
      setSavingEdit(false);
    }
  };

  const deleteEditedQuestion = async (id: string) => {
    if (!confirm("Excluir esta questão? Esta ação não pode ser desfeita.")) return;
    const { error } = await supabase.from("questions").delete().eq("id", id);
    if (error) {
      console.error("Falha ao excluir questão:", error);
      toast.error("Falha ao excluir questão.");
      return;
    }
    closeQuestionEditor();
    setQuestion(null);
    setReviewRefreshKey((value) => value + 1);
    toast.success("Questão excluída.");
  };

  const copyQuestion = async () => {
    if (!question) return;
    const packet = {
      id: question.id,
      tipo: question.tipo,
      prova: question.prova,
      instituicao: question.instituicao,
      ano: question.ano,
      numero: question.numero,
      caderno: question.caderno,
      modalidade: question.modalidade,
      grupo_id: question.grupo_id,
      fonte: question.fonte,
      referencia: {
        texto: question.referencia_texto,
        texto_apos: question.referencia_texto_apos,
        fonte: question.referencia_fonte,
        imagem: question.referencia_imagem,
        imagem_pos: question.referencia_imagem_pos,
        imagem_layout: question.referencia_imagem_layout,
        imagens_adicionais: question.referencia_imagens_extra,
      },
      enunciado: {
        texto: question.enunciado,
        imagem: question.enunciado_imagem,
        imagem_pos: question.enunciado_imagem_pos,
        imagem_layout: question.enunciado_imagem_layout,
        imagens_adicionais: question.enunciado_imagens_extra,
      },
      alternativas: question.alternativas,
      gabarito: question.resposta,
      classificacao: {
        area_geral: question.area_geral,
        conteudo_principal: question.conteudo_principal,
        subconteudo_principal: question.subconteudo_principal,
        conteudos_relacionados: question.conteudos_relacionados,
        tags: question.tags_livres,
        dificuldade: question.dificuldade,
      },
      observacoes: question.observacoes,
      imagem_original_url: question.imagem_original_url,
      tem_equacao: question.tem_equacao,
      tem_imagem: question.tem_imagem,
      created_at: question.created_at,
      updated_at: question.updated_at,
      revisao_interna: {
        criterios: REVIEW_CRITERIA.map(({ id, label }) => {
          const check = reviewChecks.find((item) => item.criterio === id);
          return {
            criterio: label,
            status: check?.status ?? "pendente",
            status_label: check ? REVIEW_STATUS_LABELS[check.status] : "Pendente",
            observacao: check?.observacao ?? "",
          };
        }),
        historico_recente: reviewHistory.slice(0, 30).map((event) => ({
          criterio:
            REVIEW_CRITERIA.find((item) => item.id === event.criterio)?.label ?? event.criterio,
          de: event.status_anterior ? REVIEW_STATUS_LABELS[event.status_anterior] : null,
          para: REVIEW_STATUS_LABELS[event.status_novo],
          motivo: event.motivo,
          observacao: event.observacao,
          em: event.changed_at,
        })),
      },
    };
    try {
      await navigator.clipboard.writeText(JSON.stringify(packet, null, 2));
      setCopied(true);
      toast.success("Dados completos copiados. Cole-os na conversa de revisão.");
      window.setTimeout(() => setCopied(false), 1800);
    } catch (error) {
      console.error("Falha ao copiar questão:", error);
      toast.error("Não foi possível copiar os dados desta questão.");
    }
  };

  const clearFilters = () => {
    setQuery("");
    setFilters(EMPTY_FILTERS);
  };

  return (
    <AppLayout>
      <div className="wd-page-frame max-w-[1500px] space-y-4">
        <PageHeader>
          <div>
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <ClipboardCheck className="size-4 text-primary" />
              <span>Ferramenta interna</span>
            </div>
            <h1
              data-wd-type="page-title"
              className="mt-1 text-xl font-semibold tracking-tight sm:text-2xl"
            >
              Revisão de questões
            </h1>
            <p className="text-sm text-muted-foreground">
              Encontre uma questão, confira o registro completo e edite pelo fluxo normal do
              sistema.
            </p>
          </div>
          <PageActions label="Ações da revisão interna">
            <ReviewBatchDialog
              items={items}
              selectedId={selectedId}
              disabled={holdSelection || loadingList || query !== debouncedQuery}
              onConfirmed={() => {
                setReviewRefreshKey((n) => n + 1);
                if (selectedId) void loadReviewMetadata(selectedId);
              }}
              preview={(row, index, total) => {
                const q = normalizeQuestion(row);
                const ref = getReferenceContent(q);
                return (
                  <QuestionPreviewContent
                    question={q}
                    itemIndex={index}
                    itemCount={total}
                    referenceText={ref.text}
                    referenceImages={ref.images}
                    referenceSource={q.referencia_fonte}
                    questionNumberPosition="top"
                  />
                );
              }}
            />
            <Button asChild variant="outline" className="gap-2">
              <a href="/questoes">
                <ArrowLeft className="size-4" /> Voltar às questões salvas
              </a>
            </Button>
          </PageActions>
        </PageHeader>

        <section
          data-review-summary=""
          className="grid wd-grid-card sm:grid-cols-2 xl:grid-cols-4"
          aria-label="Resumo das revisões"
        >
          <ReviewStat label="Questões no recorte" value={stats.total} />
          <ReviewStat label="Conferidas por completo" value={stats.completed} />
          <ReviewStat label="Pendentes" value={stats.pending} />
          <ReviewStat label="Precisam de ajuste" value={stats.needsAdjustment} />
        </section>
        {criterionStatsError && (
          <p
            role="alert"
            className="rounded-lg border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
          >
            {criterionStatsError}
          </p>
        )}

        <section
          inert={holdSelection}
          className="space-y-3 rounded-xl border bg-card p-3"
          aria-label="Filtros da revisão"
        >
          <div
            className="flex flex-wrap items-center gap-2"
            role="tablist"
            aria-label="Fila de revisão"
          >
            <Button
              type="button"
              size="sm"
              variant={queueMode === "pending" ? "default" : "outline"}
              onClick={() => setQueueMode("pending")}
            >
              Pendentes ({stats.pending})
            </Button>
            <Button
              type="button"
              size="sm"
              variant={queueMode === "needs_adjustment" ? "default" : "outline"}
              onClick={() => setQueueMode("needs_adjustment")}
            >
              Precisam de ajuste ({stats.needsAdjustment})
            </Button>
            <Button
              type="button"
              size="sm"
              variant={queueMode === "completed" ? "default" : "outline"}
              onClick={() => setQueueMode("completed")}
            >
              Conferidas ({stats.completed})
            </Button>
            <Button
              type="button"
              size="sm"
              variant={queueMode === "all" ? "default" : "outline"}
              onClick={() => setQueueMode("all")}
            >
              Todas ({stats.total})
            </Button>
            <span className="text-xs text-muted-foreground">
              {queueMode === "pending"
                ? "Inclui questões com pelo menos um critério ainda pendente."
                : queueMode === "needs_adjustment"
                  ? "Sem critérios pendentes, mas com ajuste, dúvida ou ajuste aguardando conferência."
                  : queueMode === "completed"
                    ? "Todos os critérios estão conferidos — OK ou marcados como não aplicáveis."
                    : "Todas as questões do recorte, em qualquer estado da revisão."}
            </span>
          </div>
          {queueMode === "pending" && (
            <details className="group rounded-lg border bg-background px-3 py-2" open>
              <summary className="flex cursor-pointer list-none items-center justify-between gap-3 [&::-webkit-details-marker]:hidden">
                <div>
                  <p className="font-medium">Pendências por critério</p>
                  <p className="text-xs text-muted-foreground">
                    {criterionStatsLoading
                      ? "Atualizando contagens…"
                      : `Contagens do recorte atual: ${criterionStats.pending} questões pendentes.`}
                  </p>
                </div>
                <ChevronDown className="size-4 shrink-0 text-muted-foreground transition-transform group-open:rotate-180" />
              </summary>
              <div className="mt-3 space-y-3 border-t pt-3">
                <div className="space-y-2">
                  <p className="text-xs font-medium text-muted-foreground">Critério</p>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      size="sm"
                      variant={criterionFilter === "all" ? "default" : "outline"}
                      aria-pressed={criterionFilter === "all"}
                      disabled={criterionStatsLoading}
                      onClick={() => setCriterionFilter("all")}
                      className="gap-2"
                    >
                      Todos os critérios{" "}
                      <span className="rounded-full bg-background/20 px-2 py-0.5 text-xs">
                        {allCriteriaCount}
                      </span>
                    </Button>
                    {REVIEW_CRITERIA.map(({ id, label }) => {
                      const count =
                        criterionStatusFilter === "all_open"
                          ? countReviewStatuses(
                              criterionStats.byCriterion[id],
                              REVIEW_OPEN_STATUSES,
                            )
                          : criterionStats.byCriterion[id][criterionStatusFilter];
                      return (
                        <Button
                          key={id}
                          type="button"
                          size="sm"
                          variant={criterionFilter === id ? "default" : "outline"}
                          aria-pressed={criterionFilter === id}
                          disabled={criterionStatsLoading}
                          onClick={() =>
                            setCriterionFilter((current) => (current === id ? "all" : id))
                          }
                          className="gap-2"
                        >
                          {label}{" "}
                          <span className="rounded-full bg-background/20 px-2 py-0.5 text-xs">
                            {count}
                          </span>
                        </Button>
                      );
                    })}
                  </div>
                </div>
                <div className="space-y-2 border-t pt-3">
                  <p className="text-xs font-medium text-muted-foreground">Situação do critério</p>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      type="button"
                      size="sm"
                      variant={criterionStatusFilter === "all_open" ? "default" : "outline"}
                      aria-pressed={criterionStatusFilter === "all_open"}
                      disabled={criterionStatsLoading}
                      onClick={() => setCriterionStatusFilter("all_open")}
                      className="gap-2"
                    >
                      Qualquer pendência{" "}
                      <span className="rounded-full bg-background/20 px-2 py-0.5 text-xs">
                        {openCountForSelection}
                      </span>
                    </Button>
                    {REVIEW_OPEN_STATUS_FILTERS.map(({ value, label }) => (
                      <Button
                        key={value}
                        type="button"
                        size="sm"
                        variant={criterionStatusFilter === value ? "default" : "outline"}
                        aria-pressed={criterionStatusFilter === value}
                        disabled={criterionStatsLoading}
                        onClick={() =>
                          setCriterionStatusFilter((current) =>
                            current === value ? "all_open" : value,
                          )
                        }
                        className="gap-2"
                      >
                        {label}{" "}
                        <span className="rounded-full bg-background/20 px-2 py-0.5 text-xs">
                          {visibleStatusCounts[value]}
                        </span>
                      </Button>
                    ))}
                  </div>
                </div>
                <p className="text-xs text-muted-foreground">
                  A contagem segue a busca e os filtros de ano, prova e instituição. Uma questão
                  pode aparecer em mais de uma situação se critérios diferentes tiverem estados
                  distintos.
                </p>
              </div>
            </details>
          )}
          <div className="relative">
            <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              className="pl-9"
              placeholder="Buscar no texto-base, enunciado ou fonte..."
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              aria-label="Buscar questões para revisão"
            />
          </div>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_1fr_auto]">
            <CatalogMultiSelect
              values={filters.anos}
              onChange={(anos) => setFilters((current) => ({ ...current, anos }))}
              options={years}
              placeholder="Todos os anos"
              emptyHint="Nenhum ano encontrado."
            />
            <CatalogMultiSelect
              values={filters.provas}
              onChange={(provas) => setFilters((current) => ({ ...current, provas }))}
              options={tests}
              placeholder="Todas as provas"
              emptyHint="Nenhuma prova cadastrada."
            />
            <CatalogMultiSelect
              values={filters.instituicoes}
              onChange={(instituicoes) => setFilters((current) => ({ ...current, instituicoes }))}
              options={institutions}
              placeholder="Todas as instituições"
              emptyHint="Nenhuma instituição cadastrada."
            />
            <Button
              type="button"
              variant="outline"
              onClick={clearFilters}
              disabled={
                !query &&
                !filters.anos.length &&
                !filters.provas.length &&
                !filters.instituicoes.length
              }
              className="gap-2"
            >
              <X className="size-4" /> Limpar
            </Button>
          </div>
          <div className="flex flex-wrap items-center justify-between gap-2 border-t pt-2 text-sm text-muted-foreground">
            <p>{queueCountLabel(queueMode, total)}</p>
            <p>
              Página {Math.min(page + 1, totalPages)} de {totalPages}
            </p>
          </div>
        </section>

        <div
          data-review-workspace=""
          className="grid wd-grid-panel xl:grid-cols-[minmax(250px,300px)_minmax(0,1.2fr)_minmax(320px,0.8fr)]"
        >
          <aside
            inert={holdSelection}
            aria-label="Fila de questões"
            className="wd-review-queue flex min-w-0 flex-col overflow-hidden rounded-xl border bg-card"
          >
            <div className="border-b px-4 py-3">
              <h2 className="font-semibold text-base">Fila</h2>
              <p className="text-xs text-muted-foreground">
                {queueMode === "pending"
                  ? "Questões com pelo menos um critério pendente."
                  : queueMode === "needs_adjustment"
                    ? "Questões sem critérios pendentes que precisam de ajuste, esclarecimento ou conferência."
                    : queueMode === "completed"
                      ? "Questões com todos os critérios concluídos."
                      : "Todas as questões do recorte, em qualquer estado."}
              </p>
            </div>
            <div className="wd-review-list min-h-0 flex-1 overflow-y-auto p-2">
              {loadingList && items.length === 0 ? (
                <div className="flex justify-center py-12">
                  <Loader2 className="size-5 animate-spin text-muted-foreground" />
                </div>
              ) : items.length === 0 ? (
                <p className="px-3 py-10 text-center text-sm text-muted-foreground">
                  Nenhuma questão encontrada com esses filtros.
                </p>
              ) : (
                <div className="space-y-1">
                  {items.map((item, index) => {
                    const active = item.id === selectedId;
                    const source =
                      [item.prova, item.instituicao, item.ano].filter(Boolean).join(" · ") ||
                      "Fonte não informada";
                    const excerpt = plainText(item.enunciado).slice(0, 150);
                    return (
                      <div
                        key={item.id}
                        className={
                          "rounded-lg border transition-colors " +
                          (active
                            ? "border-primary bg-primary/10"
                            : "border-transparent hover:border-border hover:bg-muted/60")
                        }
                      >
                        <div className="flex items-start gap-1 p-2">
                          <button
                            type="button"
                            onClick={() => setSelectedId(item.id)}
                            aria-current={active ? "true" : undefined}
                            className="min-w-0 flex-1 rounded-md px-1 py-1 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <span className="text-xs font-medium text-muted-foreground">
                                {source}
                              </span>
                              <span className="shrink-0 text-xs text-muted-foreground">
                                {item.numero
                                  ? "Q" + item.numero
                                  : "#" + (page * PAGE_SIZE + index + 1)}
                              </span>
                            </div>
                            <p className="mt-1 line-clamp-3 text-sm text-foreground">
                              {excerpt || "Enunciado não preenchido."}
                            </p>
                            <div className="mt-2 flex flex-wrap gap-1.5 text-meta text-muted-foreground">
                              <span>
                                {item.completed_criteria}/{item.total_criteria} critérios concluídos
                              </span>
                              {item.pending_criteria > 0 && (
                                <span>· {item.pending_criteria} pendentes</span>
                              )}
                              {item.attention_criteria > 0 && (
                                <span className="text-warning">
                                  · {item.attention_criteria} precisam de atenção
                                </span>
                              )}
                              {item.adjustment_count > 0 && (
                                <span className="text-primary">
                                  · {item.adjustment_count} ajuste(s) após revisão
                                </span>
                              )}
                            </div>
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
            <div className="flex items-center justify-between border-t p-2">
              <Button
                type="button"
                size="sm"
                variant="ghost"
                disabled={loadingList || page === 0 || !items.length}
                onClick={() => {
                  pendingPageDirection.current = "last";
                  setPage((current) => Math.max(0, current - 1));
                }}
              >
                Página anterior
              </Button>
              <Button
                type="button"
                size="sm"
                variant="ghost"
                disabled={loadingList || page + 1 >= totalPages || !items.length}
                onClick={() => {
                  pendingPageDirection.current = "first";
                  setPage((current) => current + 1);
                }}
              >
                Próxima página
              </Button>
            </div>
          </aside>

          <section aria-label="Questão em revisão" className="min-w-0 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border bg-card p-3">
              <div className="flex items-center gap-2">
                <Button
                  type="button"
                  size="icon"
                  variant="outline"
                  aria-label="Questão anterior"
                  title="Questão anterior"
                  onClick={() => navigateQuestion(-1)}
                  disabled={
                    holdSelection ||
                    !selectedId ||
                    loadingList ||
                    (selectedIndex === 0 && page === 0)
                  }
                >
                  <ArrowLeft className="size-4" />
                </Button>
                <Button
                  type="button"
                  size="icon"
                  variant="outline"
                  aria-label="Próxima questão"
                  title="Próxima questão"
                  onClick={() => navigateQuestion(1)}
                  disabled={
                    holdSelection ||
                    !selectedId ||
                    loadingList ||
                    (selectedIndex === items.length - 1 && page + 1 >= totalPages)
                  }
                >
                  <ArrowRight className="size-4" />
                </Button>
                <span className="text-sm text-muted-foreground">
                  {selectedId ? "Questão " + position + " de " + total : "Selecione uma questão"}
                </span>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => void copyQuestion()}
                  disabled={holdSelection || !ready}
                  className="gap-2"
                >
                  {copied ? <ClipboardCheck className="size-4" /> : <Copy className="size-4" />}
                  Copiar para o ChatGPT
                </Button>
                <Button
                  type="button"
                  onClick={openEditor}
                  disabled={holdSelection || !ready}
                  className="gap-2"
                >
                  <Pencil className="size-4" /> Editar questão
                </Button>
              </div>
            </div>

            {loadingQuestion ? (
              <div className="flex min-h-[300px] items-center justify-center rounded-xl border bg-card">
                <Loader2 className="size-6 animate-spin text-muted-foreground" />
                <span className="ml-2 text-sm text-muted-foreground">
                  Carregando questão completa...
                </span>
              </div>
            ) : question ? (
              <>
                <QuestionPreviewContent
                  question={question}
                  itemIndex={Math.max(0, position - 1)}
                  itemCount={total}
                  referenceText={getReferenceContent(question).text}
                  referenceImages={getReferenceContent(question).images}
                  referenceSource={question.referencia_fonte}
                  questionNumberPosition="top"
                />
                <section
                  className="grid gap-3 rounded-xl border bg-card p-4 sm:grid-cols-2"
                  aria-label="Dados de conteúdos e origem"
                >
                  <MetadataGroup title="Origem">
                    <Metadata label="Prova" value={question.prova} />
                    <Metadata label="Instituição" value={question.instituicao} />
                    <Metadata label="Ano" value={question.ano} />
                    <Metadata label="Modalidade" value={question.modalidade} />
                    <Metadata label="Caderno" value={question.caderno} />
                    <Metadata label="Número" value={question.numero} />
                    <Metadata label="Fonte" value={question.fonte} />
                    <Metadata label="Dificuldade" value={question.dificuldade} />
                  </MetadataGroup>
                  <MetadataGroup title="Conteúdos e tags">
                    <Metadata label="Área geral" value={question.area_geral} />
                    <Metadata label="Conteúdo principal" value={question.conteudo_principal} />
                    <Metadata
                      label="Subconteúdo principal"
                      value={question.subconteudo_principal}
                    />
                    <Metadata
                      label="Conteúdos relacionados"
                      value={question.conteudos_relacionados.join(", ")}
                    />
                    <Metadata label="Tags" value={question.tags_livres.join(", ")} />
                    <Metadata label="Tem equação" value={question.tem_equacao ? "Sim" : "Não"} />
                  </MetadataGroup>
                  <div className="sm:col-span-2">
                    <MetadataGroup title="Observações">
                      <p className="min-h-10 whitespace-pre-wrap text-sm text-muted-foreground">
                        {question.observacoes?.trim() || "—"}
                      </p>
                    </MetadataGroup>
                  </div>
                </section>

                <details className="rounded-xl border bg-card p-4">
                  <summary className="cursor-pointer font-semibold">
                    Histórico desta questão ({reviewHistory.length}
                    {reviewHistory.length === 60 ? "+" : ""})
                  </summary>
                  {reviewHistory.length === 0 ? (
                    <p className="mt-3 text-sm text-muted-foreground">
                      Ainda não há alterações de checklist registradas.
                    </p>
                  ) : (
                    <ol className="mt-3 space-y-2">
                      {reviewHistory.map((event) => (
                        <li key={event.id} className="rounded-md bg-muted/40 px-3 py-2 text-sm">
                          <div className="flex flex-wrap items-baseline justify-between gap-2">
                            <span className="font-medium">
                              {REVIEW_CRITERIA.find((item) => item.id === event.criterio)?.label ??
                                event.criterio}
                              {event.status_anterior
                                ? " · " + REVIEW_STATUS_LABELS[event.status_anterior]
                                : ""}
                              {" → " + REVIEW_STATUS_LABELS[event.status_novo]}
                            </span>
                            <time className="text-xs text-muted-foreground">
                              {formatReviewDate(event.changed_at)}
                            </time>
                          </div>
                          <p className="mt-1 text-xs text-muted-foreground">
                            {event.motivo === "questao_editada"
                              ? "Edição da questão"
                              : "Atualização do checklist"}
                            {event.observacao ? " · " + event.observacao : ""}
                          </p>
                        </li>
                      ))}
                    </ol>
                  )}
                </details>
              </>
            ) : (
              <div className="flex min-h-[300px] items-center justify-center rounded-xl border border-dashed bg-card p-8 text-center text-sm text-muted-foreground">
                Escolha uma questão na fila para conferir o registro completo: texto-base,
                enunciado, alternativas, gabarito, dados da prova, conteúdos e tags.
              </div>
            )}
          </section>

          <aside
            className="wd-review-panel min-w-0 space-y-3"
            aria-label="Painel de revisão"
          >
            <QuestionReviewPdfPanel
              question={question?.id === selectedId ? question : null}
              open={pdfExpanded}
              onOpenChange={setPdfExpanded}
            />
            {question ? (
              <section
                className="space-y-3 rounded-xl border bg-card p-4"
                aria-label="Checklist de revisão"
              >
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div>
                    <h2 className="font-semibold text-base">Checklist da questão</h2>
                    <p className="text-xs text-muted-foreground">
                      Escolha cada resultado e salve o conjunto. N/A significa não se aplica.
                    </p>
                  </div>
                  <span className="text-xs text-muted-foreground">
                    {
                      reviewChecks.filter(
                        (check) =>
                          check.status === "conferido_ok" || check.status === "nao_se_aplica",
                      ).length
                    }
                    /8 concluídos
                  </span>
                </div>
                {reviewMetadataLoading ? (
                  <div className="flex items-center gap-2 py-4 text-sm text-muted-foreground">
                    <Loader2 className="size-4 animate-spin" /> Carregando checklist e histórico...
                  </div>
                ) : (
                  <>
                    {conflict && (
                      <p role="alert" className="text-sm text-destructive">
                        A questão ou a revisão mudou. Copie suas notas antes de descartar e
                        recarregar.
                      </p>
                    )}
                    {!ready && !loadingList && !loadingQuestion && query === debouncedQuery && (
                      <p role="alert">
                        Questão sem versão ou checklist incompleto. Recarregue a página.
                      </p>
                    )}
                    <fieldset disabled={!ready || savingReview} className="min-w-0 divide-y">
                      {REVIEW_CRITERIA.map(({ id, label }) => {
                        const check = reviewChecks.find((item) => item.criterio === id);
                        if (!check) return null;
                        return (
                          <div key={id} data-criterion={id} className="space-y-1.5 py-2">
                            <div className="flex flex-wrap items-center justify-between gap-1">
                              <span className="text-sm font-medium">{label}</span>
                              <span
                                className="text-meta text-muted-foreground"
                                title={formatReviewDate(check.updated_at)}
                              >
                                {REVIEW_STATUS_LABELS[check.status]}
                              </span>
                            </div>
                            <div
                              role="group"
                              aria-label={"Estado de revisão: " + label}
                              className="grid grid-cols-4 gap-1"
                            >
                              {REVIEW_CHOICES.map(({ value, short }) => (
                                <Button
                                  key={value}
                                  type="button"
                                  size="sm"
                                  data-status={value}
                                  title={REVIEW_STATUS_LABELS[value]}
                                  aria-label={label + " — " + REVIEW_STATUS_LABELS[value]}
                                  disabled={conflict}
                                  aria-pressed={check.status === value}
                                  variant={check.status === value ? "default" : "outline"}
                                  className="h-8 min-w-0 px-1 text-xs"
                                  onClick={() => changeCheck(id, { status: value })}
                                >
                                  {short}
                                </Button>
                              ))}
                            </div>
                            <Input
                              className="h-8"
                              readOnly={conflict}
                              maxLength={5000}
                              value={check.observacao}
                              placeholder={
                                check.status === "duvida"
                                  ? "Descreva a dúvida..."
                                  : "Anotação interna"
                              }
                              aria-label={"Anotação interna: " + label}
                              onChange={(event) =>
                                changeCheck(id, { observacao: event.target.value })
                              }
                            />
                          </div>
                        );
                      })}
                    </fieldset>
                    <div className="wd-review-actions sticky bottom-0 flex flex-wrap gap-2 border-t bg-card py-2">
                      {dirty && (
                        <p role="status" className="w-full text-xs">
                          Alterações ainda não salvas
                        </p>
                      )}
                      <Button
                        size="sm"
                        disabled={!ready || !dirty || savingReview || conflict}
                        onClick={() => void saveReview(false)}
                      >
                        {savingReview ? "Salvando…" : "Salvar"}
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={!ready || !dirty || savingReview || conflict}
                        onClick={() => void saveReview(true)}
                      >
                        Salvar e avançar
                      </Button>
                      <Button
                        size="sm"
                        variant="ghost"
                        disabled={!dirty || savingReview}
                        onClick={() => {
                          if (conflict) {
                            if (window.confirm("Descartar o rascunho e recarregar a questão?")) {
                              setReviewChecks(savedChecks);
                              setConflict(false);
                              setSelectedId("");
                              preferredQuestionId.current = selectedId;
                              setReviewRefreshKey((key) => key + 1);
                            }
                          } else setReviewChecks(savedChecks);
                        }}
                      >
                        {conflict ? "Descartar e recarregar" : "Descartar"}
                      </Button>
                    </div>
                  </>
                )}
              </section>
            ) : (
              <section
                className="flex min-h-32 flex-col justify-center rounded-xl border bg-card p-4"
                aria-label="Checklist de revisão"
              >
                <h2 className="font-semibold text-base">Checklist da questão</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  {loadingQuestion
                    ? "Carregando questão e checklist..."
                    : "Selecione uma questão na fila para exibir o checklist."}
                </p>
              </section>
            )}
          </aside>
        </div>
      </div>
      <EditQuestionDialog
        question={editingQuestion}
        draft={editDraft}
        saving={savingEdit}
        areas={areas}
        conteudos={contents}
        subconteudos={subcontents}
        relacionados={relatedContents}
        tags={tags}
        provas={tests}
        instituicoes={institutions}
        onDraftChange={setEditDraft}
        onClose={closeQuestionEditor}
        onSave={saveQuestionEdit}
        onDelete={deleteEditedQuestion}
      />
    </AppLayout>
  );
}

function ReviewStat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-xl border bg-card px-4 py-3">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-2xl font-semibold tabular-nums">{value}</p>
    </div>
  );
}

function formatReviewDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : new Intl.DateTimeFormat("pt-BR", { dateStyle: "short", timeStyle: "short" }).format(date);
}

function MetadataGroup({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="rounded-lg border bg-muted/20 p-3">
      <h3 className="mb-2 text-sm font-semibold">{title}</h3>
      <div className="space-y-1">{children}</div>
    </section>
  );
}

function Metadata({ label, value }: { label: string; value: string | null | undefined }) {
  return (
    <p className="break-words text-sm">
      <span className="font-medium">{label}: </span>
      <span className="text-muted-foreground">{value?.trim() || "—"}</span>
    </p>
  );
}

function getReferenceContent(question: ReviewQuestion) {
  return legacyReferenceToContent({
    text: question.referencia_texto ?? "",
    textAfter: question.referencia_texto_apos,
    mainImage: question.referencia_imagem,
    mainPos: question.referencia_imagem_pos,
    mainLayout: question.referencia_imagem_layout,
    extras: question.referencia_imagens_extra,
  });
}

function normalizeListItem(row: Partial<ReviewListItem>): ReviewListItem {
  return {
    id: String(row.id ?? ""),
    numero: row.numero ?? null,
    ano: row.ano ?? null,
    prova: row.prova ?? null,
    instituicao: row.instituicao ?? null,
    enunciado: row.enunciado ?? "",
    area_geral: row.area_geral ?? null,
    conteudo_principal: row.conteudo_principal ?? null,
    subconteudo_principal: row.subconteudo_principal ?? null,
    grupo_id: row.grupo_id ?? null,
    total_criteria: Number(row.total_criteria ?? 8),
    completed_criteria: Number(row.completed_criteria ?? 0),
    pending_criteria: Number(row.pending_criteria ?? 8),
    attention_criteria: Number(row.attention_criteria ?? 0),
    is_complete: Boolean(row.is_complete),
    adjustment_count: Number(row.adjustment_count ?? 0),
    last_adjustment_at: row.last_adjustment_at ?? null,
  };
}

function normalizeQuestion(row: Record<string, unknown>): ReviewQuestion {
  const alternatives = Array.isArray(row.alternativas)
    ? row.alternativas.flatMap((value) => {
        if (!value || typeof value !== "object") return [];
        const item = value as Record<string, unknown>;
        return [
          {
            letra: typeof item.letra === "string" ? item.letra : "",
            texto: typeof item.texto === "string" ? item.texto : "",
            imagem: typeof item.imagem === "string" ? item.imagem : null,
            imagem_pendente: item.imagem_pendente === true,
          },
        ];
      })
    : [];
  const stringList = (value: unknown) =>
    Array.isArray(value) ? value.flatMap((item) => (typeof item === "string" ? [item] : [])) : [];
  const layout = (value: unknown): ImagePlacementLayout | null =>
    value && typeof value === "object" && !Array.isArray(value)
      ? (value as ImagePlacementLayout)
      : null;
  const nullable = (value: unknown): string | null => (typeof value === "string" ? value : null);

  return {
    id: typeof row.id === "string" ? row.id : "",
    numero: nullable(row.numero),
    tipo: typeof row.tipo === "string" ? row.tipo : "multipla_escolha",
    enunciado: typeof row.enunciado === "string" ? row.enunciado : "",
    alternativas: alternatives,
    resposta: nullable(row.resposta),
    fonte: nullable(row.fonte),
    enunciado_imagem: nullable(row.enunciado_imagem),
    enunciado_imagem_pos: nullable(row.enunciado_imagem_pos),
    enunciado_imagem_layout: layout(row.enunciado_imagem_layout),
    enunciado_imagens_extra: normalizeExtraImages(row.enunciado_imagens_extra),
    ano: nullable(row.ano),
    caderno: nullable(row.caderno),
    modalidade: nullable(row.modalidade),
    prova: nullable(row.prova),
    instituicao: nullable(row.instituicao),
    area_geral: nullable(row.area_geral) ?? nullable(row.disciplina),
    conteudo_principal: nullable(row.conteudo_principal) ?? nullable(row.conteudo),
    subconteudo_principal: nullable(row.subconteudo_principal),
    conteudos_relacionados: stringList(row.conteudos_relacionados),
    tags_livres: stringList(row.tags_livres).length
      ? stringList(row.tags_livres)
      : stringList(row.tags),
    dificuldade: nullable(row.dificuldade),
    observacoes: nullable(row.observacoes),
    referencia_texto: nullable(row.referencia_texto),
    referencia_texto_apos: nullable(row.referencia_texto_apos),
    referencia_fonte: nullable(row.referencia_fonte),
    referencia_imagem: nullable(row.referencia_imagem),
    referencia_imagem_pos: nullable(row.referencia_imagem_pos),
    referencia_imagem_layout: layout(row.referencia_imagem_layout),
    referencia_imagens_extra: normalizeExtraImages(row.referencia_imagens_extra),
    imagem_original_url: nullable(row.imagem_original_url),
    grupo_id: nullable(row.grupo_id),
    tem_equacao: Boolean(row.tem_equacao),
    tem_imagem: Boolean(row.tem_imagem),
    created_at: nullable(row.created_at),
    updated_at: nullable(row.updated_at),
  };
}

function plainText(value: string): string {
  return value
    .replace(/<[^>]*>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

function stringArray(value: unknown): string[] {
  return Array.isArray(value)
    ? value.filter((item): item is string => typeof item === "string")
    : [];
}

function countReviewStatuses(
  counts: Partial<Record<ReviewStatus, number>>,
  statuses: readonly ReviewStatus[],
) {
  return statuses.reduce((total, status) => total + (counts[status] ?? 0), 0);
}

function isReviewQueueMode(value: unknown): value is ReviewQueueMode {
  return (
    value === "pending" || value === "needs_adjustment" || value === "completed" || value === "all"
  );
}

function isReviewCriterionFilter(value: unknown): value is ReviewCriterionFilter {
  return (
    value === "all" ||
    (typeof value === "string" && REVIEW_CRITERIA.some((criterion) => criterion.id === value))
  );
}

function isReviewCriterionStatusFilter(value: unknown): value is ReviewCriterionStatusFilter {
  return value === "all_open" || REVIEW_OPEN_STATUSES.includes(value as ReviewOpenStatus);
}

function queueCountLabel(mode: ReviewQueueMode, count: number) {
  const noun = count === 1 ? "questão" : "questões";
  if (mode === "pending") return `${count} ${noun} pendente${count === 1 ? "" : "s"}`;
  if (mode === "needs_adjustment")
    return `${count} ${noun} que ${count === 1 ? "precisa" : "precisam"} de ajuste`;
  if (mode === "completed")
    return `${count} ${noun} conferida${count === 1 ? "" : "s"} por completo`;
  return `${count} ${noun} encontrada${count === 1 ? "" : "s"}`;
}

function useDebouncedValue(value: string, delay: number) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = window.setTimeout(() => setDebounced(value), delay);
    return () => window.clearTimeout(timer);
  }, [value, delay]);
  return debounced;
}
