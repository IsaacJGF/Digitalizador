"""WD-07: observe the prepared pages, leaving previous suites on disk unchanged."""
import pathlib
import sys

WD07 = pathlib.Path(__file__).resolve().parent
WD06 = WD07.parent / "wd06"
sys.path.insert(0, str(WD06))

# Share the WD06 canvas color composition and real boxes.
PAGE_JS = r"""
  const title=document.querySelector('main h1[data-wd-type="page-title"]');
  const root=title.closest('.wd-page-frame');
  const head=[...root.children].find(x=>x.contains(title));
  const actions=[...head.querySelectorAll('button,a')].filter(visible);
  const group=head.querySelector('[data-page-actions]');
  const description=head.querySelector('p');
  const nodes=[title,...(description?[description]:[]),...actions];
  const clip=e=>e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+1;
  const h=box(head);
  const overlaps=nodes.some((e,i)=>nodes.slice(i+1).some(other=>{
    const a=box(e),b=box(other);
    return Math.min(a.right,b.right)-Math.max(a.x,b.x)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)>1;
  }));
  return {width:innerWidth,box:h,heading:describe(title),description:description&&describe(description),
    actions:actions.map(e=>({...describe(e),kind:e.tagName,disabled:e.matches(':disabled'),busy:e.getAttribute('aria-busy')})),
    unique:document.querySelectorAll('main h1').length===1,
    semantic:head.matches('header[data-page-header]') && document.querySelectorAll('main [data-page-header]').length===1,
    group:group&&group.getAttribute('role')==='group'&&group.getAttribute('aria-label'),
    grouped:actions.every(e=>group?.contains(e)||e.textContent.trim()==='Voltar'),
    inside:h.x>=0&&h.right<=innerWidth+1&&nodes.every(e=>box(e).x>=h.x-1&&box(e).right<=h.right+1),
    unclipped:![head,...nodes].some(clip),separate:!overlaps,
    dock:document.querySelector('[data-review-save-dock]')?.textContent.trim()||null};
}
"""

def wd07_page(page, route, theme, w, h):
    if route=="/revisar":
        page.wait_for_function("""()=>[...document.querySelectorAll('main button')].some(e=>
          e.textContent.trim().startsWith('Salvar')&&e.style.display==='none')""",timeout=4000)
    js=WD06_NAV_JS.split("  const scoped=")[0]+PAGE_JS
    result=page.evaluate(js)
    result["tab"]=[]
    enabled=[a for a in result["actions"] if not a["disabled"]]
    if enabled:
        page.locator("main#conteudo-principal").focus()
        for index,action in enumerate(enabled):
            page.keyboard.press("Tab")
            focus=wd06_observe(page)["focused"]
            result["tab"].append({"expected":action["text"],"actual":focus,
                "pass":focus["text"]==action["text"] and focus["focus"] and
                (focus["shadow"]!="none" or focus["outline"]!="none")})
            if index==0 and w in (390,1440):
                result["focus_capture"]=capture(page,f"02-evidencias-visuais/cabecalhos/{route[1:]}-{theme}-{w}-foco.png")
    if w==390:
        result["limits"]=[]
        for size in (320,639,640):
            page.set_viewport_size({"width":size,"height":h})
            page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
            result["limits"].append(page.evaluate(js))
    return result

# The WD04 selector encoded Tailwind classes. Recognize the shared header
# inside the same frame, keeping the title, separation and grid oracles intact.
def extend07(source, old, new):
    if source.count(old)!=1:
        raise RuntimeError("WD07 expected exactly one anchor: "+old)
    return source.replace(old,new)

source07=(WD06/"runtime.py").read_text(encoding="utf-8")
source07=extend07(source07,"    if path.resolve()==WD06_BROWSER:",'''    if path.resolve()==WD06_ROOT.parent/"wd04"/"runtime.py":
        replace("header=[...all(frame,spec.header[1])", "header=[...frame.querySelectorAll(':scope > header[data-page-header]'),...all(frame,spec.header[1])")
    if path.resolve()==WD06_BROWSER:
        marker='              row["status"]="PASS" if row["actualTheme"]==theme and not row["errors"] else "FAIL"'
        replace(marker, marker+'\\n              row["wd07"]=wd07_page(page,route,theme,w,h)')''')
__file__=str(WD06/"runtime.py")
exec(compile(source07,__file__,"exec"),globals())
