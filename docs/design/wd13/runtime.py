"""Read-only workspace probes, restricted to the synthetic fixture."""
from pathlib import Path

def observe_workspace(page,route,theme,w,h):
    if route!="/revisao-interna":return []
    rows=[]
    panel=page.locator('aside[aria-label="Painel de revisão"]')
    last=panel.locator('[data-criterion] input').nth(7)
    last.wait_for()
    sizes=[(390,844),(320,844),(768,390),(959,844),(960,844),(1279,900),(1280,900)] if w==390 else [(w,h)]
    for width,height in sizes:
        page.set_viewport_size({"width":width,"height":height})
        panel.evaluate("""p=>{
          const grid=p.parentElement;
          p.scrollTop=0;
          window.scrollTo({top:scrollY+grid.getBoundingClientRect().top-80,behavior:'instant'});
        }""")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        row=panel.evaluate("""p=>{
          const grid=p.parentElement,[queue,question]=grid.children;
          const criteria=[...p.querySelectorAll('[data-criterion]')];
          const rect=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.right,b.bottom]};
          const controls=[...p.querySelectorAll('[data-criterion] button[data-status], [data-criterion] input')];
          return {width:innerWidth,height:innerHeight,mains:document.querySelectorAll('main').length,
            queue:queue.getAttribute('aria-label'),question:question.getAttribute('aria-label'),
            current:queue.querySelector('[aria-current=true]')?.innerText,
            columns:getComputedStyle(grid).gridTemplateColumns.trim().split(/ +/).length,
            boxes:[queue,question,p].map(rect),overflow:document.documentElement.scrollWidth-innerWidth,
            positions:[queue,p].map(e=>getComputedStyle(e).position),
            minHeight:Math.min(...controls.map(e=>e.offsetHeight)),
            fits:controls.every(e=>rect(e)[0]>=-1&&rect(e)[2]<=innerWidth+1),
            criteria:criteria.map(e=>({id:e.dataset.criterion,choices:[...e.querySelectorAll('[data-status]')].map(b=>[b.dataset.status,b.getAttribute('aria-pressed'),b.getAttribute('aria-label')]),note:e.querySelector('input').value}))};
        }""")
        rel=f"02-evidencias-visuais/revisao-interna/{theme}-{width}x{height}"
        row["capture"]=capture(page,rel+".png")
        last.evaluate("e=>e.scrollIntoView({block:'center',behavior:'instant'})")
        last.focus()
        page.keyboard.press("Shift+Tab")
        page.keyboard.press("Tab")
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
        row["focus"]=last.evaluate("""e=>{
          const r=e.getBoundingClientRect();
          return document.activeElement===e&&e.matches(':focus-visible')&&document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===e;
        }""")
        row["focused"]=capture(page,rel+"-foco.png")
        row["access"]=panel.evaluate("""p=>{
          const queue=p.parentElement.firstElementChild;
          const buttons=[...p.querySelectorAll('button')].filter(e=>["Salvar","Salvar e avançar","Descartar"].includes(e.innerText.trim()));
          const items=[...queue.querySelectorAll("button")].filter(b=>b.querySelector("p"));
          const reachable=e=>{
            e.scrollIntoView({block:'center',behavior:'instant'});
            const r=e.getBoundingClientRect();
            const x=r.x+r.width/2,y=r.y+r.height/2;
            return r.left>=-1&&r.right<=innerWidth+1&&r.top>=0&&r.bottom<=innerHeight&&
              (e.disabled?e.parentElement:e).contains(document.elementFromPoint(x,y))&&
              !document.querySelector('[data-wd06-header]')?.contains(document.elementFromPoint(x,y));
          };
          const actions=buttons.map(e=>({name:e.innerText.trim(),disabled:e.disabled,fits:reachable(e)}));
          const last=items.at(-1);
          const visible=last&&reachable(last);
          if(items.length)items[0].scrollIntoView({block:'nearest',behavior:'instant'});
          return {actions,count:items.length,last:!!visible};
        }""")
        rows.append(row)
        last.evaluate("e=>e.blur()")
    page.set_viewport_size({"width":w,"height":h})
    return rows

prior13=Path(__file__).resolve().parent.parent/"wd12"/"runtime.py"
__file__=str(prior13)
exec(compile(prior13.read_text().split("# F030 still")[0],__file__,"exec"),globals())
marker13='row["wd12"]=observe_bank(page,route,theme,w,h)'
if code.count(marker13)!=1:raise RuntimeError("Missing WD-12 observation")
code=code.replace(marker13,marker13+'; row["wd13"]=observe_workspace(page,route,theme,w,h)')
# Both versions now use the singular accessible name from WD-12.
read13=Path.read_text
browser13=wd11.parent.parent/"validacao"/"browser.py"
def read_review(path,*args,**kwargs):
    data=read13(path,*args,**kwargs)
    if path.resolve()==browser13.resolve():
        old='name=re.compile("Selecionar todas as 1 questões")'
        if data.count(old)!=1:raise RuntimeError("Unexpected F030 locator")
        data=data.replace(old,'name="Selecionar 1 questão dos filtros avançados",exact=True')
    return data
try:
    Path.read_text=read_review
    exec(compile(code,__file__,"exec"),globals())
finally:
    Path.read_text=read13
