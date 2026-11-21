#!/bin/bash
# MIL-133 AdEx re-pack gate on the shared VM (2 cores): route + build + DRC/LVS/PEX of the variants in parallel
# (one core each), then the PEX f-I / adaptation bench (tb_adex_pexfi.py) on every variant that routed cleanly.
#   bash layout/tier2/vm_adex_rp.sh rpC rpD
cd "$(dirname "$0")/../.."
for v in "$@"; do
    bash scripts/eda.sh "SKIPDEV=1 CELLS=adex_a1_$v bash layout/tier2/build.sh" > layout/tier2/out/vm_build_$v.log 2>&1 &
done
wait
for v in "$@"; do
    echo "=== $v"; cat layout/tier2/out/vm_build_$v.log
    if grep -q "FAILED: none" layout/tier2/out/adex_a1_${v}_route.log && grep -q "match uniquely" layout/tier2/out/adex_a1_${v}_lvs_report.txt; then
        bash scripts/eda.sh "JOBS=2 python3 sim/tb/tier2/tb_adex_pexfi.py /work/layout/tier2/out/adex_a1_${v}_pex.spice $v"
    fi
done
