# CMOS node parameters for analog/neuromorphic area & leakage scaling (literature extraction)

Format: `low / typ / high` (ranges). `[Rn]` = source (list at bottom). **inf** = inferred by me (from a rule of thumb, from neighbouring nodes, or from geometry), not read from a source. **mem** = standard published value I quote from memory of the cited paper/press (not re-fetched this session; treat as ±10 %).
Node columns: 180 | 130 | 90 | 65 | 40 | 28 (planar HKMG, bulk) | 22/16 FinFET (TSMC 16FF / Samsung 14LPP / Intel 22 & 14) | 7 FinFET (TSMC N7, Intel 10 ≈ equivalent).

---

## 1. Mismatch (Pelgrom)

Rule of thumb used for inferred cells: A_VT ≈ 1 mV·µm per nm of oxide (Pelgrom TWEPP-13 [R1]); older fit A_VT ≈ 0.5 mV·µm/nm·t_ox + 3.4 mV·µm (Kinget thesis Ch.3, processes ≥0.5 µm [R2]). HKMG gives ~40 % lower σVT vs SiON by T_inv scaling [R3]. FinFET (undoped fin) removes RDF; residual = metal-gate granularity + fin-width/LER.

| Param | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| A_VT core NMOS (mV·µm) | 4 / 5 / 6.5 [R1 plot; inf] | 3.5 / 4 / 5 [R1 plot; inf] | 3 / 3.5 / 4.5 [R1 plot "90 nm NMOS"] | 2.5 / **3.5** / 4.5 [R1: "CMOS65 NMOS A_VT = 3.5 mV·µm", Wils/Tuinhout] | 2.2 / 3 / 3.5 [R1 "45/65 nm"; inf] | 1.5 / 2 / 2.5 [inf from R1 + R3 (−40 % w/ HKMG)] | 1.0 / 1.3 / 2.1 [R4: 14 nm FinFET A_VT 1.07–1.25 (2nd gen), 2.08 (1st gen); R5: 14 nm SOI FinFET 1.4 nMOS / 0.7 pMOS] | 0.8 / 1.0 / 1.5 [inf: GF 7 nm ≈30 % lower mismatch than 14 nm, R6] |
| A_VT thick-ox IO (mV·µm) | 3.3 V, t_ox≈7 nm: 6 / 8 / 10 [inf, R1 rule] | 2.5/3.3 V, 5–7 nm: 5 / 6.5 / 8 [inf] | 2.5 V, ~5 nm: 4.5 / 5.5 / 7 [inf] | 2.5 V (5 nm) / 1.8 V (3–3.5 nm): 3.5 / 5 / 6 [inf] | 1.8/2.5 V: 3.5 / 4.5 / 6 [inf] | 1.8 V (~3 nm SiO2 + HK): 3 / 4 / 5.5 [inf] | 1.8 V fin IO: 2 / 3 / 4 [inf] | 1.8 V (or 1.2 V thinner IO, [R7]): 2 / 2.5 / 4 [inf] |
| A_β (%·µm) | 1 / 1.5 / 2 [R1: "A_β = 1–2 %·µm"] | 1 / 1.5 / 2 [R1] | 1 / 1.5 / 2 [R1] | 0.8 / 1.2 / 2 [R1] | 0.8 / 1.2 / 2 [R1; inf] | 0.7 / 1 / 1.5 [inf] | 0.5 / 0.8 / 1.5 [inf] | 0.5 / 0.8 / 1.5 [inf] |

Other matching constants (node-independent order of magnitude, [R1]): A_R (diffused/poly resistors) = 0.5–5 %·µm; A_C (plate/fringe caps) ≈ 0.3 %·√fF (σC/C = 0.3 %/√(C in fF)); A_VBE (BJT) ≈ 0.3 mV·µm.
Caveat: gate-leakage mismatch sets an extra floor for large-area thin-oxide devices (Annema et al. JSSC 2005 [R8]).

---

## 2. Gate dielectric, MOS-cap density, gate leakage

C_ox = 34.5 fF/µm² ÷ EOT(nm). Inversion (usable) cap is lower: T_inv ≈ EOT + 0.4–0.8 nm (poly depletion + quantum). FinFET "footprint" density = per-gate-area density × (2·H_fin + W_fin)/fin_pitch (≈1.9× at 16FF, ≈3× at N7), minus gate-pitch/contact overhead → **inf**.
Gate leakage J_g at ~1 V: SiO2 increases ≈ 10× per 0.2 nm of thinning; HKMG cuts J_g 25–1000× vs SiON at equal EOT [R9 mem; R10]. Unit conversion: 1 A/cm² = 1e-8 A/µm² = **10 nA per µm² of gate**; 1e-6 A/cm² = 0.01 pA/µm².

