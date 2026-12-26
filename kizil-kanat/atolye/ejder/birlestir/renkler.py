"""Renk takımları ve renk düzeni. pul.py'nin PAL (deri) / PARCA (boynuz, levha, diş...) tablolarının ve taban_renk düzeninin yerine geçer; pul dokusu, aşınma, kir hesabı pul.py'dedir.
Düzen her renkte aynı ışık mantığını taşır: ince, siyaha yakın sırt çizgisi -> koyu üst -> doygun böğür -> açık karın; uzuv ve kuyruk uçları koyu. Değerler doğrusal yansıtma."""
import numpy as np
# sirt: omurga çizgisi, koyu: çizginin yanı, kizil: üst gövde, kan: böğür, pas: karın sınırı, karin/karin2: levha yüzü/dibi, uc: ayak-kuyruk ucu, boynuz: aşınma tonu, kir: ara kiri, deri: pul arası, toz, kurum, agiz, yara
DERI = dict(
    kizil=dict(sirt=(.0170, .0056, .0056), koyu=(.0500, .0050, .0048), kizil=(.1080, .0060, .0049), kan=(.1320, .0074, .0052), pas=(.1650, .0220, .0082), karin=(.300, .142, .052), karin2=(.085, .0220, .0095), uc=(.0220, .0074, .0072), boynuz=(.40, .185, .105), kir=(.0085, .0038, .0036), deri=(.150, .0150, .0060), toz=(.170, .085, .055), kurum=(.0070, .0050, .0048), agiz=(.110, .0170, .0160), yara=(.300, .085, .062)),
    zumrut=dict(sirt=(.0045, .0095, .0078), koyu=(.0060, .0195, .0135), kizil=(.0085, .0430, .0250), kan=(.0170, .0690, .0340), pas=(.0800, .1350, .0600), karin=(.360, .400, .255), karin2=(.060, .092, .048), uc=(.0062, .0140, .0110), boynuz=(.27, .32, .17), kir=(.0036, .0070, .0050), deri=(.0220, .0520, .0220), toz=(.110, .130, .075), kurum=(.0048, .0056, .0050), agiz=(.090, .0220, .0190), yara=(.150, .165, .095)),
    altin=dict(sirt=(.0260, .0125, .0050), koyu=(.0700, .0300, .0075), kizil=(.1750, .0800, .0150), kan=(.2700, .1330, .0250), pas=(.3300, .1950, .0560), karin=(.480, .400, .275), karin2=(.140, .0850, .0350), uc=(.0300, .0150, .0066), boynuz=(.48, .36, .18), kir=(.0105, .0056, .0030), deri=(.200, .0800, .0140), toz=(.240, .175, .100), kurum=(.0075, .0056, .0044), agiz=(.120, .0230, .0170), yara=(.380, .235, .130)),
    buz=dict(sirt=(.0090, .0150, .0260), koyu=(.0210, .0390, .0680), kizil=(.0500, .0900, .1450), kan=(.1000, .1650, .2400), pas=(.2400, .3200, .3900), karin=(.560, .610, .640), karin2=(.130, .180, .230), uc=(.0120, .0200, .0330), boynuz=(.40, .44, .46), kir=(.0060, .0085, .0120), deri=(.0600, .1000, .1500), toz=(.260, .290, .310), kurum=(.0060, .0066, .0076), agiz=(.095, .0290, .0400), yara=(.300, .270, .320)),
    gece=dict(sirt=(.0036, .0040, .0058), koyu=(.0052, .0060, .0098), kizil=(.0070, .0080, .0150), kan=(.0098, .0108, .0225), pas=(.0190, .0175, .0350), karin=(.0520, .0460, .0640), karin2=(.0140, .0110, .0190), uc=(.0052, .0050, .0080), boynuz=(.078, .076, .120), kir=(.0034, .0030, .0046), deri=(.0150, .0070, .0240), toz=(.046, .046, .066), kurum=(.0044, .0044, .0054), agiz=(.085, .0130, .0260), yara=(.120, .070, .140)),
    kara=dict(sirt=(.0040, .0039, .0041), koyu=(.0068, .0065, .0067), kizil=(.0112, .0106, .0108), kan=(.0172, .0160, .0160), pas=(.0290, .0245, .0230), karin=(.1350, .1260, .1160), karin2=(.0300, .0220, .0185), uc=(.0048, .0043, .0042), boynuz=(.088, .083, .080), kir=(.0040, .0032, .0030), deri=(.0560, .0115, .0046), toz=(.066, .063, .061), kurum=(.0042, .0040, .0040), agiz=(.100, .0170, .0090), yara=(.170, .050, .0230)))
