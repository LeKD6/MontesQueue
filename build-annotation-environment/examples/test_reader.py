"""End-to-end synthetic assignment checks. Never touches the user's research project."""
import contextlib
import http.client
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"scripts"))
import prepare
import reader
import mobile
import team


class SetupChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name)
        self.study = self.path/"trial"
        self.plan = prepare.prepare(HERE/"plan.json", HERE/"notices.csv")
        self.a = self.study/"readers"/"reader-A"
        self.b = self.study/"readers"/"reader-B"

    def test_preview_and_duplicate_guards(self):
        self.assertFalse(self.study.exists())
        self.assertEqual(list(self.plan["units"]), self.plan["assignments"]["reader-A"])
        source = self.path/"data.csv"
        source.write_text("id,text,secret\nU1,test,hidden\nU1,other,hidden\n")
        with self.assertRaises(ValueError):
            prepare.prepare(HERE/"plan.json",source)
        source.write_text("id,text,secret\nU2,test,hidden\nU3,other,hidden\n")
        study = prepare.prepare(HERE/"plan.json",source)
        self.assertNotIn("hidden", json.dumps(study))
        prepare.issue(study,self.study)
        with self.assertRaises(ValueError):
            prepare.issue(study,self.study)

    def test_draft_restore_and_locked_final(self):
        self.plan["units"]["U1"]="A 💡 vote and a vote"
        prepare.issue(self.plan,self.study)
        app = reader.Study(self.a)
        data=dict(index=0,revision=0,complete=False,value="Yes",missing="",evidence="")
        self.assertEqual(app.save(data)[0],200)
        with self.assertRaises(ValueError):
            app.export()
        self.assertFalse((self.a/"return.json").exists())
        backup = self.path/"restore"
        shutil.copytree(self.a,backup)
        app=reader.Study(backup)
        self.assertEqual(app.bootstrap()["saved"][0]["value"],"Yes")
        self.assertEqual(app.save(data)[0],409)
        data.update(complete=True,revision=1)
        for quote in ("","unrelated","vote"):
            with self.assertRaises(ValueError):
                app.save(dict(data,evidence=quote))
        status,e=app.save(dict(data,evidence="vote",start=15))
        self.assertEqual((status,e["start"],e["end"]),(200,15,19))
        self.assertEqual(app.save(dict(data,value="No",revision=2,evidence="A"))[0],409)
        self.assertEqual(len(app.state()[0]),2)
        packet=backup/"packet.json"
        packet.write_bytes(packet.read_bytes()+b" ")
        with self.assertRaises(ValueError):
            reader.Study(backup)

    def test_numeric_ordinal_solo_and_missing(self):
        self.plan["assignments"]={"solo":list(self.plan["units"])}
        self.plan["fields"]={"count":dict(question="Count",type="numeric",min=0,max=2,
            allow_missing=True,evidence="none"),"priority":dict(question="Priority",type="ordinal",
            levels=["low","high"],allow_missing=False,evidence="optional")}
        prepare.issue(self.plan,self.study)
        app=reader.Study(self.study/"readers"/"solo")
        data=dict(index=0,revision=0,complete=True,value=None,missing="",evidence="")
        for bad in [True,-1,3,1e100,None,"0"]:
            with self.assertRaises(ValueError):
                app.save(dict(data,value=bad))
        for i in range(8):
            if i==1:
                with self.assertRaises(ValueError):
                    app.save(dict(data,index=i,missing="no text"))
            if i==2:
                app.save(dict(data,index=i,missing="No count given"))
            else:
                app.save(dict(data,index=i,value="high" if i%2 else 0))
        app.export()
        team.ingest(self.study/"owner",app.folder/"return.json","human")
        self.assertTrue((self.study/"owner"/"dashboard.html").is_file())

    def test_team_isolation_export_and_agreement(self):
        prepare.issue(self.plan,self.study)
        self.assertNotIn("U1", (self.b/"packet.json").read_text())
        self.assertNotIn("reader-A", (self.b/"packet.json").read_text())
        for folder in [self.a,self.b]:
            app=reader.Study(folder)
            for i,(unit,field) in enumerate(app.keys):
                app.save(dict(index=i,revision=0,complete=True,value="No" if unit in ["U1","U2"] else "Yes",
                              missing="",evidence="office"))
            app.export()
            bad = json.loads((folder/"return.json").read_text())
            for quote in ("", "unrelated"):
                bad["ratings"][0]["evidence"] = quote
                team.dump(self.path/"bad.json",bad)
                with self.assertRaises(ValueError):
                    team.ingest(self.study/"owner",self.path/"bad.json","human")
            team.ingest(self.study/"owner",folder/"return.json","human")
            self.assertEqual((self.study/"owner"/"dashboard.html").exists(),folder==self.b)
        self.assertIn("Cohen", (self.study/"owner"/"metrics.csv").read_text())

    def test_phone_uses_same_packet_and_revisions(self):
        prepare.issue(self.plan,self.study)
        with contextlib.ExitStack() as stack:
            backend=stack.enter_context(reader.build(self.a))
            proxy=stack.enter_context(mobile.ThreadingHTTPServer((mobile.LOCAL,0),mobile.Bridge))
            proxy.owner=("coder","https://demo.example")
            proxy.backend=backend.server_port
            for server in (backend,proxy):
                threading.Thread(target=server.serve_forever,daemon=True).start()
                stack.callback(server.shutdown)
            def request(server,endpoint,payload=None):
                headers={"Host":"demo.example","Tailscale-User-Login":"coder"} if server is proxy else {}
                conn=http.client.HTTPConnection(mobile.LOCAL,server.server_port,timeout=4)
                if payload:
                    headers.update({"Origin":"https://demo.example","Content-Type":"application/json",
                                    "X-Review-Token":backend.study.token})
                conn.request("POST" if payload else "GET",endpoint,json.dumps(payload) if payload else None,headers)
                reply=conn.getresponse()
                body=reply.read()
                conn.close()
                return reply.status,body
            self.assertEqual(request(proxy,"/dashboard")[0],200)
            self.assertEqual(request(backend,"/owner.sqlite")[0],404)
            data=dict(index=0,revision=0,complete=True,value="No",missing="",evidence="office")
            self.assertEqual(request(proxy,"/api/save",data)[0],200)
            self.assertEqual(request(proxy,"/api/save",data)[0],409)
            self.assertEqual(json.loads(request(backend,"/api/bootstrap")[1])["saved"]["0"]["value"],"No")


if __name__ == "__main__":
    unittest.main()
