import sys; sys.path.insert(0,'/home/basil/tt-m3/.renderdeps/pkgs')
import klayout.db as db, collections
ly=db.Layout(); ly.read('/home/basil/tt-m3/scaling/gds/tt_um_basilwright0_analog_neurons.gds')
b=ly.cell('bias_b1'); print(b.dbbox())
c=collections.Counter()
for i in b.each_inst(): c[i.cell.name]+=1
print(c)
labs=collections.defaultdict(list)
for li in ly.layer_indexes():
    inf=ly.get_info(li)
    for s in b.shapes(li).each():
        if s.is_text(): labs[str(inf)].append(s.text.string)
for k,v in labs.items(): print(k,len(v),sorted(set(v)))
for li in ly.layer_indexes():
    n=b.shapes(li).size()
    if n: print(ly.get_info(li), n, round(db.Region(b.shapes(li)).merged().area()*ly.dbu**2,1))
