import { build } from "esbuild";
import assert from "node:assert/strict";
import { test } from "node:test";
const bundle = await build({
  stdin: {
    contents:
      'export * from "./src/lib/review-sources"; export * from "./src/lib/review-source-packet";',
    resolveDir: process.cwd(),
  },
  bundle: true,
  platform: "node",
  format: "esm",
  write: false,
  external: ["./pdf-reader", "jszip"],
});
const {
  parsePages,
  sourceKey,
  resolveLink,
  packet,
  uniquePages,
  anchor,
  normalizeSearch,
  recordMatches,
  pageMatches,
} = await import(
  "data:text/javascript;base64," + Buffer.from(bundle.outputFiles[0].contents).toString("base64")
);
const q = {
  id: "1",
  numero: "12",
  prova: "PAS",
  ano: "2025",
  instituicao: "UnB",
  modalidade: "regular",
  caderno: "A",
  grupo_id: "texto",
};
const other = { ...q, id: "2", numero: "13" };
const hash = "a".repeat(64);
const group = { key: sourceKey(q, "prova", true), kind: "prova", pages: [5, 6], hash };
const direct = { ...group, key: sourceKey(q, "prova"), pages: [6] };
const key = {
  ...group,
  key: sourceKey(q, "gabarito"),
  kind: "gabarito",
  pages: [5],
  hash: "b".repeat(64),
};
const data = {
  docs: [
    { hash, name: "prova.pdf" },
    { hash: key.hash, name: "gabarito.pdf" },
  ],
  links: [group, direct, key],
};
test("páginas físicas em ordem, sem repetições, até 50 por vínculo", () => {
  assert.deepEqual(parsePages("8, 4, 6–8", 8), [4, 6, 7, 8]);
  for (const t of ["", "0", "1,", "-1", "4-3", "61", "1-51", "1-50,55", "1.5"])
    assert.throws(() => parsePages(t, 60));
});
test("vínculo individual prevalece e gabarito é independente", () => {
  assert.equal(resolveLink(data, q, "prova"), direct);
  assert.equal(resolveLink(data, other, "prova"), group);
  assert.equal(resolveLink(data, q, "gabarito"), key);
  assert.equal(resolveLink(data, other, "gabarito"), undefined);
  assert.throws(() => sourceKey({ ...q, grupo_id: null }, "prova", true));
});
test("mudança de edição ou grupo impede reaproveitamento indevido", () => {
  for (const k of ["ano", "instituicao", "prova", "caderno", "modalidade", "grupo_id"])
    assert.equal(resolveLink(data, { ...q, [k]: "novo" }, "prova"), undefined);
});
const batch = {
  estado: "exportado",
  lote: "teste",
  itens: [q, other, { ...q, prova: "Futura", id: "3" }].map((questao) => ({
    questao,
    avaliar: ["enunciado"],
  })),
};
test("pacote distingue documentos e páginas sem decidir critérios ou prévia", () => {
  const result = packet(batch, data);
  const [a, b, c] = result.modelo.itens;
  assert.deepEqual(a.fonte.paginas, [6]);
  assert.deepEqual(b.fonte.paginas, [5, 6]);
  assert.equal(result.fontes[1].prova.compartilhado, true);
  assert.equal(result.fontes[0].gabarito.sha256, key.hash);
  assert.equal(a.fonte.gabarito, null);
  assert.equal(a.fonte.previa_conferida, false);
  assert.equal(a.criterios.enunciado.status, "");
  assert.deepEqual(c.fonte.paginas, []);
  const pages = uniquePages(result.fontes);
  assert.equal(pages.get(hash).size, 2);
  assert.equal(pages.get(key.hash).size, 1);
  assert.throws(() => packet(batch, { ...data, docs: [] }));
});
test("busca descarta textos curtos e distingue páginas repetidas de ocorrência única", () => {
  assert.equal(anchor("Veja a figura"), "");
  const phrase = anchor("<p>A tensão elétrica no circuito é constante.</p>");
  assert.equal(phrase, "a tensao eletrica no circuito e constante");
  assert.equal(pageMatches("Item 110", "11"), false);
  const pending = [{ phrase, hits: [] }];
  recordMatches(pending, normalizeSearch(phrase + "s"), 1);
  recordMatches(pending, phrase, 2);
  assert.deepEqual(pending[0].hits, [2]);
  for (const n of [3, 4]) recordMatches(pending, phrase, n);
  assert.deepEqual(pending[0].hits, [2, 3]);
});