| Param | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| Core EOT (nm) | 3.5 / 4.0 / 4.2 | 2.0 / 2.2 / 2.6 | 1.4 / 1.7 / 2.0 (GP≈1.4, LP≈2.0) | 1.2 / 1.6 / 2.0 | 1.1 / 1.4 / 1.9 | 0.9 / 1.1 / 1.3 (T_inv ≈1.3–1.5) | 0.8 / 0.9 / 1.1 | 0.75 / 0.85 / 1.0 |
| Core Cox (fF/µm² of gate) | 8 / 8.6 / 10 | 13 / 15.7 / 17 | 17 / 20 / 25 (C_inv ≈13–16) | 17 / 21 / 29 (C_inv ≈14–18) | 18 / 25 / 31 | 27 / 31 / 38 (C_inv ≈23–27) | 31 / 38 / 43 per gate area; ≈50–70 per footprint **inf** | 35 / 40 / 46 per gate area; ≈60–100 per footprint **inf** |
| IO EOT (nm) | 3.3 V: 6.5–7.5 | 3.3 V ≈7; 2.5 V ≈5 | 2.5 V ≈5; 1.8 V ≈3.2 | 2.5 V ≈5; 1.8 V ≈3–3.5 | 1.8 V ≈3; 2.5 V ≈5 | 1.8 V ≈2.8–3.2 | 1.8 V ≈2.5–3 | 1.8 V ≈2.5–3; 1.2 V option thinner [R7] |
| IO Cox (fF/µm²) | 4.6 / 5 / 5.3 | 5 / 6 / 7 | 7 / 7 / 11 | 7 / 10 / 11 | 7 / 11 / 12 | 11 / 12 / 13 | 12 / 13 / 14 (per gate area) | 12 / 13 / 14 |
| Core J_g @1 V (A/cm²) | 1e-9 / 1e-8 / 1e-7 | 1e-4 / 1e-3 / 1e-2 | 1e-3 / 1e-1 / 10 (GP 1.2–1.4 nm ≈10–100) | 1e-2 / 1 / 30 | 1e-2 / 1 / 30 | 1e-2 / 0.1 / 1 (HKMG) | 1e-2 / 0.1 / 1 | 1e-2 / 0.1 / 3 |
| IO J_g @1 V (A/cm²) | <1e-11 | <1e-10 | 1e-10 … 1e-6 (5 nm vs 3.2 nm) | same | 1e-7 / 1e-6 / 1e-5 (3 nm) | 1e-7 / 1e-6 / 1e-5 | 1e-6 / 1e-5 / 1e-4 | 1e-6 / 1e-5 / 1e-4 |

(EOT / J_g rows: compiled from ITRS PIDS 2003–2007 Tables [R11] and Intel/TSMC IEDM platform papers [R9, R12] — **mem/inf**; ITRS LOP spec example: J_g,limit 0.81 A/cm² at 1.0 V for 100/70 nm nodes [R10].)

**Usability for pA, ms-τ integrators** (core thin oxide): at J_g = 0.1–1 A/cm² a 100 µm² gate cap leaks 0.1–1 µA — 5–6 orders above a pA signal, and strongly V- and T-dependent. Core MOS caps are therefore unusable as integrators at ≤130 nm (130 nm: J_g ≈1e-3 A/cm² → ~10 pA/µm², ~1 nA per 100 µm²); fine only at 180 nm core (~1e-8 A/cm² → ~0.1 fA/µm²). Thick-oxide (IO) MOS caps: ≥5 nm oxide (2.5/3.3 V devices) J_g <1e-9 A/cm² → <0.01 fA/µm², fully usable; ~3 nm oxide (1.8 V IO at 40 nm and below) J_g ~1e-7–1e-5 A/cm² → ~1–100 fA/µm², i.e. 0.1–10 pA per 100 µm² — borderline for pA-level integrators (bias the cap at low |V| and use it only where leakage is ≪ signal current). Density 5–13 fF/µm². Rubino 2019 (28 nm FD-SOI) explicitly used MIM (not MOS) caps for the neuron, citing leakage [R13].

---

## 3. Passive capacitor density (fF/µm²)

