"""Real shared components only, in a second independently isolated browser process.
No application route, external client, production adapter or fixture write is imported.
Generated entry/config are removed from disposable Git archives in finally.
"""
import json, os, pathlib, signal, socket, subprocess, time, urllib.request
from playwright.sync_api import sync_playwright, expect

HERE=pathlib.Path(__file__).resolve().parent
OUT=pathlib.Path(os.environ["WD_OUT"])
ARCHIVE=pathlib.Path(os.environ["WD_CHECKOUTS"])/os.environ["WD_VARIANT"]
CONTRACT=json.loads((HERE/"component-contract.json").read_text())
DIR=OUT/"03-testes"
DIR.mkdir(parents=True,exist_ok=True)
report={"sha":os.environ["GITHUB_SHA"],"variant":os.environ["WD_VARIANT"],"cases":[]}
def save():
    (DIR/"component-probe.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
def isolated():
    active=os.readlink("/proc/self/ns/net")
    parent=os.environ.get("WD_PARENT_NET","")
    interfaces=[n for _,n in socket.if_nameindex()]
    links=json.loads(subprocess.check_output(["ip","-j","link","show"],text=True))
    routes={family:json.loads(subprocess.check_output(["ip","-j",family,"route","show","table","all"],text=True)) for family in ("-4","-6")}
    return {"parent":parent,"active":active,"interfaces":interfaces,"links":links,"routes":routes,
        "pass":bool(parent and active!=parent and set(interfaces)=={"lo"} and len(links)==1 and "UP" in links[0].get("flags",[]) and all(r.get("dev")=="lo" for rows in routes.values() for r in rows))}
def inspect(el):
    return el.evaluate(r"""e=>{
      const s=getComputedStyle(e),r=e.getBoundingClientRect();
      const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      function rgba(color){ctx.clearRect(0,0,1,1);ctx.fillStyle='#000';ctx.fillStyle=color;ctx.fillRect(0,0,1,1);return Array.from(ctx.getImageData(0,0,1,1).data)}
      function over(f,b){const a=f[3]/255;return [0,1,2].map(i=>f[i]*a+b[i]*(1-a)).concat(255)}
      let bg=[255,255,255,255],chain=[];for(let x=e;x;x=x.parentElement)chain.unshift(x);
      for(const x of chain)bg=over(rgba(getComputedStyle(x).backgroundColor),bg);
      const fg=over(rgba(s.color),bg),lum=c=>[.2126,.7152,.0722].reduce((a,k,i)=>{let v=c[i]/255;return a+k*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)},0);
      const ratio=(Math.max(lum(fg),lum(bg))+.05)/(Math.min(lum(fg),lum(bg))+.05);
      const token=n=>rgba(getComputedStyle(document.documentElement).getPropertyValue(n).trim());
      const ringShadow=s.getPropertyValue('--tw-ring-shadow').trim();
      const ringMatch=ringShadow.match(/calc\(\s*([0-9.]+)px\s*\+\s*([0-9.]+)px\s*\)\s*(.+)$/);
      const ringColor=ringMatch?rgba(ringMatch[3]):null;
      const ringOffsetColor=rgba(s.getPropertyValue('--tw-ring-offset-color').trim());
      let parentBg=[255,255,255,255];for(const x of chain.slice(0,-1))parentBg=over(rgba(getComputedStyle(x).backgroundColor),parentBg);
      const contrast=(a,b)=>(Math.max(lum(a),lum(b))+.05)/(Math.min(lum(a),lum(b))+.05);
      const semantic=Object.fromEntries(['success','warning','info'].map(n=>[n,{ink:token('--'+n),surface:token('--'+n+'-surface')}]));

      return {width:r.width,height:r.height,foreground:fg,background:bg,ratio,rawColor:s.color,rawBackground:s.backgroundColor,
        border:rgba(s.borderTopColor),destructive:token('--destructive'),opacity:parseFloat(s.opacity),cursor:s.cursor,
        fontSize:parseFloat(s.fontSize),lineHeight:parseFloat(s.lineHeight),weight:s.fontWeight,shadow:s.boxShadow,
        ringOffset:s.getPropertyValue('--tw-ring-offset-width').trim(),ringShadow,
        ringWidth:ringMatch?Number(ringMatch[2]):null,ringColor,ringOffsetColor,ringToken:token('--ring'),offsetToken:token('--background'),
        ringContrast:ringColor?contrast(ringColor,parentBg):null,ringOffsetContrast:ringColor?contrast(ringColor,ringOffsetColor):null,
        semantic,active:e.matches(':active'),hovered:e.matches(':hover'),utilityShadow:s.getPropertyValue('--tw-shadow').trim(),
        focusVisible:e.matches(':focus-visible'),focused:document.activeElement===e,disabled:e.matches(':disabled')||e.getAttribute('aria-disabled')==='true',
        invalid:e.getAttribute('aria-invalid'),ariaBusy:e.getAttribute('aria-busy'),className:e.getAttribute('class')};
    }""")
def exercise(browser,w,h,theme):
    row={"width":w,"height":h,"theme":theme,"checks":{},"measurements":{},"console":[],"errors":[],"screenshots":[]}
    url="http://127.0.0.1:4175"
    def check(id,fn):
        try:row["checks"][id]={"pass":bool(fn())}
        except Exception as e:row["checks"][id]={"pass":False,"error":str(e)}
    with browser.new_context(viewport={"width":w,"height":h},reduced_motion="reduce") as ctx:
        ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith(url+"/") else r.abort())
        page=ctx.new_page()
        page.set_default_timeout(7000)
        page.on("console",lambda m:row["console"].append({"type":m.type,"text":m.text}) if m.type in ("warning","error") else None)
        page.on("pageerror",lambda e:row["errors"].append(str(e)))
        page.goto(url+"/wd05-probe.html?theme="+theme,wait_until="domcontentloaded")
        expect(page.get_by_test_id("card")).to_be_visible(timeout=20000)
        page.evaluate("()=>document.fonts.ready")
        def capture(label):
            path=f"02-evidencias-visuais/componentes/{theme}-{w}x{h}-{label}.png"
            p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(p),full_page=True,animations="disabled")
            row["screenshots"].append(path)
        def testid(n):return page.get_by_test_id(n)
        def record(n,state="default"):
            m=inspect(testid(n));row["measurements"][n+":"+state]=m;return m
        ids=["button-"+v for v in CONTRACT["buttonVariants"]]+["size-"+s for s in CONTRACT["buttonSizes"]]+["badge-"+v for v in CONTRACT["badgeVariants"]]+["card","meta-badge","input","textarea","select","invalid-input","invalid-textarea","invalid-select","disabled","disabled-input","disabled-select","disabled-check","disabled-radio","disabled-switch","busy","check","mixed","radio-a","radio-b","switch"]
        for n in ids:
            record(n)
        capture("default")
        for v in CONTRACT["buttonVariants"]:
            n="button-"+v
            def button_style(n=n,v=v):
                testid(n).hover();page.wait_for_timeout(220)
                a=row["measurements"][n+":default"];b=record(n,"hover")
                return a["ratio"]>=4.5 and b["ratio"]>=4.5 and abs(a["height"]-b["height"])<.1 and abs(a["width"]-b["width"])<.1 and (v not in ("default","destructive") or (a["background"]==b["background"] and a["shadow"]!=b["shadow"]))
            check("style:"+n,button_style)
        for v in CONTRACT["badgeVariants"]:
            n="badge-"+v
            def badge_style(n=n,v=v):
                testid(n).hover();page.wait_for_timeout(180)
                a=row["measurements"][n+":default"];b=record(n,"hover")
                return a["ratio"]>=4.5 and b["ratio"]>=4.5 and a["background"]==b["background"] and a["foreground"]==b["foreground"]
            check("style:"+n,badge_style)
        # Genuine traversal; no focus() injection. Assert reverse traversal too.
        focus_order=[]
        for n in ("button-default","input","textarea","select","check","radio-a","switch"):
            def focus(n=n):
                trail=[]
                for _ in range(40):
                    page.keyboard.press("Tab")
                    trail.append(page.evaluate("()=>document.activeElement?.getAttribute('data-testid')||document.activeElement?.tagName"))
                    if trail[-1]==n:break
                a=record(n,"focus")
                focus_order.append({"target":n,"trail":trail})
                return (a["focused"] and a["focusVisible"] and a["ringOffset"]=="2px" and a["ringWidth"]==2 and a["ringColor"]==a["ringToken"]
                        and a["ringOffsetColor"]==a["offsetToken"] and a["ringContrast"]>=3 and a["ringOffsetContrast"]>=3
                        and a["ringShadow"] not in ("","0 0 #0000") and a["shadow"]!=row["measurements"][n+":default"]["shadow"])
            check("focus:"+n,focus)
        row["keyboard_focus_trail"]=focus_order
        capture("focus")
        def reverse_focus():
            page.keyboard.press("Shift+Tab")
            a=record("radio-a","reverse-focus")
            page.keyboard.press("Tab")
            b=record("switch","forward-focus")
            return a["focused"] and a["focusVisible"] and b["focused"] and b["focusVisible"]
        check("interaction:reverse-focus",reverse_focus)
        for v in ("success","warning","info"):
            def semantic_badge(v=v):
                return all((lambda m: m["foreground"]==m["semantic"][v]["ink"]==m["border"] and m["background"]==m["semantic"][v]["surface"] and m["ratio"]>=4.5)(row["measurements"]["badge-"+v+":"+state]) for state in ("default","hover"))
            check("style:semantic-"+v,semantic_badge)
        for n in ("invalid-input","invalid-textarea","invalid-select"):
            check("invalid:"+n,lambda n=n:row["measurements"][n+":default"]["invalid"]=="true" and row["measurements"][n+":default"]["border"]==row["measurements"][n+":default"]["destructive"])
        for n in ("disabled","disabled-input","disabled-select","disabled-check","disabled-radio","disabled-switch"):
            check("disabled:"+n,lambda n=n:testid(n).is_disabled() and abs(row["measurements"][n+":default"]["opacity"]-.5)<.01)
        check("busy",lambda:row["measurements"]["busy:default"]["ariaBusy"]=="true" and row["measurements"]["busy:default"]["cursor"]=="wait")
        check("metadata",lambda:all(abs(row["measurements"]["meta-badge:default"][k]-v)<.1 for k,v in (("fontSize",11),("lineHeight",16))) and row["measurements"]["meta-badge:default"]["weight"]=="400")
        def activate():
            testid("button-default").focus();page.keyboard.press("Enter")
            expect(testid("clicks")).to_have_text("1")
            disabled=testid("disabled");disabled.scroll_into_view_if_needed();b=disabled.bounding_box()
            page.mouse.click(b["x"]+b["width"]/2,b["y"]+b["height"]/2)
            expect(testid("clicks")).to_have_text("1")
            return True
        check("interaction:button",activate)
        def fields():
            testid("input").fill("Física");testid("textarea").fill("Δv")
            expect(testid("input")).to_have_value("Física");expect(testid("textarea")).to_have_value("Δv")
            return True
        check("interaction:fields",fields)
        def select():
            testid("select").focus();page.keyboard.press("Space")
            expect(page.get_by_role("option",name="Bloqueada")).to_have_attribute("aria-disabled","true")
            page.get_by_role("option",name="Opção B").click()
            expect(testid("select-value")).to_have_text("b")
            testid("select").focus();page.keyboard.press("Space");page.keyboard.press("Escape")
            expect(testid("select")).to_have_attribute("aria-expanded","false")
            expect(testid("select-value")).to_have_text("b")
            return True
        check("interaction:select",select)
        def select_keyboard():
            # B selected by preceding existing oracle. Navigate to A entirely by keyboard.
            expect(testid("select")).to_be_focused()
            page.keyboard.press("Space")
            expect(page.get_by_role("option",name="Opção B")).to_be_focused()
            page.keyboard.press("ArrowUp")
            expect(page.get_by_role("option",name="Opção A")).to_be_focused()
            page.keyboard.press("Enter")
            expect(testid("select-value")).to_have_text("a")
            expect(testid("select")).to_be_focused()
            page.keyboard.press("Space");page.keyboard.press("Escape")
            expect(testid("select")).to_be_focused()
            expect(testid("select-value")).to_have_text("a")
            page.keyboard.press("Space");page.keyboard.press("ArrowDown");page.keyboard.press("Enter")
            expect(testid("select-value")).to_have_text("b")
            return True
        check("interaction:select-keyboard",select_keyboard)
        def catalog():
            trigger=testid("catalog").get_by_role("combobox")
            expect(trigger).to_have_text("Selecionar")
            trigger.click();page.get_by_role("option",name="Mecânica",exact=True).click()
            expect(testid("catalog-value")).to_have_text("Mecânica")
            expect(trigger).to_have_text("Mecânica")
            testid("catalog-reset").click();expect(testid("catalog-value")).to_have_text("")
            expect(trigger).to_have_text("Selecionar")
            testid("catalog-inactive").click();expect(trigger).to_contain_text("Inativo")
            testid("catalog-reset").click();expect(trigger).to_have_text("Selecionar")
            return True
        check("interaction:catalog",catalog)
        def checkbox():
            testid("check").focus();page.keyboard.press("Space");expect(testid("check")).to_have_attribute("aria-checked","true")
            page.keyboard.press("Space");expect(testid("check")).to_have_attribute("aria-checked","false")
            expect(testid("mixed")).to_have_attribute("aria-checked","mixed");return True
        check("interaction:checkbox",checkbox)
        def radio():
            testid("radio-a").focus();page.keyboard.press("ArrowDown")
            expect(testid("radio-b")).to_have_attribute("aria-checked","true")
            expect(testid("radio-a")).to_have_attribute("aria-checked","false");return True
        check("interaction:radio",radio)
        def switch():
            testid("switch").focus();page.keyboard.press("Space");expect(testid("switch")).to_have_attribute("aria-checked","true")
            page.keyboard.press("Space");expect(testid("switch")).to_have_attribute("aria-checked","false");return True
        check("interaction:switch",switch)
        capture("interacted")
        axe=pathlib.Path(os.environ["WD_BROWSER"])/"node_modules/axe-core/axe.min.js"
        page.add_script_tag(path=str(axe))
        row["axe"]=page.evaluate("""async()=>{const a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {violations:a.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))}}""")
        for n in ("button-default","button-destructive"):
            def pressed(n=n):
                testid(n).hover();page.wait_for_timeout(220)
                h=record(n,"hover-before-active")
                page.mouse.down()
                try:
                    a=record(n,"active")
                    return a["active"] and a["utilityShadow"] in ("0 0 #0000","0 0 transparent") and h["utilityShadow"]!=a["utilityShadow"] and all(abs(h[k]-a[k])<.1 for k in ("width","height")) and a["ratio"]>=4.5
                finally:
                    page.mouse.move(0,0);page.mouse.up()
            check("style:active-"+n,pressed)
        for n in ("check","radio-a","switch"):
            def hover_control(n=n):
                # The radio is B-selected after the existing interaction check;
                # compare the same current state before and after pointer hover.
                page.mouse.move(0,0);page.wait_for_timeout(220)
                a=record(n,"before-hover")
                testid(n).hover();page.wait_for_timeout(220)
                b=record(n,"hover")
                return b["hovered"] and b["utilityShadow"]!=a["utilityShadow"] and a["background"]==b["background"] and all(abs(a[k]-b[k])<.1 for k in ("width","height"))
            check("style:hover-"+n,hover_control)
        capture("extended-states")
        row["controlled_warnings"]=[x for x in row["console"] if "controlled" in x["text"].lower() and "uncontrolled" in x["text"].lower()]
        row["complete"]=len(row["measurements"])>=len(ids) and len(row["screenshots"])==4 and bool(row.get("axe"))
    return row
