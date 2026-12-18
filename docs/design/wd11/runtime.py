"""Observe a disposable review draft after all WD-10 measurements."""
from pathlib import Path

def observe_editor(page,route,theme,w,h):
    if route!="/revisar":return []
    rows=[]
    add=page.get_by_role("button",name="Adicionar item",exact=True)
    panel=add.locator("../..")
    for width in ([390,320,639,640] if w==390 else [w]):
        page.set_viewport_size({"width":width,"height":h})
        panel.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        row=panel.evaluate("""e=>{
          const rect=x=>x.getBoundingClientRect();
          const fits=x=>rect(x).left>=-1&&rect(x).right<=innerWidth+1&&x.scrollWidth<=x.clientWidth+1;
          const tools=[...e.parentElement.querySelectorAll('button')].filter(x=>x.textContent.trim()==='Adicionar imagem');
          const buttons=[...e.querySelectorAll('button'),tools[0]].filter(Boolean);
          return {width:innerWidth,group:e.getAttribute('aria-label'),fits:[e,...buttons].every(fits),
            labels:buttons.map(x=>x.textContent.trim()),heights:buttons.map(x=>rect(x).height),
            tools:tools[0]?.parentElement.getAttribute('aria-label')};
        }""")
        rel=f"02-evidencias-visuais/revisao/{theme}-{width}x{h}"
        row["capture"]=capture(page,rel+".png")
        rows.append(row)
    page.set_viewport_size({"width":w,"height":h})
    # The browser fixture is discarded at the end of this case. Do not save.
    add.click()
    choices=panel.locator(":scope > div:first-child button")
    choices.first.wait_for()
    panel.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
    def states():
        return choices.evaluate_all("els=>els.map(e=>e.getAttribute('aria-pressed'))")
    seq=dict(after_add=states(),labels=choices.all_text_contents(),
             capture=capture(page,f"02-evidencias-visuais/revisao/{theme}-{w}-itens.png"))
    choices.first.focus()
    page.keyboard.press("Enter")
    page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
    seq["after_enter"]=states()
    seq["focused"]=choices.first.evaluate("e=>document.activeElement===e")
    rows[0]["sequence"]=seq
    return rows

prior11=Path(__file__).resolve().parent.parent/"wd10"/"runtime.py"
source11=prior11.read_text(encoding="utf-8")
target11='row["wd10"]=observe_origins(page,route,theme,w,h)'
if source11.count(target11)!=1:raise RuntimeError("Missing WD-10 observation")
source11=source11.replace(target11,target11+'; row["wd11"]=observe_editor(page,route,theme,w,h)')
__file__=str(prior11)
exec(compile(source11,__file__,"exec"),globals())
