"""WD-01 R04: additional independently reset UI scenarios using the local fixture."""
import json
import re
import time
import zipfile
from xml.etree import ElementTree
from playwright.sync_api import expect
from fixture import IDS, GROUP
import uuid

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
    def save_draft(page, expected, label):
        before=rows("questions")
        page.get_by_role("button",name=re.compile(r"^Salvar \d+ item")).click()
        d=page.get_by_role("alertdialog")
        expect(d).to_be_visible()
        snap(page,label+"-antes-salvar")
        d.get_by_role("button",name="Salvar mesmo assim").click()
        expect(page.get_by_role("heading",name="Questões salvas",exact=True)).to_be_visible()
        eventually(page,lambda:len(rows("questions"))==len(before)+1)
        after=rows("questions")
        assert all(next(x for x in after if x["id"]==original["id"])==original for original in before)
        new=[x for x in after if x["id"] not in {r["id"] for r in before}]
        assert len(new)==1
        for key,value in expected.items():
            assert new[0].get(key)==value, f"{key}: expected {value!r}, observed {new[0].get(key)!r}"
        assert draft(page) is None
        assert not any(e["status"]>=400 for e in fixture.events if e["case_id"]==fixture.case_id and e["resource"]=="questions" and e["method"]=="POST")
        return new[0]
    def preview(page, text, selector=None):
        page.get_by_role("button",name="Pré-visualizar",exact=True).click()
        d=page.get_by_role("dialog")
        target=d.locator(selector).filter(has_text=text) if selector else d.get_by_text(text,exact=True)
        expect(target.first).to_be_visible()
        snap(page,"preview")
        page.keyboard.press("Escape")
        expect(d).not_to_be_visible()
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
        preview(page,NEW)
        expect(e).to_have_value(NEW)
        save_draft(page,{"enunciado":NEW},"enunciado")
    run("F016","Editar enunciado, verificar prévia e registro salvo",draft_statement)
    def draft_alt(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("Texto da alternativa A",exact=True)
        expect(e).to_have_count(0)
        add=page.get_by_role("button",name="Adicionar",exact=True)
        add.click()
        e.fill("Alternativa A WD05");expect(e).to_have_value("Alternativa A WD05")
        add.click()
        b=page.get_by_placeholder("Texto da alternativa B",exact=True)
        b.fill("Alternativa B WD05");expect(b).to_have_value("Alternativa B WD05")
        # The alternative row has a direct unlabeled trash button, distinct from the toolbar.
        row=b.locator("xpath=ancestor::div[contains(@class,'items-start') and contains(@class,'rounded-md')][1]")
        row.locator(":scope > button").click()
        expect(b).to_have_count(0)
        expect(e).to_have_value("Alternativa A WD05")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        preview(page,"Alternativa A WD05")
        saved=save_draft(page,{"enunciado":NEW},"alternativa")
        assert len(saved["alternativas"])==1 and saved["alternativas"][0]["letra"]=="A" and saved["alternativas"][0]["texto"]=="Alternativa A WD05"
    run("F018","Criar A e B, editar, remover B, verificar prévia e persistência de A",draft_alt)
    def draft_year(page):
        prepare(page,"/revisar")
        e=page.get_by_placeholder("2023",exact=True)
        e.fill("2026");expect(e).to_have_value("2026")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        page.get_by_role("button",name="Adicionar item").click()
        expect(e).to_have_value("2026")
        page.get_by_role("button",name="Item 1",exact=True).click()
        expect(e).to_have_value("2026")
        page.get_by_role("button",name="Item 2",exact=True).click()
        confirm(page,page.get_by_role("button",name="Excluir item",exact=True))
        save_draft(page,{"enunciado":NEW,"ano":"2026"},"ano")
    run("F021","Alterar ano, verificar compartilhamento e registro salvo (prova/instituição pendentes)",draft_year)
    def draft_answer(page):
        prepare(page,"/revisar")
        a=page.get_by_placeholder("Ex.: A",exact=True)
        n=page.get_by_placeholder("Observações, resolução ou comentário")
        a.fill("B");n.fill(NOTE)
        expect(a).to_have_value("B");expect(n).to_have_value(NOTE)
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        save_draft(page,{"enunciado":NEW,"resposta":"B","observacoes":NOTE},"gabarito-observacao")
    run("F023","Editar resposta e observações; conferir valores salvos",draft_answer)
    def save_manual(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        page.get_by_placeholder("Ex.: A",exact=True).fill("B")
        page.get_by_role("button",name="Adicionar",exact=True).click()
        page.get_by_placeholder("Texto da alternativa A",exact=True).fill("Distrator WD05")
        page.get_by_role("button",name="Adicionar",exact=True).click()
        page.get_by_placeholder("Texto da alternativa B",exact=True).fill("Resposta WD05")
        saved=save_draft(page,{"enunciado":NEW,"resposta":"B","tipo":"multipla_escolha"},"classificacao-incompleta")
        expect(page.get_by_text(NEW,exact=True)).to_be_visible()
        assert [(a["letra"],a["texto"]) for a in saved["alternativas"]]==[("A","Distrator WD05"),("B","Resposta WD05")]
        assert saved["id"] not in IDS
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
        before=rows("questions")
        source=next(q for q in before if q["id"]==IDS[3])
        c=card(page);c.hover();c.get_by_title("Duplicar",exact=True).click()
        eventually(page,lambda:len(rows("questions"))==5)
        after=rows("questions")
        copies=[x for x in after if x["enunciado"]==TEXTS[3]]
        assert len(copies)==2 and len({x["id"] for x in copies})==2
        assert all(next(x for x in after if x["id"]==original["id"])==original for original in before)
        copied=next(x for x in copies if x["id"] not in IDS)
        assert copied["numero"]==source["numero"]+" cópia"
        for key in ("enunciado","alternativas","resposta","tipo","fonte","ano","prova","instituicao","area_geral","conteudo_principal","subconteudo_principal","observacoes","tags_livres","conteudos_relacionados"):
            assert copied.get(key)==source.get(key),key
        assert not any(e["status"]>=400 for e in fixture.events if e["case_id"]==fixture.case_id and e["resource"]=="questions" and e["method"]=="POST")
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
        downloads=[]; warnings=[]; requests=[]
        page.on("download",lambda d:downloads.append(d))
        page.on("console",lambda m:warnings.append(m.text) if m.type=="warning" else None)
        page.on("request",lambda r:requests.append({"method":r.method,"url":r.url}))
        page.evaluate("""()=>{window.wd05Notices=[];const obs=new MutationObserver(()=>{for(const el of document.querySelectorAll('[data-sonner-toast]')){if(!window.wd05Notices.includes(el.innerText))window.wd05Notices.push(el.innerText)}});obs.observe(document.body,{subtree:true,childList:true,characterData:true});}""")
        page.get_by_role("button",name=re.compile("^Gerar")).first.click()
        page.wait_for_timeout(3000)
        notices=page.evaluate("()=>window.wd05Notices")
        rejected=[m for m in warnings if "Questões incompatíveis com Modelo PAS" in m]
        attempts=[r for r in requests if r["method"]=="POST" and r["url"].startswith("http://127.0.0.1:4173/")]
        evidence={"warnings":warnings,"toasts":notices,"blocked_downloads":len(downloads),"app_post_requests":attempts,
            "toast_observed":any("Modelo PAS é exclusivo para questões PAS" in x for x in notices),"observation_ms":3000}
        snap(page,"documento-pas-incompativel")
        path=out/"03-testes"/"pas-blocking.json"
        path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
        assert rejected,"Expected original incompatibility branch console warning"
        assert not downloads and not attempts,"Unexpected download or generation request"
        # Positive control in the same browser: compatible model must actually download.
        page.get_by_role("checkbox",name=re.compile("Modelo ENEM")).check()
        download_doc(page,"pas-bloqueio-controle-enem",[TEXTS[0],TEXTS[1]])
        evidence["positive_control"]="ENEM download and XML PASS"
        path.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
        # Missing toast is reported, not silently interpreted as a pass for notification UX.
    run("F123","Bloquear PAS incompatível, observar aviso e ausência de geração; controle ENEM positivo",invalid_pas)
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
        preview(page,"WD04","strong" if tool=="Negrito" else "sup")
        expect(e).to_have_value(expected)
        snap(page,"editor-formatacao")
        save_draft(page,{"enunciado":expected},"formatacao")
    def certify_bold(page):
        from urllib.request import urlopen
        from urllib.parse import urlencode
        evidence={"id":"F091","status":"FAIL","scope":"isolated synthetic fixture",
                  "expected_markup":"**WD04**","expected_computed_font_weight":"700"}
        dest=out/"03-testes"/"F091-certificacao-complementar.json"
        def record():
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8")
        record()
        try:
            prepare(page,"/revisar")
            e=page.get_by_placeholder("Enunciado",exact=True)
            e.fill("WD04");e.focus();e.press("Control+a")
            wrapper=e.locator("xpath=ancestor::div[.//button[@title='Negrito']][1]")
            wrapper.get_by_title("Negrito",exact=True).click()
            expect(e).to_have_value("**WD04**")
            evidence["editor_markup"]=e.input_value()
            record()
            page.get_by_role("button",name="Pré-visualizar",exact=True).click()
            d=page.get_by_role("dialog")
            target=d.get_by_text("WD04",exact=True)
            expect(target).to_have_count(1)
            expect(target).to_be_visible()
            observed=target.evaluate("""el=>({text:el.textContent,tag:el.tagName.toLowerCase(),
                computed_font_weight:getComputedStyle(el).fontWeight})""")
            evidence["preview"]=observed
            record()
            snap(page,"preview-negrito-computado")
            assert observed["text"]=="WD04"
            expect(target).to_have_css("font-weight","700")
            assert observed["computed_font_weight"]=="700"
            page.keyboard.press("Escape")
            expect(d).not_to_be_visible()
            expect(e).to_have_value("**WD04**")
            snap(page,"editor-negrito")
            saved=save_draft(page,{"enunciado":"**WD04**"},"negrito")
            evidence["saved_record"]={"id":saved["id"],"enunciado":saved["enunciado"]}
            record()
            assert saved["id"] not in IDS
            # Independent HTTP readback, only within the already verified loopback namespace.
            query=urlencode({"id":"eq."+saved["id"],"select":"id,enunciado"})
            with urlopen("http://127.0.0.1:4174/rest/v1/questions?"+query,timeout=5) as response:
                status=response.status
                data=json.load(response)
            evidence["readback"]={"http_status":status,"rows":data}
            record()
            assert status==200 and len(data)==1
            assert data[0]["id"]==saved["id"] and data[0]["enunciado"]=="**WD04**"
            expect(page.get_by_role("heading",name="Questões salvas",exact=True)).to_be_visible()
            snap(page,"negrito-salvo")
            evidence["status"]="PASS"
        except Exception as exc:
            evidence["error"]=str(exc)
            raise
        finally:
            record()
    run("F091","Negrito: marcação, peso computado 700, salvamento e leitura HTTP do registro (demais estilos pendentes)",certify_bold)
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

    def seed_many(page):
        # Expand only this isolated case's initial dataset; no production traffic.
        with fixture.lock:
            source=fixture.db["questions"][3]
            if fixture.case_id=="F110":
                for q in fixture.db["questions"]:q["area_geral"]="Óptica"
            for i in range(16):
                q=json.loads(json.dumps(source))
                q.update(id=str(uuid.uuid5(uuid.NAMESPACE_DNS,"wd05-page-"+str(i))),numero=str(200+i),
                    enunciado=f"WD05 PAGINAÇÃO {i:02d}",grupo_id=None,area_geral="Óptica",
                    created_at=f"2025-01-{i+2:02d}T00:00:00Z")
                fixture.db["questions"].append(q)
        prepare(page,"/questoes")
        expect(page.get_by_text("Página 1 de 2",exact=True)).to_be_visible()
    def pagination(page):
        seed_many(page)
        cards=page.locator("div.group.relative").filter(has=page.get_by_role("button",name="Detalhes",exact=True))
        expect(cards).to_have_count(18)
        first=set(cards.all_text_contents())
        page.get_by_role("button",name="Próxima página",exact=True).click()
        expect(page.get_by_text("Página 2 de 2",exact=True)).to_be_visible()
        expect(cards).to_have_count(2)
        assert not first.intersection(cards.all_text_contents())
        expect(page.get_by_role("button",name="Próxima página",exact=True)).to_be_disabled()
        snap(page,"pagina-final")
        page.get_by_role("button",name="Página anterior",exact=True).click()
        expect(cards).to_have_count(18)
        assert set(cards.all_text_contents())==first
    run("F031","Paginar 20 questões: 18 e 2, sem repetição, retorno ao início",pagination)
    def select_across_pages(page):
        seed_many(page)
        page.get_by_role("button",name="Limpar",exact=True).click()
        page.get_by_role("button",name="Filtro avançado").click()
        page.locator("#filtro-area").click()
        page.get_by_role("option",name="Óptica",exact=True).click()
        page.get_by_role("button",name="Aplicar filtros").click()
        expect(page.get_by_role("button",name=re.compile(r"Selecionar todas as 20 questões"))).to_be_enabled()
        page.get_by_role("button",name=re.compile(r"Selecionar todas as 20 questões")).click()
        expected={x["id"] for x in rows("questions")}
        page.wait_for_function("(ids)=>{const got=JSON.parse(localStorage.getItem('digitalizador.selecionadas')||'[]');return got.length===ids.length&&ids.every(x=>got.includes(x))}",arg=list(expected))
        snap(page,"selecao-multiplas-paginas")
        page.get_by_role("button",name="Próxima página",exact=True).click()
        expect(page.get_by_text("Página 2 de 2",exact=True)).to_be_visible()
        boxes=page.locator("div.group.relative").filter(has=page.get_by_role("button",name="Detalhes",exact=True)).get_by_role("checkbox")
        expect(boxes).to_have_count(2)
        for box in boxes.all():expect(box).to_have_attribute("aria-checked","true")
    run("F110","Selecionar todos os 20 resultados filtrados em duas páginas",select_across_pages)
    def manual_hierarchy(page):
        prepare(page,"/revisar")
        def choose(label,value):
            trigger=page.get_by_text(label,exact=True).locator("xpath=..").get_by_role("combobox")
            trigger.click()
            page.get_by_role("option",name=value,exact=True).click()
        choose("Área geral *","Mecânica")
        choose("Conteúdo principal *","Cinemática")
        choose("Subconteúdo principal *","Movimento uniforme")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        btn=page.get_by_role("button",name="Salvar 1 item",exact=True)
        btn.click()
        expect(page.get_by_role("heading",name="Questões salvas",exact=True)).to_be_visible()
        eventually(page,lambda:len(rows("questions"))==5)
        saved=next(q for q in rows("questions") if q["id"] not in IDS)
        assert (saved["area_geral"],saved["conteudo_principal"],saved["subconteudo_principal"])==("Mecânica","Cinemática","Movimento uniforme")
    run("F019","Classificar área, conteúdo e subconteúdo e salvar com classificação completa",manual_hierarchy)
    def dock_cancel(page):
        prepare(page,"/revisar")
        page.get_by_placeholder("Enunciado",exact=True).fill(NEW)
        btn=page.locator("[data-review-save-dock=true]")
        expect(btn).to_have_text("Salvar 1 item")
        btn.click()
        d=page.get_by_role("alertdialog")
        expect(d).to_be_visible()
        d.get_by_role("button",name="Voltar e completar").click()
        expect(page.get_by_placeholder("Enunciado",exact=True)).to_have_value(NEW)
        assert len(rows("questions"))==4
        saved=save_draft(page,{"enunciado":NEW},"dock-salvar")
        assert saved["id"] not in IDS
    run("F088","Dock de salvamento: cancelar alerta, manter rascunho e salvar",dock_cancel)
