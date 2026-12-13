"""Random check, step 2 (run once): fetch the Wikidata entries of the 150 sampled people, their birthplaces and the
labels of their occupations (wbgetentities, 50 ids a call, one call every 2 seconds). Saved under the raw folder."""
import csv
import json
import os
import time
import requests
from common import QA, RAW, SEED_AUDIT

OUT = os.path.join(RAW, "wikidata", "check")
os.makedirs(OUT, exist_ok=True)
S = requests.Session()
S.headers["User-Agent"] = "geography-of-genius-data-study/2.0 (independent research; python-requests)"


def get(ids, props, name):
    p = os.path.join(OUT, name)
    if os.path.exists(p):
        return json.load(open(p))
    ent = {}
    ids = sorted(set(ids))
    for i in range(0, len(ids), 50):
        for k in range(12):
            r = S.get("https://www.wikidata.org/w/api.php", params={"action": "wbgetentities", "ids": "|".join(ids[i:i + 50]),
                                                                    "props": props, "languages": "en", "format": "json"}, timeout=120)
            try:
                js = r.json() if r.status_code == 200 else None
            except ValueError:
                js = None
            if js is None or "entities" not in js:
                time.sleep(max(30, int(r.headers.get("Retry-After", "30") or 30)))
                continue
            break
        ent.update(js["entities"])
        time.sleep(20)
    json.dump(ent, open(p, "w"), sort_keys=True)
    return ent


def vals(e, prop):
    out = []
    for c in e.get("claims", {}).get(prop, []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if v is not None:
            out.append(v)
    return out


sample = list(csv.DictReader(open(os.path.join(QA, "random_check_sample_seed%d.csv" % SEED_AUDIT))))
people = get([r["qid"] for r in sample], "claims|labels", "people.json")
bp, occ = set(), set()
for e in people.values():
    bp |= {v["id"] for v in vals(e, "P19")}
    occ |= {v["id"] for v in vals(e, "P106")}
places = get(list(bp), "claims|labels", "birthplaces.json")
occs = get(list(occ), "labels", "occupations.json")
print(len(people), len(places), len(occs))
