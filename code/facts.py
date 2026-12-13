"""Every number and phrase used in the texts (page, paper, blog, README, collage, GIF, header, Reddit), read from
data/results.json and data/check.json. Ratios and intervals to two significant figures."""
import csv
import gzip
import json
import os
from collections import Counter
from common import DATA, PERIODS, FIELDS, sig2, plab
import hexgrid

R = json.load(open(os.path.join(DATA, "results.json")))
CHK = json.load(open(os.path.join(DATA, "check.json"))) if os.path.exists(os.path.join(DATA, "check.json")) else None
E1, E2, E3, E4, ED1 = R["E1"], R["E2"], R["E3"], R["E4"], R["edition1"]

NICE = {"Tuebingen": "Tübingen", "Goettingen": "Göttingen", "Joenkoeping": "Jönköping", "Geneve": "Geneva", "Wien": "Vienna",
        "Zweibruecken": "Zweibrücken", "Kolobrzeg": "Kołobrzeg", "Napoli": "Naples", "Lisboa": "Lisbon", "Milano": "Milan",
        "Oerebro": "Örebro", "Gaevle": "Gävle", "Nuernberg": "Nuremberg", "Luebeck": "Lübeck", "Firenze": "Florence",
        "Koeln": "Cologne", "Muenchen": "Munich", "St Petersburg": "St Petersburg", "Praha": "Prague", "Roma": "Rome",
        "Venezia": "Venice", "Torino": "Turin", "Genova": "Genoa", "Warszawa": "Warsaw", "Bruxelles": "Brussels",
        "Koebenhavn": "Copenhagen", "Kobenhavn": "Copenhagen", "Moskva": "Moscow", "Sevilla": "Seville", "Den Haag": "The Hague",
        "Zuerich": "Zürich", "Wuerzburg": "Würzburg", "Duesseldorf": "Düsseldorf", "Saarbruecken": "Saarbrücken",
        "Luzern": "Lucerne", "Basel": "Basel", "Mantua": "Mantua", "Halle": "Halle", "Goeteborg": "Gothenburg",
        "Malmoe": "Malmö", "Linkoeping": "Linköping", "Vaesteras": "Västerås", "Norrkoeping": "Norrköping",
        "Braunschweig": "Brunswick", "Hannover": "Hanover", "Stuttgart": "Stuttgart", "Leipzig": "Leipzig", "Lund": "Lund",
        "Uppsala": "Uppsala", "Bern": "Bern", "Chur": "Chur", "Solothurn": "Solothurn", "Lausanne": "Lausanne",
        "Darmstadt": "Darmstadt", "Weimar": "Weimar", "Bonn": "Bonn", "Stockholm": "Stockholm", "Istanbul": "Istanbul",
        "Kraków": "Kraków", "Krakow": "Kraków", "Wroclaw": "Wrocław", "Gdansk": "Gdańsk", "Kaliningrad": "Königsberg (Kaliningrad)",
        "Aarhus": "Aarhus", "Goerlitz": "Görlitz", "Lueneburg": "Lüneburg", "Muenster": "Münster", "Tartu": "Tartu", "Iena": "Jena", "Lvov": "Lviv (Lwów)", "Gyoer": "Győr", "Vyborg": "Vyborg (Viipuri)", "Kaliningrad": "Königsberg (Kaliningrad)", "Antwerpen": "Antwerp", "La Coruna": "A Coruña"}


def nice(c):
    return NICE.get(c, c)


TOWNS = {r["tid"]: r for r in csv.DictReader(open(os.path.join(DATA, "towns_buringh.csv")))}
GEON = {"G" + r["gid"]: r for r in csv.DictReader(open(os.path.join(DATA, "towns_geonames.csv")))}


def town_name(t):
    if t in TOWNS:
        return nice(TOWNS[t]["city"])
    if t in GEON:
        return GEON[t]["name"]
    return ""


_hexname = {}


def hex_name(h):
    """The town with most recorded births in a hexagon, as its everyday name."""
    if not _hexname:
        cnt = {}
        with gzip.open(os.path.join(DATA, "people.csv.gz"), "rt", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["hex"] and r["town"]:
                    cnt.setdefault(r["hex"], Counter())[r["town"]] += 1
        for k, c in cnt.items():
            _hexname[k] = town_name(sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0])
    return _hexname.get(h, "")


