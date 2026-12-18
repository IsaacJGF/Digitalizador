# WD-09 — Pesquisa, filtros e seleção

Base 431a2379cc303f526b21a499a3ae63759c063153 após integração do WD-08 pelo PR #293.

## Escopo

Em Questões salvas, identificar a região de busca por nome acessível, ampliar os alvos de toque, separar visualmente os controles e o resumo, permitir quebra dos filtros ativos e manter o comando de seleção acessível. Ajustar a altura do painel de filtros para janelas baixas e reservar espaço inferior para a área segura.

Manter os termos de pesquisa, tempo de espera da busca, texto-base, hierarquia, seleção múltipla, combinação de filtros, seleção de resultados, paginação, contagens, diálogos, cartões, barras flutuantes e persistência. A flexão do contador WD01-D019 segue para WD-12. Nenhuma mudança em dados, serviços, dependências ou regras de negócio.

## Verificação

Repetir os 59 critérios integrados e incluir nove verificações. A coleta WD08-D001 deve retirar o foco antes do registro inicial, entrar por Tab a partir do controle anterior e guardar uma captura com foco visível em cada comando nas duas versões. Aguardar evidências antes de encerrar a ressalva.

Comparar a busca em dois temas e nove dimensões por tema, incluindo 320, 639 e 640 px e uma janela de 768 × 390 px. Verificar rótulo da região, sequência de teclado, geometria, textos, seis amostras de seleção filtrada por Óptica, oito observações do painel e capturas. Conferir pesquisa com resultado e vazia, aplicação e limpeza, seleção individual, em grupo e filtrada, paginação e abertura do documento na suíte integrada. Alturas mínimas na região de busca de 44 px abaixo de 768 px e 40 px nas larguras maiores.

A amostra sintética com quatro questões não certifica seleção filtrada em múltiplas páginas reais, uso com teclado virtual ou conformidade WCAG integral. Manter todas as ressalvas, inclusive F030 parcial e a matriz de 128 operações. Auditoria independente e autorização do responsável antes de homologar. Sem merge ou WD-10 automático.

## Reteste 01

A [execução inicial](https://github.com/IsaacJGF/Digitalizador/actions/runs/50183546125) passou em 64 de 68 critérios. WD09-D001 — Aplicar filtros fora da área visível em 768 × 390 nos dois temas. Manter ações fixas no painel e rolagem interna nos filtros. WD09-D002 — F127 detectou altura do documento de 910 px na janela de 900 px. Compactar apenas a separação interna do resumo a partir de 768 px, mantendo os alvos. WD09-D003 — F031 falhou na base ao conferir o retorno à primeira página, com mensagem vazia. O candidato passou. Repetir integralmente as duas versões com as mesmas verificações, sem presumir causa ou encerramento.
