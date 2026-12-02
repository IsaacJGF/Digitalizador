# Diagnóstico preliminar de UI/UX
Base 09caf585634eaaf5857e1d9e77f43db8a20792db; severidade de projeto provisória, não bugs reproduzidos em navegador. Não se atribui pontuação final.
| ID | Gravidade | Evidência estática | Hipótese / ação a investigar | PR |
|---|---|---|---|---|
| WD01-D001 | Moderada | questoes.tsx 807–810: ações com opacity-0 group-hover:opacity-100 | Exibir ações por foco e toque, menu sempre acessível; confirmar teclado | 08/12/19 |
| WD01-D002 | Moderada | AppLayout.tsx: setInterval(syncButton, 300), procura botão por texto e esconde original | Substituir por estado/handler compartilhado sem mudar salvamento, testar bloqueios | 11/18 |
| WD01-D003 | Sugestão | AppLayout.tsx: nav horizontal, mobile overflow-x-auto | Sidebar retrátil, atalho direto para revisão interna, manter rotas | 06 |
| WD01-D004 | Leve | styles.css: system-ui; títulos em rotas usam font-bold ou font-semibold e diferentes tamanhos | Escala tipográfica e ícones consistente | 03 |
| WD01-D005 | Moderada | styles.css: tokens de success e destructive possuem combinações a verificar | Medir contraste sRGB de tokens e estados reais nos dois temas | 02/19 |
| WD01-D006 | Sugestão | questoes.tsx 793: grade de cartões 1–4 colunas | Redesenhar cartões; lista/tabela somente se aprovada | 12 |
| WD01-D007 | Moderada | revisar.tsx 417: grid lg:grid-cols-2; propriedades abaixo do editor | Estudar painéis ajustáveis com original e propriedades acessíveis, reflow mobile | 11 |
| WD01-D008 | Sugestão | revisao-interna.tsx 1025: três colunas apenas XL | Preservar fila/questão/checklist, melhorar distribuição e scroll | 13 |
| WD01-D009 | Leve | analise-provas.tsx 456–462: sete tabs e filtros em sheet | Cabeçalhos e navegação contextual consistentes; preservar métricas | 15 |
| WD01-D010 | Sugestão | catalogos.tsx 344–415: árvore e ações em cada linha | Explorador com propriedades e ações contextuais | 14 |
| WD01-D011 | Moderada | documento.tsx 260/274: setas de reordenação pequenas; 305: aside sticky | Verificar tamanho-alvo, teclado e agrupamentos de referência | 16/19 |
| WD01-D012 | Moderada | RichTextEditor.tsx 193: botões size-7, title; QuestionEditDialog.tsx 260: modal com max-h e scroll | Rótulos, foco, tamanho-alvo e toolbar contextual; preservar formatação | 17/19 |

## Comparação antes/depois
Mesma rota, fixture, viewport (1920×1080, 1440×900, 1366×768, 768×1024, 390×844), zoom 100%, tema, estado e scroll. Capturar dados carregados, vazio, erro seguro, progresso, edição, seleção, filtros, diálogos e prévia conforme aplicável. Usar screenshots reais, preferir PNG, anexar metadados. Comparar alinhamento, densidade, legibilidade, semântica de cores, foco visível, teclado, quantidade de cliques e retenção de contexto. Não há capturas reais neste ambiente; não usar protótipos como antes/depois.

## Ocorrências do Reteste 03 (registradas no Reteste 04)
| ID | Gravidade | Evidência anterior | Ação futura | PR |
|---|---|---|---|---|
| WD01-D019 | Leve | F028, captura da execução 46923230525: plural incorreto no contador; quatro cartões e filtros limpos | Corrigir flexão de questão/questões; não confundir com falha funcional | WD-12 |
| WD01-D020 | Moderada | 14 capturas baseline 768×1024 (7 módulos × 2 temas): overflow horizontal de 15 px | Investigar reflow e comparar com baseline | WD-19 |
Ambas preexistentes; nenhuma correção em src neste PR. O Reteste 04 registra a contagem de cartões e o texto exibido separadamente, além de repetir as medições de overflow.

## Reteste 04 — divergências da infraestrutura (registro R05)
| ID | Gravidade | Evidência | Ação |
|---|---|---|---|
| WD01-D021 | Moderada | F016/F021/F023/F091/F092: sessionStorage não acompanha edição React | Conferir UI/prévia e persistência real na fixture, sem exigir autosave inexistente |
| WD01-D022 | Leve | F018: rascunho inicia sem alternativas | Criar alternativas antes de editar e verificar remoção |
| WD01-D023 | Grave | F025/F034: 54 respostas HTTP 400 em inserções; nenhuma persistida | Validar contrato columns de POST em lote, rejeição atômica e integridade de originais; registrar payload e corpo do erro |
| WD01-D024 | Moderada | F123: marcadores exibidos, aviso não capturado, ausência de download inconclusiva | Observar ramo de bloqueio, toast, requisições e downloads; controle ENEM positivo |
A origem de D023 deve ser confirmada pelos testes de contrato e pelo navegador. Nenhuma correção em código de produção. D019 e D020 continuam programadas para WD-12 e WD-19. Não registrar resolução antes da auditoria independente.

