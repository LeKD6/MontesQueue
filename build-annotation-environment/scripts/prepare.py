"""Preview a confirmed plan or issue isolated single-reviewer workspaces."""
import argparse
import csv
from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

from team import check, init, require

ROOT = Path(__file__).resolve().parents[1]


def unique(entries):
    obj = dict(entries)
    require(len(obj) == len(entries), "Duplicate JSON key. Check IDs and field names.")
    return obj


def document_rows(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        csv.field_size_limit(50_000_000)
        rows = csv.DictReader(handle, strict=True)
        names = rows.fieldnames or []
        require(len(names) == len(set(names)) and set(columns) <= set(names),
                "Check the document headings in " + path.name)
        for row in rows:
            require(None not in row and None not in row.values() and all(row[c].strip() for c in columns),
                    "Empty or malformed document row in " + path.name + " at line " + str(rows.line_num))
            yield row


def assemble_documents(inventory, source, id_col, text_col):
    """Join independent file and extract lists before creating any assignment."""
    require(len({id_col, text_col, "document", "name"}) == 4, "Use distinct document columns.")
    require(not inventory.samefile(source), "Use an independent inventory and a separate text CSV.")
    expected, extracts = {}, {}
    for path, column, target in [(inventory, "name", expected), (source, text_col, extracts)]:
        for row in document_rows(path, [id_col, "document", column]):
            key = row[id_col], row["document"]
            require(key not in target, "Repeated document in " + path.name + ": " + repr(key))
            target[key] = row[column]
    for key in expected:
        require(key in extracts, "Missing document text for " + repr(key))
    for key in extracts:
        require(key in expected, "Unexpected document text for " + repr(key))
    parts, documents = {}, {}
    for (unit, doc_id), name in expected.items():
        body = extracts[unit, doc_id].replace("\r\n", "\n").replace("\r", "\n")
        docs = documents.setdefault(unit, [])
        start = docs[-1]["to"] + 2 if docs else 0
        docs.append({"id": doc_id, "name": name, "from": start, "to": start + len(body)})
        parts.setdefault(unit, []).append(body)
    return {u: "\n\n".join(texts) for u, texts in parts.items()}, documents


def prepare(path, source=None, id_col="id", text_col="text", documents=None):
    plan = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(plan, dict) and not set(plan) - {
        "study", "version", "fields", "units", "assignments", "synthetic"
    }, "Use only the documented plan keys. Leave model results and owner notes separate.")
    if documents:
        require(source and "units" not in plan, "Use --documents with --csv and no inline units.")
        plan["units"], plan["documents"] = assemble_documents(documents, source, id_col, text_col)
    elif source:
        require("units" not in plan and id_col != text_col, "Use either inline units or distinct CSV columns.")
        plan["units"] = {}
        with source.open(encoding="utf-8-sig", newline="") as handle:
            csv.field_size_limit(50_000_000)
            rows = csv.DictReader(handle, strict=True)
            names = rows.fieldnames or []
            require(len(names) == len(set(names)) and {id_col,text_col} <= set(names),
                    "Check for missing or duplicate CSV headings.")
            require("document" not in names or "document" in (id_col, text_col),
                    "A document column needs --documents with a separate source inventory.")
            for r in rows:
                require(None not in r and None not in r.values(), "CSV row width mismatch.")
                require(r[id_col] not in plan["units"], "Duplicate CSV unit ID.")
                plan["units"][r[id_col]] = r[text_col]
    require(type(plan.get("synthetic", False)) is bool, "synthetic must be true or false.")
    for coder, ids in plan["assignments"].items():
        if ids == "*":
            plan["assignments"][coder] = list(plan["units"])
    check(plan)
    names = plan["assignments"]
    require(len({c.casefold() for c in names}) == len(names), "Coder IDs must differ beyond letter case.")
    for name, field in plan["fields"].items():
        allowed = {"type", "question", "help", "evidence", "allow_missing"}
        allowed |= {"min", "max"} if field["type"] == "numeric" else {"levels"}
        require(set(field) <= allowed, "Unsupported field option in " + name)
        require(isinstance(field.get("question"), str) and field["question"].strip(),
                "Write the question the reader sees for " + name)
        require(isinstance(field.get("help", ""), str), "Help must be text.")
        require(field.get("evidence") in ("none", "optional", "required"), "Set evidence for " + name)
        require(type(field.get("allow_missing")) is bool, "Set allow_missing for " + name)
    return plan


def issue(plan, dest):
    require(not dest.exists(), "Choose a new folder. Resume an existing study with its run.py.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Build all assignments in a private staging area. No raw input file is distributed.
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "study"
        init(stage / "owner", plan)
        for coder in plan["assignments"]:
            folder = stage / "readers" / coder
            folder.mkdir(mode=0o700, parents=True)
            shutil.copyfile(stage / "owner" / "packets" / (coder + ".json"), folder / "packet.json")
            for src, name in [("scripts/reader.py","run.py"), ("assets/reader.html","reader.html"),
                              ("scripts/mobile.py","mobile.py"), ("LICENSE","LICENSE"),
                              ("LICENSE-DOCUMENTATION","LICENSE-DOCUMENTATION")]:
                shutil.copyfile(ROOT / src, folder / name)
            if plan.get("synthetic"):
                (folder / "PRACTICE").touch()
            (folder / "START.txt").write_text(
                "Keep this folder private. Run python3 run.py --open here to start or resume.\n"
                "Use Save draft before leaving. A final decision is locked.\n"
                "After finishing, run python3 run.py --export and return only return.json to the owner.\n"
                "Keep progress.sqlite and the event history private. Back up the folder with the server stopped.\n",
                encoding="utf8")
        stage.rename(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--csv", type=Path)
    parser.add_argument("--documents", type=Path, help="Independent inventory CSV with unit ID, document and name.")
    parser.add_argument("--id-column", default="id")
    parser.add_argument("--text-column", default="text")
    parser.add_argument("--create", type=Path, help="Issue into a NEW directory. Omit for read-only preview.")
    args = parser.parse_args()
    plan = prepare(args.plan, args.csv, args.id_column, args.text_column, args.documents)
    if args.documents:
        print(sum(map(len, plan["documents"].values())), "documents matched to the inventory")
    people = plan["assignments"]
    counts = Counter(u for ids in people.values() for u in ids)
    print(f'{plan["study"]} ({plan["version"]}) | {len(counts)} units | {len(plan["fields"])} fields')
    for coder, units in people.items():
        print(f'{coder}: {len(units)} units, {len(units)*len(plan["fields"])} decisions')
    for a,b in combinations(people, 2):
        print(f'{a} and {b}: {len(set(people[a]).intersection(people[b]))} shared units')
    if len(people)>1 and max(counts.values())==1:
        print("No overlapping units. Human agreement cannot be estimated.")
    if args.create:
        issue(plan, args.create)
        print(f'Prepared {args.create}. Give each reader only their own readers/<ID> folder.')
    else:
        print("Preview only. No packets written.")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (KeyError, ValueError, TypeError, OSError, csv.Error, AttributeError) as exc:
        sys.exit(f"Check the plan and source files: {exc}")
