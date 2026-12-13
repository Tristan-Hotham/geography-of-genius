"""Step 08: figures for the paper and blog (blog/ and release/paper/figures/), every value from data/ files."""
import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from common import ROOT, DATA, PERIODS, FIELDS, plab
from figlib import (PAPER, INK, MUTED, RULE, HATCH, RAMP, CLASS_LAB, FIELD_COL, FIELD_LAB, title, foot, SEA)
import mapdraw
from facts import R, F, E1, E2, E3, E4, ED1, OVER, BIG, ERRSHORT, THREATS, nice
import hexgrid

OUT = os.path.join(ROOT, "blog")
os.makedirs(OUT, exist_ok=True)
SRC = ("Sources: Laouenan et al. (2022), cross-verified database of notable people (CC BY-NC-SA 4.0); population: HYDE 3.3 "
       "(Klein Goldewijk) and Gapminder via Our World in Data (CC BY 4.0; based on free material from GAPMINDER.ORG, CC-BY "
       "LICENSE); Buringh (2020) European towns (CC0); Natural Earth.")
PL = [str(p) for p in PERIODS]
XL = ["%d–%d" % (p, p + 49) for p in PERIODS]
XS = ["%d" % p for p in PERIODS]


def save(fig, name):
    from matplotlib.ticker import NullFormatter
    for ax in fig.axes:
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_minor_formatter(NullFormatter())
    fig.savefig(os.path.join(OUT, name), dpi=115)
    plt.close(fig)


def rate_legend(ax, loc="lower left", title_="Recorded births per million\nresidents of the time, per half century", ncol=1,
                fs=9.5):
    hs = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(RAMP, CLASS_LAB)]
    hs.append(Patch(facecolor="none", edgecolor=HATCH, hatch="////", label="1 to 4 births (too few to rate)"))
    lg = ax.legend(handles=hs, loc=loc, title=title_, fontsize=fs, title_fontsize=fs, frameon=True, ncol=ncol,
                   facecolor=PAPER, edgecolor=RULE)
    lg.set_zorder(20)


EU_LABELS = [("London", -0.13, 51.5, -3.6, 53.4), ("Paris", 2.35, 48.86, -4.3, 47.2), ("Rome", 12.5, 41.9, 10.8, 39.6),
             ("Vienna", 16.37, 48.21, 17.8, 44.2), ("Stockholm", 18.07, 59.33, 20.2, 57.4), ("Berlin", 13.4, 52.52, 15.0, 55.2),
             ("Moscow", 37.6, 55.75, 38.0, 58.6)]


def fig_maps():
    fig, axs = plt.subplots(3, 3, figsize=(15, 12.2))
    for ax, p, xl in zip(axs.flat, PERIODS, XL):
        mapdraw.base(ax, "europe_wide")
        mapdraw.hexes(ax, p)
        ax.set_title("Born " + xl, fontsize=14, color=INK, loc="left", fontfamily="Fraunces", fontweight="bold")
    hs = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(RAMP, CLASS_LAB)]
    hs.append(Patch(facecolor="none", edgecolor=HATCH, hatch="////", label="1 to 4 births"))
    fig.legend(handles=hs, loc="lower center", ncol=8, fontsize=10, frameon=False, bbox_to_anchor=(0.5, 0.045),
               title="Recorded births per million residents of the time, per half century", title_fontsize=10.5)
    title(fig, "Recorded births per head, half century by half century",
          "Scientists, writers, composers and inventors in the cross-verified database, by hexagon of 100 km radius, "
          "against HYDE population of the time.")
    foot(fig, SRC + " Hexagons with no recorded birth are left plain.")
    fig.subplots_adjust(left=0.02, right=0.98, top=0.86, bottom=0.13, hspace=0.16, wspace=0.03)
    save(fig, "fig_periods.png")


def fig_world():
    fig, axs = plt.subplots(1, 2, figsize=(16, 5.6))
    for ax, p in zip(axs, (1700, 1900)):
        mapdraw.base(ax, "world")
        mapdraw.hexes(ax, p)
        ax.set_title("Born %d to %d" % (p, p + 49), fontsize=14, loc="left", fontfamily="Fraunces", fontweight="bold")
    rate_legend(axs[0], loc="lower left", fs=8)
    title(fig, "Beyond Europe: the world map fills in after 1800", None)
    foot(fig, SRC)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.08, wspace=0.02)
    save(fig, "fig_world.png")


