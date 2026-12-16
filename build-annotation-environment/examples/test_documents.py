"""Synthetic document inventory and private reader checks."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import prepare
import reader
import team


class DocumentTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.inventory = self.root / "inventory.csv"
        self.extract = self.root / "sources.csv"
        self.inventory.write_text("id,document,name\nU1,a,Notice\nU1,b,Letter\nU2,a,Form\nU3,a,Notice\n")
        self.text = "id,document,text,private\nU1,b,Vote twice,secret\nU2,a,Text,secret\nU1,a,Vote 💡,secret\nU3,a,More,secret\n"
        self.extract.write_text(self.text, encoding="utf8")

    def plan(self):
        return prepare.prepare(HERE / "plan.json", self.extract, documents=self.inventory)

    def test_missing_extra_duplicate_and_blank(self):
        with self.assertRaises(ValueError):
            prepare.prepare(HERE / "plan.json", self.extract)
        for text in [self.text.replace("U1,b,Vote twice,secret\n", ""),
                     self.text + "U2,b,More,secret\n", self.text + "U2,a,Again,secret\n",
                     self.text.replace("Vote twice", " ")]:
            self.extract.write_text(text, encoding="utf8")
            with self.assertRaises(ValueError):
                self.plan()

    def test_scope_and_locators(self):
        plan = self.plan()
        self.assertEqual(plan["units"]["U1"], "Vote 💡\n\nVote twice")
        self.assertNotIn("secret", json.dumps(plan))
        dest = self.root / "trial"
        prepare.issue(plan, dest)
        folder = dest / "readers" / "reader-A"
        self.assertNotIn("U1", reader.Study(folder.parent / "reader-B").bootstrap()["documents"])
        app = reader.Study(folder)
        data = dict(index=0, revision=0, complete=True, value="Yes", missing="")
        with self.assertRaises(ValueError):
            app.save(dict(data, evidence="💡\n\nVote", start=5))
        status, event = app.save(dict(data, evidence="Vote", start=8))
        self.assertEqual((status, event["document"], event["document_start"], event["document_end"]),
                         (200, "b", 0, 4))
        self.assertEqual(reader.Study(folder).bootstrap()["saved"][0], event)
        for i, quote in [(1,"Text"), (2,"More")]:
            app.save(dict(data, index=i, evidence=quote))
        app.export()
        returned = folder / "return.json"
        packet = json.loads(returned.read_text())
        packet["documents"]["U1"].pop()
        returned.write_text(json.dumps(packet))
        with self.assertRaises(ValueError):
            team.ingest(dest / "owner", returned, "human")
        app.export()
        team.ingest(dest / "owner", returned, "human")
