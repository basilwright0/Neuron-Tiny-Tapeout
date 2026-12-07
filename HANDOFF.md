# Tiny Tapeout handoff (Hardware Engineer, MIL-1350, 2026-12-07)

Repo: `C:\Projects\Neuron TinyTapeout` (WSL `/mnt/c/Projects/Neuron TinyTapeout`), remote
`origin` = https://github.com/basilwright0/Neuron-Tiny-Tapeout.git. Git worktrees live in WSL under
`/home/basil/tt-m3/<dir>` (they share the C: `.git`). Nothing was merged in this handoff and no PRs were opened.
All branches except `main` were pushed as-is; `main` was already equal to `origin/main` (459f459) and was not touched.

## State
- **Submission candidate = `main` / `submit-r2` @ 459f459** (MIL-467): R2 + E3 tile. VM run r2e3/sub1: LVS unique,
  KLayout DRC 0, antenna 0, magic DRC 0, TT precheck rc 0, cocotb 16/16; fresh GDS/LEF/MAG, labelled renders and a
  datasheet-safe `docs/info.md`.
- Whether the Tiny Tapeout submission itself was made (needs the user's TT login) is **not known to me**; see Open questions.
- No VMs exist (`boat list` empty), nothing of mine runs locally or on the GPU, no monitors set.

## Branches (worktree dir -> branch -> state)
| Branch | Worktree | State |
|---|---|---|
| `main` | tt-m3/main (now on `handoff`) | Done. R2 submission tree (459f459). |
| `submit-r2` | tt-m3/r2e3 | Same as main + WIP commit: E3 layout outputs, sim summaries; `sim/tb/e3/results/raw/` (120 MB) now gitignored, left on disk. |
| `handoff` | tt-m3/main | This file + datasheet typst scratch (`_ttd_body.typ`). |
| `r2-int`, `r2-e3` | tt-m3/r2int | Done, merged into main (R2 integration lead branch, docs/r2/r2-int-handoff.md). |
| `r2-e1`, `r2-e2`, `r2-doc`, `r2-pex` | tt-m3/r2e1, r2e2, r2doc, r2pex | Done, merged (E1 fixed-bias twin, E2 leak cell, R2 tests/docs, PEX benches). |
| `r2-shield` | tt-m3/r2shield | Merged; WIP commit = VM steps.log only. |
| `r2-b1-pack` | tt-m3/r2b1 | Merged; WIP commit = PEX build note + work_b1r scratch. |
| `r2-c1-spk` | tt-m3/c1spk | Merged; WIP commit = C1 harden result dirs (base, variant a used in R2, variant b). |
| `m3-adex` | tt-m3/adex | Unmerged (2 commits): AdEx a1 rpD LVS clean + PEX f-I gate (MIL-145). WIP commit = rpC trial outputs. Future-round candidate. |
| `m3-b1a/b/c/d` | tt-m3/b1a..b1d | Unmerged 1-2 commits each: B1 bias leaf re-packs (MIL-133). b1b has a WIP commit of modified vdacr GDS/PEX. Area work, superseded by r2-b1-pack. |
| `m3-d1` | tt-m3/d1 | Unmerged, **not adopted** (DRC 2 M1.2a, plateau threshold shift). Logs only. |
| `m3-ro`, `m3-top` | tt-m3/ro, top | Unmerged 1 commit each: trim tau PEX sweep; top area audit tools. |
| `analysis/scaling` | tt-m3/scaling | Unmerged 3 commits: MIL-348 network-scale model. |
| `m3-blocks-pre-rebase` | none | Old pre-rebase backup (10 commits); safe to delete later. |
| `m2-compact` | C: checkout | Merged; WIP commit = `work/` scratch (L3 trials). |
| `m3-blocks`, `m3-top3`, `m3-spk`, `m3-vdac`, `m1-pex-fixes`, `followups-1121`, `renders` | various | Done, contained in main. |

Note: worktrees adex, b1a-d, d1, ro, top have `.git` files pointing at an old Docker bind-mount path; use
`GIT_DIR="/mnt/c/Projects/Neuron TinyTapeout/.git/worktrees/<dir>"` or run `git worktree repair` before working there.

## Open questions for the user
1. Was R2 (main @ 459f459) submitted on the Tiny Tapeout site? If not, that is the only remaining step and needs the
   user's login.
2. Delete merged/obsolete branches (m3-blocks-pre-rebase, m3-d1, merged r2-*/m3-* branches) on origin? Not done.

## Next steps (if work resumes)
- Confirm submission / precheck status on the TT dashboard.
- Next round: AdEx (`m3-adex`) and B1 re-packs are the main unmerged candidates.

## Key files and results
- `docs/info.md` (datasheet), `docs/r2/*.md` (R2 block docs, r2-int-handoff.md), `gds/`, `lef/`, `mag/`, `src/`.
- VM run logs: `/home/basil/tt-m3/vm.log`, `vmjobs/`; sub-agent briefs: `/home/basil/tt-m3/BRIEF_*.md`;
  per-branch reports: `/home/basil/tt-m3/reports/`.
- Daily reports: Paperclip documents `tiny-tapeout-YYYY-MM-DD` on the Tiny Tapeout reports task.
