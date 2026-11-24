#!/usr/bin/env python3
"""MIL-348 Part A: per-node area model for the analog neurons (S, H, AdEx) and the digital LIF.

Each neuron is split into contributors measured at 180 nm (gf180mcuD). Every contributor belongs to one
scaling class; a class has a (low, likely, high) area factor per node, relative to 180 nm.
Two scenarios:
  same  : same tau range (S_min = 10 hot), same mismatch sigma, pA-level nodes on thick-oxide IO devices
  respec: re-specified for the node (S_min x10 -> caps /10 with a parasitic floor, ~2x sigma accepted with
          calibration -> matching area /4, core devices where leakage allows)
Output: CSV tables on stdout.
"""
import math, sys

NODES = ["180", "130", "90", "65", "40", "28", "16FF", "7"]

# ---- class factors (low, likely, high) vs 180 nm; sources in lit_params.md / the process-scaling doc
F = {
  # digital standard cells: 0.37 MTr/mm2 (gf180 7t, computed from nand2 11.0 / dffq 63.7) vs published densities
  "digital": {"180": (1, 1, 1), "130": (0.37, 0.45, 0.55), "90": (0.22, 0.28, 0.35), "65": (0.11, 0.14, 0.2),
              "40": (0.06, 0.077, 0.1), "28": (0.026, 0.04, 0.06), "16FF": (0.012, 0.015, 0.023),
              "7": (0.004, 0.005, 0.008)},
  # matching-limited devices on thick-oxide IO devices: (A_VT,node / 7.15 mV.um)^2 (+ fin quantisation at FinFET)
  "match_io": {"180": (1, 1, 1), "130": (0.5, 0.83, 1.0), "90": (0.4, 0.6, 0.95), "65": (0.25, 0.5, 0.7),
               "40": (0.25, 0.4, 0.7), "28": (0.18, 0.31, 0.6), "16FF": (0.1, 0.2, 0.4), "7": (0.08, 0.15, 0.4)},
  # matching-limited devices on core thin oxide (respec only; gate leakage makes this unusable on pA nodes <~65 nm)
  "match_core": {"180": (0.4, 0.5, 0.6), "130": (0.25, 0.32, 0.4), "90": (0.18, 0.25, 0.3), "65": (0.1, 0.14, 0.2),
                 "40": (0.06, 0.09, 0.12), "28": (0.035, 0.05, 0.07), "16FF": (0.015, 0.025, 0.04),
                 "7": (0.012, 0.02, 0.035)},
  # minimum-size switches / logic in the analog cell, kept on IO devices for leakage (L_min,IO and IO DRC)
  "sw_io": {"180": (1, 1, 1), "130": (0.7, 0.9, 1.1), "90": (0.6, 0.75, 0.9), "65": (0.4, 0.6, 0.8),
            "40": (0.35, 0.5, 0.7), "28": (0.3, 0.45, 0.65), "16FF": (0.25, 0.4, 0.6), "7": (0.2, 0.35, 0.6)},
  # long-L leakage/time-constant devices (DPI decay stack 0.22/15, starve pfets L=2-4): need L (not W) -> slow
  "longL": {"180": (1, 1, 1), "130": (0.75, 0.9, 1.0), "90": (0.6, 0.8, 1.0), "65": (0.5, 0.7, 1.0),
            "40": (0.45, 0.65, 1.0), "28": (0.4, 0.6, 1.0), "16FF": (0.4, 0.6, 1.1), "7": (0.35, 0.6, 1.2)},
  # capacitor footprint for the SAME capacitance: best of thick-ox MOS / MIM / MOM; low end = MOM/MIM stacked over devices
  "cap": {"180": (1, 1, 1), "130": (0.6, 0.7, 0.85), "90": (0.5, 0.6, 0.8), "65": (0.35, 0.5, 0.7),
          "40": (0.3, 0.5, 0.9), "28": (0.15, 0.5, 1.2), "16FF": (0.1, 0.5, 1.5), "7": (0.05, 0.5, 1.5)},
  # wiring tracks: (k * min pitch / 0.68 um)^2, k = 1 (low) .. 2 (likely) .. 3 (high) for shielded analog bias lines
  "wire": {},
  # wells, rings, taps: IO well / latch-up rules (shrink ~linearly, not squared)
  "well": {"180": (1, 1, 1), "130": (0.8, 0.9, 1.0), "90": (0.6, 0.75, 0.9), "65": (0.5, 0.65, 0.8),
           "40": (0.45, 0.6, 0.75), "28": (0.4, 0.55, 0.7), "16FF": (0.35, 0.5, 0.7), "7": (0.3, 0.45, 0.7)},
}
PITCH = {"180": 0.56, "130": 0.41, "90": 0.28, "65": 0.20, "40": 0.13, "28": 0.09, "16FF": 0.064, "7": 0.040}
for n, p in PITCH.items():
    if n == "180":
        F["wire"][n] = (1, 1, 1)
    else:
        F["wire"][n] = tuple(min(1.0, (k * p / 0.68) ** 2) for k in (1.0, 2.0, 3.0))

