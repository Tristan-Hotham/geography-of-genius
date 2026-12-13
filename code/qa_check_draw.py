"""Random check, step 1 (run once, manually, after the analysis code was frozen): hash the code, then draw 150 people
with Random(20261212) from the sorted Wikidata IDs of everyone retained in the extension (four fields, 1500 to 1949).
Not run by refresh.sh."""
import csv
import glob
import hashlib
import os
import random
from common import HERE, QA, DATA, SEED_AUDIT

files = sorted(f for f in glob.glob(os.path.join(HERE, "*.py")) if not os.path.basename(f).startswith("qa_check"))
h = hashlib.sha256()
for f in files:
    h.update(os.path.basename(f).encode() + b"\0" + open(f, "rb").read())
open(os.path.join(QA, "code_frozen_for_check.sha256"), "w").write(h.hexdigest() + "\n" + "\n".join(
    os.path.basename(f) for f in files) + "\n")
import gzip
rows = [r for r in csv.DictReader(gzip.open(os.path.join(DATA, "people.csv.gz"), "rt", encoding="utf-8")) if r["bcountry"]]
ids = sorted(r["qid"] for r in rows)
pick = set(random.Random(SEED_AUDIT).sample(ids, 150))
keep = ["qid", "name", "birth", "field", "gender", "blon", "blat", "bcountry", "town", "areapt"]
with open(os.path.join(QA, "random_check_sample_seed%d.csv" % SEED_AUDIT), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(keep)
    for r in sorted((r for r in rows if r["qid"] in pick), key=lambda r: r["qid"]):
        w.writerow([r[k] for k in keep])
print(h.hexdigest(), len(pick))