PARCA = dict(  # tür: (kök, orta, uç rengi, kök/uç pürüzü)
    kizil=dict(b10=((.300, .205, .125), (.085, .050, .034), (.0135, .0092, .0086), .66, .36), b11=((.075, .0085, .0068), (.0240, .0075, .0070), (.0120, .0074, .0070), .80, .66), b13=((.240, .130, .070), (.032, .0170, .0130), (.0105, .0078, .0074), .55, .26)),
    zumrut=dict(b10=((.260, .235, .135), (.060, .066, .038), (.0090, .0120, .0090), .66, .36), b11=((.0140, .0520, .0240), (.0085, .0200, .0130), (.0062, .0100, .0080), .80, .66), b13=((.200, .175, .090), (.025, .0270, .0160), (.0080, .0090, .0072), .55, .26), b15=((.045, .0140, .0100), (.72, .42, .040), (.34, .120, .0110), .07, .07)),
    altin=dict(b10=((.440, .350, .220), (.150, .092, .045), (.0260, .0160, .0090), .66, .36), b11=((.1300, .0560, .0110), (.0500, .0240, .0078), (.0210, .0115, .0062), .80, .66), b13=((.330, .230, .120), (.060, .0350, .0170), (.0170, .0110, .0076), .55, .26), b15=((.045, .0140, .0100), (.60, .17, .022), (.26, .044, .0080), .07, .07)),
    buz=dict(b10=((.360, .400, .420), (.110, .140, .165), (.0200, .0280, .0380), .66, .34), b11=((.0420, .0800, .1250), (.0170, .0300, .0480), (.0100, .0160, .0250), .80, .62), b13=((.250, .280, .300), (.045, .0560, .0680), (.0130, .0170, .0220), .55, .26), b15=((.030, .0160, .0200), (.32, .62, .70), (.075, .230, .330), .07, .07)),
    gece=dict(b10=((.050, .046, .064), (.0150, .0140, .0220), (.0050, .0048, .0072), .62, .32), b11=((.0220, .0120, .0400), (.0095, .0078, .0170), (.0058, .0054, .0084), .74, .56), b13=((.046, .041, .054), (.0105, .0098, .0145), (.0048, .0046, .0064), .50, .24), b15=((.030, .0100, .0200), (.62, .115, .240), (.24, .022, .075), .07, .07)),
    kara=dict(b10=((.056, .051, .048), (.0150, .0136, .0130), (.0046, .0042, .0042), .68, .38), b11=((.0170, .0095, .0078), (.0078, .0064, .0060), (.0050, .0045, .0044), .82, .66), b12=((.110, .065, .030), (.330, .265, .175), (.430, .370, .270), .46, .24), b13=((.052, .044, .038), (.0098, .0088, .0082), (.0042, .0038, .0038), .55, .26), b15=((.040, .0060, .0040), (.95, .200, .0180), (.55, .040, .0040), .07, .07)))
