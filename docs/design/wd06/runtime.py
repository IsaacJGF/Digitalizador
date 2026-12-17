"""WD-06: extend WD-05 observations without changing business oracles."""
import pathlib
import review_lab
review_lab.install()

WD06_ROOT = pathlib.Path(__file__).resolve().parent
WD06_WD05 = WD06_ROOT.parent / "wd05" / "runtime.py"
WD06_BROWSER = WD06_ROOT.parent / "validacao" / "browser.py"
WD06_TYPE = WD06_ROOT.parent / "wd03" / "runtime.py"
WD06_READ = pathlib.Path.read_text
WD06_ROUTES = (
    ("/", "Digitalizar"), ("/questoes", "Questões salvas"),
    ("/revisao-interna", "Revisão interna"), ("/catalogos", "Catálogos"),
    ("/analise-provas", "Análise de Provas"), ("/documento", "Criar documento"),
)

WD06_NAV_JS = r"""() => {
  const visible=e=>e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden';
  const hdr=document.querySelector('body header');
  const drawer=document.querySelector('[data-wd06-drawer]');
  const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
  const c=canvas.getContext('2d',{willReadFrequently:true});
  const lum=p=>p.slice(0,3).map(v=>v/255).reduce((s,v,i)=>s+(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)*[.2126,.7152,.0722][i],0);
  const ratio=(x,y)=>(Math.max(lum(x),lum(y))+.05)/(Math.min(lum(x),lum(y))+.05);
  const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,bottom:r.bottom}};
  const describe=e=>{
    const s=getComputedStyle(e), chain=[];for(let p=e;p;p=p.parentElement)chain.unshift(p);
    c.clearRect(0,0,1,1);
    for(const p of chain){c.fillStyle=getComputedStyle(p).backgroundColor;c.fillRect(0,0,1,1)}
    const bg=[...c.getImageData(0,0,1,1).data];c.fillStyle=s.color;c.fillRect(0,0,1,1);
    const fg=[...c.getImageData(0,0,1,1).data];
    const supported=bg[3]===255&&fg[3]===255&&chain.every(p=>getComputedStyle(p).opacity==='1'&&getComputedStyle(p).backgroundImage==='none');
    return {text:(e.textContent||'').trim(),label:e.getAttribute('aria-label'),href:e.getAttribute('href'),current:e.getAttribute('aria-current'),
      expanded:e.getAttribute('aria-expanded'),box:box(e),scrollWidth:e.scrollWidth,clientWidth:e.clientWidth,foreground:s.color,background:s.backgroundColor,
      ratio:supported?ratio(fg,bg):null,focus:e.matches(':focus-visible'),shadow:s.boxShadow,outline:s.outlineStyle,outlineWidth:s.outlineWidth,
      icons:[...e.querySelectorAll('svg.lucide')].filter(visible).map(i=>({name:i.getAttribute('class'),box:box(i),hidden:i.getAttribute('aria-hidden'),stroke:getComputedStyle(i).strokeWidth}))};
  };
  const scoped=root=>root?[...root.querySelectorAll('a,button')].filter(visible).map(describe):[];
  return {viewport:innerWidth,header:hdr?{box:box(hdr),clientWidth:hdr.clientWidth,scrollWidth:hdr.scrollWidth,controls:scoped(hdr),
      navs:[...hdr.querySelectorAll('nav')].filter(visible).map(e=>({label:e.getAttribute('aria-label'),clientWidth:e.clientWidth,scrollWidth:e.scrollWidth,links:scoped(e)}))}:null,
    drawer:drawer?{box:box(drawer),clientWidth:drawer.clientWidth,scrollWidth:drawer.scrollWidth,controls:scoped(drawer)}:null,
    focused:document.activeElement?describe(document.activeElement):null};
}"""

def wd06_observe(page):
    return page.evaluate(WD06_NAV_JS)

def wd06_review_loaded(page):
    for name in ("Pendentes (3)","Conferidas (1)","Todas (4)"):
        expect(page.get_by_role("button",name=name,exact=True)).to_be_visible(timeout=12000)
    expect(page.get_by_text("Questão 1 de 3",exact=True)).to_be_visible(timeout=12000)
    expect(page.get_by_role("button",name="Editar questão",exact=True)).to_be_enabled(timeout=12000)

