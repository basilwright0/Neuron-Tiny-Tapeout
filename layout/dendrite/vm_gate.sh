#!/bin/bash
# D1 gate on the MIL-133 VM (run from the repo root):
#   D1_DW=3.0 bash layout/dendrite/vm_gate.sh build   # route + magic DRC + GDS + LVS + KLayout DRC + PEX, then the PEX benches
#   bash layout/dendrite/vm_gate.sh ref     # PEX benches on the committed 70 x 104 layout (out_ref/dend_d1_pex_70x104.spice)
# Bench logs: layout/dendrite/out/bench_<tag>_{synapse,cnode}.log
set -x
mkdir -p layout/dendrite/out
if [ "$1" = build ]; then
    bash scripts/eda.sh "REUSE_REGIONS=${REUSE_REGIONS:-} D1_DW=${D1_DW:-7.5} ROUTE_HW=1.5 SKIPDEV=1 bash layout/dendrite/build.sh" 2>&1 | tee layout/dendrite/out/build_gate.log
    TAG=new; P=/work/layout/dendrite/out/dend_d1_pex.spice
else
    TAG=ref; P=/work/layout/dendrite/out_ref/dend_d1_pex_70x104.spice
fi
bash scripts/eda.sh "D1_PEX=$P python3 sim/tb/dendrite/tb_synapse.py typical 27 pex" > layout/dendrite/out/bench_${TAG}_synapse.log 2>&1
bash scripts/eda.sh "D1_PEX=$P python3 sim/tb/dendrite/tb_cnode.py pex" > layout/dendrite/out/bench_${TAG}_cnode.log 2>&1
tail -n 15 layout/dendrite/out/bench_${TAG}_*.log
