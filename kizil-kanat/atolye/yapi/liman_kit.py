"""Sisli Liman yapı kiti: kit.py'nin üstüne ek aletler (kit.py'ye dokunmaz).
 * Boya: örgü kaynaklandıktan sonra köşe köşe renk (parlaklık) ve ton işlenir: pas akıntısı, tuz, yosunlu gelgit kuşağı, is. BOYA[ad] = f(P, N, kat, renk, ton, d) -> renk, ton
 * Pas izi (akinti): duvarın dokusuyla aynı uv'yi taşıyan ince şerit; kenarında duvar rengine döner, karışımsız akıntı gibi görünür. Miktarı köşenin e değerinde taşınır (yan=1 işareti)
 * cevrim: 'kesme' katmanının taş şeritleri (0-3,5 m) alt alta altı sıra taş gibi kullanılır; satırlar CSIRA kotlarındadır. Beyaz deniz feneri ve rıhtım bununla örülür
 * Çok değişkeli yıkılma: bilgi.yonler = değişke başına devrilme yönü (rad, yerel); bilgi.arazili: izler gerçek arazide benzetildi, oyunda zemine kaydırılmaz (yama_16-yapi.md)"""
import kit; from kit import *
CSIRA = [0, .6, 1.2, 1.9, 2.3, 2.9, 3.5]  # kesme katmanındaki taş sıralarının kotları
TAU = 2 * math.pi
bol = lambda d, a, b, c: (a, b, c)[d]
def cmal(v0=0., renk=1., ton=0., uo=0.): m = mal('kesme', serit=(0., .6), renk=renk, ton=ton, uo=uo); m['cevrim'] = (0., 3.5, v0); return m
def csatir(y0, y1):  # y0'dan başlayan çevrim: taş sıralarının kotları (y1'e kadar; son satır y1'de biter)
    o, k = [], 0
    while True:
        for a in CSIRA[:-1]:
            v = y0 + k * 3.5 + a
            if v >= y1 - .16: return np.array(o + [y1])
            o.append(round(v, 4))
        k += 1
