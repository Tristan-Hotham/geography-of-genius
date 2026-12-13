"""A hexagon grid of 100 km circumradius (pointy-top, axial coordinates) in the Equal Earth projection (EPSG:8857),
so every hexagon has the same area (about 26,000 km2). Ids are "q_r"."""
import numpy as np
from pyproj import Transformer

R = 100000.0
S3 = np.sqrt(3.0)
_f = Transformer.from_crs(4326, 8857, always_xy=True)
_b = Transformer.from_crs(8857, 4326, always_xy=True)
AREA_KM2 = 1.5 * S3 * (R / 1000) ** 2


def axial(x, y):
    q = (S3 / 3 * x - y / 3) / R
    r = (2 / 3 * y) / R
    xc, zc = q, r
    yc = -xc - zc
    rx, ry, rz = np.round(xc), np.round(yc), np.round(zc)
    dx, dy, dz = np.abs(rx - xc), np.abs(ry - yc), np.abs(rz - zc)
    a = (dx > dy) & (dx > dz)
    b = ~a & (dy > dz)
    rx = np.where(a, -ry - rz, rx)
    ry = np.where(b, -rx - rz, ry)
    rz = np.where(~a & ~b, -rx - ry, rz)
    return rx.astype(int), rz.astype(int)


def hex_of(lon, lat):
    lon, lat = np.asarray(lon, float), np.asarray(lat, float)
    ok = np.isfinite(lon) & np.isfinite(lat)
    out = np.array([""] * len(lon), dtype=object)
    x, y = _f.transform(lon[ok], lat[ok])
    q, r = axial(np.asarray(x), np.asarray(y))
    out[ok] = ["%d_%d" % (a, b) for a, b in zip(q, r)]
    return out


def centre_xy(hid):
    q, r = map(int, hid.split("_"))
    return R * S3 * (q + r / 2), R * 1.5 * r


def centre_ll(hid):
    return _b.transform(*centre_xy(hid))


def polygon_ll(hid, nd=3):
    """Vertices in lon/lat (closed ring), or None for a hexagon that crosses the antimeridian."""
    cx, cy = centre_xy(hid)
    ang = np.radians(np.arange(0, 360, 60) + 30)
    xs, ys = cx + R * np.cos(ang), cy + R * np.sin(ang)
    lo, la = _b.transform(xs, ys)
    lo, la = np.asarray(lo), np.asarray(la)
    if not np.all(np.isfinite(lo)) or lo.max() - lo.min() > 90:
        return None
    ring = [[round(float(a), nd), round(float(b), nd)] for a, b in zip(lo, la)]
    return ring + [ring[0]]
