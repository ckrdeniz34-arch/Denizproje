"""Haritanın üstten bakan renk ve katman resimleri. renk: 2 m/piksel, zeminin kendi rengi (sRGB png); katman: 4 m/piksel R ot, G orman tabanı, B moloz (kalanı çıplak kaya).
Kullanım: python boya.py gol   Girdi: CALISMA/<ad>_h.npy   Ayarlar: haritalar/<ad>.json 'boya'"""
import sys, time
from ortak import *
from PIL import Image
from scipy.ndimage import maximum_filter, distance_transform_edt
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
BOYA = dict(granit=[.325, .312, .292], granit_koyu=[.140, .135, .128], granit_acik=[.44, .425, .395], pas=[.33, .245, .165], ot=[.300, .240, .122], ot_yesil=[.120, .132, .055], orman=[.108, .085, .058], moloz=[.275, .262, .242], kum=[.36, .325, .265], yosun=[.115, .120, .055])
def karis(a, b, w): return a * (1 - w[..., None]) + np.asarray(b, 'f4') * w[..., None]
def boya(ad):
    m = harita(ad); o = m.get('boya', {}); B = {**BOYA, **o.get('renk', {})}; H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = len(H); c, d = izgara(n); X, Z = np.meshgrid(c, c); s1 = gaussian_filter(H, 1.2); gz, gx = np.gradient(s1, d); e = np.degrees(np.arctan(np.hypot(gx, gz))); e2 = gaussian_filter(e, 5); g6, g20 = gaussian_filter(H, 3), gaussian_filter(H, 11); cuk = np.clip((g6 - s1) / 2.2, -1, 1); cuk2 = np.clip((g20 - g6) / 9, -1, 1)
    F = lambda boy, k=4, t=1: fbm(X, Z, boy, k, t); kiyi = smooth(9, 1.0, H + 2.5 * F(40, 3, 60)); A = akis(gaussian_filter(H, 1.6)); su = np.clip((np.log2(gaussian_filter(A, .8) + 1) - 4.5) / 7, 0, 1); A2 = akis(gaussian_filter(H[::4, ::4], 2)); nem = np.clip(np.log2(gaussian_filter(A2, 2.5) + 1) / 9, 0, 1).repeat(4, 0).repeat(4, 1); nem = gaussian_filter(nem, 5)
    # moloz: duvarların dibinde, orta eğimde, çukurda
    duvar = gaussian_filter((e > 50).astype('f4'), 13 / d * 2); moloz = smooth(.05, .35, duvar + .15 * F(60, 3, 5)) * smooth(17, 25, e2) * (1 - smooth(39, 46, e2)) * smooth(-.35, .35, cuk2 + .3 * F(90, 3, 6)); moloz = np.maximum(moloz, smooth(.25, .6, F(34, 3, 7) + .8 * cuk) * smooth(22, 30, e) * (1 - smooth(38, 45, e)) * .75)
    # toprak tutunan yerler: yatık, çukur, nemli; kabarık levhalar çıplak kaya kalır
    toprak = (1 - smooth(o.get('toprak_egim', 27), o.get('toprak_egim', 27) + 13, e + 9 * F(26, 4, 8))) * smooth(-.35, .3, cuk * .55 + cuk2 * .8 + (nem - .35) * 1.3 + .55 * F(120, 4, 9)); kot = 1 - smooth(o.get('cayir_kot', 420), o.get('cayir_kot', 420) + 160, H + 60 * F(260, 3, 10)); toprak *= .35 + .65 * kot; raf = (1 - smooth(20, 30, e)) * smooth(38, 52, maximum_filter(e2, 9)) * smooth(-.1, .4, F(22, 3, 11) + .3); toprak = np.maximum(toprak, raf * .8)
    O = gaussian_filter(kkv.oku(f'{VERI}/arazi_{ad}.kkv')['orman'].astype('f4') / 255, 1.); O = np.clip(ornek(O, X, Z), 0, 1); orman = toprak * smooth(.12, .55, O + .25 * F(30, 3, 12)); ot = toprak * (1 - orman)
    for a, y in m['yerler'].items():
        if not y.get('en') or 'zemin' not in y: continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); q = np.hypot(np.maximum(np.abs(U) - y['en'] / 2, 0), np.maximum(np.abs(V) - y['boy'] / 2, 0)) + 7 * F(18, 3, 13); w = 1 - smooth(-2, 16, q); z = y['zemin']; yama = smooth(-.25, .25, F(19, 4, 14)); ot = ot * (1 - w) + w * z[0] * (.35 + .65 * yama); orman = orman * (1 - w) + w * z[1] * (1 - .5 * yama); moloz = moloz * (1 - w) + w * z[2]
    alt = H < -.4; ot[alt] = 0; orman[alt] = 0; kum = smooth(2.6, .7, H + .9 * F(24, 3, 15)) * (1 - smooth(15, 24, e)); moloz *= 1 - kum
    # renk
    lek = F(210, 5, 20); lek2 = F(48, 4, 21); r = karis(np.broadcast_to(np.array(B['granit'], 'f4'), H.shape + (3,)), B['granit_acik'], smooth(0, .55, lek)); r = karis(r, B['granit_koyu'], .5 * smooth(.05, .5, -lek + .35 * lek2)); r = karis(r, B['pas'], .30 * smooth(.18, .6, F(95, 4, 22) + .3 * lek2)); iz = su * smooth(20, 34, e) * (1 - .6 * moloz); r = karis(r, np.array(B['granit_koyu']) * .62, .80 * smooth(.08, .55, iz + .12 * lek2)); r *= (1 + .16 * lek2)[..., None]; r *= (1 - .30 * np.clip(cuk, 0, 1) + .12 * np.clip(-cuk, 0, 1))[..., None]
    kuz = np.clip(-gz / (np.hypot(gx, gz) + .3), -1, 1); r = karis(r, B['yosun'], .28 * smooth(.1, .8, (1 - e / 90) * .5 + .4 * nem + .3 * F(70, 4, 23)) * (1 - smooth(50, 65, e)))
    ko = karis(np.broadcast_to(np.array(B['ot'], 'f4'), r.shape), B['ot_yesil'], np.clip(smooth(.30, .85, nem + .45 * F(75, 4, 24) + .25 * cuk2) + .0, 0, 1)); ko *= (1 + .24 * F(33, 4, 25) + .10 * F(9, 2, 26))[..., None]; ro = np.array(B['orman'], 'f4') * (1 + .25 * F(28, 4, 27))[..., None]; ro = karis(ro, B['ot_yesil'], .3 * smooth(.1, .5, F(40, 3, 28))); rm = np.array(B['moloz'], 'f4') * (1 + .20 * F(21, 4, 29) + .12 * lek)[..., None]
    r = karis(r, rm, moloz); r = r * (1 - ot[..., None]) + ko * ot[..., None]; r = r * (1 - orman[..., None]) + ro * orman[..., None]; r = karis(r, np.array(B['kum']) * 1., kum * .85)
    bant = smooth(-.5, .6, H) * (1 - smooth(2.2, 4.2, H + 1.1 * F(18, 3, 30))); r = karis(r, np.array(B['granit_acik']) * .95, bant * .35 * (1 - ot) * (1 - kum)); r = np.where(alt[..., None], r * .75 + np.array([.10, .095, .07]) * .25, r)
    Image.fromarray((srgb(r) * 255 + .5).astype('u1')).save(f'{VERI}/arazi_{ad}_renk.png'); k = np.stack([ot, orman, np.maximum(moloz, 0)], -1); k = k.reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)); Image.fromarray((np.clip(k, 0, 1) * 255 + .5).astype('u1')).save(f'{VERI}/arazi_{ad}_katman.png')
    g = tepe_golge(H, d, 24, 40)[..., None] * .8 + .45; Image.fromarray((srgb(np.clip(r * g * 2.2, 0, 1)) * 255).astype('u1')[::2, ::2]).save(f'{CALISMA}/{ad}_boya.png'); Image.fromarray((np.clip(k, 0, 1) * 255).astype('u1')).save(f'{CALISMA}/{ad}_katman.png'); print('renk ort', r.mean((0, 1)), 'ot', ot.mean(), 'orman', orman.mean(), 'moloz', moloz.mean())
if __name__ == '__main__': t = time.time(); boya(sys.argv[1]); print(round(time.time() - t, 1), 's')
