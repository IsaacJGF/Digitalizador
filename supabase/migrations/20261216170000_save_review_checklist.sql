-- One snapshot per question. Existing history and updated_at triggers remain in charge.
CREATE OR REPLACE FUNCTION public.save_review_checklist(
  p_question_id uuid, p_question_version timestamptz, p_checks jsonb
) RETURNS jsonb
LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog, public
AS $$
DECLARE
  current_version timestamptz;
  matched integer;
BEGIN
  -- Same lock order as edits to questions and their AFTER UPDATE trigger.
  SELECT updated_at INTO current_version FROM public.questions
    WHERE id = p_question_id FOR UPDATE;
  IF NOT FOUND OR current_version IS NULL OR current_version IS DISTINCT FROM p_question_version THEN
    RAISE EXCEPTION 'review_conflict' USING ERRCODE = 'PT409';
  END IF;

  IF jsonb_typeof(p_checks) IS DISTINCT FROM 'array' OR jsonb_array_length(p_checks) <> 8 THEN
    RAISE EXCEPTION 'invalid_checklist';
  END IF;
  PERFORM 1 FROM public.question_review_checks
    WHERE question_id = p_question_id ORDER BY criterio FOR UPDATE;
  SELECT count(DISTINCT c.criterio) INTO matched
    FROM public.question_review_checks c
    JOIN jsonb_to_recordset(p_checks) AS d(criterio text, updated_at timestamptz, status text, observacao text)
      ON c.criterio = d.criterio AND c.updated_at = d.updated_at
    WHERE c.question_id = p_question_id AND d.status IS NOT NULL AND d.observacao IS NOT NULL;
  IF matched <> 8 THEN
    RAISE EXCEPTION 'review_conflict' USING ERRCODE = 'PT409';
  END IF;

  UPDATE public.question_review_checks c
    SET status = d.status, observacao = d.observacao
    FROM jsonb_to_recordset(p_checks) AS d(criterio text, status text, observacao text)
    WHERE c.question_id = p_question_id AND c.criterio = d.criterio
      AND (c.status, c.observacao) IS DISTINCT FROM (d.status, d.observacao);

  RETURN jsonb_build_object(
    'checks', (SELECT jsonb_agg(c ORDER BY c.criterio) FROM public.question_review_checks c
               WHERE c.question_id = p_question_id),
    'history', (SELECT coalesce(jsonb_agg(h ORDER BY h.changed_at DESC, h.id), '[]'::jsonb) FROM (
      SELECT * FROM public.question_review_history WHERE question_id = p_question_id
      ORDER BY changed_at DESC, id LIMIT 60
    ) h)
  );
END;
$$;
REVOKE ALL ON FUNCTION public.save_review_checklist(uuid, timestamptz, jsonb) FROM PUBLIC, anon, authenticated;
GRANT EXECUTE ON FUNCTION public.save_review_checklist(uuid, timestamptz, jsonb) TO service_role;

-- Filter on question fields in Postgres. Only transfer statuses, never question text or notes.
CREATE OR REPLACE VIEW public.review_indicator_rows WITH (security_invoker = true) AS
SELECT q.id, q.ano, q.prova, q.instituicao, q.enunciado, q.referencia_texto,
       q.referencia_texto_apos, q.referencia_fonte, q.fonte,
       (SELECT jsonb_object_agg(c.criterio, c.status) FROM public.question_review_checks c
        WHERE c.question_id = q.id) AS statuses
FROM public.questions q;
REVOKE ALL ON public.review_indicator_rows FROM PUBLIC, anon, authenticated;
GRANT SELECT ON public.review_indicator_rows TO service_role;

-- Reuse the existing AFTER UPDATE trigger. Never rewrite existing rows at migration time.
CREATE OR REPLACE FUNCTION public.reset_affected_question_review_checks()
RETURNS trigger LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog, public
AS $$
DECLARE
  before_row jsonb := to_jsonb(OLD);
  after_row jsonb := to_jsonb(NEW);
  changed text[];
  affected text[] := '{}';
  previous_reason text := current_setting('app.question_review_reason', true);
BEGIN
  SELECT array_agg(k) INTO changed FROM jsonb_object_keys(after_row) AS keys(k)
    WHERE before_row -> k IS DISTINCT FROM after_row -> k;
  IF changed && ARRAY['referencia_texto','referencia_texto_apos','referencia_fonte','grupo_id'] THEN
    affected := affected || ARRAY['texto_base','formatacao'];
  END IF;
  IF 'enunciado' = ANY(changed) THEN
    affected := affected || ARRAY['enunciado','formatacao'];
  END IF;
  IF 'alternativas' = ANY(changed) THEN
    affected := affected || ARRAY['alternativas','formatacao'];
    IF EXISTS (
      SELECT 1 FROM (VALUES (before_row->'alternativas'), (after_row->'alternativas')) AS versions(options)
      CROSS JOIN LATERAL jsonb_array_elements(
        CASE WHEN jsonb_typeof(options) = 'array' THEN options ELSE '[]'::jsonb END
      ) AS choices(item)
      WHERE nullif(item->>'imagem', '') IS NOT NULL OR item->>'imagem_pendente' = 'true'
    ) THEN
      affected := array_append(affected, 'imagens');
    END IF;
  END IF;
  IF 'resposta' = ANY(changed) THEN
    affected := array_append(affected, 'gabarito');
  END IF;
  IF changed && ARRAY['referencia_imagem','referencia_imagem_pos','referencia_imagem_layout',
    'referencia_imagens_extra','enunciado_imagem','enunciado_imagem_pos','enunciado_imagem_layout',
    'enunciado_imagens_extra','imagem_original_url','tem_imagem'] THEN
    affected := affected || ARRAY['imagens','formatacao'];
  END IF;
  IF 'tem_equacao' = ANY(changed) THEN
    affected := array_append(affected, 'formatacao');
  END IF;
  IF changed && ARRAY['prova','instituicao','ano','numero','fonte'] THEN
    affected := array_append(affected, 'dados_prova');
  END IF;
  IF 'tipo' = ANY(changed) THEN
    affected := affected || ARRAY['dados_prova','alternativas','gabarito','formatacao'];
  END IF;
  IF changed && ARRAY['area_geral','conteudo_principal','subconteudo_principal',
    'conteudos_relacionados','tags_livres','tags','disciplina','conteudo','dificuldade'] THEN
    affected := array_append(affected, 'classificacao');
  END IF;

  IF cardinality(affected) > 0 THEN
    PERFORM set_config('app.question_review_reason', 'questao_editada', true);
    UPDATE public.question_review_checks
       SET status = CASE WHEN status = 'precisa_ajuste' THEN 'ajustado_pendente_conferencia'
                         ELSE 'pendente' END
     WHERE question_id = NEW.id AND criterio = ANY(affected)
       AND status NOT IN ('pendente','ajustado_pendente_conferencia');
    PERFORM set_config('app.question_review_reason', coalesce(previous_reason, ''), true);
  END IF;
  RETURN NEW;
END;
$$;
