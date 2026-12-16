"""Local coordinator for independent human packets and normalized API results. Python 3.9+."""
import argparse
import csv
import html
import json
import math
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value),
            "Use short alphanumeric IDs (hyphen and underscore allowed).")
    return value


def check(study):
    slug(study["study"])
    slug(study["version"])
    for key in ["fields", "units", "assignments"]:
        require(isinstance(study[key], dict) and study[key], "Empty " + key)
        for name in study[key]:
            slug(name)
    for field in study["fields"].values():
        require(field["type"] in {"nominal", "ordinal", "numeric"}, "Invalid field type")
        if field["type"] == "numeric":
            require(all(type(field[b]) in (int,float) and math.isfinite(field[b]) for b in ("min","max") if b in field),
                    "Use finite numeric bounds.")
            require(field.get("min",-math.inf) <= field.get("max",math.inf), "Reversed numeric bounds.")
        if field["type"] != "numeric":
            levels = field["levels"]
            require(isinstance(levels, list) and len(levels) >= 2 and
                    all(isinstance(x, str) and x.strip() for x in levels) and
                    len(set(levels)) == len(levels), "Declare distinct labels in codebook order.")
    for source in study["units"].values():
        require(isinstance(source, str) and source.strip(), "Supply source text or a neutral locator.")
    for units in study["assignments"].values():
        require(isinstance(units, list) and units and len(set(units)) == len(units)
                and set(units) <= study["units"].keys(), "Invalid or repeated assignment.")
    require(set.union(*(set(x) for x in study["assignments"].values())) == study["units"].keys(),
            "Every unit needs an assignment.")


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf8")


def init(root, study):
    check(study)
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    with sqlite3.connect(root / "owner.sqlite") as db:
        db.executescript("""
          CREATE TABLE plan(body TEXT NOT NULL);
          CREATE TABLE ratings(kind TEXT, actor TEXT, unit TEXT, field TEXT, body TEXT, received TEXT,
                               PRIMARY KEY(kind,actor,unit,field));
          CREATE TABLE runs(actor TEXT PRIMARY KEY, metadata TEXT NOT NULL);
        """)
        db.execute("insert into plan values (?)", (json.dumps(study),))
    packets = root / "packets"
    packets.mkdir()
    for coder, units in study["assignments"].items():
        dump(packets / (coder + ".json"), {
            "study": study["study"], "version": study["version"], "coder": coder, "stage": "initial_independent",
            **({"documents": {u: study["documents"][u] for u in units}} if "documents" in study else {}),
            "fields": study["fields"], "units": {u: study["units"][u] for u in units},
            "ratings": [{"unit": u, "field": f, "value": None, "missing": "", "evidence": ""}
                        for u in units for f in study["fields"]]})


def record(db, study, kind, actor, row):
    unit, field = row["unit"], row["field"]
    require(unit in study["units"] and field in study["fields"], "Unknown unit or field.")
    if kind == "human":
        require(unit in study["assignments"][actor], "Unit not assigned to this coder.")
        require(set(row) <= {"unit","field","value","missing","evidence"}, "Unexpected human rating field.")
    value, missing = row["value"], row.get("missing", "")
    require(isinstance(missing, str) and (value is None) == bool(missing.strip()),
            "Supply a rating or an explicit reason it is missing, not both.")
    spec = study["fields"][field]
    if kind == "human" and "allow_missing" in spec:
        require(value is not None or spec["allow_missing"], "Missing responses are disabled.")
        quote = row.get("evidence", "")
        require(isinstance(quote, str) and (not quote or
                (quote.strip() and quote in study["units"][unit] and spec.get("evidence") != "none")),
                "Check the supporting text against the assigned source.")
        require(value is None or quote or spec.get("evidence") != "required", "Missing required evidence.")
    if value is not None:
        if spec["type"] == "numeric":
            require(type(value) in (float, int) and math.isfinite(value), "Expected a finite JSON number.")
            for bound, sign in [("min", 1), ("max", -1)]:
                require(bound not in spec or sign * value >= sign * spec[bound], "Rating outside bounds.")
        else:
            require(value in spec["levels"], "Unknown label for " + field)
    body = json.dumps(row, sort_keys=True, allow_nan=False)
    key = kind, actor, unit, field
    old = db.execute("select body from ratings where kind=? and actor=? and unit=? and field=?", key).fetchone()
    require(not old or old[0] == body, "Conflicting frozen rating; import rejected.")
    if not old:
        db.execute("insert into ratings values (?,?,?,?,?,?)", (*key, body, datetime.now(timezone.utc).isoformat()))


