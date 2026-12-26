"""Sisli Liman araçlarının kendi doku katmanları (512, normaller de 512): 0 katranlı borda, 1 dövme demir levha (2 x 2 perçinli levha), 2-3 balina derisi (liman_balina.py pişirir).
PY liman_doku.py        -> LEJ/doku_katran.npz, doku_plaka.npz + önizleme
PY liman_doku.py topla  -> veri/arac_liman_renk.png (512 x 2048), veri/arac_liman_ek.png (512 x 2048: normal xy, pürüz)
Eski beş katman (kiriş, kalas, demir, bez, halat) arac_renk.png'den gelir; burada tekrarlanmaz."""
from dokular import *
LEJ = os.environ.get('LIMAN_ARA', '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/arac/is/'); os.makedirs(LEJ, exist_ok=True)
def k_katran():
    """4,8 m x 2,4 m: sekiz sıra 30 cm'lik borda tahtası; üstü kat kat katran, derzleri üstüpüyle basılmış, yer yer aşınıp tahtası çıkmış, tuz lekeli"""
    s_ = 8; k = np.floor(v_ * s_).astype(int); y = v_ * s_ - k; R = np.random.default_rng(21); kay = R.random(s_); ton = R.uniform(.80, 1.22, s_); d, b = damar(23, np.mod(u_ + kay[k], 1), v_, 58, 4); c = catlak(27, 22, (.04, .18), .0011); ek = np.array([.11, .58, .31, .84, .47, .69, .20, .93])[k]; du = (u_ - ek + .5) % 1 - .5
    m = np.minimum(y, 1 - y); der = np.maximum(ss(.075, .030, m), ss(.0040, .0018, abs(du))); dudak = np.exp(-((m - .095) / .030) ** 2) * (.4 + .6 * dg(18, 3, 71, 3))  # derzden taşan katran dudağı
    asin = ss(.56, .74, .55 * dg(5, 11, 72, 5) + .30 * dg(2, 3, 73, 3) + .20 * d) * ss(.04, .16, m)  # katranı aşınan sırtlar
    akma = ss(.60, .86, dg(46, 3, 74, 3)) * ss(.35, .7, dg(9, 5, 75, 2)); kabar = dg(34, 26, 76, 4); civ = np.zeros((N, N))
    for e in (-.016, .016, .25, .5, .75):
        for q in (.26, .74): civ = np.maximum(civ, ss(.0052, .0036, np.hypot((u_ - ek - e + .5) % 1 - .5, (y - q) / s_ * .5 * 2)))
    h = .0030 * ss(0, .14, m) - .011 * der + .0045 * dudak + .0016 * akma * (1 - asin) + .0011 * kabar * (1 - .7 * asin) + .0010 * d * asin - .003 * c * asin + .0016 * civ; o = oyuk(h, 6)
    kat = karis(lin('#2b2320'), lin('#463b34'), dg(4, 7, 77, 5)); r = karis(kat, karis(lin('#4d4236'), lin('#6f6353'), d), asin * .62); r = r * ton[k][..., None]; r = karis(r, lin('#8d8a83'), .30 * ss(.60, .82, dg(3, 5, 78, 5)) * (1 - .5 * asin))  # kurumuş tuz
    r = r * (1 + .30 * o - .60 * der + .10 * akma)[..., None]; pas = np.maximum(civ, np.roll(yk(civ, (9, 2)) * 3.4, 7, 0)); r = karis(r, lin('#4a2a19'), np.clip(.50 * pas, 0, .75)); r = karis(r, lin('#2c2b2b'), civ * .8)
    p = .56 - .16 * akma + .10 * (kabar - .5) - .10 * dudak + .24 * asin + .10 * der * 0 + .14 * ss(.60, .82, dg(3, 5, 78, 5)); return r, h, np.clip(p, .26, .95), (512 / 4.8, 512 / 2.4)
