"""Scratch measurements (MIL b1r): variant free rects, routing density, macro pin spans, chip breakdown.
Usage: python work_b1r/b1r_measure.py work_b1r/area_dump.json
"""
import sys, json, re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "floorplan"))
import floorplan as fp

D = json.loads(Path(sys.argv[1]).read_text())
RES = 0.2
NX, NY = int(round(fp.TILE_W / RES)), int(round(fp.TILE_H / RES))


def mk():
    return np.zeros((NY, NX), bool)


def paint(occ, b, d=0.0):
    x0, y0 = max(0, int(np.floor((b[0] - d) / RES))), max(0, int(np.floor((b[1] - d) / RES)))
    x1, y1 = min(NX, int(np.ceil((b[2] + d) / RES))), min(NY, int(np.ceil((b[3] + d) / RES)))
    occ[y0:y1, x0:x1] = True


STD = "gf180mcu_fd_sc"
blk, std = mk(), mk()
for r in fp.b1_rects():
    paint(blk, r)
for cell, *bb in D["inst"]:
    if cell == "bias_b1":
        continue
    if "r1_ua1" in cell:
        paint(blk, (262, 14, 302, 54)); paint(blk, fp.STRAP_UA1); continue
    paint(std if cell.startswith(STD) else blk, bb)
rt = mk()
for lay in ("metal1", "metal2", "metal3", "via1", "via2", "via3"):
    for b in D["own"].get(lay, []):
        paint(rt, b, 0.3)


def max_rect(free):
    h = np.zeros(NX, int); best = (0, 0, 0, 0, 0)
    for j in range(NY):
        h = np.where(free[j], h + 1, 0)
        st = []
        for i in range(NX + 1):
            cur = h[i] if i < NX else 0
            s = i
            while st and st[-1][1] >= cur:
                s, hh = st.pop()
                a = hh * (i - s)
                if a > best[0]:
                    best = (a, s, j - hh + 1, i, j + 1)
            st.append((s, cur))
    return best


def fits(w, h):
    return ",".join(n for n, H in (("29.42", 29.42), ("34.29", 34.29), ("45.74", 45.74)) if w >= 28 and h >= H) or "-"


print("== 2. free rects, obstacles = block frames + std cells only (no M1-M3/via, no M4) ==")
occ = blk | std
occ[:, :1] = occ[:, -1:] = True; occ[:1, :] = occ[-1:, :] = True
free = ~occ
print(f"free: {free.sum() * RES * RES:,.0f} um^2")
for k in range(10):
    a, x0, y0, x1, y1 = max_rect(free)
    w, h = (x1 - x0) * RES, (y1 - y0) * RES
    print(f"  #{k + 1}: x {x0 * RES:6.1f}-{x1 * RES:6.1f}  y {y0 * RES:6.1f}-{y1 * RES:6.1f}  {w:5.1f} x {h:5.1f}"
          f" = {a * RES * RES:7,.0f} um^2  fits28x: {fits(w, h)}")
    free[y0:y1, x0:x1] = False

# ---------------------------------------------------------------- 3/4 density (fine raster, no dilation)
FR = 0.02


def cover(lay, X0, Y0, X1, Y1):
    nx, ny = int(round((X1 - X0) / FR)), int(round((Y1 - Y0) / FR))
    g = np.zeros((ny, nx), bool)
    for b in D["own"].get(lay, []):
        x0, y0 = max(0, int(round((b[0] - X0) / FR))), max(0, int(round((b[1] - Y0) / FR)))
        x1, y1 = min(nx, int(round((b[2] - X0) / FR))), min(ny, int(round((b[3] - Y0) / FR)))
        if x1 > x0 and y1 > y0:
            g[y0:y1, x0:x1] = True
    return g


print("\n== 3. density x 120.5-170, y 140-317 (2 um bins; ycov = fraction of 177 um height with any shape in bin;"
      " area = area fraction) ==")
X0, Y0, X1, Y1 = 120.5, 140.0, 170.5, 317.0
g2, g3 = cover("metal2", X0, Y0, X1, Y1), cover("metal3", X0, Y0, X1, Y1)
bw = int(round(2 / FR))
print("  xbin         M2 ycov  M2 area   M3 ycov  M3 area")
for i in range(0, g2.shape[1], bw):
    s2, s3 = g2[:, i:i + bw], g3[:, i:i + bw]
    x = X0 + i * FR
    print(f"  {x:6.1f}-{min(x + 2, X1):5.1f}  {s2.any(1).mean():6.2f}  {s2.mean():7.2f}   {s3.any(1).mean():6.2f}  {s3.mean():7.2f}")