CNAME = {r["code"]: r["name"] for r in csv.DictReader(open(os.path.join(DATA, "countries_ne10m.csv")))}


def n(x):
    return "{:,}".format(int(round(x)))


def ci(lo, hi):
    return "%s to %s" % (sig2(lo), sig2(hi))


def pc(x, d=0):
    return ("%." + str(d) + "f%%") % (100 * x)


P1 = E1["periods"]
F = {
    "people": n(R["counts"]["people"]), "candidates": n(R["flow"]["candidates"]), "no_point": n(R["flow"]["no_birth_point"]),
    "in_panel": n(R["flow"]["in_country_panel"]), "countries": n(R["counts"]["countries"]),
    "areapts": n(R["flow"]["area_centroid_points"]),
    "sci": n(R["counts"]["by_field"]["science"]), "wri": n(R["counts"]["by_field"]["writer"]),
    "com": n(R["counts"]["by_field"]["composer"]), "inv": n(R["counts"]["by_field"]["inventor"]),
    # edition one
    "h1": "%.3f" % ED1["H1"]["ratio"], "h1_ci": "%.3f to %.3f" % (ED1["H1"]["lo"], ED1["H1"]["hi"]),
    "h1_s": sig2(ED1["H1"]["ratio"]), "h1_ci_s": ci(ED1["H1"]["lo"], ED1["H1"]["hi"]), "h1_v": ED1["H1"]["verdict"],
    "h2": "%.3f" % ED1["H2"]["ratio"], "h2_ci": "%.3f to %.3f" % (ED1["H2"]["lo"], ED1["H2"]["hi"]),
    "h2_s": sig2(ED1["H2"]["ratio"]), "h2_ci_s": ci(ED1["H2"]["lo"], ED1["H2"]["hi"]), "h2_v": ED1["H2"]["verdict"],
    "h2_p": "%.2f" % ED1["H2"]["p"], "ed1_n": n(ED1["flow"]["retained"]), "ed1_units": n(ED1["units"]),
    "ed1_reproduced": ED1["reproduced"],
    "h1_cl_ci": ci(E3["subsets"]["all"]["lo"], E3["subsets"]["all"]["hi"]),
    # E1
    "e1": sig2(E1["stat"]), "e1_ci": ci(E1["lo"], E1["hi"]), "e1_v": E1["verdict"],
    "rr17": sig2(E1["rr_1700s"]), "rr17_ci": ci(*E1["rr_1700s_ci"]), "rr19": sig2(E1["rr_1900"]), "rr19_ci": ci(*E1["rr_1900_ci"]),
    "rr15": sig2(P1["1500"]["rr"]), "rr15_ci": ci(P1["1500"]["lo"], P1["1500"]["hi"]),
    "rr18": sig2(P1["1850"]["rr"]), "rr18_ci": ci(P1["1850"]["lo"], P1["1850"]["hi"]),
    "rr1800": sig2(P1["1800"]["rr"]), "n_O_1500": n(P1["1500"]["n_O"]), "n_E_1500": n(P1["1500"]["n_E"]),
    # E2
    "e2": sig2(E2["rr"]), "e2_ci": ci(E2["lo"], E2["hi"]), "e2_v": E2["verdict"],
    "e2_cap": sig2(E2["separate"]["cap"]["rr"]), "e2_cap_ci": ci(E2["separate"]["cap"]["lo"], E2["separate"]["cap"]["hi"]),
    "e2_uni": sig2(E2["separate"]["uni"]["rr"]), "e2_uni_ci": ci(E2["separate"]["uni"]["lo"], E2["separate"]["uni"]["hi"]),
    "e2_nobig": sig2(E2["without_10_largest"]["rr"]), "e2_nobig_ci": ci(E2["without_10_largest"]["lo"], E2["without_10_largest"]["hi"]),
    "e2_half": sig2(E2["radii_halved"]["rr"]), "e2_half_ci": ci(E2["radii_halved"]["lo"], E2["radii_halved"]["hi"]),
    "e2_towns": n(E2["n_towns"]), "e2_cells": n(E2["n_town_periods"]), "e2_capt": n(E2["n_capital_towns"]),
    "e2_unit": n(E2["n_university_towns"]), "e2_births": n(E2["births"]),
    # E3
    "e3": sig2(E3["stat"]), "e3_ci": ci(E3["lo"], E3["hi"]), "e3_v": E3["verdict"],
    "e3_rr3": sig2(E3["subsets"]["ed3"]["rr"]), "e3_n3": n(E3["subsets"]["ed3"]["n"]),
    "e3_rr10": sig2(E3["subsets"]["ed10"]["rr"]), "e3_rr5": sig2(E3["subsets"]["ed5"]["rr"]),
    "e3_ne": sig2(E3["subsets"]["noneuro"]["rr"]), "e3_ne_rel": sig2(E3["subsets"]["noneuro"]["relative"]),
    "e3_ne_ci": ci(E3["subsets"]["noneuro"]["rel_lo"], E3["subsets"]["noneuro"]["rel_hi"]),
    "e3_ne_n": n(E3["subsets"]["noneuro"]["n"]),
    # E4
    "e4_v": E4["verdict"], "e4_k": n(E4["n_supported_periods"]), "e4_m": n(len(E4["eligible"])),
    "e4_pos": n(sum(1 for p in E4["eligible"] if E4["periods"][p]["D"] > 0)),
    "e4_maxD": "%.3f" % max(E4["periods"][p]["D"] for p in E4["eligible"]),
    # women and movement
    "wom_all": pc(R["women"]["all"]["total"]["share"]), "wom_1500": pc(R["women"]["all"]["1500"]["share"], 0),
    "wom_1900": pc(R["women"]["all"]["1900"]["share"]), "wom_wri": pc(R["women"]["writer"]["total"]["share"]),
    "wom_sci": pc(R["women"]["science"]["total"]["share"]), "wom_com": pc(R["women"]["composer"]["total"]["share"]),
    "wom_inv": pc(R["women"]["inventor"]["total"]["share"], 0),
    "mv_med": n(R["movement"]["all"]["total"]["median_km"]), "mv_50": pc(R["movement"]["all"]["total"]["share_over_50km"]),
    "mv_ctry": pc(R["movement"]["all"]["total"]["share_other_country"]), "mv_n": n(R["movement"]["all"]["total"]["n"]),
    "mv_sci": n(R["movement"]["science"]["total"]["median_km"]), "mv_wri": n(R["movement"]["writer"]["total"]["median_km"]),
    "mv_com": n(R["movement"]["composer"]["total"]["median_km"]),
}
OVER = [[t[0], nice(t[1]), t[2], t[3], t[4], t[5], t[6], t[7]] for t in R["towns_over"]]            # country-adjusted
OVER0 = [[t[0], nice(t[1]), t[2], t[3], t[4], t[5], t[6], t[7]] for t in R["towns_over_nocountry"]]  # comparison
BIG = [[t[0], nice(t[1]), t[2], t[3], t[4], t[5], t[6], t[7], t[8], t[9], t[10], t[11]] for t in R["towns_big"]]
UNDER = [b for b in BIG if b[7] < 1]
ABOVE = [b for b in BIG if b[6] > 1]
F["over_names"] = ", ".join(o[1] for o in OVER[:6])
F["over0_names"] = ", ".join(o[1] for o in OVER0[:6])
F["under_names"] = ", ".join(b[1] for b in UNDER[:6])
F["above_names"] = ", ".join(b[1] for b in ABOVE[:6])
F["under0_names"] = ", ".join([b[1] for b in BIG if b[11] < 1][:6])
F["top_oe"] = sig2(OVER[0][5])
F["top_name"] = OVER[0][1]
F["lund0_oe"] = sig2([o for o in OVER0 if o[1] == "Lund"][0][5])
_l = [o for o in OVER if o[1] == "Lund"]
F["lund_oe"] = sig2(_l[0][5]) if _l else sig2([o for o in OVER0 if o[1] == "Lund"][0][5])


