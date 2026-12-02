# WD-04 — Espaçamentos e composição | Refined Teal
Base b1e7618ba61175f1552a5e6169aee049d5a91f51, WD-01/02/03 integrados com 97/98/98 pontos. Exclusivamente WD-04. [Inventário estático](inventario-composicao.json) e [contrato](composition-contract.json).
## Diagnóstico
Inspeção direcionada de sete arquivos de rota e cinco componentes compartilhados. Classes Tailwind já seguem em grande parte a unidade de 4px; há exceções densas 2/6/10/20px, espaçamentos de vazios, controles e editores. Não substituir globalmente. Digitalizar: padding vertical 32px, header 24px, seção 20px, grid de origem 8px. Análise: padding lateral móvel 12px, vertical 16px, header desktop 20px. Outras rotas: 16px horizontal, 24px vertical, header 16px. Banco: grade 12px e filtro separado por 12px. Revisão interna: fluxo 16px, stats 12px, grid de painéis 16px. Documento: painéis 16px. Larguras distintas intencionais (1024,1152,1280,1500px). Não declarar censo integral; medições efetivas na execução.
## Escala e semântica
| Token | px no root 16 | Uso |
|---|---:|---|
| --wd-space-4 | 4 | Unidade de referência, não substituir controles |
| --wd-space-8 | 8 | Grids compactos |
| --wd-space-12 | 12 | Grids de cartões |
| --wd-space-16 | 16 | Margem lateral, separação de regiões e painéis |
| --wd-space-24 | 24 | Padding vertical desktop/tablet |
| --wd-space-32 | 32 | Reserva para agrupamentos amplos posteriores |
Manter escala global Tailwind, altura de controles, paddings internos, margens de conteúdo e exceções densas existentes; não redefinir --spacing. Classes locais wd-page-frame, wd-region-after, wd-grid-compact/card/panel. Margens laterais automáticas com max-width atual, padding 16px lateral e 16px vertical abaixo de 640px, 24px vertical a partir de 640px. Separação após cabeçalho 16px; revisão interna mantém space-y-4 equivalente. Digitalizar: 24→16 header, 20→16 seção, 8→12 gap de origens. Banco: 12→16 separação filtro/lista, grade 12 preservada. Análise: padding móvel 12→16, header desktop 20→16; grids de métricas 8 e painéis 16. Demais mudanças semânticas de equivalência ou padding vertical móvel. 
| Rota | Largura máxima | Estrutura preservada |
|---|---:|---|
| / | 1024px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /revisar | 1280px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /questoes | 1280px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /revisao-interna | 1500px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /catalogos | 1024px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /analise-provas | 1152px | Colunas, breakpoints, ordem e alinhamentos existentes |
| /documento | 1152px | Colunas, breakpoints, ordem e alinhamentos existentes |
Preservar grids e alinhamentos atuais, sem impor largura única a fluxos distintos, sem redistribuir painéis/colunas, sem trocar navegação, toolbars, componentes compartilhados, diálogos ou editores. Não mudar temas, fontes, strokes, handlers, dados, dependências, regras ou documentos exportados. D003 WD-03 e D020 WD-01 permanecem WD-06/19. Preservar alinhamento central, medir a separação real de regiões e as caixas de grids, alinhamento de itens, colunas/ordem, gaps, scroll e sobreposições dos filhos diretos. O objetivo não é eliminar todos os problemas históricos nem aplicar protótipos como código.
## Aceite
A01–A15 >=95 sem bloqueios. Preservar 21 gates WD-03, 70 títulos, 716 metadados, 267 badges, 40 estados e 320 checks, 142 cenários, 12 contratos, 40 pares dinâmicos e 128 IDs. Acrescentar contrato de espaçamento nas sete rotas × cinco resoluções × dois temas; estados específicos; comparar propriedades reais e geometrias dos grids selecionados, sem exigir igualdade de pixels onde a mudança foi intencional. Preservar semântica tipográfica, iconográfica e cromática nos dois ambientes. Registrar e reprovar novas sobreposições, clipping, overflow ou lacunas de cobertura; não mascarar falhas. Inspeção humana posterior de densidade, legibilidade e composição. Nenhuma produção, merge ou WD-05.
