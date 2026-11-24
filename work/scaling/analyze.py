"""Bias-wiring area study on the final GDS (read-only). Run: nice python3 analyze.py
Outputs (this dir): instances.csv, nets_top.csv, channels.csv, slot_bands.csv, b1.csv, cell_pins.csv, results.json"""
import sys, json, csv, collections, math
sys.path.insert(0, '/home/basil/tt-m3/.renderdeps/pkgs')
sys.path.insert(0, '/home/basil/tt-m3/scaling/layout/top')
import klayout.db as db
import config as C
fp = C.fp
GDS = '/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds'
ROUTES = json.load(open('/home/basil/tt-m3/scaling/layout/top/work/routes.json'))
OUT = {}
src = db.Layout(); src.read(GDS); stop = src.top_cell(); dbu = src.dbu
A = lambda r: r.area() * dbu * dbu
DB = lambda b: (round(b.left * dbu, 3), round(b.bottom * dbu, 3), round(b.right * dbu, 3), round(b.top * dbu, 3))

# ------------------------------------------------------------------ net classes
NETS = C.nets()
BIAS = ['vbp_syn', 'el', 'vbn_leak', 'vsrc', 'vbp_st', 'vbn_prb', 'vbn_ref', 'vreset', 'vbn_ax', 'vbp_w',
        'aux0', 'aux2', 'aux3', 'vth_ref', 'vreset_src', 'ib_r1']
B1CODE = [n for n in NETS if n[:2] in ('i0', 'i1', 'i2', 'i3', 'i4', 'r0', 'r1', 'r2') and '_b' in n] + \
         [f'v0_c{j}' for j in range(6)] + ['ua0_s0', 'ua0_s1', 'ua0_stim', 'ua0_int', 'bias_en', 'ib_x2']
TRIM = sorted([n for n in NETS if n.startswith('cfg_out[') and int(n[8:-1]) >= 7], key=lambda s: int(s[8:-1]))
def cls(n):
    if n in BIAS: return 'bias'
    if n in B1CODE: return 'b1code'
    if n in TRIM: return 'trimcode'
    if n in ('VDPWR', 'VGND'): return 'power'
    if n in ('abus', 'ua[0]', 'ua[1]'): return 'analog_sig'
    if not n or n.startswith('_unnamed'): return 'unnamed'
    return 'digital'
NOTE = {'vsrc': 'from R1 (feed-through), not B1', 'vreset': 'from R1 (vreset_src buffered)', 'aux0': 'tau-trim cell TE0 out (P2 leak tail), ref vbn_leak',
        'aux2': 'tau-trim cell TE2 out (P3 leak tail)', 'aux3': 'B1 vth_cmp -> CMP column aux', 'vth_ref': 'B1->R1 abutting pins',
        'vreset_src': 'B1->R1 abutting pins', 'ib_r1': 'B1->R1 abutting pins'}

# ------------------------------------------------------------------ 1. instances
inst_name = {}
I = C.instances()
for k, (cell, x, y) in I.items():
    inst_name[(cell, round(x, 2), round(y, 2))] = k
rc_of = {f's{r}{c}': n for (r, c), n in fp.slot_map().items()}
ROLE = {'ctrl': 'C1 control macro (neuron_ctrl)', 'b1': 'B1 bias generator', 'r1': 'R1 readout corner', 'd1': 'D1 dendrite neuron',
        'ax': 'ADEX neuron (A1)', 'tau0': 'tau trim TE0 (col 0, P2)', 'tau2': 'tau trim TE2 (col 2, P3)'}
inst_rows = []
for inst in stop.each_inst():
    t = inst.dcplx_trans.disp
    key = (inst.cell.name, round(t.x, 2), round(t.y, 2))
    nm = inst_name.get(key)
    if nm is None:   # tolerance match
        for (c, x, y), k in inst_name.items():
            if c == inst.cell.name and abs(x - t.x) < 0.1 and abs(y - t.y) < 0.1: nm = k
    b = inst.dbbox()
    role = ROLE.get(nm, '')
    if nm and nm in rc_of: role = f'neuron {rc_of[nm]}'
    if not nm: nm = 'stdcell'; role = 'std cell (tie/glue)'
    inst_rows.append(dict(inst=nm, cell=inst.cell.name, role=role, x0=round(b.left, 3), y0=round(b.bottom, 3),
                          x1=round(b.right, 3), y1=round(b.top, 3), area=round(b.width() * b.height(), 1)))
