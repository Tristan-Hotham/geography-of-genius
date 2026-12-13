"""Step 09: the interactive page. Writes page_data.json (hexagons, towns, countries, the people lists, chart data) and
index.html from code/page_template.html, with every number from data/results.json."""
import csv
import gzip
import json
import math
import os
from collections import defaultdict
from common import ROOT, DATA, PERIODS, FIELDS, AI_STATEMENT, PAGE_URL, DOI_URL, REPO_URL, BYLINE, AFFIL, YEAR, sig2
from facts import (R, F, E1, E2, E3, E4, ED1, OVER, BIG, ERRLINE, THREATS, GENIUS, EARLY, nice, town_name, hex_name,
                   CNAME, TOWNS, GEON)
import hexgrid

ALLF = FIELDS + ["all"]


def r4(x):
    return round(float(x), 4)


def main():
    top = json.load(open(os.path.join(DATA, "top_people.json")))
    # hexagons
    hx = defaultdict(lambda: {"py": [0] * 9, **{f: [0] * 9 for f in ALLF}, "c": ""})
    for r in csv.DictReader(open(os.path.join(DATA, "hex_counts.csv"))):
        h = hx[r["hex"]]
        k = PERIODS.index(int(r["period"]))
        h["py"][k] = int(r["person_years"]) // 50          # mean residents in the half century
        for f in ALLF:
            h[f][k] = int(r[f])
        h["c"] = r["country"]
    hexes = []
    for hid in sorted(hx):
        h = hx[hid]
        if sum(h["all"]) == 0:
            continue
        ring = hexgrid.polygon_ll(hid, 2)
        if ring is None:
            continue
        hexes.append({"id": hid, "g": ring[:-1], "n": hex_name(hid), "c": h["c"], "py": h["py"],
                      **{f[0]: h[f] for f in ALLF}})
    # towns: Buringh (rates) and GeoNames (counts only)
    tp = defaultdict(lambda: {f: [0] * 9 for f in ALLF})
    for r in csv.DictReader(gzip.open(os.path.join(DATA, "people.csv.gz"), "rt", encoding="utf-8")):
        if r["town"]:
            k = PERIODS.index(int(r["period"]))
            tp[r["town"]][r["field"]][k] += 1
            tp[r["town"]]["all"][k] += 1
    oe = {r["tid"]: r for r in csv.DictReader(open(os.path.join(DATA, "town_oe.csv")))}
    towns = []
    for t in sorted(tp):
        if t in TOWNS:
            T = TOWNS[t]
            pop = [float(T[str(p)]) if T[str(p)] not in ("", "nan") else None for p in PERIODS]
            pop_end = [float(T[str(p + 50)]) if T[str(p + 50)] not in ("", "nan") else None for p in PERIODS]
            mp = [round(1000 * (a + (b if b is not None else a)) / 2) if (a is not None and a >= 5) else 0 for a, b in zip(pop, pop_end)]
            o = oe.get(t)
            towns.append({"id": t, "n": nice(T["city"]), "k": T["country"], "x": r4(T["lon"]), "y": r4(T["lat"]), "mp": mp,
                          "oe": [round(float(o["oe"]), 2), round(float(o["oe_lo"]), 2), round(float(o["oe_hi"]), 2),
                                 round(float(o["expected"]), 1)] if o else None,
                          **{f[0]: tp[t][f] for f in ALLF}})
        elif t in GEON:
            G = GEON[t]
            towns.append({"id": t, "n": G["name"], "k": CNAME.get(G["cc"], G["cc"]), "x": r4(G["lon"]), "y": r4(G["lat"]),
                          "mp": None, "oe": None, **{f[0]: tp[t][f] for f in ALLF}})
    # countries
    ctry = defaultdict(lambda: {"py": [0] * 9, **{f: [0] * 9 for f in ALLF}})
    cont = {}
    for r in csv.DictReader(open(os.path.join(DATA, "country_counts.csv"))):
        c = ctry[r["code"]]
        k = PERIODS.index(int(r["period"]))
        c["py"][k] = int(r["person_years"]) // 50
        for f in ALLF:
            c[f][k] = int(r[f])
        cont[r["code"]] = r["continent"]
    countries = [{"id": c, "n": CNAME.get(c, c), "eu": cont[c] == "Europe", "py": v["py"], **{f[0]: v[f] for f in ALLF}}
                 for c, v in sorted(ctry.items())]
    people = {"t": top["town"], "h": top["hex"], "c": top["country"]}
    centres = {f: [[round(R["centres"][f][str(p)]["lon"], 3), round(R["centres"][f][str(p)]["lat"], 3)] for p in PERIODS]
               for f in ["all"] + FIELDS}
    charts = {
        "e1": [[E1["periods"][str(p)][k] for k in ("rr", "lo", "hi")] for p in PERIODS],
        "e1f": {f: [E1["by_field"][f][str(p)]["rr"] if E1["by_field"][f][str(p)]["n_O"] >= 10 else None for p in PERIODS]
                for f in FIELDS},
        "ed1": {"h1": [ED1["H1"]["ratio"], ED1["H1"]["lo"], ED1["H1"]["hi"]],
                "h1c": [E3["subsets"]["all"]["rr"], E3["subsets"]["all"]["lo"], E3["subsets"]["all"]["hi"]],
                "h2": [ED1["H2"]["ratio"], ED1["H2"]["lo"], ED1["H2"]["hi"]]},
        "e2": [["Capital or university town (E2)", E2["rr"], E2["lo"], E2["hi"]],
               ["Capital, separate term", E2["separate"]["cap"]["rr"], E2["separate"]["cap"]["lo"], E2["separate"]["cap"]["hi"]],
               ["University town, separate term", E2["separate"]["uni"]["rr"], E2["separate"]["uni"]["lo"], E2["separate"]["uni"]["hi"]],
               ["Without the 10 largest towns", E2["without_10_largest"]["rr"], E2["without_10_largest"]["lo"], E2["without_10_largest"]["hi"]],
               ["Town radii halved", E2["radii_halved"]["rr"], E2["radii_halved"]["lo"], E2["radii_halved"]["hi"]]],
        "e3": [["All people (edition one)", *[E3["subsets"]["all"][k] for k in ("rr", "lo", "hi")]],
               ["In 3+ language editions (E3)", *[E3["subsets"]["ed3"][k] for k in ("rr", "lo", "hi")]],
               ["In 5+ editions", *[E3["subsets"]["ed5"][k] for k in ("rr", "lo", "hi")]],
               ["In 10+ editions", *[E3["subsets"]["ed10"][k] for k in ("rr", "lo", "hi")]],
               ["In a non-European-language edition", *[E3["subsets"]["noneuro"][k] for k in ("rr", "lo", "hi")]]],
        "e4": [[E4["periods"][str(p)][k] for k in ("gini_composer_matched", "gini_science_matched", "D", "lo", "hi")] for p in PERIODS],
        "women": {f: [R["women"][f][str(p)]["share"] if R["women"][f][str(p)]["n"] >= 30 else None for p in PERIODS] for f in FIELDS},
    }
    data = {"periods": PERIODS, "hexes": hexes, "towns": towns, "countries": countries, "people": people, "centres": centres,
            "charts": charts}
    s = json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    open(os.path.join(ROOT, "page_data.json"), "w").write(s)
    # page
    tpl = open(os.path.join(ROOT, "code", "page_template.html")).read()
    over_rows = "".join("<li><b>%s</b> <span>%s born, %s expected for its size, country and half century (about %s times; "
                        "%s to %s)</span></li>" % (o[1], o[3], sig2(o[4]), sig2(o[5]), sig2(o[6]), sig2(o[7])) for o in OVER[:10])
    big_rows = "".join("<li><b>%s</b> <span>%s born against %s expected: about %s times (%s to %s)%s</span></li>" % (
        b[1], "{:,}".format(b[3]), "{:,}".format(int(round(b[4]))), sig2(b[5]), sig2(b[6]), sig2(b[7]),
        ", below" if b[7] < 1 else ", above" if b[6] > 1 else "") for b in BIG[:12])
    sub = {
        "{{TITLE}}": "The Geography of Genius", "{{BYLINE}}": BYLINE, "{{AFFIL}}": AFFIL, "{{YEAR}}": YEAR,
        "{{DOI_URL}}": DOI_URL, "{{REPO_URL}}": REPO_URL, "{{PAGE_URL}}": PAGE_URL, "{{AI}}": AI_STATEMENT,
        "{{ERRLINE}}": ERRLINE, "{{THREATS}}": THREATS, "{{OVER}}": over_rows, "{{BIGROWS}}": big_rows, "{{GENIUS}}": GENIUS, "{{EARLY}}": EARLY,
        "{{META_DESC}}": ("Where scientists, writers, composers and inventors recorded in a database of notable people were born, "
                          "1500 to 1949, against the population of the time: hexagons, towns, fields and movement."),
    }
    for k, v in F.items():
        sub["{{F_%s}}" % k] = str(v)
    for k, v in sub.items():
        tpl = tpl.replace(k, v)
    assert "{{" not in tpl.replace("{{IMG", ""), [x for x in tpl.split("{{")[1:4]]
    open(os.path.join(ROOT, "index.html"), "w").write(tpl)
    print("page data KB", len(s) // 1024, "hexes", len(hexes), "towns", len(towns))


if __name__ == "__main__":
    main()
