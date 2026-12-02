# Inventário funcional
Matriz inicial: [08-matriz-preservacao-funcional.csv](08-matriz-preservacao-funcional.csv), 103 operações/fluxos candidatos. Identificadores estáveis; cada linha exige reteste, não é certificado de funcionamento. Base: 09caf585634eaaf5857e1d9e77f43db8a20792db. Fonte: leitura estática das rotas principais e componentes centrais, complementada por inventário de árvore. Não é leitura exaustiva de todos os caminhos condicionais ou de bibliotecas; ampliar no reteste de baseline.

| Rota/área | Quantidade | Referência |
|---|---:|---|
| / | 11 | DigitalizarPage.tsx |
| /revisar | 15 | revisar.tsx |
| /questoes | 13 | questoes.tsx |
| /revisao-interna | 13 | revisao-interna.tsx |
| /catalogos | 9 | catalogos.tsx |
| /analise-provas | 13 | analise-provas.tsx |
| /documento | 10 | documento.tsx |
| global | 6 | AppLayout.tsx; __root.tsx; ThemeProvider.tsx |
| compartilhado | 9 | RichTextEditor.tsx; RichTextTableDialog.tsx; ImageCropDialog.tsx; QuestionEditDialog.tsx; QuestionPreviewDialog.tsx |
| infra (fora do redesign) | 4 | api.question-ingest.ts; api.question-image-ingest.ts; mcp.ts; [.well-known]/oauth-protected-resource.ts; src/lib/mcp |

Rotas encontradas: /, /revisar, /questoes, /revisao-interna, /catalogos, /analise-provas, /documento; __root.tsx (shell/gate/erro/404), /api/question-ingest e /api/question-image-ingest (nomes de arquivos api.question-*.ts; verificar rota gerada antes de qualquer teste), MCP e descoberta OAuth. APIs não têm redesign visual. Não executar ações de escrita reais.

## Oráculo de regressão
Usar fixtures idênticas e resultados capturados no baseline: payloads e retornos, contagens e ordem, estados de seleção, validações, rascunhos, metadados, conteúdo matemático e imagens, critérios de revisão, estrutura/conteúdo DOCX (normalizar timestamps e IDs voláteis antes de comparar). Verificar acessibilidade sem mudar semântica. Registrar PASS/FAIL/BLOQUEADO/NÃO APLICÁVEL por ID; não inferir aprovação a partir do código.

## Reteste 02 — aprofundamento estático
Preservados F001–F103; adicionados F104–F128 com referência de componente e linhas do baseline. F040 revisado: ReviewGate permanece declarado, mas a rota usa ReviewWorkspace diretamente, portanto o fluxo de senha não é exposto no caminho atual. A matriz de execução gerada no ZIP distinguirá PASS, PARCIAL, FAIL, BLOQUEADO e NÃO EXECUTADO. Testes de interface com fixture local não validam o Supabase, IA, permissões, triggers ou integrações reais. O inventário ainda é passível de ampliação.

## Reteste 03 — rastreabilidade de cenários
Mantidos os 128 identificadores. 22 operações tiveram ação e oráculo refinados para cenário de navegador com fixture local. Não acrescentamos IDs redundantes. Cenários de múltiplas páginas, IA, RLS, integrações e estados não exercitados permanecem pendentes; não inferir cobertura da matriz a partir do número de capturas. Resultados no JSON, capturas individuais e matriz do ZIP.

## Reteste 04
128 IDs mantidos. Suite ampliada em scenarios_r04.py (45 novos cenários e 22 anteriores), vinculados aos IDs existentes. O pacote distingue PASS, PARTIAL, FAIL, NOT_RUN e NOT_APPLICABLE_ROUTE; traz oráculo específico, evidência visual, resultado de escrita e diferenças sintéticas. D019 e D020 registrados em 04-diagnostico-ui-ux.md. Não confundir cenário parcial com validação integral, nem execução em fixture com integração real.

## Reteste 05
128 IDs preservados, 13 oráculos atualizados. Reexecutar os 67 casos R04, adicionar F019/F031/F088/F110 (71 cenários UI), seis verificações HTTP separadas. F123 distingue aviso visível de bloqueio efetivo, não presume conformidade do toast ausente. F031/F110 usam fixture ampliada somente no caso correspondente; alterações de preparação não equivalem a escritas da UI. As integrações externas, IA e operações não exercitadas permanecem fora da certificação.

## Estado certificado de encerramento — 02/12/2026
Execução 46953684549: 71/71 cenários; 42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE. Coluna situacao da matriz de 128 IDs consolidada a partir de status_reteste do artefato. Referências estáticas originais preservadas; evidências executadas por ID no índice certificado. As operações não exercitadas/parciais seguem para respectivos PRs, sem promover automaticamente. F091 permanece PARTIAL (negrito certificado, demais estilos pendentes).
