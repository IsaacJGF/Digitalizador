"""Build and verify evidence package. Missing tests are explicitly blocked."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile

out = Path(os.environ["WD_OUT"])
out.mkdir(parents=True, exist_ok=True)
head = os.environ["GITHUB_SHA"]
base = os.environ["WD_BASE"]
root = Path.cwd()
doc = root / "docs/design"

def write(rel, data):
    p = out / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(data, encoding="utf-8")

def jread(rel):
    try:
        return json.loads((out / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"status": "BLOCKED", "reason": "Report unavailable; inspect Actions steps."}

def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8")

technical = jread("03-testes/technical.json")
proto = jread("03-testes/prototype-audit.json")
gate = jread("03-testes/fixture-audit.json")
changed = git("diff", "--name-only", base, head).splitlines()
allowed = all(p.startswith("docs/design/") or p == ".github/workflows/wd01-validation.yml" for p in changed)
write("00-identificacao/commit.txt", f"baseline={base}\nhead_testado={head}\n")
write("00-identificacao/branch.txt", "codex/wd-01-auditoria-baseline\n")
write("00-identificacao/git-status.txt", git("status","--short"))
write("00-identificacao/ambiente.md", "GitHub Actions run: "+os.getenv("GITHUB_RUN_ID","unknown")+"\n"+json.dumps({k:v for k,v in technical.items() if k!="runs"},ensure_ascii=False,indent=2))
write("01-implementacao/arquivos-alterados.txt", git("diff","--name-status",base,head))
write("01-implementacao/diff.patch", git("diff",base,head))
write("01-implementacao/escopo.md", f"Escopo permitido: {'PASS' if allowed else 'FAIL'}\nSomente docs/design e workflow de auditoria são permitidos. Nenhum acesso ao banco autorizado.\n")
write("01-implementacao/resumo.md", "Validação comparativa, protótipos offline e tentativa de inicialização do baseline em rede isolada. Não altera src.\n")

for label in ("baseline","wd01"):
    for name in ("build","lint","typecheck","testes"):
        p=out / f"03-testes/{name}-{label}.txt"
        if not p.exists():
            write(f"03-testes/{name}-{label}.txt","BLOCKED: etapa sem log; consultar technical.json e GitHub Actions.\n")
for name,data in (("technical",technical),("prototype-audit",proto),("fixture-audit",gate)):
    if not (out/f"03-testes/{name}.json").exists():
        write(f"03-testes/{name}.json",json.dumps(data,ensure_ascii=False,indent=2))
rows = proto.get("cases", [])
gate_rows = gate.get("cases", [])
functions = gate.get("functional", [])
full_captures = sum(bool(r.get("screenshot")) for r in gate_rows)
write("03-testes/browser-audit.json",json.dumps({"network_isolation":gate.get("network_isolation"),"prototypes":proto.get("status"),"prototype_cases":len(rows),"fixture":gate.get("status"),"fixture_cases":len(gate_rows),"full_module_captures":full_captures,"functional":functions},ensure_ascii=False,indent=2))
write("03-testes/acessibilidade.json",json.dumps({"status":"PARTIAL","scope":"protótipos desktop; axe e contraste de tokens não certificam WCAG","cases":[{k:r.get(k) for k in ("variant","theme","screen","accessibility","contrast")} for r in rows if "accessibility" in r],"application":"NOT_RUN"},ensure_ascii=False,indent=2))
write("03-testes/estados-especificos.json",json.dumps([{"id":r["id"],"states":r.get("states",[]),"final":r.get("screenshot")} for r in functions],ensure_ascii=False,indent=2))
write("03-testes/defeitos-preexistentes.json",json.dumps({"D019":gate.get("known_text_defect"),"D020":[r for r in gate_rows if r.get("metrics",{}).get("horizontalOverflow")]},ensure_ascii=False,indent=2))
write("03-testes/testes-funcionais.md", "Cenários com fixture local; não certificam integração real.\n"+json.dumps(functions,ensure_ascii=False,indent=2))
write("03-testes/testes-visuais.md",f"Protótipos: {len(rows)} casos; {sum(r.get('status')=='PASS' for r in rows)} PASS. Capturas de módulos com fixture: {full_captures}/70. Integração real não testada.\n")
# Every planned module capture is marked blocked; gate captures are stored separately.
routes=["/","/revisar","/questoes","/revisao-interna","/catalogos","/analise-provas","/documento"]
sizes=[(1920,1080),(1440,900),(1366,768),(768,1024),(390,844)]
themes=["light","dark"]
p=out/"02-evidencias-visuais/capturas-bloqueadas.csv"
p.parent.mkdir(parents=True,exist_ok=True)
with p.open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["route","theme","width","height","sha","status","reason"])
    for route in routes:
        for theme in themes:
            for width,height in sizes:
                if not any(r.get("route")==route and r.get("theme")==theme and r.get("width")==width and r.get("height")==height and r.get("screenshot") for r in gate_rows):
                    w.writerow([route,theme,width,height,base,"BLOCKED","Captura com fixture não obtida; consultar fixture-audit.json"])
with (p.parent/"metadados-capturas.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["category","path","sha","screen_or_route","variant","theme","width","height","browser","zoom","fixture","scrollX","scrollY","status"])
    for category,report in (("prototype",proto),("fixture",gate)):
        for r in report.get("cases",[]):
            if r.get("screenshot"):
                m=r.get("metrics",{})
                w.writerow([category,r["screenshot"],head if category=="prototype" else base,r.get("screen",r.get("route")),r.get("variant",""),r["theme"],r["width"],r["height"],report.get("browser"),m.get("zoom"),r.get("fixture"),m.get("scrollX"),m.get("scrollY"),r["status"]])
# Preserve IDs and distinguish subset coverage.
with (doc/"08-matriz-preservacao-funcional.csv").open(encoding="utf-8",newline="") as f:
    reader=csv.DictReader(f); matrix=list(reader); fields=list(reader.fieldnames or [])
extra=["pre_condicao","resultado_observado","metodo_verificacao","status_reteste"]
target=out/"04-preservacao-funcional/matriz-funcional.csv"
target.parent.mkdir(parents=True,exist_ok=True)
exact={"F001","F011","F013","F014","F016","F023","F024","F025","F026","F027","F028","F029","F032","F033","F034","F035","F037","F038","F039","F043","F044","F048","F051","F052","F055","F058","F064","F075","F076","F079","F084","F085","F086","F087","F113","F118","F127"}
exact.update({"F018","F019","F031","F088","F110"})
indexed={r["id"]:r for r in functions}
write("03-testes/fixture-errors.json",json.dumps([e for e in gate.get("fixture_requests",[]) if e["status"]>=400],ensure_ascii=False,indent=2))
write("03-testes/fixture-contract-summary.json",json.dumps(gate.get("fixture_contract",{"status":"NOT_RUN"}),ensure_ascii=False,indent=2))
with target.open("w",encoding="utf-8",newline="") as f:
    writer=csv.DictWriter(f,fieldnames=fields+[x for x in extra if x not in fields]);writer.writeheader()
    for row in matrix:
        test=indexed.get(row["id"])
        status="NOT_RUN"
        if test: status=("PASS" if row["id"] in exact else "PARTIAL") if test["status"]=="PASS" else "FAIL"
        if row["id"]=="F040": status="NOT_APPLICABLE_ROUTE"
        if not test and row["id"]!="F040" and gate.get("status")=="BLOCKED": status="BLOCKED"
        row.update(pre_condicao="Fixture local sintética; integração real não testada",resultado_observado=json.dumps(test,ensure_ascii=False) if test else "Não validado em execução",metodo_verificacao="Playwright com fixture local" if test else "Inventário estático",status_reteste=status)
        writer.writerow(row)
write("04-preservacao-funcional/regressao.md",f"Diff estático: {'PASS' if allowed else 'FAIL'}.\nCenários com fixture: {len(functions)}, PASS: {sum(r.get('status')=='PASS' for r in functions)}. {len(matrix)} operações inventariadas; cobertura parcial. Não há certificação da integração real.\n")
write("04-preservacao-funcional/funcionalidades-preservadas.md","Código de produção inalterado. Testes de interface com fixture não validam infraestrutura, triggers, permissões ou IA reais.\n")
write("05-auditoria/checklist.md",f"Escopo estático: {'PASS' if allowed else 'FAIL'}\nProtótipos: {proto.get('status')} ({len(rows)}/150)\nFixture: {gate.get('status')} ({full_captures}/70)\nCenários funcionais: {len(functions)}\nMerge: não autorizado\n")
write("05-auditoria/limitacoes.md","Fixture PostgREST parcial em memória; sem acesso a banco real, IA ou integrações. Apenas a cópia descartável do baseline recebe adaptador de loopback. Contraste de tokens e axe são verificações parciais. Consultar logs para falhas e omissões.\n")
write("05-auditoria/pendencias.md","Conferir F091 e todos os resultados do complemento; comparar com execuções 46948085651 e 46948744067; preservar limitações das operações parciais/não executadas; D026 para WD-16 e D027 para WD-05; identidade visual e aprovação explícita pendentes.\n")
write("05-auditoria/divergencias.md",(doc/"04-diagnostico-ui-ux.md").read_text(encoding="utf-8")+"\n"+(doc/"evidencias/wd01-reteste-02.md").read_text(encoding="utf-8")+"\n"+(doc/"evidencias/wd01-reteste-03.md").read_text(encoding="utf-8")+"\n"+(doc/"evidencias/wd01-reteste-04.md").read_text(encoding="utf-8")+"\n"+(doc/"evidencias/wd01-reteste-05.md").read_text(encoding="utf-8")+"\n"+(doc/"evidencias/wd01-reteste-05-complementar.md").read_text(encoding="utf-8"))
write("05-auditoria/criterios-a01-a15.md",(doc/"07-criterios-de-auditoria.md").read_text(encoding="utf-8")+"\nSem pontuação independente atribuída.\n")
(out/"06-prototipos").mkdir(exist_ok=True)
shutil.copyfile(doc/"prototipos/index.html",out/"06-prototipos/index.html")
write("06-prototipos/validacao.md",f"Casos planejados: 150; registrados: {len(rows)}; PASS: {sum(r.get('status')=='PASS' for r in rows)}; FAIL: {sum(r.get('status')=='FAIL' for r in rows)}. Ver prototype-audit.json.\n")
write("06-prototipos/comparacao.md",(doc/"06-prototipos.md").read_text(encoding="utf-8")+"\nAvaliação estética comparativa humana pendente.\n")
write("README.md",f"# WD-01 — Reteste 05 complementar (evidências automatizadas; auditoria independente pendente)\nBaseline: {base}\nHead: {head}\nNenhum merge autorizado. Capturas da aplicação com fixture local, sem infraestrutura real. Consulte relatórios e distinção de escopo.\n")
files=sorted(p for p in out.rglob("*") if p.is_file())
manifest={"baseline":base,"head_testado":head,"run_id":os.getenv("GITHUB_RUN_ID"),"status":"PARTIAL","entries":[{"path":p.relative_to(out).as_posix(),"bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"purpose":p.relative_to(out).parts[0]} for p in files]}
write("00-identificacao/manifest.json",json.dumps(manifest,ensure_ascii=False,indent=2))
dest=Path(os.environ["WD_ZIP"])
with zipfile.ZipFile(dest,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(out.rglob("*")):
        if p.is_file():
            z.write(p,"digitalizador-wd01-reteste-05-complementar/"+p.relative_to(out).as_posix())
with zipfile.ZipFile(dest) as z:
    assert z.testzip() is None
    for r in manifest["entries"]:
        data=z.read("digitalizador-wd01-reteste-05-complementar/"+r["path"])
        assert len(data)==r["bytes"] and hashlib.sha256(data).hexdigest()==r["sha256"]
print(f"ZIP verified: {dest.name}; {len(manifest['entries'])+1} entries; {dest.stat().st_size} bytes")
if not allowed:
    raise SystemExit("Disallowed changes detected")
if len(matrix)!=128 or len({r["id"] for r in matrix})!=128:
    raise SystemExit("Unexpected matrix cardinality")
