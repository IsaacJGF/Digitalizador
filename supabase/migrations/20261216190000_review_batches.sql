-- Requires RA-01 and 20261216180000. This migration never changes existing reviews.
CREATE TABLE IF NOT EXISTS public.review_batches (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_hash text NOT NULL,
  external_access boolean NOT NULL DEFAULT false,
  expires_at timestamptz NOT NULL DEFAULT now() + interval '24 hours',
  scope jsonb NOT NULL,
  catalog_version text NOT NULL,
  proposal jsonb,
  digest text,
  receipt jsonb,
  cancelled boolean NOT NULL DEFAULT false
);
CREATE INDEX IF NOT EXISTS review_batches_expiry ON public.review_batches(expires_at);
ALTER TABLE public.review_batches ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.review_batches FROM PUBLIC, anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.review_batches TO service_role;

CREATE OR REPLACE FUNCTION public.review_active_catalog()
RETURNS jsonb LANGUAGE sql STABLE SECURITY INVOKER SET search_path = pg_catalog, public AS $$
  SELECT jsonb_build_object(
    'areas', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome FROM public.catalog_areas WHERE ativo) r),
    'conteudos', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome,area_id FROM public.catalog_conteudos WHERE ativo) r),
    'subconteudos', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome,conteudo_id FROM public.catalog_subconteudos WHERE ativo) r),
    'relacionados', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome FROM public.catalog_relacionados WHERE ativo) r),
    'tags', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome FROM public.catalog_tags WHERE ativo) r),
    'provas', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome FROM public.catalog_provas WHERE ativo) r),
    'instituicoes', (SELECT jsonb_agg(r ORDER BY id) FROM (SELECT id,nome FROM public.catalog_instituicoes WHERE ativo) r)
  );
$$;
REVOKE ALL ON FUNCTION public.review_active_catalog() FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.review_active_catalog() TO service_role;

-- Only the application server chooses the channel. No client-supplied SQL or column names.
CREATE OR REPLACE FUNCTION public.review_batch(p_channel text, p_owner text, p_input jsonb)
RETURNS jsonb LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, public AS $$
DECLARE
  op text := p_input->>'acao';
  b public.review_batches%ROWTYPE;
  catalog jsonb;
  catalog_hash text;
  packet jsonb := '[]';
  results jsonb := '[]';
  scope_rows jsonb := '[]';
  item jsonb;
  q jsonb;
  checks jsonb;
  allowed_keys jsonb;
  decisions jsonb;
  evidence jsonb;
  proposed jsonb;
  verified jsonb;
  changes jsonb;
  response jsonb;
  candidate jsonb;
  qid uuid;
  mode text := p_input->>'modo';
  code text;
