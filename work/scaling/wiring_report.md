# Shared-bias wiring area study (final GDS, read-only)

Source: `gds/tt_um_basilwright0_analog_neurons.gds` (branch analysis/scaling @ fdcf2ad), tile 346.64 x 325.36 = 112,783 um^2.
Scripts (this directory): `analyze.py` (all numbers below), `tables.py` + `mkreport.py` (this file), `peek3.py` (layers under the
column band), `peek4.py` (channel track counts, top-level Metal3 over one slot), `b1peek.py`, `inv.py`, `extract.py` (first pass,
superseded by analyze.py). CSVs: `instances.csv`, `nets_top.csv`, `channels.csv`, `slot_bands.csv`, `cell_pins.csv`, `b1.csv`;
`results.json`.

## Method and limits
* **Top-level wiring by net:** KLayout `LayoutToNetlist` on the top cell's **own** shapes only (Metal1-4 and Via1-3; no subcells),
  connectivity M1-V1-M2-V2-M3-V3-M4. Clusters get their names from text seeds at the centre of every wire in
  `layout/top/work/routes.json` (the router output committed with this GDS). Result: 0 shorts, 0 multi-named clusters, every routed
  net found, and the per-net areas sum exactly to the top cell's own metal (M1 225 + M2 2,628 + M3 5,525 + M4 8,184 = 16,562 um^2).
  Areas are merged per layer per net and then summed over layers, so a via-stacked spot counts once per layer. Fixed geometry from
  `geom.py` (array row-band tracks, column-bottom stubs, power) is included because it is connected to a seeded wire.
* **Length:** sum of routes.json segment lengths (centrelines; overlaps at joints double-count by a few %). Cross-check
  area/0.28 is 2-8 % higher because of via pads. All routed signal wires are 0.28 um wide (router rule); pitch 0.56 um.
* **Track-area** = (drawn metal area clipped to the channel / 0.28) x 0.56 pitch, i.e. length x pitch, summed over M2/M3/M4.
* **Sinks:** from `layout/top/config.py nets()`. Column nets reach the 15 array slots **by abutment** (Metal2 column lines through
  the slot cells); the top-level route touches only the 4 column-bottom stubs + D1 + AdEx (+ tau cells for vbn_leak).
* Not measured: bias distribution inside D1, AdEx, R1 and inside each slot apart from the column band.
* Classes: **bias** = vbp_syn, el, vbn_leak, vsrc, vbp_st, vbn_prb, vbn_ref, vreset, vbn_ax, vbp_w, aux0/aux2 (tau-trim outputs),
  aux3 (= B1 vth_cmp), vth_ref / vreset_src / ib_r1. **b1code** = C1 -> B1 DAC codes i0-i4_b0..4, r0-r2_b0..4, v0_c0..5 and the modes
  ua0_s0/s1/stim/int, bias_en, ib_x2. **trimcode** = cfg_out[7..42, 63..70] (VTH / D1 plateau / tau trim nibbles, C1 -> slots / D1 /
  tau cells). Not present as separate top-level nets: vth_cmp (rides on aux3), iint, vsp/vsn/vglp/vgln (stay inside B1; no
  top-level shapes).

