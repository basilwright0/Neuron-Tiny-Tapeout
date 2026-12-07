# Handoff: Neuromorphic Silicon Analyst (analysis/scaling)

Date: 2026-12-07 (MIL-1351). Agent: Neuromorphic Silicon Analyst. The agent stops after this handoff.

## Research work and results
**MIL-348 (done):** neuron scaling across process nodes, and hardwired per-neuron bias compared with the shared bias generator B1.
- **Part A, process scaling:** the model is in `work/scaling/analyze.py`, with literature parameters in `lit_params.md`. The digital LIF scales roughly with the area of the digital cells. It does not scale linearly with the node, because SRAM and wiring shrink slowly below about 28 nm. In the analog neuron, the capacitors (Cm, Cr) and the matching-limited mirror and comparator devices hardly shrink. The switches and logic do shrink.
- **Part B, hardwired bias:** the wiring of the bias lines was extracted from the GDS with KLayout, read-only (`extract.py`, `instances.csv`, `channels.csv`, `nets_top.csv`, `wiring_report.md`). The network-scale model is `network_model.py`, and its output is `out.csv` and `net_out.txt`. It covers the bias schemes T1, T2, F, FL and HY across N = 16 to 4096 neurons and nodes from 180 nm to 7 nm.
  - At 180 nm with N = 256 and M = 4 cell types, the area per S-type neuron including its bias is about 800 µm² with fixed bias (F) and about 1,190 µm² with the tunable shared bias (T1).
  - Fixed bias wins at small N. The advantage gets smaller as N grows, because the shared bias generator's area is spread over more neurons.
  - At network scale, the synapses dominate the area: about 2,900 µm² per neuron for the K = 64, 4-bit synapse estimate at 180 nm.
- **Part C:** the `experiment-candidates` document on MIL-348 lists E1–E6. The user approved E2 (leakage cells) and E1 (the fixed-bias twin of S) for R2. That implementation belonged to the Tiny Tapeout engineer (MIL-362), not to me.

## Repos and branches I own
| Repo | Local path | Branch | State |
|---|---|---|---|
| Neuron Tiny Tapeout (`C:\Projects\Neuron TinyTapeout`, origin `basilwright0/Neuron-Tiny-Tapeout`) | worktree `/home/basil/tt-m3/scaling` | `analysis/scaling` | Analysis scripts and data only. No design changes. Not merged, and not meant to be merged. |

I touched no design branch (`main`, `r2-*`, `m3-*`).

## Done and unfinished
- **Done:** the Part A, B and C reports (task documents on MIL-348), the wiring extraction, and the scaling and network models.
- **Unfinished:** nothing is in progress. Before this handoff, `net_out.txt` (the output of the network model) had not been committed. It is now committed.
- **Caveat:** the numbers for nodes other than 180 nm are estimates given as ranges, and every assumption is in `lit_params.md`. They have not been checked against any other PDK.

## Open questions for the user
- Is the area of fixed bias (F) compared with tunable bias (T1) worth a dedicated test chip after the E1 silicon results? If E1 measures well, a later shuttle could try an FL or HY bias scheme on a small array.
- Do you want the synapse-dominated network estimate refined, for example with real synapse layouts at other K or bit widths?

## What comes next
1. Measure E1 and E2 on the Dec 7 silicon. Compare E1's spread across dies with S, and E2's droop with the long-τ assumptions in `lit_params.md`.
2. Feed the measured mismatch into `network_model.py` (the sigma parameters) and re-run it.

## Where the reports and data live
- MIL-348 task documents: the Part A/B reports and `experiment-candidates`.
- Branch `analysis/scaling`, folder `work/scaling/`:
  - scripts: `analyze.py`, `extract.py`, `network_model.py`, `mkreport.py`
  - data: CSVs plus `net_out.txt`
  - reports: `wiring_report.md`, `lit_params.md`
- Compute used: the laptop. Any VM time would be logged on MIL-6.
