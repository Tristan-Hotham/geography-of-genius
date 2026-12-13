"""Step 04: the extension's people table. From the filtered biography table (step 02): four fields, births 1500 to 1949,
one row per Wikidata ID; each birth (and death) point placed in a present-day country (Natural Earth 1:10m, nearest
within 25 km for coastal points), a 100 km hexagon (Equal Earth) and a town (Buringh's European towns first, then a
GeoNames town of 5,000+ today for naming and counts only). Writes data/people.csv.gz (CC BY-NC-SA 4.0: it holds rows
derived from the source; names only for people born before 1900) and data/flow_ext.json."""
import csv
import gzip
import json
import math
import os
import zipfile
import numpy as np
import pandas as pd
import geopandas as gpd
import shapely
from pyproj import Transformer
from scipy.spatial import cKDTree
from common import RAW, DATA, field_of, dump, PERIODS, NONEURO
import hexgrid

NE10 = os.path.join(RAW, "ne", "ne_10m_admin_0_countries.zip")
REMAP = {"SDS": "SSD", "PSX": "PSE", "SAH": "ESH", "KOS": "OWID_KOS"}


def countries():
    g = gpd.read_file("zip://" + NE10)
    g["code"] = [REMAP.get(c, c) for c in g.ADM0_A3]
    g = g[["code", "ADMIN", "CONTINENT", "geometry"]].rename(columns={"ADMIN": "name", "CONTINENT": "continent"})
    return g.sort_values("code").reset_index(drop=True)


def assign_country(C, lon, lat):
    """Index into C for each point (-1 if none): strictly inside one polygon, else the nearest polygon within 25 km."""
    pts = shapely.points(np.c_[lon, lat])
    out = np.full(len(lon), -1)
    ok = np.isfinite(lon) & np.isfinite(lat)
    tree = shapely.STRtree(C.geometry.values)
    pi, gi = tree.query(pts[ok], predicate="within")
    okidx = np.where(ok)[0]
    cnt = np.bincount(pi, minlength=ok.sum())
    first = {}
    for a, b in zip(pi, gi):
        first.setdefault(a, b)
    for k, j in enumerate(okidx):
        if cnt[k] == 1:
            out[j] = first[k]
    # nearest within 25 km for the rest (measured in Equal Earth metres)
    rest = np.where(ok & (out < 0))[0]
    if len(rest):
        C8857 = C.to_crs(8857)
        tr = Transformer.from_crs(4326, 8857, always_xy=True)
        x, y = tr.transform(lon[rest], lat[rest])
        p8 = shapely.points(np.c_[x, y])
        t8 = shapely.STRtree(C8857.geometry.values)
        ii, gg = t8.query_nearest(p8, max_distance=25000, all_matches=False)
        for a, b in zip(ii, gg):
            out[rest[a]] = b
    return out


def unitvec(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]


CC2 = {"Albania": "AL", "Andorra": "AD", "Austria": "AT", "Belarus": "BY", "Belgium": "BE", "Bosnia Herzegovina": "BA",
       "Bulgaria": "BG", "Croatia": "HR", "Cyprus": "CY", "Czech rep.": "CZ", "Denmark": "DK", "Estonia": "EE", "Finland": "FI",
       "France": "FR", "Germany": "DE", "Greece": "GR", "Hungary": "HU", "Iceland": "IS", "Ireland": "IE", "Italy": "IT",
       "Kosovo": "XK", "Latvia": "LV", "Lithuania": "LT", "Luxemburg": "LU", "Malta": "MT", "Moldova": "MD", "Montenegro": "ME",
       "Netherlands": "NL", "North Macedonia": "MK", "Norway": "NO", "Poland": "PL", "Portugal": "PT", "Romenia": "RO",
       "Russia": "RU", "Serbia": "RS", "Slovakia": "SK", "Slovenia": "SI", "Spain": "ES", "Sweden": "SE", "Switzerland": "CH",
       "Turkey": "TR", "UK": "GB", "Ukraine": "UA"}


NAME_CONFLICT = {"Swidnik"}   # Buringh's point is Swidnica (Schweidnitz), its name Swidnik near Lublin


def _norm(x):
    import unicodedata
    x = unicodedata.normalize("NFKD", str(x)).encode("ascii", "ignore").decode().lower()
    return " ".join(x.replace("-", " ").replace("'", " ").split())


