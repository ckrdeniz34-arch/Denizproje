import sys; from kit import *; import kulak
for ad in sys.argv[1:]:
    x, sr = oku(ad); assert sr == SR; pk = 20 * np.log10(np.abs(x).max() + 1e-9); print(ad, f'LUFS {lufs(x):.1f} tepe {pk:.1f} dB kırpılan {int((np.abs(x) > .995).sum())}'); n = ns(.5); L = [round(float(lufs(x[:, i:i + ns(.8)])), 0) for i in range(0, x.shape[1] - n, n)]; print('  kısa süreli:', ' '.join(f'{v:.0f}' for v in L)); print('  bant', *[int(q) for q in bantlar(x)], '| kulak', kulak.ad(x, 6))
    s = np.sqrt(np.mean((x[0] - x[1]) ** 2)) / np.sqrt(np.mean((x[0] + x[1]) ** 2)); print(f'  yan/orta {20*np.log10(s+1e-9):.0f} dB'); resim([(ad, x)], ad.replace('.wav', '.png'), en=1300, boy=230, sutun=1, fmax=13000)
