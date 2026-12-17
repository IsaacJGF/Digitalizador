"""WD-05 R01 only: deterministic fixture-clock and capture/readiness evidence.

Run the original WD-04 -> WD-03 -> WD-02 -> WD-01 chain. All prior source
files, functional predicates and isolation adapters remain unchanged.
"""
import pathlib

R01_ROOT=pathlib.Path(__file__).resolve().parent
R01_WD04=R01_ROOT.parent/"wd04"/"runtime.py"
R01_BROWSER=R01_ROOT.parent/"validacao"/"browser.py"
R01_ORIGINAL_READ=pathlib.Path.read_text

R01_INIT=r"""(()=>{
  const RealDate=Date, now=RealDate.parse('2026-12-02T12:00:00.000Z');
  window.Date=new Proxy(RealDate,{
    construct(target,args,newTarget){return Reflect.construct(target,args.length?args:[now],newTarget)},
    apply(){return new RealDate(now).toString()},
    get(target,key,receiver){return key==='now'?()=>now:Reflect.get(target,key,receiver)}
  });
  window.__wd05WordTrace=[];
  const observe=()=>{
    const button=[...document.querySelectorAll('button')].find(b=>/Gerar Word|Gerando…/.test(b.textContent||''));
    if(!button)return;
    const next={text:button.textContent.trim(),busy:button.getAttribute('aria-busy'),disabled:button.disabled};
    const last=window.__wd05WordTrace.at(-1);
    if(!last||JSON.stringify(last.state)!==JSON.stringify(next))window.__wd05WordTrace.push({state:next,monotonic_ms:performance.now()});
  };
  new MutationObserver(observe).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['aria-busy','disabled']});
  document.addEventListener('DOMContentLoaded',observe);
})()"""

def r01_capture_ready(page,rel):
    """Do not hide or rewrite any controls. Wait for actual state; capture its geometry."""
    if rel.endswith("/F049.png"):
        expect(page.get_by_role("button",name="Editar questão",exact=True)).to_be_enabled(timeout=12000)
        expect(page.get_by_role("dialog")).to_have_count(0,timeout=12000)
    if "F127" in rel:
        # Position the real trigger consistently via normal browser scrolling.
        # No visual alteration and no removal of the Radix popup.
        trigger=page.locator("#edit-sub")
        expect(trigger).to_be_visible()
        trigger.evaluate("e=>e.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})")
        if "__editor-hierarquia" in rel:
            expect(page.get_by_role("option",name="Movimento uniforme",exact=True)).to_be_visible()
        else:
            expect(trigger).to_contain_text("Movimento uniforme")
    if rel.endswith("/F084.png"):
        expect(page.get_by_role("button",name="Gerar Word (.docx)",exact=True)).to_be_enabled(timeout=12000)
    page.evaluate("()=>document.fonts.ready")
    snapshot=r"""()=>{
      const rect=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(v=>Math.round(v*10)/10)};
      const target=document.querySelector('#edit-sub');
      const scroll=[];for(let e=target;e;e=e.parentElement){if(e.scrollHeight>e.clientHeight+1)scroll.push({tag:e.tagName,id:e.id,top:Math.round(e.scrollTop),height:e.clientHeight,extent:e.scrollHeight})}
      const option=[...document.querySelectorAll('[role=option]')].find(e=>e.textContent.trim()==='Movimento uniforme');
      const edit=[...document.querySelectorAll('button')].find(e=>e.textContent.trim()==='Editar questão');
      const active=document.activeElement;
      return {scroll:[scrollX,scrollY],ancestorScroll:scroll,trigger:target?rect(target):null,
        option:option?rect(option):null,active:active?{id:active.id||null,role:active.getAttribute('role'),text:(active.textContent||'').trim().slice(0,100)}:null,
        edit:edit?{disabled:edit.disabled,opacity:getComputedStyle(edit).opacity}:null,
        dialogs:document.querySelectorAll('[role=dialog]').length,date:new Date().toISOString()};
    }"""
    # Only the two divergent captures demand a stable, repeated sample; keep
    # dynamic contrast oracles and their own synchronized captures untouched.
    samples=[]
    if "F127" in rel or rel.endswith("/F049.png"):
        for _ in range(20):
            samples.append(page.evaluate(snapshot))
            if len(samples)>=3 and samples[-1]==samples[-2]==samples[-3]:break
            page.wait_for_timeout(75)
        stable=len(samples)>=3 and samples[-1]==samples[-2]==samples[-3]
    else:
        samples=[page.evaluate(snapshot)];stable=True
    evidence={"path":rel,"samples":samples,"stable":stable}
    if rel.endswith("/F084.png"):evidence["word_trace"]=page.evaluate("()=>window.__wd05WordTrace")
    REPORT.setdefault("wd05_capture_readiness",[]).append(evidence)
    if not stable:raise RuntimeError("WD05 R01 capture did not stabilize: "+rel)

def r01_read(path,*args,**kwargs):
    source=R01_ORIGINAL_READ(path,*args,**kwargs)
    if path.resolve()!=R01_BROWSER:return source
    anchors=[
      ('    p=OUT/rel;p.parent.mkdir(parents=True,exist_ok=True)\n    page.screenshot(path=str(p),animations="disabled")',
       '    r01_capture_ready(page,rel)\n    p=OUT/rel;p.parent.mkdir(parents=True,exist_ok=True)\n    page.screenshot(path=str(p),animations="disabled")'),
      ('        ctx=context_for(browser,w,h)\n        ctx.add_init_script(',
       '        ctx=context_for(browser,w,h)\n        ctx.add_init_script(R01_INIT)\n        ctx.add_init_script('),
    ]
    for old,new in anchors:
        if source.count(old)!=1:raise RuntimeError("WD05 R01 anchor changed: "+old)
        source=source.replace(old,new)
    return source

try:
    pathlib.Path.read_text=r01_read
    __file__=str(R01_WD04)
    exec(compile(R01_ORIGINAL_READ(R01_WD04,encoding="utf-8"),str(R01_WD04),"exec"),globals())
finally:
    pathlib.Path.read_text=R01_ORIGINAL_READ
