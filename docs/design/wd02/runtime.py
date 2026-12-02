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

# Read computed colors, including alpha compositing; do not force animation completion.
MODE_SAMPLE_JS = """(el)=>{
  const button=el.closest('button'),style=getComputedStyle(el),bs=getComputedStyle(button);
  const canvas=document.createElement('canvas');canvas.width=canvas.height=1;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  function pixel(color,back=null){
    ctx.clearRect(0,0,1,1);
    if(back){ctx.fillStyle=back;ctx.fillRect(0,0,1,1);}
    if(!CSS.supports('color',color))return null;
    ctx.fillStyle=color;ctx.fillRect(0,0,1,1);
    return Array.from(ctx.getImageData(0,0,1,1).data);
  }
  function lum(p){return p.slice(0,3).map(v=>v/255).reduce((sum,v,i)=>sum+(v<=.04045?v/12.92:((v+.055)/1.055)**2.4)*[.2126,.7152,.0722][i],0);}
  const bg=pixel(bs.backgroundColor),raw=pixel(style.color),fg=pixel(style.color,bs.backgroundColor);
  const root=getComputedStyle(document.documentElement);
  const active=button.classList.contains('bg-primary');
  const expected=pixel(root.getPropertyValue(active?'--primary-foreground':'--muted-foreground').trim());
  const expectedBg=pixel(root.getPropertyValue(active?'--primary':'--background').trim());
  let opacity=true;for(let p=el;p;p=p.parentElement){if(getComputedStyle(p).opacity!=='1')opacity=false;}
  const supported=!!(bg&&raw&&fg&&bg[3]===255&&fg[3]===255&&bs.backgroundImage==='none'&&style.backgroundImage==='none'&&style.backgroundColor==='rgba(0, 0, 0, 0)'&&opacity);
  const ratio=supported?(Math.max(lum(fg),lum(bg))+.05)/(Math.min(lum(fg),lum(bg))+.05):null;
  const running=button.getAnimations({subtree:true}).filter(a=>a.playState==='running'||a.pending)
    .map(a=>({property:a.transitionProperty||a.animationName||'unknown',state:a.playState}));
  return {text:el.textContent,foreground:style.color,background:bs.backgroundColor,
    foregroundRGBA:raw,backgroundRGBA:bg,compositedRGBA:fg,expectedRGBA:expected,expectedBackgroundRGBA:expectedBg,
    opaque:!!raw&&raw[3]===255,token_match:JSON.stringify(raw)===JSON.stringify(expected),
    background_match:JSON.stringify(bg)===JSON.stringify(expectedBg),ratio,supported,active,
    transitionProperty:bs.transitionProperty,transitionDuration:bs.transitionDuration,running};
}"""