def validate_buringh(T):
    """Coordinate check (deviation D4, after the independent review): each Buringh town is matched by name or synonym to
    GeoNames places of 5,000+ in the same country. Kept if its coordinate is valid and within 25 km of a same-name place; repaired to the GeoNames point if it is not and the match is unambiguous (one
    candidate, or the most populous at least three times the next); dropped otherwise. Towns with no GeoNames match keep
    their coordinate if it is valid and falls inside their country (unverified). Writes qa/buringh_coordinate_review.csv."""
    from scipy.spatial import cKDTree
    cols = ["gid", "name", "ascii", "alt", "lat", "lon", "fclass", "fcode", "cc", "cc2", "a1", "a2", "a3", "a4", "pop", "elev",
            "dem", "tz", "mod"]
    with zipfile.ZipFile(os.path.join(RAW, "geonames", "cities5000.zip")) as z:
        g = pd.read_csv(z.open("cities5000.txt"), sep="\t", header=None, names=cols,
                        usecols=["gid", "name", "ascii", "alt", "lat", "lon", "cc", "pop"], quoting=csv.QUOTE_NONE,
                        dtype={"gid": int, "name": str, "ascii": str, "alt": str, "cc": str}, keep_default_na=False)
    idx, prim = {}, {}
    for r in g.itertuples():
        for nm in {r.name, r.ascii} | set(r.alt.split(",")):
            k = _norm(nm)
            if k:
                idx.setdefault((r.cc, k), set()).add(r.Index)
        for nm in {r.name, r.ascii}:
            prim.setdefault((r.cc, _norm(nm)), set()).add(r.Index)
    syn = pd.read_excel(os.path.join(RAW, "buringh", "buringh.xlsx")).iloc[:, [0, 1, 3]].drop_duplicates()
    syn.columns = ["city", "syn", "country"]
    synd = {(a, c): str(b) for a, b, c in zip(syn.city, syn.syn, syn.country)}
    C = countries()

    def km(lon1, lat1, lon2, lat2):
        u = unitvec(np.array([lon1, lon2], float), np.array([lat1, lat2], float))
        return float(2 * 6371 * np.arcsin(min(1, np.linalg.norm(u[0] - u[1]) / 2)))

    def dm(x):
        s_ = -1 if x < 0 else 1
        x = abs(x)
        return s_ * (int(x) + (x - int(x)) * 100 / 60)

    def unamb(cs):
        cs = sorted(cs, key=lambda i: (-g["pop"].iloc[i], g.gid.iloc[i]))
        ok = len(cs) == 1 or g["pop"].iloc[cs[0]] >= 3 * g["pop"].iloc[cs[1]]
        return cs[0], ok

    rows, keep = [], []
    for t in T.itertuples():
        cc = CC2.get(t.country, "")
        names = [t.city] + [x for x in synd.get((t.city, t.country), "").split(",") if x.strip()]
        cand, pc = set(), set()
        for nm in names:
            cand |= idx.get((cc, _norm(nm)), set())
        pc = prim.get((cc, _norm(t.city)), set())
        valid = -90 <= t.lat <= 90 and -180 <= t.lon <= 180
        status, d, glat, glon, why = "", np.nan, np.nan, np.nan, ""
        if valid and cand:
            dd = sorted((km(t.lon, t.lat, g.lon.iloc[i], g.lat.iloc[i]), i) for i in cand)
            d, near = dd[0]
            dmd = sorted((km(dm(t.lon), dm(t.lat), g.lon.iloc[i], g.lat.iloc[i]), i) for i in cand)
            if t.city in NAME_CONFLICT:
                status, why = "dropped", "name and coordinate point to different towns"
            elif d <= 10:
                status, why = "ok", "within 10 km of a same-name place"
            elif dmd[0][0] <= 5:
                status, why = "repaired", "degrees and minutes read as decimals"
                glat, glon = g.lat.iloc[dmd[0][1]], g.lon.iloc[dmd[0][1]]
            elif d <= 25:
                status, why = "ok", "within 25 km of a same-name place"
            elif pc:
                best, ok = unamb(pc)
                if ok and g["pop"].iloc[best] >= 20000:
                    status, why = "repaired", "misplaced; one large same-name place in the country"
                    glat, glon = g.lat.iloc[best], g.lon.iloc[best]
            if not status:
                inside = assign_country(C, np.array([t.lon]), np.array([t.lat]))[0] >= 0
                status, why = "dropped", "same-name place far away; true position not certain"
        elif not valid:
            if cand:
                best, ok = unamb(cand)
                if ok:
                    status, why = "repaired", "garbled coordinate; unambiguous same-name place"
                    glat, glon = g.lat.iloc[best], g.lon.iloc[best]
                else:
                    status, why = "dropped", "garbled coordinate; ambiguous name"
            else:
                status, why = "dropped", "garbled coordinate; no same-name place"
        else:
            inside = assign_country(C, np.array([t.lon]), np.array([t.lat]))[0] >= 0
            status, why = ("unverified", "no same-name place of 5,000+ today") if inside else ("dropped", "outside any country")
        rows.append([t.tid, t.city, t.country, t.lat, t.lon, glat, glon, "" if np.isnan(d) else round(d, 1), status, why])
        keep.append(status)
    R = pd.DataFrame(rows, columns=["tid", "city", "country", "lat", "lon", "geonames_lat", "geonames_lon", "km_to_geonames",
                                    "status", "reason"])
    os.makedirs(os.path.join(os.path.dirname(DATA), "qa"), exist_ok=True)
    R.to_csv(os.path.join(os.path.dirname(DATA), "qa", "buringh_coordinate_review.csv"), index=False, lineterminator="\n")
    T = T.copy()
    T["coord_status"] = keep
    rep = T.coord_status == "repaired"
    T.loc[rep, "lat"] = R.loc[rep.values, "geonames_lat"].values
    T.loc[rep, "lon"] = R.loc[rep.values, "geonames_lon"].values
    # Pest is listed apart from Buda until 1850 ("for >1900 see Buda"): the two are merged into one Budapest, so that the
    # births at Budapest's single Wikidata point meet the population of both halves
    ib, ip = T.index[T.city == "Buda"], T.index[T.city.str.startswith("Pest (")]
    if len(ib) == 1 and len(ip) == 1:
        for y in range(1500, 2001, 50):
            if y in T.columns:
                T.loc[ib[0], y] = np.nansum([T.loc[ib[0], y], T.loc[ip[0], y]])
        T.loc[ib[0], "city"] = "Budapest (Buda and Pest)"
        T.loc[ip[0], "coord_status"] = "merged"
        R.loc[R.tid == T.loc[ip[0], "tid"], ["status", "reason"]] = ["merged", "merged into Buda as Budapest"]
    # a repaired point that lands within 5 km of another town would take that town's births: dropped
    okT = T[T.coord_status.isin(["ok", "unverified"])]
    tree = cKDTree(unitvec(okT.lon.values, okT.lat.values))
    for i in T.index[T.coord_status == "repaired"]:
        if tree.query_ball_point(unitvec(np.array([T.lon[i]]), np.array([T.lat[i]]))[0], r=5 / 6371):
            T.loc[i, "coord_status"] = "dropped"
            R.loc[R.tid == T.tid[i], ["status", "reason"]] = ["dropped", "repaired point within 5 km of another town"]
    R.to_csv(os.path.join(os.path.dirname(DATA), "qa", "buringh_coordinate_review.csv"), index=False, lineterminator="\n")
    return T[T.coord_status.isin(["ok", "unverified", "repaired"])].reset_index(drop=True)


