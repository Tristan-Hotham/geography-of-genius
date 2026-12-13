"""House figure style: paper ground, ink text, Fraunces / Source Serif 4 / IBM Plex Mono. Field colours validated
with the dataviz validator on the paper surface (all checks pass); rates on one warm sequential ramp."""
import os
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for f in sorted(os.listdir("/root/.fonts")):
    if f.endswith(".ttf"):
        font_manager.fontManager.addfont(os.path.join("/root/.fonts", f))

# pale mint-teal ground (the first edition and earlier collages used cream; the author asked for this instead)
PAPER = "#E6F2F1"
PAPER2 = "#F6FBFA"
INK = "#1D2B2A"
MUTED = "#4C6361"
RULE = "#A7C6C2"
SEA = "#C9DEE6"
LAND = "#F7FAF6"
BORDER = "#B2C3BE"
HATCH = "#8AA19D"
FIELD_COL = {"science": "#1f6fc4", "writer": "#d9541e", "composer": "#8a3fa8", "inventor": "#2e8b57", "all": "#2B2119"}
FIELD_LAB = {"science": "Scientists", "writer": "Writers", "composer": "Composers", "inventor": "Inventors", "all": "All four"}
# recorded births per million mean residents in the half century
RAMP = ["#F7EBC3", "#F0CF86", "#E6AA57", "#D57D36", "#B9502A", "#8C2D22", "#561616"]
BREAKS = [1, 3, 10, 30, 100, 300]
CLASS_LAB = ["under 1", "1 to 3", "3 to 10", "10 to 30", "30 to 100", "100 to 300", "300 or more"]
FONT_SERIF = "Source Serif 4"
plt.rcParams.update({
    "font.family": "DejaVu Serif", "font.size": 12, "text.color": INK, "axes.labelcolor": INK,
    "axes.edgecolor": RULE, "xtick.color": MUTED, "ytick.color": MUTED, "axes.facecolor": PAPER,
    "figure.facecolor": PAPER, "savefig.facecolor": PAPER, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#CFE2DF", "grid.linewidth": 0.8, "axes.axisbelow": True,
})
try:
    font_manager.findfont(FONT_SERIF, fallback_to_default=False)
    plt.rcParams["font.family"] = FONT_SERIF
except Exception:
    pass


def rate_class(r):
    for i, b in enumerate(BREAKS):
        if r < b:
            return i
    return len(BREAKS)


def title(fig, t, sub=None, y=0.975, size=22):
    fig.text(0.04, y, t, fontfamily="Fraunces", fontweight=800, fontsize=size, color=INK, va="top")
    if sub:
        w = int(fig.get_figwidth() * 100 * 0.92 / 8.6)
        fig.text(0.04, y - 0.05 * 7.2 / fig.get_figheight(), "\n".join(textwrap.wrap(sub, w)), fontsize=13, color=MUTED,
                 va="top", style="italic", linespacing=1.3)


def foot(fig, t, width=None, size=9):
    w = width or int(fig.get_figwidth() * 100 * 0.9 / 7.6)
    fig.text(0.04, 0.012, "\n".join(textwrap.wrap(t, w)), fontfamily="IBM Plex Mono", fontsize=size, color=MUTED, va="bottom",
             linespacing=1.4)


def check_layout(fig, texts, name, gap=6):
    """Fail if any of the given text artists overlap each other, any axes or any other text (plus a gap in pixels),
    measured on the rendered figure. Returns the list of overlaps."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    boxes = [(t.get_text()[:30], t.get_window_extent(r).expanded(1, 1)) for t in texts if t.get_text()]
    others = [("axes %d" % i, a.get_window_extent(r)) for i, a in enumerate(fig.axes) if a.get_visible()]
    for t in fig.texts:
        if t not in texts and t.get_text():
            others.append((t.get_text()[:30], t.get_window_extent(r)))
    bad = []
    for i, (n1, b1) in enumerate(boxes):
        bb = b1.padded(gap)
        for n2, b2 in boxes[i + 1:] + others:
            if bb.overlaps(b2):
                bad.append((n1, n2))
    W, H = fig.get_size_inches() * fig.dpi
    for n1, b1 in boxes:
        if b1.x0 < 0 or b1.y0 < 0 or b1.x1 > W or b1.y1 > H:
            bad.append((n1, "outside the image"))
    assert not bad, "%s: text overlaps %r" % (name, bad)
    return bad