def fig_e1():
    fig, ax = plt.subplots(figsize=(11, 6.4))
    x = np.arange(len(PERIODS))
    rr = [E1["periods"][p]["rr"] for p in PL]
    lo = [E1["periods"][p]["lo"] for p in PL]
    hi = [E1["periods"][p]["hi"] for p in PL]
    ax.fill_between(x, lo, hi, color="#E6AA57", alpha=0.35, lw=0, label="95% interval (countries resampled)")
    ax.plot(x, rr, "-o", color=INK, lw=2, ms=7, label="All four fields")
    for f in FIELDS:
        v = [E1["by_field"][f][p]["rr"] for p in PL]
        v = [np.nan if (a is None or E1["by_field"][f][p]["n_O"] < 10) else a for a, p in zip(v, PL)]
        ax.plot(x, v, "-", color=FIELD_COL[f], lw=1.4, alpha=0.9, label=FIELD_LAB[f] + " (where elsewhere has 10+)")
    ax.set_yscale("log")
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 200, 500])
    ax.set_yticklabels(["1", "2", "5", "10", "20", "50", "100", "200", "500"])
    ax.axhline(1, color=MUTED, lw=1, ls=":")
    ax.set_xticks(x)
    ax.set_xticklabels(XS)
    ax.set_xlabel("Half century of birth (start year)")
    ax.set_ylabel("Europe's rate as a multiple of elsewhere's")
    ax.legend(fontsize=9.5, frameon=True, facecolor=PAPER, edgecolor=RULE, loc="lower left")
    title(fig, "Europe's lead in recorded births per head narrowed after 1700",
          "E1: about %s times for births in the 1700s, about %s times for 1900 to 1949 (ratio %s; %s)." % (
              F["rr17"], F["rr19"], F["e1"], F["e1_ci"]))
    foot(fig, SRC + " " + THREATS)
    fig.subplots_adjust(top=0.78, bottom=0.27, left=0.1, right=0.97)
    save(fig, "fig_e1.png")


def fig_ed1():
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.4))
    ax = axs[0]
    labs = ["Planned interval\n(edition one, Wald)", "Countries resampled\n(this edition)"]
    vals = [ED1["H1"]["ratio"], E3["subsets"]["all"]["rr"]]
    los = [ED1["H1"]["lo"], E3["subsets"]["all"]["lo"]]
    his = [ED1["H1"]["hi"], E3["subsets"]["all"]["hi"]]
    for i in range(2):
        ax.plot([los[i], his[i]], [i, i], color=INK, lw=2.4)
        ax.plot(vals[i], i, "o", color="#B9502A", ms=9, mec=PAPER)
    ax.set_xscale("log")
    ax.set_xticks([2, 5, 10, 20, 50])
    ax.set_xticklabels(["2", "5", "10", "20", "50"])
    ax.set_yticks([0, 1])
    ax.set_yticklabels(labs)
    ax.set_ylim(-0.6, 1.6)
    ax.set_title("H1: Europe against elsewhere, born 1850 to 1899", loc="left", fontsize=12)
    ax = axs[1]
    eu, ot = ED1["Europe"], ED1["Elsewhere"]
    for i, f in enumerate(["composer", "writer"]):
        r = eu[f]["rate_per_million"] / ot[f]["rate_per_million"]
        ax.bar(i, r, color=FIELD_COL[f], width=0.55)
        ax.text(i, r + 0.2, "%.1f" % r, ha="center", fontsize=12)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Composers", "Writers"])
    ax.set_ylabel("Europe's rate / elsewhere's")
    ax.set_title("H2: composer ratio over writer ratio %s (%s)" % (F["h2_s"], F["h2_ci_s"]), loc="left", fontsize=12)
    title(fig, "Edition one's two planned tests, recomputed",
          "Same inputs and code logic: H1 %s (published %s), %s; H2 %s (published %s), %s." % (
              F["h1"], F["h1"], F["h1_v"], F["h2"], F["h2"], F["h2_v"]))
    foot(fig, SRC)
    fig.subplots_adjust(top=0.78, bottom=0.18, left=0.17, right=0.97, wspace=0.35)
    save(fig, "fig_ed1.png")


