"""Static maps in the Equal Earth projection (EPSG:8857): land, present-day borders, hexagons shaded by recorded births
per million mean residents of the time (hatched where 1 to 4 births), town markers, and labels in paper boxes on sea."""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection
from common import RAW, DATA
from figlib import PAPER, PAPER2, RULE, SEA, LAND, BORDER, HATCH, RAMP, INK, MUTED, rate_class
import hexgrid

_c = {}
EXT = {"world": (-11.5e6, 15.5e6, -5.4e6, 8.1e6), "europe": (-1.35e6, 3.6e6, 4.15e6, 7.35e6),
       "europe_wide": (-1.9e6, 3.9e6, 3.9e6, 7.45e6)}


def layers():
    if not _c:
        land = gpd.read_file("zip://" + os.path.join(RAW, "ne", "ne_50m_land.zip")).to_crs(8857)
        ctry = gpd.read_file("zip://" + os.path.join(RAW, "ne", "ne_10m_admin_0_countries.zip"))[["geometry"]]
        ctry["geometry"] = ctry.geometry.simplify(0.03)
        _c["land"] = land
        _c["ctry"] = ctry.to_crs(8857)
        _c["hex"] = pd.read_csv(os.path.join(DATA, "hex_counts.csv"), keep_default_na=False)
    return _c


def base(ax, ext="world", borders=True):
    L = layers()
    x0, x1, y0, y1 = EXT[ext] if isinstance(ext, str) else ext
    from matplotlib.patches import Rectangle
    ax._sea = Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=SEA, edgecolor="none", zorder=0)
    ax.add_patch(ax._sea)
    L["land"].plot(ax=ax, color=LAND, linewidth=0)
    if borders:
        L["ctry"].boundary.plot(ax=ax, color=BORDER, linewidth=0.35, zorder=4)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_axis_off()


def hexes(ax, period, field="all", metric="rate", lw=0.0, alpha=1.0):
    L = layers()
    H = L["hex"]
    q = H[(H.period == period)]
    pf, ph = [], []
    for h, c, py in zip(q.hex, q[field], q.person_years):
        if c == 0:
            continue
        cx, cy = hexgrid.centre_xy(h)
        ang = np.radians(np.arange(0, 360, 60) + 30)
        xy = np.c_[cx + hexgrid.R * np.cos(ang), cy + hexgrid.R * np.sin(ang)]
        if c < 5 or py <= 0:
            ph.append(MPoly(xy, closed=True))
            continue
        val = 5e7 * c / py if metric == "rate" else c
        k = rate_class(val) if metric == "rate" else min(6, int(np.log10(max(c, 1)) * 2.2))
        pf.append((MPoly(xy, closed=True), RAMP[k]))
    if ph:
        pc = ax.add_collection(PatchCollection(ph, facecolor="none", edgecolor=HATCH, hatch="////", linewidth=0.0, zorder=2))
        if hasattr(ax, "_sea"):
            pc.set_clip_path(ax._sea)
    if pf:
        pc = ax.add_collection(PatchCollection([p for p, _ in pf], facecolor=[c for _, c in pf], edgecolor=PAPER,
                                               linewidth=lw, alpha=alpha, zorder=3))
        if hasattr(ax, "_sea"):
            pc.set_clip_path(ax._sea)


def proj(lon, lat):
    return hexgrid._f.transform(lon, lat)


def label(ax, text, lon, lat, tx, ty, size=10, dot=True, weight="normal"):
    """Label in a paper box at (tx, ty) (lon, lat, placed on sea), with a short leader to the place."""
    x, y = proj(lon, lat)
    X, Y = proj(tx, ty)
    if dot:
        ax.plot([x], [y], "o", ms=3.2, color=INK, mec=PAPER, mew=0.8, zorder=8)
        ax.plot([x, X], [y, Y], color=INK, lw=0.6, zorder=7)
    ax.text(X, Y, text, fontsize=size, color=INK, ha="center", va="center", zorder=9, fontweight=weight,
            bbox=dict(boxstyle="round,pad=0.22", fc=PAPER2, ec=RULE, lw=0.6))