def dmal(v0, sh, **k): m = mal('demir', serit=(v0, sh), **k); m['dar'] = True; return m  # halat (2.4,.06), deri/tunç (3.,.6), çuval (3.65,1.1)
CAMG = [(2.55, 3.933), (3.45, 3.933), (.75, 4.366), (1.2, 4.149), (.15, 3.933), (4.35, 3.933), (2.1, 4.149), (2.55, 4.366)]  # kurşunlu camın parlak gözleri (u, v metre)
class YapiL(Yapi):
    def _uv(s, m, a, b, h, ofs):  # dar: 'demir' katmanının sağ yarısı (halat, deri, çuval: u 2,4-4,8 m); sol yarıdaki sancağa taşmasın
        if not m.get('dar'): return super()._uv(m, a, b, h, ofs)
        a = np.asarray(a, float); a0 = a.min(); L = max(a.max() - a0, 1e-6); q = min(1., 2.2 / L); v0, sh = m['serit']; return np.stack([(2.45 + ((a0 + ofs) % max(2.3 - L * q, .01)) + (a - a0) * q) / KARO[m['kat']], (v0 + np.asarray(b, float) * min(1., sh / max(h, 1e-4))) / KARO[m['kat']]], -1)
    def _dok(s, m, u, v, j, i, k):
        c = m.get('cevrim')
        if not c: return super()._dok(m, u, v, j, i, k)
        a, b, v0 = c; t = k.V[j]; n = math.floor((t - v0 + 1e-4) / b); us = k.satir_us[j] if k.satir_us is not None else m['us']; return ((u * us + m['uo'] + n * 1.93) / KARO[m['kat']], min(a + (t - v0 - n * b) + min(v - t, b), a + b - .004) / KARO[m['kat']])
    def akinti(s, k, u, v1, boy, en, guc, dal=.0, sapma=.0, kume=None, sinif='ayrinti', bag=None, tur=1):
        """duvardan aşağı akan iz: tepesi v1'de, guc 0-1. tur 1: pas, 2: koyu kir ve yosun, 3: beyaz tuz"""
        V = [v for v in k.V if v1 - boy + .08 < v < v1 - .08]; V = np.array([v1 - boy] + V + [v1])[::-1]; m = dict(k.dis, _k=KNO[k.dis['kat']]); m['ton'] = m['ton'] + 1000. * tur; L = k.U[-1]; ofs = s.r.uniform(0, 9); mrk = lambda v: u + dal * math.sin(v * 1.7 + ofs) + sapma * (v1 - v)
        g = lambda v: guc * min(1., ((v - (v1 - boy)) / boy)) ** 1.15 * (.82 + .18 * math.sin(v * 5.1 + ofs)); w = lambda v: en * (.55 + .45 * min(1., (v1 - v) / boy * 2.2)) * (1 - .35 * max(0, ((v1 - v) / boy - .6) / .4))
        for b, a in zip(V[:-1], V[1:]):  # b üst, a alt
            j = min(max(int(np.searchsorted(k.V, (a + b) / 2)) - 1, 0), len(k.V) - 2); Y = []
            for q in (-1, 1):
                X = [(mrk(a) + (0 if q > 0 else -w(a) / 2), a, g(a) if q > 0 else 0.), (mrk(a) + (w(a) / 2 if q > 0 else 0), a, 0. if q > 0 else g(a)), (mrk(b) + (w(b) / 2 if q > 0 else 0), b, 0. if q > 0 else g(b)), (mrk(b) + (0 if q > 0 else -w(b) / 2), b, g(b) if q > 0 else 0.)]
                P = np.array([k.yer(x, min(max(y, k.V[0]), k.V[-1] - 1e-4), -.014) for x, y, _ in X]); i = k.bol((X[0][0] + X[1][0]) / 2 % L if k.kapali else X[0][0]); uv = np.array([s._dok(k.dis, x, y, j, i, k) for x, y, _ in X]); N = np.array([k.cer(x % L if k.kapali else x, min(max(y, k.V[0] + .03), k.V[-1] - .03))[1][:, 2] for x, y, _ in X]); Y.append((P, N, uv, m, np.array([e for *_, e in X])))
            s.kati(Y, kume=kume or k.kume, sinif=sinif, bag=bag)
    def camli(s, P, e=1., goz=0, renk=2., olcek=.045):  # mercek yüzü: bir cam gözünün içinden, kurşunsuz düz parça
        P = np.asarray(P, float); u, v = CAMG[goz % len(CAMG)]; return s._y(P, mal('kesme', renk=renk), (np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * olcek + [u, v]) / KARO['kesme'], None, e)
# ==================================================================== köşe boyası
BOYA = {}; AOK = {}; AKTIF = [None, 0]; _orgu0 = kit.orgu
def _acik(n): x = (n[:, 0].astype(float) - 128) / 127; y = (n[:, 1].astype(float) - 128) / 127; z = 1 - abs(x) - abs(y); t = np.maximum(-z, 0); x = x + np.where(x >= 0, -t, t); y = y + np.where(y >= 0, -t, t); return bir(np.stack([x, y, z], 1))
def pas_uygula(renk, ton, pas, kat):  # pas miktarı -> ton ve parlaklık: 'kesme' ve 'demir' katmanlarının renk ekseni kiremit kızılına gider
    kz = np.isin(kat, (KNO['kesme'], KNO['demir'], KNO['blok'])); return renk * np.where(kz, 1 - pas * .66, 1 - pas * .45), ton + np.where(kat == KNO['kesme'], pas * 1.02, np.where(kat == KNO['demir'], pas * .8, -pas * .5))
def orgu(F, isin, yan=None, kay=0.):
    o = _orgu0(F, isin, yan, kay); d = AKTIF[1]; AKTIF[1] += 1; P = o['p'][:, :3] / 256.; k, n = o['k'].copy(), o['n'].copy(); kat = k[:, 0].astype(int); iz = (k[:, 3] >= 1) & (k[:, 3] <= 3); mk = k[:, 1] / 255.; pas, kir, tuz = [np.where(k[:, 3] == q, mk, 0.) for q in (1, 2, 3)]; k[:, 1] = np.where(iz, 0, k[:, 1]); k[:, 3] = np.where(iz, 0, k[:, 3]); renk, ton = n[:, 3] / 127., (k[:, 2].astype(float) - 127) / 127; f = BOYA.get(AKTIF[0])
    if f: renk, ton = f(P, _acik(n), kat, renk, ton, d)
    renk, ton = pas_uygula(renk, ton, pas, kat); renk = renk * (1 - .62 * kir) * (1 + .5 * tuz); ton = ton - .10 * kir - .3 * tuz; n[:, 3] = np.clip(np.round(renk * 127), 0, 255); q = AOK.get(AKTIF[0]); n[:, 2] = np.clip(np.round((n[:, 2] / 255.) ** q * 255), 0, 255) if q else n[:, 2]; k[:, 2] = np.clip(np.round(127 + ton * 127), 0, 255); o['k'], o['n'] = k, n; return o
