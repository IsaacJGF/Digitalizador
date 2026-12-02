# WD-03 — Certificação tipográfica e iconográfica
Execução 46978757216, commit 17b2306cc21eb665b2353382192daa017493f013, aprovação 98/100. Referências: [contrato](typography-contract.json), [cobertura](metadata-coverage-r01.json), [índice de evidências](07-indice-evidencias.md).
## Família e escala
Pilha local `ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`, carregada no ambiente medido; não há fonte externa ou equivalência de fonte concreta certificada entre SOs. Root de referência 16px.
| Token | Tamanho/entrelinha px | Básicos | Específicos |
|---|---|---:|---:|
| text-meta | 11/16 | 70/70 | 40/40 |
| text-xs | 12/16 | 70/70 | 40/40 |
| text-sm | 14/20 | 70/70 | 40/40 |
| text-base | 16/24 | 70/70 | 40/40 |
| text-lg | 18/28 | 70/70 | 40/40 |
| text-xl | 20/28 | 70/70 | 40/40 |
| text-2xl | 24/32 | 70/70 | 40/40 |
Total 770/770 sondas candidato. Baseline não possuía text-meta; não é regressão. Títulos: 56/56 desktop/tablet 24/32, 14/14 móvel 20/28; 600 e tracking −0,025em (−0,6/−0,5px); sete rotas, cinco viewports, dois temas. Estados específicos: 40/40 títulos e família, escala e demais checks aplicáveis.
## Metadados e badges
| Grupo | Conformes antes | Conformes R01 | Badges corrigidos |
|---|---:|---:|---:|
| 70 capturas básicas | 300/420 | 420/420 | 120/120 |
| 40 estados | 149/296 | 296/296 | 147/147 |
| Total | 449/716 | 716/716 | 267/267 |
Todos os 716 elementos 11px/16px e sem classe text-xs concorrente. 635 peso 400, 81 peso 500; badges optativos 267/267 peso 400 e token text-meta presente. 110/110 conjuntos de textos preservados. Correção exclusivamente optativa em três callsites de questoes.tsx; Badge padrão conserva classes anteriores. 
| Estado anteriormente afetado | Badges R01 conformes |
|---|---:|
| F028 filtro avançado | 12/12 |
| F028 filtro Óptica | 3/3 |
| F028 filtros limpos | 12/12 |
| F031 página final | 6/6 |
| F033 editor questão | 12/12 |
| F036 referência edição | 12/12 |
| F036 referência leitura | 12/12 |
| F091 negrito salvo | 12/12 |
| F110 seleção múltiplas páginas | 54/54 |
| F127 editor hierarquia | 12/12 |
## Oráculo dos estados
Oito checks × 40 estados, cada um 40/40: observações presentes nos dois ambientes, rota preservada, família/carregamento, sete tokens, título, cobertura/conformidade dos metadados, ícones, ausência de novo clipping. Gate exige conjunto exato ID/label e contagens observadas na execução inicial, não mera existência de observações. Arquivo 03-testes/metadata-coverage-audit.json detalha 70 básicos/40 específicos; 03-testes/typography-specific-states.json contém checks e medições; 03-testes/typography-icon-comparison.json contém elementos, headings, controles, ícones e pares.
## Iconografia
Lucide preservado. 4.353/4.353 ocorrências de stroke (2.100 básicas, 2.253 específicas); 2.012 em 1,75 e 2.341 em 2. Classes compactas size-3/size-3.5/h-3/h-3.5 conservam 2; não alterar strokes explicitamente diferentes. Identidade, viewBox, atributos e geometria 70/70 básicos, geometria 110/110 em relação à primeira execução. Não confundir preservação com resolução da compressão preexistente.
| Ícone | Largura × altura efetivas px | Ocorrências básicas |
|---|---|---:|
| scan-line | 10,72 × 20 | 14 |
| library | 10,05 × 16 | 14 |
| chart-column | 7,66 × 16 | 14 |
| file-text | 11,42 × 16 | 14 |
D003: 56 ocorrências iguais à baseline e primeira execução. Investigar distribuição e flex shrink no WD-06; certificar reflow, dimensões e legibilidade no WD-19. Nenhuma mudança estrutural antecipada.
## Limites
Medições nas combinações e estados efetivamente renderizados em Chromium/fixture. 11px é token de metadados densos, não recomendação universal para corpo de texto. Não certificar todos os estados, todas as fontes/SOs, teclado, leitores de tela ou WCAG integral. Inspeção estética por comparativos dirigidos/amostras, não exaustiva. Sem novo reteste recomendado.