inst_rows.sort(key=lambda r: (r['role'].startswith('std'), r['inst']))
with open('instances.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(inst_rows[0])); w.writeheader(); w.writerows(inst_rows)

# ------------------------------------------------------------------ 2. per-net top-level metal (GDS top-cell own shapes, L2N)
LAY = {'metal1': (34, 0), 'via1': (35, 0), 'metal2': (36, 0), 'via2': (38, 0), 'metal3': (42, 0), 'via3': (40, 0), 'metal4': (46, 0)}
seq = list(LAY)
ly = db.Layout(); ly.dbu = dbu; top = ly.create_cell('TOP')
for n, (l, d) in LAY.items():
    si = src.find_layer(l, d)
    if si is not None: top.shapes(ly.layer(l, d)).insert(stop.shapes(si))
LBL = {m: ly.layer(1000 + i, 0) for i, m in enumerate(['metal2', 'metal3', 'metal4'])}
for net, v in ROUTES.items():
    if net.startswith('_'): continue
    for lay, r in v['wires']:
        if lay in LBL: top.shapes(LBL[lay]).insert(db.DText(net, db.DTrans((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)))
top.shapes(LBL['metal4']).insert(db.DText('ua[0]', db.DTrans(327.32, 0.5)))      # B1 ua0 pad strap (geom fixed)
l2n = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, top, []))
L = {n: l2n.make_layer(ly.layer(*LAY[n]), n) for n in LAY}
T = {m: l2n.make_text_layer(LBL[m], 't' + m) for m in LBL}
for n in seq: l2n.connect(L[n])
for a, b in zip(seq, seq[1:]): l2n.connect(L[a], L[b])
for m in T: l2n.connect(L[m], T[m])
l2n.extract_netlist()
circ = l2n.netlist().circuit_by_name('TOP')
geo = collections.defaultdict(lambda: collections.defaultdict(db.Region))   # net -> layer -> Region
for net in circ.each_net():
    nm = net.name or f'_unnamed{net.cluster_id}'
    for n in seq: geo[nm][n] += l2n.shapes_of_net(net, L[n], False)
for nm in geo:
    for n in seq: geo[nm][n].merge() if not n.startswith('via') else None
# routes.json centreline length and widths
def rlen(net):
    d = collections.Counter(); ws = set()
    for lay, r in ROUTES.get(net, {'wires': []})['wires']:
        w, h = r[2] - r[0], r[3] - r[1]
        d[lay] += max(w, h); ws.add(round(min(w, h), 3))
    return d, ws
blocks_of = {n: sorted({i for i, _ in v if i != 'TT'}) for n, v in NETS.items()}
SRC = {'vsrc': 'r1', 'vreset': 'r1', 'aux0': 'tau0', 'aux2': 'tau2'}
def logical_sinks(n):
    s = SRC.get(n, 'b1' if n in BIAS or n in B1CODE else 'ctrl')
    return [i for i in blocks_of.get(n, []) if i != s]
net_rows = []
for nm in sorted(geo, key=lambda n: (cls(n), n)):
    g = geo[nm]
    rec = dict(net=nm, cls=cls(nm))
    tot = 0
    for n in seq:
        if n.startswith('via'): rec[n] = g[n].count()
        else:
            a = A(g[n]); rec[n + '_um2'] = round(a, 2); tot += a
    rec['metal_um2'] = round(tot, 2)
    d, ws = rlen(nm)
    rec['route_len_um'] = round(sum(d.values()), 1)
    rec['route_len_by_layer'] = ' '.join(f'{k}:{v:.1f}' for k, v in sorted(d.items()))
    rec['len_est_um(area/0.28)'] = round(tot / 0.28, 1)
    rec['wire_widths'] = ' '.join(str(x) for x in sorted(ws))
    rec['blocks_on_net'] = ' '.join(blocks_of.get(nm, []))
    ls = logical_sinks(nm)
    rec['n_logical_sinks'] = len(ls)
    rec['note'] = NOTE.get(nm, '')
    net_rows.append(rec)
