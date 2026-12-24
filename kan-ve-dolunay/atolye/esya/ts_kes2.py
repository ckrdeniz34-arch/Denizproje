# mezarlık: seki kenarları (orta kotun geçtiği x), seki kotları
from ts_kes import y
import numpy as np
orta = [(17.4, 218, 234), (20.1, 235, 251), (22.7, 268, 286), (25.5, 284, 300), (28.4, 299, 312)]
print('z      ' + '   '.join(f'E{i+1} x(egim)' for i in range(5)) + '   kotlar T0 T1 T2 T3 T4 tepe')
for z in range(-302, -198, 6):
    r = []
    for k, a, b in orta:
        X = np.arange(a, b, .25); h = np.array([y(x, z) for x in X]); i = np.where((h[:-1] < k) & (h[1:] >= k))[0]
        if len(i): x = X[i[0]]; r.append(f'{x:6.1f}({y(x + 2.5, z) - y(x - 2.5, z):.1f})')
        else: r.append('   -      ')
    T = [y(x, z) for x in (216, 234, 256, 285, 299, 309)]; print(z, ' '.join(r), ' '.join(f'{t:5.1f}' for t in T))
for n, (a, b) in dict(k1=(248.5, -263.5), k2=(270, -265), k3=(271.5, -236), k4=(249, -236), n1=(233, -238), n2=(285, -279), n3=(299, -226), ani=(309, -262), kub=(299, -283)).items(): print(n, a, b, round(y(a, b), 2), 'cevre', [round(y(a + 3 * np.cos(q), b + 3 * np.sin(q)), 1) for q in np.arange(6)])
