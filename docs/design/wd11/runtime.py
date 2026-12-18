"""Observe a disposable review draft after all WD-10 measurements."""
from pathlib import Path

def observe_original(page,theme,w,h):
    # Only the browser's disposable local draft is updated.
    page.evaluate("""()=>{
      const key="digitalizador.draft", d=JSON.parse(sessionStorage.getItem(key));
      const canvas=document.createElement("canvas");
      canvas.width=720; canvas.height=1120;
      const c=canvas.getContext("2d");
      c.fillStyle="white"; c.fillRect(0,0,720,1120);
      c.fillStyle="#145a52";c.font="bold 28px sans-serif";
      c.fillText("FÍSICA   /   EXEMPLO SINTÉTICO",44,72);
      c.fillStyle="#162b2b";c.font="26px sans-serif";
      c.fillText("Um móvel percorre 20 m em 5 s.",44,160);
      c.fillText("Determine a velocidade média.",44,204);
      c.beginPath(); c.moveTo(95,300); c.lineTo(95,650); c.lineTo(645,650);
      c.lineWidth=3;c.stroke();c.strokeStyle="#117469";c.lineWidth=6;
      c.beginPath();c.moveTo(95,650);c.lineTo(595,350);c.stroke();
      c.fillText("s (m)",48,280);c.fillText("20",44,356);c.fillText("5",592,690);
      c.fillText("t (s)",630,690);c.fillText("0",59,675);
      c.fillText("A   2 m/s",44,820);c.fillText("B   4 m/s",44,888);c.fillText("C   5 m/s",44,956);
      c.fillText("Fim da imagem de teste",44,1070);
      d.imageDataUrl=canvas.toDataURL();sessionStorage.setItem(key,JSON.stringify(d));
    }""")
    page.reload(wait_until="domcontentloaded")
    image=page.locator('main img[alt="Original"]')
    image.wait_for()
    image.evaluate("async e=>await e.decode()")
    page.wait_for_load_state("networkidle")
    result=[]
    for width in ([390,320] if w==390 else [w]):
        page.set_viewport_size({"width":width,"height":h})
        for stage,selector in (("original",'main img[alt="Original"]'),("classificacao",'main details summary'),("ano",'main input[aria-label="Ano"]')):
            field=page.locator(selector).first
            field.evaluate("""e=>{e.scrollIntoView({block:"center",behavior:"instant"});
              if(e.tagName!=="IMG")e.focus({preventScroll:true})}""")
            page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")
            row=field.evaluate("""e=>{
              const img=document.querySelector('main img[alt="Original"]');
              const hit=n=>{
                const r=n.getBoundingClientRect();
                const x=(r.left+r.right)/2,y=(Math.max(0,r.top)+Math.min(innerHeight,r.bottom))/2;
                return y>=0&&y<innerHeight&&n.contains(document.elementFromPoint(x,y));
              };
              const r=e.getBoundingClientRect();
              return {width:innerWidth,loaded:img.naturalWidth===720&&img.naturalHeight===1120,
                original:hit(img),reached:hit(e),focused:document.activeElement===e,
                fits:r.left>=-1&&r.right<=innerWidth+1,
                overflow:document.documentElement.scrollWidth-innerWidth,
                scroll:Math.round(scrollY),imageTop:Math.round(img.getBoundingClientRect().top)};
            }""")
            if stage=="original":
                row["edges"]=image.evaluate("""img=>{
                  const panel=img.parentElement, saved=panel.scrollTop;
                  const bounds=panel.getBoundingClientRect();
                  panel.scrollTo({top:0,behavior:'instant'});
                  const start=img.getBoundingClientRect().top-bounds.top;
                  panel.scrollTo({top:panel.scrollHeight,behavior:'instant'});
                  const end=bounds.bottom-img.getBoundingClientRect().bottom;
                  const travel=panel.scrollTop;
                  panel.scrollTo({top:saved,behavior:'instant'});
                  return {start,end,travel};
                }""")
            row["stage"]=stage
            row["capture"]=capture(page,f"02-evidencias-visuais/original/{theme}-{width}-{stage}.png")
            result.append(row)
    page.set_viewport_size({"width":w,"height":h})
    return result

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
    rows[0]["originals"]=observe_original(page,theme,w,h)
    return rows

prior11=Path(__file__).resolve().parent.parent/"wd10"/"runtime.py"
source11=prior11.read_text(encoding="utf-8")
target11='row["wd10"]=observe_origins(page,route,theme,w,h)'
if source11.count(target11)!=1:raise RuntimeError("Missing WD-10 observation")
source11=source11.replace(target11,target11+'; row["wd11"]=observe_editor(page,route,theme,w,h)')
__file__=str(prior11)
exec(compile(source11,__file__,"exec"),globals())