for nm, (a, b, c, d) in (("CH_NAE 120.5-128.5 x 140-213", (120.5, 140, 128.5, 213)),
                          ("AdEx 129-167 x 140-213", (129, 140, 167, 213)),
                          ("gap AdEx-macro 167-170 x 140-213", (167, 140, 170, 213)),
                          ("CH_ROW 120.5-169.5 x 213.5-317", (120.5, 213.5, 169.5, 317))):
    for lay in ("metal2", "metal3"):
        g = cover(lay, a, b, c, d)
        print(f"  {nm:34s} {lay}: area {g.mean():.2f}, cols(x) used {g.any(0).mean():.2f}, rows(y) used {g.any(1).mean():.2f}")


def tracks(nm, box):
    a, b, c, d = box
    print(f"\n== 4. {nm} {box}: avail horizontal tracks @0.56 = {int((d - b) / 0.56)} ==")
    for lay in ("metal2", "metal3"):
        g = cover(lay, a, b, c, d)
        # horizontal shapes: wider than tall, length >= 2 um, clipped to the box
        hs = [s for s in D["own"].get(lay, []) if s[2] - s[0] > s[3] - s[1] and s[2] - s[0] >= 2.0
              and s[0] < c and s[2] > a and s[1] < d and s[3] > b]
        ys = sorted(set(round((s[1] + s[3]) / 2, 2) for s in hs))
        # distinct tracks: centres merged within 0.28
        trk = []
        for y in ys:
            if not trk or y - trk[-1] > 0.28:
                trk.append(y)
        run = sum(min(s[2], c) - max(s[0], a) for s in hs)
        vs = [s for s in D["own"].get(lay, []) if s[3] - s[1] > s[2] - s[0] and s[0] < c and s[2] > a and s[1] < d and s[3] > b]
        print(f"  {lay}: area cov {g.mean():.2f}; y-rows with any shape {g.any(1).mean():.2f}; horizontal shapes {len(hs)},"
              f" distinct h-track y {len(trk)}, h-wire length {run:,.0f} um ({run / (c - a):.1f} full-width equiv);"
              f" vertical shapes {len(vs)}")
        # free horizontal tracks spanning the full channel width
        nfull = sum(1 for j in range(int((d - b) / 0.56)) if not g[int(((b + 0.28 + j * 0.56) - b) / FR) - 7:
                                                                       int(((b + 0.28 + j * 0.56) - b) / FR) + 8, :].any())
        print(f"     tracks (0.56 grid from y0) fully empty across width (+-0.15um): {nfull}")


tracks("CH_MID", fp.CHANNELS["CH_MID B1 codes <-> macro S edge"])
tracks("CH_BIAS", fp.CHANNELS["CH_BIAS B1 -> array columns, D1 lines"])

# ---------------------------------------------------------------- macro pins
print("\n== 3b. neuron_ctrl LEF pins (tile coords, macro at 170,151) ==")
lef = (ROOT / "macros/neuron_ctrl/neuron_ctrl.lef").read_text().split("\n  OBS")[0]
pins = {}
for m in re.finditer(r"PIN (\S+)(.*?)END \1", lef, re.S):
    for r in re.finditer(r"LAYER (\S+).*?RECT ([\d.\-]+) ([\d.\-]+) ([\d.\-]+) ([\d.\-]+)", m.group(2), re.S):
        pins.setdefault(m.group(1), []).append((r.group(1), *map(float, r.groups()[1:])))
