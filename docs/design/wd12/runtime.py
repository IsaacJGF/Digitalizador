"""Measure cards before WD-09 applies its live filter."""
from pathlib import Path

def observe_bank(page,route,theme,w,h):
    if route!="/questoes":return []
    cards=page.locator("main div.group.relative").filter(has=page.get_by_role("button",name="Detalhes",exact=True))
    page.get_by_role("button",name="Selecionar grupo",exact=True).first.wait_for()
    rows=[]
    for width in ([390,320,639,640] if w==390 else [w]):
        page.set_viewport_size({"width":width,"height":h})
        cards.first.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        details=cards.evaluate_all("""els=>els.map(e=>{
          const r=e.getBoundingClientRect();
          const buttons=[...e.querySelectorAll('button[title]')].filter(b=>['Editar questão','Duplicar','Excluir'].includes(b.title));
          const checkbox=e.querySelector('[role=checkbox]');
          const visible=b=>{for(let n=b;n&&n!==e;n=n.parentElement)if(getComputedStyle(n).opacity==='0')return false;return true};
          return {source:e.querySelector('p').innerText,statement:e.querySelector('p.line-clamp-3').textContent,
            chips:[...e.querySelectorAll('[data-wd-meta-badge]')].map(c=>c.innerText),
            checked:checkbox.getAttribute('aria-checked'),group:e.getAttribute('aria-label'),
            fits:e.scrollWidth<=e.clientWidth+1&&r.left>=-1&&r.right<=innerWidth+1,
            actions:buttons.map(b=>({name:b.title,aria:b.getAttribute('aria-label'),visible:visible(b),
              size:Math.min(b.offsetWidth,b.offsetHeight)}))};
        })""")
        rel=f"02-evidencias-visuais/banco/{theme}-{width}x{h}"
        item=dict(width=width,cards=details,capture=capture(page,rel+".png"))
        edit=cards.first.locator('button[title="Editar questão"]')
        edit.focus()
        page.keyboard.press("Tab")
        item["focus"]=cards.first.locator('button[title="Duplicar"]').evaluate("e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle!=='none'")
        item["focused"]=capture(page,rel+"-foco.png")
        page.evaluate("()=>document.activeElement?.blur()")
        rows.append(item)
    page.set_viewport_size({"width":w,"height":h})
    return rows

wd11=Path(__file__).resolve().parent.parent/"wd11"/"runtime.py"
exec(compile(wd11.read_text().split("prior11=Path")[0],str(wd11),"exec"),globals())
wd10=wd11.parent.parent/"wd10"/"runtime.py"
__file__=str(wd10)
exec(compile(wd10.read_text().split("exec(compile(code,")[0],str(wd10),"exec"),globals())
if code.count(needle)!=1:raise RuntimeError("Missing search observation")
code=code.replace(needle,'row["wd12"]=observe_bank(page,route,theme,w,h); '+needle+'; row["wd11"]=observe_editor(page,route,theme,w,h)')
code=code.replace('button[aria-label^="Selecionar todas as 1 questões"]','button[aria-label="Selecionar todas as 1 questões dos filtros avançados"],button[aria-label="Selecionar 1 questão dos filtros avançados"]')
# F030 still requires an enabled button, a click and the checked result.
import os
read12=Path.read_text
browser12=wd11.parent.parent/"validacao"/"browser.py"
def read_bank(path,*args,**kwargs):
    data=read12(path,*args,**kwargs)
    if path.resolve()==browser12.resolve():
        old='name=re.compile("Selecionar todas as 1 questões")'
        if data.count(old)!=1:raise RuntimeError("Unexpected F030 locator")
        title="Selecionar todas as 1 questões" if os.environ["WD_VARIANT"]=="baseline" else "Selecionar 1 questão"
        data=data.replace(old,'name="'+title+' dos filtros avançados",exact=True')
    return data
try:
    Path.read_text=read_bank
    exec(compile(code,__file__,"exec"),globals())
finally:
    Path.read_text=read12
