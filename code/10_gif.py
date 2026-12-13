"""Step 10: looping GIF, the hexagon map of Europe changing half century by half century (births per head of the time),
with the centre of recorded births and Europe's ratio to elsewhere for each period. Written to reddit/ and copied to the
GIF folder."""
import io
import os
import shutil
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from PIL import Image
from common import ROOT, PERIODS
from figlib import PAPER, PAPER2, INK, MUTED, RULE, HATCH, RAMP, CLASS_LAB, check_layout
import mapdraw
from facts import R, F, ERRSHORT, sig2

OUT = os.path.join(ROOT, "reddit", "geography-of-genius.gif")
GIFS = "/home/claude/gifs/out/geography-of-genius.gif"


def frame(k):
    p = PERIODS[k]
    fig = plt.figure(figsize=(9, 9.6), dpi=100)
    fig.patch.set_facecolor(PAPER)
    fig.text(0.04, 0.975, "Where the record's notable people were born", fontfamily="Fraunces", fontweight="bold", fontsize=23,
             color=INK, va="top")
    fig.text(0.04, 0.924, "Scientists, writers, composers and inventors per head of the population of their time",
             fontsize=13, style="italic", color=MUTED, va="top")
    ax = fig.add_axes([0.02, 0.235, 0.96, 0.65])
    mapdraw.base(ax, (-1.45e6, 3.5e6, 3.95e6, 7.45e6))
    mapdraw.hexes(ax, p)
    C = R["centres"]["all"]
    xs, ys = zip(*[mapdraw.proj(C[str(q)]["lon"], C[str(q)]["lat"]) for q in PERIODS[:k + 1]])
    ax.plot(xs, ys, "-", color=INK, lw=2, zorder=10)
    ax.plot(xs[-1], ys[-1], "o", color=PAPER, mec=INK, mew=3, ms=13, zorder=11)
    ax.text(0.02, 0.03, "Born %d to %d" % (p, p + 49), transform=ax.transAxes, fontfamily="Fraunces", fontweight="bold",
            fontsize=28, color=INK, va="bottom", bbox=dict(boxstyle="round,pad=0.3", fc=PAPER2, ec=RULE), zorder=30)
    for t, lo, la, tx, ty in [("London", -0.13, 51.5, -11.5, 55.0), ("Paris", 2.35, 48.86, -10.5, 47.0),
                              ("Stockholm", 18.07, 59.33, 1.0, 63.6), ("Vienna", 16.37, 48.21, 18.5, 35.4),
                              ("Rome", 12.5, 41.9, 12.0, 35.6), ("Madrid", -3.7, 40.42, -13.5, 41.5)]:
        mapdraw.label(ax, t, lo, la, tx, ty, size=10)
    e = R["E1"]["periods"][str(p)]
    ax.text(0.98, 0.03, "Europe: about %s× elsewhere\n(95%% interval %s to %s)%s" % (
        sig2(e["rr"]), sig2(e["lo"]), sig2(e["hi"]), "\nelsewhere's population before\n1800 is a rough estimate" if p < 1800 else ""),
            transform=ax.transAxes, fontsize=13, color=INK, va="bottom", ha="right", zorder=30, bbox=dict(boxstyle="round,pad=0.3", fc=PAPER2, ec=RULE))
    hs = [Patch(facecolor=c, edgecolor="none", label=l) for c, l in zip(RAMP, CLASS_LAB)]
    hs.append(Patch(facecolor="none", edgecolor=HATCH, hatch="////", label="1 to 4 births"))
    fig.legend(handles=hs, loc="lower center", ncol=4, fontsize=10.5, frameon=False, bbox_to_anchor=(0.5, 0.1),
               title="Recorded births per million residents of the time, per half century. Ringed dot: centre of recorded births",
               title_fontsize=10.5)
    import textwrap
    ft = ("Laouenan et al. (2022) cross-verified database (CC BY-NC-SA 4.0); HYDE 3.3 and Gapminder via OWID (CC BY 4.0; based "
          "on free material from GAPMINDER.ORG, CC-BY LICENSE). A map of who is written about, not of talent. " + ERRSHORT +
          ". Dr Tristan Hotham, maps.tristanhotham.com/geography-of-genius")
    fig.text(0.04, 0.006, "\n".join(textwrap.wrap(ft, 118)), fontfamily="IBM Plex Mono", fontsize=7.6, color=MUTED,
             va="bottom", linespacing=1.35)
    check_layout(fig, list(fig.texts), "gif frame %d" % k)
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=100, facecolor=PAPER)
    plt.close(fig)
    return Image.open(b).convert("RGB")


def main():
    ims = [frame(k) for k in range(len(PERIODS))]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w, h * len(ims)))
    for i, im in enumerate(ims):
        sheet.paste(im, (0, h * i))
    pal = sheet.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in ims]
    dur = [1300] * (len(q) - 1) + [3200]
    q[0].save(OUT, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=False)
    if os.environ.get("GG_COPY_GIF") == "1":     # copying to the GIF folder is a separate, manual step
        os.makedirs(os.path.dirname(GIFS), exist_ok=True)
        shutil.copyfile(OUT, GIFS)
    print(OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
