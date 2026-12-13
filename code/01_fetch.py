"""Step 01: fetch every input into the raw folder (unless --no-fetch), then check every input against the SHA-256 hashes
pinned in code/inputs/sources.json. The biography file is read in place from where another study downloaded it; it is
checked, never copied or modified. HYDE 3.3 population slices are read by HTTP range requests from a public Zenodo mirror
(the Utrecht host returned a bot challenge) and stored as 0.25-degree sums."""
import hashlib
import json
import os
import subprocess
import sys
import time
from common import RAW, HERE, LAOUENAN, LAOUENAN_SHA

NO_FETCH = os.environ.get("GG_NO_FETCH") == "1"
UA = "geography-of-genius-data-study/2.0 (independent research; curl)"
SRC = json.load(open(os.path.join(HERE, "inputs", "sources.json")))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def curl(url, out, data=None):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["curl", "-fsSL", "--retry", "4", "-A", UA, "-o", out + ".tmp", url]
    if data:
        cmd = ["curl", "-fsSL", "--retry", "4", "-A", UA, "-H", "Accept: text/csv", "-G", url, "--data-urlencode",
               "query@" + data, "-o", out + ".tmp"]
    subprocess.run(cmd, check=True)
    os.replace(out + ".tmp", out)


def hyde(out):
    import h5py
    import numpy as np
    from httpfile import HTTPFile
    f = HTTPFile("https://zenodo.org/api/records/23208896/files/population.nc/content")
    h = h5py.File(f, "r")
    yrs = np.round(h["time"][:] / 365 + 1).astype(int)
    res = {}
    for y in [1500, 1600, 1700, 1750, 1800, 1850, 1900, 1950]:
        a = h["population"][int(np.where(yrs == y)[0][0])].astype(np.float64)
        a[~np.isfinite(a)] = 0
        a[a < 0] = 0
        res["p%d" % y] = a.reshape(720, 3, 1440, 3).sum(axis=(1, 3)).astype(np.float32)
    lat, lon = h["lat"][:], h["lon"][:]
    np.savez_compressed(out, lat0=float(lat[0]), lon0=float(lon[0]), **res)


def main():
    if not NO_FETCH:
        for rel, s in sorted(SRC.items()):
            p = os.path.join(RAW, rel)
            if os.path.exists(p) and sha(p) == s["sha256"]:
                continue
            if s.get("kind") == "sparql":
                curl(s["url"], p, data=os.path.join(HERE, "sparql", s["query"]))
                time.sleep(65)  # query.wikidata.org: about one request a minute
            elif s.get("kind") == "hyde":
                hyde(p)
            elif s.get("kind") == "dataverse":
                curl(s["url"], p)
            else:
                curl(s["url"], p)
    bad = []
    assert sha(LAOUENAN) == LAOUENAN_SHA, "biography file changed: " + LAOUENAN
    for rel, s in sorted(SRC.items()):
        p = os.path.join(RAW, rel)
        if not os.path.exists(p) or sha(p) != s["sha256"]:
            bad.append(rel)
    if bad:
        # live sources (Wikidata, OWID, GeoNames) change; a fresh fetch must be re-pinned on purpose
        print("changed or missing inputs:", bad)
        if NO_FETCH:
            sys.exit(1)
    print("inputs checked", len(SRC) + 1)


if __name__ == "__main__":
    main()
