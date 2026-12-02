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
        '              row["palette"]=inspect_page(page,theme)\n              if w==1440:\n               row["accessibility"]=axe_page(page)\n              row["status"]="PASS" if row["actualTheme"]==theme and not row["errors"] and row["palette"]["gate"] else "FAIL"')
replace('        current_case.setdefault("states",[]).append({"path":path,"url":page.url,"label":label,"width":1440,"height":900,"theme":"light"})',
        '        current_case.setdefault("states",[]).append({"path":path,"url":page.url,"label":label,"width":1440,"height":900,"theme":"light"})\n        current_case.setdefault("color_states",[]).append({"label":label,"observations":inspect_page(page,"light",False)})')
sys.argv=[str(ORIGINAL),"fixture"]
# Original function bodies/oracles are preserved except the three explicit anchors.
exec(compile(source,str(ORIGINAL),"exec"),globals())
