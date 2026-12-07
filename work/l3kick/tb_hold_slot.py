"""Level-3 kick triage: single compact S slot (cslot_ah block PEX), HOLD on/off edge kick on vm.
Shared lines are ideal DC sources, optionally with the full-chip excursions of run A (330bf04) or B (9146017)
replayed as exponential pulses at each HOLD edge (peak / recovery from kick_typical_27.txt).
  python3 work/l3kick/tb_hold_slot.py
"""
import sys
import numpy as np
sys.path.insert(0, "/work/sim/lib")
from ngs import header, run  # noqa: E402

import os, re
CELL = os.environ.get("CELL", "cslot_ah")
NET = f"/work/layout/{'slot' if CELL.startswith('slot') else 'compact'}/out/{CELL}_pex.spice"
_txt = re.sub(r"\n\+", " ", open(NET).read())
PORTS = re.search(rf"^\.subckt {CELL} (.*)$", _txt, re.M).group(1).split()
TIE = dict(t3=3.3, t2=0, t1=0, t0=0)
DC = dict(el=1.2929, vreset=1.2934, vsrc=0.5911, vbp_st=2.4091, vbn_leak=0.4057, vbn_ref=0.4958,
          vbn_prb=0.7576, vbp_syn=2.6660, aux=1.38)
T_ON, T_OFF, TEND = 20e-6, 40e-6, 50e-6
# (peak mV, recovery us) from kick_typical_27.txt, shared-line table, HOLD on / HOLD off
EXC = {
 "A": {"on": dict(vbn_leak=(9.8, 9), vbn_ref=(15.5, 4.7), vbp_syn=(177.5, 9), vbp_st=(24.3, 2.3), vbn_prb=(10.7, .1),
                  el=(10.5, .1), vreset=(6.0, .02), vsrc=(6.1, .1)),
       "off": dict(vbn_leak=(-9.1, 9), vbn_ref=(-13.9, 5.7), vbp_syn=(-31.2, 9), vbp_st=(-22.5, 2.3), vbn_prb=(-8.6, .1),
                   el=(-9.5, .1), vreset=(-5.7, .02), vsrc=(-6.0, .1))},
 "B": {"on": dict(vbn_leak=(9.7, 9), vbn_ref=(16.4, 5.0), vbp_syn=(178.9, 9), vbp_st=(25.7, 2.2), vbn_prb=(10.7, .1),
                  el=(9.6, .1), vreset=(6.4, .02), vsrc=(5.7, .1)),
       "off": dict(vbn_leak=(-8.8, 9), vbn_ref=(-14.8, 5.7), vbp_syn=(-33.4, 9), vbp_st=(-23.6, 2.1), vbn_prb=(-8.6, .1),
                   el=(-8.8, .02), vreset=(-5.9, .02), vsrc=(-5.6, .1))},
}


def pwl_line(v0, ev):
    pts = [(0.0, v0)]
    for te, (pk, rec) in ev:
        tau = rec * 1e-6 / max(np.log(abs(pk) / 1.0), 0.5)
        pts.append((te, v0))
        for k in np.r_[0.0, np.geomspace(1e-9, 6 * tau, 40)]:
            pts.append((te + 1e-9 + k, v0 + pk * 1e-3 * np.exp(-k / tau)))
        pts.append((te + 1e-9 + 6 * tau + 1e-9, v0))
    pts = sorted(pts)
    out, last = [], -1
    for t, v in pts:
        if t <= last:
            t = last + 1e-12
        out.append(f"{t:.6e} {v:.6f}")
        last = t
    return "PWL(" + " ".join(out) + ")"


