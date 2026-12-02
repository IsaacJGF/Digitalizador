# WD-04 — Divergências e limitações definitivas
02/12/2026; aprovação 97/100; execução 46984728001; commit 6fcdbdf86549f92daddb831518436bc51be0ab9e.
| ID | Gravidade | Evidência | Impacto / aceite / destino |
|---|---|---|---|
| WD04-D001 | Leve — infraestrutura preexistente | 03-testes/lint-comparison.json contabiliza 12 dos 14 avisos brutos em cada ambiente; dois sem identificador de regra ao fim da linha | Comparador pode omitir diagnósticos de formato semelhante. Nesta execução, ambos idênticos e conferidos manualmente, sem regressão comprovada. WD-20: reconhecer avisos sem rule ID e reconciliar contagens com logs brutos; falhar explicitamente em divergência de cobertura; testar formatos e regressões sem reduzir o oráculo. Não bloqueante neste escopo. |
## Evidência precisa da D001
Logs 03-testes/lint-baseline.txt e 03-testes/lint-wd01.txt (wd01 é o rótulo histórico do candidato descartável): 3.332 problemas (3.318 erros, 14 avisos) cada. Diretivas desnecessárias idênticas:
- src/lib/review.functions.ts, 34:3
- src/routes/questoes.tsx, 1278:1
Mensagem em ambas: `Unused eslint-disable directive (no problems were reported from '@typescript-eslint/no-explicit-any')`.
Não corrigir diretivas, parser nem infraestrutura agora. Desconto A15 −1; sem Reteste 01 necessário; manter WD-20 como destino. A conferência manual desta execução não elimina a limitação futura.
## Limitações e divergências preservadas
- 42 PASS, 29 PARTIAL, 56 NOT_RUN, 1 NOT_APPLICABLE_ROUTE; F091 negrito e persistência certificados, operação ampla parcial; F123 bloqueio PAS certificado, toast não observado na certificação anterior. Não promover IDs por inferência.
- Fixture isolada não certifica Supabase real, RLS, triggers, storage, IA, serviços externos ou dados reais. Intercorrência HTTP F001 baseline WD-02 mantida no histórico, sem reprodução nesta execução.
- 14 overflows de tablet 15px (WD01-D020) → WD-19; 56 compressões iconográficas WD03-D003 → WD-06/19, sem alteração estrutural. WD01-D019 → WD-12; D026 → WD-16; D027 → WD-05; D028 → WD-12/17. WD01-D004 e D005 atendidas no escopo medido, manter limitações e demais registros históricos.
- WD02-D003: manutenção Actions Node 20/24; WD02-D006 semântica → WD-05/19; 20 botões sem nome, 18 campos sem rótulo, 2 ARIA e cinco auditorias de contraste inconclusivo por versão. Sem WCAG integral. Sombra animada com movimento reduzido do WD-02; amostragem rAF não mede cada instante contínuo; WD-18/19.
- WD03-D001/D002 resolvidas no escopo; fontes locais variam por SO; metadados 11px não são tamanho universal de texto.
- Inventário estático direcionado, não censo integral. Sobreposição mede filhos diretos dos grids selecionados, não todos os elementos; estados específicos não abrangem todos os estados, resoluções e temas. Inspeção estética por painéis, não exaustiva. 14 DOCX íntegros, não certificar paginação.
- Lint global preexistente 3.318 erros/14 avisos por versão; D001 acima. Retenção 14 dias, conservar ZIP original. Sem Reteste 01, merge ou WD-05 autorizado.
