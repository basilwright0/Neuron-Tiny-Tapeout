# list M2-antenna islands (poly..m2 connectivity) that touch given points; report gates + m2 perimeter
import sys, klayout.db as db
gds = sys.argv[1]; top = sys.argv[2]
ly = db.Layout(); ly.read(gds); tc = ly.cell(top)
dbu = ly.dbu
def L(l, d=0): return db.Region(tc.begin_shapes_rec(ly.layer(l, d)))
poly, comp, cont, m1, v1, m2, v2, m3 = L(30), L(22), L(33), L(34), L(35), L(36), L(38), L(42)
dg = L(55)
gate = (poly & comp) - dg
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, tc, []))
lyr = {}
for n, r in (("gate", gate), ("poly", poly), ("cont", cont), ("m1", m1), ("v1", v1), ("m2", m2)):
    lyr[n] = l2n.make_polygon_layer(n) if False else None
# simpler: union-find by region interaction
import itertools
shapes = []
sd = comp - poly
for name, reg in (("poly", poly), ("sd", sd), ("m1", m1), ("m2", m2)):
    for p in reg.merged().each():
        shapes.append((name, p))
links = {"poly": cont, "m1": v1}
idx = {n: [i for i, (k, _) in enumerate(shapes) if k == n] for n in ("poly", "sd", "m1", "m2")}
par = list(range(len(shapes)))
def f(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
def join(a, b): par[f(a)] = f(b)
for lo, hi, cut in (("poly", "m1", cont), ("sd", "m1", cont), ("m1", "m2", v1)):
    for c in cut.each():
        cr = db.Region(c)
        a = [i for i in idx[lo] if not (db.Region(shapes[i][1]) & cr).is_empty()]
        b = [i for i in idx[hi] if not (db.Region(shapes[i][1]) & cr).is_empty()]
        for x in a + b: join(x, (a + b)[0])
groups = {}
for i in range(len(shapes)): groups.setdefault(f(i), []).append(i)
for g, mem in groups.items():
    m2p = sum(shapes[i][1].perimeter() for i in mem if shapes[i][0] == "m2") * dbu
    if m2p == 0: continue
    gr = db.Region()
    for i in mem:
        if shapes[i][0] == "poly": gr.insert(shapes[i][1])
    ga = gate & gr
    garea = ga.area() * dbu * dbu
    if garea == 0: continue
    darea = sum(shapes[i][1].area() for i in mem if shapes[i][0]=="sd")*dbu*dbu
    ratio = m2p * 0.54 / (garea + 2*darea)
    if ratio > float(sys.argv[3]) if len(sys.argv)>3 else ratio > 300:
        gl = [(round(b.bbox().center().x*dbu,2), round(b.bbox().center().y*dbu,2), round(b.area()*dbu*dbu,3)) for b in ga.each()]
        if "-v" in sys.argv: [print("   ", shapes[i][0], [round(v*dbu,2) for v in (shapes[i][1].bbox().left,shapes[i][1].bbox().bottom,shapes[i][1].bbox().right,shapes[i][1].bbox().top)]) for i in mem if shapes[i][0] in ("m1","m2","sd")]
        print(f"diode {darea:.2f} ratio {ratio:7.1f}  m2perim {m2p:6.1f}  gate {garea:.3f}  gates {gl}")
