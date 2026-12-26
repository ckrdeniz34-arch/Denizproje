"""Birleşik yontuya pul, renk ve ısı maskesi: ham.npz + ham_parca.npz -> yuksek.npz + yuksek_parca.npz (öteki renkler renk_<ad>).
python deri.py [--giris ham] [--cikis yuksek] [--renkler] [--karin var|yap] [--kose 4400000] [--boya]   (--boya: pullar kayıttan, yalnız renkler yeniden)"""
from ortak import *
import pul as P, renkler as R, incelik as I
al = lambda ad, y: sys.argv[sys.argv.index(ad) + 1] if ad in sys.argv else y
BURUN = np.array([(.150, 1.806, -7.775), (.105, 1.808, -7.750), (.070, 1.800, -7.68)])  # burun deliğinin ekseni (dıştan içe)
def isi_deri(v, n, tip, oyuk, bv, lev=None):
    """İçerideki ateşin göründüğü yerler 0-1: boğaz, göğüs ve karın önünde pul araları, burun delikleri, ağız içi"""
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]; K = np.array(ISK['kesit']); cy, en, ust, alt = (np.interp(z, K[:, 0], K[:, k]) for k in (1, 2, 3, 4)); a = np.arctan2(x / en, -(y - cy) / alt) / np.pi  # 0 karın .. 1 sırt
    boy = np.interp(z, [-7.0, -6.5, -6.0, -5.0, -3.4, -2.0, -1.0, -.2, .8], [.0, .55, .95, 1., .92, .80, .55, .25, .0]); gen = np.interp(z, [-6.5, -5.5, -3., -1.5, -.4, .8], [.34, .46, .50, .46, .36, .22]); bol = boy * kay(gen + .14, gen - .10, a); bol = bol * np.where(z > -2.6, kay(.40, .75, bv[:, 0] / np.maximum(bv[:, :5].sum(1), 1e-6)), 1.)  # bacaklar yanmaz
    r = bol * kay(.34, .92, oyuk)
    if lev is not None: E_, lv = lev; r = np.where(lv, np.maximum(r, bol * .92 * kay(.0145, .0035, E_) * (.72 + .28 * np.sin(z * 9. + x * 5.))), r)  # karın levhalarının arka kenarı ince kor çizgisi
    ag = tip == 2; r = np.where(ag, np.interp(z, [-7.9, -7.4, -6.9, -6.45, -6.2], [.10, .22, .50, .90, 1.]), r)
    k = np.flatnonzero((z < -7.55) & (y > 1.70)); q = np.stack([x[k], y[k], z[k]], 1); u = np.linspace(0, 1, 24)[:, None]; hat = np.concatenate([BURUN[0] + (BURUN[1] - BURUN[0]) * u, BURUN[1] + (BURUN[2] - BURUN[1]) * u]); d = np.sqrt(((q[:, None] - hat[None]) ** 2).sum(2)).min(1); r[k] = np.maximum(r[k], .62 * kay(.036, .018, d) * kay(.158, .135, x[k]))
    return np.clip(r, 0, 1).astype(np.float32)
def isi_parca(v, tip, kok): r = np.zeros(len(v), np.float32); m = tip == 14; r[m] = np.interp(v[m, 2], [-7.7, -7.1, -6.5], [.10, .30, .75]); m = tip == 12; r[m] = .30 * (1 - kay(.0, .35, kok[m])); return r
if __name__ == '__main__':
    g, c, kar = al('--giris', 'ham'), al('--cikis', 'yuksek'), al('--karin', 'var'); q = oku(D + g + '_parca.npz'); R.kur(P, 'kizil'); pal = [k for k in R.DERI if k != 'kizil'] if '--renkler' in sys.argv else []; ONB = D + c + '_boya.npz'
    if '--boya' in sys.argv: y = oku(D + c + '.npz'); y = {k: y[k] for k in y if not k.startswith('renk_')}; b = oku(ONB); bv = b['bv']; lev = (b['E'], b['K'] >= int(b['kn0'])); y['renk'], y['puruz'] = R.yeniden(P, b, 'kizil')
    else:
        d = oku(D + g + '.npz'); v, f, a = P.sikla(d['v'], d['f'], {k: d[k] for k in ('akis', 'boyut', 'tip')}, P.hedef_kenar, 6, int(al('--kose', '4400000'))); yaz('sıkıldı', len(v), len(f)); T = R.Tutucu(P); tb = {}; bl0 = P.bolge
        def bl(p, n, S_, K_): r = bl0(p, n, S_, K_); tb.setdefault('bv', r); return r
        P.bolge = bl; s = P.pulla(v, f, a['akis'], a['boyut'], a['tip'], tohum=3, karin=kar, gunluk=lambda *m: yaz(*m)); P.bolge = bl0; T.bitir(); yaz('pullandı'); bv = tb['bv']; lev = (T.a[4], T.a[3] >= int(T.a[15])); T.kaydet(ONB, bv); b = oku(ONB) if pal else None; yaz('boya girdileri')
        if (np.cross(v[f[:, 0]].astype(float), v[f[:, 1]]) * v[f[:, 2]]).sum() < 0: f = f[:, ::-1].copy()
        y = dict(v=s['v'], f=f.astype(np.int32), renk=s['renk'], puruz=s['puruz'], oyuk=s['oyuk'], tip=a['tip'].astype(np.int32), tur='govde', yansima=s.get('yansima', np.ones(len(v), np.float32)))
    dk = q['tip'] == 12; dno = q['no'][dk]; dis = np.array([q['v'][dk][(dno == i) & (q['kok'][dk] < .15)].mean(0) for i in np.unique(dno)]); isl = b['islak'] if b is not None else T.a[19]; y['_islak'] = np.asarray(isl, np.float32)
    if '--boya' not in sys.argv: I.agiz_bicim(P, y, dis)
    R.kur(P, 'kizil'); I.agiz_boya(P, y, dis, y['renk'], y['puruz']); yaz('ağız içi')
    n = P.normaller(y['v'], y['f']); y['isi'] = isi_deri(y['v'], n, y['tip'], y['oyuk'], bv, lev)
    for p in pal: y['renk_' + p] = R.yeniden(P, b, p)[0]; R.kur(P, p); I.agiz_boya(P, y, dis, y['renk_' + p]); yaz('deri', p)
    y.pop('_islak')
    kaydet(D + c + '.npz', **y); R.kur(P, 'kizil'); p = P.giydir(q['v'], q['f'], q['tip'], q['kok'], tohum=3, gunluk=yaz); ek = {}
    for k in pal: ek['renk_' + k] = R.parca_yeniden(P, p, k)
    R.kur(P, 'kizil'); p['_bn'] = P.normaller(p['v'], p['f'])
    m = p['tip'] == 11; p['renk'][m] = np.clip(p['renk'][m] * [.78, .50, .48], .002, 1)  # sırt levhası: aşınması kahverengiye değil koyu bordoya kaçsın
    I.bicaklar(P, p, yaz)
    for k in pal: R.kur(P, k); z = dict(p); z['renk'] = ek['renk_' + k]; z['puruz'], z['oyuk'] = p['puruz'].copy(), p['oyuk'].copy(); I.bicaklar(P, z, lambda *a: None)
    R.kur(P, 'kizil')
    kaydet(D + c + '_parca.npz', v=p['v'], f=p['f'].astype(np.int32), renk=p['renk'], puruz=p['puruz'], oyuk=p['oyuk'], isi=isi_parca(p['v'], p['tip'], p['kok']), tip=p['tip'].astype(np.int32), kok=p['kok'], tur='boynuz', **ek); yaz('BİTTİ')
