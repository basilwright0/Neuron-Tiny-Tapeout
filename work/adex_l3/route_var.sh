#!/bin/bash
# usage: route_var.sh TAG "ENV=.. ENV=.."   (route only, cache out/route_cache_adex_a1_<TAG>.json)
cd "/mnt/c/Projects/Neuron TinyTapeout"
TAG=$1; shift
/home/basil/.local/bin/millstone-heavy --project "Tiny Tapeout" -- nice -n 15 scripts/eda.sh "cd layout/tier2 && env T2TAG=_$TAG $* python3 t2gen.py adex_a1 routeonly" > work/adex_l3/route_$TAG.log 2>&1
echo "DONE rc=$?" >> work/adex_l3/route_$TAG.log
