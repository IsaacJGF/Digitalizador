"""Package WD-06 evidence; fail the step when acceptance gates are unmet."""
import collections
import csv
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import zipfile

OUT=pathlib.Path(os.environ["WD_OUT"])
LOGS=OUT/"03-testes"
LOGS.mkdir(parents=True,exist_ok=True)
HERE=pathlib.Path(__file__).resolve().parent
BASE=os.environ["WD_BASE"]
HEAD=os.environ["GITHUB_SHA"]
ZIP=pathlib.Path(os.environ["WD_ZIP"])
def load(path):
    try:return json.loads(path.read_text(encoding="utf-8"))
    except (OSError,ValueError):return {}
def write(path,data):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):return subprocess.check_output(["git",*args],text=True)
diff=git("diff","--name-only",BASE,HEAD).splitlines()
contract=json.loads((HERE.parent/"wd03"/"typography-contract.json").read_text(encoding="utf-8"))
composition_contract=json.loads((HERE.parent/"wd04"/"composition-contract.json").read_text(encoding="utf-8"))
component_contract=json.loads((HERE.parent/"wd05"/"component-contract.json").read_text(encoding="utf-8"))
allowed_src={"src/components/AppLayout.tsx"}
allowed_docs={"docs/design/09-controle-cumulativo.md","docs/design/README.md"}
scope=all(p in allowed_src or p in allowed_docs or p.startswith("docs/design/wd06/") or p==".github/workflows/wd06-validation.yml" for p in diff)
(OUT/"diff.patch").write_text(git("diff","--binary",BASE,HEAD),encoding="utf-8")
for p in HERE.glob("*.md"):shutil.copy2(p,OUT/p.name)
shutil.copy2(HERE.parent/"wd02"/"palette-contract.json",OUT/"palette-contract.json")
for p in HERE.glob("*.json"):shutil.copy2(p,OUT/p.name)
for name in ("typography-contract.json","metadata-coverage-r01.json"):shutil.copy2(HERE.parent/"wd03"/name,OUT/name)
shutil.copy2(HERE.parent/"wd04"/"composition-contract.json",OUT/"composition-contract.json")
matrix=HERE.parent/"08-matriz-preservacao-funcional.csv"
with matrix.open(encoding="utf-8",newline="") as f:rows=list(csv.DictReader(f))
ids={r["id"] for r in rows}
def runtime(label):return load(OUT/label/"03-testes/fixture-audit.json")
before=runtime("baseline");after=runtime("candidate")
def index(r,kind,key):return {key(x):x for x in r.get(kind,[])}
key=lambda x:(x["route"],x["theme"],x["width"],x["height"])
b=index(before,"cases",key);a=index(after,"cases",key)
bf=index(before,"functional",lambda x:x["id"]);af=index(after,"functional",lambda x:x["id"])
def axe_nodes(row):
    return {(v["id"],json.dumps(n["target"],sort_keys=True)) for v in row.get("accessibility",{}).get("violations",[]) for n in v["nodes"]}
comparison=[]
for k in sorted(set(b)|set(a)):
    x,y=b.get(k,{}),a.get(k,{})
    bx,ay=x.get("screenshot"),y.get("screenshot")
    paths=[OUT/"baseline"/bx if bx else None,OUT/"candidate"/ay if ay else None]
    identical=sha(paths[0])==sha(paths[1]) if all(p and p.is_file() for p in paths) else None
    comparison.append({"route":k[0],"theme":k[1],"width":k[2],"height":k[3],
        "baseline":x.get("status","NOT_RUN"),"candidate":y.get("status","NOT_RUN"),
        "before":str(paths[0].relative_to(OUT)) if paths[0] else None,
        "after":str(paths[1].relative_to(OUT)) if paths[1] else None,
        "png_identical":identical,"baseline_metrics":x.get("metrics"),"candidate_metrics":y.get("metrics"),
        "palette_gate":y.get("palette",{}).get("gate",False),
        "new_axe_nodes":sorted(axe_nodes(y)-axe_nodes(x))})
write("03-testes/visual-comparison.json",comparison)
digitization=[]
def trace_evidence(r,label):
    path=r.get("screenshot")
    return bool(path and (OUT/label/path).is_file() and r.get("trace_complete") and r.get("state_changed")
                and r.get("stable") and r.get("capture_synchronized") and r.get("supported") and r.get("ratio") is not None
                and r.get("frame_count",0)>=5)
for k in sorted(set(b)|set(a)):
    if k[0]!="/":continue
    old_rows=b.get(k,{}).get("digitization_contrast",[])
    new_rows=a.get(k,{}).get("digitization_contrast",[])
    old_modes={(x["mode"],x["motion"]):x for x in old_rows}
    new_modes={(x["mode"],x["motion"]):x for x in new_rows}
    for motion in ("no-preference","reduce"):
      for mode in ("pdf","image"):
        x,y=old_modes.get((mode,motion),{}),new_modes.get((mode,motion),{})
        complete=trace_evidence(x,"baseline") and trace_evidence(y,"candidate") and len(old_rows)==len(new_rows)==4
        digitization.append({"theme":k[1],"width":k[2],"height":k[3],"mode":mode,"motion":motion,"baseline":x,"candidate":y,
          "evidence_complete":complete,"gate":bool(complete and y.get("candidate_gate"))})
