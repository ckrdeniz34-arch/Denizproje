import sys; sys.path.insert(0, 'kuzey'); from arz import *
np.set_printoptions(linewidth=250, precision=1, suppress=True)
for (x0, z0), (x1, z1) in (((-24, 90), (-6, 35)), ((34, -58), (12, -10))):
    L = np.hypot(x1 - x0, z1 - z0); print('iskele', round(float(L), 1), [(round(float(s)), round(float(y(x0 + (x1 - x0) * s / L, z0 + (z1 - z0) * s / L)), 1)) for s in np.arange(-14, L + 12, 3)])
print('ada', [(z, [round(float(y(x, z)), 1) for x in range(-28, 16, 4)]) for z in range(-20, 14, 4)])