def buringh():
    d = pd.read_excel(os.path.join(RAW, "buringh", "buringh.xlsx"))
    d.columns = ["city", "syn", "iso", "country", "loc", "lat", "lon", "elev", "year", "pop", "source", "nature"]
    for c in ("lat", "lon"):
        d[c] = d[c].astype(str).str.replace(",", ".").astype(float)
    d["key"] = d.city.astype(str) + "|" + d.country.astype(str) + "|" + d.lat.round(2).astype(str) + "|" + d.lon.round(2).astype(str)
    towns = d.drop_duplicates("key")[["key", "city", "country", "lat", "lon"]].sort_values("key").reset_index(drop=True)
    towns["tid"] = ["B%04d" % i for i in range(len(towns))]
    piv = d.pivot_table(index="key", columns="year", values="pop", aggfunc="first")
    nat = d.pivot_table(index="key", columns="year", values="nature", aggfunc="first")
    towns = towns.merge(piv, left_on="key", right_index=True)
    for y in range(1500, 1951, 50):
        towns["est%d" % y] = towns.key.map(nat[y]).fillna("").astype(str) if y in nat.columns else ""
    towns = validate_buringh(towns)
    p1900 = towns[1900].fillna(0).clip(lower=0)
    towns["r_km"] = np.clip(3 + 0.5 * np.sqrt(p1900), 5, 20)
    return towns