write("03-testes/digitization-contrast-comparison.json",digitization)
func=[{"id":k,"baseline":bf.get(k,{}).get("status","NOT_RUN"),"candidate":af.get(k,{}).get("status","NOT_RUN"),
       "same_oracle":bf.get(k,{}).get("test")==af.get(k,{}).get("test"),
       "before_evidence":bf.get(k,{}).get("screenshot"),"after_evidence":af.get(k,{}).get("screenshot")} for k in sorted(set(bf)|set(af))]
write("03-testes/functional-comparison.json",func)
# Preserve the certified WD-01 classification; do not promote by inference.
for row in rows:
    id=row["id"]
    row["wd06_baseline_scenario"]=bf.get(id,{}).get("status","NOT_RUN")
    row["wd06_candidate_scenario"]=af.get(id,{}).get("status","NOT_RUN")
    row["wd06_evidence"]=("candidate/"+af[id]["screenshot"]) if id in af and af[id].get("screenshot") else ""
with (OUT/"matriz-wd06.csv").open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
tech=load(LOGS/"technical.json")
def diagnostics(label):
    p=LOGS/f"lint-{label}.txt"
    result=collections.Counter();current=None
    if not p.is_file():return result
    for line in p.read_text(encoding="utf-8",errors="replace").splitlines():
        if line.startswith("/") and "/src/" in line:
            current="src/"+line.split("/src/",1)[1]
        elif line.startswith("/") and "/docs/" in line:
            current="docs/"+line.split("/docs/",1)[1]
        elif line.startswith("/") and "/"+label+"/" in line:
            current=line.split("/"+label+"/",1)[1]
        m=re.match(r"\s*\d+:\d+\s+(error|warning)\s+.*?\s{2,}([\w@/-]+)\s*$",line)
        if m:result[(current or "unknown",m[1],m[2])]+=1
    return result
old,new=diagnostics("baseline"),diagnostics("wd01")
added=new-old
def serial(c):return [{"file":k[0],"severity":k[1],"rule":k[2],"count":v} for k,v in sorted(c.items())]
write("03-testes/lint-comparison.json",{"baseline":serial(old),"candidate":serial(new),"added":serial(added),"note":"File/rule/severity counts, not exact diagnostic identity. Inspect full logs; old lint failures remain."})
technical_ok=all(tech.get("runs",{}).get(label,{}).get("install",{}).get("status")=="PASS" and all(tech.get("runs",{}).get(label,{}).get("commands",{}).get(k,{}).get("status")=="PASS" for k in ["build","typecheck","testes"]) for label in ["baseline","wd01"])
prototype=load(LOGS/"prototype-audit.json")
# Preserve WD-02's full regression suite and add typography-specific evidence.
type_comparison=[]
def type_data(row):return row.get("palette",{}).get("typography",{})
def icon_signature(x):
    return (x.get("name"),x.get("viewBox"),x.get("attributeStroke"),x.get("ariaHidden"))
def icon_geometry(x):
    return (icon_signature(x),round(x.get("width",0),1),round(x.get("height",0),1))
def resting_skip(x):
    classes=(x.get("className") or "").split()
    return x.get("tag")=="a" and x.get("text")=="Pular para o conteúdo principal" and "sr-only" in classes and "focus:not-sr-only" in classes and x.get("clientWidth")==1
def clip_key(x):return (x.get("tag"),x.get("text"))
for k in sorted(set(b)|set(a)):
    x,y=b.get(k,{}),a.get(k,{})
    u,v=type_data(x),type_data(y)
    old_icons=collections.Counter(icon_signature(i) for i in u.get("icons",[]) if not i.get("navigation"))
    new_icons=collections.Counter(icon_signature(i) for i in v.get("icons",[]) if not i.get("navigation"))
    old_geo=collections.Counter(icon_geometry(i) for i in u.get("icons",[]) if not i.get("navigation"))
    new_geo=collections.Counter(icon_geometry(i) for i in v.get("icons",[]) if not i.get("navigation"))
    old_clip={clip_key(i) for i in u.get("clipped",[]) if not i.get("navigation") and not resting_skip(i)}
    new_clip=[i for i in v.get("clipped",[]) if not i.get("navigation") and not resting_skip(i) if clip_key(i) not in old_clip]
    old_over=(x.get("metrics") or {}).get("documentWidth",0)-(x.get("metrics") or {}).get("viewport",0)
    new_over=(y.get("metrics") or {}).get("documentWidth",0)-(y.get("metrics") or {}).get("viewport",0)
    type_comparison.append({"route":k[0],"theme":k[1],"width":k[2],"height":k[3],
        "baseline":u,"candidate":v,"icon_identity_equal":bool(old_icons and old_icons==new_icons),
        "icon_geometry_equal":bool(old_geo and old_geo==new_geo),
        "new_clipping_candidates":new_clip,"baseline_overflow_px":max(0,old_over),"candidate_overflow_px":max(0,new_over),
        "overflow_not_worse":bool(u and v and max(0,new_over)<=max(0,old_over)+1),
        "palette_both":bool(x.get("palette",{}).get("gate") and y.get("palette",{}).get("gate"))})
write("03-testes/typography-icon-comparison.json",type_comparison)
# Include typography of specific functional states; all original scenario results remain unmodified.
states=[]
for id in sorted(set(bf)|set(af)):
    old={x["label"]:x.get("observations",{}).get("typography",{}) for x in bf.get(id,{}).get("color_states",[])}
    new={x["label"]:x.get("observations",{}).get("typography",{}) for x in af.get(id,{}).get("color_states",[])}
    for label in sorted(set(old)|set(new)):
        states.append({"id":id,"label":label,"baseline":old.get(label),"candidate":new.get(label)})