def k_plaka():
    """4,8 m x 3,4 m: 2 x 2 dövme levha (her biri 2,4 x 1,7 m). Kenar boyunca iki parmak perçin, çekiç çukurları, bindirme payı, perçinden sızan pas"""
    s2 = 2; iu, iv = np.floor(u_ * s2).astype(int), np.floor(v_ * s2).astype(int); x = (u_ * s2 - iu) * 2.4; y = (v_ * s2 - iv) * 1.7; kim = iu + iv * 2; R = np.random.default_rng(33); ton = np.array([.86, 1.10, 1.20, .92])[kim]
    kx, ky = np.minimum(x, 2.4 - x), np.minimum(y, 1.7 - y); ke = np.minimum(kx, ky); der = ss(.026, .008, ke)
    P = R.random((760, 2)); t = cKDTree(P, boxsize=1.0); dd, ii = t.query(np.stack([u_, v_], -1).reshape(-1, 2), k=2); d0, d1 = dd[:, 0].reshape(N, N), dd[:, 1].reshape(N, N); cek = 1 - yk(np.clip(d0 / .034, 0, 1) ** 2, 1.3); cuk = R.random(760)[ii[:, 0]].reshape(N, N)  # çekiç yüzleri
    per = np.zeros((N, N)); golge = np.zeros((N, N))
    def perc(cx, cy, r=.062): # hücre içindeki perçin
        nonlocal per, golge; q = np.hypot(x - cx, y - cy); per = np.maximum(per, np.sqrt(np.clip(1 - (q / r) ** 2, 0, 1))); golge = np.maximum(golge, ss(r * 1.9, r * 1.02, q))
    for i in range(6):
        for cy in (.13, 1.57): perc(.15 + i * .42, cy)
    for j in range(1, 4):
        for cx in (.15, 2.25): perc(cx, .13 + j * .36)
    bel = np.where(kim % 3 == 0, ss(.05, .03, abs(x - 1.2)), 0)  # iki levhada ortadan geçen kuşak
    ps = dg(6, 7, 81, 6); akis = np.zeros((N, N)); pm = (per > .2).astype(float)
    for a in range(1, 46): akis = np.maximum(akis, np.roll(pm, a, 0) * (1 - a / 46) * (np.roll(cuk, a, 0) > .35))
    akis = yk(akis, (2, 1.1)) * (.35 + .65 * dg(60, 4, 82, 3)); alt = ss(1.10, 1.66, y) * .5; pas = np.clip(ss(.61, .80, ps + .20 * der + .10 * alt + .09 * (dg(44, 44, 83, 3) - .5)) + .80 * akis + .45 * golge * (1 - per) * ss(.42, .62, ps), 0, 1)
    h = -.0062 * cek + .0020 * (cuk - .5) + .0030 * dg(5, 5, 84, 4) - .016 * der + .026 * per + .010 * bel - .0010 * pas * dg(64, 64, 85, 3) + .010 * ss(.0, 1.7, y); h = h - .010 * ss(.0, 1.7, y) + .0045 * ss(.12, .02, ke) * (1 - der); o = oyuk(h, 7) * .7
    c = karis(lin('#53565a'), lin('#6e7276'), dg(7, 6, 86, 5)); c = karis(c, lin('#3a3c40'), .55 * ss(.42, .74, dg(6, 7, 87, 5))); c = c * ton[..., None]; c = karis(c, lin('#8f9498'), .45 * per * (1 - pas)); c = karis(c, karis(lin('#3f261b'), lin('#6e4630'), dg(26, 26, 88, 4)), pas * .80); c = c * (1 + .28 * o - .70 * der - .35 * golge * (1 - per))[..., None]
    p = np.clip(.36 + .16 * dg(14, 14, 89, 3) - .06 * cek + .40 * pas + .25 * der, .24, .96); return c, h, p, (512 / 4.8, 512 / 3.4)
def yaz1(ad, c, h, p, g):
    n = normal(h, g); e = np.concatenate([n[..., :2] * .5 + .5, p[..., None]], -1); np.savez_compressed(LEJ + f'doku_{ad}.npz', renk=np.clip(c, .003, .95).astype('f4'), ek=e.astype('f4')); print(ad, 'ort', np.round(c.mean((0, 1)), 3), 'pürüz', round(float(p.mean()), 2), 'normal', np.round(abs(n[..., :2]).mean(), 3)); return c, n, p
if __name__ == '__main__':
    from PIL import Image
    im = lambda a, y: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(y)
    if 'topla' in sys.argv:
        L = [np.load(LEJ + f'doku_{a}.npz') for a in ('katran', 'plaka', 'balina0', 'balina1')]; im(srgb(np.concatenate([q['renk'] for q in L])), OYUN + 'veri/arac_liman_renk.png'); im(np.concatenate([q['ek'] for q in L]), OYUN + 'veri/arac_liman_ek.png'); print([(a, os.path.getsize(OYUN + 'veri/' + a) // 1024) for a in ('arac_liman_renk.png', 'arac_liman_ek.png')])
    else:
        S = []
        for ad, f in (('katran', k_katran), ('plaka', k_plaka)):
            c, n, p = yaz1(ad, *f()); G = birim(A3(-.45, -.55, .55)); l = np.clip(n @ G, 0, 1); hh = birim(G + [0, 0, 1]); sp = np.clip(n @ hh, 0, 1) ** (2 / np.clip(p, .1, 1) ** 4) * (.35 if ad == 'plaka' else .10) / p ** 2 * .35; S.append(np.concatenate([srgb(np.clip(c * 2.2, 0, 1)), srgb(np.clip(c * (l * 2.4 + .3)[..., None] * 1.6 + sp[..., None], 0, 1))], 0))
        im(np.concatenate(S, 1), LEJ + 'doku_bak.png')
