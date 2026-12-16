import { PGlite } from "@electric-sql/pglite";
import { readFile } from "node:fs/promises";
import { build } from "esbuild";
import assert from "node:assert/strict";
import { test } from "node:test";

const server = await build({
  entryPoints: ["src/lib/review-batch.server.ts"],
  bundle: true,
  format: "esm",
  platform: "node",
  write: false,
});
const { handleBatch } = await import(
  "data:text/javascript;base64," + Buffer.from(server.outputFiles[0].contents).toString("base64")
);
const db = new PGlite();
const run = async (sql, args = []) => (await db.query(sql, args)).rows;
const secrets = { browserApproval: true, agent: "A".repeat(40), github: "G".repeat(40) };
const invoke = async ({ p_channel, p_owner, p_input }) => {
  try {
    return {
      data: (
        await run("select review_batch($1,$2,$3) result", [
          p_channel,
          p_owner,
          JSON.stringify(p_input),
        ])
      )[0].result,
      error: null,
    };
  } catch (error) {
    if (!error.message.startsWith("review_")) throw error;
    return { data: null, error };
  }
};
const call = async (input, channel = "browser", status = 200) => {
  const headers = { "content-type": "application/json", origin: "https://local.test" };
  if (channel === "browser" || channel === "other")
    headers["x-review-session"] = (channel === "other" ? "b" : "a").repeat(64);
  else headers.authorization = "Bearer " + secrets[channel];
  const res = await handleBatch(
    new Request("https://local.test/api/review-batch", {
      method: "POST",
      headers,
      body: JSON.stringify(input),
    }),
    invoke,
    secrets,
  );
  const data = await res.json();
  assert.equal(res.status, status, data.erro || "unexpected status");
  return data;
};
const fill = (batch) => {
  const m = structuredClone(batch.modelo);
  for (const item of m.itens) {
    item.fonte = {
      pdf: "prova fictícia",
      paginas: [2],
      gabarito: "definitivo.pdf",
      previa_conferida: true,
    };
    for (const c of Object.values(item.criterios))
      Object.assign(c, { status: "conferido_ok", evidencia: "Conferido na página 2" });
    const q = batch.itens.find((i) => i.questao.id === item.id).questao;
    if (item.criterios.alternativas && q.tipo !== "multipla_escolha") {
      item.criterios.alternativas.status = "nao_se_aplica";
      item.criterios.alternativas.evidencia = "O item original não apresenta alternativas.";
    }
  }
  return m;
};
const checks = () =>
  run(
    "select question_id,criterio,status,observacao,updated_at::text from question_review_checks order by question_id,criterio",
  );
