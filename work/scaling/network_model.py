#!/usr/bin/env python3
"""MIL-348 (reframed): network-scale area per neuron, fixed (preprogrammed) vs tunable bias, vs array size N and node.

Baseline numbers are measured at 180 nm (fdcf2ad GDS, MIL-95/130/133, wiring_report.md); everything else is an
estimate (P). All areas in um^2. 'likely' values only; ranges are discussed in the documents.
"""
NODES = ["180", "130", "90", "65", "40", "28", "16FF", "7"]
# per-node factors (likely), from scale_model.py
CORE_S = dict(zip(NODES, [826, 731, 531, 367, 266, 212, 167, 142]))         # S neuron, same spec (scale_model)
CORE_ADEX = dict(zip(NODES, [1850, 1524, 1217, 1016, 897, 799, 696, 634]))  # AdEx-type, same spec
F_WIRE = dict(zip(NODES, [1, 1, 0.678, 0.346, 0.146, 0.070, 0.035, 0.014]))
F_ANA = dict(zip(NODES, [1, 0.83, 0.6, 0.5, 0.4, 0.31, 0.2, 0.15]))        # DACs, mirrors (match_io)
F_DIG = dict(zip(NODES, [1, 0.45, 0.28, 0.14, 0.077, 0.04, 0.015, 0.005]))  # latches, decode
F_LONGL = dict(zip(NODES, [1, 0.9, 0.8, 0.7, 0.65, 0.6, 0.6, 0.6]))
F_REF = dict(zip(NODES, [1, 0.9, 0.8, 0.75, 0.7, 0.7, 0.5, 0.45]))          # local reference (R-based; MOS-only in FinFET)
SRAM = dict(zip(NODES, [4.6, 2.4, 1.0, 0.52, 0.242, 0.127, 0.074, 0.027]))  # 6T bitcell um^2

LINE = 20.6          # one column bias line inside an S slot (0.70 um pitch x 29.42 um), measured band 181 / 9 lines
GEN_FIXED = 10_000   # fixed-tap generator: master, rails, fixed ladder taps, receivers, replica feeds (8.2-12.6k)
DACSET = 14_500      # one programmable parameter set: 5 IDAC + 4 VDAC + V-to-I share + ladder share, framed
CFG_SET = 3_400      # 46 code latches (48.3 um^2) / 0.65 hardened
CFG_IF = 3_800       # config shift register + address decode base, hardened
CODE_WIRE = 1_600    # C1 -> B1 code wiring per set (CH_MID track-area, measured 1,648)
TRIM_ANA = 150       # per-neuron 4-bit trim: DAC devices + routing (gap trim 48 um^2 + its share of the H frame)
TRIM_DIG = 243       # per-neuron 4-bit trim: 4 latches (193) + decode/route share (50)
LOCAL_RATIO = 60     # fixed local ratio devices + 2 p-legs off one global line (CMP-style leg exists, E)
LOCALREF = 1_300     # fully self-biased local reference + pA divider + start-up (1.0-1.7k)
DIODE_V = 45         # local diode-stack EL/Vreset

def per_neuron(scheme, N, M, node, core=None):
    c = (core or CORE_S)[node]
    w, a, d = F_WIRE[node], F_ANA[node], F_DIG[node]
    if scheme == "T1":      # tunable, one DAC set per cell type, shared; 9 bias lines per neuron
        shared = GEN_FIXED * a + M * (DACSET * a + CFG_SET * d + CODE_WIRE * w) + CFG_IF * d
        return c + shared / N
    if scheme == "T2":      # tunable per neuron: 6 parameters x 4-bit trims
        shared = GEN_FIXED * a + CFG_IF * d
        return c + 6 * (TRIM_ANA * a + TRIM_DIG * d) + shared / N
    if scheme == "F":       # fixed, preprogrammed: one global reference line + fixed el/vsrc lines; types by local ratios
        shared = GEN_FIXED * a
        return c - 6 * LINE * w + LOCAL_RATIO * F_LONGL[node] + shared / N
    if scheme == "FL":      # fixed, fully self-biased per neuron (no global lines except supplies)
        shared = 3_000 * a
        return c - 8 * LINE * w + LOCALREF * F_REF[node] + DIODE_V * F_LONGL[node] + shared / N
    if scheme == "HY":      # hybrid: fixed + global EL and leak codes (die calibration) + per-neuron 4-bit tau trim
        shared = GEN_FIXED * a + 2 * 2_800 * a + 750 * d + CFG_IF * d
        return c - 5 * LINE * w + LOCAL_RATIO * F_LONGL[node] + (TRIM_ANA * a + TRIM_DIG * d) + shared / N
    raise ValueError(scheme)

