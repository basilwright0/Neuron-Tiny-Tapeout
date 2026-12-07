#!/bin/bash
# job.sh <variant before|after> <S> [trim] [tests]
cd "/mnt/c/Projects/Neuron TinyTapeout"
v=$1; S=$2; tr=${3:-8}; te=${4:-ramp,pulse,atten}
L3=/work/sim/results/level3_d1
sp=""; [ -f sim/results/level3_d1/dendrite_$v.spice ] && sp="D1_SPICE=$L3/dendrite_$v.spice"
name=d1_${v}_S${S}_t${tr}
/home/basil/.local/bin/millstone-heavy --project "Tiny Tapeout" -- nice -n 15 scripts/eda.sh \
  "$sp D1_OUT=$L3/$name D1_TAG=_$v D1_TRIM=$tr D1_TESTS=$te python3 sim/tb/speed/tb_d1.py $S typical:27,ss:0,ff:27 1" \
  > sim/results/level3_d1/$name.log 2>&1
