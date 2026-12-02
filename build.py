#!/usr/bin/env python3
"""Inline data/programs.csv and data/funders.csv into index.html as JSON.

index.html is both the source and the deployed file. The JSON lives between
the markers `/*DATA-START*/` and `/*DATA-END*/`; this script rewrites only
that span, so the page stays a single self-contained file.
"""
import csv, json, re, pathlib

ROOT = pathlib.Path(__file__).parent


def num(s):
    s = (s or "").strip().replace(",", "").replace("$", "")
    if not s:
        return None
    try:
        v = float(s)
        return int(v) if v.is_integer() else v
    except ValueError:
        return None


def main():
    programs = []
    with open(ROOT / "data/programs.csv", newline="") as f:
        for i, r in enumerate(csv.DictReader(f)):
            programs.append({
                "id": f"p{i}",
                "name": r["program"].strip(),
                "area": r["ddf_program_area"].strip(),
                "year": num(r["year"]),
                "total": num(r["total_amount_usd"]),
                "ddfShare": num(r["ddf_share_usd"]),
                "funders": [x.strip() for x in r["funders"].split(";") if x.strip()],
                "source": r["source_url"].strip(),
                "confidence": r["confidence"].strip(),
                "note": r.get("notes", "").strip(),
            })
    funders = []
    with open(ROOT / "data/funders.csv", newline="") as f:
        for r in csv.DictReader(f):
            funders.append({
                "name": r["name"].strip(),
                "short": r.get("short_name", "").strip() or r["name"].strip(),
                "endowment": num(r["endowment_usd"]),
                "endowmentYear": num(r["endowment_year"]),
                "website": r["website"].strip(),
                "endowmentSource": r.get("endowment_source", "").strip(),
            })

    # Every funder named in a program must exist in funders.csv.
    known = {f["name"] for f in funders}
    missing = sorted({n for p in programs for n in p["funders"]} - known)
    if missing:
        raise SystemExit("funders.csv is missing: " + "; ".join(missing))

    blob = json.dumps({"programs": programs, "funders": funders}, ensure_ascii=False)
    html_path = ROOT / "index.html"
    html = html_path.read_text()
    new, n = re.subn(r"/\*DATA-START\*/.*?/\*DATA-END\*/",
                     lambda _: "/*DATA-START*/" + blob + "/*DATA-END*/", html, flags=re.S)
    if n != 1:
        raise SystemExit("DATA markers not found exactly once in index.html")
    html_path.write_text(new)
    print(f"inlined {len(programs)} programs, {len(funders)} funders")


if __name__ == "__main__":
    main()
