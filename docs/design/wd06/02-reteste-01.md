# WD-06 • Reteste 01

Autorizado em 17/12/2026 após 89/100 na execução 50095348783 (21/37). Base integrada inalterada. O PR continua em rascunho e aguarda nova auditoria A01–A15.

- WD06-D001. Estender a simulação de leitura de review_indicator_rows e a gravação de checklist em memória com controle de versão. Validar dados iniciais, paginação, busca com filtros, escrita e releitura, conflito e restauração em cada árvore. Preservar os seis contratos HTTP prévios e os 71 IDs por versão. F046 e F048–F052 usam o grupo de botões atual. F050, F051 e F052 verificam rascunho e salvamento explícito, incluindo os oito estados em F052. A simulação cobre o contrato consumido pela interface, sem certificar o banco real.
- WD06-D002. Aplicar correções de formatação no trecho WD-06 de AppLayout, mantendo intacto o ReviewSaveDock.
- WD06-D003. Distinguir o link de salto recolhido de um corte visual. Medir o foco, limites, texto, hit test e destino e guardar dez capturas.
- WD06-D004. Preservar o ID bruto, comparar a posição, papel, tag, foco e métricas em F127. Ignorar somente a numeração automática Radix e testar diferenças reais com controles negativos.
- WD06-D005. Cobrar a carga dos indicadores no acesso pelo menu e pela biblioteca, registrar erros HTTP e console, confirmar IDs ARIA, inacessibilidade do fundo à navegação por Tab e restauração do foco. Manter resultados inconclusivos do axe para análise independente. Acrescentar quatro cenas a 1279 e 1280 px.

Os 37 critérios originais continuam com as adequações descritas e seis novos critérios. Para aceitar, inspecionar as evidências e exigir a cobertura integral. Sem produção, merge ou WD-07. Preservar WD04-D001 para WD-20 e as demais ressalvas anteriores.
