"""Extend the 68 WD-09 checks with local digitization evidence."""
from pathlib import Path

def origin_checks(old,new,out,checks,write):
    rows=[]
    for key in sorted(new):
        if key[0]!="/":continue
        for a,b in zip(old.get(key,{}).get("wd10",[]),new[key].get("wd10",[])):
            rows.append(dict(theme=key[1],height=key[3],baseline=a,candidate=b))
    write("03-testes/origin-comparison.json",rows)
    expected={(t,w,h,m) for t in ("light","dark") for m in ("image","pdf")
              for w,h in ((320,844),(390,844),(639,844),(640,844),(768,1024),(1366,768),(1440,900),(1920,1080))}
    pairs=[(r["baseline"],r["candidate"]) for r in rows]
    sequences=[(a["sequence"],b["sequence"]) for a,b in pairs if "sequence" in a and "sequence" in b]
    checks["origin_coverage"]=len(rows)==32 and {(r["theme"],r["candidate"]["width"],r["height"],r["candidate"]["mode"]) for r in rows}==expected
    checks["origin_content"]=all(all(a[k]==b[k] for k in ("width","mode","names","accept","multiple")) and a["label"].split()==b["label"].split() for a,b in pairs)
    checks["origin_selection"]=all(b["pressed"]==(["true","false",None] if b["mode"]=="image" else ["false","true",None]) for a,b in pairs)
    checks["origin_geometry"]=all(b["fits"] and len(b["boxes"])==3 and all(box[4]>=44 for box in b["boxes"]) and b["zone"][4]>=44 for a,b in pairs)
    checks["origin_file_focus"]=all(b["focus"] for a,b in pairs)
    checks["origin_pdf_steps"]=all((b["steps"],b["current"])==((5,1) if b["mode"]=="pdf" else (0,0)) for a,b in pairs)
    checks["origin_rotation"]=len(sequences)==4 and all(x["count"]==2 and x["order"]==["Parte 1","Parte 2"] and x["rotated"]==["rotate(90deg)"]*2 and x["cleared"] for a,b in sequences for x in (a,b))
    checks["origin_remove_names"]=len(sequences)==4 and all(b["names"]==["Remover parte 1","Remover parte 2"] for a,b in sequences)
    checks["origin_captures"]=all((out/v/x[k]).is_file() for a,b in pairs for v,x in (("baseline",a),("candidate",b)) for k in ("capture","focus_capture")) and all((out/v/x["capture"]).is_file() for a,b in sequences for v,x in (("baseline",a),("candidate",b)))

previous=Path(__file__).resolve().parent.parent/"wd09"/"package.py"
setup=previous.read_text(encoding="utf-8").split("change('allowed_src=")[0]
exec(compile(setup,str(previous),"exec"),globals())
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={"src/components/digitalizar/DigitalizarPage.tsx","src/components/digitalizar/ImageUploadPanel.tsx","src/components/digitalizar/PdfUploadPanel.tsx","src/components/digitalizar/FlowStepper.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd10/')
change('wd06-validation.yml','wd10-validation.yml')
change('wd06_baseline_scenario','wd10_baseline_scenario')
change('wd06_candidate_scenario','wd10_candidate_scenario')
change('wd06_evidence','wd10_evidence')
change('matriz-wd06','matriz-wd10')
change('digitalizador-wd06/', 'digitalizador-wd10/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only the digitization page presentation and keyboard access are redesigned')
change('report={"baseline":BASE', '''header_rows,extra_checks=header_checks(b,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
dock_checks(b,a,OUT,checks,write)
search_checks(b,a,OUT,checks,write)
origin_checks(b,a,OUT,checks,write)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
