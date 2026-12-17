"""Loopback-only review extensions. Keep historical WD-01 sources unchanged."""
import json
import sys
import types
import urllib.request
import urllib.error
from pathlib import Path

SUITE = Path(__file__).resolve().parent.parent / "validacao"

def indicators(db):
    for question in db["questions"]:
        statuses = {r["criterio"]: r["status"] for r in db["question_review_checks"]
                    if r["question_id"] == question["id"]}
        yield {**question, "statuses": statuses}

def save_checks(db, payload):
    import fixture
    qid = payload["p_question_id"]
    question = next(q for q in db["questions"] if q["id"] == qid)
    checks = payload["p_checks"]
    current = {c["criterio"]: c for c in db["question_review_checks"] if c["question_id"] == qid}
    if len(checks) != 8 or {r["criterio"] for r in checks} != set(fixture.CRITERIA):
        raise ValueError("invalid checklist")
    if question["updated_at"] != payload["p_question_version"] or any(
            r["updated_at"] != current[r["criterio"]]["updated_at"] for r in checks):
        return 409, {"code":"PT409","message":"stale review"}
    valid = {"pendente","conferido_ok","precisa_ajuste","ajustado_pendente_conferencia","duvida","nao_se_aplica"}
    if any(r["status"] not in valid or not isinstance(r["observacao"],str) or len(r["observacao"])>5000 for r in checks):
        raise ValueError("invalid review value")
    history = db["question_review_history"]
    for r in checks:
        prior = current[r["criterio"]]
        if (prior["status"],prior["observacao"]) == (r["status"],r["observacao"]):
            continue
        stamp = f"2026-01-01T00:00:{len(history):02d}Z"
        history.insert(0,dict(id=str(len(history)+1),question_id=qid,criterio=r["criterio"],
            status_anterior=prior["status"],status_novo=r["status"],observacao=r["observacao"],changed_at=stamp))
        prior.update(status=r["status"],observacao=r["observacao"],updated_at=stamp)
    return 200, {"checks":list(current.values()),"history":[x for x in history if x["question_id"]==qid][:60]}

def adapt(name, changes):
    path = SUITE / (name+".py")
    source = path.read_text()
    for a,b in changes:
        if source.count(a)!=1: raise RuntimeError("review adapter mismatch: "+a)
        source=source.replace(a,b)
    module=types.ModuleType(name)
    module.__file__=str(path)
    module.indicators=indicators
    module.save_checks=save_checks
    sys.modules[name]=module
    exec(compile(source,str(path),"exec"),module.__dict__)

def install():
    adapt("fixture",[
      ('                        if table=="question_review_queue": data=queue(owner.db)',
       '''                        if table=="rpc/save_review_checklist" and self.command=="POST":
                            payload=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                            event["payload"]=payload
                            event["status"],result=save_checks(owner.db,payload)
                            self.send(event["status"],result)
                            return
                        if table=="review_indicator_rows": data=list(indicators(owner.db))
                        elif table=="question_review_queue": data=queue(owner.db)'''),
      ('if table=="question_review_queue": raise','if table in ("question_review_queue","review_indicator_rows"): raise')])
    adapt("scenarios_r04",[
      ('expect(page.get_by_role("combobox",name="Estado de revisão: Enunciado")).to_be_enabled()',
       '''expect(page.get_by_role("group",name="Estado de revisão: Enunciado",exact=True).locator('[data-status="conferido_ok"]')).to_be_enabled()'''),
      ('        page.get_by_role("combobox",name="Estado de revisão: Enunciado").click()',
       '''        group=page.get_by_role("group",name="Estado de revisão: Enunciado",exact=True)
        expect(group.get_by_role("button")).to_have_count(4)
        group.scroll_into_view_if_needed()'''),
      ('        page.get_by_role("option",name="Conferido — OK",exact=True).click()',
       '''        ok=group.locator('[data-status="conferido_ok"]')
        ok.click()
        expect(ok).to_have_attribute("aria-pressed","true")
        assert all(x["status"]=="pendente" for x in checks_for())
        confirm_review(page)'''),
      ('        e.fill(NOTE);e.press("Tab")','''        e.fill(NOTE);e.press("Tab")
        assert all(not x["observacao"] for x in checks_for())
        confirm_review(page)'''),
      ('        page.get_by_role("button",name="Marcar todos os critérios como conferidos para a questão 114",exact=True).click()',
       '''        choices=page.locator('[data-criterion] button[data-status="conferido_ok"]')
        expect(choices).to_have_count(8)
        for i in range(8):
            choices.nth(i).click()
            expect(choices.nth(i)).to_have_attribute("aria-pressed","true")
        assert all(x["status"]=="pendente" for x in checks_for())
        confirm_review(page)'''),
      ('    def review_question(page):','''    def confirm_review(page):
        expect(page.get_by_text("Alterações ainda não salvas",exact=True)).to_be_visible()
        page.get_by_role("button",name="Salvar",exact=True).click()
        expect(page.get_by_text("Alterações ainda não salvas",exact=True)).to_have_count(0)
    def review_question(page):''')])

def contracts(f):
    import fixture
    f.reset("WD06-CONTRACT")
    def call(path,body=None):
        req=urllib.request.Request("http://127.0.0.1:4174/rest/v1/"+path,
            data=json.dumps(body).encode() if body else None,headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=4) as response:
                return response.status,json.load(response)
        except urllib.error.HTTPError as err:
            return err.code,json.load(err)
    view="review_indicator_rows?select=id,statuses&order=id.asc"
    code,data=call(view)
    assert code==200 and [r["id"] for r in data]==fixture.IDS
    assert all(set(r["statuses"])==set(fixture.CRITERIA) for r in data)
    assert sum("pendente" in r["statuses"].values() for r in data)==3
    assert call(view+"&offset=1&limit=2")== (200,data[1:3])
    assert call(view+"&ano=in.(2025)&prova=in.(ENEM)&or=(enunciado.ilike.*velocidade*,fonte.ilike.*velocidade*)")== (200,data[1:2])
    q=fixture.IDS[0]
    rows=[{k:r[k] for k in ("criterio","status","observacao","updated_at")} for r in f.snapshot()["question_review_checks"] if r["question_id"]==q]
    payload=dict(p_question_id=q,p_question_version=fixture.STAMP,p_checks=rows)
    rows[0]["status"]="conferido_ok"
    code,result=call("rpc/save_review_checklist",payload)
    assert code==200 and len(result["history"])==1 and call(view)[1][0]["statuses"][rows[0]["criterio"]]=="conferido_ok"
    saved=f.snapshot()
    assert call("rpc/save_review_checklist",payload)[0]==409 and f.snapshot()==saved
    f.reset("baseline")
    assert call(view)==(200,data)
    return dict(seed=True,pagination=True,filters=True,write_read=True,conflict=True,reset=True)
