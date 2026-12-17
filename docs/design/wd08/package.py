"""Keep the integrated WD-07 checks and append dock-specific gates."""
from pathlib import Path

def dock_checks(old,new,out,checks,write):
    rows=[]
    def signature(x):
        return ([(c["text"],c["disabled"]) for c in x["actions"]],[l["text"] for l in x["labels"]])
    for key in sorted(new):
        route,theme,w,h=key
        if route not in ("/questoes","/revisar"):continue
        left=old.get(key,{}).get("wd08",[])
        right=new[key].get("wd08",[])
        for a,b in zip(left,right):
            cmds=b["actions"]
            widths=b["width"]
            tests={
              "dock_content":signature(a)==signature(b) and len(cmds)==(1 if route=="/revisar" else 2),
              "dock_semantics":b["group"]=="group" and bool(b["label"]),
              "dock_geometry":b["position"]=="fixed" and b["fits"] and b["separate"],
              "dock_footer":b["footer"]["bottom"]<=b["rect"]["y"]+1,
              "dock_targets":all(c["box"]["h"]>=(44 if widths<768 else 36) for c in cmds),
              "dock_contrast":all((c["ratio"] or 0)>=4.5 for c in cmds+b["labels"] if not c.get("disabled")),
              "dock_focus":b["order"]==[c["text"] for c in cmds],
              "dock_captures":all((out/v/r[k]).is_file() for v,r in (("baseline",a),("candidate",b)) for k in ("capture","focused"))
            }
            rows.append(dict(route=route,theme=theme,width=widths,height=h,baseline=a,candidate=b,checks=tests))
    write("03-testes/dock-comparison.json",rows)
    expected={(r,t,w,h) for r in ("/questoes","/revisar") for t in ("dark","light") for w,h in ((320,844),(390,844),(767,844),(768,844),(768,1024),(1366,768),(1440,900),(1920,1080))}
    complete=len(rows)==32 and {(i["route"],i["theme"],i["width"],i["height"]) for i in rows}==expected
    for k in "dock_content dock_semantics dock_geometry dock_footer dock_targets dock_contrast dock_focus dock_captures".split():
        checks[k]=complete and all(i["checks"][k] for i in rows)

prior=Path(__file__).resolve().parent.parent/"wd07"/"package.py"
exec(compile(prior.read_text(encoding="utf-8").split("path=Path(")[0],str(prior),"exec"),globals())
path=Path(__file__).resolve().parent.parent/"wd06"/"package.py"
code=path.read_text(encoding="utf-8")
def change(old,new):
    global code
    if old not in code: raise RuntimeError("Missing package anchor: "+old)
    code=code.replace(old,new)
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={"src/components/AppLayout.tsx","src/routes/questoes.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd08/')
change('wd06-validation.yml','wd08-validation.yml')
change('wd06_baseline_scenario','wd08_baseline_scenario')
change('wd06_candidate_scenario','wd08_candidate_scenario')
change('wd06_evidence','wd08_evidence')
change('matriz-wd06','matriz-wd08')
change('digitalizador-wd06/', 'digitalizador-wd08/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only the two floating action bars and bottom clearance are redesigned')
change('report={"baseline":BASE', '''header_rows,extra_checks=header_checks(b,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
dock_checks(b,a,OUT,checks,write)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
