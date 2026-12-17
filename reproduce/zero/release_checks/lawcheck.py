import json, sys, glob, re
from flint import arb
d = json.load(open(sys.argv[1]))
rows = {}
def walk(o):
    if isinstance(o, dict):
        if 'm' in o and ('cval' in o or 'UP_cval' in o):
            rows[int(o['m'])] = o.get('cval', o.get('UP_cval'))
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(d)
# table-1 m=1..16 from T1 files
for f in glob.glob('T1_m*.json'):
    t = json.load(open(f)); m = int(re.search(r'm(\d+)', f).group(1))
    rows[m] = t['results']['cval']
bad = []; worst = (0, None)
import math
for m in sorted(rows):
    if m < 2: continue
    up = arb(rows[m]).upper()
    law = arb(2) * arb(m).log() / arb(2).log() / m
    r = (up / law)
    if not bool(up < law.lower()): bad.append(m)
    if float(r.mid()) > worst[0]: worst = (float(r.mid()), m)
print("degrees checked", len([m for m in rows if m >= 2]), "min", min(rows), "max", max(rows))
print("violations", bad[:20], len(bad))
print("worst ratio c/law", worst)
