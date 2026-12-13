"""Step 05: denominators of the time. Country person-years per half century from Our World in Data's population
(historical) series (HYDE 3.3 before 1800, Gapminder 1800 to 1949), log-linear between the years given; hexagon
person-years from HYDE 3.3 gridded population (0.25 degree sums of the 5 arc-minute counts) at 1500, 1600, 1700, 1750,
1800, 1850, 1900 and 1950, log-linear by year; each hexagon's country is the one holding most of its 1900 population.
Writes data/country_periods.csv and data/hex_pop.csv (CC BY 4.0: derived from CC BY 4.0 sources)."""
import csv
import os
import numpy as np
import pandas as pd
from common import RAW, DATA, PERIODS
import hexgrid
from importlib import import_module

places = import_module("04_places")
HY = [1500, 1600, 1700, 1750, 1800, 1850, 1900, 1950]


def interp_years(xs, vs, years):
    """Log-linear interpolation of a positive series (linear where an end is zero)."""
    out = np.zeros(len(years))
    xs, vs = np.asarray(xs, float), np.asarray(vs, float)
    for k, y in enumerate(years):
        j = np.searchsorted(xs, y, side="right") - 1
        if j >= len(xs) - 1:
            out[k] = vs[-1] if xs[-1] == y else np.nan
            continue
        x0, x1, v0, v1 = xs[j], xs[j + 1], vs[j], vs[j + 1]
        t = (y - x0) / (x1 - x0)
        out[k] = v0 * (v1 / v0) ** t if v0 > 0 and v1 > 0 else v0 + (v1 - v0) * t
    return out


def countries():
    C = places.countries()
    pop = {}
    with open(os.path.join(RAW, "ed1", "pop.csv"), encoding="utf8") as f:
        for a, c, y, v in list(csv.reader(f))[1:]:
            pop.setdefault(c, []).append((int(y), float(v)))
    rows = []
    years = np.arange(1500, 1951)
    for code, name, cont in zip(C.code, C["name"], C.continent):
        s = sorted(pop.get(code, []))
        if not s or s[0][0] > 1500 or s[-1][0] < 1950:
            continue
        xs, vs = zip(*[t for t in s if 1400 <= t[0] <= 1960])
        a = interp_years(xs, vs, years)
        for p in PERIODS:
            seg = a[(years >= p) & (years < p + 50)]
            rows.append(dict(code=code, name=name, continent=cont, period=p, person_years=int(round(seg.sum())),
                             mean_pop=int(round(seg.mean())), source="HYDE 3.3 via OWID" if p < 1800 else "Gapminder via OWID"))
    D = pd.DataFrame(rows).sort_values(["code", "period"])
    D.to_csv(os.path.join(DATA, "country_periods.csv"), index=False, lineterminator="\n")
    return D


def hexes():
    z = np.load(os.path.join(RAW, "hyde", "hyde33_pop_025deg.npz"))
    lat = 90 - 0.125 - 0.25 * np.arange(720)
    lon = -180 + 0.125 + 0.25 * np.arange(1440)
    LO, LA = np.meshgrid(lon, lat)
    tot = sum(z["p%d" % y] for y in HY)
    m = tot > 0
    lo, la = LO[m], LA[m]
    hid = hexgrid.hex_of(lo, la)
    C = places.countries()
    ci = places.assign_country(C, lo, la)
    cc = np.array([C.code[i] if i >= 0 else "" for i in ci], dtype=object)
    df = pd.DataFrame({"hex": hid, "country": cc})
    for y in HY:
        df["p%d" % y] = z["p%d" % y][m].astype(float)
    by = df.groupby("hex")[["p%d" % y for y in HY]].sum().sort_index()
    own = df[df.country != ""].groupby(["hex", "country"])["p1900"].sum().reset_index()
    own = own.sort_values(["hex", "p1900", "country"], ascending=[True, False, True]).drop_duplicates("hex").set_index("hex")
    years = np.arange(1500, 1951)
    rows = []
    for h, r in by.iterrows():
        a = interp_years(HY, r.values, years)
        for p in PERIODS:
            py = a[(years >= p) & (years < p + 50)].sum()
            rows.append((h, own.country.get(h, ""), p, int(round(py))))
    H = pd.DataFrame(rows, columns=["hex", "country", "period", "person_years"])
    H = H[H.groupby("hex").person_years.transform("sum") > 0]
    H.to_csv(os.path.join(DATA, "hex_pop.csv"), index=False, lineterminator="\n")
    return H


if __name__ == "__main__":
    D = countries()
    H = hexes()
    print("countries", D.code.nunique(), "hexes", H.hex.nunique())
    for p in PERIODS:
        print(p, D[D.period == p].person_years.sum() / 50 / 1e6, H[H.period == p].person_years.sum() / 50 / 1e6)
