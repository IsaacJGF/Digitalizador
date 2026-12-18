"""Preserve WD-10 and compare item selection and editor controls."""
from pathlib import Path

def editor_checks(old,new,out,checks,write):
    rows=[]
    for key in sorted(new):
        if key[0]!="/revisar":continue
        for a,b in zip(old.get(key,{}).get("wd11",[]),new[key].get("wd11",[])):
            rows.append(dict(theme=key[1],height=key[3],baseline=a,candidate=b))
    write("03-testes/editor-comparison.json",rows)
    pairs=[(r["baseline"],r["candidate"]) for r in rows]
    seq=[(a["sequence"],b["sequence"]) for a,b in pairs if "sequence" in a and "sequence" in b]
    expected={(t,w,h) for t in ("light","dark") for w,h in ((320,844),(390,844),(639,844),(640,844),(768,1024),(1366,768),(1440,900),(1920,1080))}
    checks["editor_coverage"]=len(rows)==16 and {(r["theme"],r["candidate"]["width"],r["height"]) for r in rows}==expected
    checks["editor_content"]=all(a["width"]==b["width"] and a["labels"]==b["labels"] and "Adicionar imagem" in b["labels"] for a,b in pairs)
    checks["editor_groups"]=all(b["group"]=="Itens da referência" and b["tools"]=="Imagens do enunciado" for a,b in pairs)
    checks["editor_targets"]=all(b["fits"] and min(b["heights"])>=(44 if b["width"]<768 else 40) for a,b in pairs)
    checks["editor_add"]=len(seq)==10 and all(a["labels"]==b["labels"] and len(b["labels"])==2 and b["after_add"]==["false","true"] for a,b in seq)
    checks["editor_enter"]=all(b["after_enter"]==["true","false"] and b["focused"] for a,b in seq)
    checks["editor_images"]=all((out/v/x["capture"]).is_file() for a,b in pairs+seq for v,x in (("baseline",a),("candidate",b)))

    originals=[]
    for key in sorted(new):
        if key[0]!="/revisar":continue
        left=old[key]["wd11"][0]["originals"]
        right=new[key]["wd11"][0]["originals"]
        for a,b in zip(left,right):
            originals.append(dict(theme=key[1],height=key[3],baseline=a,candidate=b))
    write("03-testes/original-comparison.json",originals)
    stages={"original","classificacao","ano"}
    required={(t,w,s) for t in ("light","dark") for w in (320,390,768,1366,1440,1920) for s in stages}
    checks["original_coverage"]=len(originals)==36 and {(r["theme"],r["candidate"]["width"],r["candidate"]["stage"]) for r in originals}==required
    checks["original_files"]=all(r[v]["loaded"] and (out/v/r[v]["capture"]).is_file() for r in originals for v in ("baseline","candidate"))
    checks["original_visible"]=all(b["original"] for r in originals for b in [r["candidate"]] if b["stage"]=="original" or b["width"]>=1024)
    checks["original_fields"]=all(b["focused"] and b["reached"] and b["fits"] for r in originals for b in [r["candidate"]] if b["stage"]!="original")
    checks["original_width"]=all(r["candidate"]["overflow"]<=1 for r in originals)

    edges=[r["candidate"]["edges"] for r in originals if r["candidate"]["stage"]=="original"]
    checks["original_scroll_extremes"]=len(edges)==12 and any(e["travel"]>0 for e in edges) and all(min(e["start"],e["end"])>=-1 for e in edges)

previous11=Path(__file__).resolve().parent.parent/"wd10"/"package.py"
setup11=previous11.read_text(encoding="utf-8").split("\nchange('allowed_src=")[0]
exec(compile(setup11,str(previous11),"exec"),globals())
change('allowed_src={"src/components/AppLayout.tsx"}','allowed_src={"src/routes/revisar.tsx","src/styles.css"}')
change('docs/design/wd06/', 'docs/design/wd11/')
change('wd06-validation.yml','wd11-validation.yml')
change('wd06_baseline_scenario','wd11_baseline_scenario')
change('wd06_candidate_scenario','wd11_candidate_scenario')
change('wd06_evidence','wd11_evidence')
change('matriz-wd06','matriz-wd11')
change('digitalizador-wd06/', 'digitalizador-wd11/')
change('def nav_case(key,row):','def nav_case(key,row,label="candidate"):')
change('and all((OUT/"candidate"/p).is_file() for p in row["screenshots"])','and all((OUT/label/p).is_file() for p in row["screenshots"])')
old_nav=next(line for line in code.splitlines() if line.startswith('"navigation_baseline_coverage":'))
change(old_nav,'"navigation_baseline_coverage":set(nav_old)==nav_keys and all(nav_case(k,v,"baseline") for k,v in nav_old.items()) and len(b)==70 and all(all_route_nav(x) for x in b.values()),')
change('Global navigation is the sole intentional icon/control change','Only presentation and keyboard access on the review page are changed')
change('report={"baseline":BASE', '''header_rows,extra_checks=header_checks(b,a,OUT)
write("03-testes/header-comparison.json",header_rows)
checks.update(extra_checks)
dock_checks(b,a,OUT,checks,write)
search_checks(b,a,OUT,checks,write)
origin_checks(b,a,OUT,checks,write)
editor_checks(b,a,OUT,checks,write)
report={"baseline":BASE''')
exec(compile(code,str(path),"exec"),globals())
