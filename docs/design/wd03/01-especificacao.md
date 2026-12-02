# WD-03 — Tipografia e iconografia | Refined Teal
Base `bf41a9b7b7084cb1fbf9242bdc8e5eee38980874`, WD-02 integrado 98/100, WD-01 97/100. Exclusivamente WD-03, sem merge/WD-04.
## Auditoria
Inventário estático detalhado de 13 arquivos selecionados: títulos de 20–30 px, pesos 600/700, seções por herança, metadados 10/11 px, classes de ícone size-N e h-N/w-N. [Inventário](inventario-tipografico.json). Inspeção preliminar adicional de painéis de análise e componentes de edição, sem censo integral da árvore.
## Decisões
- Manter fonte de sistema existente, centralizada em --wd-ui-font (ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif). Sem downloads ou dependências; fallback local e variação entre sistemas operacionais. Nenhuma troca de fonte de documento, RichText, fórmulas ou exportação.
- Sete títulos principais: 20/28 px em <640 px, 24/32 px em >=640 px, peso 600, tracking -0,025em. Preservar h1, texto e posição; data-wd-type identifica o oráculo. Estado vazio e gate inativo mantidos. Seções anteriormente implícitas selecionadas declaram text-base. 
- Metadados densos selecionados de 10/11 px usam text-meta 11/16. Não reduzir conteúdo principal. Preservar escala restante e tamanhos de controles; manter margens, paddings, grid, flex e áreas clicáveis. Mudanças intrínsecas de texto precisam ser avaliadas.
## Escala
| Token | Tamanho/entrelinha (root 16px) | Uso |
|---|---|---|
| text-meta | 11/16 | Metadados densos |
| text-xs | 12/16 | Complementos |
| text-sm | 14/20 | Controles e texto compacto |
| text-base | 16/24 | Texto e seções |
| text-lg | 18/28 | Diálogos |
| text-xl | 20/28 | Título móvel |
| text-2xl | 24/32 | Título desktop |
Peso 400 texto, 500 ações/labels, 600 títulos; 700 intencional preservado, inclusive F091.
## Ícones
Lucide existente, sem trocar significados ou eventos. Escala nominal 12/14 compactos, 16 ações, 20 destaque, 24 maiores; normalizar h-4 w-4 para size-4 em Dialog/Select, dimensões equivalentes. Stroke 1,75 nas raízes SVG Lucide com atributo original 2; compactos com classes size-3/size-3.5/h-3/h-3.5 mantêm 2. Strokes explícitos diferentes, SVG não Lucide, gráficos e imagens não são atingidos. Nenhum ajuste de viewBox, estrutura ou área clicável.
## Aceite
A01–A15 >=95, sem bloqueios. Repetir 71 cenários e seis contratos por versão, 40 pares de contraste dinâmico, 150 protótipos, 128 IDs, 42 tokens/tema e 46 pares/tema. Comparar 70 capturas por versão, tipografia computada, headings, metadados, ícones, clipping e dimensões. Não declarar WCAG integral nem homologação da aplicação. Sem alteração de paleta, espaçamento, composição, semântica dos componentes ou navegação; WD-04/05/06/19 preservados. Isolamento loopback-only em arquivos descartáveis; pacote com manifesto. Aprovação independente do runner.
