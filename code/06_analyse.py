"""Step 06: every extension result in PLAN_2 (E1 to E4 and the descriptive sections), written to data/results.json with
the first edition's recomputed tests (data/edition1.json). Also writes the place tables the page, figures and audit use."""
import hashlib
import json
import math
import os
import re
import warnings
import numpy as np
import pandas as pd
from scipy.stats import chi2
import statsmodels.api as sm
from common import (DATA, QA, RAW, ROOT, PERIODS, FIELDS, Z, SEED_BOOT, NBOOT, dump, wilson, load)
from importlib import import_module

warnings.filterwarnings("ignore")
places = import_module("04_places")
assert hashlib.sha256(open(os.path.join(QA, "plan2_frozen.md"), "rb").read()).hexdigest() == \
    open(os.path.join(QA, "plan2_frozen.sha256")).read().strip(), "PLAN_2 changed after freezing"
ALLF = FIELDS + ["all"]


def pois_ci(k):
    return ((chi2.ppf(.025, 2 * k) / 2) if k else 0.0, chi2.ppf(.975, 2 * k + 2) / 2)


def rate(k, py, per=5e7):
    return per * k / py if py > 0 else None


def load_people():
    P = pd.read_csv(os.path.join(DATA, "people.csv.gz"), dtype={"town": str, "dtown": str, "hex": str, "bcountry": str,
                                                             "dcountry": str, "name": str},
                    keep_default_na=False, na_values={"blon": [""], "blat": [""], "dlon": [""], "dlat": [""],
                                                      "move_km": [""], "readers": [""], "visrank": [""]})
    return P[P.bcountry != ""].copy()


# ----------------------------------------------------------------------------------------------------------- countries
def country_tables(P):
    D = pd.read_csv(os.path.join(DATA, "country_periods.csv"))
    codes = sorted(D.code.unique())
    cont = D.drop_duplicates("code").set_index("code").continent
    py = D.pivot(index="code", columns="period", values="person_years").loc[codes, PERIODS].values.astype(float)
    Pin = P[P.bcountry.isin(codes)]
    cnt = {}
    for f in ALLF:
        s = Pin if f == "all" else Pin[Pin.field == f]
        m = s.groupby(["bcountry", "period"]).size().unstack(fill_value=0).reindex(index=codes, columns=PERIODS, fill_value=0)
        cnt[f] = m.values.astype(float)
    eu = np.array([cont[c] == "Europe" for c in codes])
    return codes, cont, py, cnt, eu, int(len(P) - len(Pin))


def boot_weights(groups, rng, B):
    """Cluster bootstrap multiplicities: resample clusters with replacement within each group (boolean masks)."""
    n = len(groups[0])
    W = np.zeros((B, n))
    for g in groups:
        idx = np.where(g)[0]
        draws = rng.integers(0, len(idx), size=(B, len(idx)))
        for b in range(B):
            W[b] += np.bincount(idx[draws[b]], minlength=n)
    return W


def pct(a, axis=0):
    return np.percentile(a, [2.5, 97.5], axis=axis)


def verdict(lo, hi, direction, null=1.0):
    """direction 'below': supported if hi < null; 'above': supported if lo > null."""
    if direction == "below":
        return "supported" if hi < null else "reversed" if lo > null else "not supported"
    return "supported" if lo > null else "reversed" if hi < null else "not supported"