# Reuse the observed fixture coverage of the initial, failed execution.
# Missing metadata, missing state labels, or an empty measurement cannot pass.
coverage=json.loads((HERE.parent/"wd03"/"metadata-coverage-r01.json").read_text(encoding="utf-8"))
expected_states={(x["id"],x["label"]):x for x in coverage["states"]}
def baseline_expected(v):
    v=v or {}
    return {"metadata":len(v.get("metadata",[])),"badges":len(v.get("markedBadges",[]))}
def metadata_audit(v,expected):
    v=v or {}
    metadata=v.get("metadata",[])
    badges=v.get("markedBadges",[])
    root=v.get("rootSize",16)
    def metrics(m):
        return abs((m.get("size") or 0)-11*root/16)<.1 and abs((m.get("lineHeight") or 0)-16*root/16)<.1
    meta_bad=[m for m in metadata if not metrics(m) or m.get("sizeConflict") or "text-meta" not in (m.get("className") or "").split()]
    badge_bad=[m for m in badges if not metrics(m) or m.get("sizeConflict") or not m.get("tokenPresent") or str(m.get("weight"))!="400"]
    actual={"metadata":len(metadata),"badges":len(badges)}
    expected_counts={k:expected[k] for k in ("metadata","badges")} if expected else None
    return {"expected":expected_counts,"actual":actual,"metadata_failures":meta_bad,"badge_failures":badge_bad,
        "coverage_pass":expected_counts==actual and len(metadata)>0,
        "pass":bool(v and expected_counts==actual and len(metadata)>0 and not meta_bad and not badge_bad and v.get("metadataPass") and v.get("badgePass"))}
for x in type_comparison:
    x["metadata_audit"]=metadata_audit(x["candidate"],baseline_expected(x["baseline"]))
write("03-testes/typography-icon-comparison.json",type_comparison)
for x in states:
    u,v=x["baseline"] or {},x["candidate"] or {}
    expected=baseline_expected(u) if (x["id"],x["label"]) in expected_states else None
    x["metadata_audit"]=metadata_audit(v,expected)
    old_clip=collections.Counter(clip_key(i) for i in u.get("clipped",[]) if not i.get("navigation") and not resting_skip(i))
    new_clip=collections.Counter(clip_key(i) for i in v.get("clipped",[]) if not i.get("navigation") and not resting_skip(i))
    x["new_clipping_candidates"]=[{"tag":k[0],"text":k[1],"count":n} for k,n in (new_clip-old_clip).items()]
    x["checks"]={
        "observations_present":bool(u and v),
        "route_preserved":bool(u and v and u.get("route")==v.get("route")),
        "font":bool(v.get("familyPass") and v.get("fontStatus")=="loaded"),
        "scale":len(v.get("scale",{}))==len(contract["scale"]) and all(i.get("pass") for i in v.get("scale",{}).values()),
        "heading":bool(v.get("headingPass")),
        "metadata":x["metadata_audit"]["pass"],
        "icons":bool(v.get("iconPass") and v.get("icons")),
        "no_new_clipping":not x["new_clipping_candidates"],
    }
    x["status"]="PASS" if all(x["checks"].values()) else "FAIL"
write("03-testes/typography-specific-states.json",states)
write("03-testes/metadata-coverage-audit.json",{
    "source":coverage,
    "basic":[{"route":x["route"],"theme":x["theme"],"width":x["width"],"height":x["height"],**x["metadata_audit"]} for x in type_comparison],
    "states":[{"id":x["id"],"label":x["label"],"status":x["status"],"checks":x["checks"],**x["metadata_audit"]} for x in states]})
def palette_declarations(sha):
    css=git("show",sha+":src/styles.css")
    return [line.strip() for line in css.splitlines() if re.match(r"\s*--(?:color-.*|background|foreground|card(?:-foreground)?|popover(?:-foreground)?|navigation|primary(?:-foreground)?|secondary(?:-foreground)?|muted(?:-foreground)?|accent(?:-foreground)?|destructive(?:-foreground)?|success(?:-foreground)?|warning|info|(?:warning|success|danger|info)-surface|border|input|ring|heatmap-strong|chart-\d|group-\d-surface):",line)]
