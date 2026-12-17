# WD-06 — Navegação global

**Estado:** implementação candidata; auditoria A01–A15, homologação e merge pendentes.

## Baseline e escopo
Baseline integrado: `ba6dea1877195335b8857cd5c2c62cdaa817f219`. WD-05 homologado em 99/100 (Reteste 01); merge #287 `c930b57a6f884227eb4818132b9e607cccd71343`. O baseline contém também a evolução independente da Revisão Interna (PRs #288–290). A certificação histórica não substitui a repetição na árvore integrada atual.

A única alteração de aplicação é `src/components/AppLayout.tsx`: menu lateral retrátil modal disponível em todos os tamanhos, seis destinos, acesso direto à Revisão Interna, atalhos horizontais em tela larga (≥1280 CSS px), tema sempre acessível, estado atual, link de salto, ícones não comprimidos. O painel não redimensiona o conteúdo das páginas. A rota /revisar permanece subordinada à Digitalização, sem criar atalhos diretos para rascunho não preparado. Radix Dialog já instalado provê confinamento e restauração de foco; fechamento por Esc, botão, clique externo e seleção. Sem persistir estado do painel. Preservar Refined Teal, tokens, escala, componentes compartilhados, rotas, dados, integrações, fluxos e ReviewSaveDock.

## Validação e aceite
Executar build, lint comparativo, TypeScript e testes em arquivos Git descartáveis sem .env. Repetir 150 protótipos, 142 cenários (71 em cada árvore), 12 contratos HTTP, 140 capturas básicas, 40 pares dinâmicos, 40 estados específicos, composição, diagnósticos, laboratório WD-05 (192 verificações por árvore) e matriz original de 128 IDs. Guardar logs, capturas e manifestos SHA-256. Não promover linhas PARTIAL/NOT_RUN por inferência.

A repetição usa os mesmos oráculos em ambas as árvores. F087 é delimitado ao link original dentro do conteúdo da biblioteca, para não confundir o novo acesso direto. As comparações de identidade e geometria iconográfica e de clipping excluem exclusivamente a navegação global intencionalmente modificada, que tem contrato próprio; todos os strokes continuam medidos. A contagem tipográfica histórica WD-03 é mantida no relatório; por par compara-se a contagem da árvore integrada atual e o candidato, sem omitir falhas de baseline. Os 40 IDs/estados continuam obrigatórios. F084 deve preservar aria-busy explicitamente nas duas árvores pós-WD05.

Laboratório de navegação: dois temas × cinco viewports (1920×1080, 1440×900, 1366×768, 768×1024, 390×844). No baseline comprovar a navegação anterior e a inexistência do drawer. No candidato, medir header, drawer, contraste efetivo, caixas e razão dos ícones, destinos, aria-current, alvo, foco visível, salto, confinamento bidirecional, Escape/retorno, fechamento externo, acesso direto, vínculo /revisar e axe/diagnósticos. Capturas de fechado/aberto/foco. Em todas as 70 cenas básicas do candidato verificar geometria/contraste da navegação. A execução inicial não presume sucesso. Um gate incompleto impede homologação, não é N/A. A01–A15 são auditados após evidência visual e técnica; nenhum escore preliminar.

## Ressalvas e divergências
- WD01-D003 e WD03-D003: correções locais propostas (não certificadas); a certificação de reflow integral continua em WD-19.
- WD01-D020: overflow global a 768 px continua em WD-19.
- WD02-D006: somente nomes, foco, estado e semântica da navegação cabem aqui; demais componentes e landmarks de páginas continuam nos WDs competentes. Não declarar conformidade WCAG geral.
- WD01-D002 (ReviewSaveDock) inalterada, WD-11/18. WD01-D019 WD-12; D026 WD-16; D028 WD-12/17; WD04-D001 WD-20 (parser de lint); WD01-D027 manter certificação WD-05 e repetir F019/CatalogSelect.
- Diferenças do baseline integrado e do candidato devem ser atribuídas separadamente. Se os oráculos históricos não refletirem o fluxo independente da Revisão Interna, registrar divergência e exigir reteste fundamentado, sem alterar negócio ou reduzir gates para esconder falhas.

Não realizar merge, não iniciar WD-07, não utilizar banco de produção.
