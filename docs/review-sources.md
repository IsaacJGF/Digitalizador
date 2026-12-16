# Provas e gabaritos na Revisão Interna

## Preparar a biblioteca

1. Abra **Prova e gabarito** e use **Adicionar PDFs** para selecionar as provas e os gabaritos oficiais. Se houver um PDF da versão anterior, use **Recuperar PDF anterior** e confira a página antes de vinculá-la.
2. Selecione **Prova** ou **Gabarito**, escolha o arquivo e localize o trecho. Confira visualmente a edição, o caderno, a modalidade e o número do item.
3. Informe as páginas físicas do arquivo, contando a partir de 1 e incluindo capas e separadores. Por exemplo, use `4, 6-8` para quatro páginas. A numeração impressa é opcional. Cada vínculo aceita até 50 páginas.
4. Vincule ao item. Use o grupo apenas quando as páginas servirem a todos os itens do mesmo grupo. Um vínculo individual substitui o compartilhado para aquele item. Inclua nele também o texto-base e as figuras necessárias. Ao remover o vínculo individual, confira se o compartilhado voltou a valer.

A identificação considera instituição, prova, ano, modalidade, caderno e grupo. O vínculo individual também considera ID e número. A biblioteca independe do formato da resposta. Uma mudança de edição exige nova conferência.

## Preparar um lote para IA

Em **Revisão por IA**, exporte o lote e abra **Conferir vínculos e sugerir páginas**. Escolha o PDF e clique em **Sugerir páginas da prova**. O aplicativo busca o início dos enunciados sem vínculo em uma passagem pelo documento. Só sugere uma página quando o trecho é suficientemente longo e ocorre em uma única página. Confira cada sugestão antes de selecioná-la. Para digitalizações sem texto, enunciados repetidos, itens com continuação ou figuras em outra página, faça o vínculo manual.

Quando todos os itens tiverem prova vinculada, **Baixar lote com páginas** gera um ZIP com os arquivos abaixo.

- `auditoria.json` reúne o lote e as fontes por item, com nome, SHA-256, páginas físicas e caminhos das imagens.
- `modelo.json` traz o modelo de devolução com a referência da prova preenchida. A conferência da prévia, o gabarito e as decisões continuam pendentes.
- `paginas/` contém uma imagem JPEG por página física de cada documento, mesmo quando vários itens usam a mesma página. A imagem mostra a página inteira e pode incluir outras questões.

Compartilhe o ZIP com a IA somente após conferir seu conteúdo. A API remota não lê arquivos locais. Oriente a IA a devolver apenas o modelo preenchido, registrar dúvidas quando faltar evidência e conferir a prévia do aplicativo separadamente. Sem gabarito oficial disponível, o vínculo da prova por si só não confirma a resposta. Siga a [validação e autorização do lote](review-batches.md) antes da gravação.

## Preservar os vínculos

O navegador guarda os PDFs e vínculos localmente, por perfil e endereço do aplicativo. Limpar os dados do site pode apagar a biblioteca. Guarde os PDFs originais e use **Exportar mapa** antes de trocar de dispositivo. O mapa contém identificadores e páginas, sem os PDFs. Adicione arquivos de conteúdo idêntico no destino e use **Importar mapa**. A importação é cancelada por inteiro se faltar um arquivo ou houver conflito. Remover um PDF elimina também seus vínculos locais.

## Testes

Com as dependências de teste indicadas em [Revisão por lotes](review-batches.md), execute `node --test tests/review*.mjs` e `node tests/review-interface.cjs`. Para validar no navegador em ambiente isolado, use itens de edições distintas, dois itens com grupo comum e um gabarito separado. Confira a persistência depois de recarregar, a ausência de seleção automática, a contagem das imagens únicas no ZIP e a restauração do mapa. Confira que criar vínculos não grava o histórico da revisão.
