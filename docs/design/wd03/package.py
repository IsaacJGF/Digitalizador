"""Package WD-02 evidence; fail the step when acceptance gates are unmet."""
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
contract=json.loads((HERE/"typography-contract.json").read_text(encoding="utf-8"))
allowed_src=set(contract["allowedSource"])
allowed_docs={"docs/design/09-controle-cumulativo.md","docs/design/README.md"}
scope=all(p in allowed_src or p in allowed_docs or p.startswith("docs/design/wd03/") or p==".github/workflows/wd03-validation.yml" for p in diff)
(OUT/"diff.patch").write_text(git("diff","--binary",BASE,HEAD),encoding="utf-8")
for p in HERE.glob("*.md"):shutil.copy2(p,OUT/p.name)
shutil.copy2(HERE.parent/"wd02"/"palette-contract.json",OUT/"palette-contract.json")
for p in HERE.glob("*.json"):shutil.copy2(p,OUT/p.name)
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
    row["wd03_baseline_scenario"]=bf.get(id,{}).get("status","NOT_RUN")
    row["wd03_candidate_scenario"]=af.get(id,{}).get("status","NOT_RUN")
    row["wd03_evidence"]=("candidate/"+af[id]["screenshot"]) if id in af and af[id].get("screenshot") else ""
with (OUT/"matriz-wd03.csv").open("w",encoding="utf-8",newline="") as f:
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
def clip_key(x):return (x.get("tag"),x.get("text"))
for k in sorted(set(b)|set(a)):
    x,y=b.get(k,{}),a.get(k,{})
    u,v=type_data(x),type_data(y)
    old_icons=collections.Counter(icon_signature(i) for i in u.get("icons",[]))
    new_icons=collections.Counter(icon_signature(i) for i in v.get("icons",[]))
    old_geo=collections.Counter(icon_geometry(i) for i in u.get("icons",[]))
    new_geo=collections.Counter(icon_geometry(i) for i in v.get("icons",[]))
    old_clip={clip_key(i) for i in u.get("clipped",[])}
    new_clip=[i for i in v.get("clipped",[]) if clip_key(i) not in old_clip]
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
write("03-testes/typography-specific-states.json",states)
def palette_declarations(sha):
    css=git("show",sha+":src/styles.css")
    return [line.strip() for line in css.splitlines() if re.match(r"\s*--(?:color-.*|background|foreground|card(?:-foreground)?|popover(?:-foreground)?|navigation|primary(?:-foreground)?|secondary(?:-foreground)?|muted(?:-foreground)?|accent(?:-foreground)?|destructive(?:-foreground)?|success(?:-foreground)?|warning|info|(?:warning|success|danger|info)-surface|border|input|ring|heatmap-strong|chart-\d|group-\d-surface):",line)]
