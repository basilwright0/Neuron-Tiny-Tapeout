import sys; sys.path.insert(0,'/home/basil/tt-m3/.renderdeps/pkgs')
import klayout.db as db
ly=db.Layout(); ly.read('/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds')
dbu=ly.dbu
for cn,H in [('cslot_ah',29.42),('czslot_ah_f',34.29),('slot_ah_h',45.74),('slot_ref',45.74)]:
    c=ly.cell(cn)
    band=db.Region(db.DBox(18.9,0,27.1,H).to_itype(dbu))
    rb=db.Region(db.DBox(0,H-0.9-10.36,28,H-0.9).to_itype(dbu)) if cn.startswith(('c','cz')) else db.Region(db.DBox(0,32.24,28,44.84).to_itype(dbu))
    out=[]
    for nm,l in [('COMP',(22,0)),('Poly2',(30,0)),('M1',(34,0)),('M2',(36,0)),('M3',(42,0)),('Nwell',(21,0))]:
        li=ly.find_layer(*l)
        r=db.Region(c.begin_shapes_rec(li)).merged() if li is not None else db.Region()
        out.append(f"{nm}:band {(r&band).area()*dbu*dbu:.1f} rowband {(r&rb).area()*dbu*dbu:.1f}")
    print(cn, band.area()*dbu*dbu, rb.area()*dbu*dbu, '; '.join(out))