S = 166.0
west = {p: v for p, v in pins.items() if any(r[1] <= 0.5 for r in v) and p not in ("VDD", "VSS")}
south = {p: v for p, v in pins.items() if any(r[2] <= 0.5 for r in v) and p not in ("VDD", "VSS")}
for nm, ps, k in (("west", west, 2), ("south", south, 1)):
    cs = sorted(((r[k] + r[k + 2]) / 2, r[0]) for v in ps.values() for r in v
                if (r[1] <= 0.5 if nm == "west" else r[2] <= 0.5))
    off = fp.MACRO_Y if nm == "west" else fp.MACRO_X
    lays = sorted(set(c[1] for c in cs))
    pitch = np.diff([c[0] for c in cs])
    print(f"  {nm}: {len(ps)} pins ({lays}), centre span local {cs[0][0]:.2f}-{cs[-1][0]:.2f}"
          f" = tile {'y' if nm == 'west' else 'x'} {cs[0][0] + off:.2f}-{cs[-1][0] + off:.2f};"
          f" min/median pitch {pitch.min():.2f}/{np.median(pitch):.2f}")
print(f"  total pins {len(pins)}")

# ---------------------------------------------------------------- 5 breakdown
print("\n== 5. full-chip breakdown (tile 346.64 x 325.36) ==")
T = fp.TILE_W * fp.TILE_H
A = lambda m: m.sum() * RES * RES
claimed = mk()
for n, rs in fp.frames().items():
    a = sum(fp.area(r) for r in rs)
    print(f"  {n:24s} frame {a:9,.0f} um^2  {100 * a / T:5.2f}%")
print(f"  {'sum of frames (fp)':24s} {sum(fp.area(r) for rs in fp.frames().values() for r in rs):9,.0f}")
print(f"  block frames as painted (union, GDS inst bboxes, B1 notched): {A(blk):9,.0f}  {100 * A(blk) / T:5.2f}%")
s2 = std & ~blk
print(f"  std cells (union):                                         {A(s2):9,.0f}  {100 * A(s2) / T:5.2f}%")
ch = mk()
for n, b in fp.CHANNELS.items():
    m = mk(); paint(m, b)
    print(f"  channel {n:44s} {fp.area(b):7,.0f}  {100 * fp.area(b) / T:5.2f}%")
    ch |= m
chn = ch & ~blk & ~std
print(f"  channels (union, minus blocks/std):                        {A(chn):9,.0f}  {100 * A(chn) / T:5.2f}%")
res = mk()
for n, b in fp.RESERVED.items():
    paint(res, b)
rtx = rt & ~blk & ~std & ~ch
print(f"  routing (M1-M3/via +0.3) outside blocks/std/channels:      {A(rtx):9,.0f}  {100 * A(rtx) / T:5.2f}%")
fr = ~(blk | std | rt)
fr[:, :1] = fr[:, -1:] = False; fr[:1, :] = fr[-1:, :] = False
print(f"  free (M1-M3 empty, 0.3 off routing):                       {A(fr):9,.0f}  {100 * A(fr) / T:5.2f}%")
print(f"     of which in RESERVED {A(fr & res):,.0f}, in channels {A(fr & ch):,.0f}, elsewhere {A(fr & ~res & ~ch):,.0f}")
other = ~(blk | std | ch | rt) & ~fr
print(f"  remainder (tile 1-cell edge): {A(other):,.0f}")
for lay in ("metal2", "metal3"):
    g = mk()
    for b in D["own"].get(lay, []):
        paint(g, b)
    print(f"  top-level {lay} drawn area (no dilation, 0.2 raster): {A(g):,.0f} um^2")

print("\n== 4b. per-track Metal3 x-occupancy (0.56 grid from channel y0, +-0.14 um band) ==")
for nm, key in (("CH_MID", "CH_MID B1 codes <-> macro S edge"), ("CH_BIAS", "CH_BIAS B1 -> array columns, D1 lines")):
    a, b, c, d = fp.CHANNELS[key]
    g = cover("metal3", a, b, c, d)
    n = int((d - b) / 0.56)
    occ_f = []
    for j in range(n):
        yc = int(round((0.28 + j * 0.56) / FR))
        occ_f.append(g[max(0, yc - 7):yc + 7, :].any(0).mean())
    occ_f = np.array(occ_f)
    print(f"  {nm}: {n} tracks; occupancy >50%: {(occ_f > .5).sum()}, 10-50%: {((occ_f > .1) & (occ_f <= .5)).sum()},"
          f" <=10%: {(occ_f <= .1).sum()}, empty: {(occ_f == 0).sum()}; mean {occ_f.mean():.2f}")
    print("   ", " ".join(f"{v:.2f}" for v in occ_f))