checks={
"scope":scope,"technical":technical_ok,"lint_no_added_diagnostics":bool(old and new and not added),
"baseline_identity":before.get("sha")==BASE and before.get("executed_archive")=="baseline",
"candidate_identity":after.get("sha")==HEAD and after.get("executed_archive")=="wd01",
"both_runtime":before.get("status")==after.get("status")=="PASS",
"both_network_isolation":all(r.get("network_isolation",{}).get("pass") and r.get("adapter_restored") for r in (before,after)),
"both_contracts":all(r.get("fixture_contract",{}).get("status")=="PASS" and len(r.get("fixture_contract",{}).get("cases",[]))==6 for r in (before,after)),
"functional":len(func)==71 and len(bf)==len(af)==71 and set(af).issubset(ids) and all(x["baseline"]==x["candidate"]=="PASS" and x["same_oracle"] for x in func),
"visual":len(comparison)==70 and len(b)==len(a)==70 and all(x["baseline"]==x["candidate"]=="PASS" and x["png_identical"] is not None and x["palette_gate"] for x in comparison),
"no_new_overflow":len(comparison)==70 and all(not (x.get("candidate_metrics") or {}).get("horizontalOverflow") or (x.get("baseline_metrics") or {}).get("horizontalOverflow") for x in comparison),
"axe_no_new_nodes":len(comparison)==70 and sum("accessibility" in r for r in a.values())==14 and sum("accessibility" in r for r in b.values())==14 and not any(x["new_axe_nodes"] for x in comparison),
"digitization_description_contrast":len(digitization)==40 and len({(x["theme"],x["width"],x["height"],x["mode"],x["motion"]) for x in digitization})==40 and all(x["gate"] for x in digitization),
"palette_preserved":palette_declarations(BASE)==palette_declarations(HEAD) and len(type_comparison)==70 and all(x["palette_both"] for x in type_comparison),
"dynamic_contrast_preserved_both":len(digitization)==40 and all(x["baseline"].get("candidate_gate") and x["candidate"].get("candidate_gate") for x in digitization),
"typography_contract":len(type_comparison)==70 and all(x["baseline"].get("primary") and x["candidate"].get("gate") for x in type_comparison) and sum(len(x["candidate"].get("metadata",[])) for x in type_comparison)>0,
"icon_identity_and_geometry":len(type_comparison)==70 and all(x["icon_identity_equal"] and x["icon_geometry_equal"] and x["candidate"].get("iconPass") for x in type_comparison),
"typography_overflow":len(type_comparison)==70 and all(x["overflow_not_worse"] and not x["new_clipping_candidates"] for x in type_comparison),
"typography_specific_states":len(states)>=40 and all(x["baseline"] and x["candidate"] for x in states),
"matrix":len(rows)==len(ids)==128,
"prototypes":prototype.get("status")=="PASS" and len(prototype.get("cases",[]))==150,
}
report={"baseline":BASE,"head":HEAD,"run":os.environ.get("GITHUB_RUN_ID"),"checks":checks,"status":"PASS" if all(checks.values()) else "PARTIAL",
        "changed_files":diff,"functional_counts":{"baseline":dict(collections.Counter(x["status"] for x in bf.values())),"candidate":dict(collections.Counter(x["status"] for x in af.values()))},
        "digitization_contrast_counts":{"pairs":len(digitization),"passed":sum(x["gate"] for x in digitization),"stable_final_pass":sum(x["candidate"].get("status")=="PASS" for x in digitization),"transient_pass":sum(x["candidate"].get("transition_status")=="PASS" for x in digitization),"synchronized_pairs":sum(x["evidence_complete"] for x in digitization)},
        "typography_counts":{"pairs":len(type_comparison),"title_pass":sum(x["candidate"].get("headingPass",False) for x in type_comparison),"icon_geometry_equal":sum(x["icon_geometry_equal"] for x in type_comparison),"specific_states":len(states),"new_clipping_candidates":sum(len(x["new_clipping_candidates"]) for x in type_comparison)},
        "visual_counts":{"baseline":len(b),"candidate":len(a)},"matrix_original_counts":dict(collections.Counter(r["situacao"] for r in rows)),
        "limitations":["No production database or external integrations.","Color contrast pairs are not whole-app WCAG compliance.","Axe results may be incomplete; inspect before/after screenshots manually.","Unexecuted and partially covered matrix rows stay as such.","Typography/iconography only; layout redesign and later PR scope excluded. Font stack is OS-dependent; no cross-platform font certification."]}
write("03-testes/summary.json",report)
manifest={"baseline":BASE,"head":HEAD,"run":report["run"],"status":report["status"],"files":[]}
for p in sorted(OUT.rglob("*")):
    if p.is_file():manifest["files"].append({"path":str(p.relative_to(OUT)),"bytes":p.stat().st_size,"sha256":sha(p)})
write("manifest.json",manifest)
with zipfile.ZipFile(ZIP,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():z.write(p,"digitalizador-wd03/"+str(p.relative_to(OUT)))
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None
    for row in manifest["files"]:
        data=z.read("digitalizador-wd03/"+row["path"])
        assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
print("ZIP verified:",ZIP,sha(ZIP),len(manifest["files"]),"entries",report["status"],checks)
if report["status"]!="PASS":raise SystemExit(1)