def deck(case, rh=1500.0, ch=1e-12, only=None, dc_over=None):
    dc = dict(DC, **(dc_over or {}))
    L = [f".include {NET}", "Vdd vdd 0 3.3", "Vss vss 0 0"]
    for n, v in dc.items():
        evs = []
        if case in EXC and (only is None or n in only):
            for edge, te in (("on", T_ON), ("off", T_OFF)):
                if n in EXC[case][edge]:
                    evs.append((te, EXC[case][edge][n]))
        L.append(f"V{n} {n} 0 " + (pwl_line(v, evs) if evs else f"DC {v}"))
    L += ["Ven en 0 0", "Vrsel rsel 0 0", "Vsub sub 0 0", "Vsubb sub_b 0 3.3", "Vsta sta 0 0", "Vstb stb 0 0",
          "Vmr mreset 0 0", "Rab abus 0 1e9",
          f"Vh hdrv 0 PWL(0 0 {T_ON} 0 {T_ON + 0.5e-9} 3.3 {T_OFF} 3.3 {T_OFF + 0.5e-9} 0)",
          f"Rh hdrv hold {rh}", f"Ch hold 0 {ch}",
          *[f"Vt_{k} {k} 0 {v}" for k, v in TIE.items() if k in PORTS],
          "X1 " + " ".join(PORTS) + f" {CELL}",
          ".nodeset v(vm)=1.293"]
    return "\n".join(L)


SAVE = ["v(vm)", "v(hold)", "v(x1.a_2040_4116#)", "v(x1.a_1824_184#)", "v(x1.a_2582_2372#)", "v(x1.a_1370_1924#)",
        "v(x1.a_346_1676#)"]
LBL = ["vm", "hold", "vl", "da", "h", "s(det)", "n1(det)"]
if CELL != "cslot_ah":
    SAVE, LBL = SAVE[:2], LBL[:2]


def go(tag, **kw):
    hdr = header("typical", 27).replace("reltol=1e-4", "reltol=1e-5")
    d = f"* {tag}\n{hdr}\n{deck(**kw)}\n.control\nset wr_singlescale\nset wr_vecnames\n" \
        f"tran 0.2n {TEND} 0 1n\nwrdata __OUT__ {' '.join(SAVE)}\nquit\n.endc\n.end\n"
    r = run(d, f"l3kick_{CELL}_{tag}")
    t = r["_x"]
    res = {}
    for nm, te in (("on", T_ON), ("off", T_OFF)):
        pre = (t > te - 1.2e-6) & (t < te - 0.05e-6)
        edge = (t > te + 20e-9) & (t < te + 60e-9)
        post = (t > te + 1e-6) & (t < te + 3e-6)
        row = {}
        for v, lb in zip(SAVE, LBL):
            y = r[v.lower()]
            p = np.polyfit(t[pre], y[pre], 1)
            b = np.polyval(p, t)
            row[lb] = (np.mean((y - b)[edge]) * 1e3, np.mean((y - b)[post]) * 1e3, np.mean(y[pre]))
        res[nm] = row
    print(f"{tag:28s} HOLD on edge {res['on']['vm'][0]:+7.3f} (step {res['on']['vm'][1]:+7.3f})   "
          f"HOLD off edge {res['off']['vm'][0]:+7.3f} (step {res['off']['vm'][1]:+7.3f})  mV", flush=True)
    for nm in ("on", "off"):
        print("     " + nm + ": " + "  ".join(f"{lb} pre {res[nm][lb][2]:.4f} edge {res[nm][lb][0]:+.1f}"
                                            for lb in LBL[2:]), flush=True)
    return res


if __name__ == "__main__":
    which = sys.argv[1:] or ["base", "A", "B"]
    if "base" in which:
        go("base", case=None)
    if "A" in which:
        go("lines_A", case="A")
    if "B" in which:
        go("lines_B", case="B")
    if "vbpst" in which:
        go("vbpst_A", case="A", only={"vbp_st"})
        go("vbpst_B", case="B", only={"vbp_st"})
    if "edge" in which:
        go("hold_slow_3k", case=None, rh=3000.0)
        go("hold_fast_150", case=None, rh=150.0)
    if "dc" in which:
        for k, dv in (("vbp_syn", 0.02), ("vbp_st", 0.02), ("vsrc", 0.02), ("vbn_leak", 0.01), ("el", 0.01)):
            go(f"dc_{k}_+{dv*1e3:.0f}mV", case=None, dc_over={k: DC[k] + dv})
    if "leak" in which:
        for dv in (-0.03, -0.015, 0.015, 0.03):
            go(f"dc_vbn_leak_{dv*1e3:+.0f}mV", case=None, dc_over={"vbn_leak": DC["vbn_leak"] + dv})
