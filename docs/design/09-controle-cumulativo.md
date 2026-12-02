# Controle cumulativo
Estado: 1/20 aprovados (5%); 0/20 integrados. WD-01 encerrado documentalmente, PR #283 em rascunho, merge pendente de autorização específica. WD-02 a WD-20 aguardam.
| PR | Estado |
|---|---|
| WD-01 — Auditoria inicial e prototipação | Aprovado e encerrado documentalmente — 97/100; 71/71; Refined Teal; merge não autorizado |
| WD-02 — Cores, temas e superfícies | Aguardando |
| WD-03 — Tipografia e iconografia | Aguardando |
| WD-04 — Espaçamentos e composição | Aguardando |
| WD-05 — Componentes básicos | Aguardando |
| WD-06 — Navegação global | Aguardando |
| WD-07 — Cabeçalhos e toolbars | Aguardando |
| WD-08 — Elementos flutuantes | Aguardando |
| WD-09 — Pesquisa, filtros e seleção | Aguardando |
| WD-10 — Digitalizar | Aguardando |
| WD-11 — Revisar digitalização | Aguardando |
| WD-12 — Banco de questões | Aguardando |
| WD-13 — Revisão interna | Aguardando |
| WD-14 — Catálogos | Aguardando |
| WD-15 — Análise de provas | Aguardando |
| WD-16 — Criar documento | Aguardando |
| WD-17 — Editores especializados | Aguardando |
| WD-18 — Microinterações | Aguardando |
| WD-19 — Responsividade, acessibilidade e desempenho | Aguardando |
| WD-20 — Auditoria integral e encerramento | Aguardando |

## Controle WD-01 — Reteste 05
R01 60/100; R02 66/100; R03 89/100; R04 93/100; R05 96/100 (execuções 46948085651 e 46948744067). 70/71 cenários e 6/6 contratos, matriz 128 IDs. Registro histórico anterior ao complemento: D025/D026/D027 registrados; 56 NOT_RUN e 28 PARTIAL. Consulte o estado final abaixo.

## Encerramento definitivo — 02/12/2026
Aprovação explícita da certificação complementar: 97/100, 71/71 cenários, 6/6 contratos, execução 46953684549. Refined Teal oficial. Matriz: 42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE, 0 FAIL. D025 resolvida, D028 registrada para WD-12/WD-17; demais destinos D019 WD-12, D020 WD-19, D026 WD-16, D027 WD-05. [Relatório definitivo](10-relatorio-final-wd01.md) e [índice de evidências](evidencias/indice-certificado-wd01.md). Não realizar merge nem iniciar WD-02 sem autorização específica.

## Início autorizado WD-02
WD-01 integrado: PR #283, commit 88e3f913aa3617a73a4f617187f252844d18f5fb, 97/100. 1/20 PRs integrados. WD-02 em implementação/auditoria, identidade Refined Teal. Ver [especificação](wd02/01-especificacao.md). Não integrar WD-02 nem iniciar WD-03 sem aprovação explícita.

## WD-02 — Reteste 01 autorizado
Execução inicial 46960321806: 142/142 cenários, 12/12 contratos, 140 capturas, 3.220/3.220 pares no candidato; falha de lint (WD02-D001), contraste composto (WD02-D002), aviso Node 20 (WD02-D003). Correções pontuais e novo gate para D002; aguardando execução e auditoria. [Registro do reteste](wd02/03-reteste-01.md). Sem aprovação A01–A15, merge ou WD-03.

## WD-02 — Reteste 02 autorizado
Reteste 01 (46963575009): 94/100, 142/142 cenários, 12/12 contratos, 14/15 gates. D001 resolvida, D002 pendente de certificação dinâmica, D003 manutenção. D004/D005 registradas e tratadas pontualmente no teste e na transição do ModeButton; D006 para WD-05/WD-19. [Protocolo R02](wd02/04-reteste-02.md). Aguardando execução e auditoria; sem merge ou WD-03.
