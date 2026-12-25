"""Yükseklik alanından oyunun okuduğu ilk dosyalar: veri/arazi_<ad>.kkv (yer, güneş gölgesi, açıklık, yumuşaklık, orman) ve veri/harita_<ad>.json (yerler).
Kullanım: python yayin.py gol"""
import sys, time
from ortak import *

def orman(m, H, yerler, n=512):
    """ağaçların durabileceği yerler 0-1: eğim, yükseklik, nem, kıyı, yapı düzlükleri"""
    c, d = izgara(n); X, Z = np.meshgrid(c, c); k = H.shape[0] // n; h = H.reshape(n, k, n, k).mean((1, 3)).astype('f4'); hs = gaussian_filter(H, 6 / (2 * YARI / H.shape[0])); gz, gx = np.gradient(hs, 2 * YARI / H.shape[0]); e = np.degrees(np.arctan(np.hypot(gx, gz))).reshape(n, k, n, k).mean((1, 3)).astype('f4')
    o = m.get('orman', {}); a, b = o.get('egim', [34, 46]); u = o.get('ust_kot', 430); s = o.get('tohum', 7); A = akis(gaussian_filter(h, 1)); nem = np.clip(np.log2(A + 1) / 9, 0, 1); cuk = np.clip((gaussian_filter(h, 7) - h) / 14 + .5, 0, 1)
    w = (1 - smooth(a, b, e)) * smooth(1.2, 5, h) * (1 - smooth(u * .7, u, h + 60 * fbm(X, Z, 300, 3, s))); kume = smooth(-.28, .25, fbm(X, Z, 170, 4, s + 1) + (nem - .35) * .9 + (cuk - .5) * .7); w = w * (.12 + .88 * kume)
    for ad, y in yerler.items():
        if not y.get('en'): continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); q = np.hypot(np.maximum(np.abs(U) - y['en'] / 2, 0), np.maximum(np.abs(V) - y['boy'] / 2, 0)); w = w * smooth(y.get('bos', 4), y.get('bos', 4) + 16, q)
        w = w * (1 - (1 - smooth(20, 60, np.abs(U))) * smooth(-10, 20, V) * (1 - smooth(60, 160, V - y['boy'] / 2)) * (.0 if y.get('bos') is None else 1))
    return np.clip(w * 255, 0, 255).astype('u1')

def yerler_yaz(ad, m, H, ek=None):
    o = {}
    for a, y in m['yerler'].items():
        q = {k: v for k, v in y.items() if k != 'bos'}; q['yon'] = round(math.radians(y.get('yon', 0)), 5)
        if 'y' not in y: q['y'] = round(float(ornek(H, [y['x']], [y['z']])[0]), 2)
        o[a] = q
    for a, y in m.get('selaleler', {}).items():
        q = dict(x=y['x'], z=y['z'], yon=round(math.radians(y.get('yon', 0)), 5)); t = math.radians(y.get('yon', 0)); f = (math.sin(t), -math.cos(t)); s = np.arange(-60, 90, 2.); h = ornek(H, y['x'] + f[0] * s, y['z'] + f[1] * s); i = int(np.argmin(np.convolve(np.diff(h), np.ones(6), 'same'))); q['ust'] = round(float(h[max(i - 10, 0)]), 1); q['alt'] = round(float(h[min(i + 10, len(h) - 1)]), 1); q['y'] = q['ust']; q.update(y.get('ek', {})); o[a] = q
    json.dump(dict(ad=ad, yari=YARI, su=0, yer=o, **(ek or {})), open(f'{VERI}/harita_{ad}.json', 'w'), ensure_ascii=False, indent=1); return o

if __name__ == '__main__':
    ad = sys.argv[1]; m = harita(ad); t = time.time(); H = np.load(f'{CALISMA}/{ad}_h.npy'); n = 1024; k = H.shape[0] // n; h = H.reshape(n, k, n, k).mean((1, 3)).astype('f4'); d = 2 * YARI / n
    g = kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']; hs = np.maximum(h, 0)
    H2 = np.maximum(H, 0).astype('f4'); S, U = gunes_golge(H2, 2 * YARI / H.shape[0], *g); S = S.reshape(n, k, n, k).mean((1, 3)); U = U.reshape(n, k, n, k).mean((1, 3)); S = np.maximum(S, -60); print('gölge', round(time.time() - t, 1))
    w = np.clip(.9 + .0075 * U, .9, 25); O = gaussian_filter(acik(hs, d), .8); print('açıklık', round(time.time() - t, 1)); F = orman(m, H, m['yerler']); print('orman', round(time.time() - t, 1))
    q = lambda a: np.clip(np.round(a * 32), -32767, 32767).astype('i2')
    kkv.yaz(f'{VERI}/arazi_{ad}.kkv', dict(ad=ad, n=n, adim=d, yari=YARI, olcek=1 / 32, yumusak=.1, gunYon=g), fark=('yer', 'golge', 'acik', 'yumusak', 'orman'), yer=q(h), golge=q(S), acik=(np.clip(O, 0, 1) * 255).round().astype('u1'), yumusak=np.clip(w * 10, 0, 255).astype('u1'), orman=F)
    print(json.dumps(yerler_yaz(ad, m, H), ensure_ascii=False)); import gzip; b = open(f'{VERI}/arazi_{ad}.kkv', 'rb').read(); print(len(b), 'bayt, gzip', len(gzip.compress(b, 6)))
    from PIL import Image
    Image.fromarray(np.concatenate([F, (O * 255).astype('u1')[::2, ::2], (smooth(-1, 1, (hs - S) / w) * 255).astype('u1')[::2, ::2]], 1)).save(f'{CALISMA}/{ad}_alan.png')