# ---- contributors at 180 nm (um^2). Sources: MIL-95 analog-neuron-review (measured S/H split),
#      MIL-133, MIL-130 (digital), final main fdcf2ad cell boxes.
S = [  # compact S slot 28 x 29.42 = 826 um^2 (final main GDS); split from MIL-95 (874 frame), leftover reduced by 48
  ("Cm 200 fF MOS cap", 64.9, "cap"),
  ("Cr 50 fF MOS cap", 20.4, "cap"),
  ("leak OTA (offset-limited pair/degeneration, long-L tail/mirror)", 86.0, "match_io"),
  ("detector (starve L=2 + min logic)", 34.2, "sw_io"),
  ("refractory devices (XNR 2/4, switches)", 17.7, "match_io"),
  ("probe tap (follower 4/2, sink 2/2, 3 switches)", 28.7, "match_io"),
  ("synapse/hold (weight mirrors 2/4, switches)", 38.2, "match_io"),
  ("p-tap ring + tap strips", 101.8, "well"),
  ("column-line band (12 lines)", 159.3, "wire"),
  ("Metal3 row band", 82.0, "wire"),
  ("leftover routing + spacing", 192.2, "pack"),   # packing overhead: scales like the device total
]
H_extra = [
  ("gap trim trim_gap4 (ladder L 3-4)", 48.4, "match_io"),
  ("probe tap vr (H keeps it)", 28.8, "match_io"),
  ("extra frame height from trim routing (H slot 1,284 final)", 380.8, "pack"),   # 1284 - 826 - 48.4 - 28.8
  ("4 trim latches in C1 (latrnq 48.3 each, /0.65 hardened)", 297.0, "digital"),
]
ADEX = [  # adex_a1 38 x 73 = 2774 (M1/M3 frame); device split from MIL-95 (77.6 % routing/empty)
  ("Cm 200 fF + Cr 50 fF", 85.3, "cap"),
  ("Cw 200 fF pMOS cap (DPI)", 64.9, "cap"),
  ("DPI decay stack 0.22/15 x3, sink 0.22/8, exp 0.22/8 (leakage/long-tau devices)", 60.0, "longL"),
  ("DPI rest + adaptation mirrors", 56.0, "match_io"),
  ("leak OTA", 108.0, "match_io"),
  ("detector/refractory/synapse", 90.0, "sw_io"),
  ("probe mux", 68.0, "match_io"),
  ("ring/taps", 120.0, "well"),
  ("routing + spacing (compacted frame ~1,850, MIL-95 item 13; measured cell 2,774 is 77.6 % empty)", 1198.0, "pack"),
]
DLIF = [  # digital LIF in neuron_ctrl (MIL-130): cells 8.2-9.2k incl. 43 config latches; /0.70 placed
  ("state + datapath flops (47 FF + ICG)", 3400, "digital"),
  ("combinational (serial adders, bit-select muxes, compare, FSM)", 2500, "digital"),
  ("43 config latches", 2100, "digital"),
  ("tick/event/enable synchronisers (9 FF)", 670, "digital"),
  ("placement/tap/fill overhead (util ~0.70)", 3700, "digital"),
]

