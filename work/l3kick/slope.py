import numpy as np, glob
for f in sorted(glob.glob("/work/sim/results/l3kick_*.dat")):
    d = np.loadtxt(f, skiprows=1); t = d[:, 0]; vm = d[:, 1]; vl = d[:, 3]
    m = (t > 22e-6) & (t < 39e-6)
    s = np.polyfit(t[m], vm[m], 1)[0] * 1e-3 * 1e3
    i = np.argmin(abs(t - 39.9e-6)); j = np.argmin(abs(t - 19.9e-6))
    print(f"{f.split('l3kick_')[1][:-4]:24s} hold slope {s:+7.2f} mV/ms  vm-vl at release {(vm[i]-vl[i])*1e3:+6.1f} mV  vm rest {vm[j]:.4f} vl rest {vl[j]:.4f}")
