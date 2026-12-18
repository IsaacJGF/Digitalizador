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
        page.evaluate("()=>document.activeElement?.blur()")
        page.evaluate("()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        item=page.evaluate(js)
        rel=f"02-evidencias-visuais/barras/{route[1:]}-{theme}-{width}x{h}"
        item["capture"]=capture(page,rel+".png")
        buttons=page.locator('[data-review-save-dock]') if route=="/revisar" else page.get_by_role("button",name="Criar documento",exact=True)
        buttons.first.focus()
        page.keyboard.press("Shift+Tab")
        item["order"]=[]
        item["focus_steps"]=[]
        for idx in range(len(item["actions"])):
            page.keyboard.press("Tab")
            step=page.evaluate(js)["actions"][idx]
            item["focus_steps"].append(dict(visible=step["focus"],capture=capture(page,rel+f"-tab-{idx}.png")))
            item["order"].append(page.evaluate("()=>document.activeElement.textContent.trim()"))
        item["focused"]=capture(page,rel+"-foco.png")
        rows.append(item)
    return rows


SEARCH_JS=r"""() => {
 const field=document.querySelector('input[aria-label="Pesquisar questões"]');
 const root=field.parentElement.parentElement.parentElement;
 const box=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.right,b.bottom,b.height]};
 const controls=[field,...root.querySelectorAll('button')];
 const bounds=box(root);
 const live=root.querySelector('[aria-live]');
 return {width:innerWidth,role:root.getAttribute('role'),name:root.getAttribute('aria-label'),
   placeholder:field.placeholder,description:live.textContent.trim(),bounds,
   controls:controls.map(e=>({name:e.getAttribute('aria-label')||e.textContent.trim(),disabled:e.disabled,box:box(e)})),
   fits:bounds[0]>=0&&bounds[2]<=innerWidth+1&&root.scrollWidth<=root.clientWidth+1&&
     controls.every(e=>box(e)[0]>=bounds[0]&&box(e)[2]<=bounds[2]+1),
   chips:live.scrollWidth<=live.clientWidth+1&&[...live.querySelectorAll('[title]')].every(e=>e.scrollWidth<=e.clientWidth+1)};
}"""

def observe_search(page,route,theme,w,h):
    if route!="/questoes":return []
    rows=[]
    for width,height in ([(390,844),(320,844),(639,844),(640,844),(768,390)] if w==390 else [(w,h)]):
        page.set_viewport_size({"width":width,"height":height})
        page.evaluate("()=>window.scrollTo({top:0,behavior:'instant'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        rel=f"02-evidencias-visuais/pesquisa/{theme}-{width}x{height}"
        item=page.evaluate(SEARCH_JS)
        item["height"]=height
        item["capture"]=capture(page,rel+".png")
        field=page.locator('input[aria-label="Pesquisar questões"]')
        field.focus()
        page.keyboard.press("Tab")
        item["tab"]=page.evaluate("()=>document.activeElement.textContent.trim()")
        page.keyboard.press("Shift+Tab")
        item["back"]=field.evaluate("e=>e.matches(':focus-visible')")
        rows.append(item)
    if w in (390,1440):
        page.set_viewport_size({"width":w,"height":h})
        page.get_by_role("button",name="Filtro avançado",exact=True).click()
        dialog=page.get_by_role("dialog")
        dialog.wait_for(state="visible")
        page.locator("#filtro-area").wait_for(state="visible")
        rows[0]["panel"]=capture(page,f"02-evidencias-visuais/pesquisa/{theme}-{w}x{h}-painel.png")
        for width,height in ([(320,844),(768,390),(390,844)] if w==390 else [(w,h)]):
            page.set_viewport_size({"width":width,"height":height})
            apply=page.get_by_role("button",name="Aplicar filtros",exact=True)
            apply.scroll_into_view_if_needed()
            rows[0].setdefault("dialog",[]).append(dict(width=width,height=height,
              fits=dialog.evaluate("e=>e.scrollWidth<=e.clientWidth+1"),
              reachable=apply.evaluate("e=>{const b=e.getBoundingClientRect();return b.x>=0&&b.right<=innerWidth+1&&b.y>=0&&b.bottom<=innerHeight+1}"),
              capture=capture(page,f"02-evidencias-visuais/pesquisa/{theme}-{width}x{height}-aplicar.png")))
        page.locator("#filtro-area").click()
        page.get_by_role("option",name="Óptica",exact=True).click()
        page.get_by_role("button",name="Aplicar filtros",exact=True).click()
        page.get_by_text("WD01 SINTÉTICA — Um raio incide no espelho.",exact=True).wait_for()
        page.locator('button[aria-label^="Selecionar todas as 1 questões"]').wait_for()
        for width in ([320,390] if w==390 else [w]):
            page.set_viewport_size({"width":width,"height":h})
            page.evaluate("()=>window.scrollTo({top:0,behavior:'instant'})")
            active=page.evaluate(SEARCH_JS)
            active["capture"]=capture(page,f"02-evidencias-visuais/pesquisa/{theme}-{width}x{h}-ativo.png")
            rows[0].setdefault("active",[]).append(active)
    return rows

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"wd06"))
import review_lab
original_adapt=review_lab.adapt

def adapt_with_group_counts(name,changes):
    if name=="scenarios_r04":
        wait='        expect(cards.get_by_role("button",name="Selecionar grupo",exact=True)).to_have_count(2)'
        changes=list(changes)
        for statement in ("first=set(cards.all_text_contents())","assert set(cards.all_text_contents())==first"):
            anchor="        "+statement
            changes.append((anchor,wait+"\n"+anchor))
    return original_adapt(name,changes)

review_lab.adapt=adapt_with_group_counts
previous=Path(__file__).resolve().parent.parent/"wd07"/"runtime.py"
source=previous.read_text(encoding="utf-8")
marker='row["wd07"]=wd07_page(page,route,theme,w,h)'
if source.count(marker)!=1:
    raise RuntimeError("Missing WD-07 observation")
source=source.replace(marker,marker+'; row["wd08"]=dock_observe(page,route,theme,w,h); row["wd09"]=observe_search(page,route,theme,w,h)')
__file__=str(previous)
exec(compile(source,__file__,"exec"),globals())
