# Revisão por IA · RA-02

## Como usar

1. Em **Revisão Interna**, filtre o ano, a prova, a instituição e a fila. Salve ou descarte o rascunho manual antes de abrir **Revisão por IA**.
2. Escolha uma questão, várias ou a página atual (até 25). Escolha entre pendentes, ajustes a reconferir, todos em aberto e todos os oito critérios. Se algum item estiver sem critérios nesse recorte, retire-o ou troque o modo. Identifique o item pelo UUID, número, modalidade, caderno, prova e ano. O grupo compartilhado não altera o escopo de itens.
3. Para usar a API externa ou o GitHub, marque a opção de integração deste lote. O padrão privado mantém a proposta na sessão da aba e requer aprovação pela tela habilitada para gravar. Clique em **Preparar lote**.
4. Baixe o pacote com os registros, catálogo ativo, estados e modelo. Expanda as questões para conferir a prévia. Envie à IA o pacote e os documentos originais em canal autorizado. O JSON contém referências de imagens, sem incorporar os PDFs e sem comprovar a aparência da tela. Não publique esses arquivos em Issues, commits ou comentários.
5. Solicite à IA que preencha apenas o objeto `modelo`, mantendo os IDs e as chaves indicadas em `avaliar`. Cada item requer documento, páginas físicas a partir de 1, indicação de prévia conferida, referência ao gabarito definitivo ou null e evidência por critério. Use `conferido_ok`, `precisa_ajuste`, `duvida` ou `nao_se_aplica`. Dúvidas e ajustes exigem observação. Sem gabarito verificável, registre dúvida. Sem acesso à prévia, registre dúvida na formatação e não aprove imagens. Não deduza ausência de imagem pelo cadastro. A análise visual cabe ao revisor ou à IA que disponha da prévia.
6. Importe o modelo preenchido em arquivo JSON ou cole o texto. Clique em **Validar sem gravar a revisão**. Uma proposta é armazenada separadamente do checklist. Confira os resultados e evidências por questão. Cada nova proposta com conteúdo diferente substitui a anterior e exige nova autorização.
7. Autorize pelo GitHub ou, em instância privada com a opção habilitada, marque a confirmação e clique em **Aplicar e conferir gravação**. O lote altera apenas status e notas dos critérios selecionados. Novas notas são acrescentadas às antigas com o prefixo [IA]. Toda alteração efetiva gera histórico. Não ocorre edição de questões nem de catálogo.
8. Use **Consultar lote** para obter o recibo e baixe o relatório completo ou apenas pendências. Uma questão com duas divergências aparece uma vez, com os dois campos. Os totais por motivo podem se sobrepor. Uma proposta validada mostra resultados projetados e zero gravações confirmadas.

### Recuperação

- Volte à seleção para preparar outro lote. Após F5, use **Retomar lotes desta aba**. A aba guarda a chave de sessão e os 30 IDs mais recentes. Fechar a aba pode impedir o retorno pela tela. O pacote não contém a chave privada da sessão.
- A validade é de 24 horas a partir da criação. Baixe o recibo antes do vencimento. O acesso vence no servidor e os registros temporários expirados são removidos na próxima criação de lote. O histórico normal da revisão permanece.
- Em caso de interrupção, consulte antes de repetir. A mesma autorização devolve o recibo já gravado, sem duplicar notas. O recibo registra o momento da transação. Alterações manuais posteriores podem mudar os estados atuais.
- Se uma questão, checklist ou catálogo mudar antes da aplicação, reexporte o lote e confira as mudanças. Falhas durante a transação revertem todas as gravações. **Cancelar lote** revoga um lote ainda não aplicado. Não apaga revisões anteriores.

## Instalação

Use o banco externo configurado para o Digitalizador. Primeiro faça os testes em homologação. Aplique as migrações na ordem abaixo antes de publicar a nova tela. As duas migrações antigas de criação e reconferência de novembro de 2026 precisam existir.