def wd06_nav_lab(browser, make_context, prepare, fixture):
    REPORT["wd06_navigation_lab"] = []
    REPORT["boundary"]=[]
    if VARIANT=="wd01":
        for theme in THEMES:
            for width in (1279,1280):
                result={"theme":theme,"width":width,"pass":False}
                REPORT["boundary"].append(result)
                try:
                    with make_context(width,900,theme) as ctx:
                        page=ctx.new_page()
                        prepare(page,"/")
                        page.wait_for_function("(theme)=>document.documentElement.classList.contains('dark') === (theme==='dark')",arg=theme)
                        page.evaluate("()=>document.fonts.ready")
                        header=wd06_observe(page)["header"]
                        result["header"]=header
                        result["capture"]=capture(page,f"02-evidencias-visuais/limite/{theme}-{width}.png")
                        result["pass"]=bool(len(header["navs"])==int(width>=1280) and
                          header["scrollWidth"]<=header["clientWidth"]+1 and all(
                          c["box"]["right"]<=width and c["scrollWidth"]<=c["clientWidth"]+1 for c in header["controls"]))
                except Exception as exc:result["error"]=str(exc)
    for theme in THEMES:
      for w,h in SIZES:
        fixture.reset("WD06-navigation")
        row={"theme":theme,"width":w,"height":h,"checks":{},"errors":[],"screenshots":[]}
        checks=row["checks"]
        try:
          with make_context(w,h,theme) as ctx:
            page=ctx.new_page()
            page.set_default_timeout(10000)
            page.on("pageerror",lambda e:row["errors"].append(str(e)))
            row["console"]=[]
            page.on("console",lambda m:row["console"].append({"type":m.type,"text":m.text[:3000]}) if m.type in ("warning","error") else None)
            prepare(page,"/")
            page.wait_for_function("(theme)=>document.documentElement.classList.contains('dark') === (theme==='dark')",arg=theme)
            page.evaluate("()=>document.fonts.ready")
            prefix=f"02-evidencias-visuais/navegacao/{theme}__{w}x{h}"
            row["closed"]=wd06_observe(page)
            row["screenshots"].append(capture(page,prefix+"__fechado.png"))
            trigger=page.get_by_role("button",name="Abrir menu de navegação",include_hidden=True)
            if not trigger.count():
                row["drawer_available"]=False
                row["status"]="BASELINE_NO_DRAWER" if VARIANT=="baseline" else "FAIL"
                continue
            row["drawer_available"]=True
            header=row["closed"]["header"]
            checks["header_reflow"]=header["scrollWidth"]<=header["clientWidth"]+1 and all(n["scrollWidth"]<=n["clientWidth"]+1 for n in header["navs"])
            checks["responsive_navigation"]=len(header["navs"])==(1 if w>=1280 else 0)
            checks["header_targets"]=all(x["box"]["h"]>=40 and x["box"]["w"]>=24 for x in header["controls"] if x["label"]!="Digitalizador de Questões")
            checks["header_icon_geometry"]=all(abs(i["box"]["w"]-i["box"]["h"])<=.5 and i["box"]["w"]>=15.5 for c in header["controls"] for i in c["icons"])
            checks["header_contrast"]=all(c["ratio"] is not None and c["ratio"]>=(4.5 if c["text"] else 3) for c in header["controls"])
            page.keyboard.press("Tab")
            skip=page.get_by_role("link",name="Pular para o conteúdo principal")
            checks["skip_keyboard"]=skip.evaluate("e=>document.activeElement===e")
            row["skip_focus"]=skip.evaluate("""e=>{
              const r=e.getBoundingClientRect(),s=getComputedStyle(e);
              return {width:r.width,height:r.height,client:e.clientWidth,scroll:e.scrollWidth,
                visible:e.matches(':focus-visible')&&s.clip==='auto'&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight
                  &&r.height>=24&&e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1&&document.elementFromPoint(r.x+8,r.y+8)===e};
            }""")
            row["skip_capture"]=capture(page,prefix+"__salto.png")
            page.keyboard.press("Enter")
            checks["skip_destination"]=page.locator("main#conteudo-principal").evaluate("e=>document.activeElement===e")
            page.goto(page.url.split("#")[0],wait_until="domcontentloaded")
            page.reload(wait_until="domcontentloaded")
            expect(page.get_by_role("heading",name=ROUTES["/"],exact=True)).to_be_visible()
            page.keyboard.press("Tab")
            page.keyboard.press("Tab")
            checks["trigger_keyboard"]=trigger.evaluate("e=>document.activeElement===e&&e.matches(':focus-visible')")
            row["trigger_focus"]=wd06_observe(page)["focused"]
            checks["focus_indicator"]=bool(row["trigger_focus"]["focus"] and (row["trigger_focus"]["shadow"]!="none" or row["trigger_focus"]["outline"]!="none"))
            page.keyboard.press("Enter")
            dialog=page.get_by_role("dialog",name="Navegação")
            expect(dialog).to_be_visible()
            lateral=dialog.get_by_role("navigation",name="Navegação lateral")
            row["opened"]=wd06_observe(page)
            row["screenshots"].append(capture(page,prefix+"__aberto.png"))
            checks["expanded"]=trigger.evaluate("e=>e.getAttribute('aria-expanded')==='true'")
            controls=row["opened"]["drawer"]["controls"]
            links=[c for c in controls if c["href"]]
            checks["six_routes"]=len(links)==6 and {c["href"] for c in links}=={r for r,_ in WD06_ROUTES}
            checks["drawer_reflow"]=row["opened"]["drawer"]["scrollWidth"]<=row["opened"]["drawer"]["clientWidth"]+1 and row["opened"]["drawer"]["box"]["w"]<=w
            checks["drawer_targets"]=all(c["box"]["h"]>=43.5 and c["box"]["w"]>=43.5 for c in controls)
            checks["drawer_icons"]=all(abs(i["box"]["w"]-i["box"]["h"])<=.5 and i["box"]["w"]>=15.5 and i["hidden"]=="true" for c in controls for i in c["icons"])
            checks["drawer_contrast"]=all(c["ratio"] is not None and c["ratio"]>=(4.5 if c["text"] else 3) for c in controls)
            checks["active_initial"]=lateral.locator('[aria-current="page"]').count()==1 and lateral.get_by_role("link",name="Digitalizar",exact=True).get_attribute("aria-current")=="page"
            checks["modal_semantics"]=dialog.get_attribute("role")=="dialog" and bool(dialog.get_attribute("aria-labelledby")) and bool(dialog.get_attribute("aria-describedby"))
            focused=[]
            for key in ["Tab"]*8+["Shift+Tab"]*8:
                page.keyboard.press(key)
                focused.append(dialog.evaluate("e=>e.contains(document.activeElement)"))
            checks["focus_trapped"]=all(focused)
            row["drawer_focus"]=wd06_observe(page)["focused"]
            row["screenshots"].append(capture(page,prefix+"__foco.png"))
            row["modal_audit"]=dialog.evaluate("""d=>{
                const h=document.querySelector('[data-wd06-header]'),trigger=h.querySelector('button[aria-expanded]');
                const ids=['aria-labelledby','aria-describedby'].map(k=>d.getAttribute(k));
                return {names:ids.every(id=>id&&document.getElementById(id)&&d.contains(document.getElementById(id))),
                  controls:trigger.getAttribute('aria-controls')===d.id,blocked:!!h.closest('[aria-hidden=true]'),
                  focused:d.contains(document.activeElement)&&!document.activeElement.closest('[aria-hidden=true]')};
            }""")
            row["axe_open"]=axe_page(page)
            checks["axe_drawer"]=not row["axe_open"]["violations"]
            page.keyboard.press("Escape")
            expect(dialog).to_have_count(0)
            checks["escape_restore"]=trigger.evaluate("e=>document.activeElement===e&&e.getAttribute('aria-expanded')==='false'")
            trigger.click()
            expect(dialog).to_be_visible()
            dialog.get_by_role("button",name="Fechar menu de navegação").click()
            expect(dialog).to_have_count(0)
            checks["close_button"]=True
            trigger.click()
            expect(dialog).to_be_visible()
            page.locator("[data-wd06-overlay]").click(position={"x":w-2,"y":h//2})
            expect(dialog).to_have_count(0)
            checks["outside_close"]=True
            row["navigation"]=[]
            for route,label in WD06_ROUTES[1:]+WD06_ROUTES[:1]:
                trigger.click()
                lateral.get_by_role("link",name=label,exact=True).click()
                expect(page.get_by_role("heading",name=ROUTES[route],exact=True)).to_be_visible(timeout=12000)
                expect(dialog).to_have_count(0)
                if route=="/revisao-interna":
                    wd06_review_loaded(page)
                    row["review_loaded"]=True
                trigger.click()
                active=lateral.locator('[aria-current="page"]')
                match=active.count()==1 and active.get_attribute("href")==route
                path=page.evaluate("()=>location.pathname")
                row["navigation"].append({"route":route,"observed":path,"active":match})
                page.keyboard.press("Escape")
            checks["navigation_all_routes"]=len(row["navigation"])==6 and all(x["active"] and x["observed"]==x["route"] for x in row["navigation"])
            prepare(page,"/revisar")
            trigger.click()
            checks["draft_parent"]=lateral.get_by_role("link",name="Digitalizar",exact=True).get_attribute("aria-current")=="location"
            page.keyboard.press("Escape")
            if w>=1280:
                nav=page.get_by_role("navigation",name="Navegação principal")
                checks["desktop_review_direct"]=nav.get_by_role("link",name="Revisão interna",exact=True).count()==1
                nav.get_by_role("link",name="Revisão interna",exact=True).click()
                expect(page.get_by_role("heading",name=ROUTES["/revisao-interna"],exact=True)).to_be_visible(timeout=12000)
                wd06_review_loaded(page)
                checks["desktop_review_route"]=page.evaluate("()=>location.pathname")=="/revisao-interna"
            row["console_errors"]=[m for m in row["console"] if m["type"]=="error"]
            checks["no_react_diagnostics"]=not row["errors"] and not any(
                any(t in m["text"].lower() for t in ("hydration","uncontrolled","controlled to","react does not recognize","validatedomnesting","missing description"))
                for m in row["console"])
            row["status"]="PASS" if all(checks.values()) else "FAIL"
        except Exception as e:
          row["errors"].append(str(e));row["status"]="FAIL"
        finally:
          REPORT["wd06_navigation_lab"].append(row);save()

def wd06_read(path,*args,**kwargs):
    source=WD06_READ(path,*args,**kwargs)
    def replace(old,new):
        nonlocal source
        if source.count(old)!=1:raise RuntimeError("WD06 anchor changed: "+old[:120])
        source=source.replace(old,new)
    if path.resolve()==WD06_BROWSER:
        replace('      fixture=Fixture()', '      fixture=Fixture()\n      REPORT["wd06_contracts"]=review_lab.contracts(fixture)')
        replace('            check(page,"F087",',
                '                wd06_review_loaded(page)\n            check(page,"F087",')
        replace('              row["metrics"]=measure(page)\n              row["actualTheme"]',
                '              row["metrics"]=measure(page)\n              row["wd06_navigation"]=wd06_observe(page)\n              row["actualTheme"]')
        replace('                page.get_by_role("link",name="Revisão interna",exact=True).click()',
                '                page.locator("main").get_by_role("link",name="Revisão interna",exact=True).click()')
        replace('        REPORT["planned_functional_minimum"]=71',
                '        wd06_nav_lab(browser,make_context,prepare,fixture)\n        REPORT["planned_functional_minimum"]=71')
    if path.resolve()==WD06_TYPE:
        replace("return {tag:el.tagName.toLowerCase(),className:", "return {navigation:!!el.closest('[data-wd06-header], [data-wd06-drawer]')||!!el.closest('header')&&!el.closest('main'),tag:el.tagName.toLowerCase(),className:")
        replace("return {name:Array.from(el.classList)", "return {navigation:!!el.closest('[data-wd06-header], [data-wd06-drawer]')||!!el.closest('header')&&!el.closest('main'),name:Array.from(el.classList)")
        replace("({tag:e.tag,text:e.text,className:", "({navigation:e.navigation,tag:e.tag,text:e.text,className:")
    return source

try:
    pathlib.Path.read_text=wd06_read
    __file__=str(WD06_WD05)
    wd05_source=WD06_READ(WD06_WD05,encoding="utf-8")
    scroll_anchor="scroll.push({tag:e.tagName,id:e.id,top:"
    if wd05_source.count(scroll_anchor)!=1:raise RuntimeError("F127 scroll anchor changed")
    wd05_source=wd05_source.replace(scroll_anchor,"scroll.push({tag:e.tagName,id:e.id,role:e.getAttribute('role'),index:Array.from(e.parentElement?.children||[]).indexOf(e),top:")
    exec(compile(wd05_source,str(WD06_WD05),"exec"),globals())
finally:
    pathlib.Path.read_text=WD06_READ
