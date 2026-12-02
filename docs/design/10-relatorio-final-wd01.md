# WD-01 — Relatório definitivo de encerramento documental
**Data:** 02/12/2026 | **PR:** #283 | **Branch:** codex/wd-01-auditoria-baseline
**Decisão do titular:** certificação complementar aprovada, 97/100, 71/71; identidade oficial Refined Teal. Encerramento documental autorizado; merge NÃO autorizado; WD-02 NÃO iniciado.
**Baseline:** `09caf585634eaaf5857e1d9e77f43db8a20792db`. **Commit certificado:** `efac89a9929e37a42a8b40fd387932975b803c17`. [Execução 46953684549](https://github.com/IsaacJGF/Digitalizador/actions/runs/46953684549) — success. A consolidação subsequente é exclusivamente documental, não reclassifica os resultados do commit certificado.
## 1. Parecer
WD-01 aprovado técnica e documentalmente, aguardando autorização específica de merge. 1/20 PRs aprovados, 0/20 integrados. Escopo preparatório: preservar regras, dados e integrações; estabelecer baseline, protótipos e matriz de regressão. Não é homologação integral da aplicação.
## 2. Evolução e nota
| Etapa | Cenários PASS/total executados | Pontuação |
|---|---:|---:|
| R01 | 0/0 | 60 |
| R02 | 0/0 | 66 |
| R03 | 21/22 | 89 |
| R04 | 58/67 | 93 |
| R05 | 70/71 | 96 |
| R05 complementar | 71/71 | 97 |

| Rubrica WD-01 | Pontos |
|---|---:|
| Inventário e preservação funcional | 24/25 |
| Validação técnica | 20/20 |
| Evidências reais do baseline | 20/20 |
| Qualidade dos protótipos | 18/20 |
| Integridade e rastreabilidade | 10/10 |
| Documentação | 5/5 |
| **Total** | **97/100** |
Meta ≥95, sem impeditivo essencial no escopo WD-01. Nota humana da auditoria, não escore do Actions. Perda: cobertura incompleta da matriz (1) e limitações visuais/acessibilidade (2). Não confundir rubrica preparatória com A01–A15 dos PRs de implementação.
## 3. Resultados finais
- 71/71 cenários Playwright, 6/6 contratos HTTP, 70/70 capturas básicas, 150/150 protótipos (50 por proposta), 1.530 verificações, 300/300 pares de tokens; 30 auditorias axe sem violações detectadas, todas com contraste inconclusivo. 331 PNGs (150 + 70 + 71 + 40 estados), sete DOCX íntegros; não homologar diagramação completa.
- Build, typecheck, instalação congelada e 3/3 testes unitários por versão aprovados; lint permanece com 3.319 erros e 14 avisos preexistentes em cada versão, zero diagnósticos novos. Não declarar lint aprovado.
- Namespace distinto do runner, apenas loopback, nenhuma rota externa; adaptador apenas em cópia descartável restaurada; fixture reinicializada. 2.533 requisições, 22 cenários com escrita, 27 escritas bem-sucedidas da interface, zero rejeições da interface; três HTTP 400 deliberados do contrato. Inclusão F025, duplicação F034 e persistência F091 comprovadas na fixture, não no Supabase real.
- F091: marcação `**WD04**`, texto visível em span, font-weight computado 700, POST 204, GET 200 com o mesmo ID `15bb15f6-0ac2-40e6-9140-ae3b281cc961`; quatro registros originais intactos, quinto criado. Cenário PASS, operação abrangente PARTIAL (itálico, sublinhado e destaque pendentes).
- F123: bloqueio de PAS incompatível e controle ENEM positivo, toast não observado (D026).
- 42 PASS, 29 PARTIAL, 0 FAIL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE. Total 128; 71 cenários aprovados não equivalem a 128 operações certificadas.
## 4. Decisão visual oficial
C — **Refined Teal** selecionado explicitamente pelo titular. Referência: [protótipos](06-prototipos.md) e [HTML original](prototipos/index.html), blob 39d9d6eda784f4ad4878391c887653fa96512b20, mantido sem alteração. Superfícies quentes, navegação lateral acadêmica, agrupamentos editoriais, propriedades abaixo do editor e resumo acima da lista; tema claro e escuro. Paleta clara de referência: #F7F5EF, #EAE8DF, #0F766E, #24342F. Menor razão medida 4,603:1; validar tokens/estados em WD-02/WD-19. Não é homologação do Design System implementado. Soft Blue e Neutral Productivity permanecem alternativas históricas.
## 5. Controle de divergências
D013, D014, D015 (escopo WD-01), D016 (tokens previstos), D018, D021, D022, D023, D025 resolvidas; D017 consolidada com limitações; D024 resolvida funcionalmente. D019 → WD-12; D020 → WD-19; D026 → WD-16; D027 → WD-05; D028 → WD-12 e WD-17. As ocorrências originais D001–D012 permanecem no diagnóstico e serão tratadas nos respectivos PRs. D028 é observação a investigar, não regressão comprovada ou bloqueio de F091.
## 6. Limitações e transferência
Preservar [limitações atualizadas](evidencias/limitacoes.md), [matriz](08-matriz-preservacao-funcional.csv) e [diagnóstico](04-diagnostico-ui-ux.md). Operações PARTIAL e NOT_RUN exigem aprofundamento no PR responsável, sem promover por inferência. Sem acesso a produção, sem validação real de RLS, triggers, armazenamento, IA e serviços externos. Validação visual não integral, sem certificação WCAG; 14 ocorrências de overflow de 15 px em tablet permanecem em D020. [Índice de evidências e hashes](evidencias/indice-certificado-wd01.md). Preservar protótipos e infraestrutura de auditoria. Não realizar Reteste 06.
## 7. Gate de integração
A aprovação documental de 02/12/2026 NÃO autoriza merge. Manter PR #283 aberto em rascunho e main no baseline. Antes de eventual merge autorizado, reconferir head, diff e checks; nenhum arquivo de produção pode mudar. Após integração, somente autorização expressa permite iniciar WD-02. A consolidação não altera os testes e usa [skip ci] para não iniciar uma repetição não autorizada do workflow.
