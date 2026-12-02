"""WD-01 Reteste 05: Playwright screenshots, checks and loopback fixture UI."""
import csv
import json
import os
import pathlib
import signal
import socket
import re
import subprocess
import sys
import time
import urllib.request
from playwright.sync_api import sync_playwright, expect
from fixture import Fixture, IDS

OUT=pathlib.Path(os.environ["WD_OUT"])
LOGS=OUT/"03-testes"
LOGS.mkdir(parents=True,exist_ok=True)
SIZES=[(1920,1080),(1440,900),(1366,768),(768,1024),(390,844)]
THEMES=["light","dark"]
VARIANTS=["blue","neutral","teal"]
SCREENS={"navigation":"Área de trabalho","library":"Banco de questões","editor":"Revisar digitalização","review":"Revisão interna","analytics":"Análise de provas"}
ROUTES={"/":"Digitalizar questão","/revisar":"Revisar digitalização","/questoes":"Questões salvas","/revisao-interna":"Revisão de questões","/catalogos":"Catálogos","/analise-provas":"Análise de Provas","/documento":"Criar documento"}
SHA=os.environ["GITHUB_SHA"]
BASE=os.environ["WD_BASE"]
MODE=sys.argv[1]
REPORT={"mode":MODE,"sha":SHA,"baseline":BASE,"status":"NOT_RUN","cases":[]}
NAME="prototype-audit.json" if MODE=="prototypes" else "fixture-audit.json"
def save():
    (LOGS/NAME).write_text(json.dumps(REPORT,ensure_ascii=False,indent=2),encoding="utf-8")
def capture(page,rel):
    p=OUT/rel;p.parent.mkdir(parents=True,exist_ok=True)
    page.screenshot(path=str(p),animations="disabled")
    return rel
def measure(page):
    return page.evaluate("""()=>({viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,horizontalOverflow:document.documentElement.scrollWidth>innerWidth+1,heading:document.querySelector('h1')?.textContent?.trim(),zoom:devicePixelRatio,scrollX,scrollY})""")
def context_for(browser,w,h):
    return browser.new_context(viewport={"width":w,"height":h},device_scale_factor=1,reduced_motion="reduce",service_workers="block",accept_downloads=True)
def contrast(page):
    return page.evaluate("""()=>{
      const root=document.querySelector('#frame'), s=getComputedStyle(root);
      function rgb(k){let v=s.getPropertyValue(k).trim();if(/^#[0-9a-f]{3}$/i.test(v))v='#'+v.slice(1).split('').map(c=>c+c).join('');if(!/^#[0-9a-f]{6}$/i.test(v))throw Error('unexpected token '+k);return [1,3,5].map(i=>parseInt(v.slice(i,i+2),16)/255)}
      function l(k){return rgb(k).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0)}
      return [['--ink','--bg'],['--ink','--surface'],['--muted','--surface'],['--muted','--side'],['--muted','--bg'],['--on','--accent'],['--accent','--soft'],['--good','--surface'],['--warn','--surface'],['--bad','--surface']].map(([fg,bg])=>{let a=l(fg),b=l(bg),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);return {fg,bg,ratio:r,pass:r>=4.5}})
    }""")
