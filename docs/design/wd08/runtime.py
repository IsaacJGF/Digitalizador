"""Measure bottom actions after the shared WD-07 observations."""
from pathlib import Path

DOCK_JS = r"""
  const save=document.querySelector('[data-review-save-dock]');
  const create=[...document.querySelectorAll('main button')].find(e=>e.textContent.trim()==='Criar documento');
  const dock=save?save.parentElement.parentElement:create.parentElement;
  const actions=[...dock.querySelectorAll('button')].filter(visible);
  const labels=[...dock.querySelectorAll('span,p')].filter(e=>visible(e)&&e.textContent.trim());
  const rect=box(dock);
  const nodes=[...actions,...labels];
  const inside=e=>{const b=box(e);return b.x>=rect.x-1&&b.right<=rect.right+1&&b.y>=rect.y-1&&b.bottom<=rect.bottom+1&&e.scrollWidth<=e.clientWidth+1};
  return {width:innerWidth,rect,position:getComputedStyle(dock).position,
    group:dock.getAttribute('role'),label:dock.getAttribute('aria-label'),
    actions:actions.map(e=>({...describe(e),disabled:e.disabled})),labels:labels.map(describe),
    footer:box(document.querySelector('#conteudo-principal + footer')),
    fits:rect.x>=0&&rect.right<=innerWidth+1&&rect.y>=0&&rect.bottom<=innerHeight+1&&nodes.every(inside),
    separate:nodes.every((e,i)=>nodes.slice(i+1).every(other=>{
      const a=box(e),b=box(other);
      return Math.min(a.right,b.right)-Math.max(a.x,b.x)<=1||Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)<=1
    }))};
}
"""

def dock_observe(page,route,theme,w,h):
    if route not in ("/questoes","/revisar"):
        return []
    js=WD06_NAV_JS.split("  const scoped=")[0]+DOCK_JS
    rows=[]
    for width in ([390,320,767,768] if w==390 else [w]):
        page.set_viewport_size({"width":width,"height":h})
        page.evaluate("()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        item=page.evaluate(js)
        rel=f"02-evidencias-visuais/barras/{route[1:]}-{theme}-{width}x{h}"
        item["capture"]=capture(page,rel+".png")
        buttons=page.locator('[data-review-save-dock]') if route=="/revisar" else page.get_by_role("button",name="Criar documento",exact=True)
        buttons.first.focus()
        item["order"]=[]
        for idx in range(len(item["actions"])):
            if idx:page.keyboard.press("Tab")
            item["order"].append(page.evaluate("()=>document.activeElement.textContent.trim()"))
        item["focused"]=capture(page,rel+"-foco.png")
        rows.append(item)
    return rows

previous=Path(__file__).resolve().parent.parent/"wd07"/"runtime.py"
source=previous.read_text(encoding="utf-8")
marker='row["wd07"]=wd07_page(page,route,theme,w,h)'
if source.count(marker)!=1:
    raise RuntimeError("Missing WD-07 observation")
source=source.replace(marker,marker+'; row["wd08"]=dock_observe(page,route,theme,w,h)')
__file__=str(previous)
exec(compile(source,__file__,"exec"),globals())