def geonames():
    cols = ["gid", "name", "ascii", "alt", "lat", "lon", "fclass", "fcode", "cc", "cc2", "a1", "a2", "a3", "a4", "pop", "elev",
            "dem", "tz", "mod"]
    with zipfile.ZipFile(os.path.join(RAW, "geonames", "cities5000.zip")) as z:
        g = pd.read_csv(z.open("cities5000.txt"), sep="\t", header=None, names=cols, usecols=["gid", "name", "lat", "lon", "cc", "pop"],
                        quoting=csv.QUOTE_NONE, dtype={"gid": int, "name": str, "cc": str}, keep_default_na=False)
    return g.sort_values("gid").reset_index(drop=True)


def assign_town(T, lon, lat, radius_km, prefix):
    """Nearest town (by distance / radius) whose radius contains the point; returns ids ('' if none) and distance."""
    R = 6371.0
    tree = cKDTree(unitvec(T.lon.values, T.lat.values))
    q = unitvec(lon, lat)
    ok = np.isfinite(lon) & np.isfinite(lat)
    rmax = float(np.max(radius_km))
    chord = 2 * np.sin(rmax / R / 2)
    ids = np.array([""] * len(lon), dtype=object)
    best = np.full(len(lon), np.inf)
    lists = tree.query_ball_point(q[ok], r=chord)
    for k, j in enumerate(np.where(ok)[0]):
        for t in sorted(lists[k]):
            d = 2 * R * np.arcsin(min(1.0, np.linalg.norm(q[j] - tree.data[t]) / 2))
            rr = radius_km[t]
            if d <= rr and d / rr < best[j]:
                best[j] = d / rr
                ids[j] = prefix + str(T.iloc[t]["tid"] if "tid" in T.columns else T.iloc[t]["gid"])
    return ids