def scale(contribs, node, idx, scen):
    dev_A, dev_A0, out = 0.0, 0.0, []
    for name, a, cls in contribs:
        if cls == "pack":
            continue
        c = cls
        if scen == "respec":
            if cls == "match_io":
                # sigma x2 accepted (area /4) and core devices where gate leakage allows (>= 65 nm planar)
                f = F["match_io"][node][idx] / 4.0
                if node in ("180", "130"):   # thin-oxide gate leakage rules core devices out below 130 nm
                    f = min(f, F["match_core"][node][idx])
            elif cls == "cap":
                f = F["cap"][node][idx] * 0.1
                f = max(f, 0.12 * F["cap"][node][idx])   # ~20-25 fF parasitic floor on vm
            elif cls == "sw_io" and node in ("180", "130", "90", "65"):
                f = min(F["sw_io"][node][idx], 0.5 * F["digital"][node][idx] * (180/130)**0 )
            else:
                f = F[c][node][idx]
        else:
            f = F[c][node][idx]
        out.append((name, a * f))
        dev_A += a * f
        dev_A0 += a
    for name, a, cls in contribs:
        if cls == "pack":
            out.append((name, a * dev_A / dev_A0))
    return out

def total(contribs, node, idx, scen):
    return sum(a for _, a in scale(contribs, node, idx, scen))

_scale0 = scale
def scale(contribs, node, idx, scen):
    """rings/taps: rule factor x perimeter ratio (sqrt of the cell-area ratio), solved by iteration."""
    a0 = sum(a for _, a, _ in contribs)
    out = _scale0(contribs, node, idx, scen)
    for _ in range(20):
        tot = sum(a for _, a in out)
        r = math.sqrt(tot / a0)
        out = [(n, a * (r if any(n == c[0] and c[2] == "well" for c in contribs) else 1.0)) for n, a in _scale0(contribs, node, idx, scen)]
    return out

def main():
    cells = {"S (compact)": S, "H (trimmed)": S + H_extra, "AdEx": ADEX, "digital LIF (dedicated)": DLIF}
    print("scenario,cell," + ",".join(f"{n}_lo,{n}_likely,{n}_hi" for n in NODES))
    res = {}
    for scen in ("same", "respec"):
        for cname, c in cells.items():
            row = []
            for n in NODES:
                lo, li, hi = (total(c, n, i, scen) for i in (0, 1, 2))
                row += [lo, li, hi]
                res[(scen, cname, n)] = (lo, li, hi)
            print(f"{scen},{cname}," + ",".join(f"{v:.0f}" for v in row))
    print()
    print("contributors S, same-spec, likely (um^2)")
    print("contributor," + ",".join(NODES))
    for i, (name, a, cls) in enumerate(S):
        vals = [dict(scale(S, n, 1, "same"))[name] for n in NODES]
        print(f"\"{name} [{cls}]\"," + ",".join(f"{v:.1f}" for v in vals))
    print()
    print("ratio digital/analog-S (likely)")
    for scen in ("same", "respec"):
        print(scen, " ".join(f"{n}:{res[('same','digital LIF (dedicated)',n)][1]/res[(scen,'S (compact)',n)][1]:.2f}" for n in NODES))
    print("ideal F^2 factor", " ".join(f"{n}:{(float(n.rstrip('FF'))/180)**2:.4f}" for n in NODES))

if __name__ == "__main__":
    main()
