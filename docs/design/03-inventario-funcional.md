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