## 1. Top-level instances (bbox from the GDS, neuron names via floorplan slot_map() as in render_labeled.py)
| inst | cell | role | x0 | y0 | x1 | y1 | area |
|---|---|---|---|---|---|---|---|
| ax | adex_a1 | ADEX neuron (A1) | 129.06 | 139.98 | 167.1 | 213.02 | 2778.4 |
| b1 | bias_b1 | B1 bias generator | 103.05 | 12.5 | 345.0 | 126.5 | 27582.3 |
| ctrl | neuron_ctrl | C1 control macro (neuron_ctrl) | 170.0 | 151.0 | 336.0 | 317.0 | 27556.0 |
| d1 | dend_d1 | D1 dendrite neuron | 7.95 | 11.98 | 77.99 | 116.02 | 7287.0 |
| r1 | r1_ua1 | R1 readout corner | 261.98 | 0.0 | 302.02 | 54.02 | 2163.0 |
| s00 | slot_ref | neuron REF | 7.98 | 139.98 | 36.02 | 185.76 | 1283.7 |
| s01 | slot_ah_h | neuron H1 | 35.98 | 139.98 | 64.02 | 185.76 | 1283.7 |
| s02 | slot_ah_p | neuron P3 | 63.98 | 139.98 | 92.02 | 185.76 | 1283.7 |
| s10 | slot_ah_p | neuron P2 | 7.98 | 185.72 | 36.02 | 231.5 | 1283.7 |
| s11 | slot_ah_h | neuron H2 | 35.98 | 185.72 | 64.02 | 231.5 | 1283.7 |
| s12 | slot_ah_h | neuron H3 | 63.98 | 185.72 | 92.02 | 231.5 | 1283.7 |
| s13 | slot_cmp_h | neuron CMP | 91.98 | 139.98 | 120.02 | 231.5 | 2566.2 |
| s20 | cslot_ah | neuron S1 | 7.98 | 231.46 | 36.02 | 260.92 | 826.1 |
| s21 | cslot_ah | neuron S2 | 35.98 | 231.46 | 64.02 | 260.92 | 826.1 |
| s22 | cslot_ah | neuron S3 | 63.98 | 231.46 | 92.02 | 260.92 | 826.1 |
| s23 | cslot_ah_f | neuron F1 | 91.98 | 231.46 | 120.02 | 260.92 | 826.1 |
| s30 | czslot_ah_f | neuron F2 | 7.98 | 260.88 | 36.02 | 295.21 | 962.6 |
| s31 | czslot_ah_f | neuron F3 | 35.98 | 260.88 | 64.02 | 295.21 | 962.6 |
| s32 | czslot_ah_50 | neuron AH50 | 63.98 | 260.88 | 92.02 | 295.21 | 962.6 |
| s33 | czslot_ah_400 | neuron AH400 | 91.98 | 260.88 | 120.02 | 295.21 | 962.6 |
| tau0 | trim_tau4 | tau trim TE0 (col 0, P2) | 7.98 | 117.98 | 45.02 | 129.82 | 438.6 |
| tau2 | trim_tau4 | tau trim TE2 (col 2, P3) | 63.98 | 117.98 | 101.02 | 129.82 | 438.6 |

Plus 28 std cells (8 tieh + fillties under uio_oe, glue rows in CH_MID east): 415 um^2. Channels are floorplan reservations, not cells.

## 2. Top-level wiring per bias net (GDS-extracted, um^2 / um)
No Metal1 or Metal5 on any bias net. vth_ref, vreset_src, ib_r1 (B1 -> R1) are abutting pins: **0 um^2** top-level metal.

| net | metal2_um2 | metal3_um2 | metal4_um2 | metal_um2 | via2 | via3 | route_len_um | wire_widths | n_logical_sinks | blocks_on_net |
|---|---|---|---|---|---|---|---|---|---|---|
| aux0 | 3.12 | 4.38 | 0.0 | 7.5 | 2 | 0 | 24.6 | 0.28 | 4 | s00 s10 s20 s30 tau0 |
| aux2 | 3.12 | 4.38 | 0.0 | 7.5 | 2 | 0 | 24.6 | 0.28 | 4 | s02 s12 s22 s32 tau2 |
| aux3 | 3.56 | 2.83 | 0.0 | 6.4 | 1 | 0 | 21.1 | 0.28 | 3 | b1 s13 s23 s33 |
| el | 11.21 | 29.86 | 4.18 | 45.25 | 11 | 2 | 154.0 | 0.28 | 17 | ax b1 d1 15 slots |
| vbn_ax | 1.75 | 16.79 | 5.62 | 24.16 | 5 | 4 | 81.2 | 0.28 | 1 | b1 d1 |
| vbn_leak | 13.22 | 32.69 | 5.62 | 51.53 | 12 | 4 | 175.7 | 0.28 | 19 | ax b1 d1 15 slots tau0 tau2 |
| vbn_prb | 10.43 | 30.02 | 4.68 | 45.13 | 9 | 2 | 155.3 | 0.28 | 17 | ax b1 d1 15 slots |
| vbn_ref | 7.32 | 30.53 | 6.53 | 44.38 | 10 | 2 | 149.7 | 0.28 | 17 | ax b1 d1 15 slots |
| vbp_st | 11.15 | 29.67 | 3.98 | 44.8 | 11 | 2 | 152.9 | 0.28 | 17 | ax b1 d1 15 slots |
| vbp_syn | 9.63 | 32.56 | 4.42 | 46.61 | 7 | 2 | 160.3 | 0.28 | 17 | ax b1 d1 15 slots |
| vbp_w | 4.07 | 4.1 | 0.0 | 8.16 | 5 | 0 | 23.7 | 0.28 | 1 | ax b1 |
| vreset | 8.82 | 65.38 | 31.59 | 105.79 | 9 | 6 | 371.4 | 0.28 | 17 | ax d1 r1 15 slots |
| vsrc | 11.38 | 72.89 | 31.23 | 115.5 | 11 | 9 | 405.4 | 0.28 | 17 | ax d1 r1 15 slots |