def prototype(browser):
    url=(pathlib.Path.cwd()/"docs/design/prototipos/index.html").as_uri()
    axe=pathlib.Path(os.environ["WD_BROWSER"])/"node_modules/axe-core/axe.min.js"
    for variant in VARIANTS:
      for theme in THEMES:
       for screen,title in SCREENS.items():
        for w,h in SIZES:
         row={"variant":variant,"theme":theme,"screen":screen,"width":w,"height":h,"fixture":"synthetic prototype","status":"FAIL","checks":{},"errors":[],"externalRequests":[]}
         try:
          with context_for(browser,w,h) as ctx:
           page=ctx.new_page()
           page.on("pageerror",lambda e:row["errors"].append(str(e)))
           def route_handler(r):
               if r.request.url==url or r.request.url.startswith("data:"):r.continue_()
               else:row["externalRequests"].append(r.request.url.split(":")[0]);r.abort()
           page.route("**/*",route_handler)
           page.goto(url);page.locator("#variant").select_option(variant);page.locator("#theme").select_option(theme);page.locator("#page").select_option(screen)
           expect(page.locator("h1")).to_have_text(title)
           row["metrics"]=measure(page)
           checks=row["checks"]
           checks["heading"]=row["metrics"]["heading"]==title
           checks["variant"]=page.locator("#frame").get_attribute("data-variant")==variant
           checks["theme"]=page.locator("#frame").get_attribute("data-theme")==theme
           checks["navigation"]=page.locator(".navitem[aria-current=page]").get_attribute("data-page")==screen
           checks["reflow"]=not row["metrics"]["horizontalOverflow"]
           row["screenshot"]=capture(page,f"06-prototipos/{variant}/{theme}/{screen}__{w}x{h}.png")
           page.locator("#variant").focus()
           checks["focus"]=page.evaluate("()=>document.activeElement.id==='variant' && getComputedStyle(document.activeElement).outlineStyle!=='none'")
           page.keyboard.press("Tab")
           checks["keyboard"]=page.evaluate("()=>document.activeElement.id==='theme'")
           other=next(k for k in SCREENS if k!=screen)
           page.locator(f'.navitem[data-page="{other}"]').click()
           checks["navClick"]=page.locator("#page").input_value()==other
           page.locator("#page").select_option(screen)
           if w==1440:
            row["contrast"]=contrast(page)
            checks["tokenContrast"]=all(x["pass"] for x in row["contrast"])
            page.add_script_tag(path=str(axe))
            row["accessibility"]=page.evaluate("""async()=>{const a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {version:a.testEngine.version,violations:a.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))}}""")
           checks["noJsErrors"]=not row["errors"]
           checks["noExternalRequests"]=not row["externalRequests"]
           row["status"]="PASS" if all(checks.values()) else "FAIL"
         except Exception as e:row["errors"].append(str(e))
         REPORT["cases"].append(row);save()
    REPORT["status"]="PASS" if len(REPORT["cases"])==150 and all(r["status"]=="PASS" for r in REPORT["cases"]) else "FAIL"

