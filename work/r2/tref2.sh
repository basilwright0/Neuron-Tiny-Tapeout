#!/bin/bash
cd /work/work/r2
for c in ff; do t=27; [ $c = ff ] && t=85; [ $c = ss ] && t=0
for S in 10 100; do for C in 50; do
tr=$(python3 -c "print(2e-3/$S)"); ir=$(python3 -c "print(50e-15*1.35/(2e-3/$S))")
cat > r.cir <<EOT
.include /foss/pdks/gf180mcuD/libs.tech/ngspice/design.ngspice
.lib /foss/pdks/gf180mcuD/libs.tech/ngspice/sm141064.ngspice $c
.temp $t
.option gmin=1e-15 abstol=1e-17 reltol=1e-4 method=gear
Vdd vdd 0 3.3
Iref vdd vbn $ir
XD vbn vbn 0 0 nfet_03v3 W=2u L=4u
XPC vr spkb vdd vdd pfet_03v3 W=1u L=0.28u
XNR vr vbn 0 0 nfet_03v3 W=2u L=4u
XSW vm vr vrs 0 nfet_03v3 W=0.5u L=0.5u
Vrs vrs 0 1.5
Cm vm 0 200f
Cr vr 0 ${C}f
Vsp spkb 0 PULSE(3.3 0 1u 1n 1n 50n 1)
.tran 1n $(python3 -c "print(1e-6+6*$tr)")
.meas tran tr WHEN v(vr)=1.95 FALL=1
.end
EOT
ngspice -b r.cir 2>&1 | grep -i -E "^tr|temp|error|warn" | head -5; cp r.cir r_ff_$S.cir; v=
python3 -c "
v='$v'; tn=2e-3/$S*$C/50
print('$c/$t S=$S Cr=$C', ('t_ref/nom=%.2f'%((float(v)-1.05e-6)/tn)) if v and 'fail' not in v else 'NO FALL')"
done; done; done