1. `20261216170000_save_review_checklist.sql` do PR 01, se ainda não aplicada.
2. `20261216180000_review_exam_identity.sql` para reabrir dados da prova e gabarito após troca de identificação e proteger a versão dos critérios.
3. `20261216190000_review_batches.sql` para lotes e catálogo ativo. O acesso SQL é restrito a service_role. A aplicação usa apenas o cliente externo do servidor.

| Configuração | Onde | Finalidade |
|---|---|---|
| REVIEW_AGENT_TOKEN | Servidor e cliente autorizado da IA | Exportar, consultar e validar lotes liberados |
| REVIEW_APPROVAL_TOKEN | Servidor e secret do ambiente GitHub review-approval | Autorizar uma proposta exata |
| REVIEW_BATCH_URL | Variável do ambiente GitHub review-approval | URL HTTPS publicada terminada em /api/review-batch |
| REVIEW_BROWSER_APPROVAL | Servidor, opcional | Somente o valor true habilita gravação pela tela |

Gere tokens distintos de pelo menos 32 caracteres aleatórios, separados da credencial de cadastro e do Supabase. Nunca os coloque no pacote ou no código do navegador. A tela continua aberta conforme a configuração do PR 01. A sessão da aba separa lotes, mas não autentica a identidade da pessoa. Mantenha REVIEW_BROWSER_APPROVAL desabilitada em ambientes públicos. Ative-a somente onde o acesso à aplicação já esteja restrito a operadores autorizados.

### Aprovação pelo GitHub

Use o ambiente **review-approval** restrito à branch main. Configure os revisores do ambiente conforme a política do repositório. Depois do merge e da implantação, o proprietário do repositório executa **Actions → Aprovar lote da Revisão Interna → Run workflow**, em main. Informe o UUID do lote e o SHA-256 completos que foram conferidos na tela. Marque a confirmação. A ação faz um único POST, não segue redirecionamentos e confere o recibo. O fluxo não executa em PR, push ou Issue. Nunca informe a credencial de aprovação à IA. O GitHub não recebe enunciados, pareceres ou documentos.

## Protocolo externo

Envie POST para `/api/review-batch` com Content-Type application/json e Authorization Bearer com o token do agente, até 2.000.000 bytes por envio. A criação e o cancelamento são feitos na tela. Para começar, informe o UUID do lote já liberado.

~~~json
{"acao":"exportar","lote":"ee5d8612-0cc3-4b38-a7ee-b25123890006"}
~~~

Exemplo fictício de resposta do agente para um lote com apenas o critério gabarito autorizado.

~~~json
{
  "acao": "validar",
  "manifesto": {
    "schema_version": 1,
    "lote": "ee5d8612-0cc3-4b38-a7ee-b25123890006",
    "itens": [{
      "id": "b300fd58-e900-4859-af51-be39670fcb4c",
      "fonte": {"pdf":"Caderno.pdf","paginas":[12],"gabarito":null,"previa_conferida":true},
      "criterios": {
        "gabarito":{"status":"duvida","evidencia":"Sem gabarito definitivo da versão azul","observacao":"Obter o gabarito oficial do caderno azul."}
      }
    }]
  }
}
~~~

Na tela, importe apenas o objeto interno manifesto. Para retomar, envie o mesmo pedido de exportação trocando a ação por `consultar`. O token do agente não pode aplicar, cancelar ou criar lotes. O endpoint não executa um modelo de IA. É necessário um cliente autenticado ou a troca dos arquivos JSON.

## Validação local

Com as dependências do aplicativo instaladas e Node 22 ou superior, instale as ferramentas isoladas de teste se necessário.

~~~sh
npm install --prefix tests --no-save --package-lock=false @electric-sql/pglite@0.6.3 esbuild@0.28.2 jsdom@31.3.0 react@19 react-dom@19 @testing-library/react@16.3.3 @testing-library/dom
node --test tests/review-checklist.mjs tests/review-batch.mjs
node tests/review-interface.cjs
npm run build
~~~

Para desativar o fluxo, retire as credenciais de automação, desabilite a aprovação pela tela e reverta a publicação da aplicação. Preserve o histórico e os recibos. A correção do gatilho pode permanecer ativa independentemente da interface de lotes.
