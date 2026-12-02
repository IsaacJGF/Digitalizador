"""WD-02 adapter for the immutable WD-01 Playwright suite.

Only add color observations and choose the disposable archive. The existing
71 functional oracles, fixture contract, and isolation proof are unchanged.
"""
import json
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "validacao" / "browser.py"
CONTRACT = json.loads((HERE / "palette-contract.json").read_text())
VARIANT = os.environ["WD_VARIANT"]
if VARIANT not in ("baseline", "wd01"):
    raise ValueError("Unknown archive")
sys.path.insert(0, str(ORIGINAL.parent))

def inspect_page(page, theme, full=True):
    result = page.evaluate("""({expected,pairs,full})=>{
      const root=getComputedStyle(document.documentElement);
      const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
      const ctx=canvas.getContext('2d',{willReadFrequently:true});
      function rgb(value){
        if(!value||!CSS.supports('color',value))return null;
        ctx.clearRect(0,0,1,1);ctx.fillStyle=value;ctx.fillRect(0,0,1,1);
        const data=Array.from(ctx.getImageData(0,0,1,1).data);
        return data[3]===255?('#'+data.slice(0,3).map(x=>x.toString(16).padStart(2,'0')).join('')):null;
      }
      const tokens=Object.fromEntries(Object.entries(expected).map(([key,want])=>{
        const raw=root.getPropertyValue('--'+key).trim();
        return [key,{raw,computed:rgb(raw),expected:want.toLowerCase()}];
      }));
      function lum(hex){
        return [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255)
          .reduce((sum,v,i)=>sum+(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)*[.2126,.7152,.0722][i],0);
      }
      const contrast=pairs.map(([fg,bg,min])=>{
        const a=tokens[fg]?.computed,b=tokens[bg]?.computed;
        if(!a||!b)return {fg,bg,min,ratio:null,status:'NOT_MEASURABLE'};
        const x=lum(a),y=lum(b),ratio=(Math.max(x,y)+.05)/(Math.min(x,y)+.05);
        return {fg,bg,min,ratio,status:ratio>=min?'PASS':'FAIL'};
      });
      function describe(el){
        const s=getComputedStyle(el),r=el.getBoundingClientRect();
        return {tag:el.tagName.toLowerCase(),className:el.getAttribute('class'),
          text:(el.innerText||el.getAttribute('aria-label')||'').trim().slice(0,120),
          foreground:s.color,background:s.backgroundColor,border:s.borderTopColor,
          foregroundHex:rgb(s.color),backgroundHex:rgb(s.backgroundColor),
          width:r.width,height:r.height,disabled:el.matches(':disabled')};
      }
      const selectors=['body','header','nav a','button','input','textarea','[role=combobox]',
        '[role=dialog]','[role=tab][aria-selected=true]','[role=checkbox]','[role=switch]',
        '[class~="bg-primary"]','[class~="bg-card"]','[class~="bg-warning-surface"]',
        '[class~="bg-danger-surface"]','[class~="bg-success-surface"]',
        '[class*="bg-group-"]','[style*="color-mix"]','[style*="conic-gradient"]'];
      const samples=Object.fromEntries(selectors.map(sel=>[sel,Array.from(document.querySelectorAll(sel))
        .filter(el=>el.getClientRects().length&&getComputedStyle(el).visibility!=='hidden')
        .slice(0,full?5:3).map(describe)]));
      const body=describe(document.body);
      return {tokens,contrast,samples,body,theme:document.documentElement.classList.contains('dark')?'dark':'light'};
    }""", {"expected":CONTRACT[theme],"pairs":CONTRACT["pairs"],"full":full})
    result["token_match"]=all(v["computed"]==v["expected"] for v in result["tokens"].values())
    result["contrast_pass"]=all(x["status"]=="PASS" for x in result["contrast"])
    result["body_match"]=result["body"]["backgroundHex"]==CONTRACT[theme]["background"].lower() and result["body"]["foregroundHex"]==CONTRACT[theme]["foreground"].lower()
    result["gate"]=VARIANT=="baseline" or (result["token_match"] and result["contrast_pass"] and result["body_match"] and result["theme"]==theme)
    return result