def num(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else np.nan
    except ValueError:
        return np.nan


def main():
    rows, seen = [], set()
    flow = {"read": 0, "not_field": 0, "outside_1500_1949": 0, "century_precision": 0, "duplicate_id": 0, "missing_id": 0}
    with gzip.open(os.path.join(RAW, "people_1490_1959.csv.gz"), "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            flow["read"] += 1
            fl = field_of(r["level3_main_occ"])
            if not fl:
                flow["not_field"] += 1
                continue
            b = float(r["birth"])
            if not (1500 <= b < 1950):
                flow["outside_1500_1949"] += 1
                continue
            if r["approx_birth"] == "century":
                flow["century_precision"] += 1
                continue
            q = r["wikidata_code"]
            if not q:
                flow["missing_id"] += 1
                continue
            if q in seen:
                flow["duplicate_id"] += 1
                continue
            seen.add(q)
            eds = [e for e in r["list_wikipedia_editions"].split("|") if e]
            nonE = sum(1 for e in eds if e[:-4] in NONEURO)
            rows.append(dict(qid=q, birth=int(math.floor(b)), field=fl, gender=r["gender"], name=r["name"].replace("_", " "),
                             editions=int(float(r["number_wiki_editions"] or 0)), noneuro_editions=nonE,
                             sole_edition=eds[0][:-4] if len(eds) == 1 else "",
                             blon=num(r["bplo1"]), blat=num(r["bpla1"]), dlon=num(r["dplo1"]), dlat=num(r["dpla1"]),
                             death=num(r["death"]), readers=num(r["wiki_readers_2015_2018"]),
                             visrank=num(r["ranking_visib_5criteria"])))
    P = pd.DataFrame(rows).sort_values("qid").reset_index(drop=True)
    P["period"] = ((P.birth - 1500) // 50) * 50 + 1500
    bad = ~(P.blon.between(-180, 180) & P.blat.between(-90, 90))
    P.loc[bad, ["blon", "blat"]] = np.nan
    badd = ~(P.dlon.between(-180, 180) & P.dlat.between(-90, 90))
    P.loc[badd, ["dlon", "dlat"]] = np.nan
    flow["candidates"] = len(P)
    flow["no_birth_point"] = int(P.blon.isna().sum())
    C = countries()
    bi = assign_country(C, P.blon.values, P.blat.values)
    P["bcountry"] = [C.code[i] if i >= 0 else "" for i in bi]
    P["bcontinent"] = [C.continent[i] if i >= 0 else "" for i in bi]
    di = assign_country(C, P.dlon.values, P.dlat.values)
    P["dcountry"] = [C.code[i] if i >= 0 else "" for i in di]
    flow["birth_point_no_country"] = int(((P.bcountry == "") & P.blon.notna()).sum())
    # hexagons
    # snapped to the centre of the 0.25 degree population cell, so births and population share one cell-to-hexagon map
    # (deviation D1, found after the first run: coastal cities on a hexagon edge had their births and residents apart)
    P["hex"] = hexgrid.hex_of(np.floor(P.blon.values * 4) / 4 + 0.125, np.floor(P.blat.values * 4) / 4 + 0.125)
    # towns
    T = buringh()
    tb = assign_town(T, P.blon.values, P.blat.values, T.r_km.values, "")
    G = geonames()
    G["r"] = np.clip(3 + 0.25 * np.sqrt(G["pop"].astype(float) / 1000), 5, 15)
    tg = assign_town(G, P.blon.values, P.blat.values, G.r.values, "G")
    P["town"] = [a if a else b for a, b in zip(tb, tg)]
    # the planned flat 5 km radius for GeoNames towns, for the record of what the change did (deviation D5)
    tg5 = assign_town(G, P.blon.values, P.blat.values, np.full(len(G), 5.0), "G")
    t5 = [a if a else b for a, b in zip(tb, tg5)]
    flow["geonames_radius_births_changed"] = int(sum(1 for x, y in zip(P.town, t5) if x != y))
    flow["geonames_town_births_5km"] = int(sum(1 for y in t5 if y.startswith("G")))
    dtb = assign_town(T, P.dlon.values, P.dlat.values, T.r_km.values, "")
    dtg = assign_town(G, P.dlon.values, P.dlat.values, G.r.values, "G")
    P["dtown"] = [a if a else b for a, b in zip(dtb, dtg)]
    # distance from birth to death point (km)
    ub, ud = unitvec(P.blon.values, P.blat.values), unitvec(P.dlon.values, P.dlat.values)
    P["move_km"] = 2 * 6371.0 * np.arcsin(np.clip(np.linalg.norm(ub - ud, axis=1) / 2, 0, 1))
    P.loc[P.blon.isna() | P.dlon.isna(), "move_km"] = np.nan
    # area centroids (deviation D2, found after the first run): a birth point with no town that is shared by at least
    # ten people, or that is exactly the Wikidata point of a country, state or empire, is the centre of an area, not a
    # birthplace. It keeps its country but gets no hexagon and no town.
    import re
    cp = pd.read_csv(os.path.join(RAW, "wikidata", "country_points.csv"), dtype=str, keep_default_na=False)
    cpts = set()
    for c in cp.coord:
        m = re.match(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)", c)
        if m:
            cpts.add((round(float(m.group(1)), 3), round(float(m.group(2)), 3)))
    key = list(zip(P.blon.round(3), P.blat.round(3)))
    P["_k"] = key
    shared = P[P.blon.notna()].groupby("_k").qid.transform("size")
    P["areapt"] = 0
    notown = (P.town == "") & P.blon.notna()
    P.loc[notown & ((shared.reindex(P.index).fillna(0) >= 10) | P._k.isin(cpts)), "areapt"] = 1
    P = P.drop(columns="_k")
    P.loc[P.areapt == 1, "hex"] = ""
    flow["area_centroid_points"] = int(P.areapt.sum())
    flow["retained"] = int((P.bcountry != "").sum())
    flow["in_buringh_town"] = int(P.town.str.startswith("B").sum())
    flow["in_geonames_town"] = int(P.town.str.startswith("G").sum())
    flow["with_death_point"] = int(P.dlon.notna().sum())
    P["name"] = np.where(P.birth < 1900, P.name, "")   # names only for people born before 1900
    for c in ("blon", "blat", "dlon", "dlat"):
        P[c] = P[c].round(4)
    P["move_km"] = P.move_km.round(1)
    keep = ["qid", "name", "birth", "period", "field", "gender", "editions", "noneuro_editions", "sole_edition", "readers", "visrank", "blon",
            "blat", "bcountry", "bcontinent", "areapt", "hex", "town", "dlon", "dlat", "dcountry", "dtown", "move_km"]
    P[keep].to_csv(os.path.join(DATA, "people.csv.gz"), index=False, lineterminator="\n",
                   compression={"method": "gzip", "mtime": 0, "compresslevel": 9})
    T.drop(columns=["key"]).to_csv(os.path.join(DATA, "towns_buringh.csv"), index=False, lineterminator="\n")
    used = set(P.town) | set(P.dtown)
    G[G.gid.map(lambda g: "G%d" % g in used)].drop(columns=["r"]).to_csv(os.path.join(DATA, "towns_geonames.csv"), index=False,
                                                                       lineterminator="\n")
    C.drop(columns="geometry").to_csv(os.path.join(DATA, "countries_ne10m.csv"), index=False, lineterminator="\n")
    dump(flow, "flow_ext.json", indent=1)
    print(flow)


if __name__ == "__main__":
    main()
