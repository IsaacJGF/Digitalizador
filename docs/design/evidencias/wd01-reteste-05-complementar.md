# WD-01 — Certificação complementar do Reteste 05 | Preparação para encerramento
PR #283; branch codex/wd-01-auditoria-baseline; baseline 09caf585634eaaf5857e1d9e77f43db8a20792db.
## Referências auditadas
- Execução 46948085651 (c88871e2adbdff3f2cffa6e16fb004c7dea111b7): 70/71; seis contratos; 96/100 na auditoria anterior.
- Execução 46948744067 (ff98efdde404432e2d6760ae61f8045a81872579): 70/71; seis contratos; 96/100, mesmos resultados individuais.
- Matriz anterior: 42 PASS, 28 PARTIAL, 1 FAIL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE.
## Escopo autorizado
Registrar D025–D027. Modificar somente o oráculo funcional F091, mantendo a suíte de 71 cenários, seis contratos HTTP, 128 IDs, protótipos e isolamento. Conferir marcação **WD04**, texto exato visível, peso computado 700, retorno ao editor, novo ID e registro persistido. Ler o mesmo registro via HTTP loopback; gravar F091-certificacao-complementar.json e capturas. Manter demais estilos pendentes na matriz; mesmo se F091 passar, sua operação abrangente é PARTIAL.
## Condições de consolidação
- Auditoria independente do pacote complementar: integridade, identificação do commit/run, F091, nenhuma regressão nos demais cenários.
- Comparar isolamento, contratos, verificações técnicas, 70 capturas, 150 protótipos e 300 medições. Não certificar RLS, IA, integração real ou WCAG integral.
- Se todos os testes forem aprovados, atualizar controle e pontuação mediante auditoria; não pressupor aprovação.
- D019 -> WD-12; D020 -> WD-19; D026 -> WD-16; D027 -> WD-05. Preservar operações não exercitadas e cobertura parcial nos PRs correspondentes.
- Identidade visual oficial e aprovação definitiva explícita ainda pendentes. Nenhum merge, Reteste 06 ou WD-02.
