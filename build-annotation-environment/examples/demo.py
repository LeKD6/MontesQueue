"""Run python3 examples/demo.py NEW-DIRECTORY to exercise the whole offline workflow."""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"scripts"))
from team import dump, ingest, init

def run(root):
    study = json.loads((HERE/"study.json").read_text())
    init(root, study)
    values = [
        [["no","no","yes","yes"], ["none","suggested","required","required"], [1,2,3,4], [2,4,6,8]],
        [["no","yes","no","yes"], ["none","required","suggested","required"], [2,3,4,5], [3,5,7,9]]]
    print(ingest(root,HERE/"model.jsonl","model"))
    for coder, columns in zip(study["assignments"],values):
        packet = json.loads((root/"packets"/(coder+".json")).read_text())
        for r in packet["ratings"]:
            r["value"] = columns[list(study["fields"]).index(r["field"])][list(study["units"]).index(r["unit"])]
            r["evidence"] = study["units"][r["unit"]]
        path = root/(coder+"-synthetic-return.json")
        dump(path,packet)
        print(ingest(root,path,"human"))

if __name__ == "__main__":
    run(Path(sys.argv[1]))
