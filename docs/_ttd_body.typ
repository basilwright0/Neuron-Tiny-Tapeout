= How it works
The #strong[Analog Neuron Test Bench] is a mixed-signal neuromorphic test chip on an analog 1 × 2 tile (gf180mcuD, 3.3 V).
It integrates 16 analog spiking neurons, a bit-exact digital LIF reference neuron, a programmable bias generator and a
buffered probe readout. The goal is to measure effects that simulation does not capture well --- device mismatch and its
spatial gradients, drift, hold-node leakage, noise, real parasitic capacitance and temperature --- against a software
reference model, and to measure what per-neuron configurability buys in accuracy.

#figure(image("images/layout.png"),
  caption: [
    Chip layout
  ]
)

== Blocks
#figure(
  align(center)[#table(
    columns: (50%, 50%),
    align: (auto,auto,),
    table.header([Block], [Description],),
    table.hline(),
    [Neuron array (4 × 4 slots)], [Axon-hillock LIF neurons with a 200 fF membrane, leak OTA, refractory period, two input synapses (stimulus A and B), hold switch, membrane reset and an in-cell probe follower. Four groups (M2: two rows of trimmed slots, two compact rows): #strong[S] (shared biases, ×3), #strong[F] (leak set by geometry, τ\_F = 2 τ\_S, ×3), #strong[H] (shared biases plus a 4-bit threshold trim, ×3) and #strong[P] (threshold trim plus a 4-bit leak-τ trim, ×2). Single variants: #strong[CMP] (comparator-based LIF with a threshold trim, double-height slot), #strong[AH50] and #strong[AH400] (50 fF and \~470 fF membranes) and #strong[REF] (probe of the resting-potential line, for calibration).],
    [AdEx (channel 3)], [Adaptive exponential integrate-and-fire neuron with a programmable adaptation current (`vbp_w`).],
    [D1 dendrite (channel 13)], [Soma plus two dendritic subunits with an all-or-none plateau nonlinearity. Star or chain topology; clustered or distributed stimulus.],
    [Digital LIF], [12-bit bit-serial LIF in the control block. It is clocked by `clk` and performs one update per `ui[7]` tick, reproducing the software model exactly.],
    [B1 bias generator], [Takes its reference current from `ua[0]` or an internal reference. Five 5-bit current DACs, three 5-bit voltage DACs and a 6-bit threshold DAC. The `ua[0]` current sets the operating speed, S = 10--1000× biological real time.],
    [R1 readout], [Buffers one selected node (membrane, adaptation or dendrite) onto `ua[1]` with a 400 µA source follower. It also holds the reset-voltage and detector-rail buffers.],
    [Control block], [Synthesized digital macro: 3-wire configuration port, 24 bytes of write-only latches, probe decoder and the digital LIF.],
    [R2 additions], [Bay column (S4 and AH50B on spike channels 16--17, E1 probe-only) and the E2 leakage cell; see #link(<r2-additions>)[R2 additions];.],
  )]
  , kind: table
  )

All spike outputs (channels 0--15, plus 16--17 via OUT\_BANK) are plain digital levels on `uo[7:0]` and `uio[7:0]`. Spike timing and counting, stimulus
sequencing and the LIF tick are handled off-chip by the demo board's RP2040/RP2350 (PIO).

= Pinout
#figure(
  align(center)[#table(
    columns: (50%, 50%),
    align: (auto,auto,),
    table.header([Pin], [Function],),
    table.hline(),
    [ui\[0\]], [CFG\_SCK: configuration shift clock (rising edge)],
    [ui\[1\]], [CFG\_DATA: configuration serial data, MSB first],
    [ui\[2\]], [CFG\_LOAD: configuration latch strobe (high = write)],
    [ui\[3\]], [Stimulus A (`rt_out[0]`); digital-LIF event source 0],
    [ui\[4\]], [Stimulus B (`rt_out[1]`); digital-LIF event source 1],
    [ui\[5\]], [Hold (`rt_out[2]`)],
    [ui\[6\]], [Membrane reset (`rt_out[3]`)],
    [ui\[7\]], [Digital-LIF tick (one update per rising edge)],
    [uo\[7:0\]], [OUT\_BANK = 0 (reset): spikes of analog channels 0--7; OUT\_BANK = 1: channels 16--23 (16 = S4, 17 = AH50B; uo\[7:2\] read 0)],
    [uio\[5:0\]], [Spikes of analog channels 8--13],
    [uio\[6\]], [OUT\_MUX = 0: digital-LIF spike; OUT\_MUX = 1: channel 14],
    [uio\[7\]], [OUT\_MUX = 0: configuration echo (shift-register MSB); OUT\_MUX = 1: channel 15],
    [ua\[0\]], [Bias reference current input (EXT ÷1 or ÷16), stimulus input, or internal-reference monitor],
    [ua\[1\]], [Buffered analog probe output],
  )]
  , kind: table
  )

