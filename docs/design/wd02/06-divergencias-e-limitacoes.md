# WD-02 — Controle final de divergências e limitações
Data 02/12/2026; aprovação 98/100; execução 46968310642; commit 4c8fa804dbc30240f2c98adc21447c2e88f47d17. Não confundir os prefixos WD01 e WD02.
| ID | Gravidade inicial | Evidência e resolução | Estado / destino |
|---|---|---|---|
| WD02-D001 | Leve | R01/R02: DONUT_COLORS reformatado, ordem/valores intactos, zero novos diagnósticos por arquivo/regra/severidade | Resolvida |
| WD02-D002 | Moderada | Remoção de /80 do texto ativo; R02 certifica 40/40 pares e estados estáveis/observados ≥4,5:1 | Resolvida no escopo |
| WD02-D003 | Leve | Aviso runner: checkout@v4, setup-node@v4, upload-artifact@v4 declaram Node 20 mas executam sob Node 24; etapas PASS | Manutenção não bloqueante, atualizar Actions em manutenção controlada, sem retorno ao Node 20 |
| WD02-D004 | Moderada — oráculo | R01 mediu antes da estabilização e forçou conclusão de animação na captura; R02 sincronizou 80/80, quatro intervalos estáveis e ausência de animações pendentes | Resolvida |
| WD02-D005 | Moderada | Baseline 400/560 quadros com falha; candidato 0/539, transition-shadow, cores simultâneas | Resolvida no escopo de PDF/imagem; não certifica demais microinterações |
| WD02-D006 | Moderada — preexistente | 20 ocorrências de botões sem nome, 18 de campos sem rótulo, 2 ARIA nos dois ambientes | WD-05 (semântica), WD-19 (reauditoria); não bloqueante neste escopo |
## Intercorrência baseline
F001: HTTP 400 em GET catalog_instituicoes (select=*, order=nome.asc), mensagem fixture: [Errno 104] Connection reset by peer; cenário PASS, sem repetição no candidato. Fonte: baseline/03-testes/fixture-audit.json → functional → F001 → fixture_errors. Sem causa raiz comprovada; observar se reaparece em validações futuras. Não introduzir novo código de divergência sem evidência de regressão.
## Limitações preservadas
- Matriz 128 operações: 42 PASS, 29 PARTIAL, 56 NOT_RUN, uma não aplicável. Não promover operações por inferência. F091 negrito certificado, demais estilos pendentes; F123 toast não observado.
- Fixture parcial, ambiente sintético, sem produção; não certificar Supabase real, RLS, triggers, armazenamento, IA e serviços externos. Contratos HTTP não são teste real de integração.
- 42 tokens por tema e 46 pares por tema, contraste composto e dinâmico dos dois botões; não WCAG integral. 5 auditorias axe com contraste inconclusivo; 40 ocorrências semânticas permanecem. A sombra continua animada mesmo com movimento reduzido; rAF não mede todo instante contínuo. Reavaliar movimento em WD-18/WD-19.
- 14 overflows preexistentes de tablet (WD01-D020) para WD-19; layout não foi redesenhado. Inspeção visual das diferenças e novos estados, não homologação visual individual de todas as telas. 14 DOCX íntegros, não homologação da diagramação.
- Lint preexistente: 3.319/3.318 erros, 14 avisos em cada versão; não declarar lint global aprovado. D003 permanece registrada.
- WD01-D019 → WD-12; WD01-D020 → WD-19; WD01-D026 → WD-16; WD01-D027 → WD-05; WD01-D028 → WD-12/17; WD01-D005 atendida no escopo cromático medido, reavaliar em WD-19. Preservar WD01-D001 a D012 e histórico dos retestes.
- Nenhum Reteste 03, merge ou WD-03 autorizado. Artefatos possuem retenção finita; conservar ZIP original.