BEGIN
  IF p_channel='browser' AND length(p_owner)=64 THEN
    IF op NOT IN ('criar','exportar','validar','consultar','aplicar','cancelar') THEN RAISE EXCEPTION 'review_denied'; END IF;
  ELSIF p_channel='agent' AND op IN ('exportar','validar','consultar') THEN NULL;
  ELSIF p_channel='github' AND op='aplicar' THEN NULL;
  ELSE RAISE EXCEPTION 'review_denied';
  END IF;

  IF op='criar' THEN
    DELETE FROM public.review_batches WHERE expires_at <= now();
    IF mode IS NULL OR mode NOT IN ('todos','pendentes','reconferir','abertos')
       OR coalesce(jsonb_array_length(p_input->'ids'),0) NOT BETWEEN 1 AND 25
       OR (SELECT count(DISTINCT v::uuid) FROM jsonb_array_elements_text(p_input->'ids') v)
          <> jsonb_array_length(p_input->'ids') THEN RAISE EXCEPTION 'review_invalid'; END IF;
    SELECT jsonb_agg(jsonb_build_object('id',v::uuid) ORDER BY ord) INTO scope_rows
      FROM jsonb_array_elements_text(p_input->'ids') WITH ORDINALITY e(v,ord);
    b.id := gen_random_uuid();
  ELSE
    SELECT * INTO b FROM public.review_batches WHERE id=(p_input->>'lote')::uuid FOR UPDATE;
    IF NOT FOUND OR b.expires_at <= now() OR b.cancelled
       OR (p_channel='browser' AND b.owner_hash IS DISTINCT FROM p_owner)
       OR (p_channel<>'browser' AND NOT b.external_access) THEN RAISE EXCEPTION 'review_denied'; END IF;
    IF op='cancelar' AND b.receipt IS NULL THEN
      UPDATE public.review_batches SET cancelled=true,proposal=NULL,digest=NULL WHERE id=b.id;
      RETURN jsonb_build_object('lote',b.id,'estado','cancelado');
    END IF;
    IF op='aplicar' AND (b.digest IS NULL OR b.digest IS DISTINCT FROM p_input->>'digest') THEN
      RAISE EXCEPTION 'review_digest';
    END IF;
    IF b.receipt IS NOT NULL THEN
      IF op IN ('aplicar','consultar') THEN RETURN b.receipt; END IF;
      RAISE EXCEPTION 'review_finished';
    END IF;
    IF op='consultar' AND b.proposal IS NOT NULL THEN RETURN b.proposal; END IF;
    scope_rows := b.scope;
  END IF;

  catalog := public.review_active_catalog();
  catalog_hash := encode(sha256(convert_to(catalog::text,'UTF8')),'hex');
  IF op<>'criar' AND b.catalog_version<>catalog_hash THEN RAISE EXCEPTION 'review_catalog'; END IF;
  IF op='validar' THEN
    candidate := p_input->'itens';
    IF jsonb_array_length(candidate) IS DISTINCT FROM jsonb_array_length(scope_rows) THEN RAISE EXCEPTION 'review_scope'; END IF;
  ELSIF op='aplicar' THEN
    candidate := b.proposal->'itens';
    -- A consistent lock order also covers overlapping batches. One transaction per batch.
    PERFORM 1 FROM public.questions WHERE id IN (SELECT (s->>'id')::uuid FROM jsonb_array_elements(scope_rows) s)
      ORDER BY id FOR UPDATE;
  END IF;

  FOR item IN SELECT value FROM jsonb_array_elements(scope_rows) LOOP
    qid := (item->>'id')::uuid;
    SELECT to_jsonb(src) INTO q FROM (
      SELECT id,updated_at,numero,tipo,prova,ano,instituicao,modalidade,caderno,grupo_id,fonte,
        referencia_texto,referencia_texto_apos,referencia_fonte,referencia_imagem,
        referencia_imagem_pos,referencia_imagem_layout,referencia_imagens_extra,
        enunciado,enunciado_imagem,enunciado_imagem_pos,enunciado_imagem_layout,enunciado_imagens_extra,
        alternativas,resposta,area_geral,conteudo_principal,subconteudo_principal,conteudos_relacionados,
        tags_livres,tags,disciplina,conteudo,dificuldade,tem_imagem,tem_equacao,imagem_original_url,observacoes
      FROM public.questions WHERE id=qid
    ) src;
    SELECT jsonb_object_agg(criterio,jsonb_build_object('status',status,'observacao',observacao,'updated_at',updated_at))
      INTO checks FROM public.question_review_checks WHERE question_id=qid;
    IF q->>'updated_at' IS NULL OR (SELECT count(*) FROM jsonb_object_keys(checks))<>8 THEN
      RAISE EXCEPTION 'review_incomplete:%',qid; END IF;
    code := encode(sha256(convert_to(jsonb_build_array(q,checks)::text,'UTF8')),'hex');
    IF op='criar' THEN
      SELECT jsonb_agg(key ORDER BY key) INTO allowed_keys FROM jsonb_each(checks)
      WHERE mode='todos' OR (mode='pendentes' AND value->>'status'='pendente')
        OR (mode='reconferir' AND value->>'status'='ajustado_pendente_conferencia')
        OR (mode='abertos' AND value->>'status' NOT IN ('conferido_ok','nao_se_aplica'));
      IF allowed_keys IS NULL THEN RAISE EXCEPTION 'review_empty:%',qid; END IF;
      b.scope := coalesce(b.scope,'[]'::jsonb) || jsonb_build_object('id',qid,'versao',code,'avaliar',allowed_keys);
    ELSE
      IF code IS DISTINCT FROM item->>'versao' THEN RAISE EXCEPTION 'review_changed:%',qid; END IF;
      allowed_keys := item->'avaliar';
    END IF;

    IF op IN ('criar','exportar','consultar') THEN
      packet := packet || jsonb_build_object('questao',q,'revisao',checks,'avaliar',allowed_keys);
      CONTINUE;
    END IF;
    SELECT x->'criterios',x->'fonte' INTO decisions,evidence FROM jsonb_array_elements(candidate) x WHERE x->>'id'=qid::text;
    IF jsonb_typeof(decisions) IS DISTINCT FROM 'object' OR
      (SELECT jsonb_agg(key ORDER BY key) FROM jsonb_object_keys(decisions) key) IS DISTINCT FROM allowed_keys THEN
      RAISE EXCEPTION 'review_scope:%',qid; END IF;
    IF EXISTS (SELECT 1 FROM jsonb_each(decisions) WHERE coalesce(value->>'status','') NOT IN
      ('conferido_ok','precisa_ajuste','duvida','nao_se_aplica') OR nullif(btrim(value->>'evidencia'),'') IS NULL
      OR (value->>'status' IN ('duvida','precisa_ajuste') AND nullif(btrim(value->>'observacao'),'') IS NULL))
      THEN RAISE EXCEPTION 'review_invalid:%',qid; END IF;

    IF EXISTS (SELECT 1 FROM jsonb_each(decisions)
        WHERE key IN ('enunciado','dados_prova','classificacao','formatacao','gabarito')
          AND value->>'status'='nao_se_aplica')
       OR (q->>'tipo'='multipla_escolha' AND decisions->'alternativas'->>'status'='nao_se_aplica')
       OR (q->>'tipo' IN ('certo_errado','numerica','discursiva')
         AND coalesce(q->'alternativas','null'::jsonb) IN ('[]'::jsonb,'null'::jsonb)
         AND decisions->'alternativas'->>'status'='conferido_ok') THEN
      RAISE EXCEPTION 'review_na:%',qid;
    END IF;
    SELECT jsonb_agg(jsonb_build_object('criterio',key,'updated_at',value->>'updated_at',
      'status',coalesce(decisions->key->>'status',value->>'status'),
      'observacao',CASE WHEN nullif(decisions->key->>'observacao','') IS NULL THEN value->>'observacao'
        ELSE concat_ws(E'\n',nullif(value->>'observacao',''),'[IA] '||(decisions->key->>'observacao')) END
    ) ORDER BY key) INTO proposed FROM jsonb_each(checks);
    IF EXISTS (SELECT 1 FROM jsonb_array_elements(proposed) x WHERE length(x->>'observacao')>5000)
      THEN RAISE EXCEPTION 'review_note:%',qid; END IF;
    IF op='aplicar' THEN
      verified := public.save_review_checklist(qid,(q->>'updated_at')::timestamptz,proposed)->'checks';
      IF jsonb_array_length(verified) IS DISTINCT FROM 8 OR EXISTS (
        SELECT 1 FROM jsonb_array_elements(proposed) p WHERE NOT EXISTS (
          SELECT 1 FROM jsonb_array_elements(verified) v WHERE v->>'criterio'=p->>'criterio'
            AND v->>'status'=p->>'status' AND v->>'observacao'=p->>'observacao'
        )) THEN RAISE EXCEPTION 'review_verify:%',qid; END IF;
    END IF;
    SELECT jsonb_object_agg(x->>'criterio',x->>'status') INTO changes FROM jsonb_array_elements(proposed) x;
    results := results || jsonb_build_object('id',qid,'numero',q->'numero','prova',q->'prova','ano',q->'ano',
      'instituicao',q->'instituicao','modalidade',q->'modalidade','caderno',q->'caderno','grupo_id',q->'grupo_id',
      'criterios',decisions,'fonte',evidence,'antes',checks,'estados',changes);
  END LOOP;
  IF op='criar' THEN
    INSERT INTO public.review_batches(id,owner_hash,scope,catalog_version,external_access)
    VALUES (b.id,p_owner,b.scope,catalog_hash,coalesce((p_input->>'externo')::boolean,false)) RETURNING * INTO b;
  END IF;
  response := jsonb_build_object('schema_version',1,'lote',b.id,'expira',b.expires_at,'externo',b.external_access);
  IF op IN ('criar','exportar','consultar') THEN
    RETURN response || jsonb_build_object('estado','exportado','catalogo',catalog,'itens',packet);
  END IF;
  IF op='validar' THEN
    b.digest := encode(sha256(convert_to(jsonb_build_array(b.id,b.scope,results)::text,'UTF8')),'hex');
    response := response || jsonb_build_object('estado','validado','digest',b.digest,'itens',results);
    UPDATE public.review_batches SET proposal=response,digest=b.digest WHERE id=b.id;
  ELSE
    response := response || jsonb_build_object('estado','confirmado','digest',b.digest,'itens',results,
      'confirmado_em',clock_timestamp(),'canal',p_channel);
    UPDATE public.review_batches SET receipt=response,proposal=NULL WHERE id=b.id;
  END IF;
  RETURN response;
END;
$$;
REVOKE ALL ON FUNCTION public.review_batch(text,text,jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.review_batch(text,text,jsonb) TO service_role;
