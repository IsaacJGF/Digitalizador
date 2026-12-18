# Controle cumulativo
**Estado atual** — 12/20 homologados (60%) e 12/20 integrados (60%). Média das doze etapas homologadas de 98,08/100. WD-01/02/03/04/05 integrados pelos PRs #283/#284/#285/#286/#287. WD-05 homologado definitivamente (99/100) e integrado em `c930b57a6f884227eb4818132b9e607cccd71343`. WD-06 homologado definitivamente com 99/100 e integrado pelo PR #291 em `a82d168f877f6c8ef1abb7102420b0bc5f47fb15`. WD-07 homologado com 99/100 e integrado pelo PR #292. WD-08 homologado com 98/100 e integrado pelo PR #293. WD-09 homologado com 98/100 e integrado pelo PR #294. WD-10 homologado com 98/100 e integrado pelo PR #295. WD-11 homologado com 98/100 e integrado pelo PR #296. WD-12 homologado com 98/100 e integrado pelo PR #297. WD-13 em desenvolvimento e validação. WD-14 a WD-20 aguardam autorização específica.

| PR | Estado |
|---|---|
| WD-01 — Auditoria inicial e prototipação | Aprovado e integrado — 97/100; 71/71; Refined Teal; merge 88e3f913aa3617a73a4f617187f252844d18f5fb |
| WD-02 — Cores, temas e superfícies | Aprovado e integrado — 98/100; 142/142; 12/12; 40/40; 15/15; merge bf41a9b7b7084cb1fbf9242bdc8e5eee38980874 |
| WD-03 — Tipografia e iconografia | Aprovado e integrado — 98/100; 21/21; 716/716; 267/267; 40/40; 320/320; 142/142; merge b1e7618ba61175f1552a5e6169aee049d5a91f51 |
| WD-04 — Espaçamentos e composição | Aprovado e integrado — 97/100; 27/27; 70/70; 40/40; 124/124; 142/142; 12/12; merge cb01ce4308b1fa6c0cc47d12a27204b23fd30458 |
| WD-05 — Componentes básicos | Aprovado e integrado — 99/100; R01 34/34 gates; 142/142; 12/12; 192/192 no candidato; merge c930b57a6f884227eb4818132b9e607cccd71343 |
| WD-06 — Navegação global | Aprovado e integrado — 99/100 após Reteste 01 certificado. PR #291, merge a82d168f877f6c8ef1abb7102420b0bc5f47fb15 |
| WD-07 — Cabeçalhos e barras de ações | Aprovado e integrado com 99/100 pelo PR #292 em 72e5111857027417b4eb68be1a81f96a3165c593 |
| WD-08 — Elementos flutuantes | Aprovado e integrado com 98/100 pelo PR #293 em a3dd4d005fc88cde18aa19a31b3ad3168cf50052 |
| WD-09 — Pesquisa, filtros e seleção | Aprovado e integrado com 98/100 pelo PR #294 em b61cc4c3d1bc7f47b98167ff7974bef5aabed951 |
| WD-10 — Digitalizar | Aprovado e integrado com 98/100 pelo PR #295 em 994314411fdb209cc6783ccb54490f8608aebf42 |
| WD-11 — Revisar digitalização | Aprovado e integrado com 98/100 pelo PR #296 em 86786e7e4ff78c1a4fae1f8d66535beda3419dc2 |
| WD-12 — Banco de questões | Aprovado e integrado com 98/100 pelo PR #297 em d4e1d475ed926b2ffae4aca13f854e787f487d9a |
| WD-13 — Revisão interna | Em validação, auditoria pendente |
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

## Encerramento documental WD-02 — 02/12/2026
Aprovação expressa: 98/100 (R01 94/100), 142/142 cenários, 12/12 contratos, 40/40 comparativos dinâmicos, 15/15 critérios, execução 46968310642. Matriz 128 IDs e limitações preservadas; D001/D002/D004/D005 resolvidas no escopo, D003 manutenção, D006 WD-05/19. Intercorrência HTTP 400 F001 somente baseline registrada. [Relatório definitivo](wd02/05-relatorio-definitivo.md), [matriz WD-02](wd02/matriz-wd02.csv), [divergências](wd02/06-divergencias-e-limitacoes.md) e [índice](wd02/07-indice-evidencias.md). 2/20 aprovados, 1/20 integrado. Não realizar merge, Reteste 03 ou WD-03 sem autorização específica.

