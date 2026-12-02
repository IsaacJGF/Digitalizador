"""Disposable, in-memory, loopback-only PostgREST subset. Never use production."""
import json
import re
import csv
import io
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

IDS = [f"00000000-0000-4000-8000-{i:012d}" for i in range(1, 5)]
GROUP = "00000000-0000-4000-8000-000000000099"
STAMP = "2025-01-01T00:00:00Z"
CRITERIA = ["texto_base", "enunciado", "alternativas", "gabarito", "imagens",
            "formatacao", "dados_prova", "classificacao"]

def item(n, name, **extra):
    return {"id": f"10000000-0000-4000-8000-{n:012d}", "nome": name, "ativo": True, **extra}

def initial():
    areas = [item(1, "Mecânica"), item(2, "Óptica")]
    contents = [item(3, "Cinemática", area_id=areas[0]["id"]),
                item(4, "Dinâmica", area_id=areas[0]["id"]),
                item(5, "Espelhos", area_id=areas[1]["id"])]
    subs = [item(6, "Movimento uniforme", conteudo_id=contents[0]["id"]),
            item(7, "Forças", conteudo_id=contents[1]["id"]),
            item(8, "Reflexão", conteudo_id=contents[2]["id"])]
    qs = []
    for i, (num, year, proof, area, content, sub, text) in enumerate([
        ("114","2025","ENEM","Mecânica","Cinemática","Movimento uniforme","WD01 SINTÉTICA — Um móvel percorre 20 m em 5 s."),
        ("115","2025","ENEM","Mecânica","Cinemática","Movimento uniforme","WD01 SINTÉTICA — Determine a velocidade média."),
        ("87","2024","PAS 1","Mecânica","Dinâmica","Forças","WD01 SINTÉTICA — Um bloco recebe uma força."),
        ("102","2024","ENEM","Óptica","Espelhos","Reflexão","WD01 SINTÉTICA — Um raio incide no espelho."),
    ]):
        qs.append(dict(id=IDS[i], numero=num, ano=year, prova=proof, instituicao="Instituição fictícia",
            fonte=f"{proof} {year}", enunciado=text, tipo="multipla_escolha", resposta="A",
            alternativas=[{"letra": a, "texto": str(j+1)} for j,a in enumerate("ABCDE")],
            disciplina="Física", area_geral=area, conteudo_principal=content, subconteudo_principal=sub,
            conteudo=content, conteudos_relacionados=[], tags=[], tags_livres=[], observacoes="Fixture WD01",
            grupo_id=GROUP if i<2 else None, referencia_texto="Texto-base fictício" if i<2 else None,
            referencia_fonte="Material sintético" if i<2 else None, referencia_texto_apos=None,
            referencia_imagens_extra=[], tem_equacao=False, tem_imagem=False, created_at=STAMP, updated_at=STAMP))
    checks = [dict(question_id=q["id"], criterio=c, status="pendente" if i!=3 else "conferido_ok",
                   observacao="",updated_at=STAMP) for i,q in enumerate(qs) for c in CRITERIA]
    return {"questions":qs, "catalog_areas":areas,"catalog_conteudos":contents,"catalog_subconteudos":subs,
            "catalog_relacionados":[item(9,"Grandezas")],"catalog_tags":[item(10,"Sintética")],
            "catalog_provas":[item(11,"ENEM"),item(12,"PAS 1")],
            "catalog_instituicoes":[item(13,"Instituição fictícia")],
            "question_review_checks":checks,"question_review_history":[]}

def queue(db):
    result=[]
    for q in db["questions"]:
        checks=[c for c in db["question_review_checks"] if c["question_id"]==q["id"]]
        done=sum(c["status"] in ("conferido_ok","nao_se_aplica") for c in checks)
        pending=sum(c["status"]=="pendente" for c in checks)
        result.append({**q,"total_criteria":8,"completed_criteria":done,"pending_criteria":pending,
            "attention_criteria":8-done-pending,"is_complete":done==8,"adjustment_count":0,"last_adjustment_at":None})
    return result

