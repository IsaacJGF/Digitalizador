"""WD-01 R04: additional independently reset UI scenarios using the local fixture."""
import json
import re
import time
import zipfile
from xml.etree import ElementTree
from playwright.sync_api import expect
from fixture import IDS, GROUP

TEXTS=[
    "WD01 SINTÉTICA — Um móvel percorre 20 m em 5 s.",
    "WD01 SINTÉTICA — Determine a velocidade média.",
    "WD01 SINTÉTICA — Um bloco recebe uma força.",
    "WD01 SINTÉTICA — Um raio incide no espelho.",
]
NEW="WD04 QUESTÃO FICTÍCIA — verificação de escrita"
AREA="WD04 Área fictícia"
NOTE="WD04 anotação sintética"

def run_extra(check, get_page, prepare, fixture, out, snap):
    def run(identifier,label,fn):
        check(None,identifier,label,lambda:fn(get_page()))
    def rows(table):
        with fixture.lock:
            return json.loads(json.dumps(fixture.db[table]))
    def eventually(page,predicate):
        until=time.monotonic()+8
        while time.monotonic()<until:
            if predicate():return
            page.wait_for_timeout(100)
        assert predicate(),"Expected fixture state not observed"
    def card(page,index=3):
        return page.locator("div.group.relative").filter(has_text=TEXTS[index])
    def qedit(page,index=3):
        prepare(page,"/questoes")
        c=card(page,index)
        expect(c).to_have_count(1)
        c.hover()
        c.get_by_title("Editar questão").click()
        d=page.get_by_role("dialog")
        expect(d.get_by_text("Editar questão",exact=True)).to_be_visible()
        return d
    def draft(page):
        return page.evaluate("()=>JSON.parse(sessionStorage.getItem('digitalizador.draft'))")
    def draft_set(page,field,value,index=0):
        assert draft(page)["questoes"][index].get(field)==value
    def field(page,label):
        return page.get_by_text(label,exact=True).locator("xpath=..").locator("input,textarea").first
    def confirm(page,locator,accept=True):
        page.once("dialog",lambda d:d.accept() if accept else d.dismiss())
        locator.click()
    def review_question(page):
        prepare(page,"/revisao-interna")
        page.get_by_role("button",name=re.compile(re.escape(TEXTS[0]))).first.click()
        expect(page.get_by_role("button",name="Editar questão",exact=True)).to_be_enabled()
        expect(page.get_by_role("combobox",name="Estado de revisão: Enunciado")).to_be_enabled()
    def checks_for(qid=IDS[0]):
        return [x for x in rows("question_review_checks") if x["question_id"]==qid]
    def catalog_actions(page,name):
        return page.get_by_role("switch",name="Ativar "+name,exact=True).locator("xpath=../..")
    def make_area(page):
        prepare(page,"/catalogos")
        page.get_by_role("button",name="Adicionar área",exact=True).click()
        d=page.get_by_role("dialog")
        d.get_by_placeholder("Nome do item").fill(AREA)
        snap(page,"catalogo-nova-area")
        d.get_by_role("button",name="Adicionar",exact=True).click()
        expect(page.get_by_role("switch",name="Ativar "+AREA,exact=True)).to_be_visible()
        eventually(page,lambda:any(x["nome"]==AREA and x["ativo"] for x in rows("catalog_areas")))
    def download_doc(page,stem,expected):
        with page.expect_download(timeout=20000) as event:
            page.get_by_role("button",name=re.compile("^Gerar")).first.click()
        d=event.value
        dest=out/"04-preservacao-funcional"/"docx"/(stem+".docx")
        dest.parent.mkdir(parents=True,exist_ok=True);d.save_as(str(dest))
        with zipfile.ZipFile(dest) as z:
            assert z.testzip() is None
            text="".join(ElementTree.fromstring(z.read("word/document.xml")).itertext())
            for val in expected:assert val in text,"Missing DOCX text: "+val
        return d.suggested_filename

    def draft_navigation(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Enunciado",exact=True).fill("Primeiro item WD04")
        page.get_by_role("button",name="Adicionar item").click()
        page.get_by_placeholder("Enunciado",exact=True).fill("Segundo item WD04")
        page.get_by_role("button",name="Item 1",exact=True).click()
        expect(page.get_by_placeholder("Enunciado",exact=True)).to_have_value("Primeiro item WD04")
        page.get_by_role("button",name="Item 2",exact=True).click()
        expect(page.get_by_placeholder("Enunciado",exact=True)).to_have_value("Segundo item WD04")
    run("F013","Navegar entre itens e preservar enunciados individuais",draft_navigation)
    def draft_reference(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Texto, tabela ou comando geral que vale para todos os itens.")
        e.fill("Texto-base WD04")
        page.get_by_role("button",name="Adicionar item").click()
        expect(e).to_have_value("Texto-base WD04")
        page.get_by_role("button",name="Item 1",exact=True).click()
        expect(e).to_have_value("Texto-base WD04")
    run("F015","Editar texto-base compartilhado (fonte não exercitada)",draft_reference)
    def draft_statement(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Enunciado",exact=True)
        e.fill(NEW);expect(e).to_have_value(NEW)
        draft_set(page,"enunciado",NEW)
    run("F016","Editar enunciado e conferir rascunho",draft_statement)
    def draft_alt(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Texto da alternativa A")
        e.fill("Alternativa WD04");expect(e).to_have_value("Alternativa WD04")
        assert draft(page)["questoes"][0]["alternativas"][0]["texto"]=="Alternativa WD04"
        count=len(draft(page)["questoes"][0]["alternativas"])
        page.get_by_role("button",name="Adicionar",exact=True).click()
        assert len(draft(page)["questoes"][0]["alternativas"])==count+1
    run("F018","Editar e adicionar alternativa (remoção pendente)",draft_alt)
    def draft_year(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("2023",exact=True).fill("2026")
        draft_set(page,"ano","2026")
    run("F021","Alterar ano (prova/instituição pendentes)",draft_year)
    def draft_answer(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Ex.: A",exact=True).fill("B")
        page.get_by_placeholder("Observações, resolução ou comentário").fill(NOTE)
        draft_set(page,"resposta","B");draft_set(page,"observacoes",NOTE)
    run("F023","Editar resposta e observações; conferir persistência",draft_answer)
    def save_manual(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        page.get_by_role("button",name="Salvar 1 item",exact=True).click()
        d=page.get_by_role("alertdialog")
        expect(d).to_be_visible()
        snap(page,"classificacao-incompleta")
        d.get_by_role("button",name="Salvar mesmo assim").click()
        expect(page.get_by_role("heading",name="Questões salvas",exact=True)).to_be_visible()
        eventually(page,lambda:len(rows("questions"))==5 and sum(x["enunciado"]==NEW for x in rows("questions"))==1)
        expect(page.get_by_text(NEW,exact=True)).to_be_visible()
        assert all(any(x["id"]==qid for x in rows("questions")) for qid in IDS)
    run("F025","Salvar questão manual e conferir registro novo",save_manual)
    def cancel_draft(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        confirm(page,page.get_by_role("button",name="Cancelar",exact=True))
        expect(page.get_by_role("heading",name="Digitalizar questão")).to_be_visible()
        assert draft(page) is None and len(rows("questions"))==4
    run("F026","Cancelar rascunho sem persistir questão",cancel_draft)
    def edit_question(page):
        d=qedit(page)
        d.get_by_placeholder("Enunciado da questão").fill(NEW)
        snap(page,"editor-questao")
        d.get_by_role("button",name="Salvar edição",exact=True).first.click()
        expect(page.get_by_text(NEW,exact=True)).to_be_visible()
        eventually(page,lambda:any(x["id"]==IDS[3] and x["enunciado"]==NEW for x in rows("questions")))
        assert len(rows("questions"))==4
    run("F033","Editar questão salva e conferir ID original",edit_question)
    def duplicate(page):
        prepare(page,"/questoes")
        c=card(page);c.hover();c.get_by_title("Duplicar",exact=True).click()
        eventually(page,lambda:len(rows("questions"))==5)
        copies=[x for x in rows("questions") if x["enunciado"]==TEXTS[3]]
        assert len(copies)==2 and len({x["id"] for x in copies})==2
        assert {x["id"] for x in copies}.intersection(IDS)=={IDS[3]}
        expect(page.get_by_text(TEXTS[3],exact=True)).to_have_count(2)
    run("F034","Duplicar questão e conferir novo ID",duplicate)
    def delete(page):
        prepare(page,"/questoes")
        c=card(page);c.hover()
        confirm(page,c.get_by_title("Excluir",exact=True),False)
        assert len(rows("questions"))==4
        confirm(page,c.get_by_title("Excluir",exact=True))
        eventually(page,lambda:len(rows("questions"))==3 and not any(x["id"]==IDS[3] for x in rows("questions")))
        expect(page.get_by_text(TEXTS[3],exact=True)).to_have_count(0)
        assert {x["id"] for x in rows("questions")}==set(IDS[:3])
    run("F035","Cancelar exclusão e excluir somente ID escolhido",delete)
    def reference_edit(page):
        prepare(page,"/questoes")
        card(page,0).get_by_role("button",name="Ver referência").click()
        d=page.get_by_role("dialog")
        expect(d.get_by_text("Referência/texto-base",exact=True)).to_be_visible()
        snap(page,"referencia-leitura")
        d.get_by_role("button",name="Editar referência").click()
        d.get_by_placeholder("Fonte do texto-base, se houver").fill("Fonte WD04")
        snap(page,"referencia-edicao")
        d.get_by_role("button",name="Salvar referência").click()
        eventually(page,lambda:all(x["referencia_fonte"]=="Fonte WD04" for x in rows("questions") if x["grupo_id"]==GROUP))
        assert all(x.get("referencia_fonte")!="Fonte WD04" for x in rows("questions") if x["grupo_id"]!=GROUP)
    run("F036","Editar fonte compartilhada apenas no grupo",reference_edit)
    def select_group(page):
        prepare(page,"/questoes")
        page.get_by_role("button",name="Limpar",exact=True).click()
        card(page,0).get_by_role("button",name="Selecionar grupo").click()
        for i in (0,1):expect(card(page,i).get_by_role("checkbox")).to_have_attribute("aria-checked","true")
        for i in (2,3):expect(card(page,i).get_by_role("checkbox")).to_have_attribute("aria-checked","false")
    run("F038","Selecionar grupo sem incluir questões externas",select_group)
    def open_doc(page):
        prepare(page,"/questoes")
        page.get_by_role("button",name="Criar documento",exact=True).click()
        expect(page.get_by_role("heading",name="Criar documento",exact=True)).to_be_visible()
        expect(page.get_by_role("heading",name="Questões (2)",exact=True)).to_be_visible()
    run("F039","Abrir documento com seleção existente",open_doc)
    def search_review(page):
        prepare(page,"/revisao-interna")
        page.get_by_role("textbox",name="Buscar questões para revisão").fill("velocidade média")
        expect(page.get_by_text("Questão 1 de 1",exact=True)).to_be_visible()
        expect(page.get_by_role("button",name=re.compile(re.escape(TEXTS[1]))).first).to_be_visible()
    run("F043","Pesquisar na fila e conferir resultado único",search_review)
    def metadata_review(page):
        review_question(page)
        panel=page.get_by_label("Dados de conteúdos e origem")
        expect(panel.get_by_text("Cinemática",exact=True).first).to_be_visible()
        expect(panel.get_by_text("ENEM",exact=True).first).to_be_visible()
    run("F046","Consultar metadados da questão selecionada",metadata_review)
    def editor_review(page):
        review_question(page)
        page.get_by_role("button",name="Editar questão",exact=True).click()
        d=page.get_by_role("dialog")
        expect(d.get_by_text("Editar questão",exact=True)).to_be_visible()
        expect(d.get_by_placeholder("Enunciado da questão")).to_have_value(TEXTS[0])
        snap(page,"revisao-editor")
    run("F048","Abrir editor interno com conteúdo correspondente",editor_review)
    def save_review(page):
        review_question(page)
        page.get_by_role("button",name="Editar questão",exact=True).click()
        d=page.get_by_role("dialog")
        d.get_by_placeholder("Enunciado da questão").fill(NEW)
        d.get_by_role("button",name="Salvar edição",exact=True).first.click()
        eventually(page,lambda:any(x["id"]==IDS[0] and x["enunciado"]==NEW for x in rows("questions")))
        assert next(x for x in rows("questions") if x["id"]==IDS[1])["enunciado"]==TEXTS[1]
    run("F049","Salvar edição via revisão interna",save_review)
    def status_review(page):
        review_question(page)
        page.get_by_role("combobox",name="Estado de revisão: Enunciado").click()
        snap(page,"revisao-opcoes-criterio")
        page.get_by_role("option",name="Conferido — OK",exact=True).click()
        eventually(page,lambda:any(x["criterio"]=="enunciado" and x["status"]=="conferido_ok" for x in checks_for()))
        assert sum(x["status"]=="conferido_ok" for x in checks_for())==1
    run("F050","Mudar estado de um critério",status_review)
    def note_review(page):
        review_question(page)
        e=page.get_by_role("textbox",name="Anotação interna: Enunciado")
        e.fill(NOTE);e.press("Tab")
        eventually(page,lambda:any(x["criterio"]=="enunciado" and x["observacao"]==NOTE for x in checks_for()))
        assert all(x["status"]=="pendente" for x in checks_for())
        expect(e).to_have_value(NOTE)
    run("F051","Registrar anotação sem alterar status",note_review)
    def complete_review(page):
        review_question(page)
        page.get_by_role("button",name="Marcar todos os critérios como conferidos para a questão 114",exact=True).click()
        eventually(page,lambda:len(checks_for())==8 and all(x["status"]=="conferido_ok" for x in checks_for()))
        expect(page.get_by_role("button",name="Conferidas (2)",exact=True)).to_be_visible()
    run("F052","Concluir oito critérios e conferir fila",complete_review)
    def collapse_area(page):
        prepare(page,"/catalogos")
        btn=page.get_by_role("button",name="Recolher Mecânica",exact=True)
        if btn.count()==0:page.get_by_role("button",name="Expandir Mecânica",exact=True).click()
        expect(page.get_by_text("Cinemática",exact=True).first).to_be_visible()
        page.get_by_role("button",name="Recolher Mecânica",exact=True).click()
        expect(page.get_by_text("Cinemática",exact=True)).to_have_count(0)
        page.get_by_role("button",name="Expandir Mecânica",exact=True).click()
        expect(page.get_by_text("Cinemática",exact=True).first).to_be_visible()
    run("F054","Expandir/recolher área individual (conteúdo pendente)",collapse_area)
    run("F056","Adicionar área e confirmar registro (subníveis pendentes)",make_area)
    def rename_area(page):
        make_area(page)
        catalog_actions(page,AREA).get_by_role("button",name="Editar",exact=True).click()
        d=page.get_by_role("dialog")
        d.get_by_role("textbox").fill(AREA+" editada")
        snap(page,"catalogo-editar")
        d.get_by_role("button",name="Salvar",exact=True).click()
        expect(page.get_by_role("switch",name="Ativar "+AREA+" editada",exact=True)).to_be_visible()
        eventually(page,lambda:any(x["nome"]==AREA+" editada" for x in rows("catalog_areas")))
        assert len(rows("catalog_areas"))==3
    run("F057","Renomear área recém-criada e conferir persistência",rename_area)
    def toggle_area(page):
        prepare(page,"/catalogos")
        btn=page.get_by_role("switch",name="Ativar Mecânica",exact=True)
        expect(btn).to_have_attribute("aria-checked","true")
        btn.click();expect(btn).to_have_attribute("aria-checked","false")
        eventually(page,lambda:next(x for x in rows("catalog_areas") if x["nome"]=="Mecânica")["ativo"] is False)
        btn.click();expect(btn).to_have_attribute("aria-checked","true")
        eventually(page,lambda:next(x for x in rows("catalog_areas") if x["nome"]=="Mecânica")["ativo"] is True)
    run("F058","Desativar e reativar área",toggle_area)
    def remove_area(page):
        make_area(page)
        confirm(page,page.get_by_role("button",name="Excluir "+AREA,exact=True))
        eventually(page,lambda:not any(x["nome"]==AREA for x in rows("catalog_areas")))
        expect(page.get_by_role("switch",name="Ativar "+AREA,exact=True)).to_have_count(0)
        assert len(rows("catalog_areas"))==2
    run("F060","Excluir área sintética sem dependências",remove_area)
    def disabled_merge(page):
        prepare(page,"/catalogos")
        expect(catalog_actions(page,"Mecânica").get_by_role("button",name="Mesclar",exact=True)).to_be_disabled()
        assert len(rows("catalog_areas"))==2
    run("F118","Impedir mesclagem de área com filhos",disabled_merge)
    def dashboard(page):
        prepare(page,"/analise-provas")
        for title in ("Conteúdos mais cobrados","Questões por ano","Distribuição por área"):
            expect(page.get_by_text(title,exact=True).first).to_be_visible()
        snap(page,"analise-panorama")
    run("F065","Conferir três painéis do Panorama",dashboard)
    def analytics_tab(page,title):
        prepare(page,"/analise-provas")
        tab=page.get_by_role("tab",name=title,exact=True)
        tab.click();expect(tab).to_have_attribute("aria-selected","true")
        panel=page.get_by_role("tabpanel")
        expect(panel).to_be_visible()
        assert len(panel.inner_text().strip())>20
        snap(page,"analise-aba")
    for fid,title in (("F066","Áreas e conteúdos"),("F067","Comparar períodos"),("F069","Padrões"),("F070","Textos-base"),("F071","Qualidade da base")):
        run(fid,"Abrir painel "+title+" (cálculos não certificados)",lambda p,t=title:analytics_tab(p,t))
    def document_fields(page):
        prepare(page,"/documento")
        for label,val in (("Título","WD04 título"),("Instituição","Escola fictícia"),("Disciplina","Física"),("Professor","Docente fictício"),("Turma","Turma WD04"),("Data","02/12/2026")):
            f=field(page,label);f.fill(val);expect(f).to_have_value(val)
        snap(page,"documento-configuracao")
        download_doc(page,"configurado",["WD04 título",TEXTS[0],TEXTS[1]])
    run("F080","Configurar cabeçalho e exportar título e itens",document_fields)
    def document_layout(page):
        prepare(page,"/documento")
        for label,val in (("Instruções","Instrução WD04"),("Fonte (pt)","14"),("Espaço entre questões","320")):
            f=field(page,label);f.fill(val);expect(f).to_have_value(val)
        download_doc(page,"layout",["Instrução WD04",TEXTS[0]])
    run("F081","Alterar instruções, fonte e espaçamento (layout não certificado)",document_layout)
    def enem_doc(page):
        prepare(page,"/documento")
        page.get_by_role("checkbox",name=re.compile("Modelo ENEM")).check()
        expect(field(page,"Instituição")).to_be_disabled()
        field(page,"Identificação menor").fill("WD04 ENEM")
        field(page,"Caderno / área").fill("Física")
        snap(page,"documento-enem")
        name=download_doc(page,"enem",[TEXTS[0],TEXTS[1]])
        assert name.endswith("-modelo-enem.docx")
    run("F082","Configurar e exportar ENEM (PAS válido pendente)",enem_doc)
    def invalid_pas(page):
        prepare(page,"/documento")
        page.get_by_role("checkbox",name=re.compile("Modelo PAS")).check()
        expect(page.get_by_text("fora do PAS",exact=True)).to_have_count(2)
        downloads=[]
        page.on("download",lambda d:downloads.append(d))
        page.get_by_role("button",name=re.compile("^Gerar")).first.click()
        expect(page.get_by_text(re.compile("Modelo PAS é exclusivo para questões PAS"))).to_be_visible()
        snap(page,"documento-pas-incompativel")
        assert not downloads
    run("F123","Impedir exportação PAS com questões ENEM",invalid_pas)
    def remove_doc(page):
        prepare(page,"/documento")
        c=page.get_by_text(TEXTS[1],exact=True)
        row=c.locator("xpath=ancestor::div[.//button[normalize-space()='▲'] and .//button[normalize-space()='▼']][1]")
        row.locator("button").last.click()
        expect(page.get_by_role("heading",name="Questões (1)",exact=True)).to_be_visible()
        expect(page.get_by_text(TEXTS[1],exact=True)).to_have_count(0)
        expect(page.get_by_text(TEXTS[0],exact=True)).to_be_visible()
        assert len(rows("questions"))==4
    run("F079","Remover seleção de documento sem excluir do banco",remove_doc)
    def reference_cancel(page):
        prepare(page,"/questoes")
        card(page,0).get_by_role("button",name="Ver referência").click()
        d=page.get_by_role("dialog")
        d.get_by_role("button",name="Editar referência").click()
        d.get_by_placeholder("Fonte do texto-base, se houver").fill("NÃO SALVAR WD04")
        d.get_by_role("button",name="Cancelar edição").click()
        d.get_by_role("button",name="Editar referência").click()
        expect(d.get_by_placeholder("Fonte do texto-base, se houver")).to_have_value("Material sintético")
        assert all(x.get("referencia_fonte")!="NÃO SALVAR WD04" for x in rows("questions"))
    run("F113","Cancelar referência e recuperar valor original",reference_cancel)
    def format_text(page,tool,expected):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Enunciado",exact=True)
        e.fill("WD04");e.focus();e.press("Control+a")
        wrapper=e.locator("xpath=ancestor::div[.//button[@title='Negrito']][1]")
        wrapper.get_by_title(tool,exact=True).click()
        expect(e).to_have_value(expected)
        draft_set(page,"enunciado",expected)
        snap(page,"editor-formatacao")
    run("F091","Aplicar negrito (demais estilos pendentes)",lambda p:format_text(p,"Negrito","**WD04**"))
    run("F092","Aplicar sobrescrito (subscrito pendente)",lambda p:format_text(p,"Sobrescrito","<sup>WD04</sup>"))
    def table_dialog(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Enunciado",exact=True)
        e.locator("xpath=ancestor::div[.//button[@title='Inserir ou editar tabela']][1]").get_by_title("Inserir ou editar tabela",exact=True).click()
        expect(page.get_by_role("dialog")).to_be_visible()
        snap(page,"editor-tabela")
        page.keyboard.press("Escape")
        expect(page.get_by_role("dialog")).to_have_count(0)
    run("F094","Abrir e cancelar editor de tabela (inserção pendente)",table_dialog)
    def edit_alt(page):
        d=qedit(page)
        d.get_by_placeholder("Texto da alternativa A").fill("WD04 alternativa editada")
        d.get_by_role("button",name="Salvar edição",exact=True).first.click()
        eventually(page,lambda:any(x["id"]==IDS[3] and x["alternativas"][0]["texto"]=="WD04 alternativa editada" for x in rows("questions")))
    run("F126","Editar alternativa e conferir escrita (imagem pendente)",edit_alt)
    def edit_hierarchy(page):
        d=qedit(page)
        d.locator("#edit-area").click()
        page.get_by_role("option",name="Mecânica",exact=True).click()
        d.locator("#edit-conteudo").click()
        expect(page.get_by_role("option",name="Cinemática",exact=True)).to_be_visible()
        expect(page.get_by_role("option",name="Espelhos",exact=True)).to_have_count(0)
        page.get_by_role("option",name="Cinemática",exact=True).click()
        d.locator("#edit-sub").click()
        expect(page.get_by_role("option",name="Movimento uniforme",exact=True)).to_be_visible()
        expect(page.get_by_role("option",name="Reflexão",exact=True)).to_have_count(0)
        snap(page,"editor-hierarquia")
        page.get_by_role("option",name="Movimento uniforme",exact=True).click()
    run("F127","Restringir opções de classificação pela hierarquia",edit_hierarchy)
    def separate_answers(page):
        prepare(page,"/documento")
        page.get_by_role("checkbox",name="Incluir gabarito",exact=True).check()
        page.get_by_role("checkbox",name="Em arquivo separado",exact=True).check()
        downloads=[]
        page.on("download",lambda d:downloads.append(d))
        page.get_by_role("button",name=re.compile("^Gerar")).first.click()
        until=time.monotonic()+20
        while len(downloads)<2 and time.monotonic()<until:page.wait_for_timeout(100)
        assert len(downloads)==2
        for d in downloads:
            name="gabarito" if d.suggested_filename.endswith("-gabarito.docx") else "questoes"
            target=out/"04-preservacao-funcional"/"docx"/("separado-"+name+".docx")
            target.parent.mkdir(parents=True,exist_ok=True);d.save_as(str(target))
            with zipfile.ZipFile(target) as z:
                assert z.testzip() is None and "word/document.xml" in z.namelist()
                if name=="questoes":assert TEXTS[0] in "".join(ElementTree.fromstring(z.read("word/document.xml")).itertext())
        assert sum(d.suggested_filename.endswith("-gabarito.docx") for d in downloads)==1
    run("F125","Gerar dois DOCX: questões e gabarito separado",separate_answers)
