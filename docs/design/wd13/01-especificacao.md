# WD-13 — Revisão interna

Base integrada d4e1d475ed926b2ffae4aca13f854e787f487d9a. Rota /revisao-interna.

## Primeira implementação

WD01-D008. Preservar a fila, a questão e o checklist. Em telas amplas, manter os painéis laterais abaixo do cabeçalho durante a rolagem. Em telas intermediárias, deixar a fila à esquerda e posicionar o checklist após a questão. Em telas estreitas, apresentar os três blocos em sequência. Ampliar os alvos dos critérios e indicar a seleção além da cor. Usar uma única área principal e nomes acessíveis distintos para cada bloco.

Preservar filtros, indicadores, visualização do PDF, navegação, oito critérios, estados, notas, histórico, conflitos e ações de salvamento. Nenhuma mudança de dados, serviço, autorização ou lógica de revisão.

## Validação

Repetir as 99 verificações anteriores e adicionar nove critérios em 11 dimensões e dois temas. Conferir as regiões, a questão ativa, nomes e estados dos controles, anotações, colunas, limites, alvos, posicionamento, foco na última anotação e capturas com dados sintéticos. O teste F030 usa o nome singular já integrado nas duas versões.

A auditoria A01–A15 deve conferir também a rolagem das laterais, acesso aos comandos inferiores e limites da matriz. Não há autorização para homologar ou integrar o WD-13 nem iniciar o WD-14.
