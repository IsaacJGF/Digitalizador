# WD-04 — Relatório definitivo de encerramento documental
**Data:** 02/12/2026 | **PR:** #286 | **Branch:** codex/wd-04-espacamentos-composicao
**Aprovação expressa do titular:** 97/100; 27/27 critérios automatizados; 70/70 comparativos básicos; 40/40 estados específicos; 124/124 instâncias de regiões; 142/142 cenários; 12/12 contratos HTTP. Encerramento documental autorizado; merge NÃO autorizado; WD-05 NÃO iniciado.
Baseline `b1e7618ba61175f1552a5e6169aee049d5a91f51`; implementação certificada `6fcdbdf86549f92daddb831518436bc51be0ab9e`; [execução 46984728001](https://github.com/IsaacJGF/Digitalizador/actions/runs/46984728001), success. Consolidação posterior exclusivamente documental.
## 1. Parecer
Aprovado no escopo de espaçamentos e composição. Refined Teal preservado; WD-01/02/03 integrados com 97/98/98 pontos. WD-04: 4/20 aprovados (20%), 3/20 integrados (15%). Sem redesign estrutural, alterações de navegação, componentes compartilhados, dados, regras de negócio ou dependências. Não é homologação integral da aplicação.
## 2. Rubrica humana
| ID | Critério | Nota | Peso |
|---|---|---:|---:|
| A01 | Escopo | 10 | 10 |
| A02 | Preservação funcional | 15 | 15 |
| A03 | Ausência de regressões | 10 | 10 |
| A04 | Qualidade estética | 9 | 10 |
| A05 | Design System | 8 | 8 |
| A06 | Hierarquia visual | 7 | 7 |
| A07 | Composição e espaçamento | 5 | 5 |
| A08 | Usabilidade | 8 | 8 |
| A09 | Interações | 5 | 5 |
| A10 | Acessibilidade | 4 | 5 |
| A11 | Responsividade | 4 | 4 |
| A12 | Consistência entre temas | 3 | 3 |
| A13 | Qualidade de código | 4 | 4 |
| A14 | Build/testes | 3 | 3 |
| A15 | Evidências | 2 | 3 |
| **Total** | | **97** | **100** |
Meta ≥95 e nenhum bloqueio essencial. A04 −1 por inspeção visual não exaustiva, A10 −1 por limitações de acessibilidade preexistentes, A15 −1 pela WD04-D001 (comparador de lint). Nota humana, não emitida pelo Actions. Nenhum Reteste 01 necessário: os avisos omitidos foram reconciliados nos logs brutos.
## 3. Resultados de composição
[Certificação de composição](04-certificacao-composicao.md) e [contrato imutável](composition-contract.json). 70 pares básicos (sete rotas × cinco resoluções × dois temas), 40 estados específicos, 35 comparativos entre temas. Seis tokens de espaçamento 4/8/12/16/24/32px, padding lateral 16px, vertical 16 móvel/24 desktop (breakpoint 640px), separação do cabeçalho 16px; larguras máximas 1024/1152/1280/1500 preservadas. Nove tipos de região, 90 instâncias básicas e 34 específicas (124/124); grids 8/12/16px, estrutura, colunas, ordem e alinhamentos selecionados preservados. Nenhuma nova sobreposição de filhos diretos, novo clipping ou agravamento de overflow local nos elementos medidos. Inventário adicional de 1.830 caixas básicas e 1.281 específicas do candidato não equivale a certificação individual de todas. 14 overflows de 15px em tablet preexistentes, WD01-D020 → WD-19.
## 4. Certificações anteriores
WD-03: 70/70 títulos, 770/770 sondas de escala (490 básicas, 280 específicas), 716/716 metadados 11/16px (635 peso 400, 81 peso 500), 267/267 badges peso 400 sem conflito, 40/40 estados e 320/320 verificações por versão. 4.353/4.353 ocorrências iconográficas no candidato, 2.100 básicas e 2.253 específicas; 2.012 traços 1,75 e 2.341 traços 2; identidade e geometria preservadas. WD03-D003: 56 caixas comprimidas preexistentes mantidas, WD-06/19.
WD-02: 42 tokens/tema, 46 pares por captura, 3.220/3.220 em cada versão (6.440 total), mínimo textual 4,603:1. 40/40 comparativos dinâmicos, 80 sequências, 533 quadros baseline/547 candidato, 2.160 razões recalculadas, zero insuficientes, mínimo 5,473:1 nos dois. Estabilização e sincronização 40/40 por versão, movimento normal/reduzido preservados. Não inferir certificação de todos os instantes contínuos.
WD-01: 150 protótipos históricos, 128 IDs com classificações preservadas. F091 negrito persistido/computado e F123 bloqueio PAS mantidos no escopo; operações amplas ainda parciais.
## 5. Técnica, funcionalidade e isolamento
27/27 gates do summary.json (21 herdados, seis novos). Instalação congelada, build, typecheck, 3/3 unitários por versão PASS. 71/71 cenários e 6/6 contratos por versão; zero erros inesperados da fixture. Relatório functional-comparison.json tem SHA-256 idêntico ao WD-03 R01. Respostas HTTP 400 negativas intencionais não são regressões. Namespaces independentes, apenas loopback, sem rotas externas, fixture local e adaptadores descartáveis restaurados; preparação de dependências anterior ao runtime sem credenciais de produção. Não certifica banco real.
Lint bruto 3.318 erros e 14 avisos em ambos; comparação por arquivo/regra/severidade não aponta novos diagnósticos, mas contabiliza somente 12 avisos. Duas diretivas ESLint desnecessárias idênticas verificadas manualmente; [WD04-D001](05-divergencias-e-limitacoes.md) para WD-20. Lint global não aprovado.
## 6. Visual e acessibilidade
592 PNG (150 protótipos, 140 básicas, 142 cenários, 80 específicas, 80 dinâmicas), 14 DOCX íntegros; não homologar paginação. 41/70 pares básicos com diferenças, 29 idênticos; 14 painéis de comparação inspecionados (dez de rotas, quatro de estados específicos), não inspeção pixel a pixel. Nenhuma nova regressão visual impeditiva identificada. 28 auditorias axe: zero contraste detectado, 20 botões sem nome, 18 campos sem rótulo e 2 ARIA em cada versão, cinco auditorias por versão com contraste inconclusivo. Não declarar WCAG integral.
## 7. Matriz e divergências
[Matriz WD-04](matriz-wd04.csv): cópia exata do CSV do artefato; 128 IDs, 42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE, 0 FAIL. Após normalizar somente os três nomes das colunas de rastreabilidade, é idêntica à matriz WD-03; matrizes anteriores preservadas. 71 cenários aprovados por versão não homologam 128 operações.
WD04-D001 leve, infraestrutura preexistente, não impeditiva; encaminhada a WD-20 para reconciliar todos os diagnósticos. [Divergências e limitações](05-divergencias-e-limitacoes.md).
## 8. Evidências e autorização
[Índice certificado](06-indice-evidencias.md), [artefato oficial 15663651562](https://github.com/IsaacJGF/Digitalizador/actions/runs/46984728001/artifacts/15663651562); 657 arquivos, 656 hashes verificados, CRC íntegro. Retenção 14 dias, conservar ZIP externo. Este fechamento não muda código, contrato, testes, workflows, protótipos ou matrizes anteriores. Commit exclusivamente documental com [skip ci] para evitar repetição não autorizada; checks aplicáveis deverão ser conferidos antes do merge. PR #286 permanece rascunho. Nenhum Reteste 01, merge ou WD-05 autorizado.