All `uio` pins are outputs (`uio_oe` tied high). `uio_in`, `ena` and `ua[2..5]` are not used.

#strong[Spike channels]

#figure(
  align(center)[#table(
    columns: (25%, 25%, 25%, 25%),
    align: (auto,auto,auto,auto,),
    table.header([Channel], [Neuron], [Channel], [Neuron],),
    table.hline(),
    [0, 4, 8], [S1, S2, S3], [7, 11], [P2, P3],
    [1, 5, 9], [F1, F2, F3], [12], [CMP],
    [2, 6, 10], [H1, H2, H3], [13], [D1],
    [3], [AdEx], [14, 15], [AH50, AH400],
    [16, 17], [S4, AH50B (bay, OUT\_BANK = 1)], [18--23], [none (tied low; E1 is probe-only)],
  )]
  , kind: table
  )

#strong[Probe select:] PROBE SEL equals the spike channel for every neuron except two. SEL = 4 shows CMP's membrane and
SEL = 12 shows S2's (CMP and S2 swapped array positions after the control block was frozen). SEL 16--18 (PROBE\[7\] = 1)
probe the bay neurons; see #link(<r2-additions>)[R2 additions];.

= Register map (summary)
The full map, timing and bit packing are in #link("regmap.md")[`docs/regmap.md`];.

- #strong[Write protocol:] shift a 13-bit frame `{ADDR[4:0], DATA[7:0]}` MSB first on SCK/DATA, then pulse LOAD high
  for at least 50 ns. Only the last 13 bits before LOAD count. There is no read-back. With OUT\_MUX = 0, `uio[7]`
  echoes the shift register 13 SCK edges later as a link check. The port works with `clk` stopped. `rst_n` low clears
  every byte to 0, which turns everything off.

#figure(
  align(center)[#table(
    columns: (33.33%, 33.33%, 33.33%),
    align: (auto,auto,auto,),
    table.header([Address], [Name], [Contents],),
    table.hline(),
    [0x00--0x04], [IDAC], [Eight 5-bit DAC codes (leak, refractory, synapse, D1 axial, AdEx adaptation, EL, V\_reset, CMP threshold), packed as a 40-bit word, LSB first],
    [0x05], [VDAC], [6-bit threshold reference `vth_ref`],
    [0x06], [ANA], [GRP\_EN \[3:0\] (bit 0 E2 leakage reset, bit 1 E1 bias enable, bit 2 E2 node-B mid clamp, bit 3 E3 synaptic-weight enable), D1 plateau / chain / stimulus-B steering, BIAS\_EN],
    [0x07], [PROBE], [SEL\[3:0\] and SEL\[4\] = bit 7 (5-bit address; see the note above), SUB (membrane / secondary node / REF; the compact slots S, F, AH50 and AH400 have no secondary-node tap; SUB = 1 at the AH50 / AH400 addresses reads E2), PROBE\_EN],
    [0x08], [MODE], [`ua[0]` mode, OUT\_MUX, IB\_X2 (readout bias ×2), RT\_EN (enables for the `ui[6:3]` pass-throughs)],
    [0x09--0x0E], [LIF], [Digital LIF: enable and source, leak shift and refractory, EL, Vth, Vreset, weight],
    [0x0F--0x16], [TRIM], [4-bit trims: H/P/CMP thresholds, D1 plateau thresholds, P leak-τ],
    [0x17], [OUT], [OUT\_BANK (bit 0): `uo` = channels 0--7 (0) or 16--23 (1); `uio` is unaffected],
    [0x18--0x1F], [---], [Unused; writes are ignored],
  )]
  , kind: table
  )

#strong[P leak-τ trim.] Code c (nibbles 14 and 15) sets that P neuron's leak current to (8 + c)/16 of the S neurons' at the
same leak DAC code, so τ\_P ≈ τ\_S · 16/(8 + c). Code 8 gives τ\_S, code 0 gives 2 τ\_S, and code 15 gives 0.7 τ\_S. On
hot, fast silicon, keep the leak current above about 30 pA per neuron, or the range compresses.

