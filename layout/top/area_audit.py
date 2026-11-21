"""Top-level area audit (host Python, numpy + scipy). MIL-133 analysis tool, nothing here feeds the build.

Inputs: layout/top/work/area_dump.json (area_dump.py on the assembled GDS: instances + the top cell's own shapes),
layout/top/work/routes.json (router nets), floorplan/floorplan.py (frames, channels, stripes).
Usage: python layout/top/area_audit.py [--m2]
  default: the assembled M1 tile as it is (array 140-314, Latin square)
  --m2   : M2 frames (array 153.39 tall); M1 routing kept, the strip the array gave up gets the M2 array-top
           verticals (en_c, vdd, vss drops to the y 315 buses) as a projection
Prints category areas, per-channel use and track demand, the empty-piece histogram and the largest free rectangles.
"""
import sys, json
from pathlib import Path
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "floorplan"))
import floorplan as fp

M2 = "--m2" in sys.argv
RES = 0.1                                         # raster (um)
DIL = 0.30                                        # routing footprint: wire + min spacing (0.28) margin
NX, NY = int(round(fp.TILE_W / RES)), int(round(fp.TILE_H / RES))
D = json.loads((ROOT / "layout/top/work/area_dump.json").read_text())
RT = json.loads((ROOT / "layout/top/work/routes.json").read_text())
TILE = fp.TILE_W * fp.TILE_H


def ix(x):
    return int(np.clip(round(x / RES), 0, NX))


def iy(y):
    return int(np.clip(round(y / RES), 0, NY))


def paint(m, b, d=0.0):
    m[iy(b[1] - d):iy(b[3] + d), ix(b[0] - d):ix(b[2] + d)] = True


def mask(boxes, d=0.0):
    m = np.zeros((NY, NX), bool)
    for b in boxes:
        paint(m, b, d)
    return m


A = lambda m: float(m.sum()) * RES * RES
pct = lambda a: 100.0 * a / TILE

# ---------------------------------------------------------------- frames
frames = {n: list(rs) for n, rs in fp.frames().items()}
ARR = "NA neuron array 4x4"
if not M2:
    frames[ARR] = [(8.0, 140.0, 120.0, 314.0)]
FR = {n: mask(rs) for n, rs in frames.items()}
F = np.zeros((NY, NX), bool)
for m in FR.values():
    F |= m
SC = mask([i[1:] for i in D["inst"] if i[0].startswith("gf180mcu_fd_sc")])

own = D["own"]
if M2:   # M1 array-internal geom (row bands, drops, ring strip) moves with the array: drop it
    inside = lambda q: q[0] >= 7.9 and q[2] <= 130.0 and q[1] >= 139.9 and q[3] <= 314.8
    own = {k: [q for q in v if not inside(q)] for k, v in own.items()}
m23 =own["metal2"] + own["metal3"] + own["via2"]
if M2:   # projected array-top verticals between the M2 array top and the y 315.1-317.0 buses
    ay1 = fp.BLOCKS[ARR][3]
    for c in range(4):
        sx = 8.0 + 28.0 * c
        for xo in (5.0, 12.0, 19.85, 25.55):       # 2 VSS drops, vdd column stub, en_c
            m23.append((sx + xo - 0.14, ay1, sx + xo + 0.14, 317.0))
R23 = mask(m23, DIL) & ~F & ~SC
STR = mask([(x, fp.STRIPE_Y[0], x + w, fp.STRIPE_Y[1]) for _, x, w in fp.STRIPES], DIL) & ~F & ~SC & ~R23
R4 = mask(own["metal4"], DIL) & ~F & ~SC & ~R23 & ~STR
EMPTY = ~(F | SC | R23 | STR | R4)
FREE123 = ~(F | SC | R23)                           # usable by an M1-M3 block (Metal4 may cross analog blocks)

print(f"=== {'M2 frames (projection)' if M2 else 'M1 assembled tile'}: tile {TILE:,.0f} um^2, raster {RES} um, "
      f"routing footprint = shapes + {DIL} um")
print("-- categories (exclusive)")
rows = [(n, A(FR[n] & ~np.logical_or.reduce([FR[k] for k in FR if k < n] or [np.zeros_like(F)]))) for n in FR]
tot = 0
for n, a in rows:
    tot += a
    print(f"  frame {n:28s} {a:9,.0f}  {pct(a):5.1f} %")
print(f"  {'frames total':34s} {tot:9,.0f}  {pct(tot):5.1f} %")
for lab, m in (("std cells (tie + glue rows)", SC), ("M2/M3 routing footprint", R23),
               ("Metal4 power stripes (outside frames)", STR), ("other Metal4 (ua[0], hops, jumpers)", R4),
               ("empty (no metal of the top level)", EMPTY)):
    print(f"  {lab:40s} {A(m):9,.0f}  {pct(A(m)):5.1f} %")
print(f"  {'non-frame total':40s} {TILE - tot:9,.0f}  {pct(TILE - tot):5.1f} %")
print(f"  {'free for an M1-M3 block (Metal4 may cross)':40s} {A(FREE123 & ~F):9,.0f}  {pct(A(FREE123)):5.1f} %")

# ---------------------------------------------------------------- channels
print("-- channels: area, routed footprint, nets (router), peak cut demand vs capacity per layer (0.56 pitch)")