**Bias total (13 nets): 552.7 um^2 drawn metal (M2 98.8, M3 356.1, M4 97.9), 95 via2 + 33 via3, 1,900 um of 0.28 um wire.**
* B1-sourced (el, vbn_leak, vbn_prb, vbn_ref, vbp_st, vbp_syn, vbn_ax, vbp_w, aux3/vth_cmp): 316 um^2, 1,074 um.
* R1-sourced vsrc + vreset (run from R1 at x~277-296 west over B1 on Metal4 and along CH_MID): 221 um^2, 777 um (40 % of all bias metal).
* tau-trim outputs aux0/aux2: 15 um^2, 49 um.

### C1 -> B1 code / mode buses (52 nets, each point-to-point, 1 sink), grouped
| group | nets | metal2_um2 | metal3_um2 | metal4_um2 | metal_um2 | via2 | via3 | route_len_um |
|---|---|---|---|---|---|---|---|---|
| modes | 6 | 42.9 | 30.6 | 0.0 | 73.3 | 16.0 | 0.0 | 233.3 |
| i0 | 5 | 36.5 | 49.8 | 4.8 | 90.9 | 19.0 | 2.0 | 303.4 |
| i1 | 5 | 34.2 | 27.8 | 20.0 | 81.9 | 15.0 | 6.0 | 278.9 |
| i2 | 5 | 35.3 | 10.9 | 0.0 | 46.3 | 11.0 | 0.0 | 148.2 |
| i3 | 5 | 35.6 | 23.8 | 0.0 | 59.5 | 13.0 | 0.0 | 195.4 |
| i4 | 5 | 36.0 | 32.4 | 0.0 | 68.5 | 15.0 | 0.0 | 223.4 |
| r0 | 5 | 36.5 | 92.9 | 6.0 | 135.4 | 19.0 | 2.0 | 456.8 |
| r1 | 5 | 35.5 | 70.9 | 9.3 | 115.6 | 15.0 | 2.0 | 391.8 |
| r2 | 5 | 36.2 | 94.2 | 11.7 | 142.1 | 17.0 | 4.0 | 490.3 |
| v0_c* | 6 | 42.5 | 17.4 | 0.0 | 59.9 | 14.0 | 0.0 | 189.9 |

**Code-bus total: 873.2 um^2 (M2 370.4, M3 450.9, M4 51.8), 154 via2 + 16 via3, 2,911 um.** 94 % of it lies in CH_MID.
Inside B1 the same 52 pin-nets use another **1,930 um^2** of B1's own routing (section 5). Per-net rows: `nets_top.csv`.

Other classes for scale (top-level metal): trim codes (40 nets) 3,628 um^2 / 9,399 um; other digital (79 nets: TT pins, spk, rt_out,
probe selects, glue) 4,784 um^2; abus + ua[0] 190 um^2; power 6,511 um^2 (mostly M4 stripes).

## 3. Routing channels (floorplan CHANNELS, metal clipped to each box; um^2)
| channel | box area | bias nets | bias metal | bias track-area | B1-code nets | B1-code metal | B1-code track-area | trim metal | other digital | abus | bias share of signal metal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CH_BIAS (8,130.3)-(120,139.7) 112 x 9.4 | 1,053 | 12 | 306.3 | 612 | 0 | 0 | 0 | 2.7 | 19.3 | 31.9 | **85 %** |
| CH_MIDW (120.5,127)-(167.5,139.5) | 588 | 11 | 68.5 | 137 | 0 | 0 | 0 | 93.5 | 61.2 | 18.0 | 28 % |
| CH_MID (167.5,127)-(344.5,150.5) | 4,160 | 2 (vsrc, vreset) | 69.5 | 139 | 52 | 824.2 | 1,648 | 173.6 | 470.2 | 32.3 | 4.4 % (B1 code **52.5 %**) |
| CH_BOT, CH_NAE, CH_ROW, CH_TOP_A, CH_TOP_M | 10,479 | 0 | 0 | 0 | 0 | 0 | 0 | 1,515 | 1,383 | 0 | 0 % |
| outside channels (over blocks / gaps) | - | 13 | 108.4 (76 on M4) | 217 | 52 | 48.9 | 98 | 1,842 | 2,844 | 108 | 2 % |

