# WD-02 — Índice certificado de evidências
Execução [46968310642](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642) success; [artefato 15655515076](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642/artifacts/15655515076); commit 4c8fa804dbc30240f2c98adc21447c2e88f47d17; baseline 88e3f913aa3617a73a4f617187f252844d18f5fb. Identidade Refined Teal. Aprovação documental humana 98/100, 02/12/2026.
## Pacotes originais imutáveis
| Etapa | Execução / artefato | ZIP interno (bytes) | SHA-256 |
|---|---|---:|---|
| Inicial | [46960321806](https://github.com/IsaacJGF/Digitalizador/actions/runs/46960321806) / [15647943898](https://github.com/IsaacJGF/Digitalizador/actions/runs/46960321806/artifacts/15647943898) | 52496191 | a22df8e53ab141ae709cfdaf8940d5b70e69c773994ce376e372cc410708fca0 |
| R01 | [46963575009](https://github.com/IsaacJGF/Digitalizador/actions/runs/46963575009) / [15651572757](https://github.com/IsaacJGF/Digitalizador/actions/runs/46963575009/artifacts/15651572757) | 55971710 | 153ecaa0a1e8567f2f741fc20cf8d50277dac69df980f3c16250e69014eb460b |
| R02 | [46968310642](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642) / [15655515076](https://github.com/IsaacJGF/Digitalizador/actions/runs/46968310642/artifacts/15655515076) | 59961351 | 3fe9f9e834865c562eeb2abce56ec4f561c3cdf5eb507b9b9aa6fbd489000a9c |
Wrapper do Actions R02: 59.754.091 bytes; SHA-256 b5333ee6dbb0abf96d584b7aab9a97b7ca1a8af318102cd8f7c888cf1d3cc02e; contém digitalizador-wd02-reteste-02.zip, idêntico ao ZIP interno conferido. R02: 650 arquivos, 649 entradas de manifesto verificadas por tamanho e hash; CRC íntegro, nenhum extra ou ausente, 592 PNGs, 14 DOCX. Status original PASS. Retenção do workflow 14 dias: conservar cópia externa; não duplicar ZIP binário no Git.
## Arquivos internos principais (raiz digitalizador-wd02/)
| Caminho | SHA-256 |
|---|---|
| manifest.json | 1979a476fbe48a72a095e770140a4f8b88f3941414783a041a2bdded28f054a8 |
| matriz-wd02.csv | 543ecca6d72f2e83d0f6313664d20b49b475ee1215117073fae4ea155d829dc7 |
| 03-testes/summary.json | 4f5998f3a79ba3e827f766e6fd422083444e6646f8ea16797219f554043dee33 |
| 03-testes/digitization-contrast-comparison.json | 38affd9fd7d8af5167daeee192eb516617579446ae3cda4a58887d672ffb49b5 |
| 03-testes/functional-comparison.json | 4a69443b1cfc75779e593c38f6ccaa03f494526d1054bdc8bb75af5e9d0792bd |
| 03-testes/lint-comparison.json | 5a93aa1ea87b885b14bd2651099ba41652896e8840e17e03c83760a7cb2b722b |
| 03-testes/prototype-audit.json | d15b55c5a99e6f6d1a01ff4ff80a716f5d2111ec9d5f18eb04a44ee9a9ff9b07 |
| 03-testes/technical.json | d9a499c335621bef9ffebc25d746ea4569043653baa029a5a9f9a0e42f4eaf67 |
| 03-testes/visual-comparison.json | c014b08f5cca8bbc51467bcd732c325ffaf6cff1de618d79e06115dbc2349c1c |
| baseline/03-testes/fixture-audit.json | bb806b3b76f116e5a931d99dce3674b5697e5b57d260791ca191b5b05dd751a4 |
| candidate/03-testes/fixture-audit.json | faa7fc3d952f4331882069586707d225e8d8267c227d58c6206453379727a842 |
| baseline/03-testes/fixture-contract-r05.json | 0525747323768a54b675ff97dca0ec992a877b21bc8420d9ce021ff05bc5e7ba |
| candidate/03-testes/fixture-contract-r05.json | 0c5b8d12dde324ee015331e04007f5949c00a15362596bd7bc5c9536be4f54d4 |
| baseline/03-testes/network-isolation.json | 6ee08198dfd75db6caf32989849847971f40b3e40c413403593f87037556e4ab |
| candidate/03-testes/network-isolation.json | c3b8246aa3c5b61466ac530a488116c682810ca667fdfb99b8f5265a4d3c28c6 |
## Rastreabilidade
- [Matriz WD-02](matriz-wd02.csv): cópia exata do arquivo interno, SHA-256 acima, blob Git 240c7ab3c456e579f84e1a75af62a5df49da5f7a. Referências wd02_evidence são relativas à raiz do pacote. Para baseline substituir candidate/ por baseline/; consultar relatórios de fixture por ID e functional-comparison.json. NOT_RUN é ausência de execução no WD-02, sem promover classificação histórica.
- Comparativos básicos: visual-comparison.json fornece antes/depois, rota, tema, viewport, métricas, alvos axe. Estados: fixture-audit.json, functional, states/color_states.
- Contraste dinâmico: digitization-contrast-comparison.json contém 40 pares com 80 traços e capturas; nomes em baseline e candidate/02-evidencias-visuais/contraste-digitalizacao/{motion}__{theme}__{width}x{height}__{mode}.png. Verificar entrada, saída, cores RGBA, quadros, estabilidade e leituras adjacentes.
- 15 critérios: summary.json, checks. Logs técnicos, relatórios de axe, capturas e diff.patch no manifesto original. F001 baseline: fixture_errors em fixture-audit.json, HTTP 400 documentado no relatório.
- [Relatório definitivo](05-relatorio-definitivo.md) e [divergências/limitações](06-divergencias-e-limitacoes.md) são a consolidação humana, não substituem evidências primárias.
