"""Extend the pinned WD06 package, enforcing both integrated navigation labs."""
from pathlib import Path

def header_checks(old, new, out):
    counts={"/":0,"/catalogos":0,"/revisar":3,"/questoes":2,"/revisao-interna":2,"/documento":2,"/analise-provas":3}
    rows=[]
    def signature(row):
        return [(c["kind"],c["text"],c["href"],c["disabled"],c["busy"]) for c in row["actions"]]
    def geometry(row):
        return row["inside"] and row["separate"] and row["unclipped"] and all(
            c["box"]["h"]>=(44 if row["width"]<640 else 36) and c["box"]["w"]>=24 for c in row["actions"])
    def contrast(row):
        return all((c["ratio"] or 0)>=4.5 for c in [row["heading"],row["description"],*row["actions"]]
                   if c and not c.get("disabled"))
    for key in sorted(set(old)|set(new)):
        route,theme,w,h=key
        a=old.get(key,{}).get("wd07") or {}
        b=new.get(key,{}).get("wd07") or {}
        checks={}
        if a and b:
            checks["header_semantics"]=b["semantic"] and b["unique"] and b["grouped"] and bool(b["group"])==bool(counts[route])
            checks["header_content"]=all((a[k] or {}).get("text")== (b[k] or {}).get("text") for k in ("heading","description")) and bool(b["heading"]["text"])
            checks["header_commands"]=len(b["actions"])==counts[route] and signature(a)==signature(b) and (route!="/revisar" or a["dock"]==b["dock"] and (b["dock"] or "").startswith("Salvar"))
            checks["header_geometry"]=geometry(b)
            checks["header_contrast"]=contrast(b)
            checks["header_keyboard"]=len(b["tab"])==sum(not c["disabled"] for c in b["actions"]) and all(i["pass"] for i in b["tab"])
            checks["header_focus_capture"]=not (counts[route] and w in (390,1440)) or all(v.get("focus_capture") and (out/label/v["focus_capture"]).is_file() for label,v in (("baseline",a),("candidate",b)))
            checks["header_breakpoints"]=w!=390 or ([r["width"] for r in b["limits"]]==[320,639,640] and
                all(geometry(i) and contrast(i) and signature(i)==signature(b) for i in b["limits"]))
        rows.append(dict(route=route,theme=theme,width=w,height=h,baseline=a,candidate=b,checks=checks))
    expected={(r,t,w,h) for r in counts for t in ("light","dark") for w,h in ((1920,1080),(1440,900),(1366,768),(768,1024),(390,844))}
    keys="header_semantics header_content header_commands header_geometry header_contrast header_keyboard header_focus_capture header_breakpoints".split()
    return rows,{k:set(old)==set(new)==expected and all(r["checks"].get(k,False) for r in rows) for k in keys}

path=Path(__file__).resolve().parent.parent/"wd06"/"package.py"
code=path.read_text(encoding="utf-8")
def change(old,new):
    global code
    if old not in code: raise RuntimeError("Missing package anchor: "+old)
    code=code.replace(old,new)
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={r["path"] for r in composition_contract["routes"]}|{"src/components/PageHeader.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd07/')
change('wd06-validation.yml','wd07-validation.yml')
change('wd06_baseline_scenario','wd07_baseline_scenario')
change('wd06_candidate_scenario','wd07_candidate_scenario')
change('wd06_evidence','wd07_evidence')
change('matriz-wd06','matriz-wd07')
change('digitalizador-wd06/', 'digitalizador-wd07/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only page headers and their action groups are redesigned')
change('report={"baseline":BASE', '''header_rows,extra_checks=header_checks(b,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