| Param | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| MIM single (SiN / thin high-k) | 1 / 1 / 2 [R14 SiN MIM 1–2; GF180MCU offers 1/1.5/2 fF options mem] | 1 / 1.5 / 2 [IHP SG13G2 1.5, SKY130 MIM ≈2 mem] | 1 / 1.5 / 2 [inf] | 1.5 / 2 / 4 [inf; high-k MIM ≈4] | 2 / 2 / 4 [inf] | 2 / 4 / 18 [R13: ≈18 fF/µm² MIM used in 28 nm FD-SOI neuron; R15: TSMC 28 HKMG cylinder MIM (eDRAM)] | 4 / 10 / 20 (TSMC "SHDMIM", Intel 22FFL MIM) **inf/mem** | 10 / 20 / 40 (SHDMIM); Intel 10/Intel 7 "SuperMIM" ≈ 100–190 [mem], Intel 4 ≈ 376 [mem] |
| MIM stacked / high-k | 2–4 | 2–4 | 3–4 | 4–8 | 4–8 | 8–20 | 10–40 | 20–40 (foundry); >100 (Intel SuperMIM, 4-plate stacks >100 [R14]) |
| MOM, full stack (fF/µm²) | 0.5 / 0.8 / 1.2 **inf** | 0.8 / 1.2 / 1.8 **inf** | 1.2 / 1.8 / 2.5 **inf** | 1.5 / 2.2 / 3 **inf** | 2 / 3 / 4 **inf** | 2.5 / 3.5 / 5 [R15b: ≈0.78 fF/µm² per layer at 90 nm pitch; ×4–6 thin layers] | 4 / 6 / 10 **inf** (64 nm Mx ≈1.1–1.4 /layer) | 6 / 10 / 15 **inf** (40 nm Mx ≈1.6–2 /layer; Loke notes adding C costs area & wake-up [R7]) |
| Composite MIM+MOM+MOS (ref.) | – | – | – | 18.5 [R14] | 23.4 [R14] | – | – | – |

---

## 4. Off-state leakage I_off (NMOS, per µm of (effective) W, V_DS = V_DD)

Temperature: ≈ ×2 per 10–12 °C → 25→85 °C ≈ ×15–40; 25→125 °C ≈ ×80–300 (**inf**, sub-threshold slope + V_T TC). LSTP leakage ≈ 4 decades below HP at same node [R11 summary]. FinFET values per µm of W_eff (= 2H_fin + W_fin per fin).

| Flavour | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| LVT / HP (25 °C) | 0.1 / 1 / 10 nA/µm | 1 / 5 / 20 nA/µm | 10 / 50 / 100 nA/µm | 20 / 100 / 200 nA/µm (GP) | 10 / 50 / 200 nA/µm (G) | 10 / 30 / 100 nA/µm (HPM ULVT/LVT) | Intel 22 SoC HP ≈100 nA/µm [R12 mem]; 10 / 30 / 100 nA/µm | 10 / 30 / 100 nA/µm **inf** |
| SVT (25 °C) | 1 / 10 / 50 pA/µm | 0.1 / 1 / 5 nA/µm (G) ; LP 10–50 pA/µm | G 5–30 nA/µm; LP 10–100 pA/µm | G 1–20 nA/µm; LP 5 / 20 / 50 pA/µm | LP 10 / 30 / 100 pA/µm | HPM 0.3 / 1 / 3 nA/µm ; HPL/LP 10–50 pA/µm | Intel 22 SoC SP ≈1 nA/µm [R12 mem]; 0.3 / 1 / 3 nA/µm | 0.3 / 1 / 3 nA/µm **inf** |
| HVT / ULP (25 °C) | ~1 pA/µm | 1 / 5 / 20 pA/µm (LP) | 1 / 5 / 20 pA/µm (LP) | 1 / 3 / 10 pA/µm (LP HVT) | 1 / 5 / 20 pA/µm | 10 / 30 / 300 pA/µm (HPM HVT); LP 1–10 | Intel 22 SoC ULP ≈ 15–30 pA/µm [R12 mem]; 10 / 30 / 100 pA/µm | 10 / 50 / 100 pA/µm **inf** |
| IO thick-ox (25 °C) | 0.1 / 1 / 5 pA/µm | 0.1 / 1 / 5 pA/µm | 0.1 / 1 / 10 | 0.5 / 2 / 10 | 0.5 / 2 / 10 | 1 / 5 / 20 pA/µm | 1 / 10 / 30 pA/µm (Intel 22 SoC HV 1.8/3.3 V devices ~10s pA/µm [R12 mem]) | 1 / 10 / 50 pA/µm **inf** |
| SVT @85 °C | ×15–40 of 25 °C | | | | | | | |
| SVT @125 °C | ×80–300 of 25 °C (e.g. 28 HPM SVT ≈0.1–1 µA/µm; 65 LP SVT ≈2–10 nA/µm) | | | | | | | |

All non-Intel cells above: **inf/mem** from ITRS PIDS tables (HP/LOP/LSTP) [R11] and typical foundry Vt-flavour targets; treat as ±1 decade. The decisive point for pA-level analog: sub-threshold leakage of a minimum switch (W≈0.1–0.2 µm) is 1–10 pA at 25 °C for SVT at 40/28 nm and 0.1–1 nA at 125 °C; HVT/IO or long-L devices are required.

---

