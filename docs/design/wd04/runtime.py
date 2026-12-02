"""Add WD-04 composition observations to the unchanged WD-03/02/01 runtime."""
import pathlib
import json

WD04=pathlib.Path(__file__).resolve().parent
WD03_RUNTIME=WD04.parent/"wd03"/"runtime.py"
COMPOSITION=json.loads((WD04/"composition-contract.json").read_text(encoding="utf-8"))

def inspect_composition(page):
    return page.evaluate("""async contract=>{
      await document.fonts.ready;
      const route=location.pathname.replace(/\\/$/,'')||'/';
      const spec=contract.routes.find(x=>x.route===route);
      const rootSize=parseFloat(getComputedStyle(document.documentElement).fontSize);
      const unit=rootSize/contract.rootPx;
      const num=v=>Number.isFinite(parseFloat(v))?parseFloat(v):null;
      const eq=(v,w)=>v!==null&&Math.abs(v-w*unit)<.15;
      const visible=e=>e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none';
      const all=(scope,cls)=>Array.from(scope.querySelectorAll('[class]')).filter(e=>visible(e)&&e.getAttribute('class')===cls);
      const title=document.querySelector('[data-wd-type=page-title]');
      const result={route,rootSize,viewport:{width:innerWidth,height:innerHeight},tokens:{},regions:[],frame:null,header:null,inventory:[],gate:false};
      for(const n of contract.space){
        const name='--wd-space-'+n,raw=getComputedStyle(document.documentElement).getPropertyValue(name).trim();
        result.tokens[name]={raw,pass:raw.endsWith('rem')&&eq(num(raw)*rootSize,n)};
      }
      if(!spec||!title)return result;
      const parent=title.closest('main');
      if(!parent)return result;
      const candidates=[...all(parent,spec.next),...all(parent,spec.old)].filter(e=>e.contains(title));
      result.frameCount=candidates.length;
      if(candidates.length!==1)return result;
      const frame=candidates[0],isCandidate=frame.getAttribute('class')===spec.next;
      const box=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height,right:r.right,bottom:r.bottom}};
      function describe(e){
        const s=getComputedStyle(e),r=box(e);
        return {tag:e.tagName.toLowerCase(),className:e.getAttribute('class'),box:r,display:s.display,
          padding:[s.paddingTop,s.paddingRight,s.paddingBottom,s.paddingLeft].map(num),
          margin:[s.marginTop,s.marginRight,s.marginBottom,s.marginLeft].map(num),
          marginBottom:num(s.marginBottom),rowGap:num(s.rowGap),columnGap:num(s.columnGap),
          maxWidth:num(s.maxWidth),gridColumns:s.gridTemplateColumns,gridRows:s.gridTemplateRows,
          alignItems:s.alignItems,justifyContent:s.justifyContent,flexDirection:s.flexDirection,flexWrap:s.flexWrap,
          clientWidth:e.clientWidth,scrollWidth:e.scrollWidth,clientHeight:e.clientHeight,scrollHeight:e.scrollHeight,
          overflowX:s.overflowX,overflowY:s.overflowY};
      }
      const frameBox=describe(frame),parentBox=box(frame.parentElement);
      const left=frameBox.box.x-parentBox.x,right=parentBox.right-frameBox.box.right;
      const expectedBlock=innerWidth>=contract.frame.breakpoint?contract.frame.blockDesktop:contract.frame.blockMobile;
      const expectedWidth=Math.min(frame.parentElement.clientWidth,spec.max*unit);
      const framePass=eq(frameBox.padding[0],expectedBlock)&&eq(frameBox.padding[2],expectedBlock)
        &&eq(frameBox.padding[1],contract.frame.inline)&&eq(frameBox.padding[3],contract.frame.inline)
        &&eq(frameBox.maxWidth,spec.max)&&Math.abs(left-right)<=1&&Math.abs(frameBox.box.width-expectedWidth)<=1;
      result.frame={...frameBox,parentBox,leftSpace:left,rightSpace:right,expectedBlock,expectedWidth,pass:framePass,variant:isCandidate?'candidate':'baseline'};
      let header=null;
      if(spec.header){
        header=[...all(frame,spec.header[1]),...all(frame,spec.header[0])].find(e=>e.contains(title));
      }else{
        header=Array.from(frame.children).find(e=>e.contains(title));
      }
      if(header){
        let next=header.nextElementSibling;
        while(next&&!visible(next))next=next.nextElementSibling;
        const separation=next?box(next).y-box(header).bottom:null;
        result.header={...describe(header),separation,nextTag:next?.tagName.toLowerCase()||null,pass:eq(separation,contract.frame.headerSeparation)};
      }
      function gridInfo(el){
        const row=describe(el),children=Array.from(el.children).filter(visible).map(e=>({tag:e.tagName.toLowerCase(),box:box(e)}));
        let overlaps=[];
        for(let i=0;i<children.length;i++)for(let j=i+1;j<children.length;j++){
          const a=children[i].box,b=children[j].box;
          const x=Math.min(a.right,b.right)-Math.max(a.x,b.x),y=Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y);
          if(x>1&&y>1)overlaps.push({i,j,x,y});
        }
        return {...row,children,overlaps,trackCount:row.gridColumns==='none'?0:row.gridColumns.trim().split(/\\s+/).length,localOverflow:Math.max(0,row.scrollWidth-row.clientWidth)};
      }
      for(const r of spec.regions){
        const matches=[...all(frame,r.next),...all(frame,r.old)];
        const instances=matches.map(el=>{
          const row=r.property==='gap'?gridInfo(el):describe(el);
          const pass=r.property==='gap'?eq(row.rowGap,r.expected)&&eq(row.columnGap,r.expected)&&row.display==='grid':eq(row.marginBottom,r.expected);
          return {...row,pass,variant:el.getAttribute('class')===r.next?'candidate':'baseline'};
        });
        result.regions.push({id:r.id,property:r.property,expected:r.expected,instances,pass:instances.every(x=>x.pass)});
      }
      // Broad observation, not a blanket redesign gate: layout containers inside the frame.
      result.inventory=Array.from(frame.querySelectorAll('section,header,div,aside,article')).filter(e=>{
        if(!visible(e))return false;const d=getComputedStyle(e).display;
        return d==='grid'||d==='flex'||d==='inline-flex'||e.parentElement===frame||['SECTION','HEADER','ASIDE','ARTICLE'].includes(e.tagName);
      }).map(describe);
      result.gate=!!(isCandidate&&result.frame.pass&&result.header?.pass&&Object.values(result.tokens).every(x=>x.pass)
        &&result.regions.every(r=>r.pass&&r.instances.every(i=>i.variant==='candidate')));
      return result;
    }""",COMPOSITION)

source=WD03_RUNTIME.read_text(encoding="utf-8")
anchor='    return result\n\nsource=WD02.read_text'
if source.count(anchor)!=1:raise RuntimeError("Certified WD-03 adapter anchor changed")
source=source.replace(anchor,'    result["composition"]=inspect_composition(page)\n    return result\n\nsource=WD02.read_text')
__file__=str(WD03_RUNTIME)
exec(compile(source,str(WD03_RUNTIME),"exec"),globals())
