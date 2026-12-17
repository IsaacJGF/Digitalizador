# WD-07 — Cabeçalhos e barras de ações

Base 23e70a8597a5e3a3dcf37b2a965f3911a8cac4cd da main após integração do WD-06 (#291, 99/100). Proposta para auditoria A01–A15, sem nota ou aprovação presumida.

## Contrato de apresentação

Nas sete páginas com título principal ativo, adotar um cabeçalho semântico dentro do main. Preservar texto, contadores dinâmicos, ícones, escala tipográfica WD-03, cores Refined Teal, largura dos quadros e separação de 16 px do WD-04. Destacar o título com um traço na cor primária e separar a área de ações do conteúdo por uma linha discreta. Ordenar ações pela sequência original do DOM, agrupadas por nome acessível e percorridas por Tab nativo. Evitar o papel toolbar, que pressupõe navegação composta por setas. Permitir quebra dos grupos e ampliar os alvos em telas estreitas.

| Página | Conteúdo e ações preservados |
|---|---|
| Digitalizar | Título e orientação. Escolha de origem continua na seção seguinte. |
| Revisar digitalização | Voltar, pré-visualizar, cancelar e comando Salvar original vinculado ao dock. |
| Questões salvas | Totais, seleção, Revisão interna e Nova questão. |
| Revisão interna | Identificação interna, instruções, Revisão por IA e retorno ao banco. |
| Catálogos | Título e instrução. Abas permanecem independentes. |
| Análise de provas | Filtros, contagem condicional, Limpar quando aplicável e Analisar. |
| Criar documento | Voltar, Gerar Word e estado assíncrono. |

Preservar rotas, estados vazios e de acesso restrito, navegação global, ReviewSaveDock, comandos, diálogos, filtros, editores, fontes de dados e integrações. Nenhuma mudança de dependências ou de produção. WD-08 não iniciado.

## Protocolo de evidências

Comparar arquivos Git isolados sem credenciais, com fixtures sintéticas e retorno de rede limitado ao loopback. Repetir os 43 critérios da suíte integrada com navegação lateral obrigatória nas duas versões. O observador de composição reconhece o novo header como filho direto do quadro e mantém a verificação de 16 px. Os seletores anteriores continuam disponíveis para a base.

Oito critérios adicionais cobrem semântica, texto, comandos, geometria, contraste, sequência de teclado, capturas de foco e limites responsivos. Comparar as sete rotas em dois temas e cinco tamanhos, mais redimensionamentos a 320, 639 e 640 px nos contextos móveis. Capturar foco nas cinco rotas com ações em 390 e 1440 px. Conferir nomes visíveis, tipos, destinos, estado desabilitado, aria-busy, limites, colisões, razão de contraste de texto habilitado de pelo menos 4,5 para 1 e alvos de altura mínima 44 px abaixo de 640 e 36 px acima ou no limite. A tabulação usa as ações habilitadas visíveis, sem ativar serviços externos.

Conferir build, tipos, testes, lint diferencial e bruto, 150 protótipos, 142 cenários, 12 contratos HTTP, 40 estados específicos, 40 comparações dinâmicas, 384 verificações de componentes, navegação, console e isolamento. Manter as 128 operações sem promoção implícita. Arquivar ZIP, manifesto SHA-256, comparativos, logs e capturas. A aprovação depende da auditoria independente e do responsável.

Mantidas todas as ressalvas do controle, inclusive WD01-D002, D019, D020, D026 e D028, parcela remanescente de WD02-D006, WD04-D001 para WD-20 e resultados herdados ou inconclusivos do axe. A validação limitada às fixtures não certifica WCAG global ou integrações reais.

## Ajustes durante a validação

A execução 50150339247 passou em 42/51 critérios. A Revisão Interna contém dois elementos main nas duas versões. O seletor de foco ambíguo interrompeu as medições em dez pares. WD07-D001 usa o alvo único do salto global, main#conteudo-principal. A duplicidade preexistente permanece registrada para a revisão dos landmarks e da acessibilidade. WD07-D002 refere-se ao deslocamento de 17 px após salvar em F049 (33 → 50 px de rolagem). O divisor agora ocupa o intervalo preexistente sem adicionar altura ao fluxo. Mantém-se a exigência de rolagem idêntica e de cobertura integral. Repetir a suíte completa.

A execução 50154219430 passou em 49/51 critérios. Foco e F049 foram restabelecidos. WD07-D003 registrou extensão da caixa rolável pelo pseudoelemento do divisor nas 112 observações de geometria. O traço passa a ser pintado com sombra sólida de 1 px a partir de uma caixa interna. Assim o desenho não requer espaço rolável adicional. Mantidos os mesmos limites e as mesmas medições.
