"""Müziği çal, son dokunuşu yap, 48 kHz ara dosyaya yaz: python yap_muzik.py ad ..."""
import sys, time; from muzik import *; import muzik, kulak
ISLER = dict(tekay=('tekay_kan', 'tekay_dolunay'), kizilsis=('kizilsis', 'kizilsis_ezgi'), gumusyol=('gumusyol', 'gumusyol_ezgi'), baskin=('baskin',), sontas=('sontas',), kosu=('kosu',), ofke=('ofke',))
for ad in sys.argv[1:]:
    t = time.time(); r = getattr(muzik, ad)(); r = r if isinstance(r, tuple) else (r,); L = []
    if len(r) == 2 and ad != 'tekay': top = r[0] + r[1]; g = -16 - lufs(top); R = [usta(r[0], lufs(r[0]) + g), usta(r[1], lufs(r[1]) + g)]
    else: R = [usta(x, -16 if ad != 'baskin' else -16) for x in r]
    if ad.endswith('ezgi') or len(r) == 2 and ad != 'tekay': R[1] = R[1].mean(0)[None]
    for nm, x in zip(ISLER[ad], R): np.save(f'ara/{nm}.npy', x.astype('f4')); L.append((nm, x if x.shape[0] == 2 else x[0])); print(f'{nm:16s} {x.shape[1]/SR:.2f}s LUFS {lufs(x):.1f} tepe {20*np.log10(np.abs(x).max()):.1f} telefonda {lufs(np.stack([telefon(c) for c in x])):.1f}', *[int(q) for q in bantlar(x)], '|', kulak.ad(x[:, :ns(20)], 7)); yaz(f'wav/{nm}.wav', x)
    if len(R) == 2: y = R[0] + R[1] * (1 if ad != 'tekay' else 1) * (1 if ad != 'tekay' else .707); L.append((ad + ' birlikte', y)); print('  birlikte LUFS', round(lufs(y), 1), kulak.ad(y[:, :ns(20)], 7))
    resim(L, f'm_{ad}.png', en=1100, boy=170, sutun=1, fmax=9000); print(ad, round(time.time() - t, 1), 'sn')
