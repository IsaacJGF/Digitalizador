# WD-04 — Certificação de composição e medições
Execução 46984728001, commit 6fcdbdf86549f92daddb831518436bc51be0ab9e, aprovação 97/100. [Contrato certificado](composition-contract.json) (inalterado), [inventário](inventario-composicao.json), [protocolo](02-protocolo-evidencias.md).
## Escala e contêineres
| Token | px no root 16 | Uso |
|---|---:|---|
| --wd-space-4 | 4 | Unidade de referência |
| --wd-space-8 | 8 | Grid compacto |
| --wd-space-12 | 12 | Cartões |
| --wd-space-16 | 16 | Região, painel e padding lateral |
| --wd-space-24 | 24 | Padding vertical desktop |
| --wd-space-32 | 32 | Reserva |
70/70 pares de frame/escala, centralização, largura máxima e separação efetiva de cabeçalho. 35/35 comparativos claro/escuro; 40/40 estados específicos de composição. Sete rotas, 1920×1080, 1440×900, 1366×768, 768×1024, 390×844; dois temas para os básicos. Estados específicos na cobertura histórica da fixture, não todos os temas/resoluções.
| Rota | Max-width px | Padding candidato lateral / vertical móvel / desktop |
|---|---:|---|
| / | 1024 | 16 / 16 / 24 |
| /revisar | 1280 | 16 / 16 / 24 |
| /questoes | 1280 | 16 / 16 / 24 |
| /revisao-interna | 1500 | 16 / 16 / 24 |
| /catalogos | 1024 | 16 / 16 / 24 |
| /analise-provas | 1152 | 16 / 16 / 24 |
| /documento | 1152 | 16 / 16 / 24 |
Separação após cabeçalho 16px (revisão interna via space-y-4). Digitalizar 32→16/24px vertical, header 24→16px; cinco outras rotas 24→16px no móvel; análise 12→16px lateral móvel, header desktop 20→16px. Altura de caixas no móvel 390×844: reduções 36 Digitalizar, 16 Revisar, 12 Banco, 16 Revisão interna, 16 Catálogos, 0 Análise, 16 Documento, em px; observação do conteúdo sintético, não garantia de altura em dados reais.
## Regiões selecionadas
| ID | Propriedade | Antes / depois px | Básicos |
|---|---|---|---:|
| origin-section | margem inferior | 20 / 16 | 10/10 |
| origin-grid | gap | 8 / 12 | 10/10 |
| question-grid | gap | 12 / 12 | 10/10 |
| filter-region | margem inferior | 12 / 16 | 10/10 |
| summary-grid | gap | 12 / 12 | 10/10 |
| review-grid | gap | 16 / 16 | 10/10 |
| metrics-grid | gap | 8 / 8 | 10/10 |
| analysis-grid | gap | 16 / 16 | 10/10 |
| document-grid | gap | 16 / 16 | 10/10 |
90 instâncias básicas +34 específicas =124/124. Zero novas sobreposições de filhos diretos dos grids selecionados, zero agravamento de overflow local, estrutura dos grids medida preservada (display, número de tracks, ordem por tag, align-items, justify-content, flex-direction e wrap); não confundir com igualdade de toda coordenada ou prova semântica de identidade dos filhos. 1.830+1.281=3.111 contêineres inventariados no candidato, não todos cobertos pelo gate de sobreposição.
| Estados específicos | Pares |
|---|---:|
| Revisar digitalização | 15/15 |
| Banco de questões | 10/10 |
| Análise de provas | 6/6 |
| Catálogos | 4/4 |
| Criar documento | 3/3 |
| Revisão interna | 2/2 |
| Total | 40/40 |
## Responsividade e preservação
56/70 sem overflow; 14/70 preexistentes de 15px em tablet, sem agravamento. Zero novo clipping nos controles medidos. 70/70 títulos, 716/716 metadados, 267/267 badges, 770/770 sondas, 320/320 checks específicos, 4.353/4.353 ícones no candidato; cores 3.220/3.220 por versão e 40/40 comparativos dinâmicos. 56 compressões iconográficas preexistentes preservadas. A matriz funcional permanece com 128 IDs. Nenhuma alteração estrutural antecipada.
## Rastreabilidade
03-testes/composition-comparison.json (70 pares), composition-specific-states.json (40 pares) e visual-comparison.json no ZIP; incluem caixas, propriedades, contagens, contratos e resultados. [Índice](06-indice-evidencias.md). 14 painéis derivados da auditoria e CSV com 110 pares, não integrantes do artefato primário. Certificação limitada às condições medidas, não toda composição, todos os estados, WCAG ou dados reais.