Track view (routes.json, horizontal Metal3 / vertical Metal2 clipped to the box):
* CH_BIAS: bias M3 horizontals 787 um = **7.0 full-width track equivalents** of 16 available (all nets: 874 um = 7.8); bias M2
  verticals 228 um (46 drops). Bias M3 track-area 787 x 0.56 = 441 um^2 (+128 um^2 M2). Without the shared bias the channel would
  carry only abus + 2 digital M4 crossings + a few trim stubs, i.e. **~90 % of the 1,053 um^2 (~900-1,000 um^2, 9.4 um of array
  height x 112 um) is attributable to bias distribution**, plus the 3.8 um strip between B1's top (y 126.5) and the channel
  (counted under "outside").
* CH_MIDW: bias 189 um of M3 (11 nets, ~4 track equivalents of 22) + 47 um M2; ~28 % of its signal metal (~165 um^2 of its 588).
* CH_MID: bias = vsrc/vreset only, 213 um of M3. The B1 code bus is the dominant user: 824 um^2 metal, 1,648 um^2 track-area
  (~40 % of the 4,160 um^2 box; 52.5 % of its signal metal; M2 verticals at the macro S edge / B1 top plus M3 horizontals).

## 4. Inside the neuron slots: column-line band (GDS, every slot cell)
All 9 slot cells (tall, compact, CMP double) have the identical band: **12 Metal2 column lines, x 18.90-27.10 = 8.20 um wide**,
lines 0.30 um wide (vdd 0.60), centre pitch **0.70 um** (0.80 either side of vdd); 8.20/12 = 0.683 um average (the "0.68 um pitch"
of the MIL-95 review). Order west -> east:

`vbp_syn | vdd | el | aux | vbn_leak | vsrc | vbp_st | vbn_prb | vbn_ref | en | vreset | abus`

* **bias (9):** vbp_syn, el, aux (= tau-trim out in col 0/2, vth_cmp in col 3, floating in col 1), vbn_leak, vsrc, vbp_st, vbn_prb, vbn_ref, vreset
* power (1): vdd; digital (1): en (column probe enable); analog probe bus (1): abus.
* No sel / sb / spk / trim on column lines: those are the 19 Metal3 **row-band** tracks (rt_out x4, rsel, sub, sub_b, 4 spk lanes,
  8 trim bits; 0.56 pitch, 10.36 um tall), drawn **at the top level** over the slots. The row band carries **zero bias** lines.

| cell (slots) | H | slot area | band footprint (8.2 x H) | share | col-line M2 metal | bias share of band (9/12) |
|---|---|---|---|---|---|---|
| cslot_ah (S1-S3), cslot_ah_f (F1) | 29.42 | 823.8 | 241.2 | 29.3 % | 114.7 | 180.9 (22.0 % of slot) |
| czslot_ah_f/_50/_400 (F2, F3, AH50, AH400) | 34.29 | 960.1 | 281.2 | 29.3 % | 133.7 | 210.9 |
| slot_ah_h/_p, slot_ref (H1-3, P2-3, REF) | 45.74 | 1,280.7 | 375.1 | 29.3 % | 178.4 | 281.3 |
| slot_cmp_h (CMP, double) | 91.48 | 2,561.4 | 750.1 | 29.3 % | 356.8 | 562.6 |

Verification vs MIL-95 (S slot: band 159 um^2 = 18 % of 874 um^2; M3 row band 82 um^2): the final S cell is 28 x 29.42 = 824 um^2, not
874. 12 lines / 8.2 um confirmed. The band over the full cell height is 241 um^2 (29 %); 159 um^2 matches the band **outside the
row band** (8.2 x (29.42 - 10.36) = 156 um^2) -- probably what MIL-95 measured. Top-level Metal3 over slot S2 = **80.2 um^2**
(confirms the 82 um^2 row-band figure; it is all digital).
Caveat: the band is not an exclusive keep-out. Under the S band there are 65.5 um^2 of active (COMP), 52 um^2 poly, 64 um^2 Metal1
and n-well; the slot generator places the membrane cap / devices under the lines (only Metal2 is consumed). So dropping 9 bias lines
is a Metal2 routing-resource gain plus whatever compaction it enables, not 181 um^2 of silicon per S slot.

