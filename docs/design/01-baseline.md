# Baseline técnico — WD-01
- Repositório: https://github.com/IsaacJGF/Digitalizador
- Branch base: main
- SHA completo: 09caf585634eaaf5857e1d9e77f43db8a20792db
- Árvore Git do commit (endpoint git/commits): 5dee4dd77e4fd87c3973e31c98e5c6ab0ebaa0cf
- Branch: codex/wd-01-auditoria-baseline
- Data: 2026-12-02
- Fonte: API GitHub (árvore recursiva sem truncamento; leituras de arquivos fixadas pelo SHA).
- Não houve checkout local: tentativa git ls-remote retornou "Could not resolve host: github.com". Status de diretório de trabalho não disponível; estado de refs consultado remotamente.
- Node local detectado: v22.16.0 (caminho do executável). Chromium encontrado. Bun não encontrado no PATH. Não se instalou dependências.
- package.json: React ^19.2.0, Tailwind ^4.2.1, TanStack Router 1.170.41, TanStack Start 1.168.60, Radix Dialog ^1.1.15, Lucide ^0.575.0, Supabase JS ^2.108.2. Faixas declaradas, não versões instaladas.
- Scripts declarados: dev, build, build:dev, preview, lint, format. Não há scripts typecheck/test. Existe src/lib/mcp/schemas.test.ts; não executado.
- Workflows encontrados: import-question-batch, import-question-images, import-question, validate-question-import. Não equivalem a suíte de UI; não disparar importações como teste.
- AGENTS.md: preservar histórico Lovable; não reescrever branches publicadas; preservar clientes externos e fluxo de atualização concorrente.
- Build/lint/typecheck/testes funcionais/visual: não executados. Não há baseline de falhas em runtime.
- Não foram lidos segredos nem utilizados serviços de produção.

## Reprodução posterior (ambiente autorizado e isolado)
Checkout exato do SHA inicial; dependências com lockfile (Bun, versão compatível com o projeto). Executar bun install --frozen-lockfile, bun run build, bun run lint, bunx tsc --noEmit e bun test src/lib/mcp/schemas.test.ts se compatível; registrar comandos, códigos de saída, ambiente e logs. Subir aplicação apenas com configuração de teste autorizada, dados sintéticos e sem escrita em produção. Comparar no SHA de entrega. Não tratar ausência de script como aprovação automática.
