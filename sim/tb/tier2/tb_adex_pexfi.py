"""PEX gate for adex_a1 re-layouts: f-I (no adaptation) and spike-frequency adaptation (Iin = 8 nA on vbp_w) at
250/400/700 pA, typical 27 C, for one netlist. usage: python3 tb_adex_pexfi.py <pex.spice|sch> <tag>
Writes sim/results/tier2/adexc_pexfi_<tag>.json. Compare two tags with --cmp <tagA> <tagB>."""
import json
import sys
from multiprocessing import Pool

if sys.argv[1] == "--cmp":
    import pathlib
    R = pathlib.Path("/work/sim/results/tier2")
    a, b = (json.loads((R / f"adexc_pexfi_{t}.json").read_text()) for t in sys.argv[2:4])
    print(f"{'case':16s} {'n':>7s} {'f0 Hz':>17s} {'fss Hz':>17s} {'ISI ratio':>13s} {'b pA':>13s} {'tau_w ms':>13s}")
    for k in a:
        x, y = a[k], b[k]
        g = lambda d, f: d.get(f, float("nan"))
        print(f"{k:16s} {x['n']:3d}/{y['n']:3d} " + " ".join(
            f"{g(x, f):7.1f}/{g(y, f):7.1f}" if f in ("f0_Hz", "fss_Hz") else f"{g(x, f):6.3f}/{g(y, f):6.3f}"
            for f in ("f0_Hz", "fss_Hz", "ratio", "b_pA", "tau_w_ms")))
    sys.exit(0)

NET, TAG = sys.argv[1], sys.argv[2]
sys.argv = ["tb_adex_char.py", f"pexfi_{TAG}"]
sys.path.insert(0, "/work/sim/tb/tier2")
import tb_adex_char as T  # noqa: E402

T.PEX = None if NET == "sch" else NET
CASES = [(i, a) for i in (250e-12, 400e-12, 700e-12) for a in (0.0, T.IADW)]


def one(c):
    i, a = c
    vsrc = T.cal_vsrc("typical", 27, T.S)
    o = T.step("typical", 27, vsrc, i, a, tag=f"_{TAG}")
    o.pop("_r"); o.pop("_st", None)
    return f"{i*1e12:.0f}pA_{'adapt' if a else 'noadapt'}", o


if __name__ == "__main__":
    with Pool(int(__import__("os").environ.get("JOBS", "2"))) as p:
        res = dict(p.map(one, CASES))
    (T.OUT / f"adexc_pexfi_{TAG}.json").write_text(json.dumps(res, indent=1))
    for k, o in res.items():
        print(f"{k:16s} n={o['n']:3d} runts={o['runts']} f0={o.get('f0_Hz', 0):7.1f} fss={o.get('fss_Hz', 0):7.1f} "
              f"ratio={o.get('ratio', 0):.3f} b={o.get('b_pA', float('nan')):.2f} tau_w={o.get('tau_w_ms', float('nan')):.3f}")
