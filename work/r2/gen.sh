#!/bin/bash
# off-leakage of minimum switches at corners (vm ~1.5 V, rails 0/3.3)
cd /work/work/r2
for c in typical ff ss; do for t in 0 27 85; do
cat > l_${c}_${t}.cir <<EOT
* leak $c $t
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice $c
.temp $t
.option gmin=1e-18
Vd vm 0 1.5
Vdd vdd 0 3.3
* off nfet W1 L0.5 vm->gnd (reset switch class)
XN1 vm 0 0 0 nfet_03v3 W=1u L=0.5u
* off pfet W1 L0.28 vdd->vm (precharge/synapse class)
Vm2 vm m2 0
XP1 m2 vdd vdd vdd pfet_03v3 W=1u L=0.28u
.op
.control
run
print i(Vd) i(Vm2)
.endc
.end
EOT
echo "== $c $t"; ngspice -b l_${c}_${t}.cir 2>/dev/null | grep -E "i\(vd\)|i\(vm2\)"
done; done