def _big(name, k=5):
    b = [x for x in BIG if x[1] == name][0]
    return sig2(b[k])


for nm, key in (("London", "london"), ("Paris", "paris"), ("Vienna", "vienna"), ("Berlin", "berlin"), ("Istanbul", "istanbul"),
                ("Moscow", "moscow")):
    F[key + "_oe"] = _big(nm)
    F[key + "_oe0"] = _big(nm, 9)
C = R["centres"]["all"]
F["c1500"] = "%.0f°N %.0f°E" % (C["1500"]["lat"], C["1500"]["lon"])
F["c1900"] = "%.0f°N %.0f°W" % (C["1900"]["lat"], -C["1900"]["lon"])
CP = R["centres"]["population"]
F["cpop"] = "%.0f°N to %.0f°N, %.0f°E to %.0f°E" % (min(v["lat"] for v in CP.values()), max(v["lat"] for v in CP.values()),
                                                     min(v["lon"] for v in CP.values()), max(v["lon"] for v in CP.values()))
SE = R["seed_editions"]
_sw = [c for c in SE["countries_1850"] if c["code"] == "SWE"][0]
F.update({"swe_rate": sig2(_sw["rate"]), "swe_rank": str(_sw["rank_rate"]), "swe_rank3": str(_sw["rank_rate_ed3"]),
          "swe_rank_ne": str(_sw["rank_rate_noneuro"]), "swe_rate3": sig2(_sw["rate_ed3"]), "swe_sv": pc(_sw["only_sv_share"]),
          "swe_sv_1700": pc(SE["single_edition"]["swe_only_sv_by_period"]["1700"]),
          "single_total": n(SE["single_edition"]["single_total"]), "single_other": n(SE["single_edition"]["single_other"])})
