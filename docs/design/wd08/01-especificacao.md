# WD-08 — Elementos flutuantes

Base e6e0bb5709dd2d9a8f68aaea5fa82c1c335bcb6d da main após a integração do WD-07 pelo PR #292. Objetivo de manter acessíveis as ações de seleção e salvamento enquanto o usuário percorre páginas longas.

## Contrato

- Questões salvas mantém a quantidade selecionada e os comandos Criar documento e Limpar. A barra só aparece com seleção. Abaixo de 768 px, a contagem ocupa a primeira linha e os comandos dividem a segunda.
- Revisar digitalização mantém a orientação, o texto dinâmico, o estado desabilitado e o acionamento do botão original. Preservar a sincronização existente. O comando ocupa a largura disponível em telas estreitas.
- Ambas as barras usam os tokens Refined Teal, nome de grupo acessível, foco visível, recuo inferior para área segura e espaço após o rodapé. Preservar a ordem dos controles e manter a camada abaixo dos diálogos. Sem alterações nas regras de seleção, persistência, geração de documento, menu, banco, dependências ou serviços.

## Evidências e aceite

Repetir os 51 critérios integrados e acrescentar oito verificações para conteúdo, semântica, geometria, rodapé, alvos, contraste, foco e capturas. Comparar as duas rotas em temas claro e escuro com 320×844, 390×844, 767×844, 768×844, 768×1024, 1366×768, 1440×900 e 1920×1080. Registrar o fim da rolagem e o foco nas duas versões. Altura mínima de 44 px abaixo de 768 px e 36 px a partir de 768 px. Contraste mínimo de 4,5 para 1 nos textos habilitados. A medição programa o foco inicial e usa Tab no segundo comando. Conferir visualmente os indicadores de foco.

O ensaio isolado usa seleção sintética de duas questões e revisão de um item. Inspecionar também a limpeza da seleção, a abertura do documento, o salvamento, a ausência de bloqueio por sobreposição e os estados que dependem de dados. Distinguir verificações executadas de pendências de evidência. Os testes em Chromium não certificam teclado virtual ou recortes físicos de aparelhos. Manter a matriz funcional de 128 operações e todas as ressalvas anteriores. A homologação depende de auditoria independente e aprovação do responsável. O merge e o WD-09 exigem autorização própria.
