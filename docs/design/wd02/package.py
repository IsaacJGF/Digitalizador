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
allowed_src={
"src/styles.css","src/routes/revisao-interna.tsx","src/routes/analise-provas.tsx","src/routes/documento.tsx",
"src/components/digitalizar/DigitalizarPage.tsx","src/components/AnalysisAISummaryPanel.tsx",
"src/components/AnalysisCrossPanel.tsx","src/components/AnalysisDataQualityPanel.tsx",
"src/components/AnalysisDeepAIPanel.tsx","src/components/AnalysisPeriodComparisonPanel.tsx",
"src/components/AnalysisReferencePanel.tsx","src/components/AnalysisSimulationSuggestionPanel.tsx",
"src/components/digitalizar/PdfQueuePanel.tsx","src/components/digitalizar/PdfUploadPanel.tsx","src/components/AppLayout.tsx"}
allowed_docs={"docs/design/09-controle-cumulativo.md","docs/design/README.md"}
scope=all(p in allowed_src or p in allowed_docs or p.startswith("docs/design/wd02/") or p==".github/workflows/wd02-validation.yml" for p in diff)
(OUT/"diff.patch").write_text(git("diff","--binary",BASE,HEAD),encoding="utf-8")
for p in HERE.glob("*.md"):shutil.copy2(p,OUT/p.name)
shutil.copy2(HERE/"palette-contract.json",OUT/"palette-contract.json")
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
    row["wd02_baseline_scenario"]=bf.get(id,{}).get("status","NOT_RUN")
    row["wd02_candidate_scenario"]=af.get(id,{}).get("status","NOT_RUN")
    row["wd02_evidence"]=("candidate/"+af[id]["screenshot"]) if id in af and af[id].get("screenshot") else ""
with (OUT/"matriz-wd02.csv").open("w",encoding="utf-8",newline="") as f:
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
"matrix":len(rows)==len(ids)==128,
"prototypes":prototype.get("status")=="PASS" and len(prototype.get("cases",[]))==150,
}
report={"baseline":BASE,"head":HEAD,"run":os.environ.get("GITHUB_RUN_ID"),"checks":checks,"status":"PASS" if all(checks.values()) else "PARTIAL",
        "changed_files":diff,"functional_counts":{"baseline":dict(collections.Counter(x["status"] for x in bf.values())),"candidate":dict(collections.Counter(x["status"] for x in af.values()))},
        "digitization_contrast_counts":{"pairs":len(digitization),"passed":sum(x["gate"] for x in digitization),"stable_final_pass":sum(x["candidate"].get("status")=="PASS" for x in digitization),"transient_pass":sum(x["candidate"].get("transition_status")=="PASS" for x in digitization),"synchronized_pairs":sum(x["evidence_complete"] for x in digitization)},
        "visual_counts":{"baseline":len(b),"candidate":len(a)},"matrix_original_counts":dict(collections.Counter(r["situacao"] for r in rows)),
        "limitations":["No production database or external integrations.","Color contrast pairs are not whole-app WCAG compliance.","Axe results may be incomplete; inspect before/after screenshots manually.","Unexecuted and partially covered matrix rows stay as such.","No typography, layout or later PR scope."]}
write("03-testes/summary.json",report)
manifest={"baseline":BASE,"head":HEAD,"run":report["run"],"status":report["status"],"files":[]}
for p in sorted(OUT.rglob("*")):
    if p.is_file():manifest["files"].append({"path":str(p.relative_to(OUT)),"bytes":p.stat().st_size,"sha256":sha(p)})
write("manifest.json",manifest)
with zipfile.ZipFile(ZIP,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():z.write(p,"digitalizador-wd02/"+str(p.relative_to(OUT)))
with zipfile.ZipFile(ZIP) as z:
    assert z.testzip() is None
    for row in manifest["files"]:
        data=z.read("digitalizador-wd02/"+row["path"])
        assert len(data)==row["bytes"] and hashlib.sha256(data).hexdigest()==row["sha256"]
print("ZIP verified:",ZIP,sha(ZIP),len(manifest["files"]),"entries",report["status"],checks)
if report["status"]!="PASS":raise SystemExit(1)
