"""Step 07: audit by a separate code path. (a) Every country-period cell: people are re-read from the filtered source
rows, re-filtered, and re-placed with prepared-polygon tests (not the STRtree of step 04) and a plain nearest-polygon
search; person-years are recomputed with a plain loop. (b) Every town in any top list: births recounted by brute force
over all source rows. Any mismatch stops the build. Writes qa/audit_countries.csv, qa/audit_towns.csv and
data/audit.json."""
import csv
import gzip
import json
import math
import os
import numpy as np
import geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
from common import RAW, DATA, QA, PERIODS, field_of, load, dump

NE10 = os.path.join(RAW, "ne", "ne_10m_admin_0_countries.zip")
REMAP = {"SDS": "SSD", "PSX": "PSE", "SAH": "ESH", "KOS": "OWID_KOS"}


def source_rows():
    seen, out = set(), []
    with gzip.open(os.path.join(RAW, "people_1490_1959.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            fl = field_of(r["level3_main_occ"])
            b = float(r["birth"])
            if not fl or not (1500 <= b < 1950) or r["approx_birth"] == "century" or not r["wikidata_code"]:
                continue
            if r["wikidata_code"] in seen:
                continue
            seen.add(r["wikidata_code"])
            try:
                x, y = float(r["bplo1"]), float(r["bpla1"])
            except ValueError:
                continue
            if not (-180 <= x <= 180 and -90 <= y <= 90) or not (math.isfinite(x) and math.isfinite(y)):
                continue
            out.append((r["wikidata_code"], int(math.floor(b)), fl, x, y))
    return out


def main():
    rows = source_rows()
    g = gpd.read_file("zip://" + NE10)
    codes = [REMAP.get(c, c) for c in g.ADM0_A3]
    polys = list(g.geometry)
    pp = [prep(p) for p in polys]
    bounds = np.array([p.bounds for p in polys])
    g8 = g.to_crs(8857)
    from pyproj import Transformer
    tr = Transformer.from_crs(4326, 8857, always_xy=True)
    place = {}
    for q, b, fl, x, y in rows:
        cand = np.where((bounds[:, 0] <= x) & (bounds[:, 2] >= x) & (bounds[:, 1] <= y) & (bounds[:, 3] >= y))[0]
        pt = Point(x, y)
        hit = [i for i in cand if pp[i].contains(pt)]
        if len(hit) == 1:
            place[q] = codes[hit[0]]
            continue
        if len(hit) > 1:
            continue
        px, py = tr.transform(x, y)
        p8 = Point(px, py)
        best, bd = None, 25000.0
        for i in np.where((bounds[:, 0] <= x + 1) & (bounds[:, 2] >= x - 1) & (bounds[:, 1] <= y + 1) & (bounds[:, 3] >= y - 1))[0]:
            d = g8.geometry.iloc[i].distance(p8)
            if d <= bd:
                best, bd = i, d
        if best is not None:
            place[q] = codes[best]
    # person-years, plain loop
    pop = {}
    with open(os.path.join(RAW, "ed1", "pop.csv"), encoding="utf8") as f:
        for a, c, y, v in list(csv.reader(f))[1:]:
            pop.setdefault(c, {})[int(y)] = float(v)
    def py_of(c, p):
        s = pop[c]
        ys = sorted(k for k in s if 1400 <= k <= 1960)
        tot = 0.0
        for y in range(p, p + 50):
            lo = max(k for k in ys if k <= y)
            hi = min(k for k in ys if k > y) if y not in s else y
            if lo == hi or y in s:
                tot += s[y]
            else:
                t = (y - lo) / (hi - lo)
                tot += s[lo] * (s[hi] / s[lo]) ** t
        return tot
    mine = {}
    for q, b, fl, x, y in rows:
        c = place.get(q)
        if c is None:
            continue
        p = 1500 + (b - 1500) // 50 * 50
        for k in (fl, "all"):
            mine[(c, p, k)] = mine.get((c, p, k), 0) + 1
    bad = 0
    out = []
    with open(os.path.join(DATA, "country_counts.csv")) as f:
        for r in csv.DictReader(f):
            c, p = r["code"], int(r["period"])
            pyr = py_of(c, p)
            pyok = abs(pyr - int(r["person_years"])) <= max(2, 1e-9 * pyr)
            for k in ("science", "writer", "composer", "inventor", "all"):
                a, b = int(r[k]), mine.get((c, p, k), 0)
                ok = (a == b) and pyok
                bad += not ok
                out.append([c, p, k, a, b, int(r["person_years"]), round(pyr), "ok" if ok else "MISMATCH"])
    with open(os.path.join(QA, "audit_countries.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["code", "period", "field", "pipeline_count", "audit_count", "pipeline_person_years", "audit_person_years", "result"])
        w.writerows(out)
    # towns in top lists: brute-force recount (nearest by distance / radius, within radius)
    R = load("results.json")
    T = list(csv.DictReader(open(os.path.join(DATA, "towns_buringh.csv"))))
    tl = [(t["tid"], t["city"], math.radians(float(t["lat"])), math.radians(float(t["lon"])), float(t["r_km"])) for t in T]
    lat = np.array([t[2] for t in tl])
    lon = np.array([t[3] for t in tl])
    rk = np.array([t[4] for t in tl])
    want = set(x[0] for x in R["towns_over"]) | set(x[0] for x in R["towns_big"])
    for v in R["top_towns_rate"].values():
        want |= set(x[0] for x in v)
    tp = {(r["tid"], int(r["period"])): int(r["births"]) for r in csv.DictReader(open(os.path.join(DATA, "town_periods.csv")))}
    got, members = {}, {}
    for q, b, fl, x, y in rows:
        la, lo = math.radians(y), math.radians(x)
        d = 2 * 6371.0 * np.arcsin(np.sqrt(np.sin((lat - la) / 2) ** 2 + np.cos(la) * np.cos(lat) * np.sin((lon - lo) / 2) ** 2))
        ratio = np.where(d <= rk, d / rk, np.inf)
        j = int(np.argmin(ratio))
        if not np.isfinite(ratio[j]) or tl[j][0] not in want:
            continue
        p = 1500 + (b - 1500) // 50 * 50
        got[(tl[j][0], p)] = got.get((tl[j][0], p), 0) + 1
        members.setdefault(tl[j][0], []).append(q)
    tout, tbad = [], 0
    for t in sorted(want):
        for p in PERIODS:
            if (t, p) in tp:
                ok = tp[(t, p)] == got.get((t, p), 0)
                tbad += not ok
                tout.append([t, p, tp[(t, p)], got.get((t, p), 0), "ok" if ok else "MISMATCH"])
    with open(os.path.join(QA, "audit_towns.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tid", "period", "pipeline_births", "audit_births", "result"])
        w.writerows(tout)
    with open(os.path.join(QA, "audit_town_members.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["tid", "wikidata_ids"])
        for t in sorted(members):
            w.writerow([t, " ".join(sorted(members[t]))])
    res = {"country_cells": len(out), "country_mismatches": bad, "towns": len(want), "town_cells": len(tout),
           "town_mismatches": tbad}
    dump(res, "audit.json", indent=1)
    print(res)
    assert bad == 0 and tbad == 0, "audit mismatch"


if __name__ == "__main__":
    main()
