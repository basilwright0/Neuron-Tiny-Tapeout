"""PEX tau_w / f-I spot check: tb_adex.py (speed-scaled tb_adex_char case()) on schematic or PEX netlist.
usage (in container): python3 work/adex_l3/pex_tauw.py <S> <sch|pex> [pex netlist] [corner:temp]"""
import json, sys
from pathlib import Path
S, which = sys.argv[1], sys.argv[2]
net = sys.argv[3] if len(sys.argv) > 3 else "/work/layout/tier2/out/adex_a1_pex.spice"
ct = sys.argv[4] if len(sys.argv) > 4 else "typical:27"
src = Path("/work/sim/tb/speed/tb_adex.py").read_text()
src = src.replace('f\'MODE = "spd{S:g}"\'', f'f\'MODE = "l3lay_{which}_spd{{S:g}}"\'')
src = src.split('\nif __name__')[0]
sys.argv = ["tb_adex.py", S, ct, "1"]
g = {"__name__": "pex_tauw"}
exec(compile(src, "tb_adex.py(pex)", "exec"), g)
gg = g["g"]
if which == "pex":
    gg["PEX"] = net
k = 100.0 / float(S)
c, t = ct.split(":")
r = gg["case"]((c, int(t), None))
a, n = r["adapt"], r["noadapt"]
row = dict(which=which, S=float(S), corner=c, temp=int(t), ratio=a.get("ratio"), tau_w_ms_norm=a.get("tau_w_ms", float("nan")) / k,
           b_pA_norm=a.get("b_pA", float("nan")) * k, f0_Hz_norm=a.get("f0_Hz", float("nan")) * k,
           fss_Hz_norm=a.get("fss_Hz", float("nan")) * k, noadapt_f_norm=n.get("f0_Hz", float("nan")) * k,
           rheo_pA_norm=r.get("rheobase_pA", float("nan")) * k, n_pre=(n.get("n_pre"), a.get("n_pre")), nspk=a.get("n"))
print("RESULT", json.dumps(row), flush=True)
Path(f"/work/work/adex_l3/tauw_{which}_S{S}_{c}{t}.json").write_text(json.dumps(dict(row=row, raw=r), indent=1, default=str))
