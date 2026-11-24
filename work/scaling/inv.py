import sys; sys.path.insert(0,'/home/basil/tt-m3/.renderdeps/pkgs')
import klayout.db as db
ly=db.Layout(); ly.read('/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds')
top=ly.top_cell(); print(top.name, top.dbbox())
for li in ly.layer_indexes():
    inf=ly.get_info(li); n=top.shapes(li).size()
    if n: print('top shapes', inf, n, db.Region(top.shapes(li)).merged().area()*ly.dbu**2)
for inst in top.each_inst():
    print(inst.cell.name, inst.dbbox(), inst.is_regular_array())
