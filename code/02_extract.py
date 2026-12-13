"""Step 02: stream the cross-verified database of notable people (Laouenan et al. 2022, v2.2; CC BY-NC-SA 4.0) once,
read in place, and keep a small filtered table: everyone with a numeric birth year from 1490 to 1959 and the columns
this study uses. Nothing else is kept. The output stays in the raw folder (it holds person rows)."""
import csv
import gzip
import os
import sys
from common import LAOUENAN, RAW

KEEP = ["wikidata_code", "birth", "death", "gender", "name", "level1_main_occ", "level3_main_occ", "number_wiki_editions",
        "list_wikipedia_editions", "bplo1", "bpla1", "dplo1", "dpla1", "wiki_readers_2015_2018", "ranking_visib_5criteria",
        "approx_birth", "un_region", "area1_of_rattachment", "citizenship_1_b"]
OUT = os.path.join(RAW, "people_1490_1959.csv.gz")


def main():
    pin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs", "extract.sha256")
    if os.environ.get("GG_NO_FETCH") == "1" and os.path.exists(OUT):
        import hashlib
        h = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
        assert h == open(pin).read().strip(), "filtered extract differs from the pinned one"
        print("extract checked")
        return
    csv.field_size_limit(sys.maxsize)
    n = kept = 0
    with gzip.open(LAOUENAN, "rt", encoding="utf-8", errors="replace", newline="") as f, \
            gzip.GzipFile(OUT + ".tmp", "wb", mtime=0) as g:
        import io
        w_io = io.TextIOWrapper(g, encoding="utf-8", newline="")
        r = csv.reader(f)
        h = next(r)
        idx = [h.index(k) for k in KEEP]
        w = csv.writer(w_io, lineterminator="\n")
        w.writerow(KEEP)
        for row in r:
            n += 1
            try:
                b = float(row[1])
            except ValueError:
                continue
            if 1490 <= b < 1960:
                w.writerow([row[i] for i in idx])
                kept += 1
        w_io.flush()
        w_io.detach()
    os.replace(OUT + ".tmp", OUT)
    print("rows", n, "kept", kept)


if __name__ == "__main__":
    main()
