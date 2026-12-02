"""Observe typography in the certified WD-02 runtime without changing its oracles."""
import json
import pathlib

WD03 = pathlib.Path(__file__).resolve().parent
WD02 = WD03.parent / "wd02" / "runtime.py"
TYPE_CONTRACT = json.loads((WD03/"typography-contract.json").read_text(encoding="utf-8"))

def inspect_typography(page, full):
    result=page.evaluate("""async({contract,full})=>{
      await document.fonts.ready;
      const root=getComputedStyle(document.documentElement),rootSize=parseFloat(root.fontSize);
      const visible=el=>el.getClientRects().length>0&&getComputedStyle(el).visibility!=='hidden'&&getComputedStyle(el).display!=='none';
      function describe(el){
        const s=getComputedStyle(el),r=el.getBoundingClientRect();
        return {tag:el.tagName.toLowerCase(),className:el.getAttribute('class'),text:(el.innerText||el.getAttribute('aria-label')||'').trim().slice(0,160),
          family:s.fontFamily,size:parseFloat(s.fontSize),weight:s.fontWeight,lineHeight:parseFloat(s.lineHeight),tracking:parseFloat(s.letterSpacing)||0,
          width:r.width,height:r.height,clientWidth:el.clientWidth,scrollWidth:el.scrollWidth,
          clientHeight:el.clientHeight,scrollHeight:el.scrollHeight,overflowX:s.overflowX,overflowY:s.overflowY};
      }
      const route=location.pathname.replace(/\\/$/,'')||'/';
      const headings=Array.from(document.querySelectorAll('h1,h2,h3,h4,[role=heading]')).filter(visible).map(describe);
      const primary=Array.from(document.querySelectorAll('h1')).filter(el=>visible(el)&&el.textContent.trim()===contract.routes[route]).map(describe);
      const marked=Array.from(document.querySelectorAll('[data-wd-type=page-title]')).filter(visible).map(describe);
      const metadata=Array.from(document.querySelectorAll('.text-meta')).filter(visible).map(el=>({
        ...describe(el),badge:el.getAttribute('data-wd-meta-badge')==='true',
        sizeConflict:el.classList.contains('text-xs')
      }));
      const markedBadges=Array.from(document.querySelectorAll('[data-wd-meta-badge=true]')).filter(visible).map(el=>({
        ...describe(el),badge:true,sizeConflict:el.classList.contains('text-xs'),tokenPresent:el.classList.contains('text-meta')
      }));
      const compact=contract.icons.compactClasses;
      const icons=Array.from(document.querySelectorAll('svg.lucide')).filter(visible).map(el=>{
        const s=getComputedStyle(el),r=el.getBoundingClientRect(),attr=el.getAttribute('stroke-width');
        const isCompact=compact.some(c=>el.classList.contains(c));
        return {name:Array.from(el.classList).filter(c=>c.startsWith('lucide-')).join(' '),
          className:el.getAttribute('class'),width:r.width,height:r.height,cssWidth:parseFloat(s.width),cssHeight:parseFloat(s.height),
          attributeStroke:attr,stroke:parseFloat(s.strokeWidth),expectedStroke:attr==='2'?(isCompact?contract.icons.compactStroke:contract.icons.defaultStroke):null,
          viewBox:el.getAttribute('viewBox'),ariaHidden:el.getAttribute('aria-hidden')};
      });
      // Offscreen probe measures actual compiled CSS utilities; removed before leaving.
      // It is not a substitute for the real heading/metadata samples.
      const host=document.createElement('div');host.style.cssText='position:fixed;left:0;top:0;visibility:hidden;pointer-events:none';
      document.body.append(host);const scale={};
      try {for(const [name,pair] of Object.entries(contract.scale)){
        const el=document.createElement('span');el.className='text-'+name;el.textContent='Física — Δv 123';host.append(el);
        const s=getComputedStyle(el),size=parseFloat(s.fontSize),line=parseFloat(s.lineHeight);
        scale[name]={size,line,expectedSize:pair[0]*rootSize/16,expectedLine:pair[1]*rootSize/16,
          pass:Math.abs(size-pair[0]*rootSize/16)<.1&&Math.abs(line-pair[1]*rootSize/16)<.1};el.remove();
      }}finally{host.remove()}
      const [size,line]=innerWidth>=contract.pageTitle.breakpoint?contract.pageTitle.desktop:contract.pageTitle.mobile;
      const title=primary[0],expectedSize=size*rootSize/16;
      const headingPass=primary.length===1&&marked.length===1&&title&&Math.abs(title.size-expectedSize)<.1&&
        Math.abs(title.lineHeight-line*rootSize/16)<.1&&Number(title.weight)===contract.pageTitle.weight&&
        Math.abs(title.tracking-contract.pageTitle.trackingEm*expectedSize)<.1&&title.scrollWidth<=title.clientWidth+1;
      const normalizeFont=s=>s.replace(/["']/g,'').replace(/\\s+/g,'').toLowerCase();
      const familyPass=normalizeFont(getComputedStyle(document.body).fontFamily)===normalizeFont(contract.fontStack);
      const metaMetrics=m=>Math.abs(m.size-11*rootSize/16)<.1&&Math.abs(m.lineHeight-16*rootSize/16)<.1;
      const metadataPass=metadata.every(m=>metaMetrics(m)&&!m.sizeConflict);
      const badgePass=markedBadges.every(m=>metaMetrics(m)&&!m.sizeConflict&&m.tokenPresent&&Number(m.weight)===400)
        &&markedBadges.length===metadata.filter(m=>m.badge).length;
      const iconPass=icons.length>0&&icons.every(i=>i.expectedStroke===null||Math.abs(i.stroke-i.expectedStroke)<.01);
      const controls=Array.from(document.querySelectorAll('button,a,input,textarea,select,label,[role=combobox],[role=tab]')).filter(visible).map(describe);
      // Report clipping candidates rather than automatically failing intentional ellipses.
      const clipped=controls.filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+1).map(e=>({tag:e.tag,text:e.text,className:e.className,overflowX:e.overflowX,clientWidth:e.clientWidth,scrollWidth:e.scrollWidth}));
      return {route,full,rootSize,body:describe(document.body),fontStatus:document.fonts.status,familyPass,headings,primary,marked,metadata,scale,
        headingPass:!!headingPass,metadataPass,badgePass,markedBadges,iconPass,icons,controls,clipped,
        gate:!!(familyPass&&headingPass&&metadataPass&&badgePass&&iconPass&&Object.values(scale).every(x=>x.pass))};
    }""",{"contract":TYPE_CONTRACT,"full":full})
    return result

source=WD02.read_text(encoding="utf-8")
anchor='    result["gate"]=VARIANT=="baseline" or (result["token_match"] and result["contrast_pass"] and result["body_match"] and result["theme"]==theme)\n    return result'
if source.count(anchor)!=1:raise RuntimeError("Certified WD-02 adapter anchor changed")
source=source.replace(anchor,'    result["typography"]=inspect_typography(page,full)\n    result["gate"]=result["token_match"] and result["contrast_pass"] and result["body_match"] and result["theme"]==theme\n    return result')
# Reuse WD-02 path resolution/contract and every functional and dynamic-color oracle.
__file__=str(WD02)
exec(compile(source,str(WD02),"exec"),globals())