## Reteste 05 — certificação complementar (registro autorizado)
| ID | Gravidade | Evidência nas execuções 46948085651 e 46948744067 | Ação / destino |
|---|---|---|---|
| WD01-D025 | Leve — infraestrutura | F091 exige strong, mas RichText.tsx renderiza span com fontWeight 700; marcação e prévia presentes, persistência não executada | WD-01: conferir texto exato e peso computado 700, marcação, salvamento e leitura HTTP; resolução depende da execução |
| WD01-D026 | Moderada — evidência inconclusiva | F123 bloqueou PAS incompatível, sem geração/download, controle ENEM positivo; toast não observado nas duas execuções | WD-16: verificar notificação visual e acessibilidade; não presumir ausência do aviso na aplicação |
| WD01-D027 | Leve — diagnóstico | F019 registra três avisos React de transição de Select controlado/não controlado; classificação persistida | WD-05: investigar estado dos Select, preservar comportamento funcional |
D019 e D020 mantidas para WD-12 e WD-19. D021 permanece parcial até certificação F091; D022/D023 e bloqueio funcional D024 aprovados no escopo sintético. Nenhuma alteração em src.

## Encerramento WD-01 — 02/12/2026
D025 e D021 resolvidas na execução 46953684549; F091 aprovou negrito computado e persistência, operação ampla permanece PARTIAL. D026 e D027 mantidas nos PRs destinados.
| ID | Gravidade inicial | Evidência | Impacto / investigação e aceite | Destino |
|---|---|---|---|---|
| WD01-D028 | Leve — observação visual, a confirmar | Execução 46953684549, 02-evidencias-visuais/estados-especificos/F091__negrito-salvo.png: cartão exibe literalmente a marcação `**WD04**`, prévia renderiza peso 700 e GET confirma armazenamento | Determinar se exibição literal é intencional; comparar cartões, detalhes, prévia e editor. Caso inconsistente, alinhar renderização sem alterar texto armazenado, seleção, pesquisa ou exportação; retestar estilos, claro/escuro e casos sem marcação. Não declarar defeito funcional ou regressão comprovada. | WD-12 (cartões), WD-17 (renderizador/editor compartilhado) |
Nenhum ajuste em código de produção. D028 não invalida F091 nem bloqueia encerramento.

## Encerramento documental WD-02 — 02/12/2026
WD01-D005: contraste semântico atendido no escopo de tokens/estados medidos, avaliação integral WD-19. WD02-D001/D002/D004/D005 resolvidas no escopo da execução 46968310642; WD02-D003 manutenção (Actions Node 20/24); WD02-D006 semântica preexistente (WD-05/WD-19). Intercorrência F001 baseline, HTTP 400 Connection reset by peer na fixture, não reproduzida no candidato. [Registro final de divergências e limitações](wd02/06-divergencias-e-limitacoes.md). Nenhuma correção de etapa posterior antecipada.

## Encerramento documental WD-03 — 02/12/2026
WD01-D004 atendida no escopo de escala/títulos e strokes medidos. WD03-D001 e D002 resolvidas na execução 46978757216: 716/716 metadados, 267/267 badges, 40/40 estados e 320/320 checks. WD03-D003 (leve, preexistente): 56 caixas comprimidas, scan-line 10,72×20, library 10,05×16, chart-column 7,66×16, file-text 11,42×16 px, 14 ocorrências por tipo. **WD-06** investigar flex shrink/distribuição de navegação; **WD-19** certificar reflow, dimensões e legibilidade. Não antecipar correção estrutural. [Registro final](wd03/06-divergencias-e-limitacoes.md). Demais ocorrências preservadas.

## Encerramento documental WD-04 — 02/12/2026
70/70 pares básicos, 40/40 estados, 124/124 regiões selecionadas aprovadas na execução 46984728001. WD04-D001 leve — infraestrutura preexistente: comparador de lint contabiliza 12 de 14 avisos; duas diretivas ESLint desnecessárias idênticas (src/lib/review.functions.ts 34:3 e src/routes/questoes.tsx 1278:1) confirmadas nos logs brutos. **WD-20:** reconhecer diagnósticos sem rule ID, reconciliar totais e testar casos de cobertura incompleta; não bloquear WD-04, não alterar parser agora. [Registro final](wd04/05-divergencias-e-limitacoes.md). WD01-D020 e WD03-D003 continuam destinadas a WD-19 e WD-06/19. Todas as demais divergências e limitações anteriores preservadas.
