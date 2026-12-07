import sys
sys.path.insert(0, "/work/sim/tb/speed")
sys.path.insert(0, "/work/sim/lib"); import ngs
from pathlib import Path
ngs.RESULTS = Path("/work/sim/results/level3_d1/dbg"); (ngs.RESULTS/"dendrite").mkdir(parents=True, exist_ok=True)
sys.path.insert(0, "/work/sim/tb/dendrite")
from dcommon import *
for S in (100, 10000):
    vc = cal_vsrc("typical", 27, S)
    body = f"""{include('neuron/membrane.spice', 'neuron/lif.spice', 'dendrite/dendrite.spice')}
Vdd vdd 0 3.3
Vsr vsrc 0 {vc}
Ibs vbs 0 {100e-9 * max(1, S / 100)}
Xbs vbs vdd pmaster w=1u l=2u
Vm vd 0 1.0
Xp vd xb vsrc vbs vdd 0 pdet
Xd vd spk vsrc vbs vdd 0 det_ah
"""
    r = run(deck(body, "dc Vm 1.2 1.6 0.2m", ["v(xb)", "v(spk)", "v(xp.n1)", "v(xd.n1)", "v(xp.p)", "v(xd.p)", "v(xp.pb)", "v(xd.pb)"], corner="typical", temp=27), f"dbg_S{S}")
    for n in ["v(xb)", "v(spk)", "v(xp.n1)", "v(xd.n1)", "v(xp.p)", "v(xd.p)"]:
        x = crossings(r["_x"], r[n], 1.65) ; y = crossings(r["_x"], r[n], 1.65, rising=False)
        print(S, vc, n, x[:2], y[:2])