def inspect_digitization_modes(page, theme, width, height):
    """Check the actual selected origin description, including alpha compositing."""
    rows=[]
    for mode,description,heading in (
        ("pdf","Selecione páginas, crie fila e revise em massa.","Etapa 2 — Enviar PDF"),
        ("image","JPG, PNG ou WEBP em partes sequenciais.","Etapa 2 — Enviar imagem"),
    ):
        item=page.get_by_text(description,exact=True)
        button=item.locator("xpath=..")
        button.click()
        expect(page.get_by_text(heading,exact=True)).to_be_visible()
        expect(item).to_be_visible()
        expect(button).to_have_class(re.compile(r"(?:^|\s)bg-primary(?:\s|$)"))
        sample=item.evaluate("""el=>{
          const button=el.closest('button'),style=getComputedStyle(el),bs=getComputedStyle(button);
          const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
          const ctx=canvas.getContext('2d',{willReadFrequently:true});
          function pixel(color,back=null){
            ctx.clearRect(0,0,1,1);
            if(back){ctx.fillStyle=back;ctx.fillRect(0,0,1,1);}
            ctx.fillStyle=color;ctx.fillRect(0,0,1,1);
            return Array.from(ctx.getImageData(0,0,1,1).data);
          }
          function lum(p){return p.slice(0,3).map(v=>v/255).reduce((sum,v,i)=>sum+(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)*[.2126,.7152,.0722][i],0);}
          const bg=pixel(bs.backgroundColor),raw=pixel(style.color),fg=pixel(style.color,bs.backgroundColor);
          const token=getComputedStyle(document.documentElement).getPropertyValue('--primary-foreground').trim();
          const expected=pixel(token);
          let opacity=true;for(let p=el;p;p=p.parentElement){if(getComputedStyle(p).opacity!=='1')opacity=false;}
          const supported=bg[3]===255&&fg[3]===255&&bs.backgroundImage==='none'&&style.backgroundImage==='none'&&getComputedStyle(el).backgroundColor==='rgba(0, 0, 0, 0)'&&opacity;
          const a=lum(fg),b=lum(bg),ratio=supported?(Math.max(a,b)+.05)/(Math.min(a,b)+.05):null;
          return {text:el.textContent,foreground:style.color,background:bs.backgroundColor,foregroundRGBA:raw,backgroundRGBA:bg,compositedRGBA:fg,
            expectedRGBA:expected,opaque:raw[3]===255,token_match:JSON.stringify(raw)===JSON.stringify(expected),
            ratio,supported,active:button.classList.contains('bg-primary')};
        }""")
        sample.update(mode=mode,theme=theme,width=width,height=height,minimum=4.5)
        sample["status"]="PASS" if sample["supported"] and sample["active"] and sample["ratio"]>=4.5 else "FAIL"
        sample["candidate_gate"]=sample["status"]=="PASS" and sample["opaque"] and sample["token_match"]
        sample["screenshot"]=capture(page,f"02-evidencias-visuais/contraste-digitalizacao/{theme}__{width}x{height}__{mode}.png")
        rows.append(sample)
    return rows

def axe_page(page):
    axe=pathlib.Path(os.environ["WD_BROWSER"])/"node_modules/axe-core/axe.min.js"
    page.add_script_tag(path=str(axe))
    return page.evaluate("""async()=>{const a=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
      return {version:a.testEngine.version,violations:a.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>({target:n.target,summary:n.failureSummary}))})),
      incomplete:a.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))}}""")

source=ORIGINAL.read_text(encoding="utf-8")
def replace(old,new):
    global source
    if source.count(old)!=1:
        raise RuntimeError("WD-01 adapter anchor changed: "+old[:90])
    source=source.replace(old,new)

replace('cwd=pathlib.Path(os.environ["WD_CHECKOUTS"])/"baseline"',
        'cwd=pathlib.Path(os.environ["WD_CHECKOUTS"])/VARIANT\n    REPORT["executed_archive"]=VARIANT')
replace('              row["status"]="PASS" if row["actualTheme"]==theme and not row["errors"] else "FAIL"',
        '              row["palette"]=inspect_page(page,theme)\n              if w==1440:\n               row["accessibility"]=axe_page(page)\n              if route=="/":\n               row["digitization_contrast"]=inspect_digitization_modes(page,theme,w,h)\n              row["status"]="PASS" if row["actualTheme"]==theme and not row["errors"] and row["palette"]["gate"] else "FAIL"')
replace('        current_case.setdefault("states",[]).append({"path":path,"url":page.url,"label":label,"width":1440,"height":900,"theme":"light"})',
        '        current_case.setdefault("states",[]).append({"path":path,"url":page.url,"label":label,"width":1440,"height":900,"theme":"light"})\n        current_case.setdefault("color_states",[]).append({"label":label,"observations":inspect_page(page,"light",False)})')
sys.argv=[str(ORIGINAL),"fixture"]
# Original function bodies/oracles are preserved except the three explicit anchors.
exec(compile(source,str(ORIGINAL),"exec"),globals())
