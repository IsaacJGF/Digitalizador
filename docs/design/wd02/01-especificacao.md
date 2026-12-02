# WD-02 — Cores, temas e superfícies
Base 88e3f913aa3617a73a4f617187f252844d18f5fb. WD-01: PR #283, 97/100, execução 46953684549, 71/71 cenários. Refined Teal C oficial. Exclusivamente WD-02; sem merge ou WD-03.
## Escopo
- Paleta clara: fundo #F7F5EF, superfície #FFFEFA, navegação #EAE8DF, texto #24342F, primária #0F766E. Escura conforme protótipo #131D1A / #1C2924 / #18231F / #EAF4EF / #8EE0D0; texto sobre primária #13231D. Manter cor oficial; o texto ativo móvel usa accent-foreground mais escuro no claro (primary/navigation = 4,459:1, permitido apenas para ícone). Sem alterações de geometria, tipografia, ícones, rotas, handlers, dados, IA, documento, dependências ou preferência de tema.
- Manter contrato Tailwind; acrescentar aviso, superfícies semânticas, navegação e séries categóricas. Bordas decorativas suaves, borda de entrada e ring alvo >=3:1. Rótulos e ícones originais mantidos.
- Migrar alertas âmbar, indicadores verdes, métricas, grupos de referência e gráficos em ambos os temas. Preservar ordem de séries/grupos, cálculos/callbacks. Heatmap mistura card e token de intensidade com a mesma proporção de valores; corrigir hsl(var(--muted)) incompatível com token de cor completo.
- Preservar papel da prévia, imagens, canvas, conteúdo e DOCX. D019, D020, D026, D027, D028 mantidas. D005 reavaliada por contraste. Estados compostos, transparências, disabled, foco e WCAG integral não certificados por pares estáticos. Sem mudança de radius/layout; sidebar e fontes nos próximos PRs.
## Tokens
| Token | Claro | Escuro |
|---|---|---|
| --background | #F7F5EF | #131D1A |
| --foreground | #24342F | #EAF4EF |
| --card | #FFFEFA | #1C2924 |
| --card-foreground | #24342F | #EAF4EF |
| --popover | #FFFEFA | #1C2924 |
| --popover-foreground | #24342F | #EAF4EF |
| --navigation | #EAE8DF | #18231F |
| --primary | #0F766E | #8EE0D0 |
| --primary-foreground | #FFFFFF | #13231D |
| --secondary | #EAE8DF | #24372F |
| --secondary-foreground | #24342F | #EAF4EF |
| --muted | #EEECE4 | #273A32 |
| --muted-foreground | #52665E | #A9C1B6 |
| --accent | #DFEFE9 | #254B42 |
| --accent-foreground | #0F665E | #8EE0D0 |
| --destructive | #991B1B | #FF9B9B |
| --destructive-foreground | #FFFFFF | #3D1217 |
| --success | #166534 | #8BD6A7 |
| --success-foreground | #FFFFFF | #13231D |
| --warning | #92400E | #F5C47D |
| --info | #155E75 | #99D8E8 |
| --warning-surface | #FFF3D9 | #3C3020 |
| --success-surface | #E6F2E8 | #233C2D |
| --danger-surface | #FBE9E7 | #46292A |
| --info-surface | #E5F1F5 | #243E46 |
| --border | #E0DDD1 | #384B43 |
| --input | #78877F | #788F85 |
| --ring | #0F766E | #8EE0D0 |
| --heatmap-strong | #B9DED2 | #386458 |
| --chart-1 | #155E75 | #99D8E8 |
| --chart-2 | #166534 | #8BD6A7 |
| --chart-3 | #92400E | #F5C47D |
| --chart-4 | #9F1239 | #FFA5C2 |
| --chart-5 | #6D28D9 | #C9B5FF |
| --chart-6 | #0F766E | #8EE0D0 |
| --chart-7 | #475569 | #B5C4CE |
| --group-1-surface | #E5F1F5 | #243E46 |
| --group-2-surface | #E6F2E8 | #233C2D |
| --group-3-surface | #FFF3D9 | #3C3020 |
| --group-4-surface | #FBE9EF | #442B38 |
| --group-5-surface | #EFE8FA | #382D4F |
| --group-6-surface | #DFEFE9 | #254B42 |
## Aceite
A01–A15, ≥95/100 e nenhum impeditivo grave. Comparação antes/depois sete rotas, cinco viewports, dois temas; preservar os 71 cenários e seis contratos em cada versão. Medir pares computados, registrar estados e diferenças. Baseline/candidato em cópias descartáveis, execução runtime somente loopback com prova de namespace, sem credenciais reais. Não promover operações PARTIAL ou NOT_RUN. Pontuação e aprovação independentes do workflow.
