"""Reddit collage, 2400 x 3000, light background: hero hexagon map of Europe (births 1850 to 1899, per head of the time),
a strip of nine small maps through the half centuries with the centre of recorded births, towns above their size, the
four fields, and the documentation-bias result beside the headline. Every number from data/results.json."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "code"))
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from figlib import PAPER, PAPER2, INK, MUTED, RULE, HATCH, RAMP, CLASS_LAB, FIELD_COL, FIELD_LAB, check_layout
import mapdraw
from facts import R, F, OVER, BIG, UNDER, ABOVE, ERRSHORT, THREATS, EARLY
from common import PERIODS, FIELDS, AI_STATEMENT, PAGE_URL

OUT = os.path.join(HERE, "geography-of-genius.png")
FD, FS, FM = "Fraunces", "Source Serif 4", "IBM Plex Mono"


def main():
    fig = plt.figure(figsize=(24, 30), dpi=100)
    fig.patch.set_facecolor(PAPER)
    # title band
    fig.text(0.035, 0.982, "THE GEOGRAPHY OF GENIUS · SECOND EDITION", fontfamily=FM, fontsize=20, color="#8C2D22", va="top")
    fig.text(0.035, 0.962, "Where the record's scientists, writers,\ncomposers and inventors were born", fontfamily=FD,
             fontweight="bold", fontsize=50, color=INK, va="top", linespacing=1.0)
    fig.text(0.035, 0.894, "Recorded births per head of the population of their time, 1500 to 1949.\n%s people from a database built from seven Wikipedias and Wikidata:\na map of who is written about, not of talent." % F["people"],
             fontfamily=FS, style="italic", fontsize=23, color=MUTED, va="top", linespacing=1.3)
    # headline box (right)
    import textwrap as _tw
    ax = fig.add_axes([0.615, 0.83, 0.355, 0.156])
    ax.set_axis_off()
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, facecolor=PAPER2, edgecolor=RULE, lw=1.5))
    ax.text(0.04, 0.94, "Europe's lead in recorded births per head", fontfamily=FM, fontsize=14, color=MUTED, va="top",
            transform=ax.transAxes)
    ax.text(0.04, 0.83, "%s× then %s×" % (F["rr17"], F["rr19"]), fontfamily=FD, fontweight="bold", fontsize=42, color=INK,
            va="top", transform=ax.transAxes)
    body = ("for people born in the 1700s, then 1900 to 1949 (95%% intervals %s and %s; %s). E1: supported. "
            % (F["rr17_ci"], F["rr19_ci"], EARLY))
    body2 = ("Documentation, births 1850 to 1899: the source was seeded from seven Western European Wikipedias. Counting only "
             "people in a non-European-language Wikipedia cuts the gap from about %s× to %s×; requiring 3+ editions leaves it "
             "at %s× (E3: not supported)." % (F["h1_s"], F["e3_ne"], F["e3_rr3"]))
    body3 = ERRSHORT + "."
    ax.text(0.04, 0.6, "\n".join(_tw.wrap(body, 66)), fontfamily=FS, fontsize=12.5, color=INK, va="top", transform=ax.transAxes,
            linespacing=1.22)
    ax.text(0.04, 0.4, "\n".join(_tw.wrap(body2, 70)), fontfamily=FS, fontsize=12, color=INK, va="top", transform=ax.transAxes,
            linespacing=1.22)
    ax.text(0.04, 0.155, "\n".join(_tw.wrap(body3, 74)), fontfamily=FS, fontsize=11.5, color=MUTED, va="top",
            transform=ax.transAxes, linespacing=1.2)
    # hero map
    ax = fig.add_axes([0.02, 0.475, 0.96, 0.345])
    mapdraw.base(ax, (-2.45e6, 3.55e6, 4.1e6, 7.32e6))
    mapdraw.hexes(ax, 1850, lw=0.6)
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, fill=False, edgecolor=RULE, lw=2, zorder=40))
    labs = [("London", -0.13, 51.5, -15.0, 53.6), ("Paris", 2.35, 48.86, -15.0, 48.6), ("Madrid", -3.7, 40.42, -15.5, 46.0),
            ("Rome", 12.5, 41.9, 15.5, 35.3), ("Vienna", 16.37, 48.21, 22.0, 34.5), ("Istanbul", 28.98, 41.0, 34.5, 43.6),
            ("Stockholm", 18.07, 59.33, -13.0, 60.4), ("Lund", 13.19, 55.7, -13.0, 56.9)]
    for t, lo, la, tx, ty in labs:
        mapdraw.label(ax, t, lo, la, tx, ty, size=17)
    ax.text(0.015, 0.97, "Born 1850 to 1899", transform=ax.transAxes, fontfamily=FD, fontweight="bold", fontsize=34, color=INK,
            va="top", bbox=dict(boxstyle="round,pad=0.3", fc=PAPER2, ec=RULE))
    hs = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(RAMP, CLASS_LAB)]
    hs.append(Patch(facecolor="none", edgecolor=HATCH, hatch="////", label="1 to 4 births: too few to rate"))
    lg = ax.legend(handles=hs, loc="lower left", bbox_to_anchor=(0.005, 0.005), fontsize=15, title="Recorded births per million residents\nof the time, per half century\n(hexagons of 100 km radius)",
                   title_fontsize=15, frameon=True, facecolor=PAPER2, edgecolor=RULE, borderpad=0.8)
    lg.set_zorder(30)
    # strip of nine
    fig.text(0.035, 0.465, "Half century by half century: Europe fills in, and the centre of recorded births (ringed dot) drifts north-west",
             fontfamily=FD, fontweight="bold", fontsize=27, color=INK, va="top")
    C = R["centres"]["all"]
    w = 0.96 / 9
    for k, p in enumerate(PERIODS):
        ax = fig.add_axes([0.02 + k * w + 0.002, 0.355, w - 0.004, 0.085])
        mapdraw.base(ax, (-1.6e6, 3.6e6, 3.9e6, 7.45e6), borders=False)
        mapdraw.hexes(ax, p)
        xs, ys = zip(*[mapdraw.proj(C[str(q)]["lon"], C[str(q)]["lat"]) for q in PERIODS[:k + 1]])
        ax.plot(xs, ys, "-", color=INK, lw=1.6, zorder=10)
        ax.plot(xs[-1], ys[-1], "o", color=PAPER, mec=INK, mew=2.4, ms=10, zorder=11)
        ax.set_title("%d–%d" % (p, p + 49), fontsize=17, fontfamily=FS, color=INK, pad=4)
    fig.text(0.035, 0.36, "By 1900 to 1949 the centre sits off western Ireland (%s), pulled west by births in the Americas; the "
             "centre of HYDE population stayed in Central Asia (%s)." % (F["c1900"], F["cpop"]), fontfamily=FS, style="italic", fontsize=17,
             color=MUTED, va="top")
    # towns panel
    ax = fig.add_axes([0.13, 0.14, 0.33, 0.136])
    fig.text(0.035, 0.318, "Towns that punched above their weight", fontfamily=FD, fontweight="bold", fontsize=27, color=INK, va="top")
    fig.text(0.035, 0.297, "Recorded births 1500 to 1949 ÷ expected for size, country and half century (95% intervals)", fontfamily=FS,
             style="italic", fontsize=16, color=MUTED, va="top")
    rows = OVER[:10][::-1]
    for i, r in enumerate(rows):
        ax.plot([r[6], r[7]], [i, i], color=MUTED, lw=2.4)
        ax.plot(r[5], i, "o", color="#8C2D22", ms=13, mec=PAPER, mew=1.5)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[1] for r in rows], fontsize=17)
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10])
    ax.set_xticklabels(["1×", "2×", "5×", "10×"], fontsize=15)
    ax.xaxis.set_minor_formatter(plt.NullFormatter())
    ax.axvline(1, color=MUTED, ls=":")
    ax.set_xlim(0.8, 14)
    bigtxt = ax.text(-0.3, -0.12, "\n".join(_tw.wrap(
        "Biggest cities of 1850, allowing for country: below expectation %s; above %s. Not allowing for country, the list "
        "was led by %s. Capitals and university towns: about %s× towns of their size in the same country (%s; E2 supported)."
        % (", ".join(b[1] for b in UNDER[:4]), ", ".join(b[1] for b in ABOVE[:4]), F["over0_names"].rsplit(", ", 2)[0], F["e2"],
           F["e2_ci"]), 86)), transform=ax.transAxes, fontsize=14, color=INK, va="top", fontfamily=FS, linespacing=1.2)
    # four fields
    fig.text(0.52, 0.318, "Four fields, born 1850 to 1899", fontfamily=FD, fontweight="bold", fontsize=27, color=INK, va="top")
    fig.text(0.52, 0.297, "Same colour scale as the big map", fontfamily=FS, style="italic", fontsize=16, color=MUTED, va="top")
    for i, f in enumerate(FIELDS):
        ax = fig.add_axes([0.52 + (i % 2) * 0.235, 0.19 - (i // 2) * 0.094, 0.225, 0.088])
        mapdraw.base(ax, (-1.4e6, 3.4e6, 4.15e6, 7.35e6), borders=False)
        mapdraw.hexes(ax, 1850, f)
        ax.text(0.03, 0.95, "%s · %s" % (FIELD_LAB[f], "{:,}".format(R["counts"]["by_period_field"]["1850"][f])),
                transform=ax.transAxes, fontsize=16, fontweight="bold", color=FIELD_COL[f], va="top",
                bbox=dict(boxstyle="round,pad=0.25", fc=PAPER2, ec=FIELD_COL[f], lw=1.2))
    fig.text(0.52, 0.089, "Composers slightly more concentrated than scientists in all %s half centuries, clearly so in %s\n"
             "(E4: not supported; two hexagon changes made after a first result moved this from 1 to 2)." % (
                 F["e4_m"], F["e4_k"]), fontsize=14, color=INK, fontfamily=FS, linespacing=1.25, va="top")
    # footer
    foot = ("Data: Laouenan et al. (2022), cross-verified database of notable people (CC BY-NC-SA 4.0; this image is shared under "
            "the same licence). Population: HYDE 3.3 (Klein Goldewijk) and Gapminder via Our World in Data (CC BY 4.0; based on free "
            "material from GAPMINDER.ORG, CC-BY LICENSE); "
            "European towns: Buringh (2020, CC0); capitals and universities: Wikidata (CC0); Natural Earth. " + THREATS +
            " Dr Tristan Hotham · Independent researcher · 2026 · " + PAGE_URL)
    import textwrap
    fig.text(0.035, 0.006, "\n".join(textwrap.wrap(foot, 228)), fontfamily=FM, fontsize=11, color=MUTED, va="bottom",
             linespacing=1.4)
    check_layout(fig, list(fig.texts) + [bigtxt], "collage")
    fig.savefig(OUT, dpi=100, facecolor=PAPER)
    plt.close(fig)
    print(OUT)


if __name__ == "__main__":
    main()