## 5. Supply voltages

| | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| Core V_DD (V) | 1.62 / 1.8 / 1.98 | 1.08 / 1.2 / 1.5 (LP) | 1.0 / 1.2 / 1.32 | 1.0 / 1.2 / 1.32 (GP 1.0, LP 1.2) | 0.9 / 1.1 / 1.21 | 0.85 / 0.9–1.0 / 1.05 | 0.72 / 0.8 / 0.88 (Intel 22: 0.75–0.8) | 0.65 / 0.75 / 0.8 |
| IO V_DD (V) | 3.3 (5 V option) | 2.5 / 3.3 | 1.8 / 2.5 / 3.3 | 1.8 / 2.5 (3.3 OD) | 1.8 / 2.5 | 1.8 (1.5, 2.5 OD) | 1.8 (1.5) | 1.8; 1.2 V thin-IO option [R7] |

Sources: [R16] ("3.3 V transistors generally available at 130 nm and above; only 1.8 V IO at 40 nm and below; core ≤0.9 V at 28 nm"), [R7] (7 nm GPIO still 1.8 V; 1.2 V thinner IO proposed), others mem.

---

## 6. Pitches and cell height

| | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| CPP (nm) | 460 / 500 / 560 | 310 / 340 / 370 | 240 / 260 / 300 (Intel 260) | 200 / 220 / 260 (Intel 220) | 160 / 162 / 180 | 110 / 117 / 130 (TSMC 28 ≈117; Intel 32: 112.5) | Intel 22: 90; TSMC 16FF: 90; Samsung 14: 78; Intel 14: 70 [R17, R18] | TSMC N7: 57 (HD) / 64 (HP) [R19]; Intel 10: 54 [R18] |
| Min metal pitch M1/Mx (nm) | 460 / 560 / 640 | 340 / 410 / 450 | 220 / 280 / 300 (Intel 220) | 180 / 200 / 210 (Intel 210) | 120 / 130 / 140 | 90 (TSMC 28 Mx; Intel 32: 112.5) [R15b] | Intel 22: 80; TSMC 16: 64; Intel 14: 52 [R17, R18] | 40 (TSMC N7) [R19]; Intel 10: 36 [R18] |
| Std-cell height (tracks / µm) | 9–10T / 5.0–5.6 µm | 9T / 3.6–3.7 µm | 9T / 2.5–2.8 µm | 9T / 1.8–2.0 µm | 9T / 1.2–1.26 µm | 9–12T / 0.9–1.2 µm | 9–10.5T; TSMC 16: 576 nm (9T); Intel 14: 399 nm | 6T HD = 240 nm, 7.5T HP = 300 nm (N7); Intel 10: 272 nm; ASAP7 7.5T = 270 nm [R20] |

Older-node pitches: **inf/mem** from typical commercial (Artisan/Nangate-class) libraries; Intel 90/65 from Intel IEDM papers (mem).

---

## 7. Logic and SRAM density

MTr/mm² is Intel/Bohr's 0.6·(NAND2 Tr/area) + 0.4·(scan-FF Tr/area) metric [R18].

| | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| NAND2 X1 area (µm²) | 8 / 10 / 12 **inf** | 3.5 / 4.5 / 5.5 **inf** | 2.2 / 2.8 / 3.5 **inf** | 1.1 / 1.4 / 2.0 **inf** | 0.6 / 0.8 / 1.0 **inf** (45 nm Nangate NAND2_X1 = 0.798 [R21]) | 0.35 / 0.45 / 0.6 **inf** | 0.12 / 0.17 / 0.22 **inf** (≈3–4 CPP × cell height) | 0.04 / 0.05 / 0.07 **inf** |
| D-FF area (µm²) (≈5–7× NAND2) | 50 / 60 / 75 **inf** | 22 / 27 / 33 | 13 / 17 / 22 | 6 / 8 / 11 | 3.5 / 4.5 / 6 (Nangate45 DFF_X1 ≈4.5 mem) | 2 / 2.6 / 3.5 | 0.8 / 1.0 / 1.4 | 0.25 / 0.35 / 0.5 |
| MTr/mm² | 0.15–0.25 **inf** | 0.3–0.5 **inf** | 0.8–1.5 **inf** | 1.5–2.5 **inf** (Intel 45: 3.33 [R18]) | 4–7 **inf** | 9–14 **inf** (Intel 32: 7.11 [R18]) | Intel 22: 15.3; Intel 14: 37.5; TSMC 16FF ≈28.9 [R18, R22 mem] | TSMC N7: 91–97 (WikiChip 90–102) [R19]; Intel 10: 100.8 [R18] |
| 6T SRAM bitcell (µm²) | 4.0 / 4.6 / 5.0 **inf/mem** | 2.0 / 2.4 / 2.5 (Intel 130 ≈2.45 mem) | 0.99 / 1.0 / 1.2 (Intel 90 = 1.0 mem) | 0.50 / 0.52 / 0.57 (TSMC 0.52; Intel 0.57 mem) | 0.24 / 0.242 / 0.35 (TSMC 40 = 0.242; Intel 45 = 0.346 mem) | 0.12 / 0.127 / 0.17 (TSMC 28 = 0.127; Intel 32 = 0.171 mem) | 0.07 / 0.092 / 0.108 (TSMC 16FF 0.07; Intel 22 0.092/0.108; Intel 14 0.0499/0.0588 [R17]) | 0.027 (HD) / 0.032 (HP) [R19]; Intel 10: 0.0312 HDC / 0.0441 HP [R17] |

