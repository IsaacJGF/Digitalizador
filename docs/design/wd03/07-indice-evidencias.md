# WD-03 — Índice certificado de evidências
Execução [46978757216](https://github.com/IsaacJGF/Digitalizador/actions/runs/46978757216), success; [artefato 15659961537](https://github.com/IsaacJGF/Digitalizador/actions/runs/46978757216/artifacts/15659961537); commit 17b2306cc21eb665b2353382192daa017493f013; baseline bf41a9b7b7084cb1fbf9242bdc8e5eee38980874. Aprovação humana 98/100, 02/12/2026.
## Pacotes imutáveis
| Etapa | Execução / artefato | ZIP interno bytes | SHA-256 |
|---|---|---:|---|
| Inicial | [46974465744](https://github.com/IsaacJGF/Digitalizador/actions/runs/46974465744) / [15655818811](https://github.com/IsaacJGF/Digitalizador/actions/runs/46974465744/artifacts/15655818811) | 61596996 | 13ba95c26f561e6bd72428f8435ec3382a2c20ef28372ca88ef59df254fb431a |
| R01 | [46978757216](https://github.com/IsaacJGF/Digitalizador/actions/runs/46978757216) / [15659961537](https://github.com/IsaacJGF/Digitalizador/actions/runs/46978757216/artifacts/15659961537) | 61472850 | c0d9e22f443b88da6e8b7fb0b217a178e45599ee0039b04a9605c7aa6b4d5de7 |
Wrapper R01: 61.024.625 bytes, SHA-256 70c13a960a83d1e969f1227c79f4ebf8f149a2c047c2942bf2cf01e3aaa783b8, digest oficial do GitHub. ZIP interno digitalizador-wd03-reteste-01.zip; 655 arquivos, 654 entradas do manifesto verificadas por tamanho/hash, CRC íntegro, nenhum extra/ausente, 592 PNG, 14 DOCX. Retenção 14 dias, expiração informada 16/12/2026 22:02:15 UTC. Guardar cópia externa, sem duplicar binários no Git.
## Arquivos primários (raiz digitalizador-wd03/)
| Caminho | SHA-256 |
|---|---|
| manifest.json | e83c5a9de23098128d26691dcbdce7119fad13aed0d16984f8c54768466f8c3b |
| matriz-wd03.csv | f74cafc4b64067a88caf11bb6ce35ce7a97241ef67d423865c9aea740480bd7c |
| 03-testes/summary.json | 8caa3943b5535f55c5118129e96dd57d68b3896fdc02f272699795333cd1c4b9 |
| 03-testes/metadata-coverage-audit.json | d649dab5d537c54ff161f80065764e6456dce4390b40560183b06791408220d3 |
| 03-testes/typography-icon-comparison.json | 699da688d206c907a278fcf5dd95c0392698e2b2c6f2d323c34eb8716dc666d6 |
| 03-testes/typography-specific-states.json | 0e47e379155bf7b8991c259a528cf48e937dc2e8028424bec0e4401ee8e75472 |
| 03-testes/digitization-contrast-comparison.json | 492a64aeeb27a5995dda134607f2efefd5469820133dcaead7a686415acb6f6e |
| 03-testes/functional-comparison.json | 4a69443b1cfc75779e593c38f6ccaa03f494526d1054bdc8bb75af5e9d0792bd |
| 03-testes/lint-comparison.json | b04635d98daaddc99078aa1274186a020963d8b082f0f3fdfd0c3c7ffd3fd298 |
| 03-testes/prototype-audit.json | f5b93218cd1dc4703256b4a232a2b7ab191589c6405d62e1945fe02102d8801c |
| 03-testes/technical.json | 41c1e45a96371eeab69c16911dfcf3077810fcd0a150d1d5bac03977f36d172f |
| 03-testes/visual-comparison.json | c014b08f5cca8bbc51467bcd732c325ffaf6cff1de618d79e06115dbc2349c1c |
| baseline/03-testes/fixture-audit.json | ed236a2c5e16fb7bcddf649742503ce45a6ae61a4f446af067e8ea1745f739d4 |
| candidate/03-testes/fixture-audit.json | 4921f3f3f7710165fa4668fb4c78327fe1649d81bf1c5621bf7ed63e698b29f1 |
| baseline/03-testes/fixture-contract-r05.json | a098e0602ca2ad978f36999d82d2b4f0d347ea457850e5e483953ed6b432da3f |
| candidate/03-testes/fixture-contract-r05.json | 651d5256fd53765b4e65464d0dcfc714ed6af54a3967b063ceccaf6b0e576e31 |
| baseline/03-testes/network-isolation.json | 2373e2b248e74db5d8ff3f8b0aeb08238081a5023ac187b2d5fb8b5e42183327 |
| candidate/03-testes/network-isolation.json | 40191427bdc9da9b2e38bc3b4dc957cc536621a2d387e60e4068290602c140a0 |
| metadata-coverage-r01.json | df47dc1a7927da9bdb5d730d7d6ee35e0490f269397d4bdc7c4f74f40cdf086d |
| typography-contract.json | 23b3c42f14dc0686ef49e74fa8f1a0579401b326f550a1399d02bb09eed82dde |
## Rastreabilidade
- [Matriz WD-03](matriz-wd03.csv): cópia binária exata do artefato, blob b99daf2d269ffe20c8c4c6e2e04bf8997a47668f. Referências wd03_evidence relativas à raiz; para baseline substituir candidate/ por baseline/. Status histórico e 71 cenários por versão não equivalem a 128 operações homologadas.
- 21 gates em summary.json; 716 registros e 267 badges em typography-icon-comparison.json/typography-specific-states.json; contagens, falhas e checks em metadata-coverage-audit.json. 70 pares básicos e 40 estados específicos.
- 40 pares dinâmicos/80 sequências em digitization-contrast-comparison.json; 70 pares visuais em visual-comparison.json; capturas de cenários e estados nos caminhos indicados por fixture-audit.json; manifesto indexa todos os arquivos. 
- 16 painéis comparativos e CSV de 716 observações produzidos na auditoria humana como derivados externos, não parte do ZIP certificado: wd03-r01-comparativos.zip SHA-256 becc063e7c334a8ebf4d4470f3255e4ae2ac35c7355440446465b5ddb3162bc7; wd03-r01-metadados.csv SHA-256 b128e6212089bfc0e3f600f277bf980fa5fe089b71b994f97b4028b221e64bc4. Cópias locais não são artefatos permanentes do GitHub; dados primários preservados no ZIP.
- [Relatório definitivo](04-relatorio-definitivo.md), [certificação](05-certificacao-tipografica-iconografica.md), [divergências e limitações](06-divergencias-e-limitacoes.md) consolidam a aprovação humana.
