"""Retain WD-12 and check the queue, question and checklist."""
from pathlib import Path
from itertools import combinations

def workspace_checks(old,new,out,checks,write):
    rows=[]
    for key in sorted(new):
        if key[0]!="/revisao-interna":continue
        for a,b in zip(old[key]["wd13"],new[key]["wd13"]):
            rows.append(dict(theme=key[1],baseline=a,candidate=b))
    write("03-testes/workspace-comparison.json",rows)
    pairs=[(r["baseline"],r["candidate"]) for r in rows]
    sizes={(320,844),(390,844),(768,390),(768,1024),(959,844),(960,844),(1279,900),(1280,900),(1366,768),(1440,900),(1920,1080)}
    checks["workspace_coverage"]=len(rows)==22 and {(r["theme"],r["candidate"]["width"],r["candidate"]["height"]) for r in rows}=={(t,w,h) for t in ("light","dark") for w,h in sizes}
    checks["workspace_landmarks"]=all(b["mains"]==1 and b["queue"]=="Fila de questões" and b["question"]=="Questão em revisão" for a,b in pairs)
    checks["workspace_content"]=all(a["current"]==b["current"] and b["current"] and a["criteria"]==b["criteria"] and len({x["id"] for x in b["criteria"]})==8 and all(len(x["choices"])==4 for x in b["criteria"]) for a,b in pairs)
    checks["workspace_columns"]=all(b["columns"]==(3 if b["width"]>=1280 else 2 if b["width"]>=960 else 1) for a,b in pairs)
    checks["workspace_geometry"]=all(b["overflow"]<=1 and b["fits"] and all(min(x[2],y[2])<=max(x[0],y[0])+1 or min(x[3],y[3])<=max(x[1],y[1])+1 for x,y in combinations(b["boxes"],2)) for a,b in pairs)
    checks["workspace_targets"]=all(b["minHeight"]>=(44 if b["width"]<768 else 40) for a,b in pairs)
    checks["workspace_sticky"]=all(b["positions"]==["sticky" if b["width"]>=w and b["height"]>=576 else "static" for w in (960,1280)] for a,b in pairs)
    checks["workspace_focus"]=all(b["focus"] for a,b in pairs)
    checks["workspace_queue_end"]=all(a["access"]["count"]==b["access"]["count"]==3 and b["access"]["last"] for a,b in pairs)
    checks["workspace_commands"]=all([x["name"] for x in b["access"]["actions"]]==["Salvar","Salvar e avançar","Descartar"] and all(x["fits"] and x["disabled"] for x in b["access"]["actions"]) for a,b in pairs)
    checks["workspace_captures"]=all((out/side/x[k]).is_file() for a,b in pairs for side,x in (("baseline",a),("candidate",b)) for k in ("capture","focused"))

previous13=Path(__file__).resolve().parent.parent/"wd12"/"package.py"
setup13=previous13.read_text().split("\nchange('allowed_src=")[0]
exec(compile(setup13,str(previous13),"exec"),globals())
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={"src/routes/revisao-interna.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd13/')
change('wd06-validation.yml','wd13-validation.yml')
change('wd06_baseline_scenario','wd13_baseline_scenario')
change('wd06_candidate_scenario','wd13_candidate_scenario')
change('wd06_evidence','wd13_evidence')
change('matriz-wd06','matriz-wd13')
change('digitalizador-wd06/', 'digitalizador-wd13/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only presentation and keyboard access in the internal review workspace are changed')
# Only the review route has an intentional new layout. Check both versions
# against explicit breakpoint and landmark contracts, retaining all other tests.
change("            old_overlaps=",'''            if route=="/revisao-interna" and k in ("summary-grid","review-grid"):
                w=new["viewport"]["width"]
                summary=k=="summary-grid"
                before_cols=(4 if w>=1280 else 2 if w>=640 else 1) if summary else (3 if w>=1280 else 1)
                after_cols=(4 if w>=1280 else 2 if w>=384 else 1) if summary else (3 if w>=1280 else 2 if w>=960 else 1)
                same_structure=(
                    old["viewport"]==new["viewport"] and x["display"]==y["display"]=="grid"
                    and x["trackCount"]==before_cols and y["trackCount"]==after_cols
                    and [i["tag"] for i in cx]==(["div"]*4 if summary else ["aside","main","aside"])
                    and [i["tag"] for i in cy]==(["div"]*4 if summary else ["aside","section","aside"])
                    and x["alignItems"]=="normal" and y["alignItems"]==("normal" if summary else "start")
                    and all(x.get(z)==y.get(z) for z in ("justifyContent","flexDirection","flexWrap")))
            old_overlaps=''')
change('report={"baseline":BASE', '''workspace_checks(b,a,OUT,checks,write)
bank_checks(b,a,OUT,checks,write)
header_rows,extra_checks=header_checks(b,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
dock_checks(b,a,OUT,checks,write)
search_checks(b,a,OUT,checks,write)
origin_checks(b,a,OUT,checks,write)
editor_checks(b,a,OUT,checks,write)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
