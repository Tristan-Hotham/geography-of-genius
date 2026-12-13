"""Shared settings for geography-of-genius (second edition): byline, AI statement, paths, URLs, seeds and small helpers."""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
QA = os.path.join(ROOT, "qa")
REL = os.path.join(ROOT, "release")
RAW = os.environ.get("GG_RAW", "/home/claude/newdata/raw_new19/geography-of-genius")
SCRATCH = os.environ.get("GG_SCRATCH", "/home/claude/scratch/geography-of-genius")
# the biography file is read in place (another study downloaded it; its SHA-256 is checked in 01_fetch.py)
LAOUENAN = os.environ.get("GG_LAOUENAN",
                          "/home/claude/newdata/raw_new18/geography-of-death/laouenan/cross-verified-database.csv.gz")
LAOUENAN_SHA = "fe44aa6f97cf9f6c12d040137f92a9f4d0fd1f50e28f7f5d80eeae29b487828d"

SLUG = "geography-of-genius"
TITLE = "The Geography of Genius"
SUBTITLE = "Where recorded scientists, writers, composers and inventors were born, 1500 to 1949"
EDITION = "Second edition"
BYLINE = "Dr Tristan Hotham"
AFFIL = "Independent researcher"
ORCID = "0000-0003-4931-9349"
YEAR = "2026"
AI_STATEMENT = ("I wrote the text, with drafting and editing assistance from ChatGPT (OpenAI) and Claude (Anthropic), "
                "which also helped prepare the analysis code. I reviewed and checked all text and results.")
PAGE_URL = "https://maps.tristanhotham.com/geography-of-genius/"
REPO_URL = "https://github.com/Tristan-Hotham/geography-of-genius"
BLOG_URL = "https://blog.tristanhotham.com/2026/12/12/geography-of-genius/"
DOI_DEFAULT = "https://doi.org/10.5281/zenodo.25134680"
DOI_URL = os.environ.get("DOI") or DOI_DEFAULT
DOI_BARE = DOI_URL.replace("https://doi.org/", "")
Z = 1.959963984540054
SEED_AUDIT = 20261212   # the new random check (the first edition used 73127)
SEED_BOOT = 4049
NBOOT = 2000
PERIODS = list(range(1500, 1950, 50))          # half centuries 1500-1549 ... 1900-1949
FIELDS = ["science", "writer", "composer", "inventor"]
FIELD_LAB = {"science": "Scientists", "writer": "Writers", "composer": "Composers", "inventor": "Inventors", "all": "All four fields"}
SCIENCE = "scientist biologist chemist mathematician physicist astronomer geologist statistician computer_scientist".split()

# Wikipedia editions in non-European languages (PLAN_2, E3), by edition code without 'wiki'
NONEURO = set(("ar arz fa azb ur pnb ps ckb ku hi bn ta te ml mr kn gu pa or sa ne si my th lo km vi id ms jv su min tl ceb "
               "war ilo bcl zh zh_yue zh_min_nan wuu zh_classical gan ja ko he tr az kk uz ky tg tk mn hy ka am sw yo ha ig "
               "zu xh so mg qu ay gn ht af").split())

for d in (DATA, QA):
    os.makedirs(d, exist_ok=True)


def field_of(occ3):
    if occ3 in SCIENCE:
        return "science"
    if occ3 in ("writer", "composer", "inventor"):
        return occ3
    return None


def plab(p):
    return "%d to %d" % (p, p + 49)


def load(name, folder=DATA):
    with open(os.path.join(folder, name)) as f:
        return json.load(f)


def dump(obj, name, folder=DATA, indent=None):
    with open(os.path.join(folder, name), "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent, sort_keys=True, allow_nan=False)


def wilson(k, n, z=Z):
    if n == 0:
        return [0.0, 1.0]
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [(c - h) / d, (c + h) / d]


def sig2(x):
    """Two significant figures, as a string, for intervals and ratios (no exponent)."""
    if x is None or x == 0 or not math.isfinite(x):
        return "0"
    v = float("%.2g" % x)
    d = max(0, 1 - int(math.floor(math.log10(abs(v)))))
    return ("%." + str(d) + "f") % v