def e1(codes, py, cnt, eu):
    rng = np.random.default_rng(SEED_BOOT)
    W = boot_weights([eu, ~eu], rng, NBOOT)
    out = {"periods": {}}
    c, p = cnt["all"], py

    def rr_from(w):
        we, wo = w * eu, w * (~eu)
        re_ = (we @ c) / (we @ p)
        ro_ = (wo @ c) / (wo @ p)
        return re_, ro_
    re_, ro_ = rr_from(np.ones(len(codes)))
    bre = (W * eu) @ c / ((W * eu) @ p)
    bro = (W * ~eu) @ c / ((W * ~eu) @ p)
    for k, per in enumerate(PERIODS):
        lo, hi = pct(bre[:, k] / bro[:, k])
        out["periods"][str(per)] = {"rr": re_[k] / ro_[k], "lo": lo, "hi": hi, "rate_E": 5e7 * re_[k], "rate_O": 5e7 * ro_[k],
                                    "n_E": int(c[eu, k].sum()), "n_O": int(c[~eu, k].sum())}
    i17 = [PERIODS.index(1700), PERIODS.index(1750)]
    i19 = PERIODS.index(1900)

    def stat(we, wo):
        rE17 = (we @ c[:, i17]).sum(-1) / (we @ p[:, i17]).sum(-1)
        rO17 = (wo @ c[:, i17]).sum(-1) / (wo @ p[:, i17]).sum(-1)
        rE19 = (we @ c[:, i19]) / (we @ p[:, i19])
        rO19 = (wo @ c[:, i19]) / (wo @ p[:, i19])
        return (rE19 / rO19) / (rE17 / rO17), rE17 / rO17, rE19 / rO19
    one = np.ones(len(codes))
    s, rr17, rr19 = stat(one * eu, one * ~eu)
    bs, b17, b19 = stat(W * eu, W * ~eu)
    lo, hi = pct(bs)
    out.update({"stat": s, "lo": lo, "hi": hi, "rr_1700s": rr17, "rr_1700s_ci": list(pct(b17)), "rr_1900": rr19,
                "rr_1900_ci": list(pct(b19)), "verdict": verdict(lo, hi, "below"), "nboot": NBOOT})
    # by field (descriptive, same bootstrap)
    out["by_field"] = {}
    for f in FIELDS:
        cf = cnt[f]
        e_ = (W * eu) @ cf / ((W * eu) @ p)
        o_ = (W * ~eu) @ cf / ((W * ~eu) @ p)
        pe = (eu @ cf) / (eu @ p)
        po = ((~eu) @ cf) / ((~eu) @ p)
        out["by_field"][f] = {str(per): {"rr": (pe[k] / po[k]) if po[k] > 0 else None,
                                         "lo": float(np.nanpercentile(e_[:, k] / o_[:, k], 2.5)) if po[k] > 0 else None,
                                         "hi": float(np.nanpercentile(e_[:, k] / o_[:, k], 97.5)) if po[k] > 0 else None,
                                         "n_E": int(cf[eu, k].sum()), "n_O": int(cf[~eu, k].sum())}
                              for k, per in enumerate(PERIODS)}
    return out


# ----------------------------------------------------------------------------------------------------------------- E3
def e3(P):
    E = pd.read_csv(os.path.join(DATA, "edition1_people.csv"))
    U = pd.read_csv(os.path.join(DATA, "edition1_counts.csv"))
    codes = list(U.code)
    eu = (U.continent == "Europe").values
    py = U.resident_years_1850_1899.values.astype(float)

    def counts(mask):
        s = E[mask].groupby("code").size().reindex(codes, fill_value=0).values.astype(float)
        return s
    subsets = {"all": E.qid.notna(), "ed3": E.editions >= 3, "ed5": E.editions >= 5, "ed10": E.editions >= 10,
               "noneuro": E.noneuro_editions >= 1}
    C = {k: counts(m) for k, m in subsets.items()}
    rng = np.random.default_rng(SEED_BOOT + 3)
    W = boot_weights([eu, ~eu], rng, NBOOT)

    def rr(c, we, wo):
        return ((we @ c) / (we @ py)) / ((wo @ c) / (wo @ py))
    one = np.ones(len(codes))
    out = {"subsets": {}}
    bE, bO = W * eu, W * ~eu
    ball = (bE @ C["all"] / (bE @ py)) / (bO @ C["all"] / (bO @ py))
    for k, c in C.items():
        point = rr(c, one * eu, one * ~eu)
        b = (bE @ c / (bE @ py)) / (bO @ c / (bO @ py))
        lo, hi = pct(b)
        rel = b / ball
        rlo, rhi = pct(rel)
        out["subsets"][k] = {"n": int(c.sum()), "n_E": int(c[eu].sum()), "n_O": int(c[~eu].sum()), "rr": point, "lo": lo,
                             "hi": hi, "relative": point / rr(C["all"], one * eu, one * ~eu), "rel_lo": rlo, "rel_hi": rhi}
    s = out["subsets"]["ed3"]
    out.update({"stat": s["relative"], "lo": s["rel_lo"], "hi": s["rel_hi"],
                "verdict": verdict(s["rel_lo"], s["rel_hi"], "below"), "nboot": NBOOT})
    return out


