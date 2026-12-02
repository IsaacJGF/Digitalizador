# WD-03 — Divergências e limitações definitivas
02/12/2026; aprovação 98/100, execução 46978757216, commit 17b2306cc21eb665b2353382192daa017493f013. Prefixos WD01, WD02 e WD03 são distintos.
| ID | Gravidade inicial | Evidência e aceite | Estado / destino |
|---|---|---|---|
| WD03-D001 | Moderada | 267 ocorrências de text-xs + text-meta, 12 em vez de 11px na execução inicial; R01 716/716 metadados 11/16px, 267/267 badges peso 400, sem conflito, mesmos textos e cobertura | Resolvida no escopo |
| WD03-D002 | Moderada | Gate anterior exigia registros, não conformidade; R01 conjunto exato de 40 estados, oito checks por estado, 320/320, nenhuma observação necessária removida | Resolvida no escopo |
| WD03-D003 | Leve — preexistente | 56 ocorrências de compressão, quatro ícones, dimensões idênticas à baseline e execução inicial | WD-06 (navegação) e WD-19 (responsividade/legibilidade); não bloqueante |
## Limitações preservadas
- Matriz 128 operações: 42 PASS, 29 PARTIAL, 56 NOT_RUN, uma não aplicável; não promover por inferência. F091 negrito certificado, demais estilos pendentes; F123 bloqueio certificado, toast não observado na certificação anterior.
- Ambiente sintético isolado: não certifica Supabase real, RLS, triggers, storage, IA, serviços externos, dados reais. Contratos HTTP da fixture não equivalem a integração real. Intercorrência HTTP F001 baseline WD-02 preservada no histórico, não reproduzida no R01.
- Lint preexistente 3.318 erros/14 avisos em ambos; sem novos diagnósticos, não lint global aprovado. WD02-D003 manutenção Actions Node 20/24 permanece.
- 14 overflows horizontais de 15px preexistentes (WD01-D020) no tablet; D003 compressão de ícones; WD-06/19. Não antecipar redesign.
- Axe: 20 botões sem nome, 18 campos sem rótulo, 2 ARIA em cada ambiente; cinco auditorias de contraste inconclusivo por versão. 42 tokens por tema, contraste dinâmico PDF/imagem e pares medidos não certificam toda WCAG. Sombra ainda animada com movimento reduzido no WD-02; amostragem rAF não certifica todo instante; WD-18/19.
- Fonte local varia por SO; auditoria estática de 13 arquivos selecionados não é censo integral; runtime cobre combinações medidas. Metadados 11px não são tamanho universal de texto. Inspeção humana direcionada ao banco de questões e amostras dos estados, outras capturas por integridade/métricas; 14 DOCX íntegros, não homologar paginação.
- Preservar destinos anteriores: WD01-D019 WD-12, D020 WD-19, D026 WD-16, D027 WD-05, D028 WD-12/17; WD01-D005 atendida no escopo cromático, reavaliar WD-19; WD02-D006 WD-05/19. WD01-D004 atendida no escopo de escala/títulos e ícones medidos; compressão D003 não resolvida. Manter demais ocorrências históricas.
- Retenção de artefatos 14 dias; conservar ZIPs originais externamente. Sem Reteste 02, merge ou WD-04 autorizado.
