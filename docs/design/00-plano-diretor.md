# Digitalizador 2.0 — Academic Studio
WD-01 / 20 | 02/12/2026 | baseline 09caf585634eaaf5857e1d9e77f43db8a20792db

Objetivo: redesign cumulativo de apresentação, composição, navegação e interação; preservar regras de negócio, operações, dados, critérios, IA, exportação e integrações. Identidade oficial: C — Refined Teal, aprovada em 02/12/2026 no encerramento documental WD-01 (97/100). Implementação do Design System nos PRs correspondentes. Não mesclar sem aprovação explícita. Cada PR parte do anterior aprovado. Escopo WD-01: documentação, inventário estático, protótipos isolados e evidências. Não alterar src, dependências, workflows, banco ou configuração.

| PR | Escopo | Dependência |
|---|---|---|
| WD-01 | Auditoria inicial e prototipação | Baseline |
| WD-02 | Cores, temas e superfícies | WD-01 |
| WD-03 | Tipografia e iconografia | WD-02 |
| WD-04 | Espaçamentos e composição | WD-03 |
| WD-05 | Componentes básicos | WD-04 |
| WD-06 | Navegação global | WD-05 |
| WD-07 | Cabeçalhos e toolbars | WD-06 |
| WD-08 | Elementos flutuantes | WD-07 |
| WD-09 | Pesquisa, filtros e seleção | WD-08 |
| WD-10 | Digitalizar | WD-09 |
| WD-11 | Revisar digitalização | WD-10 |
| WD-12 | Banco de questões | WD-11 |
| WD-13 | Revisão interna | WD-12 |
| WD-14 | Catálogos | WD-13 |
| WD-15 | Análise de provas | WD-14 |
| WD-16 | Criar documento | WD-15 |
| WD-17 | Editores especializados | WD-16 |
| WD-18 | Microinterações | WD-17 |
| WD-19 | Responsividade, acessibilidade e desempenho | WD-18 |
| WD-20 | Auditoria integral e encerramento | WD-19 |

Fluxo: especificação → implementação em branch → evidências → auditoria A01–A15 → reteste → aprovação → merge autorizado. Não iniciar WD-02 enquanto WD-01 não for aprovado.

## Decisão de encerramento WD-01
Aprovação documental não implica autorização de merge. A infraestrutura de auditoria autorizada foi criada durante os retestes; esta consolidação não altera workflows ou scripts. WD-02 aguarda autorização posterior à integração. [Relatório definitivo](10-relatorio-final-wd01.md).