with open('nets_top.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(net_rows[0])); w.writeheader(); w.writerows(net_rows)
cls_tot = collections.defaultdict(lambda: collections.Counter())
for r in net_rows:
    for k in ('metal1_um2', 'metal2_um2', 'metal3_um2', 'metal4_um2', 'metal_um2', 'via1', 'via2', 'via3', 'route_len_um'):
        cls_tot[r['cls']][k] += r[k]
    cls_tot[r['cls']]['nets'] += 1
OUT['class_totals'] = {k: dict(v) for k, v in cls_tot.items()}
# top-cell own metal totals (sanity: should equal sum over clusters)
OUT['topcell_metal'] = {n: round(A(db.Region(top.shapes(ly.layer(*LAY[n]))).merged()), 1) for n in seq if not n.startswith('via')}

# ------------------------------------------------------------------ 3. channels
PITCH = 0.56
ch_rows = []
allgeo = {nm: g for nm, g in geo.items()}
def region_box(b): return db.Region(db.DBox(*b).to_itype(dbu))
regions = dict(fp.CHANNELS)
regions['OUTSIDE channels (over/between blocks)'] = None
chunion = db.Region()
for b in fp.CHANNELS.values(): chunion += region_box(b)
chunion.merge()
for chn, b in regions.items():
    box = region_box(b) if b else None
    per = collections.defaultdict(lambda: collections.Counter())
    nets_in = collections.defaultdict(set)
    for nm, g in allgeo.items():
        c = cls(nm)
        for lay in ('metal2', 'metal3', 'metal4'):
            r = g[lay] & box if box is not None else g[lay] - chunion
            a = A(r)
            if a > 0.05:
                per[c][lay] += a; nets_in[c].add(nm)
    row = dict(channel=chn, box=b, area=round((b[2] - b[0]) * (b[3] - b[1]), 1) if b else '')
    for c in ('bias', 'b1code', 'trimcode', 'analog_sig', 'digital', 'power'):
        a = sum(per[c].values())
        row[f'{c}_nets'] = len(nets_in[c]); row[f'{c}_metal_um2'] = round(a, 1)
        row[f'{c}_track_area_um2'] = round(a / 0.28 * PITCH, 1)   # length x 0.56 pitch
        row[f'{c}_by_layer'] = ' '.join(f'{k[-1]}:{v:.0f}' for k, v in sorted(per[c].items()))
    sig = sum(row[f'{c}_metal_um2'] for c in ('bias', 'b1code', 'trimcode', 'analog_sig', 'digital'))
    row['bias_share_of_signal_metal'] = round(row['bias_metal_um2'] / sig, 3) if sig else ''
    row['bias_nets_list'] = ' '.join(sorted(nets_in['bias']))
    ch_rows.append(row)
with open('channels.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(ch_rows[0])); w.writeheader(); w.writerows(ch_rows)

# ------------------------------------------------------------------ 4/6. cell pins + slot column/row bands
def labels(cell):
    out = collections.defaultdict(list)
    for li in src.layer_indexes():
        inf = src.get_info(li)
        if inf.datatype != 10: continue
        for s in cell.shapes(li).each():
            if s.is_text(): out[s.text.string].append(f'{inf.layer}')
    return out
LNAME = {'34': 'M1', '36': 'M2', '42': 'M3', '46': 'M4'}
BIASPIN = set(BIAS) | {'aux', 'vth_cmp', 'vrin', 'ibias', 'vsrcp', 'vbn_leak'}
pin_rows = []
cells_done = set()
for r in inst_rows:
    if r['cell'] in cells_done or r['role'].startswith('std'): continue
    cells_done.add(r['cell'])
    lab = labels(src.cell(r['cell']))
    bp = sorted(p for p in lab if p in BIASPIN)
    pin_rows.append(dict(cell=r['cell'], used_by=' '.join(x['inst'] + ('(' + x['role'] + ')') for x in inst_rows if x['cell'] == r['cell']),
                         n_pins=len(lab), bias_pins=' '.join(bp), n_bias_pins=len(bp),
                         other_pins=' '.join(sorted(p for p in lab if p not in BIASPIN))))
with open('cell_pins.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(pin_rows[0])); w.writeheader(); w.writerows(pin_rows)

m2 = src.find_layer(36, 0); m3 = src.find_layer(42, 0); m2l = src.find_layer(36, 10); m3l = src.find_layer(42, 10)
band_rows = []
for cn in sorted({r['cell'] for r in inst_rows if r['role'].startswith('neuron')}):
    cell = src.cell(cn); cb = cell.dbbox(); H = round(cb.top, 3); Wc = 28.0
    # column lines: Metal2 labels near the cell top inside the column band (x 18.5-27.5); each line = the Metal2
    # under its label, measured as the full-height stripe of the line's width at the top edge
    H = fp.COMPACT_CELLS.get(cn, fp.TALL_H * (2 if cn == fp.SLOT_CELL['CMP'] else 1))
    reg = db.Region(cell.begin_shapes_rec(m2)).merged()
    labs = sorted({(s.text.string, round(s.text.x * dbu, 3)) for s in cell.shapes(m2l).each()
                   if s.is_text() and 18.5 < s.text.x * dbu < 27.5 and s.text.y * dbu > H - 1.5}, key=lambda t: t[1])
    cols, names = [], []
    for nm, x in labs:
        probe = reg & db.Region(db.DBox(x - 0.6, H - 0.9, x + 0.6, H - 0.7).to_itype(dbu))
        hit = [p.bbox() for p in probe.each() if p.bbox().left * dbu <= x <= p.bbox().right * dbu]
        b = hit[0]
        stripe = db.Box(b.left, 0, b.right, int(round(H / dbu)))
        cols.append(stripe); names.append((nm, x, round(b.width() * dbu, 3)))
    x0 = min(b.left for b in cols) * dbu; x1 = max(b.right for b in cols) * dbu
    colarea = sum(A(reg & db.Region(b)) for b in cols)
    bias_cols = [n for n, _, _ in names if n in BIASPIN]
    # Metal3 row band: band y range from the row band M3 pins/tracks: Metal3 in cell
    r3 = db.Region(cell.begin_shapes_rec(m3)).merged()
    band_rows.append(dict(cell=cn, H=H, slot_area=round(Wc * H, 1), n_col_lines=len(cols),
                          col_lines=' '.join(f'{n}@{x}/{w}' for n, x, w in names),
                          band_x0=round(x0, 3), band_x1=round(x1, 3), band_w=round(x1 - x0, 3),
                          band_footprint_um2=round((x1 - x0) * H, 1), band_share=round((x1 - x0) / Wc, 3),
                          col_metal_um2=round(colarea, 1), n_bias_lines=len(bias_cols), bias_lines=' '.join(bias_cols),
                          bias_track_footprint_um2=round(len(bias_cols) * (x1 - x0) / len(cols) * H, 1),
                          m3_in_cell_um2=round(A(r3), 1)))
with open('slot_bands.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(band_rows[0])); w.writeheader(); w.writerows(band_rows)

# ------------------------------------------------------------------ 5. B1 internals
b1 = src.cell('bias_b1'); b1b = b1.dbbox()
b1rows = []
for inst in b1.each_inst():
    b = inst.dbbox()
    b1rows.append(dict(leaf=inst.cell.name, x0=round(b.left, 2), y0=round(b.bottom, 2), x1=round(b.right, 2), y1=round(b.top, 2),
                       area=round(b.width() * b.height(), 1)))
b1rows.sort(key=lambda r: r['leaf'])
leaf_union = db.Region()
for inst in b1.each_inst(): leaf_union += db.Region(inst.bbox())
leaf_union.merge()
frame = 242.0 * 114.5 - 40 * 42 - 28 * 40
# B1 own-shape routing per pin-net via L2N on B1 own shapes with its 42/10 labels
ly2 = db.Layout(); ly2.dbu = dbu; t2 = ly2.create_cell('B1')
for n in ('metal1', 'via1', 'metal2', 'via2', 'metal3'):
    si = src.find_layer(*LAY[n])
    if si is not None: t2.shapes(ly2.layer(*LAY[n])).insert(b1.shapes(si))
lb = ly2.layer(42, 10)
for s in b1.shapes(m3l).each():
    if s.is_text(): t2.shapes(lb).insert(s.text)
l3 = db.LayoutToNetlist(db.RecursiveShapeIterator(ly2, t2, []))
LL = {n: l3.make_layer(ly2.layer(*LAY[n]), n) for n in ('metal1', 'via1', 'metal2', 'via2', 'metal3')}
tl = l3.make_text_layer(lb, 'lbl')
s2 = ['metal1', 'via1', 'metal2', 'via2', 'metal3']
for n in s2: l3.connect(LL[n])
for a, b in zip(s2, s2[1:]): l3.connect(LL[a], LL[b])
l3.connect(LL['metal3'], tl)
l3.extract_netlist()
bc = collections.Counter(); bn = collections.Counter()
b1net = {}
for net in l3.netlist().circuit_by_name('B1').each_net():
    nm = net.name or ''
    a = sum(A(l3.shapes_of_net(net, LL[n], False).merged()) for n in ('metal1', 'metal2', 'metal3'))
    names = nm.split(',') if nm else []
    if not names: c = 'internal (no pin)'
    elif names[0] in ('vdd', 'vss'): c = 'power'
    elif names[0] in B1CODE: c = 'b1code'
    elif names[0] in ('ua0', 'ua0_stim_out'): c = 'analog_sig'
    else: c = 'bias'
    bc[c] += a; bn[c] += 1
    if nm: b1net[nm] = round(a, 1)
OUT['b1'] = dict(bbox=DB(b1.bbox()), frame_um2=frame, leaf_bbox_union_um2=round(A(leaf_union), 1),
                 own_metal_um2={n: round(A(db.Region(b1.shapes(src.find_layer(*LAY[n]))).merged()), 1) for n in ('metal1', 'metal2', 'metal3')},
                 own_vias={n: b1.shapes(src.find_layer(*LAY[n])).size() for n in ('via1', 'via2')},
                 routing_by_class={k: round(v, 1) for k, v in bc.items()}, clusters_by_class=dict(bn), per_pin_net=b1net)
with open('b1.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, list(b1rows[0])); w.writeheader(); w.writerows(b1rows)
json.dump(OUT, open('results.json', 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in OUT.items() if k != 'b1'}, indent=1, default=str))
print(json.dumps({k: v for k, v in OUT['b1'].items() if k != 'per_pin_net'}, indent=1))