# Strict comparison of real page boxes and selected composition regions.
layout_pairs=[]
def layout_compare(u,v,route,full):
    old=u.get("composition",{}) if u else {}
    new=v.get("composition",{}) if v else {}
    spec=next((x for x in composition_contract["routes"] if x["route"]==route),None)
    old_regions={r["id"]:r for r in old.get("regions",[])}
    new_regions={r["id"]:r for r in new.get("regions",[])}
    rows=[]
    for expected in (spec or {}).get("regions",[]):
        k=expected["id"]
        a1=old_regions.get(k,{}).get("instances",[])
        b1=new_regions.get(k,{}).get("instances",[])
        # All specified regions must appear in the prepared basic flow. States can
        # legitimately hide a region, but counts must match the baseline.
        coverage_ok=len(a1)==len(b1) and (not full or len(a1)>0)
        instance_checks=[]
        for x,y in zip(a1,b1):
            cx=x.get("children",[])
            cy=y.get("children",[])
            same_structure=(x.get("display")==y.get("display") and
                x.get("trackCount")==y.get("trackCount") and
                [i["tag"] for i in cx]==[i["tag"] for i in cy] and
                all(x.get(z)==y.get(z) for z in ("alignItems","justifyContent","flexDirection","flexWrap")))
            old_overlaps={(i["i"],i["j"]):i for i in x.get("overlaps",[])}
            new_overlaps=[i for i in y.get("overlaps",[]) if
                (i["i"],i["j"]) not in old_overlaps or
                i["x"]>old_overlaps[(i["i"],i["j"])]["x"]+1 or
                i["y"]>old_overlaps[(i["i"],i["j"])]["y"]+1]
            instance_checks.append({"structure_preserved":same_structure,"new_or_worse_overlaps":new_overlaps,
                "overflow_not_worse":y.get("localOverflow",0)<=x.get("localOverflow",0)+1,
                "candidate_contract":bool(y.get("pass"))})
        rows.append({"id":k,"baseline_count":len(a1),"candidate_count":len(b1),"coverage_pass":coverage_ok,
            "instances":instance_checks,"pass":coverage_ok and all(z["structure_preserved"] and
                not z["new_or_worse_overlaps"] and z["overflow_not_worse"] and z["candidate_contract"] for z in instance_checks)})
    old_frame=old.get("frame") or {}
    new_frame=new.get("frame") or {}
    frame_identity=bool(old_frame and new_frame and old.get("frameCount")==new.get("frameCount")==1 and
        old_frame.get("maxWidth")==new_frame.get("maxWidth") and old_frame.get("tag")==new_frame.get("tag") and
        old_frame.get("display")==new_frame.get("display"))
    return {"route":route,"baseline":old,"candidate":new,"frame_identity":frame_identity,
        "contract_pass":bool(old and new and new.get("gate") and frame_identity),
        "regions":rows,"regions_pass":bool(spec and set(old_regions)==set(new_regions)=={x["id"] for x in spec["regions"]} and all(x["pass"] for x in rows)),
        "root_overflow_not_worse":bool(old_frame and new_frame and
           max(0,new_frame["scrollWidth"]-new_frame["clientWidth"])<=max(0,old_frame["scrollWidth"]-old_frame["clientWidth"])+1)}
for x in type_comparison:
    y=layout_compare(x["baseline"],x["candidate"],x["route"],True)
    y.update(theme=x["theme"],width=x["width"],height=x["height"])
    layout_pairs.append(y)
state_layout=[]
for x in states:
    u,v=x["baseline"] or {},x["candidate"] or {}
    y=layout_compare(u,v,v.get("route"),False)
    y.update(id=x["id"],label=x["label"])
    state_layout.append(y)
write("03-testes/composition-comparison.json",layout_pairs)
write("03-testes/composition-specific-states.json",state_layout)
def typography_preserved(u,v,expected):
    if not u or not v:return False
    def text_signature(x):
        return (x.get("tag"),x.get("text"),x.get("family"),x.get("size"),x.get("weight"),x.get("lineHeight"),x.get("tracking"))
    return bool(u.get("gate") and v.get("gate") and u.get("fontStatus")==v.get("fontStatus")=="loaded"
        and metadata_audit(u,expected)["pass"] and metadata_audit(v,expected)["pass"]
        and all(collections.Counter(text_signature(i) for i in u.get(k,[]))==collections.Counter(text_signature(i) for i in v.get(k,[])) for k in ("primary","metadata"))
        and collections.Counter(icon_geometry(i)+(i.get("stroke"),) for i in u.get("icons",[]) if not i.get("navigation"))==
            collections.Counter(icon_geometry(i)+(i.get("stroke"),) for i in v.get("icons",[]) if not i.get("navigation")))
def theme_signature(x):
    v=x["candidate"]
    frame=v.get("frame") or {}
    return (frame.get("padding"),frame.get("maxWidth"),frame.get("box",{}).get("width"),
        (v.get("header") or {}).get("separation"),
        [(r["id"],[(i.get("rowGap"),i.get("columnGap"),i.get("marginBottom"),i.get("trackCount")) for i in r["instances"]]) for r in v.get("regions",[])])
layout_index={(x["route"],x["theme"],x["width"],x["height"]):x for x in layout_pairs}
# Component probe is separate from the certified real-route oracles.
probes={label:load(OUT/label/"03-testes/component-probe.json") for label in ("baseline","candidate")}
expected_probe_keys={(theme,w,h) for theme in component_contract["themes"] for w,h in component_contract["viewports"]}
probe_keys=lambda r:{(x.get("theme"),x.get("width"),x.get("height")) for x in r.get("cases",[])}
expected_checks={"style:button-"+v for v in component_contract["buttonVariants"]}|{"style:badge-"+v for v in component_contract["badgeVariants"]}|{"focus:"+n for n in ("button-default","input","textarea","select","check","radio-a","switch")}|{"invalid:"+n for n in ("invalid-input","invalid-textarea","invalid-select")}|{"disabled:"+n for n in ("disabled","disabled-input","disabled-select","disabled-check","disabled-radio","disabled-switch")}|{"busy","metadata"}|{"interaction:"+n for n in ("button","fields","select","catalog","checkbox","radio","switch")}
expected_checks|={"style:semantic-"+v for v in ("success","warning","info")}|{"style:active-"+n for n in ("button-default","button-destructive")}|{"style:hover-"+n for n in ("check","radio-a","switch")}|{"interaction:reverse-focus","interaction:select-keyboard"}
old_probe={(x["theme"],x["width"],x["height"]):x for x in probes["baseline"].get("cases",[])}
new_probe={(x["theme"],x["width"],x["height"]):x for x in probes["candidate"].get("cases",[])}
component_pairs=[]
def axe_set(row):
    return {(v["id"],json.dumps(n["target"],sort_keys=True)) for v in row.get("axe",{}).get("violations",[]) for n in v["nodes"]}