def value(s):
    return s.strip('"')

def predicate(row, col, expression):
    op, _, arg = expression.partition(".")
    v=row.get(col)
    if op=="not": return not predicate(row,col,arg)
    if op=="eq": return str(v).lower()==arg.lower()
    if op=="neq": return str(v).lower()!=arg.lower()
    if op=="is": return v is None if arg=="null" else str(v).lower()==arg.lower()
    if op=="in": return str(v) in [value(x) for x in arg.strip("()").split(",")]
    if op in ("gte","lte","gt","lt"):
        a,b=str(v or ""),arg
        return {"gte":a>=b,"lte":a<=b,"gt":a>b,"lt":a<b}[op]
    if op=="ilike": return arg.strip("%*").casefold() in str(v or "").casefold()
    if op in ("ov","cs"): return bool(set(v or []) & set(arg.strip("{}").split(",")))
    raise ValueError("unsupported operator: "+op)

def matches(row, params):
    for col, vals in params.items():
        if col in {"select","order","limit","offset","on_conflict","columns"}: continue
        for val in vals:
            if col=="or":
                clauses=val.strip("()").split(",")
                if not any(predicate(row,*c.split(".",1)) for c in clauses): return False
            elif not predicate(row,col,val): return False
    return True

class Fixture:
    def __init__(self):
        self.db=initial()
        self.events=[]
        self.lock=threading.RLock()
        self.case_id="baseline"
        owner=self
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def send(self, code, body=None, count=None, offset=0):
                data=json.dumps(body,ensure_ascii=False).encode() if body is not None else b""
                self.send_response(code)
                self.send_header("Content-Type","application/json")
                self.send_header("Access-Control-Allow-Origin","*")
                self.send_header("Access-Control-Allow-Methods","GET,HEAD,POST,PATCH,DELETE,OPTIONS")
                self.send_header("Access-Control-Allow-Headers",self.headers.get("Access-Control-Request-Headers","authorization, apikey, content-type, x-client-info, prefer, range"))
                self.send_header("Access-Control-Expose-Headers","Content-Range")
                if count is not None:
                    n=len(body) if isinstance(body,list) else (1 if body else 0)
                    self.send_header("Content-Range",f"{offset}-{offset+n-1}/{count}" if n else f"*/{count}")
                self.send_header("Content-Length",str(len(data) if self.command!="HEAD" else 0))
                self.end_headers()
                if self.command!="HEAD" and data: self.wfile.write(data)
            def do_OPTIONS(self): self.send(204)
            def do_GET(self): self.handle_request()
            def do_HEAD(self): self.handle_request()
            def do_POST(self): self.handle_request()
            def do_PATCH(self): self.handle_request()
            def do_DELETE(self): self.handle_request()
            def handle_request(self):
                u=urlsplit(self.path)
                table=u.path.removeprefix("/rest/v1/")
                event={"method":self.command,"resource":table,"status":500,"case_id":owner.case_id,"query":parse_qs(u.query)}
                with owner.lock:
                    try:
                        if not u.path.startswith("/rest/v1/"):
                            event["status"]=404; event["response_error"]={"message":"fixture: unsupported endpoint"}; self.send(404,event["response_error"]); return
                        if table=="rpc/count_catalog_usage" and self.command=="POST":
                            payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
                            columns={"area":"area_geral","conteudo":"conteudo_principal","subconteudo":"subconteudo_principal","relacionado":"conteudos_relacionados","tag":"tags_livres","prova":"prova","instituicao":"instituicao"}
                            column=columns[payload["_kind"]]
                            name=payload["_name"]
                            count=sum(name in q.get(column,[]) if isinstance(q.get(column),list) else q.get(column)==name for q in owner.db["questions"])
                            event["status"]=200; self.send(200,count); return
                        if table=="question_review_queue": data=queue(owner.db)
                        elif table in owner.db: data=owner.db[table]
                        else:
                            event["status"]=404; event["response_error"]={"message":"fixture: unsupported table"}; self.send(404,event["response_error"]); return
                        p=parse_qs(u.query)
                        if "columns" in p and self.command!="POST":
                            raise ValueError("columns is only supported for insertion")
                        selected=[r for r in data if matches(r,p)]
                        if self.command in ("POST","PATCH","DELETE"):
                            if table=="question_review_queue": raise ValueError("read-only derived view")
                            if self.command=="POST":
                                payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
                                incoming=payload if isinstance(payload,list) else [payload]
                                event["payload"]=payload
                                if not incoming or not all(isinstance(row,dict) for row in incoming):
                                    raise ValueError("expected a nonempty object or array of objects")
                                if "columns" in p:
                                    if len(p["columns"])!=1:raise ValueError("expected a single columns parameter")
                                    declared=next(csv.reader(io.StringIO(p["columns"][0])))
                                    if not declared or any(not re.fullmatch(r"[a-z_][a-z0-9_]*",x) for x in declared):
                                        raise ValueError("invalid columns parameter")
                                    if len(set(declared))!=len(declared):raise ValueError("duplicate columns")
                                    if set(declared)!=set().union(*(set(row) for row in incoming)):
                                        raise ValueError("columns does not match payload keys")
                                selected=[]
                                occupied={row.get("id") for row in data if row.get("id")}
                                for row in incoming:
                                    if table=="questions" and not isinstance(row.get("enunciado"),str):
                                        raise ValueError("questions require a string enunciado")
                                    row={"id":str(uuid.uuid4()),"created_at":STAMP,"updated_at":STAMP,**row}
                                    if not row["id"] or row["id"] in occupied:
                                        raise ValueError("duplicate or empty fixture id")
                                    occupied.add(row["id"])
                                    selected.append(row)
                                data.extend(selected)
                                event["inserted_ids"]=[row["id"] for row in selected]
                            elif self.command=="PATCH":
                                payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
                                event["payload"]=payload
                                if not isinstance(payload,dict):raise ValueError("PATCH requires object")
                                for row in selected: row.update(payload)
                            else:
                                for row in selected: data.remove(row)
                            if "return=representation" not in self.headers.get("Prefer",""):
                                event["status"]=204;self.send(204);return
                        for order in reversed(p.get("order",[""])[0].split(",")):
                            if not order: continue
                            col,_,direction=order.partition(".")
                            selected.sort(key=lambda r:str(r.get(col) or ""),reverse=direction.startswith("desc"))
                        count=len(selected)
                        offset=int(p.get("offset",["0"])[0])
                        limit=int(p.get("limit",[str(count)])[0])
                        if self.headers.get("Range"):
                            m=re.fullmatch(r"(\d+)-(\d+)",self.headers["Range"])
                            if m: offset=int(m[1]);limit=int(m[2])-offset+1
                        selected=selected[offset:offset+limit]
                        columns=p.get("select",["*"])[0]
                        if columns!="*":
                            selected=[{k:r.get(k) for k in columns.split(",")} for r in selected]
                        if "vnd.pgrst.object" in self.headers.get("Accept",""):
                            if len(selected)!=1:
                                event["status"]=406;event["response_error"]={"message":"fixture: expected one row"};self.send(406,event["response_error"]);return
                            result=selected[0]
                        else: result=selected
                        event["status"]=200;self.send(200,result,count,offset)
                    except Exception as exc:
                        event["status"]=400
                        event["response_error"]={"message":"fixture: "+str(exc)}
                        self.send(400,event["response_error"])
                    finally: owner.events.append(event)
        self.server=ThreadingHTTPServer(("127.0.0.1",4174),Handler)
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
    def reset(self, case_id):
        with self.lock:
            self.db=initial()
            self.case_id=case_id
    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.db))
    def close(self):
        self.server.shutdown()
        self.server.server_close()
