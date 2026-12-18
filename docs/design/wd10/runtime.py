"""Extend the WD-09 runtime without changing its scenario oracles."""
from pathlib import Path

def observe_origins(page,route,theme,w,h):
    if route!="/":return []
    rows=[]
    controls=page.locator("main section").first.locator("button")
    for width in ([390,320,639,640] if w==390 else [w]):
        page.set_viewport_size({"width":width,"height":h})
        for mode,index,title in (("image",0,"imagem"),("pdf",1,"PDF")):
            controls.nth(index).click()
            page.get_by_text("Etapa 2 — Enviar "+title,exact=True).wait_for()
            page.evaluate("()=>window.scrollTo({top:0,behavior:'instant'})")
            page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
            rel=f"02-evidencias-visuais/origens/{theme}-{width}x{h}-{mode}"
            row=page.evaluate("""()=>{
              const section=document.querySelector('main section');
              const buttons=[...section.querySelectorAll('button')];
              const input=document.querySelector('main label input[type=file]');
              const label=input.closest('label');
              const box=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.right,r.bottom,r.height]};
              const fits=e=>box(e)[0]>=-1&&box(e)[2]<=innerWidth+1&&e.scrollWidth<=e.clientWidth+1;
              return {width:innerWidth,accept:input.accept,multiple:input.multiple,
                label:label.innerText,zone:box(label),names:buttons.map(b=>b.textContent.trim()),
                pressed:buttons.map(b=>b.getAttribute('aria-pressed')),boxes:buttons.map(box),
                fits:[...buttons,label].every(fits)&&document.documentElement.scrollWidth<=innerWidth+1,
                steps:document.querySelectorAll('[aria-label="Etapas do PDF"] [role="listitem"]').length,
                current:document.querySelectorAll('[aria-label="Etapas do PDF"] [aria-current="step"]').length};
            }""")
            row.update(mode=mode,capture=capture(page,rel+".png"))
            controls.nth(2).focus()
            page.keyboard.press("Tab")
            picker=page.locator("main label input[type=file]")
            row["focus"]=picker.evaluate("""e=>e===document.activeElement&&e.matches(':focus-visible')&&
               getComputedStyle(e.closest('label')).outlineStyle!=='none'""")
            row["focus_capture"]=capture(page,rel+"-foco.png")
            rows.append(row)
    if w in (390,1440):
        page.set_viewport_size({"width":w,"height":h})
        controls.first.click()
        picker=page.locator("main label input[type=file]")
        picker.wait_for(state="attached")
        import base64
        images=[]
        for n,color in enumerate(["#0f766e","#d97706"]):
            raw=page.evaluate("""color=>{
              const c=document.createElement('canvas');c.width=160;c.height=100;
              const ctx=c.getContext('2d');ctx.fillStyle=color;ctx.fillRect(0,0,160,100);
              ctx.fillStyle='#fff';ctx.fillRect(12,12,60,12);return c.toDataURL().split(',')[1]
            }""",color)
            images.append(dict(name=f"teste-{n+1}.png",mimeType="image/png",buffer=base64.b64decode(raw)))
        picker.set_input_files(images)
        previews=page.locator('main img[alt^="Parte "]')
        page.wait_for_function("""()=>{const a=[...document.querySelectorAll('main img[alt^="Parte "]')];return a.length===2&&a.every(i=>i.complete&&i.naturalWidth>0)}""")
        page.get_by_role("button",name="Girar todas").click()
        page.wait_for_function("""()=>[...document.querySelectorAll('main img[alt^="Parte "]')].every(e=>e.style.transform==='rotate(90deg)')""")
        previews.first.scroll_into_view_if_needed()
        seq=dict(count=previews.count(),order=previews.evaluate_all("els=>els.map(x=>x.alt)"),
                 rotated=previews.evaluate_all("els=>els.map(x=>x.style.transform)"),
                 names=page.locator("main button[aria-label^='Remover parte']").evaluate_all("els=>els.map(x=>x.getAttribute('aria-label'))"),
                 capture=capture(page,f"02-evidencias-visuais/origens/{theme}-{w}-rotacao.png"))
        page.get_by_role("button",name="Remover tudo").click()
        picker.wait_for(state="attached")
        seq["cleared"]=previews.count()==0
        rows[0]["sequence"]=seq
    return rows

prior=Path(__file__).resolve().parent.parent/"wd09"/"runtime.py"
code=prior.read_text(encoding="utf-8")
needle='row["wd09"]=observe_search(page,route,theme,w,h)'
if code.count(needle)!=1:raise RuntimeError("Missing WD-09 observation")
code=code.replace(needle,needle+'; row["wd10"]=observe_origins(page,route,theme,w,h)')
__file__=str(prior)
exec(compile(code,__file__,"exec"),globals())
