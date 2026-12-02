# WD-04 — Índice certificado de evidências
[Execução 46984728001](https://github.com/IsaacJGF/Digitalizador/actions/runs/46984728001) success; [artefato 15663651562](https://github.com/IsaacJGF/Digitalizador/actions/runs/46984728001/artifacts/15663651562); commit 6fcdbdf86549f92daddb831518436bc51be0ab9e; baseline b1e7618ba61175f1552a5e6169aee049d5a91f51. Aprovação humana 97/100, 02/12/2026.
## Pacote original imutável
ZIP interno digitalizador-wd04-evidencias.zip, 63.366.944 bytes, SHA-256 `12f8e51e2935354100198c7b192181fa06d0e5875060560e25c9638b9b7aed65`.
Wrapper Actions: 62.851.106 bytes, SHA-256 `d0cfe5d10565cf98efe601767a6ba0d3a87e39b0fce75a9a6dea3b8e2e64e956`, digest oficial confirmado, contém o ZIP interno idêntico. 657 arquivos, 656 entradas do manifesto verificadas por tamanho e hash; CRC íntegro; sem extras/ausentes; 592 PNG e 14 DOCX. Expiração 16/12/2026 22:36:23 UTC (14 dias). Guardar cópia externa, não duplicar binários no Git.
## Arquivos primários (raiz digitalizador-wd04/)
| Caminho | SHA-256 |
|---|---|
| manifest.json | 6a846b75b39c94cfde932594ac172ab56b86cc46c33a991d592415fd82e09b9c |
| matriz-wd04.csv | fba3646d06e7dfb4dcde72ba4f48771f121b9d800a58388ba90a66c7ca7e8c94 |
| composition-contract.json | cd29a5190b19e63687b66dbb15115820aeab377bb0e04e7d3ab7cf8c01aa4b57 |
| inventario-composicao.json | 8ec7f1d0b3fe1f6d3b1d74a970398f4510dbd05dfd535ec8c9b77990b899453a |
| 03-testes/summary.json | 30413d6b957c00c6515157c7b38c3d2a4fb6c8b7751d0c52efd76becd7df03a6 |
| 03-testes/composition-comparison.json | 38e808b339198b6119a4c2c0cec171f8b65fbb31bb3b86553b94df6006adddf8 |
| 03-testes/composition-specific-states.json | b347d5b6c3d998cbfdc9ccc0e0113fd5a84dc1b328530a34eaa6ff33b176c20f |
| 03-testes/typography-icon-comparison.json | ce502a6b0d5a037a5b14daceee210ad4aa0018a5cd0d6e73c2684bb37ee79000 |
| 03-testes/typography-specific-states.json | c3f035234058e794f490f4a66760316ea3ce6d6f3d1b15beceda6da11a3b20f4 |
| 03-testes/metadata-coverage-audit.json | d649dab5d537c54ff161f80065764e6456dce4390b40560183b06791408220d3 |
| 03-testes/digitization-contrast-comparison.json | 4f57eb874cbf03a68b27745d483aa8fb3e31236ca132f406da7224e18f3c7618 |
| 03-testes/functional-comparison.json | 4a69443b1cfc75779e593c38f6ccaa03f494526d1054bdc8bb75af5e9d0792bd |
| 03-testes/lint-comparison.json | b04635d98daaddc99078aa1274186a020963d8b082f0f3fdfd0c3c7ffd3fd298 |
| 03-testes/prototype-audit.json | 9b6c0952c91922523fa29dc980e20ce01a41eac11f79960571621f596245f4b0 |
| 03-testes/technical.json | 5b39d4cc1abfaef64a21f6d1cc2b470b37095cfbedb5a6d5249fe7df6ceaaeb0 |
| 03-testes/visual-comparison.json | 5530c03c233bf9729b9968aecf763a1b9ffcd8ce5682d7a50e8402457cb12197 |
| baseline/03-testes/fixture-audit.json | 46cc738715aea765ac2daffc367146eabf481426aa79ffe764b679284410eb1e |
| candidate/03-testes/fixture-audit.json | 79ee8a42c9f566aad5ae0a8d5f0b900efd62f4c92cfd436a68dcdc832509dd67 |
| baseline/03-testes/fixture-contract-r05.json | 8a2ef0e84db032f9a8eef121a1e4c9f3559eea408ff010fc53b8c81f97a5c584 |
| candidate/03-testes/fixture-contract-r05.json | 9b3401c070e047b315f4af4cd6fd2964c0bdab82fe83924c8144faba30162477 |
| baseline/03-testes/network-isolation.json | 6ee08198dfd75db6caf32989849847971f40b3e40c413403593f87037556e4ab |
| candidate/03-testes/network-isolation.json | c3b8246aa3c5b61466ac530a488116c682810ca667fdfb99b8f5265a4d3c28c6 |
## Rastreabilidade
- [Matriz WD-04](matriz-wd04.csv) é cópia binária do pacote, blob Git e8246314966c11600b06f14d77eea6c25e695323. Referências wd04_evidence relativas à raiz; para baseline substituir candidate/ por baseline/. Não promover operações históricas.
- 27 gates em summary.json; composição básica e específica nos dois arquivos composition-*.json, propriedades tipográficas, cromáticas, iconográficas e funcionais nos respectivos relatórios. 592 PNG e 14 DOCX indexados pelo manifesto.
- D001: logs brutos 03-testes/lint-baseline.txt e lint-wd01.txt versus lint-comparison.json; ver [registro](05-divergencias-e-limitacoes.md). 
- Derivados da auditoria humana (externos ao ZIP original): wd04-auditoria-composicao.csv, 11.907 bytes, SHA-256 2d69dacf25a83d16bfa75ab4d1f11ef86d844010b40ac3e5424f48dc1861a7dc; wd04-comparativos-visuais.zip, 6.318.627 bytes, 14 painéis, SHA-256 abd92a8a18e4036bbd1724f49a3a487fd3c518edfe2439773c03e504fda6c84f. Conservar externamente; dados primários permanecem no artefato oficial.
- [Relatório definitivo](03-relatorio-definitivo.md), [certificação de composição](04-certificacao-composicao.md), [contrato](composition-contract.json), [divergências e limitações](05-divergencias-e-limitacoes.md) consolidam a aprovação humana sem alterar oráculos ou implementação.