def e3_periods(P, codes, py, eu):
    """Descriptive: the same subsets for every extension period, extension units (point estimates and bootstrap)."""
    rng = np.random.default_rng(SEED_BOOT + 33)
    W = boot_weights([eu, ~eu], rng, NBOOT // 2)
    out = {}
    for name, m in (("all", P.qid.notna()), ("ed3", P.editions >= 3), ("noneuro", P.noneuro_editions >= 1)):
        s = P[m & P.bcountry.isin(codes)]
        c = s.groupby(["bcountry", "period"]).size().unstack(fill_value=0).reindex(index=codes, columns=PERIODS,
                                                                                    fill_value=0).values.astype(float)
        pe = (eu @ c) / (eu @ py)
        po = ((~eu) @ c) / ((~eu) @ py)
        b = ((W * eu) @ c / ((W * eu) @ py)) / ((W * ~eu) @ c / ((W * ~eu) @ py))
        out[name] = {str(per): {"rr": pe[k] / po[k] if po[k] > 0 else None,
                                "lo": float(np.nanpercentile(b[:, k], 2.5)), "hi": float(np.nanpercentile(b[:, k], 97.5)),
                                "n": int(c[:, k].sum())} for k, per in enumerate(PERIODS)}
    return out


SEED = ["en", "fr", "de", "it", "es", "pt", "sv"]   # the seven editions Laouenan et al. scraped (fix M1)


def seed_test(P, codes, py):
    """Fix M1 (post hoc, after the independent review): the source was seeded from seven Wikipedia editions. How much of
    each country's 1850 to 1899 rate rests on people found only in one seed edition, and how the country ranking changes
    when only people in 3+ editions, or in a non-European-language edition, are counted. Countries with 1 million+ mean
    residents and 20+ births."""
    k = PERIODS.index(1850)
    q = P[(P.period == 1850) & P.bcountry.isin(codes)]
    pyk = dict(zip(codes, py[:, k]))
    rows = []
    for c, g in q.groupby("bcountry"):
        if pyk[c] / 50 < 1e6 or len(g) < 20:
            continue
        rows.append({"code": c, "n": int(len(g)), "rate": 5e7 * len(g) / pyk[c],
                     "rate_ed3": 5e7 * int((g.editions >= 3).sum()) / pyk[c],
                     "rate_noneuro": 5e7 * int((g.noneuro_editions >= 1).sum()) / pyk[c],
                     "single_seed_share": float(g.sole_edition.isin(SEED).mean()),
                     "only_sv_share": float((g.sole_edition == "sv").mean())})
    for key in ("rate", "rate_ed3", "rate_noneuro"):
        order = sorted(rows, key=lambda r: (-r[key], r["code"]))
        for i, r in enumerate(order):
            r["rank_" + key] = i + 1
    single = {"by_edition": {e: int(((P.editions == 1) & (P.sole_edition == e)).sum()) for e in SEED},
              "single_total": int((P.editions == 1).sum()),
              "single_other": int(((P.editions == 1) & ~P.sole_edition.isin(SEED)).sum())}
    swe = P[(P.bcountry == "SWE")]
    single["swe_only_sv_by_period"] = {str(p): float((swe[swe.period == p].sole_edition == "sv").mean()) for p in PERIODS
                                       if (swe.period == p).sum() >= 20}
    return {"countries_1850": sorted(rows, key=lambda r: r["rank_rate"]), "single_edition": single}


# -------------------------------------------------------------------------------------------------------------- hexes
def gini(c, p):
    m = p > 0
    c, p = c[m], p[m]
    if c.sum() == 0:
        return np.nan
    o = np.lexsort((c, c / p))
    X = np.concatenate([[0], np.cumsum(p[o]) / p.sum()])
    Y = np.concatenate([[0], np.cumsum(c[o]) / c.sum()])
    return 1 - np.sum((X[1:] - X[:-1]) * (Y[1:] + Y[:-1]))


def hex_tables(P):
    H = pd.read_csv(os.path.join(DATA, "hex_pop.csv"), keep_default_na=False)
    hexes = sorted(H.hex.unique())
    hc = H.drop_duplicates("hex").set_index("hex").country.reindex(hexes)
    py = H.pivot(index="hex", columns="period", values="person_years").reindex(index=hexes, columns=PERIODS).fillna(0).values
    cnt = {}
    for f in ALLF:
        s = P if f == "all" else P[P.field == f]
        m = s[s.hex.isin(hexes)].groupby(["hex", "period"]).size().unstack(fill_value=0)
        cnt[f] = m.reindex(index=hexes, columns=PERIODS, fill_value=0).values.astype(float)
    outside = int((~P.hex.isin(hexes)).sum())
    return hexes, hc, py, cnt, outside


def e4(hexes, hc, py, cnt):
    rng = np.random.default_rng(SEED_BOOT + 4)
    ctry = hc.fillna("").values
    cl = sorted(set(ctry))
    cidx = np.array([cl.index(c) for c in ctry])
    members = [np.where(cidx == i)[0] for i in range(len(cl))]
    NB, NT = 1000, 20
    out = {"periods": {}, "thinnings": NT, "nboot": NB}

    def thinned_gini(c_big, n_small, p, r):
        n_big = c_big.sum()
        q = n_small / n_big
        return np.mean([gini(r.binomial(c_big.astype(int), q).astype(float), p) for _ in range(NT)])

    elig = []
    for k, per in enumerate(PERIODS):
        cc, cs, p = cnt["composer"][:, k], cnt["science"][:, k], py[:, k]
        m = p > 0
        nc, ns = cc[m].sum(), cs[m].sum()
        row = {"n_composer": int(nc), "n_science": int(ns), "eligible": bool(nc >= 50 and ns >= 50)}
        if not row["eligible"]:
            out["periods"][str(per)] = row
            continue
        elig.append(str(per))
        r = np.random.default_rng(SEED_BOOT + 40 + k)

        def D(cc, cs, p, r):
            if cc.sum() <= cs.sum():
                return gini(cc, p) - thinned_gini(cs, cc.sum(), p, r), gini(cc, p), thinned_gini(cs, cc.sum(), p, r)
            return thinned_gini(cc, cs.sum(), p, r) - gini(cs, p), thinned_gini(cc, cs.sum(), p, r), gini(cs, p)
        d, gc, gs = D(cc, cs, p, r)
        bs = []
        for b in range(NB):
            pick = rng.integers(0, len(members), len(members))
            w = np.bincount(np.concatenate([members[i] for i in pick]), minlength=len(hexes)).astype(float)
            if (w * cc).sum() < 1 or (w * cs).sum() < 1:
                continue
            bs.append(D(w * cc, w * cs, w * p, r)[0])
        lo, hi = pct(np.array(bs))
        row.update({"D": d, "lo": lo, "hi": hi, "gini_composer": gini(cc, p), "gini_science": gini(cs, p),
                    "gini_composer_matched": gc, "gini_science_matched": gs, "draws": len(bs)})
        out["periods"][str(per)] = row
    sup = [out["periods"][p]["lo"] > 0 for p in elig]
    rev = [out["periods"][p]["hi"] < 0 for p in elig]
    out["eligible"] = elig
    out["n_supported_periods"] = int(sum(sup))
    out["n_reversed_periods"] = int(sum(rev))
    out["verdict"] = "supported" if elig and all(sup) else "not supported"
    # all four fields' Gini per period (descriptive, unthinned)
    out["gini_by_field"] = {f: {str(per): gini(cnt[f][:, k], py[:, k]) for k, per in enumerate(PERIODS)} for f in FIELDS}
    return out


# -------------------------------------------------------------------------------------------------------------- towns
def year_of(s):
    m = re.match(r"^(-?\d+)-", str(s))
    return int(m.group(1)) if m else None


def point(s):
    m = re.match(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)", str(s))
    return (float(m.group(1)), float(m.group(2))) if m else (np.nan, np.nan)


def town_flags(T):
    """capital[tid][period], university[tid][period] per PLAN_2 (10 km, period midpoint)."""
    from scipy.spatial import cKDTree
    R = 6371.0
    tree = cKDTree(places.unitvec(T.lon.values, T.lat.values))
    ch = 2 * np.sin(10 / R / 2)
    cap = pd.read_csv(os.path.join(RAW, "wikidata", "capitals.csv"), dtype=str, keep_default_na=False)
    uni = pd.read_csv(os.path.join(RAW, "wikidata", "universities.csv"), dtype=str, keep_default_na=False)
    capf = {(t, p): False for t in T.tid for p in PERIODS}
    unif = dict(capf)
    capsrc, unisrc = {}, {}
    for r in cap.itertuples():
        lon, lat = point(r.capcoord)
        if not np.isfinite(lon):
            continue
        s = year_of(r.start) if r.start else (year_of(r.inc) if r.inc else None)
        e = year_of(r.end) if r.end else (year_of(r.dis) if r.dis else None)
        s = -10 ** 6 if s is None else s
        e = 10 ** 6 if e is None else e
        near = tree.query_ball_point(places.unitvec(np.array([lon]), np.array([lat]))[0], r=ch)
        for p in PERIODS:
            mid = p + 25
            if s <= mid <= e:
                for t in near:
                    capf[(T.tid.iloc[t], p)] = True
                    capsrc.setdefault(T.tid.iloc[t], set()).add(r.slab or r.state.rsplit("/", 1)[-1])
    for r in uni.itertuples():
        lon, lat = point(r.coord)
        y = year_of(r.inc)
        if y is None or not np.isfinite(lon):
            continue
        near = tree.query_ball_point(places.unitvec(np.array([lon]), np.array([lat]))[0], r=ch)
        for p in PERIODS:
            if y <= p + 25:
                for t in near:
                    unif[(T.tid.iloc[t], p)] = True
                    unisrc.setdefault(T.tid.iloc[t], set()).add(r.lab or r.u.rsplit("/", 1)[-1])
    return capf, unif, capsrc, unisrc


def town_panel(P, T, town_col="town"):
    rows = []
    cnt = P[P[town_col].str.startswith("B")].groupby([town_col, "period"]).size()
    cntf = P[P[town_col].str.startswith("B")].groupby([town_col, "period", "field"]).size()
    for t in T.itertuples():
        for p in PERIODS:
            a, b = getattr(t, "p%d" % p), getattr(t, "p%d" % (p + 50))
            if not (a >= 5):
                continue
            if not (b >= 0):
                b = a
            pyr = 50 * 1000 * (a + b) / 2
            row = dict(tid=t.tid, city=t.city, country=t.country, period=p, pop_start=a, pop_end=b, person_years=pyr,
                       births=int(cnt.get((t.tid, p), 0)))
            for f in FIELDS:
                row[f] = int(cntf.get((t.tid, p, f), 0))
            rows.append(row)
    return pd.DataFrame(rows)


def fit_town_model(D, with_k=True, terms=("K",)):
    D = D.copy()
    D["lp"] = np.log(D.pop_start.clip(lower=0.1) + D.pop_end.clip(lower=0.1)) - np.log(2)
    D["lp2"] = D.lp ** 2
    D["cp"] = D.country + "|" + D.period.astype(str)
    keep = D.groupby("cp").births.transform("sum") > 0
    D = D[keep]
    X = pd.get_dummies(D.cp, drop_first=False, dtype=float)
    X = pd.concat([X, D[["lp", "lp2"] + list(terms)].astype(float)], axis=1)
    m = sm.GLM(D.births.values, X.values, family=sm.families.Poisson(), offset=np.log(D.person_years.values))
    r = m.fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(D.country)[0]}, maxiter=200)
    out = {}
    for t in terms:
        j = list(X.columns).index(t)
        b, se = r.params[j], r.bse[j]
        out[t] = {"rr": math.exp(b), "lo": math.exp(b - Z * se), "hi": math.exp(b + Z * se), "n_cells": int(len(D)),
                  "n_flagged": int(D[t].sum()), "births": int(D.births.sum())}
    return out


