# Inventário visual estático
Base: 09caf585634eaaf5857e1d9e77f43db8a20792db. Observações de código, não capturas reais.
| Área | Fonte | Estrutura atual / pontos a preservar | PR |
|---|---|---|---|
| Global | src/components/AppLayout.tsx | header sticky, 5 links, nav mobile horizontal, rodapé, tema, dock de revisão | 06–08 |
| Tema | src/styles.css; ThemeProvider.tsx | OKLCH paper/ink/teal; claro/escuro; raio 0.75rem; fonte system-ui | 02–04 |
| Digitalizar | src/components/digitalizar/DigitalizarPage.tsx; FlowStepper.tsx | escolha Imagens/PDF/Manual, etapas, seleção, preview e fila | 10 |
| Revisar | src/routes/revisar.tsx | grade de 2 colunas com imagem, formulário, alternativas, classificação, ações | 11 |
| Questões | src/routes/questoes.tsx | pesquisa, filtro avançado, chips, cartões responsivos, diálogos, paginação | 12 |
| Revisão interna | src/routes/revisao-interna.tsx | gate, métricas, filas, filtros, 3 painéis XL, checklist e PDF | 13 |
| Catálogos | src/routes/catalogos.tsx | abas, árvore, switches, modais e ações por item | 14 |
| Análise | src/routes/analise-provas.tsx | filtros em sheet, 7 abas, indicadores, gráficos, drilldown | 15 |
| Documento | src/routes/documento.tsx | lista reordenável, grupos de referência, configuração lateral | 16 |
| Editores | QuestionEditDialog, QuestionPreviewDialog, RichTextEditor, RichTextTableDialog, ImageCropDialog, ImageLayoutEditor, ExtraImagesEditor, ContentBlocksEditor | rich text, tabelas, recorte, rotação, imagens, preview | 17 |
| Estados globais | src/routes/__root.tsx | erro, 404, gate banco externo | 18–19 |

## Componentes do inventário
Primitivas em src/components/ui: accordion, alert-dialog, alert, aspect-ratio, avatar, badge, breadcrumb, button, calendar, card, carousel, chart, checkbox, collapsible, command, context-menu, dialog, drawer, dropdown-menu, form, hover-card, input-otp, input, label, menubar, navigation-menu, pagination, popover, progress, radio-group, resizable, scroll-area, select, separator, sheet, sidebar, skeleton, slider, sonner, switch, table, tabs, textarea, toggle-group, toggle, tooltip.
Especializados: AppLayout, CatalogSelect, ContentBlocksEditor, ExtraImagesEditor, ImageCropDialog, ImageLayoutEditor, QuestionEditDialog, QuestionPreviewDialog, QuestionReferenceContent, QuestionReviewPdfPanel, RichText, RichTextEditor, RichTextTableDialog, ThemeProvider; AnalysisAISummaryPanel, AnalysisCatalogHierarchyPanel, AnalysisCrossPanel, AnalysisDataQualityPanel, AnalysisDeepAIPanel, AnalysisLanguagePanel, AnalysisPeriodComparisonPanel, AnalysisReferencePanel, AnalysisResolutionPanel, AnalysisSimulationSuggestionPanel. Digitalização: DigitalizarPage, FlowStepper, ImageUploadPanel, PdfPageSelector, PdfQueuePanel, PdfUploadPanel, RenderedPdfPreview, StepBlock.
A listagem comprova presença dos arquivos, não valida seu funcionamento.