def wires_in(net, b):
    return [w for w in RT[net]["wires"] if fp.overlap(w[1], b, -1e-6)]


def cut_demand(boxes, b, horiz):
    """Peak number of separate shapes crossed by a cut across the channel (cut every 0.5 um along it)."""
    lo, hi = (b[0], b[2]) if horiz else (b[1], b[3])
    best, samp = 0, []
    for t in np.arange(lo + 0.25, hi, 0.5):
        iv = sorted((q[1], q[3]) if horiz else (q[0], q[2]) for q in boxes
                    if ((q[0] <= t <= q[2]) if horiz else (q[1] <= t <= q[3]))
                    and fp.overlap(q, b, -1e-6))
        n, end = 0, -1e9
        for a, z in iv:
            if a > end + 0.05:
                n += 1
            end = max(end, z)
        best = max(best, n); samp.append(n)
    return best, (float(np.median(samp)) if samp else 0)


chans = dict(fp.CHANNELS)
for cn, b in chans.items():
    cm = mask([b])
    a = A(cm)
    used = A(cm & R23)
    horiz = (b[2] - b[0]) >= (b[3] - b[1])
    span = (b[3] - b[1]) if horiz else (b[2] - b[0])
    cap = int(span / 0.56)
    nets = {n for n in RT if not n.startswith("_") and wires_in(n, b)}
    dm2 = cut_demand(own["metal2"], b, horiz)
    dm3 = cut_demand(own["metal3"], b, horiz)
    print(f"  {cn[:44]:44s} {b[2]-b[0]:6.1f} x {b[3]-b[1]:5.1f} = {a:7,.0f}  routed {100*used/a:4.0f} %  "
          f"nets {len(nets):3d}  cut M2 {dm2[0]:3d} (med {dm2[1]:4.0f}) M3 {dm3[0]:3d} (med {dm3[1]:4.0f})  "
          f"cap/layer {cap}")
ch_all = mask(list(chans.values()))
print(f"  channels total {A(ch_all):,.0f} ({pct(A(ch_all)):.1f} %), routed footprint inside {A(ch_all & R23):,.0f}; "
      f"routing footprint outside declared channels {A(R23 & ~ch_all):,.0f}")

# ---------------------------------------------------------------- empty pieces
lab, n = ndimage.label(EMPTY)
sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1)) * RES * RES
bins = [0, 1, 10, 50, 200, 1000, 5000, 1e9]
h, _ = np.histogram(sizes, bins)
print("-- empty pieces (4-connected, no top-level metal at all): histogram")
for (lo, hi), k in zip(zip(bins, bins[1:]), h):
    s = sizes[(sizes >= lo) & (sizes < hi)].sum()
    print(f"  {lo:>6g} - {hi:<6g} um^2: {k:4d} pieces, {s:8,.0f} um^2")


def largest_rects(free, k=12, step=0.2, minside=0.0):
    st_ = int(round(step / RES)); step = st_ * RES
    f = free[::st_, ::st_].copy()
    out = []
    for _ in range(k):
        H = np.zeros(f.shape[1], int)
        best = (0, None)
        for r in range(f.shape[0]):
            H = np.where(f[r], H + 1, 0)
            st = []
            for c in range(len(H) + 1):
                hc = H[c] if c < len(H) else 0
                s = c
                while st and st[-1][1] >= hc:
                    s, hh = st.pop()
                    w = c - s
                    if min(w, hh) * step >= minside and w * hh > best[0]:
                        best = (w * hh, (s, r - hh + 1, c, r + 1))
                st.append((s, hc))
        if not best[1]:
            break
        c0, r0, c1, r1 = best[1]
        f[r0:r1, c0:c1] = False
        out.append((c0 * step, r0 * step, c1 * step, r1 * step))
    return out


for title, fm, ms in (("no top-level metal", EMPTY, 3.0), ("M1-M3 block (Metal4 over it allowed)", FREE123, 3.0)):
    print(f"-- largest disjoint free rectangles, {title}, min side {ms} um")
    for r in largest_rects(fm, 10, minside=ms):
        print(f"  x {r[0]:6.2f}-{r[2]:6.2f}  y {r[1]:6.2f}-{r[3]:6.2f}  {r[2]-r[0]:6.2f} x {r[3]-r[1]:6.2f} "
              f"= {(r[2]-r[0])*(r[3]-r[1]):7,.0f} um^2")

if "--png" in sys.argv:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    img = np.zeros((NY, NX, 3))
    img[F] = (0.85, 0.85, 0.85); img[SC] = (0.5, 0.5, 0.9); img[R23] = (0.95, 0.6, 0.2)
    img[STR] = (0.4, 0.4, 0.4); img[R4] = (0.6, 0.3, 0.8); img[EMPTY] = (1, 1, 1)
    plt.figure(figsize=(14, 13)); plt.imshow(img[::-1], extent=(0, fp.TILE_W, 0, fp.TILE_H))
    plt.title("frames grey, M2/M3 routing orange, stripes dark, other M4 purple, empty white")
    out = ROOT / "layout/top/work" / f"area_audit{'_m2' if M2 else ''}.png"
    plt.savefig(out, dpi=110); print("wrote", out)
