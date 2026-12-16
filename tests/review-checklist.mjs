// Run with Node 22+ and @electric-sql/pglite installed locally. No network or external database.
import { PGlite } from "@electric-sql/pglite";
import { readFile } from "node:fs/promises";
import assert from "node:assert/strict";
import { test } from "node:test";

const db = new PGlite();
const rows = async (sql, args = []) => (await db.query(sql, args)).rows;
const checks = (id) =>
  rows("SELECT * FROM question_review_checks WHERE question_id=$1 ORDER BY criterio", [id]);
const version = async (id) =>
  (await rows("SELECT updated_at::text AS v FROM questions WHERE id=$1", [id]))[0].v;
const save = async (id, v, draft) =>
  (
    await rows("SELECT save_review_checklist($1,$2,$3) AS result", [id, v, JSON.stringify(draft)])
  )[0].result;
const migration = async (name) =>
  db.exec(await readFile(new URL("../supabase/migrations/" + name, import.meta.url), "utf8"));
const snapshot = async (id) =>
  (
    await rows(
      "SELECT jsonb_agg(c ORDER BY criterio) AS data FROM question_review_checks c WHERE question_id=$1",
      [id],
    )
  )[0].data; // jsonb preserves timestamp microseconds

test("Revisão interna em PostgreSQL isolado", async (t) => {
  t.after(() => db.close());
  await db.exec(`
    CREATE ROLE anon; CREATE ROLE authenticated; CREATE ROLE service_role BYPASSRLS;
    CREATE TABLE questions (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), tipo text, prova text, modalidade text, caderno text,
      numero text, ano text, instituicao text, fonte text, referencia_texto text, referencia_texto_apos text,
      referencia_fonte text, grupo_id text, enunciado text, resposta text, alternativas jsonb, tags_livres text[],
      area_geral text, conteudo_principal text, subconteudo_principal text, updated_at timestamptz DEFAULT now());
    CREATE FUNCTION touch_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$
      BEGIN NEW.updated_at = clock_timestamp(); RETURN NEW; END; $$;
    CREATE TRIGGER touch BEFORE UPDATE ON questions FOR EACH ROW EXECUTE FUNCTION touch_updated_at();
    GRANT ALL ON questions TO service_role;
  `);
  await migration("20261104110000_add_question_review_history.sql");
  await migration("20261107170000_refine_question_review_check_resets.sql");
  const examples = await rows(`INSERT INTO questions(prova,tipo,grupo_id) VALUES
    ('ENEM','multipla_escolha',null),('PAS','certo_errado','a'),('PAS','numerica','a'),
    ('PAS','discursiva','b'),('Outra','multipla_escolha',null) RETURNING *`);
  const id = examples[0].id;
  await db.exec(
    "UPDATE question_review_checks SET observacao='Nota anterior' WHERE criterio='imagens'",
  );
  const prior = await snapshot(id);
  await migration("20261216170000_save_review_checklist.sql");
  await migration("20261216180000_review_exam_identity.sql");
  assert.deepEqual(await snapshot(id), prior);
  await t.test("permissões restritas e indicadores", async () => {
    for (const role of ["anon", "authenticated"]) {
      const [rights] = await rows(
        `SELECT has_function_privilege($1,'save_review_checklist(uuid,timestamptz,jsonb)','EXECUTE') AS fn,
        has_table_privilege($1,'review_indicator_rows','SELECT') AS view`,
        [role],
      );
      assert.deepEqual(rights, { fn: false, view: false });
    }
    await db.exec("SET ROLE service_role");
    assert.equal(
      (await rows("SELECT statuses FROM review_indicator_rows WHERE prova='PAS'")).length,
      3,
    );
  });
  for (const q of examples) {
    await t.test(q.prova + " " + q.tipo, async () => {
      const v = await version(q.id);
      const draft = (await snapshot(q.id)).map((c) => ({
        ...c,
        status:
          c.criterio === "alternativas" && q.tipo !== "multipla_escolha"
            ? "nao_se_aplica"
            : "conferido_ok",
      }));
      const result = await save(q.id, v, draft);
      assert.equal(result.checks.length, 8);
      assert.equal(result.history.length, 9);
      assert.equal(result.checks.find((c) => c.criterio === "imagens").observacao, "Nota anterior");
      assert.deepEqual(result.checks, await snapshot(q.id));
      assert.equal((await save(q.id, v, result.checks)).history.length, 9);
      assert.equal(await version(q.id), v);
      assert.equal(
        (
          await rows("SELECT is_complete FROM question_review_summary WHERE question_id=$1", [q.id])
        )[0].is_complete,
        true,
      );
    });
  }
  await t.test("conflitos, checklist incompleto, duplicado e rollback", async () => {
    const v = await version(id);
    const old = await snapshot(id);
    const draft = structuredClone(old);
    draft[0].status = "duvida";
    draft[0].observacao = "Falta fonte";
    const saved = await save(id, v, draft);
    assert.equal(saved.history.length, 10);
    assert.deepEqual(saved.checks.slice(1), old.slice(1));
    await assert.rejects(save(id, v, old), /review_conflict/);
    await assert.rejects(save(id, v, old.slice(1)), /invalid_checklist/);
    const bad = structuredClone(saved.checks);
    bad[1].status = "precisa_ajuste";
    bad[7].status = "erro";
    await assert.rejects(save(id, v, bad), /constraint/);
    bad[7] = bad[1];
    await assert.rejects(save(id, v, bad), /review_conflict/);
    assert.deepEqual(await snapshot(id), saved.checks);
    await rows("UPDATE questions SET numero='123' WHERE id=$1", [id]);
    await assert.rejects(save(id, v, await snapshot(id)), /review_conflict/);
  });
  await t.test("reabertura seletiva e preservação de notas", async () => {
    const draft = await snapshot(id);
    draft.find((c) => c.criterio === "gabarito").status = "precisa_ajuste";
    draft.find((c) => c.criterio === "gabarito").observacao = "Verificar B";
    await save(id, await version(id), draft);
    for (const [change, expected] of [
      ["resposta='B'", ["gabarito"]],
      ["tags_livres=ARRAY['Óptica']", ["classificacao"]],
      [`alternativas='[{"imagem":"figura"}]'`, ["alternativas", "formatacao", "imagens"]],
    ]) {
      const before = await snapshot(id);
      await rows("UPDATE questions SET " + change + " WHERE id=$1", [id]);
      const after = await snapshot(id);
      assert.deepEqual(
        after.filter((c, i) => c.updated_at !== before[i].updated_at).map((c) => c.criterio),
        expected,
      );
      const answer = after.find((c) => c.criterio === "gabarito");
      assert.equal(answer.status, "ajustado_pendente_conferencia");
      assert.equal(answer.observacao, "Verificar B");
    }
  });
  await t.test("referência compartilhada, sem contaminar outro bloco", async () => {
    await db.exec("UPDATE questions SET referencia_texto='Contexto comum' WHERE grupo_id='a'");
    for (const q of examples.slice(1)) {
      assert.deepEqual(
        (await checks(q.id)).filter((c) => c.status === "pendente").map((c) => c.criterio),
        q.grupo_id === "a" ? ["formatacao", "texto_base"] : [],
      );
    }
  });
  await t.test(
    "mudança de identidade invalida dados da prova e gabarito da edição anterior",
    async () => {
      const target = examples[4].id;
      for (const [field, value] of [
        ["caderno", "Azul"],
        ["caderno", "Rosa"],
        ["modalidade", "Regular"],
        ["modalidade", "PPL"],
        ["modalidade", null],
        ["numero", "91"],
        ["ano", "2025"],
        ["prova", "PAS"],
        ["instituicao", "UnB"],
      ]) {
        const records = await snapshot(target);
        const approved = await save(
          target,
          await version(target),
          records.map((c) => ({
            ...c,
            status: "conferido_ok",
            observacao: "Preservar " + c.criterio,
          })),
        );
        const before = approved.checks;
        await rows("UPDATE questions SET " + field + "=$1 WHERE id=$2", [value, target]);
        const after = await snapshot(target);
        assert.deepEqual(
          after.filter((c, i) => c.updated_at !== before[i].updated_at).map((c) => c.criterio),
          ["dados_prova", "gabarito"],
        );
        assert.deepEqual(
          after.filter((c) => c.status === "pendente").map((c) => c.criterio),
          ["dados_prova", "gabarito"],
        );
        assert.deepEqual(
          after.map((c) => c.observacao),
          before.map((c) => c.observacao),
        );
        await rows("UPDATE questions SET " + field + "=$1 WHERE id=$2", [value, target]);
        assert.deepEqual(await snapshot(target), after);
      }
    },
  );
  await t.test("versão avança mesmo com relógio atrasado", async () => {
    await db.exec("BEGIN");
    try {
      await rows(
        "DELETE FROM question_review_checks WHERE question_id=$1 AND criterio='enunciado'",
        [id],
      );
      await rows(
        "INSERT INTO question_review_checks(question_id,criterio,updated_at) VALUES ($1,'enunciado',now()+interval '1 hour')",
        [id],
      );
      const before = await snapshot(id);
      const v = await version(id);
      const edited = before.map((c) =>
        c.criterio === "enunciado" ? { ...c, observacao: "nova" } : c,
      );
      await save(id, v, edited);
      await assert.rejects(save(id, v, before), /review_conflict/);
    } finally {
      await db.exec("ROLLBACK");
    }
  });
});
