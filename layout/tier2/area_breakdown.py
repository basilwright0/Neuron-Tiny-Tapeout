"""Area breakdown of a Tier-2 cell (devices / routing / empty, per sub-block) from t2gen's placement and the
generated <cell>_paint.tcl. Host python: python3 layout/tier2/area_breakdown.py [cell] [paint.tcl]"""
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t2gen as T  # noqa: E402

cell = sys.argv[1] if len(sys.argv) > 1 else "adex_a1"
paint = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / f"{cell}_paint.tcl"
T.select(cell)
L, insts, obst, moms, lib, devs, ports = T.build()
G = 0.05
nx, ny = int(round(T.W / G)), int(round(T.H / G))
SUB = {"XC": "membrane", "XL": "membrane", "XD": "membrane", "XA": "adaptation", "XE": "exp", "XR": "reset/refrac",
       "XS": "synapse", "XP": "probe mux"}


def px(r):
    return (max(0, int(np.floor(r[0] / G))), max(0, int(np.floor(r[1] / G))),
            min(nx, int(np.ceil(r[2] / G))), min(ny, int(np.ceil(r[3] / G))))


dev = np.zeros((nx, ny), bool)
per = defaultdict(float)
cnt = defaultdict(int)
for lc, name, cx, cy in insts:
    b = lc["bbox"]
    r = (b[0] + cx, b[1] + cy, b[2] + cx, b[3] + cy)
    a, c, e, f = px(r)
    dev[a:e, c:f] = True
    per[SUB[name.split(".")[0]]] += (r[2] - r[0]) * (r[3] - r[1])
    cnt[SUB[name.split(".")[0]]] += 1
for m in T.MOMS:                     # MOM Cfb (membrane): comb extent from the drawn metal (approx. by its nf/lf)
    pass
met = np.zeros((nx, ny), bool)
mom = np.zeros((nx, ny), bool)
for ln in paint.read_text().splitlines():
    m = re.match(r"box values ([\d.]+)um ([\d.]+)um ([\d.]+)um ([\d.]+)um; paint (\w+)", ln)
    if not m:
        continue
    r = tuple(float(v) for v in m.groups()[:4])
    lay = m.group(5)
    if lay in ("metal1", "metal2", "metal3", "via1", "via2"):
        a, c, e, f = px(r)
        met[a:e, c:f] = True
# MOM: the comb box from t2gen's mom spec (fingers on metal1..metal3 inside a box); take its bounding box
for m in T.MOMS:
    x0, y0 = m["x"], m["y"]
    w = m["nf"] * 0.88 + 0.5      # approx; refined below from the obstacle list if available
    mo = [o for o in obst if o[2] in (m["a"], m["b"]) and o[1][0] >= x0 - 0.1 and o[1][1] >= y0 - 0.1
          and o[1][2] <= x0 + 20 and o[1][3] <= y0 + m["lf"] + 3]
    if mo:
        r = (min(o[1][0] for o in mo), min(o[1][1] for o in mo), max(o[1][2] for o in mo), max(o[1][3] for o in mo))
        a, c, e, f = px(r)
        mom[a:e, c:f] = True
        per["membrane (MOM Cfb)"] += (r[2] - r[0]) * (r[3] - r[1])
        cnt["membrane (MOM Cfb)"] += 1
A = G * G
tot = nx * ny * A
devA = (dev | mom).sum() * A
routeA = (met & ~(dev | mom)).sum() * A
print(f"{cell}: {T.W} x {T.H} = {tot:.0f} um^2, {len(insts)} devices")
print(f"  devices (bbox union) {devA:7.0f} um^2 {100*devA/tot:5.1f} %")
print(f"  routing metal outside devices {routeA:7.0f} um^2 {100*routeA/tot:5.1f} %")
print(f"  empty {tot-devA-routeA:7.0f} um^2 {100*(tot-devA-routeA)/tot:5.1f} %")
for k, v in sorted(per.items(), key=lambda kv: -kv[1]):
    print(f"  {k:22s} {cnt[k]:3d} dev {v:7.1f} um^2")
# occupied height profile: highest device / metal row other than ring and spine
rows = np.where((dev | met)[int(9.5 / G):int((T.W - 0.7) / G), :].any(axis=0))[0]
print(f"  device+metal extent x>9.5: y {rows.min()*G:.2f} .. {rows.max()*G:.2f}")