def fig_centre():
    fig, ax = plt.subplots(figsize=(11, 7.2))
    mapdraw.base(ax, (-5.6e6, 4.6e6, 2.6e6, 8.0e6))
    C = R["centres"]
    for f in ["all"] + FIELDS:
        xs, ys = zip(*[mapdraw.proj(C[f][p]["lon"], C[f][p]["lat"]) for p in PL])
        lw, ms = (2.6, 7) if f == "all" else (1.1, 3.5)
        ax.plot(xs, ys, "-o", color=FIELD_COL[f], lw=lw, ms=ms, mec=PAPER, mew=0.6, zorder=6, label=FIELD_LAB[f])
    xs, ys = zip(*[mapdraw.proj(C["all"][p]["lon"], C["all"][p]["lat"]) for p in PL])
    for i in (0, 4, 6, 8):
        ax.annotate(XS[i], (xs[i], ys[i]), xytext=(0, -16 if i != 8 else 12), textcoords="offset points", fontsize=11,
                    ha="center", color=INK, zorder=9, bbox=dict(boxstyle="round,pad=0.15", fc=PAPER, ec="none", alpha=0.9))
    ax.legend(loc="lower left", fontsize=10, frameon=True, facecolor=PAPER, edgecolor=RULE, title="Centre of recorded births")
    title(fig, "The centre of recorded births drifted north-west into the Atlantic",
          "Mean position of birthplaces (as points on the globe) per half century, from %s in 1500 to 1549 to %s in "
          "1900 to 1949, pulled west by the Americas. The centre of HYDE population stayed in Central Asia (%s)." % (
              F["c1500"], F["c1900"], F["cpop"]))
    foot(fig, SRC)
    fig.subplots_adjust(top=0.84, bottom=0.08, left=0.02, right=0.98)
    save(fig, "fig_centre.png")


def fig_towns():
    fig, axs = plt.subplots(1, 2, figsize=(13, 7.6))
    ax = axs[0]
    rows = OVER[:12][::-1]
    for i, r in enumerate(rows):
        ax.plot([r[6], r[7]], [i, i], color=MUTED, lw=1.6)
        ax.plot(r[5], i, "o", color="#8C2D22", ms=8, mec=PAPER)
        ax.text(r[7] * 1.06, i, "%d born" % r[3], va="center", fontsize=9, color=MUTED)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[1] for r in rows])
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10])
    ax.set_xticklabels(["1", "2", "5", "10"])
    ax.set_xlim(0.8, 25)
    ax.axvline(1, color=MUTED, ls=":")
    ax.set_xlabel("Recorded births / expected for size, country and period")
    ax.set_title("Towns well above expectation", loc="left", fontsize=13)
    ax = axs[1]
    rows = BIG[:16][::-1]
    for i, r in enumerate(rows):
        c = "#1f6fc4" if r[7] < 1 else ("#8C2D22" if r[6] > 1 else MUTED)
        ax.plot([r[6], r[7]], [i, i], color=MUTED, lw=1.6)
        ax.plot(r[9], i, "o", mfc="none", mec=MUTED, ms=7, mew=1.2)
        ax.plot(r[5], i, "o", color=c, ms=8, mec=PAPER)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["%s (%s k in 1850)" % (r[1], "{:,}".format(int(r[8]))) for r in rows], fontsize=10)
    ax.set_xscale("log")
    ax.set_xticks([0.2, 0.5, 1, 2])
    ax.set_xticklabels(["0.2", "0.5", "1", "2"])
    ax.axvline(1, color=MUTED, ls=":")
    ax.set_xlabel("Recorded births / expected")
    ax.set_title("The 16 biggest cities of 1850", loc="left", fontsize=13)
    ax.plot([], [], "o", color=MUTED, ms=7, label="allowing for country (blue: below, red: above)")
    ax.plot([], [], "o", mfc="none", mec=MUTED, ms=7, label="not allowing for country")
    ax.legend(loc="lower left", fontsize=9, frameon=True, facecolor=PAPER, edgecolor=RULE, bbox_to_anchor=(0, -0.3))
    title(fig, "Allowing for country, a few university and court towns stand out",
          "European towns of 5,000+ in Buringh's data, 1500 to 1949 pooled; expected births from a model of town size with "
          "country by half-century effects; 95% intervals.")
    foot(fig, SRC + " Births are placed in a town when their point lies within a radius set by the town's size; town "
          "coordinates checked against GeoNames.")
    fig.subplots_adjust(top=0.82, bottom=0.25, left=0.2, right=0.98, wspace=0.62)
    save(fig, "fig_towns.png")


def forest(ax, rows, null=1.0, log=True):
    for i, (lab, v, lo, hi, main) in enumerate(rows[::-1]):
        ax.plot([lo, hi], [i, i], color=INK if main else MUTED, lw=2.4 if main else 1.5)
        ax.plot(v, i, "o" if main else "s", color="#B9502A" if main else MUTED, ms=9 if main else 6, mec=PAPER)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows[::-1]])
    ax.axvline(null, color=MUTED, ls=":")
    if log:
        ax.set_xscale("log")


