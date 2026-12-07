import numpy as np, glob
for f in sorted(glob.glob("/work/sim/results/l3kick_*_base.dat"))+sorted(glob.glob("/work/sim/results/l3kick_*_lines_A.dat")):
    d = np.loadtxt(f, skiprows=1); t = d[:, 0]; vm = d[:, 1]
    m = (t > 22e-6) & (t < 39e-6)
    print(f"{f.split('l3kick_')[1][:-4]:30s} hold slope {np.polyfit(t[m], vm[m], 1)[0]:+8.2f} mV/ms")