== R2 additions
#strong[Bay neurons] (a column of three compact slots outside the array). The bay taps read the membrane `vm` for any
PROBE\_SUB other than 3 (no `vr` tap); SUB = 3 still selects REF.

#figure(
  align(center)[#table(
    columns: 4,
    align: (auto,auto,auto,auto,),
    table.header([Neuron], [PROBE SEL (PROBE\[7\] = 1)], [Spike channel], [Seen on],),
    table.hline(),
    [S4 (S twin, shared biases)], [16], [16], [`uo[0]` with OUT\_BANK = 1],
    [AH50B (AH50 twin)], [17], [17], [`uo[1]` with OUT\_BANK = 1],
    [E1], [18], [none (probe only)], [`ua[1]` (PROBE SEL 18)],
  )]
  , kind: table
  )

#strong[AH50B] is an axon-hillock LIF with a 50 fF membrane, the same cell as the array AH50 (slot s32, spike channel 14)
on the shared bias lines, with no extra configuration bits.

#strong[E1] is probe-only: its spike pin is open and `spk_in[18]` is tied low, so it has no spike channel (`uo[2]` reads 0
with OUT\_BANK = 1). It is an S neuron with its own local bias leg (a fixed-bias twin of S4, for comparing a local bias against the
shared bias lines). All its currents are ratioed from `vbp_st` (set only by `ua[0]`), EL = Vreset comes from a local
diode stack and its threshold reference from a local diode (docs/r2/e1-fixed-bias.md). GRP\_EN\[1\] = 0 turns the leg off
and parks `vm` at 0 V; GRP\_EN\[1\] = 1 lets it run. PEX at S = 100 (tt/27, ss/0, ff/85): τ\_m 110 / 98 / 147 µs, t\_ref
18 / 8 / 35 µs, Vth − EL 79 / 69 / 97 mV, rheobase ≈ 150 pA; schematic 100-point MC: τ σ 9.6 %, gap σ 19 mV. Full-chip PEX (tt/27, S = 100): EL 1.42 V,
Vth − EL 76 mV, rheobase ≈ 190 pA (the full-chip `vbp_st` sits \~7 mV higher than the block bench's), firing rates
\+7--12 % vs the block. Measure the rheobase quasi-statically: a fast vm ramp picks up \~2.5 fC of detector feedback
just below threshold and reads high (344 pA at 1 mV/µs). If E1 is dropped, the slot holds a plain S neuron and
GRP\_EN\[1\] does nothing.

#strong[E2] is a hold-node leakage cell with two floating \~200 fF nodes (nMOS gate caps). Node A is reset to `vreset`
through one nMOS switch (1/0.5). Node B goes through two stacked switches; GRP\_EN\[2\] selects whether their middle node
is clamped to `vreset` while the cell floats (1) or floats as a plain 2-stack (0). GRP\_EN\[0\] = 1 charges both nodes to
`vreset`; clearing it releases them to droop. Probe addresses (PROBE\_SUB = 1 of array row 3, the AH50 / AH400 slots,
which have no SUB = 1 tap of their own): node A = SEL 11, SUB 1 (PROBE = 0x5B); node B = SEL 15, SUB 1 (PROBE = 0x5F).
PEX (docs/r2/e2-leak.md): with `vreset` held, both nodes droop at the junction-leakage floor (tt/27 −3.3 µV/s,
ff/85 −9 mV/s). Stepping `vreset` to 0 V (R-DAC code 0) after release makes the switch leakage visible: node B with
the clamp off droops \~20--25 % slower than A, and with the clamp on it matches A.

#strong[E3] is a geometry-set synaptic-weight cell: two \~200 fF nodes charged by copies of the array's synapse leg
(`vbp_syn` bias, gated by the stimulus lines `sta` / `stb` = `rt_out[0]` / `[1]`). The weight is set by the layout:
node A has 1 unit leg on sta and 3 unit legs on stb, node B 1 unit on sta and one 3× (6 / 6.4 µm) leg on stb, so a stb
pulse moves each node 3× as far as an sta pulse of the same length. GRP\_EN\[3\] = 1 runs the cell; 0 turns the legs off
and holds both nodes at `vreset`. Probe (PROBE\_SUB = 1 of array row 3, the F2 / F3 slots, which have no SUB = 1 tap):
node A = SEL 8, SUB 1 (PROBE = 0x58); node B = SEL 9, SUB 1 (PROBE = 0x59). PEX tt/27 (`vreset` 1.3 V, `vbp_syn`
2.58 V, 10 µs pulses): sta 223 / 215 mV, stb 646 / 666 mV, ratio 2.89 / 3.10 (A / B); the leg-current ratio is 3.00--3.10
at every corner, Monte Carlo ratio σ ≈ 11 %. The dV ratio holds only while the node stays in its linear range: trim
`vbp_syn` (or the pulse length) per die and temperature so the stb swing stays well below the rail (at ff/85 a 10 µs
pulse saturates the node; at ss/0 use a lower `vbp_syn` code or longer pulses).

GRP\_EN resets to 0: E1 off, E2 nodes floating, E2 clamp off, E3 off (nodes at `vreset`).

= How to test
#strong[Setup:] the demo board's RP2040/RP2350 drives `ui[2:0]`. A 0.1--10 µA current source or SMU drives `ua[0]`, and an
oscilloscope or ADC reads `ua[1]`.

+ Select the project, then pulse `rst_n` low. Everything starts off: all codes 0, BIAS\_EN = 0, probe disabled.
+ #strong[Link check:] with OUT\_MUX = 0, shift a known pattern and confirm it returns on `uio[7]` 13 SCK edges later.
+ #strong[Set the speed:] apply the reference current to `ua[0]`. In EXT ÷1 mode, S = 100 × I (µA): 0.1, 1 and 10 µA give
  S = 10, 100 and 1000. EXT ÷16 mode needs 16× the current for the same S. The internal reference (UA0\_MODE 2 or 3)
  gives S ≈ 100 without an external source.
+ #strong[Program the biases:] with BIAS\_EN = 0, write the DAC codes (IDAC, VDAC), then set BIAS\_EN = 1.
+ #strong[Calibrate] per die and per speed setting:
  + probe REF (PROBE\_SUB = 3) to measure EL;
  + set the threshold code using the REF channel and firing-rate checks;
  + set EL;
  + set the H, P, CMP and D1 trims;
  + #strong[leak code at high speed (S ≥ \~1000):] scale the `vbn_leak` code with S, then correct it so that the
    large-signal behaviour scales, not the small-signal one. Measure the rheobase of an S neuron (the smallest
    stimulus that makes it fire) at S = 100, then at the target S, and adjust the leak code until
    rheo(S) / ((S / 100) · rheo(100)) ≈ 1. Post-layout simulation gives the nominal code × 13/12 at tt, ss and ff
    (ratio 1.03 / 0.98 / 1.03). Do #strong[not] match the leak conductance at rest (the small-signal τ at EL): at ss / 0 °C
    that over-corrects (code 21: no firing at 1.1 × rheobase). Repeat after a large temperature change.
+ #strong[Run the analog neurons:] set RT\_EN, drive stimulus A/B on `ui[3]`/`ui[4]` and count spikes on `uo`/`uio`. Move the
  probe to observe membranes on `ua[1]`.
+ #strong[R2 measurements] (expected values from the PEX benches, docs/r2/e1-fixed-bias.md and docs/r2/e2-leak.md):
  - #strong[E2 droop:] set GRP\_EN\[0\] = 1 for at least 10 µs, then clear it (that is the t = 0 of the droop). Select node A
    (PROBE = 0x1B, then 0x5B, break-before-make), sample `ua[1]` from milliseconds to seconds and take the droop rate as
    the slope dV/dt. Repeat for node B (SEL 15) and compare A against B. With `vreset` held, both droop at the junction
    floor (PEX: tt/27 about −3 µV/s, ff/85 about −9 mV/s; a hot-air gun or oven makes it visible). For the switch
    leakage, step `vreset` to 0 V (R-DAC code 0) right after release: B with GRP\_EN\[2\] = 0 (floating mid) droops
    \~20--25 % slower than A, and with GRP\_EN\[2\] = 1 it matches A. Keep `clk` stopped and avoid other probe or
    configuration activity during the droop.
  - #strong[E1 f--I:] bias `ua[0]` for S = 100 (1 µA), set GRP\_EN\[1\] = 1 and wait \~20 µs (vm settles to EL ≈ 1.40 V).
    Stimulate with the global stimulus lines like the array neurons: sta (A) alone, or sta + stb (fixed weights,
    ≈ 0.37 nA each). E1 has no spike output: probe `vm` at SEL 18 (PROBE\[7\] = 1) and count the sawtooth resets on `ua[1]`. τ\_m: pulse
    sta \~20 µs and fit the decay; t\_ref: the flat reset segment of the sawtooth; gap: the sawtooth peak minus EL
    (read at S = 10, where the probe lag is small). Repeat at S = 10 / 1000 and a second temperature, and compare
    with S4 (SEL 16 / `uo[0]`) and S1--S3 on the same die.
  - #strong[E3 weight ratio:] set GRP\_EN\[3\] = 1 with RT\_EN on for stim A / B, select node A (PROBE = 0x58), pulse stim A
    (`ui[3]`) for a fixed time and read the step on `ua[1]`; reset by clearing and setting GRP\_EN\[3\] (nodes return to
    `vreset`), then pulse stim B (`ui[4]`) for the same time. The ratio of the two steps is the geometric weight
    (design 3). Repeat on node B (0x59). Adjust the pulse length or `vbp_syn` so the larger step stays \< \~0.7 V.
+ #strong[Run the digital LIF:] write the LIF parameters with LIF\_EN = 0, then set LIF\_EN = 1. Drive `clk` and tick `ui[7]`,
  at least 48 clock cycles apart.

== Firmware rules
- #strong[Rewrite the whole configuration after every project enable.] The design is unpowered while deselected.
- #strong[Change the probe in three steps:] disable it (PROBE\_EN = 0 with the old SEL/SUB), change SEL/SUB, then re-enable.
  Wait at least 2.5 µs after re-enabling before sampling `ua[1]` (post-layout 1 % settling into 200 pF: 2.0 µs
  typical, 2.05 µs at ss / 0 °C).
  Enabling or disabling the D1 probe kicks D1's compartments by up to +6 / −8 mV (post-layout, ss / 0 °C; the
  two edges nearly cancel). Switch the D1 probe while D1 is at rest, not mid-measurement.