Note the search tool returned Intel's MTr/mm² list in reversed order (45 nm "100.8"); correct mapping (Bohr, Intel Technology & Manufacturing Day 2017) is 45 nm 3.33 → 32 nm 7.11 → 22 nm 15.3 → 14 nm 37.5 → 10 nm 100.8.

---

## 8. Resistors

| | 180 | 130 | 90 | 65 | 40 | 28 HKMG | 22/16 FinFET | 7 FinFET |
|---|---|---|---|---|---|---|---|---|
| Unsilicided P+ poly (Ω/sq) | 250 / 300 / 350 | 250 / 300 / 350 (IHP rppd ≈260 mem) | 300 / 500 / 700 **inf** | 300 / 600 / 700 **inf** | 300 / 600 / 800 **inf** | 300 / 600 / 800 **inf** (gate-last: dummy-poly resistor retained) | none (RMG removes poly) [R7, R23] | none [R7] |
| High-R poly (Ω/sq) | 1000 / 1000 / 2000 (GF180MCU PHRES, extra mask; min W 1 µm [R24]) | 1000 / 1360 / 2000 (SKY130 P− "xhigh" 2000 Ω/sq, W = 0.35–5.73 µm [R25]; IHP rhigh ≈1.36 k mem) | 1000 / 1000 / 2000 **inf** | 1000 / 1000 / 2000 **inf** | 1000 / 1500 / 2000 **inf** | 500 / 1000 / 2000 **inf** (availability foundry-dependent) | **No HiR poly** — "HKMG poly resistor obsolete"; MEOL thin-film (TiN/TaN-type) resistor instead; gate resistor "unusable, high variation" [R7] | same [R7] |
| Metal / TFR (Ω/sq) | – | – | – | – | – | – | 100 / 300 / 700 **inf** | 100 / 300 / 700 **inf** |
| Typical min W (µm) | 1.0 | 0.35–0.5 | 0.4 | 0.4 | 0.4 | 0.4 | TFR ≈0.1–0.2 **inf** | ≈0.1 **inf** |
| A_R (%·µm) | 0.5–5 [R1] (all nodes; HiR poly typically 1–3 %·µm **inf**) | | | | | | TFR: "variation limits area scaling" [R7] | |

Consequence for neuromorphic leak/τ: at ≤16 nm, large-value (GΩ) resistors are infeasible; τ must come from sub-threshold/leakage-controlled currents or switched-cap/digital.

---

## 9. Published neuron circuit areas by node