def kur(P, ad):
    """pul.py'nin tablolarını bu takıma çevir, renk düzenini değiştir"""
    if not hasattr(P, '_PAL0'): P._PAL0, P._PARCA0, P._taban0 = dict(P.PAL), dict(P.PARCA), P.taban_renk; P.taban_renk = lambda p, bl, r1=0., r2=0.: taban_renk(P, p, bl, r1, r2)
    P.PAL.clear(); P.PAL.update(P._PAL0); P.PAL.update(DERI[ad]); P.PARCA.clear(); P.PARCA.update(P._PARCA0); P.PARCA.update(PARCA['kizil']); P.PARCA.update(PARCA[ad])
def taban_renk(P, p, bl, r1=0., r2=0.):
    """Bölgeye göre ana renk (pul.py'deki düzenin oyun kamerasına göre kurulmuş hali): sırttaki siyah çizgi dar, böğrün kızılı sırtın üstüne kadar çıkar; diller halinde koyuluk iner"""
    SS, gur_v, karis = P.SS, P.gur_v, P.karis; c = {k: np.array(q) for k, q in P.PAL.items()}; q = p.copy(); q[:, 0] = np.abs(q[:, 0]); g1 = gur_v(q, 1.1); g2 = gur_v(q, 2.9, 5.); g3 = gur_v(q * [.35, .35, 1.], 1.9, 3.); g4 = gur_v(q * [.5, .5, 1.], .8, 13.); cub = SS(.0, .55, g3 + .35 * g2)
    ac = bl[:, 5] + .026 * g1 + .026 * g2 + .8 * r1; ab = ac - .135 * cub * SS(.62, .18, ac); z = p[:, 2]
    g = karis(c['sirt'], c['koyu'], SS(.030, .080, ab)); g = karis(g, c['kizil'], SS(.055, .150, ab)); g = karis(g, c['kan'], SS(.17, .38, ab + .05 * g2 + .05 * g4)); g = karis(g, c['pas'], .75 * SS(.61, .77, ac)); g = karis(g, c['karin2'], .8 * SS(.73, .85, ac))
    bulut = SS(.02, .55, gur_v(q * [.9, .9, 1.25], .62, 31.) + .45 * g2 + .25 * g1); g = karis(g, c['koyu'], (.56 * bulut * SS(.64, .46, ac) + .12 * SS(.2, .6, g4) * SS(.7, .5, ac))); g = g * (1 + .16 * SS(.0, .5, -g2 + .3 * g1) * SS(.25, .4, ac) * SS(.75, .6, ac))[:, None]  # böğürde koyu bulutlar, arada kan kızılı parlaklık
    g = karis(g, c['uc'], .88 * SS(8.2, 10.9, z + 1.2 * r1 + .5 * g2 + 2.2 * (1 - SS(.0, .30, ac))))
    b = karis(c['kizil'], c['kan'], SS(-.3, .4, g2 + .5 * g4)); b = karis(b, c['koyu'], SS(.60, 1.0, bl[:, 7] + .25 * g1 + r1) * .35); b = karis(b, c['koyu'], .75 * SS(.42, .62, bl[:, 6] + .10 * g1 + .6 * r1)); b = karis(b, c['uc'], SS(.60, .84, bl[:, 6] + .10 * g1 + .6 * r1))
    k = karis(c['sirt'], c['koyu'], SS(.10, .22, ac)); k = karis(k, c['kizil'], SS(.17, .34, ac)); k = karis(k, c['kan'], SS(.34, .56, ac) * .7); k = karis(k, c['koyu'], .38 * SS(.0, .5, g2 + .5 * g1) * SS(.7, .5, ac)); k = karis(k, c['karin2'], SS(.68, .88, ac) * .75)
    w = karis(c['koyu'], c['kizil'], SS(.10, .34, ac)); w = karis(w, c['uc'], SS(.22, .62, bl[:, 6]))
    r = g * bl[:, :1] + k * bl[:, 1:2] + b * (bl[:, 2:3] + bl[:, 3:4]) + w * bl[:, 4:5]; r = r / bl[:, :5].sum(1, keepdims=True); return r * np.exp(np.asarray(r2) * np.ones(len(p)) + .15 * g2 + .10 * g4 + .10 * gur_v(q, 6.7, 8.))[:, None]
