import json, sys; from kit import *; import kulak
g, _ = oku('ara/efekt_geri.wav'); i0 = int(np.argmax(np.abs(g[:6000]))) - 960; J = json.load(open('ara/efekt.json'))['T']; L = []
for k in sys.argv[2].split(','):
    for i, (a, n) in enumerate(J[k]['p']): x = sg.resample_poly(g[i0 + a:i0 + a + n], 3, 2); L.append((f'{k}{i}', x)); print(f'{k}{i:d}'.ljust(16), f'{len(x)/SR:.2f}s', kulak.ad(x, 4), '|| tel', kulak.ad(telefon(x), 2))
resim(L, sys.argv[1], en=410, boy=150, sutun=4, fmax=12000)