def e2(P, T):
    T = T.copy()
    for y in range(1500, 2001, 50):
        if y in T.columns:
            T["p%d" % y] = T[y]
        elif str(y) in T.columns:
            T["p%d" % y] = T[str(y)]
    T["p2000"] = T.get("p2000", T["p1950"])
    capf, unif, capsrc, unisrc = town_flags(T)
    D = town_panel(P, T)
    D["cap"] = [int(capf[(a, b)]) for a, b in zip(D.tid, D.period)]
    D["uni"] = [int(unif[(a, b)]) for a, b in zip(D.tid, D.period)]
    D["K"] = ((D.cap + D.uni) > 0).astype(int)
    main = fit_town_model(D, terms=("K",))["K"]
    sep = fit_town_model(D, terms=("cap", "uni"))
    big = D.groupby("period").pop_start.rank(ascending=False, method="first") <= 10
    nobig = fit_town_model(D[~big], terms=("K",))["K"]
    # radii halved: re-place European births
    Th = T.copy()
    ids = places.assign_town(Th, P.blon.values, P.blat.values, Th.r_km.values / 2, "")
    P2 = P.copy()
    P2["town_half"] = ids
    Dh = town_panel(P2, T, "town_half")
    Dh["K"] = [int(capf[(a, b)] or unif[(a, b)]) for a, b in zip(Dh.tid, Dh.period)]
    half = fit_town_model(Dh, terms=("K",))["K"]
    out = dict(main)
    out.update({"verdict": verdict(main["lo"], main["hi"], "above"), "separate": sep, "without_10_largest": nobig,
                "radii_halved": half, "n_towns": int(D.tid.nunique()), "n_town_periods": int(len(D)),
                "n_capital_cells": int(D.cap.sum()), "n_university_cells": int(D.uni.sum()),
                "n_capital_towns": int(D[D.cap == 1].tid.nunique()), "n_university_towns": int(D[D.uni == 1].tid.nunique())})
    return out, D, capsrc, unisrc