def run_fixture(browser):
    # Query the active network namespace via kernel APIs, not the inherited sysfs mount.
    # Fail closed before creating a fixture or starting the app.
    active=os.readlink("/proc/self/ns/net")
    parent=os.environ.get("WD_PARENT_NET","")
    interfaces=[name for _,name in socket.if_nameindex()]
    links=json.loads(subprocess.check_output(["ip","-j","link","show"],text=True))
    routes={family:json.loads(subprocess.check_output(["ip","-j",family,"route","show","table","all"],text=True)) for family in ("-4","-6")}
    network={"parent_namespace":parent,"active_namespace":active,"interfaces":interfaces,"links":links,"routes":routes}
    network["pass"]=bool(parent and active!=parent and set(interfaces)=={"lo"} and {x["ifname"] for x in links}=={"lo"} and "UP" in links[0].get("flags",[]) and all(r.get("dev")=="lo" for rows in routes.values() for r in rows))
    REPORT["network_isolation"]=network
    (LOGS/"network-isolation.json").write_text(json.dumps(network,indent=2),encoding="utf-8")
    save()
    if not network["pass"]:
        raise RuntimeError("Isolation not proven: require distinct namespace, loopback only and no non-loopback routes.")
    cwd=pathlib.Path(os.environ["WD_CHECKOUTS"])/"baseline"
    config=cwd/"src/lib/external-database-config.ts"
    original=config.read_text(encoding="utf-8")
    import re,difflib
    modified,n=re.subn(r'export const EXTERNAL_DATABASE_HOST = "[^"]+";', 'export const EXTERNAL_DATABASE_HOST = "127.0.0.1:4174";', original)
    modified,n2=re.subn(r'parsed.protocol !== "https:"','parsed.protocol !== "http:"',modified)
    if n!=1 or n2!=1:raise RuntimeError("Fixture adapter not applied: unexpected baseline config.")
    config.write_text(modified,encoding="utf-8")
    (LOGS/"fixture-adapter.diff").write_text("".join(difflib.unified_diff(original.splitlines(True),modified.splitlines(True),fromfile="baseline/original",tofile="disposable/loopback-only")),encoding="utf-8")
    fixture=None
    server=None
    url="http://127.0.0.1:4173"
    env={**os.environ,"EXTERNAL_SUPABASE_URL":"http://127.0.0.1:4174","EXTERNAL_SUPABASE_PUBLISHABLE_KEY":"wd01-fictitious-public","DIGITALIZADOR_SUPABASE_SECRET_KEY":"wd01-fictitious-admin"}
    REPORT["fixture"]="in-memory PostgREST subset; only disposable config adapter changed; no real Supabase or AI"
    REPORT["functional"]=[]
    current_case=None
    def snap(page,label):
        if current_case is None:raise RuntimeError("No active case")
        path=capture(page,f"02-evidencias-visuais/estados-especificos/{current_case['id']}__{label}.png")
        current_case.setdefault("states",[]).append({"path":path,"url":page.url,"label":label,"width":1440,"height":900,"theme":"light"})
    def check(_page,identifier,label,fn):
        nonlocal page,current_case
        r={"id":identifier,"test":label,"status":"FAIL","scope":"synthetic fixture UI","errors":[]}
        current_case=r
        fixture.reset(identifier)
        before=fixture.snapshot()
        event_start=len(fixture.events)
        try:
            with make_context(1440,900,"light") as test_ctx:
                page=test_ctx.new_page()
                page.set_default_timeout(10000)
                page.on("pageerror",lambda e:r["errors"].append(str(e)))
                r["console_diagnostics"]=[]
                page.on("console",lambda m:r["console_diagnostics"].append({"type":m.type,"text":m.text[:3000]}) if m.type in ("error","warning") else None)
                try:
                    fn()
                    if not r["errors"]:
                        r["status"]="PASS"
                except Exception as exc:
                    r["error"]=str(exc)
                try:
                    r["screenshot"]=capture(page,f"04-preservacao-funcional/cenarios/{identifier}.png")
                except Exception as exc:
                    r["screenshot_error"]=str(exc)
        except Exception as e:r["error"]=str(e)
        after=fixture.snapshot()
        r["fixture_changes"]={table:{"before":before[table],"after":after[table]} for table in before if before[table]!=after[table]}
        r["fixture_requests"]=[e for e in fixture.events[event_start:] if e["method"] in ("POST","PATCH","DELETE")]
        r["fixture_errors"]=[e for e in fixture.events[event_start:] if e["status"]>=400]
        r["fixture_seed_note"]="20 synthetic records prepared within this case; changes include test setup, not solely UI writes" if identifier in ("F031","F110") else "standard four-record fixture"
        REPORT["functional"].append(r);current_case=None;save()
    def prepare(page,route):
        page.goto(url+("/" if route=="/revisar" else route),wait_until="domcontentloaded",timeout=15000)
        if route=="/revisar":
            expect(page.get_by_role("heading",name=ROUTES["/"],exact=True)).to_be_visible(timeout=12000)
            page.get_by_role("button",name=re.compile("Manual")).click()
        expect(page.get_by_role("heading",name=ROUTES[route],exact=True)).to_be_visible(timeout=12000)
        if route=="/questoes":expect(page.get_by_text("WD01 SINTÉTICA — Um móvel percorre 20 m em 5 s.",exact=True)).to_be_visible(timeout=10000)
        if route=="/catalogos":expect(page.get_by_text("Mecânica",exact=True).first).to_be_visible(timeout=10000)
        if route=="/analise-provas":
            page.get_by_role("button",name="Analisar",exact=True).click()
            expect(page.get_by_role("tab",name="Panorama")).to_be_visible(timeout=12000)
        if route=="/revisao-interna":expect(page.get_by_text("Pendentes (3)",exact=True)).to_be_visible(timeout=12000)
        if route=="/documento":expect(page.get_by_role("heading",name="Questões (2)",exact=True)).to_be_visible(timeout=12000)
        if route=="/revisao-interna":expect(page.get_by_role("button",name="Editar questão",exact=True)).to_be_enabled(timeout=12000)
    def make_context(w,h,theme):
        ctx=context_for(browser,w,h)
        ctx.add_init_script("if(!localStorage.getItem('wd01-fixture-seeded')){localStorage.setItem('digitalizador.theme',"+json.dumps(theme)+");localStorage.setItem('digitalizador.selecionadas',"+json.dumps(json.dumps(IDS[:2]))+");localStorage.setItem('wd01-fixture-seeded','yes');}")
        ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith((url+"/","http://127.0.0.1:4174/","data:","blob:")) else r.abort())
        return ctx
    try:
      fixture=Fixture()
      # Confirm the fixture contract before booting the real UI.
      with urllib.request.urlopen("http://127.0.0.1:4174/rest/v1/questions?select=id",timeout=5) as response:
          assert len(json.load(response))==4
          assert response.headers["Content-Range"]=="0-3/4"
      with urllib.request.urlopen("http://127.0.0.1:4174/rest/v1/questions?enunciado=ilike.%25espelho%25",timeout=5) as response:
          assert len(json.load(response))==1
      from fixture_contract_r05 import verify_contract
      contract=verify_contract(fixture)
      REPORT["fixture_contract"]=contract
      (LOGS/"fixture-contract-r05.json").write_text(json.dumps(contract,ensure_ascii=False,indent=2),encoding="utf-8")
      REPORT["fixture_preflight"]="PASS" if contract["status"]=="PASS" else "FAIL"
      save()
      if contract["status"]!="PASS":raise RuntimeError("Local fixture HTTP contract failed; UI tests blocked.")
      with (LOGS/"app-dev-baseline.txt").open("w") as log:
        server=subprocess.Popen(["bun","run","dev","--host","127.0.0.1","--port","4173","--strictPort"],cwd=cwd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        for _ in range(90):
            try:
                with urllib.request.urlopen(url,timeout=2):break
            except Exception:time.sleep(1)
        else:raise RuntimeError("Local fixture server did not start")
        for route,title in ROUTES.items():
          for theme in THEMES:
           for w,h in SIZES:
            row={"route":route,"theme":theme,"width":w,"height":h,"fixture":"WD01 synthetic 4 questions","status":"FAIL","errors":[]}
            try:
             with make_context(w,h,theme) as ctx:
              page=ctx.new_page();page.set_default_timeout(10000);page.on("pageerror",lambda e:row["errors"].append(str(e)))
              prepare(page,route)
              page.wait_for_function("(theme)=>document.documentElement.classList.contains('dark') === (theme==='dark')",arg=theme,timeout=10000)
              page.evaluate("()=>document.fonts.ready")
              row["metrics"]=measure(page)
              row["actualTheme"]=page.evaluate("()=>document.documentElement.classList.contains('dark')?'dark':'light'")
              row["screenshot"]=capture(page,f"02-evidencias-visuais/baseline-fixture/{route.strip('/') or 'digitalizar'}__{theme}__{w}x{h}.png")
              row["status"]="PASS" if row["actualTheme"]==theme and not row["errors"] else "FAIL"
            except Exception as e:row["errors"].append(str(e))
            REPORT["cases"].append(row);save()
        # Separate functional checks with fresh browser state. A pass supports only the stated operation.
        with make_context(1440,900,"light") as ctx:
            page=ctx.new_page()
            def origins():
                prepare(page,"/")
                for name,label in (("PDF","Etapa 2 — Enviar PDF"),("Imagens","Etapa 2 — Enviar imagem")):
                    page.get_by_role("button",name=re.compile("^"+name)).click()
                    expect(page.get_by_text(label,exact=True)).to_be_visible()
                page.get_by_role("button",name=re.compile("Manual")).click()
                expect(page.get_by_role("heading",name=ROUTES["/revisar"])).to_be_visible()
            check(page,"F001","Alternar PDF/imagem e abrir manual",origins)
            def add_item():
                prepare(page,"/revisar")
                page.get_by_role("button",name="Adicionar item").click()
                expect(page.get_by_text("Itens da referência (2)",exact=True)).to_be_visible()
                page.once("dialog",lambda dialog:dialog.accept())
                page.get_by_role("button",name="Excluir item").click()
                expect(page.get_by_text("Itens da referência (1)",exact=True)).to_be_visible()
            check(page,"F014","Adicionar/remover item no rascunho",add_item)
            def search():
                prepare(page,"/questoes")
                page.get_by_placeholder("Pesquisar por palavra ou trecho da questão...").fill("espelho")
                expect(page.get_by_text(re.compile(r"^1 questão encontrada(?: ·|$)"))).to_be_visible()
                expect(page.get_by_text("WD01 SINTÉTICA — Um raio incide no espelho.",exact=True)).to_be_visible()
                page.get_by_placeholder("Pesquisar por palavra ou trecho da questão...").fill("semcorrespondencia")
                expect(page.get_by_text("Nenhuma questão encontrada",exact=True)).to_be_visible()
            check(page,"F027","Pesquisa com resultado e estado vazio",search)
            def filters():
                prepare(page,"/questoes")
                page.get_by_role("button",name="Filtro avançado").click()
                expect(page.get_by_role("dialog")).to_be_visible()
                snap(page,"filtro-avancado")
                page.locator("#filtro-area").click()
                page.get_by_role("option",name="Óptica",exact=True).click()
                page.get_by_role("button",name="Aplicar filtros").click()
                expect(page.get_by_role("dialog")).not_to_be_visible()
                expect(page.get_by_text(re.compile(r"^1 questão encontrada(?: ·|$)"))).to_be_visible()
                expect(page.get_by_text("WD01 SINTÉTICA — Um raio incide no espelho.",exact=True)).to_be_visible()
                snap(page,"filtro-optica-aplicado")
                page.get_by_role("button",name=re.compile("Filtro avançado")).click()
                page.get_by_role("button",name="Limpar filtros").click()
                page.get_by_role("button",name="Aplicar filtros").click()
                expect(page.get_by_text("Nenhum filtro avançado selecionado.",exact=True)).to_be_visible()
                from scenarios_r04 import TEXTS
                cards=page.locator("div.group.relative").filter(has=page.get_by_role("button",name="Detalhes",exact=True))
                expect(cards).to_have_count(4)
                for text in TEXTS:expect(cards.get_by_text(text,exact=True)).to_have_count(1)
                counter=page.get_by_text(re.compile(r"^4 quest.* encontradas(?: ·|$)")).first
                expect(counter).to_be_visible()
                REPORT["known_text_defect"]={"id":"WD01-D019","expected":"4 questões encontradas","observed":counter.inner_text(),"functional_oracle":"four distinct cards plus cleared filter state"}
                snap(page,"filtros-limpos-d019")
            check(page,"F028","Filtrar Óptica e limpar, conferindo 1 e 4 resultados",filters)
            def details():
                prepare(page,"/questoes")
                page.get_by_role("button",name="Detalhes",exact=True).first.click()
                expect(page.get_by_role("dialog")).to_be_visible()
                dialog=page.get_by_role("dialog")
                nxt=dialog.get_by_role("button",name="Próxima questão",exact=True)
                prev=dialog.get_by_role("button",name="Questão anterior",exact=True)
                expect(nxt).to_be_enabled()
                nxt.click()
                expect(prev).to_be_enabled()
                prev.click()
                expect(prev).to_be_disabled()
                dialog.get_by_role("button",name="Fechar",exact=True).first.click()
                expect(dialog).not_to_be_visible()
            check(page,"F032","Abrir detalhes, navegar próximo/anterior e fechar",details)
            def selection():
                prepare(page,"/questoes")
                box=page.get_by_role("checkbox").first
                before=box.get_attribute("aria-checked");box.click()
                expect(box).to_have_attribute("aria-checked","false" if before=="true" else "true")
            check(page,"F029","Alternar seleção individual",selection)
            def tree():
                prepare(page,"/catalogos")
                page.get_by_role("button",name="Recolher tudo").click()
                expect(page.get_by_role("button",name="Expandir Mecânica")).to_be_visible()
                page.get_by_role("button",name="Expandir tudo").click()
                expect(page.get_by_text("Cinemática",exact=True).first).to_be_visible()
            check(page,"F055","Expandir/recolher árvore",tree)
            def analytics():
                prepare(page,"/analise-provas")
                for t in ("Áreas e conteúdos","Comparar períodos","Resolução","Padrões","Textos-base","Qualidade da base","Panorama"):
                    tab=page.get_by_role("tab",name=t,exact=True);tab.click();expect(tab).to_have_attribute("aria-selected","true")
            check(page,"F068","Analisar conjunto sintético e navegar pelas sete abas",analytics)
            def review():
                prepare(page,"/revisao-interna")
                page.get_by_role("button",name="Todas (4)").click()
                expect(page.get_by_text("Todas as questões do recorte, em qualquer estado da revisão.",exact=True)).to_be_visible()
            check(page,"F041","Alternar fila da revisão interna",review)
            def docx():
                prepare(page,"/documento")
                with page.expect_download(timeout=12000) as download:
                    page.get_by_role("button",name=re.compile("Gerar")).first.click()
                d=download.value
                target=OUT/"04-preservacao-funcional/documento-fixture.docx";target.parent.mkdir(parents=True,exist_ok=True);d.save_as(str(target))
                import zipfile
                with zipfile.ZipFile(target) as z:
                    assert z.testzip() is None and "word/document.xml" in z.namelist()
                    assert "WD01 SINT" in z.read("word/document.xml").decode()
            check(page,"F084","Exportar DOCX sintético e conferir texto no XML",docx)

            def manual():
                prepare(page,"/revisar")
                expect(page.get_by_text("Itens da referência (1)",exact=True)).to_be_visible()
                assert page.evaluate("()=>JSON.parse(sessionStorage.getItem('digitalizador.draft')).questoes.length")==1
            check(page,"F011","Criar rascunho manual e confirmar item inicial",manual)

            def preview():
                prepare(page,"/revisar")
                page.get_by_role("button",name="Pré-visualizar",exact=True).click()
                expect(page.get_by_role("dialog")).to_be_visible()
                page.keyboard.press("Escape")
                expect(page.get_by_role("dialog")).not_to_be_visible()
            check(page,"F024","Abrir e fechar pré-visualização do rascunho",preview)

            def select_all():
                prepare(page,"/questoes")
                page.get_by_role("button",name="Filtro avançado").click()
                page.locator("#filtro-area").click()
                page.get_by_role("option",name="Óptica",exact=True).click()
                page.get_by_role("button",name="Aplicar filtros").click()
                btn=page.get_by_role("button",name=re.compile("Selecionar todas as 1 questões"))
                expect(btn).to_be_enabled()
                btn.click()
                expect(page.get_by_role("checkbox").first).to_have_attribute("aria-checked","true")
            check(page,"F030","Seleção de todos os resultados de filtro sintético (uma página)",select_all)

            def group():
                prepare(page,"/questoes")
                page.get_by_role("button",name="Ver itens",exact=True).first.click()
                dialog=page.get_by_role("dialog")
                expect(dialog.get_by_text("WD01 SINTÉTICA — Um móvel percorre 20 m em 5 s.",exact=True)).to_be_visible()
                expect(dialog.get_by_text("WD01 SINTÉTICA — Determine a velocidade média.",exact=True)).to_be_visible()
            check(page,"F037","Abrir os dois itens da referência compartilhada",group)

            def catalog_tabs():
                prepare(page,"/catalogos")
                page.get_by_role("tab",name="Provas",exact=True).click()
                expect(page.get_by_role("tab",name="Provas",exact=True)).to_have_attribute("aria-selected","true")
                expect(page.get_by_text("PAS 1",exact=True).first).to_be_visible()
                page.get_by_role("tab",name="Estrutura de conteúdos",exact=True).click()
                expect(page.get_by_text("Árvore de conteúdos",exact=True)).to_be_visible()
            check(page,"F053","Alternar estrutura de conteúdos e catálogo de provas",catalog_tabs)

            def analyze_total():
                prepare(page,"/analise-provas")
                expect(page.get_by_text("Amostra pequena (4):",exact=True)).to_be_visible()
                expect(page.get_by_text("Base analisada",exact=True)).to_be_visible()
            check(page,"F064","Executar análise e conferir total de quatro questões",analyze_total)

            def review_next():
                prepare(page,"/revisao-interna")
                expect(page.get_by_text("Questão 1 de 3",exact=True)).to_be_visible()
                page.get_by_role("button",name="Próxima questão",exact=True).click()
                expect(page.get_by_text("Questão 2 de 3",exact=True)).to_be_visible()
                page.get_by_role("button",name="Questão anterior",exact=True).click()
                expect(page.get_by_text("Questão 1 de 3",exact=True)).to_be_visible()
            check(page,"F044","Navegar anterior/próxima na fila pendente",review_next)

            def selected_doc():
                prepare(page,"/documento")
                expect(page.get_by_text("WD01 SINTÉTICA — Um móvel percorre 20 m em 5 s.",exact=True)).to_be_visible()
                expect(page.get_by_text("WD01 SINTÉTICA — Determine a velocidade média.",exact=True)).to_be_visible()
            check(page,"F075","Carregar duas questões selecionadas",selected_doc)

            def reorder_doc():
                selected_doc()
                buttons=page.get_by_role("button",name="▲",exact=True)
                expect(buttons.first).to_be_disabled()
                buttons.nth(1).click()
                texts=page.get_by_text(re.compile("^WD01 SINTÉTICA")).all_text_contents()
                assert texts[0].strip()=="WD01 SINTÉTICA — Determine a velocidade média."
                expect(buttons.first).to_be_disabled()
            check(page,"F076","Reordenar com setas e conferir limite e ordem",reorder_doc)

            def theme_toggle():
                prepare(page,"/")
                page.get_by_role("button",name="Ativar tema escuro").click()
                page.wait_for_function("()=>document.documentElement.classList.contains('dark')")
                page.reload()
                expect(page.get_by_role("button",name="Ativar tema claro")).to_be_visible()
                page.get_by_role("button",name="Ativar tema claro").click()
                page.wait_for_function("()=>!document.documentElement.classList.contains('dark')")
            check(page,"F086","Alternar tema e conferir restauração após reload",theme_toggle)

            def menu_nav():
                prepare(page,"/")
                for route,label in (("/questoes","Questões salvas"),("/catalogos","Catálogos"),("/analise-provas","Análise de Provas"),("/documento","Criar documento"),("/","Digitalizar")):
                    page.locator("nav:visible").get_by_role("link",name=label,exact=True).click()
                    expect(page.get_by_role("heading",name=ROUTES[route],exact=True)).to_be_visible(timeout=12000)
                    assert page.url.split("?")[0].endswith(route)
            check(page,"F085","Navegar pelas cinco entradas do menu",menu_nav)

            def review_link():
                prepare(page,"/questoes")
                page.get_by_role("link",name="Revisão interna",exact=True).click()
                expect(page.get_by_role("heading",name=ROUTES["/revisao-interna"],exact=True)).to_be_visible(timeout=12000)
            check(page,"F087","Acessar revisão interna pela biblioteca",review_link)
        from scenarios_r04 import run_extra
        run_extra(check,lambda:page,prepare,fixture,OUT,snap)
        REPORT["planned_functional_minimum"]=71
        REPORT["status"]="PASS" if len(REPORT["functional"])==71 and len({r["id"] for r in REPORT["functional"]})==71 and len(REPORT["cases"])==70 and all(r["status"]=="PASS" for r in REPORT["cases"]) and all(r["status"]=="PASS" for r in REPORT["functional"]) else "PARTIAL"
    finally:
      if fixture is not None:
          REPORT["fixture_requests"]=fixture.events
          REPORT["fixture_last_case_counts"]={k:len(v) for k,v in fixture.db.items()}
          fixture.reset("final-cleanup")
          REPORT["fixture_final_counts"]={k:len(v) for k,v in fixture.db.items()}
          fixture.close()
      if server and server.poll() is None:
          os.killpg(server.pid,signal.SIGTERM)
          try:server.wait(timeout=10)
          except subprocess.TimeoutExpired:os.killpg(server.pid,signal.SIGKILL)
      config.write_text(original,encoding="utf-8")
      REPORT["adapter_restored"]=config.read_text(encoding="utf-8")==original

try:
 with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    REPORT["browser"]=browser.version
    if MODE=="prototypes":prototype(browser)
    elif MODE=="fixture":run_fixture(browser)
    else:raise ValueError("Unknown mode")
    browser.close()
except Exception as e:REPORT["status"]="BLOCKED";REPORT["error"]=str(e)
finally:save()
if REPORT["status"]!="PASS":sys.exit(1)