def fig_e2():
    fig, ax = plt.subplots(figsize=(10, 5.2))
    rows = [("Capital or university town (E2)", E2["rr"], E2["lo"], E2["hi"], True),
            ("Capital (separate term)", E2["separate"]["cap"]["rr"], E2["separate"]["cap"]["lo"], E2["separate"]["cap"]["hi"], False),
            ("University town (separate term)", E2["separate"]["uni"]["rr"], E2["separate"]["uni"]["lo"], E2["separate"]["uni"]["hi"], False),
            ("Without the 10 largest towns", E2["without_10_largest"]["rr"], E2["without_10_largest"]["lo"], E2["without_10_largest"]["hi"], False),
            ("Town radii halved", E2["radii_halved"]["rr"], E2["radii_halved"]["lo"], E2["radii_halved"]["hi"], False)]
    forest(ax, rows)
    ax.set_xticks([0.8, 1, 1.25, 1.5, 2])
    ax.set_xticklabels(["0.8", "1", "1.25", "1.5", "2"])
    ax.set_xlabel("Rate ratio against other towns of similar size, same country and period")
    title(fig, "E2: capitals and university towns, about %s times the rate" % F["e2"],
          "Poisson model of %s European town-periods; intervals clustered by country." % F["e2_cells"])
    foot(fig, SRC)
    fig.subplots_adjust(top=0.8, bottom=0.26, left=0.33, right=0.97)
    save(fig, "fig_e2.png")


def fig_e3():
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.6))
    S = E3["subsets"]
    rows = [("All (edition one's headline)", S["all"]["rr"], S["all"]["lo"], S["all"]["hi"], False),
            ("In 3+ language editions (E3)", S["ed3"]["rr"], S["ed3"]["lo"], S["ed3"]["hi"], True),
            ("In 5+ editions", S["ed5"]["rr"], S["ed5"]["lo"], S["ed5"]["hi"], False),
            ("In 10+ editions", S["ed10"]["rr"], S["ed10"]["lo"], S["ed10"]["hi"], False),
            ("In a non-European-language edition", S["noneuro"]["rr"], S["noneuro"]["lo"], S["noneuro"]["hi"], False)]
    forest(axs[0], rows)
    axs[0].set_xticks([2, 5, 10, 20, 50])
    axs[0].set_xticklabels(["2", "5", "10", "20", "50"])
    axs[0].set_xlabel("Europe / elsewhere, born 1850 to 1899")
    ax = axs[1]
    x = np.arange(len(PERIODS))
    for k, lab, c in (("all", "All", INK), ("ed3", "3+ editions", "#B9502A"), ("noneuro", "Non-European-language edition", "#1f6fc4")):
        ax.plot(x, [E3["by_period"][k][p]["rr"] for p in PL], "-o", color=c, label=lab, ms=5)
    ax.set_yscale("log")
    ax.set_yticks([2, 5, 10, 20, 50, 100, 200])
    ax.set_yticklabels(["2", "5", "10", "20", "50", "100", "200"])
    ax.set_xticks(x)
    ax.set_xticklabels(XS, fontsize=9)
    ax.legend(fontsize=9.5, frameon=False)
    ax.set_ylabel("Europe / elsewhere")
    title(fig, "E3: counting only widely covered people does not shrink the gap",
          "People in 3+ language editions give about the same ratio (%s times; relative to all %s, 95%% interval %s). "
          "Counting only people found in a non-European-language edition cuts it to about %s times (relative %s, %s)." % (
              F["e3_rr3"], F["e3"], F["e3_ci"], F["e3_ne"], F["e3_ne_rel"], F["e3_ne_ci"]))
    foot(fig, SRC + " Intervals: countries resampled within Europe and elsewhere.")
    fig.subplots_adjust(top=0.78, bottom=0.2, left=0.24, right=0.97, wspace=0.3)
    save(fig, "fig_e3.png")