def _expected(D, country):
    D = D.copy()
    D["lp"] = np.log(D.pop_start.clip(lower=0.1) + D.pop_end.clip(lower=0.1)) - np.log(2)
    D["lp2"] = D.lp ** 2
    e = np.zeros(len(D))
    if country:
        # fix M2 (after the independent review): country by half-century effects, as in E2; town-periods in a
        # country-period with no births at all have expected 0
        D["g"] = D.country + "|" + D.period.astype(str)
        fit = (D.groupby("g").births.transform("sum") > 0).values
    else:
        D["g"] = D.period.astype(str)
        fit = np.ones(len(D), bool)
    S = D[fit]
    X = pd.concat([pd.get_dummies(S.g, dtype=float), S[["lp", "lp2"]]], axis=1).values
    r = sm.GLM(S.births.values, X, family=sm.families.Poisson(), offset=np.log(S.person_years.values)).fit(maxiter=200)
    e[fit] = r.predict(X, offset=np.log(S.person_years.values))
    return e


def _oe_table(D, T, col):
    G = D.groupby(["tid", "city", "country"]).agg(observed=("births", "sum"), expected=(col, "sum")).reset_index()
    G["pop1850"] = G.tid.map(T.set_index("tid")["p1850"])
    G = G[G.expected > 0].copy()
    G["oe"] = G.observed / G.expected
    lo, hi = zip(*[pois_ci(int(k)) for k in G.observed])
    G["oe_lo"] = np.array(lo) / G.expected
    G["oe_hi"] = np.array(hi) / G.expected
    return G