paths={ARCHIVE/"src/wd05-probe.tsx":(HERE/"probe.tsx.txt").read_text(),ARCHIVE/"wd05-probe.vite.mjs":(HERE/"probe.vite.mjs.txt").read_text(),ARCHIVE/"wd05-probe.html":'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>WD-05</title></head><body><div id="root"></div><script type="module" src="/src/wd05-probe.tsx"></script></body></html>'}
proc=None
created=[]
try:
    report["isolation"]=isolated()
    if not report["isolation"]["pass"]:raise RuntimeError("Isolation not proven")
    if any(p.exists() for p in paths):raise RuntimeError("Probe path collision")
    for p,content in paths.items():p.write_text(content,encoding="utf-8");created.append(p)
    with (DIR/"component-probe-vite.txt").open("w") as log:
        proc=subprocess.Popen(["node","node_modules/vite/bin/vite.js","--config","wd05-probe.vite.mjs","--host","127.0.0.1","--port","4175","--strictPort"],cwd=ARCHIVE,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        for _ in range(60):
            try:
                with urllib.request.urlopen("http://127.0.0.1:4175/wd05-probe.html",timeout=2):break
            except Exception:time.sleep(1)
        else:raise RuntimeError("Probe Vite did not start")
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            for theme in CONTRACT["themes"]:
                for w,h in CONTRACT["viewports"]:
                    try:report["cases"].append(exercise(browser,w,h,theme))
                    except Exception as e:report["cases"].append({"theme":theme,"width":w,"height":h,"complete":False,"error":str(e)})
                    save()
            browser.close()
except Exception as e:report["error"]=str(e)
finally:
    if proc and proc.poll() is None:
        os.killpg(proc.pid,signal.SIGTERM)
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL)
    for p in created:p.unlink()
    report["restored"]=not any(p.exists() for p in paths)
    report["complete"]=len(report["cases"])==4 and all(x.get("complete") for x in report["cases"]) and report["restored"] and report.get("isolation",{}).get("pass",False)
    save()
if not report["complete"]:raise SystemExit(1)
