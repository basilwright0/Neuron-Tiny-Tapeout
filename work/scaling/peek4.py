import sys,json,collections; sys.path.insert(0,'/home/basil/tt-m3/.renderdeps/pkgs')
import klayout.db as db
ly=db.Layout(); ly.read('/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds'); dbu=ly.dbu; t=ly.top_cell()
for nm,b in [('s21 S2',(35.98+0.02,231.46+0.02,64.0,260.9)),('s11 H2',(36,185.74,64,231.48))]:
    for l in [(36,0),(42,0),(46,0)]:
        r=db.Region(t.shapes(ly.find_layer(*l))).merged() & db.Region(db.DBox(*b).to_itype(dbu))
        print(nm,l,round(r.area()*dbu*dbu,1))
R=json.load(open('/home/basil/tt-m3/scaling/layout/top/work/routes.json'))
BIAS=['vbp_syn','el','vbn_leak','vsrc','vbp_st','vbn_prb','vbn_ref','vreset','vbn_ax','vbp_w','aux0','aux2','aux3']
CH={'CH_BIAS':(8.0,130.3,120.0,139.7),'CH_MIDW':(120.5,127.0,167.5,139.5),'CH_MID':(167.5,127.0,344.5,150.5)}
for cn,b in CH.items():
    for cat,nets in [('bias',BIAS),('all',[n for n in R if not n.startswith('_') and n not in('VDPWR','VGND')])]:
        ys=collections.defaultdict(float); n_=set()
        for n in nets:
            for lay,r in R[n]['wires']:
                if lay=='metal3' and r[2]-r[0]>r[3]-r[1]:
                    x0,x1=max(r[0],b[0]),min(r[2],b[2]); yc=(r[1]+r[3])/2
                    if x1>x0 and b[1]<=yc<=b[3]: ys[round(yc,2)]+=x1-x0; n_.add(n)
        print(cn,cat,'M3 horiz tracks used',len(ys),'nets',len(n_),'len',round(sum(ys.values()),1), 'channel cap',int((b[3]-b[1])/0.56))
    for cat,nets in [('bias',BIAS),('all',[n for n in R if not n.startswith('_') and n not in('VDPWR','VGND')])]:
        xs=collections.defaultdict(float)
        for n in nets:
            for lay,r in R[n]['wires']:
                if lay=='metal2' and r[3]-r[1]>r[2]-r[0]:
                    y0,y1=max(r[1],b[1]),min(r[3],b[3]); xc=(r[0]+r[2])/2
                    if y1>y0 and b[0]<=xc<=b[2]: xs[round(xc,2)]+=y1-y0
        print(cn,cat,'M2 vert tracks',len(xs),'len',round(sum(xs.values()),1),'cap',int((b[2]-b[0])/0.56))
