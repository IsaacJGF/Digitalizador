# WD-01 — Reteste 03 | Preparação
Baseline 09caf585634eaaf5857e1d9e77f43db8a20792db; revisão anterior 0743fb09cef48ea774ed6b2dec7bb9625eec3d72; PR #283.
- D013: preservar Python e repetir comparação de lint; nenhum ajuste no linter.
- D014/D015: isolamento verificado pelo kernel no namespace ativo, comparação com namespace pai e prova de rotas somente loopback. Nenhum fallback para rede original. Preflight da fixture; 70 capturas e 22 cenários UI previstos. Adaptador somente na cópia descartável, com diff e restauração.
- D016: normalizar notação hexadecimal abreviada; repetir 150 casos, 300 pares e 30 auditorias axe. Sem certificação WCAG integral.
- D017: 128 IDs preservados, 22 oráculos refinados; distinguir testes completos e parciais. A cobertura integral não é presumida.
- D018: preservar integralmente o HTML do reteste anterior.
Resultado anterior: 66/100, não aprovado. Este relatório registra implementação, não execução ou aprovação. Não mesclar, não iniciar WD-02.