Array totals: band 8.2 x 155.19 (array height) x 4 columns = 5,090 um^2 footprint (4.5 % of tile), of which 9/12 = 3,818 um^2 is
bias tracks; bias column-line metal 9 x 0.30 x 155.19 x 4 = 1,676 um^2 Metal2.

## 5. B1 internals (bias_b1, 242 x 114.5, frame 24,909 um^2 after notches)
B1 cell's own shapes (its top-level routing): **M1 3.0 + M2 1,705.7 + M3 2,110.6 = 3,819 um^2**, 19 via1, 810 via2
(MIL-133: 3,884 um^2 at an older revision, -1.7 %). Split by the B1 pin each own-shape cluster connects to (L2N on B1's own shapes,
its 68 Metal3 pin labels as seeds): **code/mode buses 1,930 um^2 (50.5 %)**, bias outputs 656 (17 %), internal no-pin nets 691 (18 %),
vdd/vss 456 (12 %), ua0 / ua0_stim_out 86. Leaf bboxes cover 16,916 um^2; **7,993 um^2 (32 % of the frame) lies between leaves**
(routing + white space). Per-pin-net B1 routing areas: `results.json` b1.per_pin_net.

Leaf cells (bbox um^2, `b1.csv`): bias_ladder 2,897; bias_vi 2,461; bias_master 1,998; vdacr_vt 1,293; bias_rails 1,171; vdacr_el 852;
idac_p 3 x 822; idac_n 2 x 815; vdacr_vc 779; vdacr_vr 766; **receivers rx_n4 173.3, rx_n2 104.2, rx_p24 91.6, rx_p05 2 x 82.4,
rx_n1 69.7 = 603.6 um^2 total**.

## 6. Bias pins per cell (pin labels in the GDS; full lists in `cell_pins.csv`)
| cell | instances | bias pins |
|---|---|---|
| cslot_ah, cslot_ah_f, czslot_ah_f/_50/_400, slot_ah_h, slot_ah_p, slot_cmp_h, slot_ref | all 15 slots | vbp_syn el aux vbn_leak vsrc vbp_st vbn_prb vbn_ref vreset (9, Metal2 column lines) |
| adex_a1 | ADEX | el vbn_leak vbn_prb vbn_ref vbp_st vbp_syn vbp_w vreset vsrc (9) |
| dend_d1 | D1 | el vbn_ax vbn_leak vbn_prb vbn_ref vbp_st vbp_syn vreset vsrc vsrcp (10) |
| trim_tau4 | TE0, TE2 | vbn_leak (in), aux (out) |
| r1_corner (in r1_ua1) | R1 | vrin (= vreset_src), ibias (= ib_r1), vth_ref in; vreset, vsrc out |
| bias_b1 | B1 | outputs el vbn_leak vbn_prb vbn_ref vbp_st vbp_syn vbp_w vbn_ax vth_cmp vth_ref vreset_src ib_r1 (12) + 52 code/mode inputs |

## Summary: what local hard-wired bias would remove
| item | area | basis |
|---|---|---|
| top-level bias wiring (13 nets) | 553 um^2 metal, 1,900 um wire, 128 vias | GDS L2N, exact |
| CH_BIAS channel (bias-dominated) | ~900-1,050 um^2 footprint (9.4 um x 112 um) | 85 % of its signal metal is bias |
| CH_MIDW bias share | ~165 um^2 of 588 | 28 % of signal metal |
| column band, bias lines | 9 of 12 lines = 6.15 of 8.2 um per column; 3,818 um^2 footprint over the array (181 um^2 per S slot) | geometric; devices sit under it, so the real silicon saving is smaller (only M2 is consumed) |
| B1 bias-output routing inside B1 | 656 um^2 metal | L2N on B1 own shapes |
| if the DACs also go: C1 -> B1 code buses | 873 um^2 top metal, 1,648 um^2 track-area (40 % of CH_MID's 4,160 um^2) + 1,930 um^2 inside B1 | exact metal; track-area = length x 0.56 |

Uncertainty: metal areas and lengths are exact for the drawn GDS (+-1 % for via-pad / joint overlap). "Footprint" and "track-area"
are geometric proxies (+-20 %): channel heights are also set by DRC spacing to block frames, power and the row-0 escape, and the
column band shares silicon with devices underneath.