def ingest(root, path, kind):
    require((root / "owner.sqlite").is_file(), "Study not initialized.")
    with sqlite3.connect(root / "owner.sqlite") as db:
        study = json.loads(db.execute("select body from plan").fetchone()[0])
        if kind == "human":
            packet = json.loads(path.read_text(encoding="utf8"))
            actor = packet["coder"]
            require(packet.get("stage") == "initial_independent", "Only initial independent packets qualify.")
            require(actor in study["assignments"] and packet["study"] == study["study"] and
                    packet["version"] == study["version"], "Wrong study, version or coder.")
            units = study["assignments"][actor]
            require(packet["fields"] == study["fields"] and packet["units"] == {u:study["units"][u] for u in units},
                    "Packet differs from its issued sources or codebook.")
            if "documents" in study:
                require(packet.get("documents") == {u: study["documents"][u] for u in units},
                        "Document list differs from the assignment.")
            rows = packet["ratings"]
            expected = {(u,f) for u in units for f in study["fields"]}
            require(len(rows) == len(expected) and {(r["unit"],r["field"]) for r in rows} == expected,
                    "Return the complete packet with one decision per assignment.")
            for row in rows:
                record(db, study, kind, actor, row)
        else:
            seen = set()
            for line in path.read_text(encoding="utf8").splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                allowed = {"study","version","unit","field","run","provider","model","prompt_version","request_id","value","missing"}
                require(set(r) <= allowed, "Unexpected model field: normalize outputs before import.")
                require(r["study"] == study["study"] and r["version"] == study["version"], "Wrong study/version.")
                actor = slug(r["run"])
                metadata = {k:r[k] for k in ["provider","model","prompt_version"]}
                require(all(isinstance(v,str) and v.strip() for v in metadata.values()) and
                        isinstance(r["request_id"], str) and r["request_id"].strip(), "Missing API provenance.")
                require(not ({"api_key","authorization","headers"} & {k.lower() for k in r}), "Remove credentials.")
                key = (actor,r["unit"],r["field"])
                require(key not in seen, "Duplicate run/unit/field in batch.")
                seen.add(key)
                meta = json.dumps(metadata, sort_keys=True)
                db.execute("insert or ignore into runs values (?,?)", (actor,meta))
                require(db.execute("select metadata from runs where actor=?", (actor,)).fetchone()[0] == meta,
                        "Run ID reused with another model or prompt.")
                record(db, study, kind, actor, r)
            require(seen, "Empty model batch.")
    return report(root)


def write_table(path, columns, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)