- #strong[Re-configure, then wait at least 1 τ (membrane time constant) before measuring.] Writing the configuration
  kicks two neurons through their configuration lines: D1 `d1` from cfg\_out\[41\] (≈ 6.4 mV) and AdEx `vm` from
  cfg\_out\[0\] / GRP\_EN\[0\] (≈ 4.8 mV), and AdEx `vm` / `vw` from cfg\_out\[3\] / GRP\_EN\[3\] (≈ 3.4 / 2.9 mV). The cfg\_out lines are static latches, so the kicks happen only when the
  configuration is written, never during a measurement with the configuration held (accepted, 2026-11-26).
- #strong[After toggling HOLD (rt\_out\[2\]), wait at least 1 τ before reading D1.] HOLD kicks D1 `vs` by ≈ +16 mV (on) /
  −24 mV (off) through the in-cell coupling of `d1/hold` to D1's chain-select node (post-layout, typical 27 °C).
- #strong[Switch OUT\_BANK only between measurements.] `uo` changes bank at once; spikes on the bank being left or
  entered during the write are lost or seen as edges.
- #strong[Probe break-before-make applies to the R2 addresses too];, including PROBE\[7\] (SEL 16--18): write EN = 0 with the
  old address, then EN = 0 with the new one, then EN = 1.
