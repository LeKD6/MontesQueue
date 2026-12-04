"""Run from any directory: python3 path/to/examples/test_team.py"""
import contextlib
import csv
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
sys.dont_write_bytecode = True
from demo import HERE, run
from team import dump, ingest, init, report


class StudyTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)/"owner"
        self.plan = json.loads((HERE/"study.json").read_text())

    def finish_demo(self):
        with contextlib.redirect_stdout(io.StringIO()):
            run(self.root)

    def rows(self):
        with (self.root/"metrics.csv").open() as f:
            return list(csv.DictReader(f))

    def metric(self, field, name, actor=None):
        return next(r for r in self.rows() if r["Field"]==field and r["Statistic"]==name
                    and (not actor or r["Raters"]==actor))

    def test_hand_calculated_benchmarks(self):
        self.finish_demo()
        for f,s,target in [
                ("binding","Cohen's kappa",0),("binding","Exact agreement (proportion)",.5),
                ("binding","Krippendorff's alpha nominal",.125),("strength","Cohen's kappa (linear weights)",3/7),
                ("strength","Krippendorff's alpha ordinal",.5625),("detail","ICC(A,1)",10/13),
                ("detail","Mean absolute difference",1),("detail","Krippendorff's alpha interval",17/24),
                ("illustrative-detail-scale","Cronbach's alpha (raw)",8/9)]:
            with self.subTest(s=s):
                self.assertAlmostEqual(float(self.metric(f,s)["Estimate"]),target,places=5)
        self.assertNotIn("Cronbach",str([r for r in self.rows() if r["Section"]=="Independent human ratings"]))
        self.assertIn("Synthetic demonstration",(self.root/"dashboard.html").read_text())

    def test_partial_three_coder_overlap_and_single_rater_unit(self):
        p = self.plan
        p["assignments"]={"A":["U1","U2","U3"],"B":["U1","U2"],"C":["U1","U4"]}
        p["fields"]={"binding":p["fields"]["binding"]}; p["scales"]={}
        init(self.root,p)
        for who,values in [("C",["yes","yes"]),("B",["no","yes"]),("A",["no","yes",None])]:
            file = self.root/"packets"/(who+".json")
            packet=json.loads(file.read_text())
            self.assertNotIn("assignments",packet)
            for r,v in zip(packet["ratings"],values):
                r.update(value=v,missing="unreadable" if v is None else "")
            dump(file,packet)
            ingest(self.root,file,"human")
            self.assertEqual((self.root/"dashboard.html").exists(),who=="A")
        stat=self.metric("binding","Krippendorff's alpha nominal")
        # Pairable votes: no=2, yes=3. Observed D=2/5, expected D=12/20.
        self.assertEqual(stat["N"],"2")
        self.assertAlmostEqual(float(stat["Estimate"]),1/3,places=5)

    def test_no_overlap_constants_and_replay(self):
        self.plan["assignments"]={"A":["U1","U2"],"B":["U3","U4"]}
        init(self.root,self.plan)
        for a in ["A","B"]:
            file=self.root/"packets"/(a+".json"); p=json.loads(file.read_text())
            for r in p["ratings"]:
                f=self.plan["fields"][r["field"]]; r["value"]=f.get("levels",[1])[0]
            dump(file,p); ingest(self.root,file,"human")
        self.assertEqual(self.metric("binding","Cohen's kappa")["Estimate"],"Unavailable")
        self.assertEqual(self.metric("binding","Cohen's kappa")["N"],"0")
        self.assertEqual(self.metric("illustrative-detail-scale","Cronbach's alpha (raw)")["Estimate"],"Unavailable")
        before=(self.root/"metrics.csv").read_bytes(); ingest(self.root,file,"human")
        self.assertEqual(before,(self.root/"metrics.csv").read_bytes())
        p["ratings"][0]["value"]="yes"; dump(file,p)
        with self.assertRaisesRegex(ValueError,"Conflicting"):
            ingest(self.root,file,"human")

    def test_model_import_atomic_blind_and_refresh(self):
        init(self.root,self.plan)
        model=HERE/"model.jsonl"
        lines=model.read_text().splitlines()
        bad=json.loads(lines[-1]); bad["value"]="bad"
        file=self.root/"bad.jsonl"; file.write_text("\n".join(lines[:-1]+[json.dumps(bad)]))
        with self.assertRaisesRegex(ValueError,"Unknown label"): ingest(self.root,file,"model")
        with sqlite3.connect(self.root/"owner.sqlite") as db:
            self.assertEqual(db.execute("select count(*) from ratings").fetchone()[0],0)
        ingest(self.root,model,"model")
        self.assertFalse((self.root/"dashboard.html").exists())
        self.assertNotIn("demo-run",(self.root/"packets"/"reader-A.json").read_text())
        bad=json.loads(lines[0]); bad["prompt_version"]="different"; file.write_text(json.dumps(bad))
        with self.assertRaisesRegex(ValueError,"Run ID reused"): ingest(self.root,file,"model")

    def test_distinct_runs_do_not_change_human_results(self):
        self.finish_demo()
        before=[r for r in self.rows() if r["Section"]=="Independent human ratings"]
        lines=[json.loads(l) for l in (HERE/"model.jsonl").read_text().splitlines()]
        for r in lines: r.update(run="second-run",value="yes")
        testfile=self.root/"second.jsonl"; testfile.write_text("\n".join(map(json.dumps,reversed(lines))))
        ingest(self.root,testfile,"model")
        self.assertEqual(before,[r for r in self.rows() if r["Section"]=="Independent human ratings"])
        self.assertIn("second-run",(self.root/"dashboard.html").read_text())

    def test_solo_constant_and_missing(self):
        self.plan["assignments"]={"solo":list(self.plan["units"])}
        init(self.root,self.plan)
        file=self.root/"packets"/"solo.json"; p=json.loads(file.read_text())
        assisted = dict(p,stage="post_reveal"); dump(file,assisted)
        with self.assertRaisesRegex(ValueError,"independent"): ingest(self.root,file,"human")
        dump(file,p)
        with self.assertRaises(ValueError): ingest(self.root,file,"human")
        for r in p["ratings"]: r.update(value=None,missing="not applicable")
        dump(file,p); ingest(self.root,file,"human")
        self.assertEqual(self.metric("binding","Krippendorff's alpha nominal")["Estimate"],"Unavailable")
        self.assertEqual(self.metric("binding","Share of assignments with a rating")["Estimate"],"0.000000")

if __name__=="__main__":
    unittest.main()
