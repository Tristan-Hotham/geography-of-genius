"""Random check, step 3 (run once): compare each of the 150 sampled records with its Wikidata entry (birth year, birthplace
position, occupation, sex) and write a first-pass verdict per row. The reviewer (an AI-assisted reading, Claude) then
read every flagged row and recorded the final verdict and a note in qa/random_check_seed20261212.csv. Not run by refresh.sh."""
import csv
import json
import math
import os
from common import QA, RAW, SEED_AUDIT

CK = os.path.join(RAW, "wikidata", "check")
people = json.load(open(os.path.join(CK, "people.json")))
places = json.load(open(os.path.join(CK, "birthplaces.json")))
occs = json.load(open(os.path.join(CK, "occupations.json")))
KEY = {"science": ["scientist", "physicist", "chemist", "mathematician", "biologist", "astronomer", "geologist", "statistician",
                   "computer scientist", "botanist", "zoologist", "naturalist", "entomologist", "physiologist", "geographer",
                   "meteorologist", "mineralogist", "biochemist", "geneticist", "ornithologist", "researcher", "professor",
                   "physician", "engineer", "economist", "paleontologist", "microbiologist", "pharmacologist", "university teacher"],
       "writer": ["writer", "novelist", "poet", "author", "playwright", "essayist", "journalist", "screenwriter", "dramatist",
                  "translator", "literary", "children's writer", "librettist", "lyricist", "biographer", "critic"],
       "composer": ["composer", "songwriter", "musician", "organist", "conductor", "pianist", "violinist"],
       "inventor": ["inventor", "engineer", "entrepreneur", "industrialist", "designer"]}


def vals(e, p):
    return [c["mainsnak"]["datavalue"]["value"] for c in e.get("claims", {}).get(p, []) if c["mainsnak"].get("datavalue")]


def hav(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 2 * 6371 * math.asin(math.sqrt(math.sin((d - b) / 2) ** 2 + math.cos(b) * math.cos(d) * math.sin((c - a) / 2) ** 2))


rows = list(csv.DictReader(open(os.path.join(QA, "random_check_sample_seed%d.csv" % SEED_AUDIT))))
out = []
for r in rows:
    e = people.get(r["qid"], {})
    yrs = []
    for v in vals(e, "P569"):
        t = v.get("time", "")
        try:
            yrs.append(int(t[1:5]) * (-1 if t.startswith("-") else 1))
        except ValueError:
            pass
    b = int(r["birth"])
    by = "unverifiable" if not yrs else "ok" if b in yrs else "minor" if min(abs(b - y) for y in yrs) <= 1 else "error"
    d = []
    bpl = []
    for v in vals(e, "P19"):
        pe = places.get(v["id"], {})
        bpl.append(pe.get("labels", {}).get("en", {}).get("value", v["id"]))
        for c in vals(pe, "P625"):
            if r["blon"]:
                d.append(hav(float(r["blon"]), float(r["blat"]), c["longitude"], c["latitude"]))
    pl = "unverifiable" if not d else "ok" if min(d) <= 25 else "error"
    ol = [occs.get(v["id"], {}).get("labels", {}).get("en", {}).get("value", v["id"]) for v in vals(e, "P106")]
    fo = "unverifiable" if not ol else "ok" if any(k in o.lower() for o in ol for k in KEY[r["field"]]) else "check"
    sx = {"Q6581097": "Male", "Q6581072": "Female"}
    ws = [sx.get(v["id"], "Other") for v in vals(e, "P21")]
    se = "unverifiable" if not ws or r["gender"] not in ("Male", "Female") else "ok" if r["gender"] in ws else "error"
    first = "error" if "error" in (by, pl, se) or fo == "check" else "ok"
    out.append({"qid": r["qid"], "name_if_born_before_1900": r["name"], "birth": b, "field": r["field"], "gender": r["gender"],
                "country": r["bcountry"], "wikidata_birth_years": " ".join(map(str, sorted(set(yrs)))), "birth_year": by,
                "wikidata_birthplaces": "; ".join(bpl), "km_to_wikidata_birthplace": "%.1f" % min(d) if d else "",
                "place": pl, "wikidata_occupations": "; ".join(ol[:6]), "field_check": fo, "sex": se, "first_pass": first,
                "verdict": first, "note": "", "evidence": "https://www.wikidata.org/wiki/" + r["qid"]})
with open(os.path.join(QA, "random_check_seed%d.csv" % SEED_AUDIT), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)
print(sum(o["first_pass"] == "error" for o in out))