def synapse(node, K=64, bits=4, periph=2.0, route=1.25):
    """Estimate: K synapses/neuron, 'bits'-bit weights in SRAM (bitcell x periphery) + AER/routing share."""
    return K * bits * SRAM[node] * periph * route

if __name__ == "__main__":
    print("## 180 nm, S-type neuron: area per neuron (um^2) and neurons/mm^2 (neuron + bias only)")
    print("scheme,M,N=16,N=256,N=4096,per_mm2@16,per_mm2@256,per_mm2@4096")
    for s in ("T1", "T2", "F", "FL", "HY"):
        for M in ((1, 4) if s == "T1" else (4,)):
            v = [per_neuron(s, N, M, "180") for N in (16, 256, 4096)]
            print(f"{s},{M}," + ",".join(f"{x:.0f}" for x in v) + "," + ",".join(f"{1e6/x:.0f}" for x in v))
    print()
    print("## AdEx-type core, 180 nm")
    for s in ("T1", "F", "HY"):
        v = [per_neuron(s, N, 4, "180", CORE_ADEX) for N in (16, 256, 4096)]
        print(s, " ".join(f"{x:.0f}" for x in v))
    print()
    for N in (256, 4096):
        print(f"## per node, N={N}, M=4 cell types, S-type: um^2 per neuron (neuron+bias)")
        print("node," + ",".join(("T1", "T2", "F", "FL", "HY")) + ",synapse_K64_4b(est)")
        for n in NODES:
            print(n + "," + ",".join(f"{per_neuron(s, N, 4, n):.0f}" for s in ("T1", "T2", "F", "FL", "HY")) + f",{synapse(n):.0f}")
        print()
    print("## network neurons/mm^2 per node (N=4096, M=4): F and T1, without / with the K=64 synapse estimate")
    print("node,F,F+syn,T1,T1+syn,HY,HY+syn,digital_LIF")
    DLIF = dict(zip(NODES, [12370, 5566, 3464, 1732, 952, 495, 186, 62]))
    for n in NODES:
        f, t, h, s = per_neuron("F", 4096, 4, n), per_neuron("T1", 4096, 4, n), per_neuron("HY", 4096, 4, n), synapse(n)
        print(f"{n},{1e6/f:.0f},{1e6/(f+s):.0f},{1e6/t:.0f},{1e6/(t+s):.0f},{1e6/h:.0f},{1e6/(h+s):.0f},{1e6/(DLIF[n]+s):.0f}")
    print()
    print("## break-even N (180, S-type): F-local vs T1 (M=1,4); F vs T1")
    for M in (1, 4):
        for N in range(2, 100000):
            if per_neuron("FL", N, M, "180") > per_neuron("T1", N, M, "180"):
                print(f"FL stops winning vs T1(M={M}) at N={N}"); break
    def cross(a, b, n, M=4):
        """smallest N at which scheme b becomes cheaper than scheme a (None if never up to 1e6)"""
        prev = per_neuron(a, 2, M, n) <= per_neuron(b, 2, M, n)
        N = 2
        while N < 1_000_000:
            cur = per_neuron(a, N, M, n) <= per_neuron(b, N, M, n)
            if cur != prev:
                return N
            N = int(N * 1.05) + 1
        return None
    for n in NODES:
        print(f"{n}: T1(M=4) overtakes F at N={cross('F','T1',n)}; T1 overtakes HY at N={cross('HY','T1',n)}; "
              f"T1(M=1) overtakes F at N={cross('F','T1',n,1)}; F vs FL crossing={cross('F','FL',n)}")