def overperformers(D, T):
    """Observed against expected births (pooled four fields). Main: country by half-century effects and a quadratic in
    log population (fix M2). Comparison: period effects only (the planned, no-country version)."""
    D = D.copy()
    D["expected"] = _expected(D, True)
    D["expected_nocountry"] = _expected(D, False)
    G = _oe_table(D, T, "expected")
    G0 = _oe_table(D, T, "expected_nocountry")
    over = G[G.observed >= 10].sort_values(["oe_lo", "tid"], ascending=[False, True]).head(15)
    over0 = G0[G0.observed >= 10].sort_values(["oe_lo", "tid"], ascending=[False, True]).head(15)
    big = G.sort_values(["pop1850", "tid"], ascending=[False, True]).head(20)
    big0 = G0.set_index("tid").loc[big.tid]
    G = G.merge(G0[["tid", "expected", "oe", "oe_lo", "oe_hi"]].rename(columns=lambda c: c if c == "tid" else c + "_nocountry"),
                on="tid", how="left")
    return G, over, over0, big, big0, D


# --------------------------------------------------------------------------------------------------------- descriptive
def centres(P, hexes, py):
    import hexgrid
    out = {}
    for f in ALLF:
        s = P if f == "all" else P[P.field == f]
        out[f] = {}
        for per in PERIODS:
            q = s[(s.period == per) & s.blon.notna()]
            v = places.unitvec(q.blon.values, q.blat.values).mean(0)
            lon = math.degrees(math.atan2(v[1], v[0]))
            lat = math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))
            out[f][str(per)] = {"lon": lon, "lat": lat, "n": int(len(q))}
    cen = np.array([hexgrid.centre_ll(h) for h in hexes])
    U = places.unitvec(cen[:, 0], cen[:, 1])
    out["population"] = {}
    for k, per in enumerate(PERIODS):
        v = (U * py[:, k:k + 1]).sum(0)
        out["population"][str(per)] = {"lon": math.degrees(math.atan2(v[1], v[0])),
                                       "lat": math.degrees(math.atan2(v[2], math.hypot(v[0], v[1])))}
    return out


def women(P):
    out = {}
    for f in ALLF:
        s = P if f == "all" else P[P.field == f]
        out[f] = {}
        for per in PERIODS + ["total"]:
            q = s if per == "total" else s[s.period == per]
            n = int((q.gender.isin(["Male", "Female"])).sum())
            k = int((q.gender == "Female").sum())
            lo, hi = wilson(k, n)
            out[f][str(per)] = {"k": k, "n": n, "share": k / n if n else None, "lo": lo, "hi": hi}
    return out


def movement(P):
    out = {}
    M = P[P.move_km.notna()]
    for f in ALLF:
        s = M if f == "all" else M[M.field == f]
        out[f] = {}
        for per in PERIODS + ["total"]:
            q = s if per == "total" else s[s.period == per]
            if len(q) == 0:
                continue
            both = q[(q.dcountry != "")]
            out[f][str(per)] = {"n": int(len(q)), "median_km": float(np.median(q.move_km)),
                                "share_over_50km": float((q.move_km > 50).mean()),
                                "share_other_country": float((both.dcountry != both.bcountry).mean()) if len(both) else None,
                                "n_both_country": int(len(both))}
    return out


