"""Step 10b: header image, 1200 x 630: the 1850 to 1899 hexagon map of Europe with a few place names, and the title."""
import os
import shutil
import matplotlib.pyplot as plt
from common import ROOT
from figlib import PAPER, INK, MUTED, RULE, check_layout
import mapdraw
from facts import F, EARLY


def main():
    fig = plt.figure(figsize=(12, 6.3), dpi=100)
    fig.patch.set_facecolor(PAPER)
    ax = fig.add_axes([0.43, 0.02, 0.56, 0.96])
    mapdraw.base(ax, (-1.25e6, 2.9e6, 4.0e6, 7.35e6))
    mapdraw.hexes(ax, 1850, lw=0.4)
    for t, lo, la, tx, ty in [("London", -0.13, 51.5, -14.0, 55.6), ("Paris", 2.35, 48.86, -11.0, 46.0),
                              ("Stockholm", 18.07, 59.33, -3.0, 63.4), ("Vienna", 16.37, 48.21, 20.5, 34.3),
                              ("Rome", 12.5, 41.9, 14.0, 34.8)]:
        mapdraw.label(ax, t, lo, la, tx, ty, size=11)
    fig.text(0.04, 0.9, "SECOND EDITION · DATA STUDY", fontfamily="IBM Plex Mono", fontsize=12, color="#8C2D22", va="top")
    fig.text(0.04, 0.84, "The Geography\nof Genius", fontfamily="Fraunces", fontweight="bold", fontsize=46, color=INK, va="top",
             linespacing=1.0)
    fig.text(0.04, 0.56, "Where recorded scientists, writers,\ncomposers and inventors were born,\n1500 to 1949, per head of the\n"
             "population of their time", fontsize=14, style="italic", color=MUTED, va="top", linespacing=1.3)
    fig.text(0.04, 0.3, "Europe's lead: about %s× in the 1700s,\nabout %s× for births 1900 to 1949\n(%s)" % (
        F["rr17"], F["rr19"], EARLY), fontsize=12, color=INK, va="top", linespacing=1.3)
    fig.text(0.04, 0.12, "Random checks: %s of 150 and %s of 100 with a clear error\n(AI-assisted, to be reviewed by the author)" % (
        F["chk_k"], F["rev_k"]), fontfamily="IBM Plex Mono", fontsize=8.5, color=MUTED, va="top", linespacing=1.3)
    fig.text(0.04, 0.015, "Dr Tristan Hotham · Independent researcher", fontfamily="IBM Plex Mono", fontsize=10, color=MUTED)
    check_layout(fig, list(fig.texts), "header")
    out = os.path.join(ROOT, "header.png")
    fig.savefig(out, dpi=100, facecolor=PAPER)
    plt.close(fig)
    os.makedirs(os.path.join(ROOT, "release", "blog"), exist_ok=True)
    shutil.copyfile(out, os.path.join(ROOT, "release", "blog", "header.png"))
    print(out)


if __name__ == "__main__":
    main()