for k in sorted(expected_probe_keys):
    u,v=old_probe.get(k,{}),new_probe.get(k,{})
    old_m=u.get("measurements",{});new_m=v.get("measurements",{})
    common=[n+":default" for n in ["button-"+s for s in component_contract["buttonVariants"]]+["size-"+s for s in component_contract["buttonSizes"]]+["badge-"+s for s in ("default","secondary","destructive","outline")]+["card","meta-badge","input","textarea","select","invalid-input","invalid-textarea","invalid-select","disabled","disabled-input","disabled-select","disabled-check","disabled-radio","disabled-switch","busy","check","mixed","radio-a","radio-b","switch"]]
    dims=[{"key":n,"pass":bool(n in old_m and n in new_m and all(abs(old_m[n][z]-new_m[n][z])<.15 for z in ("width","height","fontSize","lineHeight")) and old_m[n]["weight"]==new_m[n]["weight"])} for n in common]
    card_shadow_pass=bool(old_m.get("card:default",{}).get("shadow") and old_m.get("card:default",{}).get("shadow")==new_m.get("card:default",{}).get("shadow"))
    evidence=all(len(x.get("screenshots",[]))==4 and all((OUT/label/path).is_file() for path in x["screenshots"]) for label,x in (("baseline",u),("candidate",v)))
    component_pairs.append({"theme":k[0],"width":k[1],"height":k[2],"baseline":u,"candidate":v,"dimensions":dims,
        "geometry_pass":all(x["pass"] for x in dims) and card_shadow_pass,"card_shadow_equal":card_shadow_pass,"evidence":evidence,
        "coverage":bool(u.get("complete") and v.get("complete") and set(u.get("checks",{}))==set(v.get("checks",{}))==expected_checks),
        "new_axe_nodes":sorted(axe_set(v)-axe_set(u))})
def controlled_warnings(row):
    return [x for x in row.get("console_diagnostics",[]) if "controlled" in x.get("text","").lower() and "uncontrolled" in x.get("text","").lower()]
select_diagnostics={"baseline_f019":controlled_warnings(bf.get("F019",{})),"candidate_f019":controlled_warnings(af.get("F019",{})),
    "baseline_all":sum(len(controlled_warnings(x)) for x in bf.values()),"candidate_all":sum(len(controlled_warnings(x)) for x in af.values())}
write("03-testes/component-comparison.json",component_pairs)
write("03-testes/select-controlled-diagnostics.json",select_diagnostics)
def candidate_checks(prefixes):
    return len(component_pairs)==4 and all(x["coverage"] and all(v["pass"] for k,v in x["candidate"]["checks"].items() if any(k.startswith(p) for p in prefixes)) for x in component_pairs)
# R01: state capture readiness and actual async Word transition. No gate removed.
def readiness(report):
    return {x["path"]:x for x in report.get("wd05_capture_readiness",[])}
ready_b,ready_a=readiness(before),readiness(after)
special_paths=("04-preservacao-funcional/cenarios/F049.png","04-preservacao-funcional/cenarios/F127.png","02-evidencias-visuais/estados-especificos/F127__editor-hierarquia.png")
def same_scroll(x,y):
    def norm(seq):
        return [{**item,"id":"radix" if re.fullmatch(r"radix-_r_[a-z0-9]+_",item.get("id","")) else item.get("id")} for item in seq]
    return bool(x and y and norm(x)==norm(y))
sample={"id":"radix-_r_6_","top":40,"height":120,"extent":600,"role":"dialog","index":2,"tag":"DIV"}
scroll_test=same_scroll([sample],[{**sample,"id":"radix-_r_9_"}]) and all(not same_scroll([sample],[{**sample,k:v}]) for k,v in (("index",3),("role","region"),("id","other"),("top",41),("height",121),("extent",601)))
sync_rows=[]
for path in special_paths:
    u,v=ready_b.get(path,{}),ready_a.get(path,{})
    x=(u.get("samples") or [{}])[-1];y=(v.get("samples") or [{}])[-1]
    ok=bool(u.get("stable") and v.get("stable") and x.get("date")==y.get("date")=="2026-12-02T12:00:00.000Z" and x.get("scroll")==y.get("scroll"))
    if "F049" in path:
        ok=ok and all(z.get("edit") and z["edit"]["disabled"] is False and z["edit"]["opacity"]=="1" and z["dialogs"]==0 for z in (x,y))
    if "F127" in path:
        ok=ok and bool(x.get("trigger") and y.get("trigger")) and all(abs(i-j)<=2 for i,j in zip(x["trigger"],y["trigger"])) and same_scroll(x.get("ancestorScroll"),y.get("ancestorScroll")) and x.get("active")==y.get("active")
        if "__editor-hierarquia" in path:ok=ok and bool(x.get("option") and y.get("option")) and all(abs(i-j)<=2 for i,j in zip(x["option"],y["option"]))
    sync_rows.append({"path":path,"baseline":u,"candidate":v,"pass":bool(ok)})