const validate = (manifesto) => ({ acao: "validar", manifesto });
const approve = ({ lote, digest }) => ({ acao: "aplicar", lote, digest, confirmar: true });
test("API e PostgreSQL isolados", async (t) => {
  t.after(() => db.close());
  await db.exec(`
  CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS;
  CREATE TABLE questions(id uuid primary key default gen_random_uuid(),updated_at timestamptz default now(),numero text,tipo text,prova text,ano text,instituicao text,modalidade text,caderno text,grupo_id text,fonte text,
   referencia_texto text,referencia_texto_apos text,referencia_fonte text,referencia_imagem text,referencia_imagem_pos text,referencia_imagem_layout jsonb,referencia_imagens_extra jsonb,
   enunciado text,enunciado_imagem text,enunciado_imagem_pos text,enunciado_imagem_layout jsonb,enunciado_imagens_extra jsonb,alternativas jsonb,resposta text,area_geral text,conteudo_principal text,subconteudo_principal text,conteudos_relacionados text[],tags_livres text[],tags text[],disciplina text,conteudo text,dificuldade text,tem_imagem boolean,tem_equacao boolean,imagem_original_url text,observacoes text);
  CREATE FUNCTION touch_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$BEGIN NEW.updated_at=clock_timestamp();RETURN NEW;END;$$;
 `);
  for (const name of [
    "areas",
    "conteudos",
    "subconteudos",
    "relacionados",
    "tags",
    "provas",
    "instituicoes",
  ]) {
    await db.exec(
      "CREATE TABLE catalog_" +
        name +
        " (id int, nome text,ativo boolean,area_id int,conteudo_id int); INSERT INTO catalog_" +
        name +
        " VALUES (1,'Ativo',true,1,1),(2,'Inativo',false,null,null)",
    );
  }
  await db.exec("GRANT ALL ON ALL TABLES IN SCHEMA public TO service_role");
  for (const name of [
    "20261104110000_add_question_review_history",
    "20261107170000_refine_question_review_check_resets",
    "20261216170000_save_review_checklist",
    "20261216180000_review_exam_identity",
    "20261216190000_review_batches",
  ])
    await db.exec(
      await readFile(new URL("../supabase/migrations/" + name + ".sql", import.meta.url), "utf8"),
    );
  await db.exec("SET ROLE service_role");
  const ids = (
    await run(
      `INSERT INTO questions(numero,tipo,prova,grupo_id) SELECT n::text, (ARRAY['multipla_escolha','certo_errado','numerica','discursiva'])[1+n%4],case when n%4=0 then 'ENEM' else 'PAS' end,case when n%4>0 then 'ref' end FROM generate_series(1,26)n returning id`,
    )
  ).map((r) => r.id);
  await db.exec(
    "UPDATE question_review_checks SET observacao='Nota humana' WHERE criterio='enunciado'",
  );
  const create = { acao: "criar", ids: ids.slice(0, 25), modo: "pendentes", externo: true };
  const batch = await call(create),
    { lote } = batch;
  const before = await checks();
  const m = fill(batch);
  await t.test("escopo, catálogo e permissões", async () => {
    assert.equal(batch.itens.length, 25);
    assert.equal(batch.catalogo.tags.length, 1);
    assert.equal(batch.itens[0].questao.grupo_id, "ref");
    await call({ ...create, ids }, "browser", 400);
    await call(create, "agent", 403);
    await call({ acao: "consultar", lote }, "other", 403);
    await call({ acao: "exportar", lote }, "unknown", 401);
    assert.deepEqual((await call({ acao: "exportar", lote }, "agent")).modelo, batch.modelo);
    const privateBatch = await call({ ...create, externo: false, ids: [ids[0]] });
    await call({ acao: "exportar", lote: privateBatch.lote }, "agent", 403);
    await call({ acao: "cancelar", lote: privateBatch.lote });
    await call({ acao: "consultar", lote: privateBatch.lote }, "browser", 403);
  });
  await t.test(
    "rejeita edição, duplicidade, campo ausente, ID externo ou evidência incompleta",
    async () => {
      for (const [fn, status] of [
        [(x) => (x.itens[0].enunciado = "mudar"), 400],
        [(x) => (x.itens[0].id = ids[1]), 400],
        [(x) => (x.itens[0].id = ids[25]), 409],
        [(x) => delete x.itens[0].criterios.gabarito, 409],
        [(x) => (x.itens[0].fonte.gabarito = null), 400],
        [(x) => (x.itens[0].fonte.previa_conferida = false), 400],
        [(x) => (x.itens[0].criterios.imagens.status = "duvida"), 400],
        [(x) => x.itens.pop(), 409],
        [(x) => (x.itens[0].criterios.imagens.evidencia = ""), 400],
      ]) {
        const x = structuredClone(m);
        fn(x);
        await call(validate(x), "agent", status);
      }
      assert.deepEqual(await checks(), before);
    },
  );
  await t.test("autorização vinculada à proposta, confirmação, retomada e relatório", async () => {
    const first = await call(validate(m), "agent");
    m.itens[0].criterios.enunciado = {
      status: "precisa_ajuste",
      observacao: "Falta não",
      evidencia: "Página 2",
    };
    m.itens[0].criterios.gabarito = {
      status: "duvida",
      observacao: "Sem gabarito",
      evidencia: "Arquivo ausente",
    };
    const next = await call(validate(m), "agent");
    assert.deepEqual(await checks(), before);
    await call(approve(first), "github", 409);
    await call(approve(next), "agent", 403);
    await call({ ...approve(next), confirmar: false }, "browser", 400);
    assert.equal((await call({ acao: "consultar", lote })).digest, next.digest);
    secrets.browserApproval = false;
    await call(approve(next), "browser", 403);
    secrets.browserApproval = true;
    const receipt = await call(approve(next), "github");
    assert.equal(receipt.confirmadas, 25);
    const done = await call({ acao: "consultar", lote });
    assert.equal(done.relatorio.pendencias.length, 1);
    assert.equal(done.relatorio.pendencias[0].campos.length, 2);
    assert.equal(done.relatorio.completas, 24);
    assert.equal(done.relatorio.criterios_avaliados, 200);
    const saved = await checks();
    assert.equal(
      saved.find((c) => c.question_id === ids[0] && c.criterio === "enunciado").observacao,
      "Nota humana\n[IA] Falta não",
    );
    assert.deepEqual(
      saved.filter((x) => x.question_id === ids[25]),
      before.filter((x) => x.question_id === ids[25]),
    );
    assert.deepEqual(await call(approve(next), "github"), receipt);
    assert.deepEqual(await checks(), saved);
    await call(validate(m), "agent", 409);
  });
  await t.test("conflito no último item reverte o lote inteiro", async () => {
    const p = await call({ ...create, modo: "todos", ids: [ids[25], ids[1]] });
    const a = await call(validate(fill(p)));
    await run(
      "UPDATE question_review_checks SET observacao='Concorrente' WHERE criterio='imagens' AND question_id=$1",
      [ids[1]],
    );
    const prior = await checks();
    await call(approve(a), "browser", 409);
    assert.deepEqual(await checks(), prior);
  });
  await t.test("alternativas dependem do tipo e a expiração impede uso", async () => {
    const p = await call({ ...create, modo: "todos", ids: [ids[0], ids[3]] });
    const wrong = fill(p);
    wrong.itens[0].criterios.alternativas.status = "conferido_ok";
    await call(validate(wrong), "agent", 409);
    const invalid = fill(p);
    invalid.itens[1].criterios.alternativas.status = "nao_se_aplica";
    await call(validate(invalid), "agent", 409);
    const proposal = await call(validate(fill(p)));
    await run("update review_batches set expires_at=now()-interval '1 second' where id=$1", [
      p.lote,
    ]);
    await call(approve(proposal), "github", 403);
  });
  await t.test("reconferência seletiva e catálogo desatualizado", async () => {
    await run("UPDATE questions SET enunciado='novo' WHERE id=$1", [ids[0]]);
    const p = await call({ ...create, modo: "reconferir", ids: [ids[0]] });
    assert.deepEqual(p.itens[0].avaliar, ["enunciado"]);
    const x = fill(p);
    const res = await call(approve(await call(validate(x))));
    assert.equal(res.itens[0].estados.gabarito, "duvida");
    const draft = await call({ ...create, modo: "todos", ids: [ids[25]] });
    await db.exec("UPDATE catalog_tags SET ativo=false");
    await call(validate(fill(draft)), "browser", 409);
  });
});
