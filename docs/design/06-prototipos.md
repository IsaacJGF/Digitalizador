# Protótipos de referência
Abrir [prototipos/index.html](prototipos/index.html) localmente no navegador (arquivo HTML independente, sem build, API, banco, recursos externos ou dados reais). Controles funcionais apenas para escolher direção, tema e página; ações de negócio são representações visuais não operacionais. Nenhum import por src, nenhuma integração com aplicativo.
As três direções compartilham as mesmas cinco telas e dados fictícios:
A — Soft Blue: sidebar expandida, cards com superfícies claras, lista/tabela e painel de propriedades.
B — Neutral Productivity: navegação compacta, menos bordas, maior densidade, ferramentas em linhas.
C — Refined Teal: navegação lateral acadêmica, superfícies quentes, composição editorial com agrupamentos.
Temas claro/escuro para cada alternativa. As propostas diferem em largura de navegação, densidade, raio, organização dos agrupamentos e superfícies. Todas são hipóteses, não Design System aprovado. Fonte local do sistema para permitir abrir offline; Inter proposta para WD-03, não incorporada. Protótipos sem testes de navegador nesta etapa. Avaliar separadamente do runtime real.

## Reteste 02
A: sidebar e painel de detalhes lateral. B: navegação horizontal compacta e detalhes abaixo da tabela (não ocultos). C: sidebar editorial, propriedades em faixa abaixo do editor e resumo acima da lista; adaptação móvel em coluna. Somente protótipos isolados, nenhuma decisão de identidade aprovada. A rotina mede dez pares de tokens por combinação desktop (contraste sRGB/WCAG 4,5:1), além de axe. Contraste de sobreposições e estados não abrangidos exige revisão humana. Não se declara WCAG integral.

## Decisão oficial — 02/12/2026
O titular escolheu C — **Refined Teal**. As afirmações anteriores sobre ausência de aprovação registram o estado histórico. Referência oficial para os próximos PRs, sem modificar HTML certificado. Navegação lateral acadêmica, superfícies quentes, composição editorial, resumo acima da lista, propriedades abaixo do editor. Paleta clara de referência #F7F5EF / #EAE8DF / #0F766E / #24342F; manter claro/escuro e validar tokens em WD-02, contraste e acessibilidade em WD-19. 50/50 combinações da proposta aprovadas; menor contraste de tokens 4,603:1. Soft Blue e Neutral permanecem registro histórico. Não converter protótipo em produção nesta etapa.