clock_ok=bool(ready_a and ready_b and all(x.get("samples") and x["samples"][-1].get("date")=="2026-12-02T12:00:00.000Z" for r in (ready_b,ready_a) for x in r.values()))
sync_ok=clock_ok and all(x["pass"] for x in sync_rows)
write("03-testes/capture-readiness-comparison.json",{"clock_pass":clock_ok,"pairs":sync_rows,"pass":sync_ok})
def word_trace(r):
    return r.get("04-preservacao-funcional/cenarios/F084.png",{}).get("word_trace",[])
def word_pass(trace,candidate):
    values=[i["state"] for i in trace]
    def idle(x):return x["disabled"] is False and "Gerar Word" in x["text"] and (x["busy"]=="false" if candidate else x["busy"] is None)
    def working(x):return x["disabled"] is True and "Gerando" in x["text"] and (x["busy"]=="true" if candidate else x["busy"] is None)
    return any(idle(x) and any(working(y) and any(idle(z) for z in values[j+1:]) for j,y in enumerate(values) if j>i) for i,x in enumerate(values))
word={"baseline":word_trace(ready_b),"candidate":word_trace(ready_a)}
word["pass"]=word_pass(word["baseline"],True) and word_pass(word["candidate"],True)
write("03-testes/word-async-transition.json",word)
# Navigation evidence and contract; baseline intentionally lacks drawer.
nav_keys={(t,w,h) for t in ("light","dark") for w,h in ((1920,1080),(1440,900),(1366,768),(768,1024),(390,844))}
nav_old=index(before,"wd06_navigation_lab",lambda x:(x["theme"],x["width"],x["height"]))
nav_new=index(after,"wd06_navigation_lab",lambda x:(x["theme"],x["width"],x["height"]))
nav_required={"header_reflow","responsive_navigation","header_targets","header_icon_geometry","header_contrast","skip_keyboard","skip_destination","trigger_keyboard","focus_indicator","expanded","six_routes","drawer_reflow","drawer_targets","drawer_icons","drawer_contrast","active_initial","modal_semantics","focus_trapped","axe_drawer","escape_restore","close_button","outside_close","navigation_all_routes","draft_parent","no_react_diagnostics"}
def nav_case(key,row):
    required=nav_required|({"desktop_review_direct","desktop_review_route"} if key[1]>=1280 else set())
    return bool(row.get("status")=="PASS" and required==set(row.get("checks",{})) and all(row["checks"].values()) and len(row.get("screenshots",[]))==3 and all((OUT/"candidate"/p).is_file() for p in row["screenshots"]))
def all_route_nav(row):
    nav=row.get("wd06_navigation") or {}
    header=nav.get("header") or {}
    w=row.get("width",0)
    controls=header.get("controls",[])
    navs=header.get("navs",[])
    return bool(controls and header["scrollWidth"]<=header["clientWidth"]+1 and len(navs)==(1 if w>=1280 else 0)
        and all(n["scrollWidth"]<=n["clientWidth"]+1 for n in navs)
        and all(abs(i["box"]["w"]-i["box"]["h"])<=.5 and i["box"]["w"]>=15.5 for c in controls for i in c["icons"])
        and all((c["ratio"] or 0)>=(4.5 if c["text"] else 3) for c in controls))
nav_report=[{"theme":k[0],"width":k[1],"height":k[2],"baseline":nav_old.get(k,{}),"candidate":nav_new.get(k,{}),"pass":nav_case(k,nav_new.get(k,{}))} for k in sorted(nav_keys)]
write("03-testes/navigation-comparison.json",nav_report)
write("03-testes/navigation-all-routes.json",[{"route":k[0],"theme":k[1],"width":k[2],"height":k[3],"baseline":b.get(k,{}).get("wd06_navigation"),"candidate":a.get(k,{}).get("wd06_navigation"),"pass":all_route_nav(a.get(k,{}))} for k in sorted(set(a)|set(b))])
def review_contract(r):
    c=r.get("wd06_contracts",{})
    return set(c)=={"seed","pagination","filters","write_read","conflict","reset"} and all(c.values())
def diagnostics_r01(r):
    bad=[e for e in r.get("fixture_requests",[]) if e["status"]>=400 and not (
        (e["case_id"]=="CONTRACT-R05" and e["status"]==400) or
        (e["case_id"]=="WD06-CONTRACT" and e["resource"]=="rpc/save_review_checklist" and e["status"]==409))]
    errors=[(f["id"],m) for f in r.get("functional",[]) for m in f.get("console_diagnostics",[]) if m["type"]=="error"]
    return {"http":bad,"console":errors}
