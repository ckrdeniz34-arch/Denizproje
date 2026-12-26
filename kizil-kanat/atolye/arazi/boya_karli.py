"""Karlı haritanın üstten bakan renk ve katman resimleri. Anlamları gol'den farklıdır (js/13k-kar.js okur):
renk (2 m, sRGB): karın ALTINDAKİ zeminin rengi (kaya, taş, iğne halısı, çiğnenmiş toprak); karla tam örtülü yerde düz tutulur (küçük dosya)
katman (4 m): R kar payı (0 çıplak, rüzgârın süpürdüğü yer; .5 dar raflarda bile tutunur; 1 derin kar, dik yamaca da yapışır)  G üstten görünen buz (donmuş dere, göl kıyısı, buzul yaması)  B moloz (çığ blokları, yamaç taşı)
Kullanım: python boya_karli.py karli   Girdi: CALISMA/<ad>_h.npy, varsa <ad>_agac.f32 (agac_dok.cjs), harita_<ad>.json (çığ yolları)   Ayarlar: haritalar/<ad>.json 'boya'"""
import os, sys, time
from ortak import *
from boya import srgb, karis, agaclar, birikim
from kiyi import yol_uz
from yuzey_karli import RUZGAR, buz_yap
from PIL import Image
from scipy.ndimage import distance_transform_edt
RENK = dict(kaya=[.070, .064, .060], kaya_acik=[.135, .122, .106], kaya_kizil=[.098, .068, .058], liken=[.150, .148, .110], igne=[.070, .052, .034], humus=[.040, .032, .024], cali=[.050, .054, .026], camur=[.095, .078, .062], tas=[.110, .102, .096])
def boya(ad):
    m = harita(ad); o = m.get('boya', {}); B = {**RENK, **o.get('renk', {})}; H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = len(H); c, d = izgara(n); X, Z = np.meshgrid(c, c); F = lambda boy, k=4, t=1: fbm(X, Z, boy, k, t)
    s1 = gaussian_filter(H, 1.); gz, gx = np.gradient(gaussian_filter(H, 3.), d); g = np.hypot(gx, gz); e = np.degrees(np.arctan(g)); g3, g11, g30 = gaussian_filter(H, 3), gaussian_filter(H, 11), gaussian_filter(H, 30); cuk = np.clip((g3 - s1) / 1.4, -1, 1); cuk2 = np.clip((g11 - g3) / 5, -1, 1); cuk3 = np.clip((g30 - g11) / 16, -1, 1); lee = -(gx * RUZGAR[0] + gz * RUZGAR[1]) / np.sqrt(1 + g * g)  # >0: rüzgâr altı (kar birikir)
    f14, f40, f130 = F(14, 3, 40), F(40, 4, 8), F(130, 4, 9); kara = H > 0; dz = distance_transform_edt(~kara) * d; uz = distance_transform_edt(kara) * d
    # ---- kar: rüzgâr altında ve çukurda derin, rüzgâra bakan sırt ve burunlarda süpürülmüş
    k = .66 + .42 * lee * smooth(.08, .5, g) + .22 * cuk2 + .16 * cuk + .20 * cuk3 + .10 * f40 + .09 * f130 + .05 * f14; k -= .30 * smooth(.02, .30, -lee) * smooth(.1, .5, -cuk2 - .5 * cuk3 + .25 * f40 + .15); k -= .20 * smooth(620, 900, H) * smooth(-.1, .4, -cuk2 + .3 * f40); k = np.maximum(np.maximum(k, .80 * smooth(18, 8, e) * smooth(-.55, -.1, k - .75)), .40 + .10 * f40)
    yh = girdi(f'harita_{ad}.json'); J = json.load(open(yh)) if os.path.exists(yh) else {}; mol = np.zeros_like(H)
    for q in J.get('kornis', []):  # çığ yolu: üstte sıyrılmış, dipte moloz yelpazesi
        p = np.array([[v[0], v[2]] for v in q['yol']]); D, t = yol_uz(X, Z, p); en = 16 + 34 * t; D2 = D + 10 * f40 + 4 * f14; mol = np.maximum(mol, smooth(en * 1.15, en * .5, D2) * smooth(.62, .92, t) * smooth(1.06, .98, t) * smooth(-.35, .25, F(30, 3, 71) + .2)); k = k - .10 * smooth(en, en * .4, D2) * smooth(.75, .4, t)
    duvar = gaussian_filter((g > 1.35).astype('f4'), 8); etek = smooth(.05, .28, duvar + .10 * F(60, 3, 5)) * smooth(16, 25, e) * (1 - smooth(37, 44, e)); mol = np.maximum(mol, .72 * etek * smooth(-.05, .38, F(52, 4, 72) + .35 * f14 - .25 * cuk2)); mol = np.maximum(mol, .55 * smooth(9, 2, uz) * smooth(-.1, .3, F(26, 3, 73)) * smooth(26, 14, e))
    # ---- buz: boğazdaki donmuş dere, göl ayağı, kıyı çemberi, gölgede kalan buzul yamaları
    buz = np.zeros_like(H)
    for y in o.get('dere', []): p = np.array(y['yol'], float); D, t = yol_uz(X, Z, p[:, :2]); en = np.interp(t, np.linspace(0, 1, len(p)), p[:, 2]); buz = np.maximum(buz, smooth(1.15, .7, (D + 2.4 * f14 + 3 * f40) / en) * smooth(-.55, .05, F(24, 3, 74) + .25))
    buz = np.maximum(buz, .85 * smooth(7, 1, uz) * smooth(-.2, .25, F(30, 3, 75)) * smooth(20, 10, e)); buz = np.maximum(buz, .9 * smooth(27, 34, e) * smooth(48, 41, e) * smooth(.10, .45, -lee) * smooth(260, 420, H) * smooth(.10, .34, F(110, 4, 76) + .3 * cuk3)); buz[~kara] = 1
    for q in buz_yap(m, H): D = np.hypot(X - (q[0] + q[2] * (q[8] + 8)), Z - (q[1] + q[3] * (q[8] + 8))); buz = np.maximum(buz, .9 * smooth(q[4] * 1.5 + 6, q[4] * .7, D + 3 * f14) * (H < q[6] + 9))
    # ---- ağaç altı: kar seyrek, iğne halısı; gövdenin dibinde kuyu
    ag = agaclar(ad, n, d); O = gaussian_filter(kkv.oku(girdi(f'arazi_{ad}.kkv'))['orman'].astype('f4') / 255, .8) if os.path.exists(girdi(f'arazi_{ad}.kkv')) else np.zeros((512, 512), 'f4'); O = np.clip(ornek(O, X, Z), 0, 1); dip, cev = ag if ag else (np.zeros_like(H), O); k = np.clip(k, 0, 1); k = k * (1 - .50 * np.clip(dip, 0, 1)) - .10 * np.clip(cev, 0, 1)
    # ---- yerler: çiğnenmiş kar (zemin: [kar payı çarpanı, çamur])
    cig = np.zeros_like(H)
    for a, q in m['yerler'].items():
        if not q.get('en') or 'cigne' not in q: continue
        t = math.radians(q.get('yon', 0)); a1, b1 = X - q['x'], Z - q['z']; u, v = a1 * math.cos(t) + b1 * math.sin(t), a1 * math.sin(t) - b1 * math.cos(t); w = 1 - smooth(-5, 9, np.hypot(np.maximum(np.abs(u) - q['en'] / 2, 0), np.maximum(np.abs(v) - q['boy'] / 2, 0)) + 5 * f14); cig = np.maximum(cig, w * q['cigne']); k = np.maximum(k, .74 * (1 - smooth(26, 52, np.hypot(np.maximum(np.abs(u) - q['en'] / 2, 0), np.maximum(np.abs(v) - q['boy'] / 2, 0)) + 9 * f40)) * smooth(46, 34, e))
    k = np.clip(k * (1 - .38 * cig * smooth(-.3, .3, F(11, 3, 77) + .1)), 0, 1); mol = np.clip(mol * (1 - cig) * (1 - buz), 0, 1); k[~kara] = .5
    # ---- karın altındaki renk
    bir = np.ones(H.shape + (3,), 'f4'); ky = H + (-.10) * X + .04 * Z + 5 * f130; r = karis(bir * np.array(B['kaya'], 'f4'), B['kaya_acik'], .75 * smooth(-.1, .4, F(23, 4, 21) + .35 * np.sin(ky * .14))); r = karis(r, B['kaya_kizil'], .55 * smooth(.1, .4, F(180, 4, 22) + .3 * np.sin(ky * .05))); r = karis(r, B['liken'], .35 * smooth(.12, .42, F(16, 4, 23))); r *= (1 + .22 * f14 - .28 * np.clip(cuk, 0, 1))[..., None]; r = karis(r, B['tas'], .5 * mol)
    ro = karis(bir * np.array(B['igne'], 'f4'), B['humus'], np.clip(.5 + .5 * f14 + .3 * dip, 0, 1)); ro = karis(ro, B['cali'], .5 * smooth(.1, .4, F(19, 3, 24))); r = karis(r, ro, np.clip(np.maximum(cev, .9 * O) * smooth(36, 24, e), 0, 1)); r = karis(r, B['camur'], .85 * cig)
    ort = smooth(.82, .60, k) * (e < 70); ort = np.maximum(gaussian_filter(np.maximum(ort, smooth(28, 36, e)), 2.), cig); r = r * ort[..., None] + np.array(B['kaya'], 'f4') * 1.15 * (1 - ort[..., None]); np.clip(r, .006, 1, out=r)
    kt = np.stack([k, np.clip(buz, 0, 1), mol], -1).reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)); print('kar ort', k[kara].mean(), 'buz', buz[kara].mean(), 'moloz', mol[kara].mean()); Image.fromarray((srgb(r) * 255 + .5).astype('u1')).save(f'{CIKTI}/arazi_{ad}_renk.png', compress_level=6); Image.fromarray((np.clip(kt, 0, 1) * 255 + .5).astype('u1')).save(f'{CIKTI}/arazi_{ad}_katman.png')
if __name__ == '__main__': nb.set_num_threads(int(os.environ.get('CEK', 2))); t = time.time(); boya(sys.argv[1]); print(round(time.time() - t, 1), 's')
