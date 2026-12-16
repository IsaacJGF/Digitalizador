// Run from the repository root with jsdom, esbuild, React and Testing Library.
// Exercise the real route component with local doubles for navigation, UI primitives and I/O.
const { createRequire } = require("node:module");
const { JSDOM } = require("jsdom"),
  assert = require("node:assert/strict");
const dom = new JSDOM("<body/>", { url: "https://local.test" });
for (const k of [
  "document",
  "window",
  "HTMLElement",
  "Node",
  "MutationObserver",
  "sessionStorage",
  "localStorage",
  "Event",
])
  global[k] = dom.window[k];
const React = require("react"),
  { render, screen, fireEvent, waitFor } = require("@testing-library/react");
const stamp = "2026-01-01T10:30:00.000001+00:00";
const items = ["multipla_escolha", "numerica", "certo_errado", "discursiva"].map((tipo, i) => ({
  tipo,
  id: "q" + i,
  numero: String(i + 1),
  updated_at: stamp,
  caderno: i === 0 ? "Azul" : null,
  modalidade: i === 0 ? "Regular" : null,
  grupo_id: "grupo-" + i,
  prova: i ? "PAS" : "ENEM",
  enunciado: "Questão " + i,
}));
let calls = [],
  mode = "success",
  queue = items,
  loads = 0,
  stats = 0;
const db = {
  from() {
    return this;
  },
  select() {
    return this;
  },
  not() {
    return this;
  },
  order() {
    return this;
  },
  limit() {
    return this;
  },
  eq(_, id) {
    return { single: async () => ({ data: items.find((q) => q.id === id) }) };
  },
  data: [],
};
global.api = {
  supabase: db,
  listReviewQueue: async () => {
    loads++;
    return { rows: queue, count: queue.length };
  },
  getReviewMetadata: async ({ data }) => ({
    history: [],
    checks: [
      "texto_base",
      "enunciado",
      "alternativas",
      "gabarito",
      "imagens",
      "formatacao",
      "dados_prova",
      "classificacao",
    ].map((criterio) => ({
      criterio,
      question_id: data.questionId,
      status: "pendente",
      observacao: "",
      updated_at: stamp,
    })),
  }),
  getReviewCriterionStats: async () => {
    stats++;
    return {
      total: 4,
      pending: 4,
      completed: 0,
      needsAdjustment: 0,
      byStatus: {},
      byCriterion: new Proxy({}, { get: () => ({}) }),
    };
  },
  saveReviewChecklist: async ({ data }) => {
    calls.push(data);
    if (mode === "conflict") return { conflict: true };
    if (mode === "error") throw Error("simulated");
    queue = queue.filter((q) => q.id !== data.questionId);
    return {
      history: [],
      checks: data.checks.map((c) => ({ ...c, question_id: data.questionId })),
    };
  },
};
(async () => {
  const bundle = await require("esbuild").build({
    entryPoints: ["src/routes/revisao-interna.tsx"],
    write: false,
    jsx: "automatic",
    bundle: true,
    platform: "node",
    external: ["react", "react/jsx-runtime"],
    plugins: [
      {
        name: "mock",
        setup(b) {
          b.onResolve({ filter: /^(@\/|@tanstack|sonner|lucide-react)/ }, (a) => ({
            path: a.path,
            namespace: "m",
          }));
          b.onLoad({ filter: /.*/, namespace: "m" }, () => ({
            contents: `const React=require('react');module.exports=new Proxy({...global.api,...Object.fromEntries("ReviewBatchDialog ArrowLeft ArrowRight ChevronDown ClipboardCheck Copy Loader2 Pencil Search X CatalogMultiSelect QuestionReviewPdfPanel EditQuestionDialog".split(" ").map(k=>[k,()=>null])), createFileRoute:()=>o=>o,useServerFn:f=>f,useBlocker:()=>{},toast:{error:()=>{},success:()=>{}},legacyReferenceToContent:()=>({}),normalizeExtraImages:()=>[],Button:({asChild,variant,size,...p})=>asChild?p.children:React.createElement('button',p),Input:'input',AppLayout:'div',QuestionPreviewContent:({question})=>React.createElement('div',{'data-testid':'current'},question.id)},{get:(o,k)=>o[k]??(()=>null)})`,
          }));
        },
      },
    ],
  });
  const app = { exports: {} };
  new Function("module", "require", bundle.outputFiles[0].text)(app, createRequire(__filename));
  render(React.createElement(app.exports.Route.component));
  const click = (x) => fireEvent.click(screen.getByText(x));
  const getNote = () => screen.getByLabelText("Anotação interna: Enunciado");
  await waitFor(() => assert.equal(getNote().disabled, false));
  assert.ok(screen.getByText("Azul"));
  assert.ok(screen.getByText("Regular"));
  let packet;
  Object.defineProperty(global.navigator, "clipboard", {
    value: {
      writeText: async (json) => {
        packet = JSON.parse(json);
      },
    },
  });
  click("Copiar para o ChatGPT");
  assert.equal(packet.caderno, "Azul");
  assert.equal(packet.modalidade, "Regular");
  assert.equal(packet.grupo_id, "grupo-0");
  const start = [loads, stats];
  for (const b of document.querySelectorAll('[data-status="conferido_ok"]')) fireEvent.click(b);
  fireEvent.change(getNote(), { target: { value: "Nota" } });
  fireEvent.blur(getNote());
  assert.equal(calls.length, 0);
  assert.equal(document.querySelectorAll("[data-status][aria-pressed=true]").length, 8);
  assert.ok(screen.getByLabelText("Próxima questão").disabled);
  click("Salvar e avançar");
  await waitFor(() => assert.equal(screen.getByTestId("current").textContent, "q1"));
  assert.equal(calls.length, 1);
  assert.equal(calls[0].checks.length, 8);
  assert.equal(calls[0].checks[1].observacao, "Nota");
  assert.deepEqual(
    [loads, stats],
    start.map((n) => n + 1),
  );
  console.log("OK: 8 critérios + nota, 1 envio, 1 fila, 1 estatística, avanço sem saltar");
  fireEvent.change(getNote(), { target: { value: "rascunho" } });
  click("Descartar");
  assert.equal(getNote().value, "");
  const errors = [];
  const log = console.error;
  console.error = (...args) => errors.push(args);
  mode = "error";
  fireEvent.change(getNote(), { target: { value: "manter" } });
  click("Salvar");
  await waitFor(() => assert.equal(screen.getByText("Salvar").disabled, false));
  console.error = log;
  assert.equal(errors.length, 1);
  assert.equal(errors[0][1].message, "simulated");
  assert.equal(getNote().value, "manter");
  mode = "conflict";
  click("Salvar e avançar");
  await screen.findByText("Descartar e recarregar");
  assert.equal(getNote().value, "manter");
  assert.equal(screen.getByTestId("current").textContent, "q1");
  console.log("OK: descarte, falha e conflito sem avançar ou apagar o rascunho");
})().catch((e) => {
  console.error(e.message.slice(0, 320), e.stack.slice(-440));
  process.exitCode = 1;
});