def specialisation(P, key, min_n=30):
    tot = P.field.value_counts(normalize=True)
    g = P[P[key] != ""].groupby(key)
    n = g.size()
    keep = n[n >= min_n].index
    out = {}
    for f in FIELDS:
        sh = P[P[key].isin(keep)].groupby(key).field.apply(lambda s: (s == f).mean())
        lq = (sh / tot[f]).sort_values(ascending=False)
        out[f] = [(k, float(v), int(n[k])) for k, v in lq.head(8).items()]
    return out, list(keep)


def top_people(P, key, n=5):
    """Best-known people born before 1900, by the source's visibility ranking (lower = more visible)."""
    q = P[(P.birth < 1900) & (P[key] != "") & (P.name != "")].sort_values(["visrank", "qid"])
    return {k: [[r.name, int(r.birth), r.field, r.qid] for r in g.head(n).itertuples()] for k, g in q.groupby(key)}


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    if isinstance(o, np.ndarray):
        return clean(o.tolist())
    return o


def main():
    P = load_people()
    ed1 = load("edition1.json")
    codes, cont, cpy, ccnt, eu, nopop = country_tables(P)
    R = {"edition1": ed1, "flow": load("flow_ext.json")}
    R["flow"]["no_country_population"] = nopop
    R["flow"]["in_country_panel"] = int(sum(ccnt["all"].sum(1)))
    R["counts"] = {"people": int(len(P)), "by_field": {f: int((P.field == f).sum()) for f in FIELDS},
                   "by_period": {str(p): int((P.period == p).sum()) for p in PERIODS},
                   "by_period_field": {str(p): {f: int(((P.period == p) & (P.field == f)).sum()) for f in FIELDS} for p in PERIODS},
                   "countries": len(codes), "europe_countries": int(eu.sum())}
    R["E1"] = e1(codes, cpy, ccnt, eu)
    R["E3"] = e3(P)
    R["E3"]["by_period"] = e3_periods(P, codes, cpy, eu)
    R["seed_editions"] = seed_test(P, codes, cpy)
    # country rates by period and field, and top countries
    crow = []
    for i, c in enumerate(codes):
        for k, per in enumerate(PERIODS):
            row = {"code": c, "continent": cont[c], "period": per, "person_years": int(cpy[i, k])}
            for f in ALLF:
                row[f] = int(ccnt[f][i, k])
            crow.append(row)
    CR = pd.DataFrame(crow)
    CR.to_csv(os.path.join(DATA, "country_counts.csv"), index=False, lineterminator="\n")
    top = {}
    for per in PERIODS:
        q = CR[(CR.period == per) & (CR.person_years / 50 >= 1e6) & (CR["all"] >= 20)].copy()
        q["rate"] = 5e7 * q["all"] / q.person_years
        q = q.sort_values(["rate", "code"], ascending=[False, True]).head(5)
        top[str(per)] = [[r.code, float(r.rate), int(r.all), float(r.person_years / 50)] for r in q.itertuples()]
    R["top_countries"] = top
    # world and Europe rates per period and field
    R["rates"] = {f: {str(per): {"world": 5e7 * ccnt[f][:, k].sum() / cpy[:, k].sum(),
                                 "europe": 5e7 * ccnt[f][eu, k].sum() / cpy[eu, k].sum(),
                                 "elsewhere": 5e7 * ccnt[f][~eu, k].sum() / cpy[~eu, k].sum()}
                      for k, per in enumerate(PERIODS)} for f in ALLF}
    # hexagons
    hexes, hc, hpy, hcnt, hout = hex_tables(P)
    R["flow"]["births_in_hex_without_population"] = hout
    hrow = []
    for i, h in enumerate(hexes):
        for k, per in enumerate(PERIODS):
            if hpy[i, k] <= 0 and hcnt["all"][i, k] == 0:
                continue
            row = {"hex": h, "country": hc.iloc[i] or "", "period": per, "person_years": int(hpy[i, k])}
            for f in ALLF:
                row[f] = int(hcnt[f][i, k])
            hrow.append(row)
    HR = pd.DataFrame(hrow)
    HR.to_csv(os.path.join(DATA, "hex_counts.csv"), index=False, lineterminator="\n")
    toph = {}
    for per in PERIODS:
        # deviation D3 (post hoc): hexagon top lists also need 100,000 mean residents
        q = HR[(HR.period == per) & (HR["all"] >= 10) & (HR.person_years / 50 >= 1e5)].copy()
        q["rate"] = 5e7 * q["all"] / q.person_years
        q = q.sort_values(["rate", "hex"], ascending=[False, True]).head(5)
        toph[str(per)] = [[r.hex, float(r.rate), int(r.all), r.country] for r in q.itertuples()]
    R["top_hexes"] = toph
    R["E4"] = e4(hexes, hc, hpy, hcnt)
    R["centres"] = centres(P, hexes, hpy)
    # towns
    T = pd.read_csv(os.path.join(DATA, "towns_buringh.csv"))
    T.columns = [int(c) if c.isdigit() else c for c in T.columns]
    E2, D, capsrc, unisrc = e2(P, T)
    R["E2"] = E2
    Tp = T.copy()
    for y in range(1500, 1951, 50):
        Tp["p%d" % y] = Tp[y]
    G, over, over0, big, big0, Dx = overperformers(D, Tp)
    D = D.merge(Dx[["tid", "period", "expected", "expected_nocountry"]], on=["tid", "period"])
    D.to_csv(os.path.join(DATA, "town_periods.csv"), index=False, lineterminator="\n", float_format="%.6g")
    G.to_csv(os.path.join(DATA, "town_oe.csv"), index=False, lineterminator="\n", float_format="%.6g")
    R["towns_over"] = [[r.tid, r.city, r.country, int(r.observed), float(r.expected), float(r.oe), float(r.oe_lo), float(r.oe_hi)]
                       for r in over.itertuples()]
    R["towns_over_nocountry"] = [[r.tid, r.city, r.country, int(r.observed), float(r.expected), float(r.oe), float(r.oe_lo),
                                  float(r.oe_hi)] for r in over0.itertuples()]
    R["towns_big"] = [[r.tid, r.city, r.country, int(r.observed), float(r.expected), float(r.oe), float(r.oe_lo), float(r.oe_hi),
                       float(r.pop1850), float(big0.loc[r.tid, "oe"]), float(big0.loc[r.tid, "oe_lo"]),
                       float(big0.loc[r.tid, "oe_hi"])] for r in big.itertuples()]
    R["towns_under"] = [r.tid for r in big.itertuples() if r.oe_hi < 1]
    R["towns_above_big"] = [r.tid for r in big.itertuples() if r.oe_lo > 1]
    R["town_flags"] = {"capital": {k: sorted(v) for k, v in sorted(capsrc.items())},
                       "university": {k: sorted(v)[:5] for k, v in sorted(unisrc.items())}}
    # per-period best town by rate (start pop >= 5,000, births >= 5)
    tp = {}
    for per in PERIODS:
        q = D[(D.period == per) & (D.births >= 5)].copy()
        q["rate"] = 1e5 * q.births / (q.person_years / 50)
        q = q.sort_values(["rate", "tid"], ascending=[False, True]).head(5)
        tp[str(per)] = [[r.tid, r.city, float(r.rate), int(r.births), float(r.pop_start)] for r in q.itertuples()]
    R["top_towns_rate"] = tp
    R["women"] = women(P)
    R["movement"] = movement(P)
    dt = P[(P.dtown != "") & (P.birth < 1900)].groupby(["field", "dtown"]).size().reset_index(name="n")
    R["death_towns"] = {f: [[r.dtown, int(r.n)] for r in dt[dt.field == f].sort_values(["n", "dtown"], ascending=[False, True]).head(6).itertuples()]
                        for f in FIELDS}
    bt = P[P.town != ""].groupby(["field", "town"]).size().reset_index(name="n")
    R["birth_towns"] = {f: [[r.town, int(r.n)] for r in bt[bt.field == f].sort_values(["n", "town"], ascending=[False, True]).head(6).itertuples()]
                        for f in FIELDS}
    R["spec_countries"], _ = specialisation(P, "bcountry")
    R["spec_towns"], _ = specialisation(P, "town")
    tops = {"town": top_people(P, "town"), "hex": top_people(P, "hex"), "country": top_people(P, "bcountry")}
    dump(tops, "top_people.json")
    R = clean(R)
    dump(R, "results.json", indent=1)
    print(json.dumps({k: R[k] for k in ("flow", "counts")}, indent=0)[:1500])
    for k in ("E1", "E2", "E3", "E4"):
        v = R[k]
        print(k, {a: b for a, b in v.items() if not isinstance(b, dict)})


if __name__ == "__main__":
    main()