| Design (node) | Area per neuron | What's included | Source |
|---|---|---|---|
| DYNAP-SE DPI neuron (180 nm) | 1188 µm² | analog AdEx-like DPI neuron (Table I of Rubino) | [R13] |
| ROLLS (180 nm) | ≈0.2 mm² chip-share (51.4 mm² / 256 neurons) | neuron + 128k plastic synapses + periphery | INI ROLLS page [R26] |
| DYNAP-SE2 (180 nm) | 98 mm² chip, 1024 neurons → ≈0.1 mm² chip-share | everything incl. CAM synapses, routers | [R27] |
| 180 nm analog LIF (survey entry) | 472 µm² | neuron only | [R28] Table |
| Joubert et al. 2012 (ST 65 nm) | 120 µm² | analog LIF core + comparator (membrane cap included) | [R29] |
| BrainScaleS-2 / HICANN-DLS LIF (65 nm) | 2352 µm² | full LIF neuron incl. Cmem, synaptic input, readout, local bias storage | Aamir et al. TCAS-I 2018 [R30] |
| 65 nm analog neuron (survey entry) | 34 µm² | neuron only | [R28] |
| 55 nm Izhikevich (survey entry) | 85 µm² | neuron only | [R28] |
| TrueNorth (Samsung 28 nm LPP, digital) | ≈366 µm² (core 240×390 µm = 0.094 mm² / 256) | time-multiplexed digital neuron + 64k-synapse SRAM + router share | [R31] |
| ODIN (28 nm FD-SOI, digital) | ≈336 µm² (0.086 mm² / 256) | 256 neurons + 64k synapses + controller | [R32] |
| Braindrop (28 nm FD-SOI, mixed-signal) | ≈159 µm² (0.65 mm² / 4096) | analog soma + synapse/diffuser + digital accumulator/router share | [R33] |
| Tianjic (28 nm, digital) | ≈360 µm² **inf** (14.4 mm² / ~40k neurons) | whole chip share | [R34] |
| Rubino et al. 2019 (28 nm FD-SOI, DYNAP-SEL-class) | ≈20 µm² neuron (excl. caps) + ≈50 µm² MIM (0.5+0.2+0.2 pF at ≈18 fF/µm², stacked over neuron); CAM synapse 3 µm² (vs 128.4 µm² at 180 nm) | analog AdEx neuron; caps on MIM above | [R13] |
| 28 nm (TSMC) LIF, 2024 | 34 µm² (≈5×6 µm) with C_mem = 3.47 fF; 250 mV supply | integration + spike-gen + reset | [R28] |
| Loihi (Intel 14 nm, digital) | ≈400 µm² (core 0.41 mm² / 1024 neurons) | time-multiplexed neuron + synapse SRAM + learning engine share | [R35] |
| Loihi 2 (Intel 4, digital) | ≈26 µm² (core 0.21 mm² / 8192) | same | [R35] |
| SpiNNaker2 (GF 22FDX) | n/a (software neurons; 152 ARM PEs, 103 mm² chip) | – | [R36] |

Not found this session: Indiveri 0.35 µm neuron area, BrainScaleS-2 AdEx (HICANN-X) per-neuron area (structured AdEx, arXiv 1804.01840, larger than the 2352 µm² LIF).

---

## 10. Analog area scaling evidence

1. **Loke (Qualcomm), "AMS Design Challenges in 7 nm CMOS", CICC 2018 / IEEE SSCS SD 2018** [R7]: "AMS area scaling 0.8–0.9× per node vs 0.5× for logic/SRAM"; HKMG poly resistors obsolete; thin-film R variation limits area scaling.
2. **Annema, Nauta, van Langevelde, Tuinhout, "Analog circuits in ultra-deep-submicron CMOS", IEEE JSSC 40(1), 2005** [R8]: key analog transistor area set by noise/mismatch; analog block area "does not become significantly smaller" with scaling; gate-leakage mismatch caps attainable matching.
3. **Design & Reuse, "Mixed-signal IP design challenges in 28 nm and beyond"** [R16]: PLL charge-pump + loop-filter block area *increased* ~10 % moving 40 → 28 nm (poly density rules forcing fragmentation of large-gate-area devices).
4. **Counterpoint — ADC survey analysis** (arXiv 1906.05351, "Data conversion in area-constrained applications: the wireless network-on-chip case") [R37]: from Murmann-survey historical data, "ADC area scaling has been alive and well … for both matching- and noise-limited ADCs", attributed to the shift to capacitor-based (SAR) architectures + digital calibration, not to raw analog device scaling.
5. Pelgrom TWEPP-13 [R1]: mismatch energy A_VT²·C_ox has stayed ≈ constant (~70× kT) across 500 → 28 nm; i.e. for fixed σVT the gate *capacitance* (≈ power, area×C_ox) does not shrink.

---

## References

