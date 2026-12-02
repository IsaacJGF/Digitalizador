# WD-02 — Relatório definitivo de encerramento documental
**Data:** 02/12/2026 | **PR:** #284 | **Branch:** codex/wd-02-cores-temas-superficies
**Aprovação expressa do titular:** 98/100, 142/142 cenários, 12/12 contratos HTTP, 40/40 comparativos dinâmicos, 15/15 critérios automatizados. Identidade oficial Refined Teal mantida. Encerramento documental autorizado; merge NÃO autorizado; WD-03 NÃO iniciado.
Baseline `88e3f913aa3617a73a4f617187f252844d18f5fb`; commit certificado `4c8fa804dbc30240f2c98adc21447c2e88f47d17`; [execução 46968310642](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642), success. A consolidação posterior é exclusivamente documental e não altera o objeto da certificação.
## 1. Escopo e parecer
WD-02 aprovado no escopo de cores, temas e superfícies. 2/20 PRs aprovados (10%), 1/20 integrado (5%); WD-01 integrado pelo PR #283. Paleta clara e escura com 42 tokens por tema, 46 pares de contraste por tema, superfícies, cores semânticas, gráficos e grupos de referência. Geometria, tipografia, iconografia, preferência de tema, dados e regras de negócio preservados no escopo verificado. A aprovação não equivale à homologação integral da aplicação.
## 2. Histórico comparativo
| Indicador | Inicial | R01 | R02 |
|---|---:|---:|---:|
| Cenários | 142/142 | 142/142 | 142/142 |
| Contratos | 12/12 | 12/12 | 12/12 |
| Capturas básicas | 140/140 | 140/140 | 140/140 |
| Protótipos históricos | 150/150 | 150/150 | 150/150 |
| Pares de tokens no candidato | 3.220/3.220 | 3.220/3.220 | 3.220/3.220 |
| Novos diagnósticos lint | 1 | 0 | 0 |
| Comparativos dinâmicos | não executados | 0/20 | 40/40 |
| Critérios automatizados | 13/14 | 14/15 | 15/15 |
| PNG | 512 | 552 | 592 |
| Pontuação A01–A15 | não atribuída | 94/100 | 98/100 |
## 3. Pontuação definitiva (avaliação humana)
| ID | Critério | R01 | R02 | Peso |
|---|---|---:|---:|---:|
| A01 | Escopo | 10 | 10 | 10 |
| A02 | Preservação funcional | 15 | 15 | 15 |
| A03 | Ausência de regressões | 10 | 10 | 10 |
| A04 | Qualidade estética | 9 | 9 | 10 |
| A05 | Design System | 8 | 8 | 8 |
| A06 | Hierarquia visual | 7 | 7 | 7 |
| A07 | Composição e espaçamento | 5 | 5 | 5 |
| A08 | Usabilidade | 8 | 8 | 8 |
| A09 | Interações | 4 | 5 | 5 |
| A10 | Acessibilidade | 3 | 4 | 5 |
| A11 | Responsividade | 4 | 4 | 4 |
| A12 | Consistência entre temas | 3 | 3 | 3 |
| A13 | Qualidade de código | 4 | 4 | 4 |
| A14 | Build/testes | 2 | 3 | 3 |
| A15 | Evidências | 2 | 3 | 3 |
| **Total** | | **94** | **98** | **100** |
Meta ≥95, sem bloqueio essencial no escopo. +4 pela certificação de interação, contraste, gates e evidências sincronizadas. Descontos: A04 −1 (limites da inspeção estética), A10 −1 (semântica e contraste inconclusivo no axe). Nenhuma nota emitida automaticamente pelo Actions.
## 4. Resultados técnicos e funcionais
Instalação congelada, build, typecheck, 3/3 testes unitários por versão PASS; lint baseline 3.319 erros/14 avisos, candidato 3.318/14, zero diagnósticos novos na comparação por arquivo/regra/severidade. Lint global não aprovado. 71 cenários idênticos por versão, seis contratos por versão, 27 escritas da interface no candidato e zero rejeições HTTP em seus cenários. F025/F034/F091/F110/F123 preservados. Testes negativos deliberados do contrato não são regressões. A fixture sintética foi executada em namespaces distintos, apenas loopback, sem rotas externas; adaptadores descartáveis restaurados. Instalação de dependências anterior ao runtime utilizou rede sem credenciais de produção.
**Intercorrência HTTP baseline:** em F001, GET catalog_instituicoes (select=*, order=nome.asc), HTTP 400, mensagem fixture: [Errno 104] Connection reset by peer. Registro em baseline/03-testes/fixture-audit.json, functional F001, fixture_errors. F001 permaneceu PASS e o candidato não apresentou a ocorrência; não classificar como regressão WD-02 ou causa raiz confirmada. Conservar o registro para eventual reprodução na infraestrutura.
## 5. Contraste dinâmico
40 pares (PDF/imagem × 2 temas × 5 tamanhos × 2 preferências de movimento), 80 sequências, 1.099 quadros e 2.198 razões de contraste de entrada/saída recalculadas na auditoria independente. Baseline: 560 quadros, 400 com falha, 40 sequências com falhas transitórias, 20/40 estados finais aprovados. Candidato: 539 quadros, zero falhas, 40/40 sequências e 40/40 estados finais aprovados (80 estados individuais dos dois botões). 80/80 mudanças reais, estabilizações e capturas sincronizadas. Mínimo observado do candidato claro 5,473:1, escuro 9,021:1, ambos ≥4,5:1; baseline claro 1,009:1, escuro 1,008:1. Estado ativo claro 5,473:1, escuro 10,673:1; inativo claro 5,631:1, escuro 9,021:1. Quatro intervalos estáveis e ausência de animações pendentes; captura animations="allow" entre leituras concordantes. A classe transition-shadow limita a transição a box-shadow no ModeButton, mantendo cores e geometria. A sombra permanece animada também com movimento reduzido; amostragem rAF não prova todos os instantes contínuos nem todas as microinterações.
## 6. Visual e acessibilidade
70 capturas por versão, 5 resoluções e 2 temas em 7 rotas. 3.220/3.220 pares do candidato; 42 tokens por tema correspondentes; menor contraste textual dos pares 4,603:1. 150/150 protótipos históricos. 592 PNGs (150 protótipos, 140 básicas, 142 cenários, 80 estados específicos, 80 dinâmicas), 14 DOCX íntegros, não homologar paginação. Na comparação com R01: 198/220 capturas básicas e estados específicos idênticas, 22 modificadas avaliadas visualmente e 80 novos estados inspecionados; demais por integridade/métricas e avaliação anterior. Nenhuma regressão estética relevante identificada no escopo. Métricas de layout idênticas nas 70 combinações; 14 ocorrências de overflow de tablet preexistentes (WD01-D020) mantidas para WD-19.
Axe: baseline 9 ocorrências de contraste, candidato zero detectadas; permanecem 20 botões sem nome, 18 campos sem rótulo, 2 ocorrências ARIA; 5 auditorias do candidato com contraste inconclusivo. Não declarar conformidade WCAG integral. D005 do WD-01 atendida no escopo dos pares e estados medidos, avaliação integral em WD-19.
## 7. Matriz e divergências
[Matriz WD-02](matriz-wd02.csv) reproduz integralmente o CSV certificado, preservando os 128 IDs e as classificações WD-01: 42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE, 0 FAIL. 71 cenários aprovados em cada versão, não 128 operações homologadas. F091 continua PARTIAL na operação abrangente; F123 bloqueio funcional certificado, aviso visual pendente. A matriz histórica [WD-01](../08-matriz-preservacao-funcional.csv) não foi modificada.
[Divergências finais](06-divergencias-e-limitacoes.md): WD02-D001/D002/D004/D005 resolvidas no escopo; WD02-D003 manutenção não bloqueante; WD02-D006 WD-05/WD-19. As ocorrências WD-01 continuam destinadas aos PRs respectivos. Intercorrência baseline documentada sem classificação de regressão.
## 8. Evidências e autorização
[Índice certificado](07-indice-evidencias.md), [artefato 15655515076](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642/artifacts/15655515076). Arquivo primário preservado; cópia externa recomendada devido à retenção finita. Nenhum Reteste 03 necessário. Nenhum código, script, workflow, protótipo, paleta, dependência ou matriz original alterado nesta consolidação. O commit documental usa [skip ci] para não iniciar nova repetição não autorizada. Conferir checks obrigatórios e integridade antes de eventual merge específico. PR #284 permanece rascunho; merge depende de autorização separada; WD-03 depende de nova autorização após integração.
