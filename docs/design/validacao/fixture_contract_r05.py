"""HTTP contract checks on the loopback fixture only, invoked after isolation proof."""
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode
from fixture import IDS

def verify_contract(fixture):
    fixture.reset("CONTRACT-R05")
    baseline=fixture.snapshot()
    report={"status":"FAIL","cases":[]}
    def request(method,query="",payload=None,prefer="return=representation"):
        req=Request("http://127.0.0.1:4174/rest/v1/questions"+query,
            data=json.dumps(payload).encode() if payload is not None else None,method=method,
            headers={"Content-Type":"application/json","Prefer":prefer})
        try:
            with urlopen(req,timeout=5) as r:
                body=r.read()
                return r.status,json.loads(body) if body else None
        except HTTPError as e:
            return e.code,json.loads(e.read())
    def run(label,fn):
        row={"test":label,"status":"FAIL"}
        try:
            row["observed"]=fn()
            row["status"]="PASS"
        except Exception as exc:
            row["error"]=repr(exc)
        report["cases"].append(row)
    def insert_batch():
        query="?"+urlencode({"columns":'"enunciado","numero","resposta"'})
        payload=[{"enunciado":"Contrato A","numero":"A","resposta":"B"},{"enunciado":"Contrato B","numero":"B","resposta":"C"}]
        status,body=request("POST",query,payload)
        assert status==200 and len(body)==2
        assert [x["enunciado"] for x in body]==["Contrato A","Contrato B"]
        assert len({x["id"] for x in body})==2
        assert not set(IDS).intersection(x["id"] for x in body)
        return {"status":status,"inserted":body}
    run("Inserção em lote com columns e representação",insert_batch)
    def minimal():
        status,body=request("POST","?"+urlencode({"columns":'"enunciado"'}),[{"enunciado":"Contrato C"}],"return=minimal")
        assert status==204 and body is None
        assert sum(x["enunciado"]=="Contrato C" for x in fixture.snapshot()["questions"])==1
        return {"status":status}
    run("Inserção com retorno mínimo",minimal)
    def invalid_columns():
        before=fixture.snapshot()
        status,body=request("POST","?"+urlencode({"columns":'"numero"'}),[{"enunciado":"Inválida"}])
        assert status==400 and "columns does not match" in body["message"]
        assert fixture.snapshot()==before
        return {"status":status,"body":body}
    run("Rejeitar columns incompatível sem mutação",invalid_columns)
    def atomic_duplicate():
        before=fixture.snapshot()
        status,body=request("POST","?"+urlencode({"columns":'"id","enunciado"'}),[{"id":"contract-new","enunciado":"Não persistir"},{"id":IDS[0],"enunciado":"Duplicada"}])
        assert status==400 and "duplicate" in body["message"]
        assert fixture.snapshot()==before
        return {"status":status,"body":body}
    run("Rejeitar lote com ID duplicado atomicamente",atomic_duplicate)
    def invalid_filter():
        before=fixture.snapshot()
        status,body=request("GET","?enunciado=invalid.test")
        assert status==400 and fixture.snapshot()==before
        return {"status":status,"body":body}
    run("Operador não suportado continua falhando",invalid_filter)
    def original_unchanged():
        current=fixture.snapshot()
        assert current["questions"][:4]==baseline["questions"]
        assert len(current["questions"])==7
        assert all(current[k]==baseline[k] for k in baseline if k!="questions")
        return {"original_count":4,"total":7}
    run("Preservação integral dos originais",original_unchanged)
    fixture.reset("baseline")
    report["reset_verified"]=fixture.snapshot()==baseline
    report["status"]="PASS" if report["reset_verified"] and all(c["status"]=="PASS" for c in report["cases"]) else "FAIL"
    return report
