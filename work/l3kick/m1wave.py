import numpy as np
f="/work/sim/results/top/kick_typical_27.dat"
d=np.loadtxt(f,skiprows=1)
h=open(f).readline().split()
t=d[:,0]
cols=[4,7,13,15,16,17,19,20]
for te in (60e-6,80e-6):
  print("event",te)
  pre=(t>te-1e-6)&(t<te-0.05e-6)
  base=d[pre].mean(0)
  print("base", " ".join(f"{h[c]}={base[c]:.4f}" for c in cols))
  for dt in [-0.1e-6,0,1e-9,2e-9,5e-9,10e-9,20e-9,40e-9,60e-9,100e-9,200e-9,500e-9,1e-6,2e-6,3e-6,5e-6,9e-6,19e-6]:
    i=np.argmin(abs(t-(te+dt)))
    print(f"{dt*1e9:7.0f}ns "+" ".join(f"{h[c][2:-1]:>9s}:{(d[i,c]-base[c])*1e3:+7.2f}" for c in cols))