def fig_e4():
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    x = np.arange(len(PERIODS))
    P = E4["periods"]
    axs[0].plot(x, [P[p]["gini_composer_matched"] for p in PL], "-o", color=FIELD_COL["composer"], label="Composers")
    axs[0].plot(x, [P[p]["gini_science_matched"] for p in PL], "-o", color=FIELD_COL["science"], label="Scientists (size-matched)")
    axs[0].set_ylabel("Concentration across hexagons (Gini, per head)")
    axs[0].legend(frameon=False)
    D = [P[p]["D"] for p in PL]
    axs[1].errorbar(x, D, yerr=[np.array(D) - [P[p]["lo"] for p in PL], np.array([P[p]["hi"] for p in PL]) - D], fmt="o",
                    color=INK, ecolor=MUTED, capsize=3)
    axs[1].axhline(0, color=MUTED, ls=":")
    axs[1].set_ylabel("Composers minus scientists")
    for a in axs:
        a.set_xticks(x)
        a.set_xticklabels(XS, fontsize=9)
    title(fig, "E4: composers only slightly more concentrated than scientists",
          "Higher in all %s periods, but clearly so in only %s of %s: not supported." % (F["e4_pos"], F["e4_k"], F["e4_m"]))
    foot(fig, SRC)
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.08, right=0.98, wspace=0.28)
    save(fig, "fig_e4.png")


def fig_fields():
    fig = plt.figure(figsize=(15, 9.2))
    gs = fig.add_gridspec(2, 4, height_ratios=[1, 1.25])
    for i, f in enumerate(FIELDS):
        ax = fig.add_subplot(gs[0, i])
        mapdraw.base(ax, "europe")
        mapdraw.hexes(ax, 1850, f)
        ax.set_title(FIELD_LAB[f] + ", born 1850 to 1899", loc="left", fontsize=12, color=FIELD_COL[f], fontweight="bold")
    ax = fig.add_subplot(gs[1, :2])
    x = np.arange(len(PERIODS))
    for f in FIELDS:
        ax.plot(x, [R["rates"][f][p]["europe"] for p in PL], "-o", color=FIELD_COL[f], label=FIELD_LAB[f] + ", Europe", ms=5)
        ax.plot(x, [R["rates"][f][p]["elsewhere"] for p in PL], "--", color=FIELD_COL[f], lw=1.2, label=FIELD_LAB[f] + ", elsewhere")
    ax.set_yscale("log")
    ax.set_yticks([0.01, 0.1, 1, 10])
    ax.set_yticklabels(["0.01", "0.1", "1", "10"])
    ax.set_xticks(x)
    ax.set_xticklabels(XS, fontsize=9)
    ax.set_ylabel("Per million residents\nper half century")
    ax.legend(fontsize=8, ncol=2, frameon=False)
    ax2 = fig.add_subplot(gs[1, 2:])
    ax2.set_axis_off()
    rate_legend(ax2, loc="center", fs=9)
    title(fig, "Four fields, four maps", "Same rate scale in each map. Below: each field's rate in Europe (solid) and elsewhere (dashed), by half century of birth.")
    foot(fig, SRC)
    fig.subplots_adjust(top=0.86, bottom=0.11, left=0.08, right=0.98, wspace=0.05, hspace=0.2)
    save(fig, "fig_fields.png")


def fig_people():
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.4))
    x = np.arange(len(PERIODS))
    for f in FIELDS:
        W = R["women"][f]
        y = [W[p]["share"] * 100 if W[p]["n"] >= 30 else np.nan for p in PL]
        axs[0].plot(x, y, "-o", color=FIELD_COL[f], label=FIELD_LAB[f], ms=5)
        M = R["movement"][f]
        axs[1].plot(x, [M[p]["share_other_country"] * 100 if p in M and M[p]["n"] >= 30 else np.nan for p in PL], "-o",
                    color=FIELD_COL[f], label=FIELD_LAB[f], ms=5)
    axs[0].set_ylabel("Women, % of recorded people")
    axs[1].set_ylabel("% who died in another present-day country")
    for a in axs:
        a.set_xticks(x)
        a.set_xticklabels(XS, fontsize=9)
        a.legend(frameon=False, fontsize=9)
    title(fig, "Who is counted, and how far they went",
          "Women are %s of all records (%s among writers, %s among scientists). Of those with a place of death, %s died more "
          "than 50 km from where they were born (median %s km)." % (F["wom_all"], F["wom_wri"], F["wom_sci"], F["mv_50"], F["mv_med"]))
    foot(fig, SRC + " Periods with fewer than 30 records are not drawn.")
    fig.subplots_adjust(top=0.8, bottom=0.17, left=0.07, right=0.98, wspace=0.22)
    save(fig, "fig_people.png")


if __name__ == "__main__":
    for fn in (fig_ed1, fig_e1, fig_maps, fig_world, fig_centre, fig_towns, fig_e2, fig_e3, fig_e4, fig_fields, fig_people):
        fn()
        print(fn.__name__)
