"""Per-net top-level metal from the final GDS top cell (own shapes only, no subcells).
Connectivity M1-V1-M2-V2-M3-V3-M4 via KLayout LayoutToNetlist; nets named by text seeds placed at the centre of
every routes.json wire (layout/top/work/routes.json). Unseeded clusters = fixed geometry from geom.py."""
import sys, json, csv
sys.path.insert(0, '/home/basil/tt-m3/.renderdeps/pkgs')
import klayout.db as db
GDS = '/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds'
R = json.load(open('/home/basil/tt-m3/scaling/layout/top/work/routes.json'))
src = db.Layout(); src.read(GDS); stop = src.top_cell()
LAY = {'metal1': (34, 0), 'via1': (35, 0), 'metal2': (36, 0), 'via2': (38, 0), 'metal3': (42, 0), 'via3': (40, 0), 'metal4': (46, 0)}
ly = db.Layout(); ly.dbu = src.dbu; top = ly.create_cell('TOP')
for n, (l, d) in LAY.items():
    si = src.find_layer(l, d); di = ly.layer(l, d)
    if si is not None:
        top.shapes(di).insert(stop.shapes(si))
LBL = {m: ly.layer(1000 + i, 0) for i, m in enumerate(['metal2', 'metal3', 'metal4'])}
nseed = 0
for net, v in R.items():
    if net.startswith('_'):
        continue
    for lay, r in v['wires']:
        if lay in LBL:
            x, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            top.shapes(LBL[lay]).insert(db.DText(net, db.DTrans(x, y))); nseed += 1
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
L = {n: l2n.make_layer(ly.layer(*LAY[n]), n) for n in LAY}
T = {m: l2n.make_text_layer(LBL[m], 't' + m) for m in LBL}
seq = ['metal1', 'via1', 'metal2', 'via2', 'metal3', 'via3', 'metal4']
for n in seq:
    l2n.connect(L[n])
for a, b in zip(seq, seq[1:]):
    l2n.connect(L[a], L[b])
for m in T:
    l2n.connect(L[m], T[m])
l2n.extract_netlist()
nl = l2n.netlist(); c = nl.circuit_by_name('TOP')
dbu = ly.dbu
rows = []
for net in c.each_net():
    rec = {'net': net.name or '', 'id': net.cluster_id}
    bb = db.Box()
    for n in seq:
        rg = l2n.shapes_of_net(net, L[n], False)
        if n.startswith('via'):
            rec[n] = rg.count()
        else:
            rec[n] = rg.merged().area() * dbu * dbu
            # length: sum over merged polygons of their longest bbox side (rects are wires)
            rec[n + '_len'] = sum(max(p.bbox().width(), p.bbox().height()) for p in rg.merged().each()) * dbu
        bb += rg.bbox()
    rec['bbox'] = '%.2f,%.2f,%.2f,%.2f' % (bb.left * dbu, bb.bottom * dbu, bb.right * dbu, bb.top * dbu) if not bb.empty() else ''
    rows.append(rec)
keys = ['net', 'id', 'bbox'] + [k for n in seq for k in ([n] if n.startswith('via') else [n, n + '_len'])]
with open('top_clusters.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, keys); w.writeheader(); [w.writerow(r) for r in rows]
print('seeds', nseed, 'clusters', len(rows), 'named', sum(1 for r in rows if r['net']))
for r in rows:
    if ',' in r['net']:
        print('MULTI', r['net'][:200])
