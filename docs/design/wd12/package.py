"""Only the three approved grammatical corrections differ in inherited text checks."""
from pathlib import Path
from copy import deepcopy

def bank_checks(old,new,out,checks,write):
    rows=[]
    for key in sorted(new):
        if key[0]!="/questoes":continue
        for a,b in zip(old[key]["wd12"],new[key]["wd12"]):
            rows.append(dict(theme=key[1],height=key[3],baseline=a,candidate=b))
    write("03-testes/bank-comparison.json",rows)
    pairs=[(r["baseline"],r["candidate"]) for r in rows]
    cards=[(x,y) for a,b in pairs for x,y in zip(a["cards"],b["cards"])]
    checks["bank_coverage"]=len(rows)==16 and {(r["theme"],r["candidate"]["width"]) for r in rows}=={(t,w) for t in ("light","dark") for w in (320,390,639,640,768,1366,1440,1920)}
    checks["bank_content"]=len(cards)==64 and all(len(a["cards"])==len(b["cards"])==4 for a,b in pairs) and all(all(a[k]==b[k] for k in ("source","statement","chips","checked")) for a,b in cards)
    checks["bank_actions"]=all([c["name"] for c in b["actions"]]==["Editar questão","Duplicar","Excluir"] and all(c["visible"] and c["name"]==c["aria"] for c in b["actions"]) for a,b in cards)
    checks["bank_geometry"]=all(x["fits"] and all(c["size"]>=(44 if b["width"]<768 else 40) for c in x["actions"]) for a,b in pairs for x in b["cards"])
    checks["bank_focus"]=all(b["focus"] for a,b in pairs)
    checks["bank_groups"]=all(b["group"]==b["source"] for a,b in cards)
    checks["bank_captures"]=all((out/side/x[k]).is_file() for a,b in pairs for side,x in (("baseline",a),("candidate",b)) for k in ("capture","focused"))
    cases=[r for k,r in new.items() if k[0]=="/questoes"]
    checks["bank_counts"]=len(cases)==10 and all(r["wd07"]["description"]["text"]=="4 questões encontradas · 2 selecionadas" and all(x["labels"][0]["text"]=="2 questões selecionadas" for x in r["wd08"]) for r in cases)
    active=[a for r in cases for x in r["wd09"] for a in x.get("active",[])]
    checks["bank_singular"]=len(active)==6 and all(a["controls"][-1]["name"]=="Selecionar 1 questão dos filtros avançados" for a in active)

def expected_counts12(old):
    # Keep the raw fixture records and the new output intact.
    adjusted=deepcopy(old)
    for k,row in adjusted.items():
        if k[0]!="/questoes":continue
        desc=row["wd07"]["description"]
        if desc["text"]=="4 questãoões encontradas · 2 selecionadas":
            desc["text"]="4 questões encontradas · 2 selecionadas"
        for dock in row["wd08"]:
            for label in dock["labels"]:
                if label["text"]=="2 questãos selecionadas":label["text"]="2 questões selecionadas"
        for search in row["wd09"]:
            for active in search.get("active",[]):
                button=active["controls"][-1]
                if button["name"]=="Selecionar todas as 1 questões dos filtros avançados":
                    button["name"]="Selecionar 1 questão dos filtros avançados"
    return adjusted

previous12=Path(__file__).resolve().parent.parent/"wd11"/"package.py"
setup12=previous12.read_text().split("\nchange('allowed_src=")[0]
exec(compile(setup12,str(previous12),"exec"),globals())
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={"src/routes/questoes.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd12/')
change('wd06-validation.yml','wd12-validation.yml')
change('wd06_baseline_scenario','wd12_baseline_scenario')
change('wd06_candidate_scenario','wd12_candidate_scenario')
change('wd06_evidence','wd12_evidence')
change('matriz-wd06','matriz-wd12')
change('digitalizador-wd06/', 'digitalizador-wd12/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only presentation and keyboard access on saved question cards and their counters are changed')
change('report={"baseline":BASE', '''bank_checks(b,a,OUT,checks,write)
expected12=expected_counts12(b)
header_rows,extra_checks=header_checks(expected12,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
dock_checks(expected12,a,OUT,checks,write)
search_checks(expected12,a,OUT,checks,write)
origin_checks(b,a,OUT,checks,write)
editor_checks(b,a,OUT,checks,write)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
