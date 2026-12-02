#!/usr/bin/env python3
"""Generate data/funders.csv from programs.csv names + researched values in data/funder_research.json."""
import csv, json, pathlib
ROOT = pathlib.Path(__file__).parent
SHORT = {
 "Doris Duke Foundation":"Doris Duke Foundation","Andrew W. Mellon Foundation":"Mellon","Ford Foundation":"Ford",
 "William and Flora Hewlett Foundation":"Hewlett","David and Lucile Packard Foundation":"Packard",
 "John D. and Catherine T. MacArthur Foundation":"MacArthur","Gordon and Betty Moore Foundation":"Moore",
 "Walton Family Foundation":"Walton Family","Rockefeller Foundation":"Rockefeller Foundation",
 "Rockefeller Brothers Fund":"Rockefeller Brothers Fund","Carnegie Corporation of New York":"Carnegie Corp.",
 "Annie E. Casey Foundation":"Annie E. Casey","Conrad N. Hilton Foundation":"Hilton","Duke Endowment":"Duke Endowment",
 "John S. and James L. Knight Foundation":"Knight","Andy Warhol Foundation for the Visual Arts":"Warhol Foundation",
 "Open Society Foundations":"Open Society","Burroughs Wellcome Fund":"Burroughs Wellcome Fund",
 "John Templeton Foundation":"Templeton","Richard King Mellon Foundation":"Richard King Mellon",
 "New York Community Trust":"NY Community Trust","Laurie M. Tisch Illumination Fund":"Tisch Illumination Fund",
 "Bloomberg Philanthropies":"Bloomberg Philanthropies","American Heart Association":"American Heart Assoc.",
 "American Cancer Society":"American Cancer Society","Estée Lauder Companies Charitable Foundation":"Estée Lauder Cos.",
 "Joan Ganz Cooney and Holly Peterson Fund":"Cooney & Peterson Fund","Kenneth C. Griffin Charitable Fund":"Griffin Charitable Fund",
 "Sue Hostetler and Beau Wrigley Family Foundation":"Hostetler & Wrigley FF","LeRoy Neiman and Janet Byrne Neiman Foundation":"Neiman Foundation",
 "Joseph and Joan Cullman Foundation for the Arts":"Cullman Foundation","Aliad Fund at the Boston Foundation":"Aliad Fund",
 "Jon Stryker and Slobodan Randjelović":"Stryker & Randjelović","Jennifer and Jonathan Allan Soros":"J. & J. A. Soros",
 "MacKenzie Scott and Dan Jewett":"Scott & Jewett","UJA-Federation of New York":"UJA-Federation NY",
 "Deutsche Bank Americas Foundation":"Deutsche Bank Americas","Mike Kelley Foundation for the Arts":"Mike Kelley Foundation",
 "Stavros Niarchos Foundation":"Stavros Niarchos","Charles H. Revson Foundation":"Revson","Kapor Foundation":"Kapor",
 "Omidyar Network":"Omidyar Network","Mozilla Foundation":"Mozilla","Lumina Foundation":"Lumina",
 "Siegel Family Endowment":"Siegel Family Endowment","JPB Foundation":"JPB","Wallace Foundation":"Wallace",
 "Surdna Foundation":"Surdna","Wyss Foundation":"Wyss","Wells Fargo Foundation":"Wells Fargo Fdn.",
}
def short(n):
    if n in SHORT: return SHORT[n]
    for suf in (" Family Foundation"," Foundation"):
        if n.endswith(suf) and len(n) > len(suf) + 3: return n[: -len(suf)] + (" FF" if suf.startswith(" Family") else "")
    return n
names = sorted({n.strip() for r in csv.DictReader(open(ROOT/"data/programs.csv")) for n in r["funders"].split(";") if n.strip()})
res_path = ROOT/"data/funder_research.json"
res = json.loads(res_path.read_text()) if res_path.exists() else {}
with open(ROOT/"data/funders.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["name","short_name","endowment_usd","endowment_year","website","endowment_source","notes"])
    for n in names:
        r = res.get(n, {})
        w.writerow([n, short(n), r.get("endowment_usd",""), r.get("endowment_year",""), r.get("website",""),
                    r.get("endowment_source",""), r.get("note","")])
print(len(names), "funders written;", sum(1 for n in names if res.get(n,{}).get("endowment_usd")), "with endowment")
