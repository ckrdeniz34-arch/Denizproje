"""Oyunun film dosyalarını üretir: benzetim çıktılarını (ej/efekt/*.npy) seçer, kareler, paketler -> veri/efekt_*.png + veri/efekt.kkv. Hangi filmin hangi karesi, hangi zamanı: burada.
Değişmeyen film yeniden işlenmez (ej/efekt/film_*.pkl). Kullanım: python filmler.py   hepsi | python filmler.py nefes_uc   yalnız o filmi işler (paketi sonraki düz koşu yazar)"""
import os, sys, pickle, numpy as np, cv2; import paketle as p, kkv
K = p.KAY; F = np.float32; SUBOY = 256; TEK = sys.argv[1] if len(sys.argv) > 1 else None
def bul(ad, *ek):  # en ince çözünürlüklü çıktıyı seç
    for e in ek or ('64x3', '64', '48', '40'):
        if os.path.exists(os.path.join(K, f'{ad}_{e}.npy')): return f'{ad}_{e}.npy', int(str(e).split('x')[0])
    return None, 0
def bellek(ad, dosya, f, *a):  # kaynak, ayar ve işleyen betik aynıysa eski sonucu kullan
    if TEK and TEK != ad: return None
    y = os.path.join(K, f'film_{ad}.pkl'); im = (dosya, os.path.getmtime(os.path.join(K, dosya)), repr(a), p.S, p.SI, p.SH, SUBOY, os.path.getmtime(__file__) if ad.startswith('su_') else os.path.getmtime(p.__file__)); png = os.path.join(p.KOK, 'veri', f'efekt_{ad}.png')
    if os.path.exists(y) and os.path.exists(png):
        e, s = pickle.load(open(y, 'rb'))
        if e == im: return s
    s = f(); pickle.dump((im, s), open(y, 'wb')); return s
def film(ad, kaynak, kareler, zaman, **k):
    d, n = bul(kaynak); return bellek(ad, d, lambda: p.film(ad, d, kareler, zaman, n, **k), list(kareler) if kareler is not None else 0, [round(float(z), 3) for z in zaman], sorted(k.items()))
def su_film(ad, kareler, sut=6):  # su kartları: örtü + ışık; kenarlar söner
    d = f'su_{ad}.npy'
    if not os.path.exists(os.path.join(K, d)): return None
    def yap():
        b = SUBOY; O = np.load(os.path.join(K, d)).astype(F)[list(kareler)]; g = np.abs((np.arange(b) + .5) / b * 2 - 1); yum = lambda x, k: np.clip(x / k, 0, 1); X, Y = np.meshgrid(g, (np.arange(b) + .5) / b); dal = .5 + .5 * np.sin(X[0] * 31) * np.sin(np.linspace(0, 47, b)); m = yum(1.04 - np.sqrt(X ** 2 + (1 - Y) ** 2), .34) * yum(1 - X, .06) * yum(1 - Y - .035 * dal[None], .07); a, i = [], []  # kenarlar yarım elips gibi söner: kartın köşesi görünmesin  # dip çizgisi düz kesilmesin
        for o in O: q = cv2.resize(np.dstack([o[..., 0], o[..., 0] * o[..., 1]]), (b, b), interpolation=cv2.INTER_AREA); a.append(q[..., 0] * m); i.append(np.clip(p.doldur(q[..., 1:2], q[..., 0])[..., 0] * .72, 0, 1))
        y8 = lambda L: (np.clip(p.tablo(L, sut), 0, 1) * 255 + .5).astype('u1'); cv2.imwrite(os.path.join(p.KOK, 'veri', f'efekt_su_{ad}.png'), np.concatenate([y8(a), y8(i)]), [cv2.IMWRITE_PNG_COMPRESSION, 9]); return dict(ad='su_' + ad, n=len(O), sut=sut)
    return bellek('su_' + ad, d, yap, list(kareler))
if __name__ == '__main__':
    us = lambda T, n, e, t0: T * (np.arange(n) / (n - 1.)) ** e + t0  # sahne.py'deki kare zamanları
    f = [film('patlama', 'patlama', range(0, 34), us(92, 48, 1.6, 1.5)), film('duman', 'duman', range(0, 30), us(88, 40, 1.35, 1)), film('toz', 'toz', range(0, 30), us(84, 40, 1.35, 1)),
         film('nefes_yan', 'nefes_yan', range(0, 26), us(66, 32, 1, 5), isikli=False, eksen=True, sar=True, merkezli=False, pay=1.15), film('nefes_uc', 'nefes_uc', range(0, 26), us(66, 32, 1, 5), isikli=False), film('yeralevi', 'yeralevi', None, 1.45 * np.arange(48), isikli=False, bas=8, dongu=8, don=1, sabit=(.5, .525, 1.27), yan=(.22, .44))]
    q = [x for x in (su_film('tac', range(1, 22)), su_film('perde', range(1, 22))) if x]
    if TEK: sys.exit()
    b, h = p.yaz([(dict(q[0]), q[1]) for q in f])
    if q: b['su'] = dict(boy=SUBOY, filmler=[dict(x) for x in q])
    kkv.yaz(os.path.join(p.KOK, 'veri/efekt.kkv'), b, fark=('hiz',), hiz=h); V = os.path.join(p.KOK, 'veri'); mb = (b['kareN'] * p.S ** 2 * 2 + b['isikN'] * p.SI ** 2 * 4 + sum(x['n'] for x in q) * SUBOY ** 2 * 2) * 4 / 3 / 1e6 + b['kareN'] * p.SH ** 2 * 2 / 1e6; print('kare', b['kareN'], 'ışıklı', b['isikN'], 'su', sum(x['n'] for x in q), 'GPU MB', round(mb, 1), 'dosya KB', sum(os.path.getsize(os.path.join(V, x)) for x in os.listdir(V) if x.startswith('efekt')) // 1024)
