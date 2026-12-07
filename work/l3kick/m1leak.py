import numpy as np
f="/work/sim/results/top/kick_typical_27.dat"
d=np.loadtxt(f,skiprows=1); h=open(f).readline().split(); t=d[:,0]
for c in ("v(tau2.vbn_leak)","v(ax.vm)","v(s20.vm)","v(d1.vs)","v(d1.vreset)"):
    i=h.index(c)
    print(f"{c:18s}"+" ".join(f"{tt*1e6:5.0f}us:{d[np.argmin(abs(t-tt)),i]:.4f}" for tt in (1e-6,5e-6,20e-6,40e-6,59e-6,60.5e-6,62e-6,65e-6,70e-6,79.9e-6,81e-6,90e-6,99e-6,103e-6,115e-6)))