def inspect_digitization_modes(page, theme, width, height):
    """Sample actual clicks per animation frame and certify a synchronized stable capture."""
    rows=[]
    descriptions={"pdf":"Selecione páginas, crie fila e revise em massa.",
                  "image":"JPG, PNG ou WEBP em partes sequenciais."}
    headings={"pdf":"Etapa 2 — Enviar PDF","image":"Etapa 2 — Enviar imagem"}
    sample_fn=MODE_SAMPLE_JS
    # WD01 normally requests reduced motion; explicitly exercise both settings here,
    # then restore it before leaving this isolated page. No CSS injection.
    try:
      for motion in ("no-preference","reduce"):
        page.emulate_media(reduced_motion=motion)
        for mode,other in (("pdf","image"),("image","pdf")):
          item=page.get_by_text(descriptions[mode],exact=True)
          previous=page.get_by_text(descriptions[other],exact=True)
          button=item.locator("xpath=..")
          entry={"mode":mode,"theme":theme,"width":width,"height":height,"motion":motion,"minimum":4.5,
                 "status":"FAIL","candidate_gate":False}
          rows.append(entry)
          try:
            # Guarantee a real change of selected mode, not a click on an already active button.
            previous.locator("xpath=..").click()
            expect(page.get_by_text(headings[other],exact=True)).to_be_visible()
            expect(previous.locator("xpath=..")).to_have_class(re.compile(r"(?:^|\s)bg-primary(?:\s|$)"))
            page.mouse.move(0,0)
            # Wait for an independently stable initial state, not an arbitrary sleep.
            item.evaluate("""async(el,otherText)=>{
              const previous=Array.from(document.querySelectorAll('button span')).find(x=>x.textContent===otherText);
              if(!previous)throw Error('Previous mode description missing');
              const buttons=[el.closest('button'),previous.closest('button')];
              const start=performance.now();let prior='',stable=0;
              while(performance.now()-start<3000){
                await new Promise(requestAnimationFrame);
                const signature=JSON.stringify(buttons.map(b=>[getComputedStyle(b).backgroundColor,getComputedStyle(b).color,
                  ...Array.from(b.querySelectorAll('span')).map(s=>getComputedStyle(s).color)]));
                const busy=buttons.some(b=>b.getAnimations({subtree:true}).some(a=>a.playState==='running'||a.pending));
                stable=signature===prior&&!busy?stable+1:0;prior=signature;
                if(stable>=4)return;
              }
              throw Error('Initial mode colors did not settle');
            }""",descriptions[other])
            # Arm a sampler before the genuine Playwright click. First observation is
            # captured in the click event, followed by rAF observations after React commits.
            item.evaluate("""(el,args)=>{
              const sample=__MODE_SAMPLE__;
              const previous=Array.from(document.querySelectorAll('button span')).find(x=>x.textContent===args.other);
              if(!previous)throw Error('Outgoing mode missing');
              const button=el.closest('button');
              const state={frames:[],done:false,stable:false,motion:matchMedia('(prefers-reduced-motion: reduce)').matches?'reduce':'no-preference'};
              window.__wd02ModeTrace=state;
              const snapshot=()=>({incoming:sample(el),outgoing:sample(previous)});
              const sig=f=>JSON.stringify([f.incoming.active,f.outgoing.active,f.incoming.foregroundRGBA,f.incoming.backgroundRGBA,f.outgoing.foregroundRGBA,f.outgoing.backgroundRGBA]);
              button.addEventListener('click',()=>{
                const start=performance.now();
                state.before=snapshot();
                let prior='',stable=0;
                function step(){
                  const frame={ms:performance.now()-start,...snapshot()};
                  state.frames.push(frame);
                  const signature=sig(frame);
                  const busy=frame.incoming.running.length||frame.outgoing.running.length;
                  stable=signature===prior&&!busy&&frame.incoming.active&&!frame.outgoing.active?stable+1:0;
                  prior=signature;
                  if(stable>=4&&state.frames.length>=5){state.stable=true;state.done=true;return;}
                  if(frame.ms>=3000){state.done=true;return;}
                  requestAnimationFrame(step);
                }
                requestAnimationFrame(step);
              },{capture:true,once:true});
            }""".replace("__MODE_SAMPLE__",sample_fn),{"other":descriptions[other]})
            button.click()
            expect(page.get_by_text(headings[mode],exact=True)).to_be_visible()
            expect(button).to_have_class(re.compile(r"(?:^|\s)bg-primary(?:\s|$)"))
            page.wait_for_function("()=>window.__wd02ModeTrace?.done===true",timeout=5000)
            trace=page.evaluate("()=>window.__wd02ModeTrace")
            entry["trace"]=trace
            # Capture WITHOUT animations=disabled (the R01 mismatch).
            # Read immediately on both sides of the capture and require identical
            # stable color/state values; no expected-token value is used to wait.
            pair_js="""(el,otherText)=>{
              const sample=__MODE_SAMPLE__;
              const other=Array.from(document.querySelectorAll('button span')).find(x=>x.textContent===otherText);
              return {incoming:sample(el),outgoing:sample(other)};
            }""".replace("__MODE_SAMPLE__",sample_fn)
            before_capture=item.evaluate(pair_js,descriptions[other])
            rel=f"02-evidencias-visuais/contraste-digitalizacao/{motion}__{theme}__{width}x{height}__{mode}.png"
            path=OUT/rel;path.parent.mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(path),animations="allow")
            after_capture=item.evaluate(pair_js,descriptions[other])
            entry.update(before_capture["incoming"])
            entry.update(screenshot=rel,after_capture=after_capture,outgoing_final=before_capture["outgoing"])
            def signature(frame):
                return tuple((tuple(frame[k]["foregroundRGBA"] or []),tuple(frame[k]["backgroundRGBA"] or []),frame[k]["active"]) for k in ("incoming","outgoing"))
            frames=trace["frames"]
            sync=bool(frames and trace["stable"] and signature(frames[-1])==signature(before_capture)==signature(after_capture)
                      and not any(x["running"] for x in (*before_capture.values(),*after_capture.values())))
            # Include every sampled frame, for both entering and leaving buttons.
            # No averaging, filtering of failing frames, or use of screenshot forcing.
            observed=[f[k] for f in frames for k in ("incoming","outgoing")]
            valid=bool(len(frames)>=5 and all(x["supported"] and x["ratio"] is not None for x in observed))
            ratios=[x["ratio"] for x in observed if x["ratio"] is not None]
            entry.update(stable=bool(trace["stable"]),capture_synchronized=sync,frame_count=len(frames),
                transition_duration_observed_ms=frames[-1]["ms"] if frames else None,
                transient_min_ratio=min(ratios) if ratios else None,
                transient_failed_frames=sum(any(not frame[k]["supported"] or frame[k]["ratio"] is None or frame[k]["ratio"]<4.5 for k in ("incoming","outgoing")) for frame in frames),
                trace_complete=valid and trace["motion"]==motion,
                state_changed=bool(not trace["before"]["incoming"]["active"] and trace["before"]["outgoing"]["active"] and before_capture["incoming"]["active"] and not before_capture["outgoing"]["active"]))
            final_ok=all(x["supported"] and x["ratio"] is not None and x["ratio"]>=4.5 for x in before_capture.values())
            entry["status"]="PASS" if sync and final_ok and entry["state_changed"] else "FAIL"
            entry["transition_status"]="PASS" if entry["trace_complete"] and entry["transient_failed_frames"]==0 else "FAIL"
            entry["candidate_gate"]=bool(entry["status"]=="PASS" and entry["transition_status"]=="PASS"
                and entry["opaque"] and entry["token_match"] and entry["background_match"]
                and entry["outgoing_final"]["token_match"] and entry["outgoing_final"]["background_match"])
          except Exception as exc:
            entry["error"]=str(exc)
            # Keep partial traces even when a timeout/assertion occurs.
            try:entry.setdefault("trace",page.evaluate("()=>window.__wd02ModeTrace||null"))
            except Exception:pass
    finally:
      page.emulate_media(reduced_motion="reduce")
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