## Início autorizado WD-03
WD-01 integrado (97/100), WD-02 integrado (98/100) PR #284, merge bf41a9b7b7084cb1fbf9242bdc8e5eee38980874. 2/20 aprovados e integrados (10%). WD-03 tipografia/iconografia em implementação e validação; Refined Teal preservado. [Especificação](wd03/01-especificacao.md). Sem aprovação presumida, merge ou WD-04.

## WD-03 — Reteste 01 autorizado
Primeira execução 46974465744: 93/100, 20/21 gates, 142/142 cenários, 12/12 contratos. WD03-D001/D002 em correção pontual e certificação; WD03-D003 encaminhada a WD-06/WD-19. [Registro e protocolo](wd03/03-reteste-01.md). 2/20 integrados. Sem merge ou WD-04.

## Encerramento documental WD-03 — 02/12/2026
Aprovação expressa: 98/100 (inicial 93/100), 21/21 gates, 142/142 cenários, 12/12 contratos, 716/716 metadados, 267/267 badges, 40/40 estados, 320/320 verificações, 70/70 títulos, 4.353/4.353 ícones, 40/40 comparativos dinâmicos. Execução 46978757216. D001/D002 resolvidas; D003 WD-06/WD-19, 56 compressões preexistentes. Matriz 128 IDs e limitações preservadas. [Relatório](wd03/04-relatorio-definitivo.md), [certificação](wd03/05-certificacao-tipografica-iconografica.md), [matriz](wd03/matriz-wd03.csv), [divergências](wd03/06-divergencias-e-limitacoes.md), [índice](wd03/07-indice-evidencias.md). 3/20 aprovados, 2/20 integrados; sem Reteste 02, merge ou WD-04 até autorização específica.

