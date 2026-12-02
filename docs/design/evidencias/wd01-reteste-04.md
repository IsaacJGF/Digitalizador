# WD-01 — Reteste 04 | Preparação
PR #283; baseline 09caf585634eaaf5857e1d9e77f43db8a20792db; anterior d0f288a0ebdd20b9be2a8719d1d957663398248d.
Reteste 03: 89/100; 70 capturas, 21/22 cenários, 150 protótipos, 300 contrastes. D013/D014 (escopo básico)/D016 (tokens)/D018 preservadas; D015/D017 em aberto.
- Ampliar a suíte de 22 para 67 cenários reais de navegador com oráculos observáveis. Não contar requisições ou screenshots como cenários. Resultados pendentes de execução.
- Reinicializar dados sintéticos por cenário, registrar métodos de escrita e diferenças de tabelas; não acessar produção.
- F028: verificar 4 cartões distintos e ausência de filtros; registrar texto observado em D019 para WD-12.
- D020: overflow de tablet registrado para WD-19.
- Capturas específicas de diálogos, estados e exportações; arquivos DOCX separados quando gerados. Não certificar layout DOCX, RLS, triggers, IA ou integrações reais.
- Preservar isolamento de rede do Reteste 03, HTML dos protótipos e linter; não alterar src.
Não realizar merge, não iniciar WD-02, não declarar aprovação própria.
