"""Random check, summary: computed from the row-by-row verdict file (qa/random_check_seed20261212.csv), written to
data/check.json. The verdicts are an AI-assisted reading (Claude) of each sampled record against its Wikidata entry, to be
reviewed by the author before release."""
import csv
import os
from common import QA, SEED_AUDIT, wilson, dump

rows = list(csv.DictReader(open(os.path.join(QA, "random_check_seed%d.csv" % SEED_AUDIT))))
n = len(rows)
err = sum(r["verdict"] == "error" for r in rows)
unv = sum(r["verdict"] == "unverifiable" for r in rows)
lo, hi = wilson(err, n)
alo, ahi = wilson(err + unv, n)
res = {"n": n, "seed": SEED_AUDIT, "errors": err, "rate": err / n, "ci": [lo, hi], "unverifiable": unv,
       "any_issue": err + unv, "any_rate": (err + unv) / n, "any_ci": [alo, ahi],
       "birth_year_errors": sum(r["verdict"] == "error" and r["birth_year"] == "error" for r in rows),
       "field_errors": sum(r["verdict"] == "error" and r["field_check"] == "check" for r in rows),
       "place_errors": sum(r["verdict"] == "error" and r["place"] == "error" for r in rows),
       "period_changed": sum(1 for r in rows if r["verdict"] == "error" and r["birth_year"] == "error" and all(
           (int(y) - 1500) // 50 != (int(r["birth"]) - 1500) // 50 for y in r["wikidata_birth_years"].split())), "edition1": {"n": 150, "errors": 0, "seed": 73127}}
dump(res, "check.json", indent=1)
print(res)