kit.orgu = orgu
def yazl(ad, Y, iz=None, ek=None, klasor=VERI): AKTIF[:] = [ad, 0]; return kit.yaz(ad, Y, iz, ek, klasor)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gur(x, y=0., z=0., s=0):  # ucuz düzgün gürültü (-1..1): birkaç eğik sinüs
    return (np.sin(x * 1.37 + y * .61 + z * .83 + s * 2.1) + np.sin(-x * .73 + y * 1.51 + z * 1.13 + s * 4.7 + 1.3) + np.sin(x * .59 - y * .97 + z * 1.71 + s * 1.9 + 4.1)) / 3
def gelgit(P, renk, ton, kat, y0=1.4, y1=3.4, koyu=.38, tas=None):  # suya yakın taş: ıslak koyu kuşak, üstünde tuz
    h = P[:, 1] + gur(P[:, 0], P[:, 2], 0, 3) * .35; a = 1 - ss(y0, y1, h); t = tas if tas is not None else np.isin(kat, (KNO['kesme'], KNO['blok'], KNO['moloz'])); renk = renk * np.where(t, 1 - (1 - koyu) * a, 1); tuz = ss(y1 - .2, y1 + .5, h) * (1 - ss(y1 + .8, y1 + 2.6, h)) * (.5 + .5 * gur(P[:, 0] * 1.7, P[:, 1] * 2.3, P[:, 2] * 1.7, 5)); return renk * np.where(t, 1 + .35 * tuz, 1), ton - np.where(t, .25 * a, 0)
def halat(s, A, B, sark, r, m=None, n=8, kn=4, **kw):  # iki nokta arasında sarkan ip
    A, B = np.asarray(A, float), np.asarray(B, float); n = bol(s.d, n, 4, 2); T = np.linspace(0, 1, n + 1); s.kati(s.boru([A + (B - A) * t - a3(0, 4 * sark * t * (1 - t), 0) for t in T], r, m or dmal(2.4, .06), bol(s.d, kn, 3, 3)), **kw)
def katid(s, Y, tur, ns, sira=None, **kw):
    """dönel yüz listesini ns dilime bölüp ayrı katılar olarak ekler (yıkılınca bütün halka tekerlek gibi yuvarlanmasın). tur: bir turdaki yüz sayısı; sira(i) -> dilimdeki yer 0-1"""
    if s.d or ns < 2: return s.kati(Y, **kw)
    g = {}
    for i, q in enumerate(Y): g.setdefault(min(int((sira(i) if sira else i % tur / tur) * ns), ns - 1), []).append(q)
    for k in g.values(): s.kati(k, **kw)
def halka_boru(s, R, y, r, m, n, kn, cx=0., cz=0., f0=0., f1=TAU, ns=1, **kw):
    if ns > 1 and s.d == 0:
        for i in range(ns): halka_boru(s, R, y, r, m, max(1, n // ns), kn, cx, cz, f0 + (f1 - f0) * i / ns, f0 + (f1 - f0) * (i + 1) / ns, **kw)
        return
    return _halka_boru(s, R, y, r, m, n, kn, cx, cz, f0, f1, **kw)
def _halka_boru(s, R, y, r, m, n, kn, cx=0., cz=0., f0=0., f1=TAU, **kw): s.kati(s.boru([(cx + math.sin(f0 + (f1 - f0) * i / n) * R, y, cz - math.cos(f0 + (f1 - f0) * i / n) * R) for i in range(n + 1)], r, m, kn), **kw)
def carp_duz(L): return [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in q.items()} for q in L]
