import sys; sys.path.insert(0, 'kuzey'); from arz import *
np.set_printoptions(linewidth=250, precision=1, suppress=True)
print('on cephe kotlari (model): z satir, x sutun', list(range(-28, 29, 4)))
for z in range(-362, -318, 3): print(z, np.array([float(y(x, z)) - 56 for x in range(-28, 29, 4)]))
L = np.hypot(25.1, 76); print('kopru', L)
for s in range(0, 84, 4): x, z = 31 - 25.1 * s / L, -251 - 76 * s / L; print(s, round(x, 1), round(z, 1), round(float(y(x, z)), 1), 'deck', round(29 + 22 * s / L, 1))
print('yol', [(round(12 + 19 * t, 1), round(-238 - 13 * t, 1), round(float(y(12 + 19 * t, -238 - 13 * t)), 1)) for t in np.linspace(-.6, 1.2, 14)])
