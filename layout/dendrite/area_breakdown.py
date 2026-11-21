"""Area breakdown of dend_d1 (MIL-133): device bbox per functional block, and devices / taps / metal / empty
from the placement + the top-level paint of dend_d1.mag (0.05 um raster). Host python with numpy:
    python layout/dendrite/area_breakdown.py
"""
import sys, os, collections
from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
os.chdir(Path(__file__).resolve().parent)
import io, contextlib
import dendgen as D
with contextlib.redirect_stdout(io.StringIO()):
    ports, devs, caps = D.flatten.write_lvs(__import__("tempfile").mktemp(suffix=".spice"), D.CELL)
devs = D.split_wide(devs)
lib = {}
for d in devs:
    c = D.devcell(d)
    lib.setdefault(c, D.load_dev(c))
with contextlib.redirect_stdout(io.StringIO()):
    place = D.placement(lib, devs)
def grp(n):
    p = n.split(".")[0]
    m = {"XS": "soma (XS)", "XT0": "soma timer XT0", "XEP": "soma XEP", "XA1": "d1 axial pair XA1",
         "XA2": "d2 axial pair XA2", "XR1": "trim1 XR1", "XR2": "trim2 XR2", "XB": "stim-B steering XB",
         "XP1": "d1 plateau XP1", "XP2": "d2 plateau XP2", "XL1": "d1 leak OTA XL1", "XL2": "d2 leak OTA XL2",
         "XC1": "d1 cap XC1", "XC2": "d2 cap XC2", "XT1": "d2 timer XT1", "XT2": "d1 timer XT2",
         "XY1": "d1 synapse XY1", "XY2": "d2 synapse XY2"}
    if n == "XS.XC.XC": return "soma cap XS.XC"
    return m.get(p, "misc " + p)
A = collections.defaultdict(float); N = collections.Counter(); G = collections.defaultdict(float)
tot = 0; totg = 0
for d in devs:
    lc = lib[D.devcell(d)]
    x0, y0, x1, y1 = lc["bbox"]
    a = (x1 - x0) * (y1 - y0)
    dx = lc["diff"]; ag = (dx[2]-dx[0])*(dx[3]-dx[1])
    g = grp(d["name"]); A[g] += a; N[g] += 1; G[g] += ag; tot += a; totg += ag
print(f"frame {D.W} x {D.H} = {D.W*D.H:.0f} um2; devices {len(devs)} (after finger split)")
print(f"{'block':24s} {'n':>4s} {'bbox um2':>9s} {'diff um2':>9s}")
for g in sorted(A, key=lambda k: -A[k]):
    print(f"{g:24s} {N[g]:4d} {A[g]:9.1f} {G[g]:9.1f}")
print(f"{'TOTAL':24s} {len(devs):4d} {tot:9.1f} {totg:9.1f}  bbox {100*tot/(D.W*D.H):.1f}% of frame")
# per-row extents
for row in D.ROWS:
    names=row[-1]; xs=[]; 
    for n in names:
        lc=lib[D.devcell([d for d in devs if d['name']==n][0])]; cx,cy=place[n]; b=lc['bbox']; xs.append((cx+b[0],cx+b[2],cy+b[1],cy+b[3]))
    print(f"row y={row[0]:6.2f} x {min(a for a,_,_,_ in xs):5.1f}..{max(b for _,b,_,_ in xs):5.1f} h {max(t for *_,t in xs)-min(c for _,_,c,_ in xs):4.1f} {grp(names[0])}")
import numpy as np, re
S = 0.05; nx, ny = int(D.W/S), int(D.H/S)
def mask(): return np.zeros((nx, ny), bool)
def paint(m, r):
    x0,y0,x1,y1 = [int(round(v/S)) for v in r]; m[max(x0,0):x1, max(y0,0):y1] = True
dev = mask(); devg = {}
for d in devs:
    lc = lib[D.devcell(d)]; cx, cy = place[d["name"]]; b = lc["bbox"]
    r = (b[0]+cx, b[1]+cy, b[2]+cx, b[3]+cy); paint(dev, r)
    g = grp(d["name"]); devg.setdefault(g, mask()); paint(devg[g], r)
layers = collections.defaultdict(mask); layer=None
for ln in open("dend_d1.mag"):
    m = re.match(r"<< (\w+) >>", ln)
    if m: layer = m.group(1); continue
    if ln.startswith("use"): layer = None
    if ln.startswith("rect") and layer:
        v = [int(t)/D.U for t in ln.split()[1:5]]; paint(layers[layer], v)
met = layers["metal1"] | layers["metal2"] | layers["metal3"] | layers["via1"] | layers["via2"]
tap = layers["psubdiff"] | layers["nsubdiff"] | layers["psubdiffcont"] | layers["nsubdiffcont"]
print("top-level layers:", sorted(layers))
F = nx*ny
def pct(m): return f"{m.sum()*S*S:7.1f} um2 ({100*m.sum()/F:4.1f}%)"
print("devices (bbox)          ", pct(dev))
print("taps/rails (no device)  ", pct(tap & ~dev))
print("metal outside devices   ", pct(met & ~dev & ~tap))
emp = ~(dev | met | tap)
print("empty (no dev/metal/tap)", pct(emp))
for L_ in ("metal1","metal2","metal3"): print(f"  {L_} coverage", pct(layers[L_]))
# spine strip
xs = int((D.XF)/S); print(f"spine/feed strip x>{D.XF}: area {(D.W-D.XF)*D.H:.0f} um2, empty {100*emp[xs:].mean():.0f}%")
# per region (y bands)
for (ya, yb) in D.REGIONS:
    a, b = int(ya/S), int(yb/S); sub = slice(0, xs)
    print(f"band y {ya:5.1f}-{yb:5.1f} (device field x<{D.XF}): dev {100*dev[sub,a:b].mean():4.1f}%  empty {100*emp[sub,a:b].mean():4.1f}%")
