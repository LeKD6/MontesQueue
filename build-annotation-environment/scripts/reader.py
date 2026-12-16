"""Standalone reader copied to each issued folder. Standard-library Python 3.9+."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import secrets
import sqlite3
import sys
import webbrowser

HERE = Path(__file__).resolve().parent
VERSION = "1.3.0"


def require(ok, why):
    if not ok:
        raise ValueError(why)


class Study:
    def __init__(self, folder):
        self.folder = folder
        raw = (folder/"packet.json").read_bytes()
        self.packet = packet = json.loads(raw)
        require(packet["stage"] == "initial_independent", "Expected an independent assignment.")
        self.keys = [(x["unit"], x["field"]) for x in packet["ratings"]]
        require(self.keys == [(u,f) for u in packet["units"] for f in packet["fields"]]
                and all(r == dict(unit=u,field=f,value=None,missing="",evidence="")
                        for (u,f),r in zip(self.keys,packet["ratings"])), "Use the blank issued packet.")
        self.documents = packet.get("documents", {})
        if "documents" in packet:
            require(self.documents.keys() == packet["units"].keys(), "Incomplete source list.")
            for unit, docs in self.documents.items():
                body = packet["units"][unit]
                pos, seen = 0, set()
                for d in docs:
                    require(d["id"] not in seen and d["from"] == pos and pos < d["to"] <= len(body)
                            and body[pos:d["to"]].strip(), "Invalid source document.")
                    seen.add(d["id"])
                    pos = d["to"] + 2
                require(docs and pos == len(body) + 2, "Incomplete source text.")
        self.digest = hashlib.sha256(raw).hexdigest()
        self.session = secrets.token_hex(12)
        self.token = secrets.token_urlsafe(32)
        self.page = (folder/"reader.html").read_bytes()
        self.path = folder/"progress.sqlite"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS assignment (id INTEGER PRIMARY KEY, sha TEXT)")
            db.execute("INSERT OR IGNORE INTO assignment VALUES(1,?)", (self.digest,))
            require(db.execute("SELECT sha FROM assignment WHERE id=1").fetchone()[0]==self.digest,
                    "Packet changed. Restore its matching backup before resuming.")
            db.execute("CREATE TABLE IF NOT EXISTS events (n INTEGER PRIMARY KEY, idx INTEGER, "
                       "revision INTEGER, body TEXT, UNIQUE(idx,revision))")

    def state(self):
        with closing(sqlite3.connect(self.path)) as db:
            events = [json.loads(r[0]) for r in db.execute("SELECT body FROM events ORDER BY n")]
        return events, {e["index"]: e for e in events}

    def bootstrap(self):
        _, current = self.state()
        return dict(token=self.token, documents=self.documents, practice=(self.folder/"PRACTICE").exists(),
                    study=self.packet["study"], version=self.packet["version"], coder=self.packet["coder"],
                    fields=self.packet["fields"], units=self.packet["units"], order=self.keys, saved=current)

    def save(self, data):
        i, rev, done = data["index"], data["revision"], data["complete"]
        require(type(i) is int and 0 <= i < len(self.keys) and type(rev) is int
                and type(done) is bool, "Check assignment and revision.")
        unit, field = self.keys[i]
        spec, text = self.packet["fields"][field], self.packet["units"][unit]
        value, quote, reason = data["value"], data["evidence"], data["missing"]
        start = data.get("start")
        require(isinstance(quote,str) and isinstance(reason,str), "Enter text for evidence and missing reasons.")
        reason = reason.strip()
        require(not reason or (spec["allow_missing"] and value is None), "Choose a value or a permitted missing reason.")
        if value is not None:
            if spec["type"] == "numeric":
                require(type(value) in (int,float) and math.isfinite(value)
                        and spec.get("min",-math.inf)<=value<=spec.get("max",math.inf),
                        "Enter a number within the displayed bounds.")
            else:
                require(value in spec["levels"], "Choose a listed answer.")
        require(not done or value is not None or reason, "Choose an answer before finishing.")
        if quote:
            require(quote.strip() and spec["evidence"]!="none", "Check the evidence rule.")
            if start is None:
                start = text.find(quote)
                require(start == text.rfind(quote), "That wording repeats. Select the intended occurrence in the text.")
            require(type(start) is int and start>=0 and text.startswith(quote,start),
                    "Use the exact words from this source.")
        else:
            start = None
            require(not done or reason or spec["evidence"]!="required", "Attach the supporting words first.")
        event = dict(index=i,unit=unit,field=field,revision=rev+1,complete=done,value=value,
                     missing=reason,evidence=quote,start=start,end=None if start is None else start+len(quote),
                     session=self.session,saved=datetime.now(timezone.utc).isoformat())
        if quote and self.documents:
            doc = next((d for d in self.documents[unit] if d["from"] <= start and event["end"] <= d["to"]), None)
            require(doc, "Choose one excerpt from a single document.")
            event.update(document=doc["id"], document_start=start-doc["from"], document_end=event["end"]-doc["from"])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            previous=db.execute("SELECT revision,body FROM events WHERE idx=? ORDER BY revision DESC LIMIT 1",(i,)).fetchone()
            if rev != (previous[0] if previous else 0) or (previous and json.loads(previous[1])["complete"]):
                return 409, {"error":"A newer or final answer exists. Reload to see the saved work."}
            db.execute("INSERT INTO events(idx,revision,body) VALUES(?,?,?)",(i,rev+1,json.dumps(event,allow_nan=False)))
        return 200,event

    def export(self):
        events, current = self.state()
        output = dict(self.packet)
        output["ratings"] = [{k:current[i][k] for k in ("unit","field","value","missing","evidence")}
                             for i in range(len(self.keys)) if i in current and current[i]["complete"]]
        history = dict(study=output["study"],coder=output["coder"],version=output["version"],
                       instrument=VERSION,stage=output["stage"],packet_sha256=self.digest,
                       offsets="zero-based Unicode code points, end exclusive",events=events)
        def write(name, obj):
            path = self.folder/name
            raw = json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False).encode("utf8")
            tmp = path.with_suffix(".tmp-"+secrets.token_hex(6))
            tmp.write_bytes(raw)
            os.replace(tmp,path)
        write("history.json",history)
        write("current.json",dict(packet_sha256=self.digest,answers=list(current.values())))
        require(len(output["ratings"]) == len(self.keys), "Progress exported. Finish every decision before returning the packet.")
        write("return.json",output)


class Reader(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def send(self,status,obj):
        html = isinstance(obj,bytes)
        body = obj if html else json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type",("text/html" if html else "application/json")+"; charset=utf-8")
        self.send_header("Cache-Control","private, no-store")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (self.headers.get_all("Host")==[host] and
                self.headers.get_all("Origin", [] if self.command=="POST" else ["http://"+host])==["http://"+host])

    def do_GET(self):
        if not self.allowed():
            return self.send(403,{})
        if self.path in ("/","/dashboard"):
            return self.send(200,self.server.study.page)
        if self.path=="/api/bootstrap":
            return self.send(200,self.server.study.bootstrap())
        self.send(404,{})

    def do_POST(self):
        study=self.server.study
        if self.path!="/api/save" or not self.allowed() or self.headers.get("X-Review-Token")!=study.token:
            return self.send(403,{"error":"Reload this assignment and check your session."})
        try:
            size=int(self.headers["Content-Length"])
            require(0<size<=262144 and self.headers.get_content_type()=="application/json","Check request size or format.")
            data=json.loads(self.rfile.read(size))
            status,result=study.save(data)
        except (TypeError, KeyError, OverflowError, json.JSONDecodeError):
            status,result=400,{"error":"Invalid decision."}
        except ValueError as exc:
            status,result=422,{"error":str(exc)}
        self.send(status,result)


def build(folder,port=0):
    study=Study(folder)
    server=ThreadingHTTPServer(("127.0.0.1",port),Reader)
    server.study=study
    return server


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--open",action="store_true")
    parser.add_argument("--export",action="store_true")
    args=parser.parse_args()
    if args.export:
        Study(HERE).export()
        print("Ready. Return only return.json to the owner. Keep history.json and current.json private.")
        return
    with build(HERE,args.port) as server:
        url=f"http://127.0.0.1:{server.server_port}/dashboard"
        print(url,flush=True)
        if args.open:
            webbrowser.open(url)
        server.serve_forever()


if __name__=="__main__":
    os.umask(0o077)
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (ValueError,OSError,sqlite3.Error) as exc:
        sys.exit(str(exc))