def report(root):
    require((root / "owner.sqlite").is_file(), "Study not initialized.")
    with sqlite3.connect(root / "owner.sqlite") as db:
        db.execute("begin immediate")  # Serialize report snapshots across local imports.
        study = json.loads(db.execute("select body from plan").fetchone()[0])
        rows = [(*r[:4], json.loads(r[4])) for r in db.execute(
            "select kind,actor,unit,field,body from ratings order by kind,actor,unit,field")]
        total = sum(map(len,study["assignments"].values())) * len(study["fields"])
        done = sum(k == "human" for k,*_ in rows)
        if done != total:
            return f"{done}/{total} human decisions returned; report remains sealed."
        with tempfile.TemporaryDirectory(dir=root) as work:
            t = Path(work)
            write_table(t/"ratings.csv", ["kind","actor","unit","field","value","missing"],
                        [(k,a,u,f,r["value"],r.get("missing","")) for k,a,u,f,r in rows])
            write_table(t/"fields.csv", ["field","type","level","rank"],
                        [(f,s["type"],v,i) for f,s in study["fields"].items()
                         for i,v in enumerate(s.get("levels",[""]),1)])
            subprocess.run(["Rscript","--vanilla",str(Path(__file__).with_name("agreement.R")),str(t)], check=True)
            with (t/"metrics.csv").open(encoding="utf8") as f:
                metrics = list(csv.reader(f))
            esc = lambda v: html.escape(str(v))
            def table(lines):
                return "<table>" + "".join("<tr>"+"".join(f"<{tag}>{esc(v)}</{tag}>" for v in row)+"</tr>"
                                           for tag,row in [("th" if i==0 else "td",r) for i,r in enumerate(lines)])+"</table>"
            sections = []
            for group in ["Independent human ratings","Human and model ratings","Coverage","Model coverage"]:
                entries = [r for r in metrics[1:] if r[0]==group]
                if not entries:
                    continue
                notes = list(dict.fromkeys(r[-1] for r in entries))
                sections.append("<h2>"+esc(group)+"</h2><div>"+table([metrics[0][1:-1]]+
                                [r[1:-2]+[r[-2] if r[-2]=="Unavailable" else f"{float(r[-2]):.3f}"] for r in entries])+
                                "</div><details><summary>How to read these numbers</summary><ul>"+
                                "".join("<li>"+esc(n)+"</li>" for n in notes)+"</ul></details>")
            flagged = {}
            for kind,actor,unit,field,r in rows:
                if kind=="human" and r["value"] is not None:
                    flagged.setdefault((unit,field),[]).append((actor,r["value"]))
            differences = [[u,f,", ".join(f"{a}: {v}" for a,v in pairs)] for (u,f),pairs in sorted(flagged.items())
                           if len(set(v for _,v in pairs))>1]
            sections.append("<details><summary>Inspect differing independent ratings ("+str(len(differences))+
                            " unit–field pairs)</summary><div>"+table([["Unit","Field","Original ratings"]]+differences)+"</div></details>")
            page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Coding agreement</title><style>body{font:16px/1.55 system-ui;color:#192f37;max-width:68rem;margin:3rem auto;padding:0 1rem}
            h1,h2{line-height:1.15}h2{margin-top:2rem}div{overflow-x:auto}table{border-collapse:collapse;width:100%}
            th,td{text-align:left;padding:.55rem;border-bottom:1px solid #d4dfe1}th{background:#edf3f3}small{color:#465b60}</style>
            <main><small>STUDY OWNER · COMPLETED CODING</small><h1>Coding agreement</h1>"""
            if study.get("synthetic") is True:
                page += "<p><strong>Synthetic demonstration.</strong> These fictional ratings illustrate the report; they are not evidence of instrument quality.</p>"
            page += f"<p>{esc(study['study'])} · {esc(study['version'])} | {done}/{total} assigned decisions returned (includes explicit missing).</p>"
            page += "<p>Agreement describes how similarly raters coded the same units. It does not establish accuracy. Counts are specific to each comparison. These are descriptive point estimates.</p>"
            page += "".join(sections)+"</main></html>"
            (t/"dashboard.html").write_text(page,encoding="utf8")
            for name in ["metrics.csv","dashboard.html"]:
                os.replace(t/name,root/name)
        return f"Complete: {root/'dashboard.html'}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["init","human","model","report"])
    p.add_argument("owner_directory",type=Path)
    p.add_argument("input",type=Path,nargs="?")
    a = p.parse_args()
    require((a.input is None) == (a.action == "report"), "Check command arguments.")
    if a.action == "init":
        init(a.owner_directory,json.loads(a.input.read_text(encoding="utf8")))
        print("Prepared private owner directory and separate coder packets.")
    else:
        print(report(a.owner_directory) if a.action == "report" else ingest(a.owner_directory,a.input,a.action))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, TypeError, sqlite3.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"Stopped: {exc}")