- [R1] M. Pelgrom, "Mismatch in deep-submicron and the consequences for analog designs," TWEPP-13, Perugia, 2013. https://indico.cern.ch/event/228972/contributions/1539553/attachments/378475/526400/TWEPP24sept2013Print.pdf (incl. Wils/Tuinhout CMOS65 A_VT = 3.5 mV·µm; A_VT = 1 mV·µm/nm; A_β = 1–2 %·µm; A_R = 0.5–5 %·µm; A_C = 0.3 %·√fF). Also M. Pelgrom et al., JSSC 24(5), 1989, 1433.
- [R2] P. Kinget, PhD thesis Ch. 3 (KU Leuven) https://www.ee.columbia.edu/~kinget/papers_files/chapter3.pdf (A_VT vs t_ox fit 0.5 mV·µm/nm + 3.4 mV·µm, ≥0.5 µm processes; 0.7 µm: A_VT = 13 mV·µm, C_ox = 2 fF/µm²). See also P. Kinget, "Device mismatch and tradeoffs in the design of analog circuits," JSSC 40(6), 2005.
- [R3] "40 % Vt mismatch reduction with HK-MG due to T_inv scaling" — search result citing IEEE/IBM mismatch work; e.g. https://researcher.watson.ibm.com/publications/analysis-and-modeling-of-threshold-voltage-mismatch-for-cmos-at-65-nm-and-beyond
- [R4] SISPAD 2015 (TU Wien), 14 nm FinFET metal-grain mismatch: A_VT 1.07–1.25 mV·µm; 1st-gen 2.08 mV·µm. https://in4.iue.tuwien.ac.at/pdfs/sispad2015/SISPAD_2015_341-344.pdf
- [R5] "Comprehensive study of effective current variability … 14 nm multi-fin SOI FinFETs" (A_VT 1.4 nMOS / 0.7 pMOS). https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........32e6047a13b712382d3a6925c0068ab4
- [R6] WikiChip Fuse, "IEDM 2017: GlobalFoundries 7nm process" (~30 % lower mismatch vs 14 nm). https://fuse.wikichip.org/news/641/iedm-2017-globalfoundries-7nm-process-cobalt-euv/3
- [R7] A. Loke, "AMS Design Challenges in 7nm CMOS," IEEE SSCS San Diego / CICC 2018. https://ewh.ieee.org/r6/san_diego/sscs/events/slides/2018_05_23_AMSDesignChallengesIn7nmCMOS_AlvinLoke.pdf
- [R8] A.-J. Annema et al., "Analog circuits in ultra-deep-submicron CMOS," IEEE JSSC 40(1), 132–143, 2005. https://ris.utwente.nl/ws/files/6679365/01374997.pdf
- [R9] K. Mistry et al., "A 45 nm logic technology with high-k + metal gate…," IEDM 2007 (J_g reduced >25× NMOS, ~1000× PMOS vs 65 nm SiON) — mem.
- [R10] NIST/Zeitzoff 2005 (ITRS LOP J_g limit 0.81 A/cm² at 1 V for 100/70 nm). https://www.nist.gov/document/zeitzoff2005pdf
- [R11] ITRS 2003/2005/2007 PIDS chapters (HP/LOP/LSTP I_sd,leak, EOT, J_g tables). https://www.semiconductors.org/wp-content/uploads/2018/08/2005PIDS.pdf
- [R12] C.-H. Jan et al., "A 22nm SoC platform technology featuring 3-D tri-gate and high-k/metal gate…," IEDM 2012 (HP/SP/ULP + HV IO transistors; I_off ≈100 nA / 1 nA / 15–30 pA per µm) — mem.
- [R13] A. Rubino, M. Payvand, G. Indiveri, "Ultra-low power silicon neuron circuit for extreme-edge neuromorphic intelligence" / "Scaling mixed-signal neuromorphic processors to 28 nm FD-SOI technologies," BioCAS 2019, arXiv:1908.07411. https://ar5iv.labs.arxiv.org/html/1908.07411
- [R14] US Patent 9812457 "Ultra high density integrated composite capacitor" (SiN MIM 1–2 fF/µm²; composite 18.5 fF/µm² @65 nm, 23.4 @40 nm; 4-plate MIM >100). https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9812457
- [R15] "A high density cylinder-type MIM capacitor integrated with advanced 28 nm logic HKMG," https://aminer.org/pub/56d8d39bdabfae2eeeb8cdc7 ; [R15b] US patent text (MOM ≈0.78 fF/µm² per layer at 28 nm / 90 nm pitch), search result https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........3074420a28837601e2529b3f2301672d and patent family (e.g. https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10636867).
- [R16] Design & Reuse, "Mixed-Signal IP Design Challenges in 28 nm and Beyond." https://www.design-reuse.com/articles/28591/mixed-signal-ip-design-challenges-in-28-nm-and-beyond.html
- [R17] WikiChip 14 nm / 22 nm / 10 nm pages and Intel 14 nm fact sheet. https://en.wikichip.org/wiki/14_nm_lithography_process , https://en.wikichip.org/w/images/f/ff/14-nm-technology-fact-sheet.pdf , https://fuse.wikichip.org/news/525/iedm-2017-isscc-2018-intels-10nm-switching-to-cobalt-interconnects/6
- [R18] M. Bohr, Intel Technology and Manufacturing Day 2017 (MTr/mm² metric; 45→10 nm densities; 10 nm CPP 54 / MMP 36). https://www.slideshare.net/slideshow/introduction-to-intel-10nm-process-technology/79598618
- [R19] WikiChip N7 (CPP 57/64, MMP 40, SRAM 0.027/0.032, 90–102 MTr/mm²) https://en.wikichip.org/wiki/N7 ; TSMC IEDM 2016 7 nm platform paper; https://fuse.wikichip.org/?p=2408
- [R20] ASAP7 PDK (L. Clark et al., ICCAD 2017): 7.5T, 270 nm cell height. https://asap.asu.edu/wp-content/uploads/sites/47/2021/11/iccad17_asu_asap7_171115c.pdf
- [R21] Nangate/FreePDK45 Open Cell Library NAND2_X1 = 0.798 µm². https://foss-eda-tools.googlesource.com/third_party/freepdk45/+/954b16e2fcd52994e9d3c8b5af35b5f91d261889/Front_End/Doc/Databook/Cells/NAND2_X1_NangateOpenCellLibrary_fast_fast.html
- [R22] WikiChip MTr/mm² page. https://en.wikichip.org/wiki/mtr/mm%C2%B2
- [R23] US Patents 9698061 / 9514998 (poly resistors not easily integrated in RMG FinFET; metal resistors used instead). https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9698061
- [R24] GF180MCU DRM §10.3 HRES poly resistor (min W 1 µm, extra mask). https://gf180mcu-pdk.readthedocs.io/en/latest/physical_verification/design_manual/drm_10_03.html
- [R25] SKY130 P− poly "xhigh" resistor, 2000 Ω/sq, widths 0.35–5.73 µm. https://foss-eda-tools.googlesource.com/skywater-pdk/+/f1d096dac23d8c403296f0731be57fb0a7bb652a/docs/rules/device-details/res_xhigh/index.rst
- [R26] INI ROLLS chip page (180 nm, 51.4 mm², 256 neurons, 128k synapses). https://www.ini.uzh.ch/en/research/groups/ncs/chips/ROLLS.html
- [R27] O. Richter et al., "DYNAP-SE2: a scalable multi-core dynamic neuromorphic asynchronous SNN processor," NCE 2024, arXiv:2310.00564 (180 nm, 98 mm², 1024 neurons).
- [R28] "Analog Spiking Neuron in CMOS 28 nm," arXiv:2408.07734 (34 µm², 3.47 fF, comparison table: 65 nm 34 µm², 55 nm 85 µm², 180 nm 472 µm²). https://arxiv.org/html/2408.07734v1
- [R29] A. Joubert, B. Belhadj, O. Temam, R. Héliot, "Hardware spiking neurons design: analog or digital?", IJCNN 2012 (65 nm analog LIF core+comparator 120 µm²).
- [R30] S. A. Aamir et al., "An accelerated LIF neuronal network array for a large-scale mixed-signal neuromorphic architecture," IEEE TCAS-I 2018, arXiv:1804.01906.
- [R31] F. Akopyan et al., "TrueNorth: design and tool flow…," IEEE TCAD 2015 (core 240×390 µm, 4096 cores, 4.3 cm²). https://redwood.berkeley.edu/wp-content/uploads/2021/08/Akopyan2015.pdf
- [R32] C. Frenkel et al., "A 0.086-mm² 12.7-pJ/SOP 64k-synapse 256-neuron online-learning digital spiking neuromorphic processor in 28 nm CMOS," IEEE TBioCAS 2019, arXiv:1804.07858.
- [R33] A. Neckar et al., "Braindrop: a mixed-signal neuromorphic architecture…," Proc. IEEE 107(1), 2019 (28 nm FD-SOI, 4096 neurons, 0.65 mm²). https://compneuro.uwaterloo.ca/files/publications/neckar.2019.pdf
- [R34] J. Pei et al., "Towards artificial general intelligence with hybrid Tianjic chip architecture," Nature 572, 2019 (28 nm, 156 cores, ~40k neurons, 3.8×3.8 mm).
- [R35] M. Davies et al., "Loihi," IEEE Micro 2018 (14 nm, 60 mm², 128 cores × 1024 neurons); Loihi 2 core 0.21 mm²/8192 neurons (Intel 4). https://en.wikichip.org/wiki/intel/loihi_2
- [R36] SpiNNaker2 (GF 22FDX, 152 PEs, 103 mm²), arXiv:2103.08392.
- [R37] "Data Conversion in Area-Constrained Applications: the Wireless Network-on-Chip Case," arXiv:1906.05351.

### Confidence summary
High (directly read this session): A_VT 65 nm (3.5), 14 nm FinFET (1.07–2.08; 1.4/0.7), Pelgrom rules (A_VT/nm, A_β, A_R, A_C), 7 nm pitches/SRAM/density, Intel 14/22/10 pitches & SRAM, Rubino 28 nm areas/MIM density, Joubert 120 µm², Aamir 2352 µm², TrueNorth/Loihi/ODIN/Braindrop areas, SKY130/GF180 resistors, Loke's 0.8–0.9×/node and "HKMG poly resistor obsolete".
Medium (mem): TSMC/Intel SRAM sizes for 65–28 nm, Intel 22 SoC I_off flavours, HKMG J_g reduction, Intel SuperMIM densities.
Low (inf): IO A_VT, EOT/J_g ranges per node, MOM densities, I_off for non-Intel flavours, NAND2/DFF areas and MTr/mm² for ≥28 nm, FinFET TFR sheet resistance.
