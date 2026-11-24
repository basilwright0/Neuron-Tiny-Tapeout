import csv, json
def md(rows, cols, hdr=None):
    o = ['| ' + ' | '.join(hdr or cols) + ' |', '|' + '---|' * len(cols)]
    for r in rows: o.append('| ' + ' | '.join(str(r[c]) for c in cols) + ' |')
    return '\n'.join(o)
I = [r for r in csv.DictReader(open('instances.csv'))]
blk = [r for r in I if r['inst'] != 'stdcell']
print(md(blk, ['inst', 'cell', 'role', 'x0', 'y0', 'x1', 'y1', 'area'])); 
sc = [r for r in I if r['inst'] == 'stdcell']; print(len(sc), sum(float(r['area']) for r in sc))
N = list(csv.DictReader(open('nets_top.csv')))
cols = ['net', 'metal2_um2', 'metal3_um2', 'metal4_um2', 'metal_um2', 'via2', 'via3', 'route_len_um', 'wire_widths', 'n_logical_sinks', 'blocks_on_net']
b = [r for r in N if r['cls'] == 'bias']
for r in b: r['blocks_on_net'] = r['blocks_on_net'].replace('s00 s01 s02 s10 s11 s12 s13 s20 s21 s22 s23 s30 s31 s32 s33', '15 slots')
print(md(b, cols)); print()
c = [r for r in N if r['cls'] == 'b1code']
grp = {}
for r in c:
    g = r['net'].split('_b')[0] if '_b' in r['net'] and r['net'][0] in 'ir' else ('v0_c*' if r['net'].startswith('v0') else 'modes')
    G = grp.setdefault(g, dict(group=g, nets=0, metal2_um2=0, metal3_um2=0, metal4_um2=0, metal_um2=0, via2=0, via3=0, route_len_um=0))
    G['nets'] += 1
    for k in ['metal2_um2', 'metal3_um2', 'metal4_um2', 'metal_um2', 'via2', 'via3', 'route_len_um']: G[k] = round(G[k] + float(r[k]), 1)
print(md(list(grp.values()), list(next(iter(grp.values())))))