- #strong[Hold BIAS\_EN = 0 while changing bias codes];, because a 5-bit code can straddle two bytes.
- #strong[Change digital-LIF parameters only while LIF\_EN = 0];, and wait at least 3 clock cycles after clearing it.
- #strong[Stop `clk` during analog measurements.] The configuration latches, spike outputs and stimulus pass-throughs work
  without it.
- #strong[Pulse MRESET after setting BIAS\_EN] to clear the AdEx adaptation node, which powers up near VDD.
- #strong[Wait for the leak line to settle] after a leak-code change: up to about 10 ms at S = 10.
- #strong[Speed range:] S = 10--1000 is fully supported; S = 10000 with the limits below.
  - At S ≥ \~300, use EL / Vth / Vreset ≈ 1.50 / 1.58 / 1.50 V so the leak OTA has enough headroom at every corner.

  - From S = 1000 up to about 2000: stimulate at most \~4 array neurons at once, set IB\_X2 and use the ÷1 `ua[0]` mode.

  - S = 10000 (M2 cells, level 3 + 4): use EL / Vreset 1.50 V and the high-speed leak-code rule (step 5.5). Every slot
    type passes the post-layout f--I gate (0.7--1.4 × ideal scaling) at tt / ss / ff, including ss / 0 °C. Limits: the
    CMP slot needs the vth\_cmp code window below; AH50 needs the step 5.5 leak calibration at ss / 0 °C (1.38 of 1.4
    uncalibrated, 1.29 calibrated). Full chip (post-layout, tt / 27 °C and ss / 0 °C, 100 µA into `ua[0]` in EXT ÷1
    mode, IB\_X2, leak code ×13/12, all 13 array neurons and AdEx firing at 2--4 × rheobase): every neuron fires, with no
    false CMP spikes at codes 26 and 27. Firing moves the bias lines by ≤ 6 mV (mean); local p-p ripple is up to
    \~100 mV on vreset and \~60 mV on vsrc. Supply current is 0.70--0.85 mA (peak 1.4 mA). Static IR drop is ≤ 9 mV with the PDN fed at both stripe ends (B1 / R1), ≤ 15 mV fed from the top only.

  - #strong[CMP threshold code (vth\_cmp, IDAC code 8 = r2, word bits 35--39 = byte 0x04 bits 3--7):] vth\_cmp ≈
    1.225 V + 13.7 mV × code (M3 DAC, 1.23--1.64 V). At S = 10000 only #strong[codes 26 and 27] pass the f--I gate at every
    corner (post-layout slot\_cmp\_h, EL 1.50 V; min--max of f/f\_ideal, pass 0.7--1.4):

    #figure(
      align(center)[#table(
        columns: (20%, 20%, 20%, 20%, 20%),
        align: (auto,auto,auto,auto,auto,),
        table.header([code], [vth\_cmp], [tt / 27 °C], [ss / 0 °C], [ff / 85 °C],),
        table.hline(),
        [25], [\~1.567 V], [0.69--0.86 fail], [0.68--0.88 fail], [0.57--0.81 fail],
        [26], [\~1.580 V], [0.78--0.92], [0.75--0.95 (calibrated leak 0.75--0.88)], [0.80--0.92],
        [27], [\~1.594 V], [0.81--0.99], [0.79--1.09], [0.84--0.94],
        [28], [\~1.608 V], [0.84--1.52 fail], [no firing at 1.1 × rheobase], [0.86--0.99],
      )]
      , kind: table
      )

    Too low a code makes the CMP too slow at high drive (the comparator's trip falls with speed); too high a code stops
    it firing near rheobase. Use #strong[26] as the starting code at S = 10000 (it passes on more dies under mismatch, see below). At S ≤ \~1000 set vth\_cmp ≈ Vth:
    code ≈ (Vth − 1.225 V) / 13.7 mV, e.g.~11 for 1.38 V, 26 for 1.58 V. Per die: with BIAS\_EN = 0 write r2, set BIAS\_EN = 1, drive
    the CMP slot at 1.1 × and 8 × its rheobase, and compare the rates with the same run at S = 100. If 1.1 × fires too
    fast or not at all, step r2 down by one; if 8 × is below \~0.75 × ideal scaling, step r2 up by one. Re-check after
    the leak calibration (step 5.5), which moves the 1.1 × point.
    #strong[The per-die step is required at S = 10000.] A mismatch Monte Carlo (vth\_cmp DAC offset σ ≈ 13 mV, about one
    code, plus slot mismatch; 40 dies over tt / ss / ff) shows that no fixed code passes on every die. At ss / 0 °C,
    code 27 passes on 65 % of dies and code 26 on 80 %; either 26 or 27 passes on 95 %. The window moves by up to ±1
    code, so some dies need 25 or 28 (1 of 20 dies needed 28 at ss); every simulated die passed at some code in 25--28.
    Start from 26, follow the step rule above, and allow codes 25--28.

= External hardware
- A precision current source or SMU sourcing current into `ua[0]` (the pad sits at about 0.5--0.75 V): 0.1--10 µA in ÷1
  mode or 1.6--160 µA in ÷16 mode.
- An oscilloscope or ADC on `ua[1]` (0.5--2.3 V output; up to about 2 µs settling into 200 pF).
- The Tiny Tapeout demo board's RP2040/RP2350 for configuration, stimulus timing and spike capture (PIO).
