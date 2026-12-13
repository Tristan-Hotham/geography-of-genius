"""Step 03: the first edition's two planned tests (PLAN.md of edition one, hash checked), recomputed exactly as written
from the same three pinned inputs (biography file, OWID/Gapminder population, Natural Earth 1:110m Admin 0), without
DuckDB: births 1850 to 1899, four fields, one count per Wikidata ID, coordinate strictly inside exactly one polygon,
territories with a positive population in every year 1850 to 1899; H1 Europe against elsewhere, H2 composer ratio over
writer ratio, log ratio Wald intervals. Writes data/edition1.json and data/edition1_counts.csv."""
import csv
import gzip
import hashlib
import json
import math
import os
import numpy as np
import shapely
from scipy.stats import chi2, norm
from common import RAW, DATA, Z, ROOT, field_of, dump, NONEURO

ED1 = os.path.join(RAW, "ed1")
PLAN1 = os.path.join(ROOT, "qa", "edition1_PLAN.md")
assert hashlib.sha256(open(PLAN1, "rb").read()).hexdigest().upper() == \
    "35BD165F6E65EEBE7601AF187FE9F0A002E5FCA4E02D723A2235216D33611892", "edition-one plan changed"


def main():
    geo = json.load(open(os.path.join(ED1, "world.json"), encoding="utf8"))["features"]
    polys = [shapely.geometry.shape(g["geometry"]) for g in geo]
    codes = [dict(SDS="SSD", SAH="ESH", PSX="PSE").get(g["properties"]["ADM0_A3"], g["properties"]["ADM0_A3"]) for g in geo]
    pop = {}
    with open(os.path.join(ED1, "pop.csv"), encoding="utf8") as f:
        for a, c, y, v in list(csv.reader(f))[1:]:
            if len(c) == 3 and 1850 <= int(y) <= 1899:
                pop.setdefault(c, []).append((a, int(y), int(v)))
    units = {}
    for i, c in enumerate(codes):
        t = pop.get(c, [])
        if sorted(y for a, y, v in t) == list(range(1850, 1900)) and min(v for a, y, v in t) > 0:
            assert c not in units
            units[c] = [t[0][0], geo[i]["properties"]["CONTINENT"], sum(v for a, y, v in t)]
    rows, eds = [], {}
    with gzip.open(os.path.join(RAW, "people_1490_1959.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            b = float(r["birth"])
            fld = field_of(r["level3_main_occ"])
            if 1850 <= b <= 1899 and fld:
                def num(s):
                    try:
                        return float(s)
                    except ValueError:
                        return None
                rows.append((r["wikidata_code"], fld, num(r["bplo1"]), num(r["bpla1"])))
                eds[r["wikidata_code"]] = eds.get(r["wikidata_code"]) or (
                    int(float(r["number_wiki_editions"] or 0)),
                    sum(1 for e in r["list_wikipedia_editions"].split("|") if e[:-4] in NONEURO))
    pts = shapely.points([(x if x is not None else np.nan, y if y is not None else np.nan) for _, _, x, y in rows])
    idx, ix = shapely.STRtree(polys).query(pts, predicate="within")
    match = dict(zip(idx, ix))
    n = np.bincount(idx, minlength=len(rows))
    out = {}
    flow = dict(candidates=len(rows), missing_id=0, invalid_point=0, ambiguous_or_outside=0, no_panel=0, duplicates=0)
    for j, (key, fl, x, y) in enumerate(rows):
        if not key:
            flow["missing_id"] += 1
        elif x is None or y is None or not (-180 <= x <= 180 and -90 <= y <= 90):
            flow["invalid_point"] += 1
        elif n[j] != 1:
            flow["ambiguous_or_outside"] += 1
        elif codes[match[j]] not in units:
            flow["no_panel"] += 1
        elif key in out:
            flow["duplicates"] += 1
        else:
            out[key] = (codes[match[j]], fl)
    flow["retained"] = len(out)
    F = ["science", "writer", "composer", "inventor"]
    cnt = {c: {k: 0 for k in F} for c in units}
    for c, fl in out.values():
        cnt[c][fl] += 1

    def grp(g):
        cs = [c for c in units if g == "Combined" or (g == "Europe") == (units[c][1] == "Europe")]
        return [sum(units[c][2] for c in cs)] + [sum(cnt[c][k] for c in cs) for k in F]

    res = {"flow": flow, "units": len(units)}
    for g in ("Europe", "Elsewhere", "Combined"):
        v, *ns = grp(g)
        r = res[g] = {"resident_years": v}
        for fl, k in zip(F + ["all"], ns + [sum(ns)]):
            r[fl] = {"n": k, "rate_per_million": k * 5e7 / v,
                     "lo": (chi2.ppf(.025, 2 * k) / 2 if k else 0) * 5e7 / v, "hi": chi2.ppf(.975, 2 * k + 2) / 2 * 5e7 / v}
    e, b = grp("Europe"), grp("Elsewhere")

    def test(x, ns):
        se = math.sqrt(sum(1 / i for i in ns))
        lo, hi = x * math.exp(-se * Z), x * math.exp(se * Z)
        p = 2 * norm.sf(abs(math.log(x)) / se)
        v = "supported" if lo > 1 else "partly supported" if x > 1 else "not supported"
        return {"ratio": x, "lo": lo, "hi": hi, "p": p, "verdict": v}
    a, d = sum(e[1:]), sum(b[1:])
    res["H1"] = test(a * b[0] / (d * e[0]), [a, d])
    res["H2"] = test(e[3] * b[2] / (b[3] * e[2]), [e[3], b[2], b[3], e[2]])
    res["published"] = {"H1": ["11.120", "10.741", "11.513", "<0.000001", "supported"],
                        "H2": ["1.014", "0.923", "1.114", "0.774948", "partly supported"],
                        "retained": 18286, "units": 166}
    res["reproduced"] = ("%.3f" % res["H1"]["ratio"] == "11.120" and "%.3f" % res["H1"]["lo"] == "10.741" and
                         "%.3f" % res["H1"]["hi"] == "11.513" and "%.3f" % res["H2"]["ratio"] == "1.014" and
                         "%.3f" % res["H2"]["lo"] == "0.923" and "%.3f" % res["H2"]["hi"] == "1.114" and
                         flow["retained"] == 18286 and len(units) == 166)
    dump(res, "edition1.json", indent=1)
    with open(os.path.join(DATA, "edition1_counts.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["code", "name", "continent", "resident_years_1850_1899"] + F)
        for c in sorted(units):
            w.writerow([c, units[c][0], units[c][1], units[c][2]] + [cnt[c][k] for k in F])
    with open(os.path.join(DATA, "edition1_people.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["qid", "code", "continent", "field", "editions", "noneuro_editions"])
        for q in sorted(out):
            w.writerow([q, out[q][0], units[out[q][0]][1], out[q][1], *eds[q]])
    print(flow, len(units), res["H1"], res["H2"], "reproduced", res["reproduced"])


if __name__ == "__main__":
    main()
