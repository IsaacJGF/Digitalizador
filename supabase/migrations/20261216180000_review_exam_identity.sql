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
  -- The official answer is tied to the application, booklet and item number.
  IF changed && ARRAY['prova','instituicao','ano','numero','modalidade','caderno'] THEN
    affected := affected || ARRAY['dados_prova','gabarito'];
  ELSIF 'fonte' = ANY(changed) THEN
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

-- Review snapshots rely on distinct versions even within a single clock tick.
-- Replace only the checklist trigger, leaving the shared touch_updated_at function intact.
CREATE OR REPLACE FUNCTION public.touch_review_check_version()
RETURNS trigger LANGUAGE plpgsql SECURITY INVOKER SET search_path = pg_catalog
AS $$
BEGIN
  NEW.updated_at := greatest(clock_timestamp(), OLD.updated_at + interval '1 microsecond');
  RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS question_review_checks_touch_updated_at ON public.question_review_checks;
CREATE TRIGGER question_review_checks_touch_updated_at
BEFORE UPDATE ON public.question_review_checks
FOR EACH ROW EXECUTE FUNCTION public.touch_review_check_version();