_top3 = [c for c in SE["countries_1850"] if c["rank_rate_ed3"] == 1][0]
F["top3_name"] = CNAME.get(_top3["code"], _top3["code"])
F["top3_rate"] = sig2(_top3["rate_ed3"])
_cr = list(csv.DictReader(open(os.path.join(os.path.dirname(DATA), "qa", "buringh_coordinate_review.csv"))))
F["coord_fixed"] = n(sum(r["status"] == "repaired" for r in _cr))
F["coord_dropped"] = n(sum(r["status"] == "dropped" for r in _cr))
F["coord_unverified"] = n(sum(r["status"] == "unverified" for r in _cr))
F["coord_total"] = n(len(_cr))
EARLY = "elsewhere's population before 1800 is a rough estimate"
REV = {"k": 4, "n": 100}
REV["p"] = REV["k"] / REV["n"]
from common import wilson as _w
REV["ci"] = _w(REV["k"], REV["n"])
F.update({"rev_k": "4", "rev_n": "100", "rev_p": pc(REV["p"], 1), "rev_ci": "%s to %s" % (pc(REV["ci"][0], 1), pc(REV["ci"][1], 1))})

if CHK:
    F.update({"chk_k": n(CHK["errors"]), "chk_n": n(CHK["n"]), "chk_p": pc(CHK["rate"], 1),
              "chk_ci": "%s to %s" % (pc(CHK["ci"][0], 1), pc(CHK["ci"][1], 1)),
              "chk_any_k": n(CHK["any_issue"]), "chk_any_p": pc(CHK["any_rate"], 1)})
    ERRLINE = ("Random check of 150 people against Wikidata: %s with a clear error (%s; 95%% interval %s); an independent "
               "review's random check of 100 found %s (%s; %s). Both are AI-assisted readings, to be reviewed by the author "
               "before release. Edition one's check: 0 of 150." % (F["chk_k"], F["chk_p"], F["chk_ci"], F["rev_k"], F["rev_p"],
                                                                 F["rev_ci"]))
    ERRSHORT = ("Random checks: %s of 150 (%s) and %s of 100 (%s) with a clear error; AI-assisted readings, to be reviewed "
                "by the author; edition one: 0 of 150" % (F["chk_k"], F["chk_p"], F["rev_k"], F["rev_p"]))
else:
    ERRLINE = ERRSHORT = "Random check pending."

THREATS = ("Counts are of recorded notable people. The source was built from seven Wikipedia editions (English, French, "
           "German, Italian, Spanish, Portuguese and Swedish) plus Wikidata, so it measures who is written about in those "
           "languages, which favours Europe, the Americas, Sweden and men. Borders are today's; Europe is Natural Earth's "
           "continent, with all of Russia and without Turkey; a birthplace is not where a life's work was done; populations "
           "before 1900 are modelled estimates, and outside Europe before 1800 rough ones.")
GENIUS = ("The title borrows a familiar phrase. There is no test of genius in these data: they count people whom later "
          "writers chose to record, and say nothing about ability or talent.")