diagnostic_rows=[diagnostics_r01(r) for r in (before,after)]
write("03-testes/retest-diagnostics.json",diagnostic_rows)
checks={
"responsive_boundary":{(x["theme"],x["width"]) for x in after.get("boundary",[]) if x.get("pass") and (OUT/"candidate"/x["capture"]).is_file()}=={(t,w) for t in ("light","dark") for w in (1279,1280)},
"review_http_extensions":all(review_contract(r) for r in (before,after)),
"review_data_and_console":set(nav_new)==nav_keys and all(x.get("review_loaded") and x.get("console_errors")==[] for x in nav_new.values()) and not any(d["http"] or d["console"] for d in diagnostic_rows),
"skip_focus_visible":set(nav_new)==nav_keys and all(x.get("skip_focus",{}).get("visible") and x.get("skip_capture") and (OUT/"candidate"/x["skip_capture"]).is_file() for x in nav_new.values()),
"modal_background_and_aria":set(nav_new)==nav_keys and all(x.get("modal_audit")==dict(names=True,controls=True,blocked=True,focused=True) for x in nav_new.values()),
"scroll_comparator_controls":scroll_test,
"navigation_baseline_coverage":set(nav_old)==nav_keys and all(x.get("status")=="BASELINE_NO_DRAWER" and len(x.get("screenshots",[]))==1 and all((OUT/"baseline"/p).is_file() for p in x["screenshots"]) for x in nav_old.values()),
"navigation_lab":set(nav_new)==nav_keys and all(x["pass"] for x in nav_report),
"navigation_all_routes":len(a)==70 and all(all_route_nav(x) for x in a.values()),
"scope":scope,"technical":technical_ok,"lint_no_added_diagnostics":bool(old and new and not added),
"baseline_identity":before.get("sha")==BASE and before.get("executed_archive")=="baseline",
"candidate_identity":after.get("sha")==HEAD and after.get("executed_archive")=="wd01",
"both_runtime":before.get("status")==after.get("status")=="PASS",
"both_network_isolation":all(r.get("network_isolation",{}).get("pass") and r.get("adapter_restored") for r in (before,after)),
"both_contracts":all(r.get("fixture_contract",{}).get("status")=="PASS" and len(r.get("fixture_contract",{}).get("cases",[]))==6 for r in (before,after)),
"functional":len(func)==71 and len(bf)==len(af)==71 and set(af).issubset(ids) and all(x["baseline"]==x["candidate"]=="PASS" and x["same_oracle"] for x in func),
"visual":sync_ok and len(comparison)==70 and len(b)==len(a)==70 and all(x["baseline"]==x["candidate"]=="PASS" and x["png_identical"] is not None and x["palette_gate"] for x in comparison),
"no_new_overflow":len(comparison)==70 and all(not (x.get("candidate_metrics") or {}).get("horizontalOverflow") or (x.get("baseline_metrics") or {}).get("horizontalOverflow") for x in comparison),
"axe_no_new_nodes":len(comparison)==70 and sum("accessibility" in r for r in a.values())==14 and sum("accessibility" in r for r in b.values())==14 and not any(x["new_axe_nodes"] for x in comparison),
"digitization_description_contrast":len(digitization)==40 and len({(x["theme"],x["width"],x["height"],x["mode"],x["motion"]) for x in digitization})==40 and all(x["gate"] for x in digitization),
"palette_preserved":palette_declarations(BASE)==palette_declarations(HEAD) and len(type_comparison)==70 and all(x["palette_both"] for x in type_comparison),
"dynamic_contrast_preserved_both":len(digitization)==40 and all(x["baseline"].get("candidate_gate") and x["candidate"].get("candidate_gate") for x in digitization),
"typography_contract":len(type_comparison)==70 and all(x["baseline"].get("primary") and x["candidate"].get("gate") and x["metadata_audit"]["pass"] for x in type_comparison) and sum(x["metadata_audit"]["actual"]["metadata"] for x in type_comparison)==sum(baseline_expected(x["baseline"])["metadata"] for x in type_comparison) and sum(x["metadata_audit"]["actual"]["badges"] for x in type_comparison)==sum(baseline_expected(x["baseline"])["badges"] for x in type_comparison),
"icon_identity_and_geometry":len(type_comparison)==70 and all(x["icon_identity_equal"] and x["icon_geometry_equal"] and x["candidate"].get("iconPass") for x in type_comparison),
"typography_overflow":len(type_comparison)==70 and all(x["overflow_not_worse"] and not x["new_clipping_candidates"] for x in type_comparison),
"typography_specific_states":len(states)==len(expected_states)==40 and {(x["id"],x["label"]) for x in states}==set(expected_states) and all(x["status"]=="PASS" for x in states) and sum(x["metadata_audit"]["actual"]["metadata"] for x in states)==sum(baseline_expected(x["baseline"])["metadata"] for x in states) and sum(x["metadata_audit"]["actual"]["badges"] for x in states)==sum(baseline_expected(x["baseline"])["badges"] for x in states),
"composition_frame_and_scale":len(layout_pairs)==70 and all(x["contract_pass"] for x in layout_pairs),
"composition_region_coverage":len(layout_pairs)==70 and all(x["regions_pass"] for x in layout_pairs),
"composition_local_overflow":len(layout_pairs)==70 and all(x["root_overflow_not_worse"] for x in layout_pairs),
"composition_specific_states":len(state_layout)==40 and all(x["contract_pass"] and x["regions_pass"] and x["root_overflow_not_worse"] for x in state_layout),
"composition_theme_consistency":len(layout_index)==70 and all(theme_signature(x)==theme_signature(layout_index.get((x["route"],"dark",x["width"],x["height"]),{"candidate":{}})) for x in layout_pairs if x["theme"]=="light"),
"certified_typography_both":len(type_comparison)==70 and len(states)==40 and all(typography_preserved(x["baseline"],x["candidate"],baseline_expected(x["baseline"])) for x in type_comparison) and all(typography_preserved(x["baseline"],x["candidate"],baseline_expected(x["baseline"])) for x in states),
"component_probe_coverage":all(r.get("complete") and probe_keys(r)==expected_probe_keys and len(r.get("cases",[]))==4 for r in probes.values()) and all(x["coverage"] and x["evidence"] for x in component_pairs),
"component_geometry":len(component_pairs)==4 and all(x["geometry_pass"] for x in component_pairs),
"component_visual_states":candidate_checks(("style:","focus:","invalid:","disabled:","busy","metadata")),
"component_interactions":word["pass"] and candidate_checks(("interaction:",)) and all(not x["candidate"].get("errors") for x in component_pairs),
"component_accessibility":len(component_pairs)==4 and all(x["coverage"] and "axe" in x["candidate"] and not x["new_axe_nodes"] for x in component_pairs),
"select_controlled_transition":bf.get("F019",{}).get("status")==af.get("F019",{}).get("status")=="PASS" and not select_diagnostics["candidate_f019"] and candidate_checks(("interaction:catalog",)) and all(not x["candidate"].get("controlled_warnings") for x in component_pairs),
"component_isolation":all(r.get("isolation",{}).get("pass") and r.get("restored") and r.get("sha")==sha for r,sha in ((probes["baseline"],BASE),(probes["candidate"],HEAD))),
"matrix":len(rows)==len(ids)==128,
"prototypes":prototype.get("status")=="PASS" and len(prototype.get("cases",[]))==150,
}
report={"baseline":BASE,"head":HEAD,"run":os.environ.get("GITHUB_RUN_ID"),"checks":checks,"status":"PASS" if all(checks.values()) else "PARTIAL",
        "changed_files":diff,"navigation_counts":{"expected":len(nav_keys),"baseline_observed":len(nav_old),"candidate_passed":sum(x["pass"] for x in nav_report),"candidate_checks":sum(len(x.get("checks",{})) for x in nav_new.values()),"candidate_checks_passed":sum(sum(x.get("checks",{}).values()) for x in nav_new.values())},"functional_counts":{"baseline":dict(collections.Counter(x["status"] for x in bf.values())),"candidate":dict(collections.Counter(x["status"] for x in af.values()))},
        "digitization_contrast_counts":{"pairs":len(digitization),"passed":sum(x["gate"] for x in digitization),"stable_final_pass":sum(x["candidate"].get("status")=="PASS" for x in digitization),"transient_pass":sum(x["candidate"].get("transition_status")=="PASS" for x in digitization),"synchronized_pairs":sum(x["evidence_complete"] for x in digitization)},
        "typography_counts":{"pairs":len(type_comparison),"title_pass":sum(x["candidate"].get("headingPass",False) for x in type_comparison),"icon_geometry_equal":sum(x["icon_geometry_equal"] for x in type_comparison),"specific_states":len(states),"specific_states_pass":sum(x["status"]=="PASS" for x in states),"metadata_basic_pass":sum(x["metadata_audit"]["pass"] for x in type_comparison),"metadata_basic_count":sum(x["metadata_audit"]["actual"]["metadata"] for x in type_comparison),"metadata_state_count":sum(x["metadata_audit"]["actual"]["metadata"] for x in states),"metadata_badge_count":sum(x["metadata_audit"]["actual"]["badges"] for x in type_comparison+states),"new_clipping_candidates":sum(len(x["new_clipping_candidates"]) for x in type_comparison)},
        "composition_counts":{"pairs":len(layout_pairs),"frame_pass":sum(x["contract_pass"] for x in layout_pairs),"region_pass":sum(x["regions_pass"] for x in layout_pairs),"specific_states":len(state_layout),"specific_pass":sum(x["contract_pass"] and x["regions_pass"] and x["root_overflow_not_worse"] for x in state_layout)},
        "component_counts":{"pairs":len(component_pairs),"checks_per_case":len(expected_checks),"candidate_passed":sum(sum(i["pass"] for i in x["candidate"].get("checks",{}).values()) for x in component_pairs),"expected_candidate":4*len(expected_checks),"geometry_pass":sum(x["geometry_pass"] for x in component_pairs),"select_diagnostics":select_diagnostics},
        "visual_counts":{"baseline":len(b),"candidate":len(a)},"matrix_original_counts":dict(collections.Counter(r["situacao"] for r in rows)),
        "limitations":["No production database or external integrations.","Global navigation is the sole intentional icon/control change; historical WD03 counts are recorded with the integrated WD05+RA baseline counts.","Prior historic certifications are not a certification of concurrent RA changes; any failing baseline or missing oracle requires explicit investigation.","Color contrast pairs are not whole-app WCAG compliance.","Axe results may be incomplete; inspect before/after screenshots manually.","Unexecuted and partially covered matrix rows stay as such.","Composition only in selected page frames and regions; later structural redesign excluded. Font stack is OS-dependent; no cross-platform font certification. Overlap check covers direct children of selected grids, not all page elements."]}
write("03-testes/summary.json",report)
manifest={"baseline":BASE,"head":HEAD,"run":report["run"],"status":report["status"],"files":[]}
for p in sorted(OUT.rglob("*")):
    if p.is_file():manifest["files"].append({"path":str(p.relative_to(OUT)),"bytes":p.stat().st_size,"sha256":sha(p)})
write("manifest.json",manifest)
with zipfile.ZipFile(ZIP,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():z.write(p,"digitalizador-wd06/"+str(p.relative_to(OUT)))
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None
    for row in manifest["files"]:
        data=z.read("digitalizador-wd06/"+row["path"])
        assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
print("ZIP verified:",ZIP,sha(ZIP),len(manifest["files"]),"entries",report["status"],checks)
if report["status"]!="PASS":raise SystemExit(1)
