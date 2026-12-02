# WD-01 — Índice de evidências certificadas
02/12/2026. PR #283. Identidade aprovada: C — Refined Teal.
## Evidência primária imutável
- [Execução complementar 46953684549](https://github.com/IsaacJGF/Digitalizador/actions/runs/46953684549), success, commit testado `efac89a9929e37a42a8b40fd387932975b803c17`, baseline `09caf585634eaaf5857e1d9e77f43db8a20792db`.
- [Artefato 15645736928](https://github.com/IsaacJGF/Digitalizador/actions/runs/46953684549/artifacts/15645736928), digitalizador-wd01-reteste-05-complementar. ZIP completo fornecido ao usuário e recuperado do GitHub; conservar cópia externa porque a retenção do Actions é finita (configuração exibida: 90 dias). Não foi versionado novamente como binário nesta consolidação.
- ZIP externo (upload e download idênticos): 32.492.741 bytes, SHA-256 `dc7cac804f3e44212831c91672dbfff4fe6cce398407a0334a5257796bf007e5`.
- ZIP interno: 32.539.577 bytes, SHA-256 `6facb2b73bbece55453061635273a1287845a93c47649baf38b1bb1f564d4771`. 393 arquivos; 392 entradas verificadas por tamanho e SHA-256, CRC íntegro, 331 PNGs, 7 DOCX. Nenhum arquivo extra fora do manifesto.
- Manifesto original status PARTIAL: preservado, coerente com cobertura parcial das 128 operações; não confundir com o sucesso do Actions e a aprovação documental humana.
- Raiz interna: digitalizador-wd01-reteste-05-complementar/.
## Arquivos internos e hashes
| Caminho relativo à raiz | SHA-256 |
|---|---|
| 00-identificacao/manifest.json | bb4877675fbeafa418c5df8da5fc8e4f5cf5dbfed7077c52d2d10935a2ba3acb |
| 04-preservacao-funcional/matriz-funcional.csv | 8cfffe5d1218a577dffb7d1212d48c6cd963bc9156d985e8c61f694b8e46ad68 |
| 03-testes/F091-certificacao-complementar.json | 1fd65cf46492978b2b0784c134b0af6c29528166521ffe1ac72374ba061c1d8d |
| 03-testes/fixture-audit.json | a2e1b072bcdb6255caf5cc88b925a287caa3ca7b525c573b7390d22a5523f2c6 |
| 03-testes/technical.json | 37a40c76f4344e6c17157b7bf9da47b943b58c55b619d1c26e9508c96cd24465 |
| 03-testes/prototype-audit.json | 3406a2b7ad07d0d06691d763dc1b13dcba4b55b77be680545c1d703870c547c1 |
| 03-testes/fixture-contract-summary.json | 50b8ca597b319255ca600d3538f56364ae9b4dc8f64a94b52ad5132ee35fdbda |
| 03-testes/network-isolation.json | ca8b89c09c0f8dcd8e93897794e939246cb3435b09f1976af9bff2f32edc3f83 |
| 03-testes/pas-blocking.json | 0a2cc57f0bd6bed214b2a490aeb12ab98ed2ef4f05aa6c7094033be636839084 |
| 03-testes/defeitos-preexistentes.json | 072a7e441f287f1d684ed5c878b8320b66575cf29192e02dd93680d2c65e3db0 |
## Rastreabilidade por operação
A [matriz consolidada](../08-matriz-preservacao-funcional.csv) conserva os 128 IDs e as colunas originais; situacao reproduz status_reteste do CSV certificado, e evidencia mantém referências históricas e aponta para a execução. Para cada PASS/PARTIAL: 03-testes/fixture-audit.json por ID, 04-preservacao-funcional/cenarios/{ID}.png e estados específicos enumerados no relatório. NOT_RUN não tem execução comprovada; F040 não é aplicável à rota atual.
## F091 / D028
- 02-evidencias-visuais/estados-especificos/F091__preview-negrito-computado.png
- 02-evidencias-visuais/estados-especificos/F091__editor-negrito.png
- 02-evidencias-visuais/estados-especificos/F091__negrito-antes-salvar.png
- 02-evidencias-visuais/estados-especificos/F091__negrito-salvo.png (D028: cartão mostra literalmente a marcação).
- 04-preservacao-funcional/cenarios/F091.png.
## Histórico
| Reteste | Execução | Nota auditada |
|---|---|---:|
| R01 | [46918089441](https://github.com/IsaacJGF/Digitalizador/actions/runs/46918089441) | 60 |
| R02 | [46920838167](https://github.com/IsaacJGF/Digitalizador/actions/runs/46920838167) | 66 |
| R03 | [46923230525](https://github.com/IsaacJGF/Digitalizador/actions/runs/46923230525) | 89 |
| R04 | [46926449897](https://github.com/IsaacJGF/Digitalizador/actions/runs/46926449897) | 93 |
| R05 #6 | [46948085651](https://github.com/IsaacJGF/Digitalizador/actions/runs/46948085651) | 96 |
| R05 #7 | [46948744067](https://github.com/IsaacJGF/Digitalizador/actions/runs/46948744067) | 96 |
| R05 complementar | [46953684549](https://github.com/IsaacJGF/Digitalizador/actions/runs/46953684549) | 97 |
#6 cancelada com evidências completas; #7 reproduziu 70/71; complemento 71/71. Preservar os pacotes anteriores separadamente.