# ---------- yeniden boyama: pulla çalışırken boya girdileri tutulur, öteki takımlar aynı pullara ayrı boyanır
class Tutucu:
    def __init__(s, P):
        s.P = P; s.pr, s.by, s.b0 = P.pul_renkleri, P.boya, None
        def pr(S, bl, Pp, es, rg, tam): r = s.pr(S, bl, Pp, es, np.random.default_rng(11), tam); s.pg = (S.copy(), bl.copy(), Pp.copy(), es.copy(), tam); s.sr0 = r[0].copy(); return r
        def by(*a): s.a = a; return s.by(*a)
        P.pul_renkleri, P.boya = pr, by
    def bitir(s): s.P.pul_renkleri, s.P.boya = s.pr, s.by
    def kaydet(s, yol, bv):  # boya girdilerini dosyaya
        a = s.a; k = 'v n h K E U V A O oy ince dis S SR SA kn0 tr eksen kurum islak soluk P'.split(); d = dict(zip(k, a)); ns = len(s.sr0); d['fp'] = (d['SR'][:ns, 0] / np.maximum(s.sr0[:, 0], 1e-9)).astype(np.float32); t0 = s.P.taban_renk(d['v'].astype(np.float64), bv); d['fv'] = (d['tr'][:, 0] / np.maximum(t0[:, 0], 1e-9)).astype(np.float32); S_, bl, Pp, es, tam = s.pg; d.update(pS=S_, pbl=bl, pP=Pp, pes=es, ptam=tam, bv=bv); np.savez(yol, **d)
def yeniden(P, d, ad):
    """Kayıtlı girdilerle başka bir takım. Döner: renk (N,3), pürüz"""
    kur(P, ad); SR, SA = P.pul_renkleri(d['pS'], d['pbl'], d['pP'], d['pes'], np.random.default_rng(11), bool(d['ptam'])); ns = len(SR); T = np.zeros((len(d['SR']), 3)); T[:ns] = SR * d['fp'][:, None]; tr = (P.taban_renk(d['v'].astype(np.float64), d['bv']) * d['fv'][:, None]).astype(np.float32); pal = np.array([P.PAL[k] for k in ('boynuz', 'kir', 'toz', 'kurum', 'agiz', 'karin', 'karin2', 'deri', 'yara')])
    return P.boya(d['v'], d['n'], d['h'], d['K'], d['E'], d['U'], d['V'], d['A'], d['O'], d['oy'], d['ince'], d['dis'], d['S'], T, d['SA'], int(d['kn0']), tr, d['eksen'], d['kurum'], d['islak'], d['soluk'], pal)

def parca_yeniden(P, y, ad):
    """Boynuz, levha, diş, pençe, dilin öteki rengi: kızılın boyası (leke, aşınma, kir) aynı kalır, taban geçişi yeni takımınkine oranlanır. y: giydir çıktısı"""
    c = y['renk'].astype(np.float64).copy(); s = np.clip(y['kok'], 0, 1); tb = lambda t: {k: P.PARCA[f'b{k}'][:3] for k in range(10, 16)}
    kur(P, 'kizil'); a = tb(0); kur(P, ad); b = tb(0); kur(P, 'kizil')
    for k in range(10, 16):
        i = np.flatnonzero(y['tip'] == k)
        if len(i) == 0 or a[k] == b[k]: continue
        o = {10: .42, 11: .5, 12: .22, 13: .40, 14: .5, 15: .5}[k]; t1 = P.SS(0, o, s[i])[:, None]; t2 = P.SS(o, min(o + .45, 1.), s[i])[:, None]; r = lambda q: (lambda A, B, C: (A + (B - A) * t1) + (C - (A + (B - A) * t1)) * t2)(*map(np.array, q)); c[i] = np.clip(c[i] * (r(b[k]) + .0012) / (r(a[k]) + .0012), .001, .85)
    return c.astype(np.float32)