## Início autorizado WD-04
WD-03 integrado no commit b1e7618ba61175f1552a5e6169aee049d5a91f51 (PR #285, 98/100). 3/20 integrados. WD-04 em validação, [especificação](wd04/01-especificacao.md). Sem aprovação presumida, merge ou WD-05.

## Encerramento documental WD-04 — 02/12/2026
Aprovação expressa 97/100, 27/27 gates, 70/70 pares básicos, 40/40 estados, 124/124 regiões, 142/142 cenários, 12/12 contratos, 40/40 pares dinâmicos. Execução 46984728001. Preservadas certificações WD-01/02/03 e matriz 128 IDs. WD04-D001 leve, comparador de lint omite dois avisos idênticos reconciliados nos logs; WD-20 aperfeiçoar cobertura. [Relatório](wd04/03-relatorio-definitivo.md), [certificação](wd04/04-certificacao-composicao.md), [matriz](wd04/matriz-wd04.csv), [divergências](wd04/05-divergencias-e-limitacoes.md), [índice](wd04/06-indice-evidencias.md). 4/20 aprovados, 3/20 integrados. Sem Reteste 01, merge ou WD-05 até autorização específica.

## Início autorizado WD-05
WD-04 integrado em cb01ce4308b1fa6c0cc47d12a27204b23fd30458. 4/20 integrados (20%). WD-05 em validação, WD01-D027 e parcela WD02-D006 investigadas; WD04-D001 preservada para WD-20. [Especificação](wd05/01-especificacao.md). Sem aprovação presumida, merge ou WD-06.

## WD-05 — Reteste 01 autorizado
Auditoria inicial: 93/100; 33/34 gates (sete diagnósticos Prettier adicionais); reteste obrigatório. WD05-D001 a D004 registradas no [protocolo R01](wd05/03-reteste-01.md). WD01-D027 e parcela WD02-D006 a recertificar; WD04-D001 permanece WD-20. Estado: reteste em execução, sem homologação, merge ou WD-06.

## Encerramento definitivo WD-05 — 17/12/2026

Aprovação expressa do titular do projeto: homologação definitiva do Reteste 01 com **99/100** (auditoria inicial: 93/100, 33/34 gates; execução 46997783825). Reteste 01 concluído com sucesso na [execução 50055728840](https://github.com/IsaacJGF/Digitalizador/actions/runs/50055728840), commit certificado `c190cbede134beac1dbeea43a0365319c9692395`, PR [#287](https://github.com/IsaacJGF/Digitalizador/pull/287), base WD-04 `cb01ce4308b1fa6c0cc47d12a27204b23fd30458`. O commit desta atualização é exclusivamente documental; a certificação refere-se ao commit executado indicado acima.

- Aceite A01–A15: 99/100; A10 (acessibilidade) 4/5; demais critérios com pontuação integral no escopo certificado. 34/34 gates, incluindo os 27 herdados; 142/142 cenários (71/71 por versão), 12/12 contratos HTTP, 150/150 protótipos, 40/40 contrastes dinâmicos sincronizados (mínimo 5,473:1), isolamento loopback e restauração dos ambientes comprovados.
- Laboratório: 384/384 verificações executadas (48 por caso, oito casos); candidato 192/192 aprovadas, baseline 95/192 perante o contrato ampliado. 136/136 comparações geométricas, foco real por teclado, anel/offset 2/2 px, tokens e contraste, badges semânticos, estados hover/active, seletores e transição assíncrona real F084 (aria-busy e disabled false→true→false). 
- Preservação WD-01–WD-04: Refined Teal, tipografia/iconografia, 70/70 pares básicos e títulos, 40/40 estados específicos, 124/124 instâncias de regiões, 716 metadados e 267 badges por versão, 320/320 verificações tipográficas específicas. 237 pares de capturas de dimensões iguais (170 idênticos pixel a pixel, 67 diferentes e inspecionados em folhas comparativas); 624 PNG e 14 DOCX íntegros. F049 e F127__editor-hierarquia idênticos; F127 final diferença de 0,22% restrita ao foco do seletor.
- Matriz funcional: 128 IDs e classificação histórica preservados (42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE, 0 FAIL). Não equiparar integridade dos 128 IDs a execução de 128 operações. Não promover casos parciais ou não executados.
- WD05-D001, D002, D003 resolvidas no escopo do R01; WD05-D004 esclarecida e certificada: a troca nominal de utilitário de sombra Card não produziu redução estética computada; geometria e sombra preservadas em ambos os temas/viewports. Nenhum Reteste 02 obrigatório.
- WD01-D027 recertificada: CatalogSelect com estado controlado incl. string vazia; F019 PASS, POST 204 e classificação Mecânica/Cinemática/Movimento uniforme na fixture; avisos React controlled/uncontrolled 3→0 no F019 e 8→0 no laboratório.
- WD02-D006: parcela aplicável a WD-05 certificada, não encerramento integral. Axe: 40→2 ocorrências de nós nas rotas e 6→0 no laboratório; 22 incompletas por versão. Permanecem dois nós de violação estrutural tablist/aria-required-children em Revisão interna (claro/escuro). Preservar encaminhamentos aos módulos estruturais posteriores/WD-19; não declarar plena conformidade WCAG.
- WD04-D001 preservada para WD-20: comparador histórico inalterado, dois avisos sem regra reconciliados manualmente; aperfeiçoamento futuro. Lint bruto baseline 3318 erros/14 avisos, candidato 3301 erros/14 avisos, avisos idênticos; zero diagnósticos acrescentados e 17 erros a menos que a baseline. Lint absoluto permanece FAIL por dívida preexistente, gate relativo PASS; não houve formatação global. Instalação, build, typecheck e testes PASS em ambas as versões.
- Limitações preservadas: validação em fixture sintética isolada (sem acesso à produção ou integrações externas); contraste em pares e estados cobertos, não WCAG global; composição em áreas e filhos diretos dos grids selecionados, não todas as páginas/elementos; fontes dependem do SO, sem certificação multiplataforma; capturas e medições não equivalem a teste exaustivo de todas as interações. Estados ativos e hover medidos durante a interação, não necessariamente capturados individualmente; relógio fixado apenas no navegador isolado. Auditoria documental e visual das evidências reais do GitHub, sem segunda execução local independente. Preservadas todas as ressalvas históricas WD-01 a WD-04 e respectivos destinos.
- Evidências: artefato GitHub #17117468817 (run 50055728840), `digitalizador-wd05-reteste-01.zip`, 700/700 entradas do manifesto verificadas (CRC, tamanho e SHA-256). SHA-256 do ZIP interno: `ccf90f2b9d0912b840c97640b6c993af57aaecb5620ffd9a30faf1c5776247b6`. Auditoria independente entregue: `WD05_R01_auditoria_independente.zip` (rubrica, divergências, gates, verificações e comparações). SHA-256: `67c5e08516dbbb8ad6c97f6ef6439f2cff3babdf15930f4510e07f1041b35087`. [Protocolo do reteste](wd05/03-reteste-01.md).

**Estado administrativo à época da homologação (histórico):** 5/20 aprovados (25%); 4/20 integrados (20%); média das cinco etapas aprovadas 97,8/100. WD-05 homologado definitivamente, sem merge e sem autorização para integrar o PR #287; WD-06 não iniciado e WD-06 a WD-20 aguardam autorização específica. Não realizar merge, acessar banco de produção, iniciar WD-06 ou executar alterações funcionais com esta homologação.

## Integração autorizada WD-05 — 17/12/2026

Autorização expressa do titular para o merge, posterior à homologação definitiva de 99/100. PR [#287](https://github.com/IsaacJGF/Digitalizador/pull/287) integrado na `main`, merge commit `c930b57a6f884227eb4818132b9e607cccd71343`, por merge commit comum, sem reescrever histórico. Head integrado `580e6d27781b42e04f955d6dd6ac5c0a49a38a16`; commit funcional certificado R01 `c190cbede134beac1dbeea43a0365319c9692395`. Validação automática adicional do head documental: [execução 50059200075](https://github.com/IsaacJGF/Digitalizador/actions/runs/50059200075) concluída com success (incluindo agregador final); não representa alteração da rubrica nem reteste obrigatório adicional.

A `main` havia avançado até `a841894f34e0ac4152f748d8fff186d1bc1ce13e` por PRs de Revisão Interna (até #290). Conferência pré-merge constatou 28 arquivos no WD-05 e 24 arquivos nas alterações paralelas, sem caminhos de arquivo sobrepostos. Comparações do merge simulado preservaram os dois conjuntos de mudanças e o merge real possui os dois pais esperados e a mesma árvore Git do merge simulado (`a2ce966c43c381aabf7c1a6d0dc78c54b705c4fb`). Não confundir integração sem conflito e árvore preservada com nova certificação funcional conjunta de todos os PRs paralelos; os 99/100 e os resultados do R01 seguem vinculados ao commit certificado e seu contexto de base WD-04. Os escopos e limitações históricos permanecem íntegros.

**Estado administrativo na integração do WD-05 (histórico)** — 5/20 aprovados e integrados (25%); média das cinco etapas homologadas: 97,8/100. WD01-D027 recertificada; WD02-D006 parcela WD-05 certificada e remanescentes preservados; WD04-D001 mantida para WD-20. WD-05 encerrado e integrado; WD-06 a WD-20 aguardam. Não iniciar WD-06 sem autorização específica, não acessar banco de produção e não realizar alterações funcionais adicionais neste encerramento.

## Início autorizado WD-06 — 17/12/2026
Baseline integrado `ba6dea1877195335b8857cd5c2c62cdaa817f219`, inclui WD-05 (99/100, PR #287) e mudanças independentes da Revisão Interna. 5/20 aprovados e integrados (25%). WD-06 em implementação/auditoria, [especificação](wd06/01-especificacao.md). Nenhuma pontuação, aprovação ou integração presumida. Todas as ressalvas anteriores preservadas; não integrar WD-06 nem iniciar WD-07 sem aprovação específica.

## WD-06 — Reteste 01 autorizado em 17/12/2026
Execução 50095348783, PR #291, nota inicial 89/100. 21/37 critérios e 262/262 verificações de navegação. WD06-D001 a D005 encaminhadas ao [Reteste 01](wd06/02-reteste-01.md). Aguardando auditoria, sem homologação presumida. 5/20 integrados. Sem merge ou WD-07.

## Encerramento definitivo WD-06 — 17/12/2026

Por aprovação expressa do responsável, o Reteste 01 está certificado e o WD-06 homologado definitivamente com **99/100** (nota inicial de 89/100). Reteste 02 dispensado. A certificação corresponde ao commit `2152cff5f4bd4ccef25a825924cb2b22ba08cbed` do [PR #291](https://github.com/IsaacJGF/Digitalizador/pull/291), comparado à base `ba6dea1877195335b8857cd5c2c62cdaa817f219` na [execução 50102766284](https://github.com/IsaacJGF/Digitalizador/actions/runs/50102766284). O registro administrativo é posterior ao commit testado.

- Passaram 43/43 critérios, 142/142 cenários, 12/12 contratos HTTP originais, 262/262 verificações de navegação, 384/384 de componentes nas duas versões somadas e 150/150 protótipos. Foram validados 70 pares básicos, 40 estados específicos, 40 comparações dinâmicas e os limites de 1279 e 1280 px nos dois temas.
- WD06-D001 a D005 atendidas no escopo do [protocolo](wd06/02-reteste-01.md). Foram corrigidos o simulador da revisão, a formatação, a avaliação do link de salto e o comparador F127. Foram validados os controles adicionais de console, dados, foco e ARIA.
- A10 recebeu 4/5. Persistem resultados inconclusivos do axe para `aria-hidden-focus`, `aria-valid-attr-value`, `color-contrast` e `aria-prohibited-attr`. A violação crítica `aria-required-children` em `tablist` aparece em duas cenas por versão. Permanece recomendada revisão manual com tecnologia assistiva. A homologação não certifica conformidade WCAG integral.
- O lint continua falhando sem novos diagnósticos. Permanecem 3.056 erros na base e 3.055 no candidato, com 13 avisos por versão. WD04-D001 permanece para WD-20. Preservado o aviso comum sobre questões incompatíveis com o Modelo PAS.
- WD01-D003 e WD03-D003 atendidas na amostra. WD01-D027 preservada em CatalogSelect/F019. WD02-D006 permanece parcial e WD01-D020 segue para WD-19. Mantêm-se WD01-D002, D019, D026, D028 e todas as demais ressalvas históricas. A matriz de 128 operações conserva 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. O reteste usou dados simulados em isolamento.
- Evidências arquivadas em `digitalizador-wd06-reteste-01.zip` (SHA-256 `229214bd57b6759662daee111ded302407f68e778daa70bffddbf30558d83945`) e `WD06_R01_auditoria_independente.zip`.

**Saldo na homologação do WD-06 (histórico)** — 6/20 aprovados (30%), 5/20 integrados (25%) e média de 98/100. O PR #291 permanece em rascunho. O merge e o início do WD-07 dependem de autorização específica.

## Integração definitiva do WD-06 — 17/12/2026

Com autorização expressa, o [PR #291](https://github.com/IsaacJGF/Digitalizador/pull/291) foi integrado à `main` sem conflitos pelo [commit a82d168](https://github.com/IsaacJGF/Digitalizador/commit/a82d168f877f6c8ef1abb7102420b0bc5f47fb15) às 15h01 de Brasília.

A base permaneceu em `ba6dea1877195335b8857cd5c2c62cdaa817f219`. Entre o [Reteste 01 certificado](https://github.com/IsaacJGF/Digitalizador/actions/runs/50102766284) em `2152cff5f4bd4ccef25a825924cb2b22ba08cbed` e a ponta do PR `de4de9fb6d831e79674fbff58d9e09de9ece68d1`, somente este controle cumulativo mudou. A [validação final](https://github.com/IsaacJGF/Digitalizador/actions/runs/50117276215) passou. A comparação do merge com a ponta do PR confirmou conteúdo idêntico. A integração preserva a nota de 99/100, a matriz de 128 operações e todas as ressalvas do encerramento, incluindo A10, as limitações do ambiente simulado e os encaminhamentos para WD-19 e WD-20.

**Saldo à época da integração do WD-06** — 6/20 etapas homologadas e integradas (30%), média de 98/100. WD-07 não iniciado. WD-07 a WD-20 aguardam autorização específica.

## Início autorizado WD-07 — 17/12/2026

[Especificação](wd07/01-especificacao.md) e validação isolada sobre 23e70a8597a5e3a3dcf37b2a965f3911a8cac4cd. Mantidas as seis homologações e integrações (30%, média 98/100) e todas as ressalvas históricas. Auditoria independente A01–A15 pendente. Sem homologação automática, merge ou início do WD-08.

## Homologação definitiva do WD-07 — 17/12/2026

O responsável aprovou o parecer independente A01–A15 de **99/100** para o [PR #292](https://github.com/IsaacJGF/Digitalizador/pull/292). Base `23e70a8597a5e3a3dcf37b2a965f3911a8cac4cd` e candidato auditado `0504a8bb5a6f27d22622b24d44a8b5301aa437d7`. A10 recebeu 4/5 e os demais critérios receberam pontuação integral.

- A [execução auditada](https://github.com/IsaacJGF/Digitalizador/actions/runs/50157509334) passou nas 51 verificações. Foram conferidos 824 arquivos, 142 cenários funcionais, 12 contratos HTTP simulados, 150 protótipos, 384 verificações de componentes, 112 medições de cabeçalhos e 120 passos de teclado. A auditoria recalculou métricas das evidências sem repetir a suíte completa.
- WD07-D001 teve o seletor de foco corrigido. A duplicidade de main na Revisão Interna permanece. WD07-D002 e D003 foram resolvidas no recorte testado. F049 manteve 33 px nas três medições de cada versão.
- Permanecem as duas ocorrências críticas herdadas de aria-required-children e os resultados inconclusivos do axe. O lint falha com 3.073 erros e 13 avisos por versão. Houve 25 substituições de mensagens de formatação sem aumento por arquivo, regra ou severidade.
- Mantidas todas as ressalvas históricas, inclusive os encaminhamentos para WD-19 e WD-20. A matriz conserva 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. O ambiente simulado limita as conclusões sobre integrações reais e acessibilidade global.
- Evidências em `digitalizador-wd07-evidencias.zip` (SHA-256 `61f94e85ced6fb67541b38461e1ec781d199bf8a2041d61e0d4844fd1ece165f`) e `WD07_auditoria_independente.zip`.

**Saldo na homologação do WD-07** — 7/20 etapas homologadas (35%), 6/20 integradas (30%) e média de 98,14/100. O merge e o início do WD-08 aguardam autorização específica.

## Integração definitiva do WD-07 — 17/12/2026

O responsável autorizou a integração do [PR #292](https://github.com/IsaacJGF/Digitalizador/pull/292) e o início do WD-08. A [validação final](https://github.com/IsaacJGF/Digitalizador/actions/runs/50172054189) passou em `d1a4dff53eb69b3a8ff76fa4dad0eeca9b993b43`. Apenas o controle cumulativo mudou desde a auditoria. A comparação com o [merge 72e5111](https://github.com/IsaacJGF/Digitalizador/commit/72e5111857027417b4eb68be1a81f96a3165c593) confirmou conteúdo idêntico. Permanecem as ressalvas de acessibilidade, lint e cobertura.

**Saldo após integração** — 7/20 homologados e integrados (35%), média 98,14/100. WD-08 autorizado em branch separada. WD-09 a WD-20 aguardam autorização.

## Início autorizado do WD-08 — 17/12/2026

[Especificação](wd08/01-especificacao.md). Base integrada `e6e0bb5709dd2d9a8f68aaea5fa82c1c335bcb6d`. A etapa cobre as barras de seleção e salvamento. Permanecem válidas as sete homologações, a matriz de 128 operações e as ressalvas históricas. Aguardando evidências e auditoria A01–A15. Sem aprovação automática ou início do WD-09.

## Homologação definitiva do WD-08 — 17/12/2026

O responsável aprovou o parecer independente A01–A15 de **98/100** para o [PR #293](https://github.com/IsaacJGF/Digitalizador/pull/293). Base `e6e0bb5709dd2d9a8f68aaea5fa82c1c335bcb6d` e candidato auditado `7a5e388a0b0a44a608c646ff7709315540e9cfb1`. A10 recebeu 4/5 e A15 recebeu 2/3. Os demais critérios receberam pontuação integral.

- A [execução auditada](https://github.com/IsaacJGF/Digitalizador/actions/runs/50175791433) passou em 59/59 verificações. Foram conferidos 953 arquivos, 142 resultados funcionais (71 por versão), 12 contratos HTTP simulados, 150 protótipos, 384 verificações de componentes e 32 pares de capturas das barras.
- A distância entre o fim do rodapé e o topo das barras passou a ser de 18 a 46 px. Na largura de 320 px, a barra de seleção ficou com 296 px e margens de 12 px.
- WD08-D001, leve, segue para a próxima validação cumulativa. Em 12 capturas iniciais após redimensionamento, o último botão já tinha foco. Reiniciar o foco fora da barra a cada tamanho, registrar o repouso e verificar por teclado o foco visível em cada comando. A auditoria dispensou novo reteste da interface nesta etapa.
- Permanecem as duas ocorrências críticas herdadas de aria-required-children, resultados inconclusivos do axe, duplicidade de main e demais ressalvas históricas. O lint continua falhando com 3.073 erros e 13 avisos por versão, sem acréscimos. A matriz mantém 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. Os testes com dados sintéticos não certificam produção, teclado virtual, áreas seguras físicas ou conformidade WCAG integral.
- Evidências em `digitalizador-wd08-evidencias.zip` (SHA-256 `7d4191eef9fc4f11f7d46b93dc77f65c2022afae6bc391e196600266d0507dc8`), `WD08_auditoria_independente.zip` e `WD08_comparativo.html`.

**Saldo na homologação do WD-08** — 8/20 etapas homologadas (40%), 7/20 integradas (35%) e média de 98,13/100. A integração e o WD-09 dependem de autorização específica.

## Integração definitiva do WD-08 — 17/12/2026

O responsável autorizou a integração do [PR #293](https://github.com/IsaacJGF/Digitalizador/pull/293) e o início do WD-09. A [validação final](https://github.com/IsaacJGF/Digitalizador/actions/runs/50180704471) passou em `67f1ac125df50767cae3c669819eade9c3d20d25`. Desde a auditoria, apenas este controle mudou. A revisão de código terminou sem apontamentos e a comparação com o [merge a3dd4d0](https://github.com/IsaacJGF/Digitalizador/commit/a3dd4d005fc88cde18aa19a31b3ad3168cf50052) confirmou conteúdo idêntico. Permanecem todas as ressalvas, inclusive WD08-D001 para a validação cumulativa.

**Saldo após integração** — 8/20 homologados e integrados (40%), média 98,13/100. WD-09 autorizado em branch separada. WD-10 a WD-20 aguardam autorização.

## Início autorizado do WD-09 — 17/12/2026

[Especificação](wd09/01-especificacao.md). Base integrada `431a2379cc303f526b21a499a3ae63759c063153`. O WD-09 inclui nova coleta para WD08-D001. Permanecem as oito homologações, a matriz de 128 operações e todas as ressalvas anteriores. Aguardando evidências e auditoria A01–A15. Sem homologação automática, integração ou início do WD-10.

## Homologação definitiva do WD-09 — 17/12/2026

O responsável aprovou o parecer independente A01–A15 de **98/100** para o [PR #294](https://github.com/IsaacJGF/Digitalizador/pull/294). Base `431a2379cc303f526b21a499a3ae63759c063153` e candidato auditado `df0221f12c330430532b126e38a2246d07684b6e`. A09 recebeu 4/5 e A10 recebeu 4/5. Os demais critérios receberam pontuação integral.

- O [Reteste 02](https://github.com/IsaacJGF/Digitalizador/actions/runs/50210508684) passou nas 68 verificações. A auditoria conferiu 1.122 arquivos, 142 resultados funcionais, 12 contratos HTTP simulados, 150 protótipos e 384 verificações de componentes. Os 32 pares específicos cobrem 18 estados de pesquisa, seis com filtro ativo e oito do painel.
- WD09-D001 e D002 resolvidas. WD09-D003 atendida no ensaio sincronizado, mantendo a comparação dos 18 cartões após a volta da segunda página. WD08-D001 atendida nas 96 verificações de foco.
- WD09-D004 permanece parcial. A troca de opção passou com a seta pressionada até a confirmação do foco e da seleção. O toque rápido apresentou resultados intermitentes e deve ser acompanhado separadamente. Persistem as ressalvas de acessibilidade, lint e cobertura, incluindo WD01-D019 para WD-12. A matriz conserva 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. O uso de dados simulados limita as conclusões sobre produção.
- Evidências em `digitalizador-wd09-evidencias.zip` (SHA-256 `9332d64245ec4d9e6e64b3ea1661a04681d541ef27520d835112bfafbf163b59`), `WD09_R02_auditoria_independente.zip` e `WD09_comparativo.html`.

**Saldo na homologação do WD-09** — 9/20 etapas homologadas (45%), 8/20 integradas (40%) e média de 98,11/100. A integração e o WD-10 dependem de autorização específica.

## Integração definitiva do WD-09

O responsável autorizou a integração do [PR #294](https://github.com/IsaacJGF/Digitalizador/pull/294) e o início do WD-10. A [validação final](https://github.com/IsaacJGF/Digitalizador/actions/runs/50213049704) passou em `6ebda89ef40f15e236dcc8bb821f3ddf7c72ba43`. Desde o Reteste 02, apenas este controle mudou. A revisão de código terminou sem apontamentos e a comparação com o [merge b61cc4c](https://github.com/IsaacJGF/Digitalizador/commit/b61cc4c3d1bc7f47b98167ff7974bef5aabed951) em 2026-12-18T03:12:03Z confirmou conteúdo idêntico. Permanecem todas as ressalvas, inclusive o toque rápido em WD09-D004.

**Saldo após integração** — 9/20 homologados e integrados (45%), média 98,11/100. WD-10 autorizado em branch separada. WD-11 a WD-20 aguardam autorização.

## Início autorizado do WD-10

[Especificação](wd10/01-especificacao.md). Base integrada `07f06ac49f1d62244fb246c53a6abc5f46b537b9`. Preservadas as nove homologações, a matriz de 128 operações e as ressalvas anteriores, incluindo WD09-D004. Aguardando validação e auditoria A01–A15. Sem homologação automática ou início do WD-11.

## Homologação e integração do WD-10 em 18/12/2026

O responsável aprovou a homologação com 98/100, a integração do [PR #295](https://github.com/IsaacJGF/Digitalizador/pull/295) e o início do WD-11. [Validação final](https://github.com/IsaacJGF/Digitalizador/actions/runs/50218064352) em `7942729e7971ac4ddc1e4beb8045131533bc1b84`. Comparação com o [merge](https://github.com/IsaacJGF/Digitalizador/commit/994314411fdb209cc6783ccb54490f8608aebf42) sem arquivos divergentes.

- A01–A15 com 4/5 em A09 e A10 e pontuação integral nos demais critérios. 77/77 verificações, 71 cenários simulados por versão, 150 protótipos, foco por Tab em 32/32 origens e correção de Processar em 320 px.
- A falha HTTP local em F001 não se repetiu. Causa indeterminada. Preservadas WD09-D004, acessibilidade, lint, WD01-D019 e lacunas F002–F010. Sem certificação de produção, fila ou IA. Matriz histórica de 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE.
- Evidências em WD10_R01_auditoria_independente.zip, WD10_comparativo.html e digitalizador-wd10-evidencias.zip (SHA-256 6c11d7b59933355d322c294408a7d8a4f5b9f9717ddfdc7a343b2a5c53a021ec).

## Início autorizado do WD-11

[Especificação](wd11/01-especificacao.md). Base integrada `994314411fdb209cc6783ccb54490f8608aebf42`. 10/20 etapas homologadas e integradas. Média 98,10/100. O WD-11 depende de validação e auditoria A01–A15. Sem aprovação automática ou autorização para o WD-12.

## Homologação e integração do WD-11 em 18/12/2026

O responsável aprovou a homologação com 98/100, integração do [PR #296](https://github.com/IsaacJGF/Digitalizador/pull/296) e início do WD-12. [Reteste 02](https://github.com/IsaacJGF/Digitalizador/actions/runs/50227550907) em `e4466773267561d4a9bf396c0712063cfaa733df`. Comparação com o [merge](https://github.com/IsaacJGF/Digitalizador/commit/86786e7e4ff78c1a4fae1f8d66535beda3419dc2) sem arquivos divergentes.

- 90/90 verificações, 71 cenários por versão, 150 protótipos. WD01-D007 atendida na amostra. Acesso aos extremos da imagem em 12/12 casos, foco e acesso aos campos em 24/24 e original visível em 12/12 observações em telas amplas.
- A09 e A10 com 4/5 cada. Mantidas WD09-D004 e ressalvas de acessibilidade, lint e cobertura. Matriz histórica de 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. Sem certificação em produção.
- WD11_R02_auditoria_independente.zip, WD11_comparativo.html e digitalizador-wd11-evidencias.zip (SHA-256 b465f7b1ddf5d349e6b71a362969bfdbf8c5eaa3b91213dd6f3e3188b2fa2347).

## Início autorizado do WD-12

[Especificação](wd12/01-especificacao.md). Base integrada `86786e7e4ff78c1a4fae1f8d66535beda3419dc2`. 11/20 etapas homologadas e integradas. Média 98,09/100. Aguardando validação e auditoria A01–A15. WD-13 não iniciado.

## Homologação e integração do WD-12 em 18/12/2026

O responsável aprovou a homologação com 98/100, a integração do [PR #297](https://github.com/IsaacJGF/Digitalizador/pull/297) e o início do WD-13. [Reteste 01](https://github.com/IsaacJGF/Digitalizador/actions/runs/50287380293) em `0096efcb750ba7a04d9cbe5a5a2ae17e564b14f3`. A comparação com o [merge](https://github.com/IsaacJGF/Digitalizador/commit/d4e1d475ed926b2ffae4aca13f854e787f487d9a) não encontrou arquivos divergentes.

- WD01-D006 e WD01-D019 atendidas na amostra. 99/99 verificações, 71 cenários por versão, 150 protótipos, 64 cartões e 192 ações visíveis sem hover.
- A09 e A10 com 4/5 cada. Mantidas as ressalvas WD09-D004, acessibilidade, lint e cobertura. Matriz histórica com 42 PASS, 29 PARTIAL, 56 NOT_RUN e 1 NOT_APPLICABLE_ROUTE. Sem certificação de produção.
- WD12_R01_auditoria_independente.zip, WD12_comparativo.html e digitalizador-wd12-evidencias.zip (SHA-256 5d6e374e37a113afbe3599cd28998c334ab0092ed0f7eceb9014b3171c53c670).

## Início autorizado do WD-13

[Especificação](wd13/01-especificacao.md). Base integrada `d4e1d475ed926b2ffae4aca13f854e787f487d9a`. 12/20 etapas homologadas e integradas. Média 98,08/100. Aguardando validação e auditoria A01–A15. WD-14 não iniciado.
