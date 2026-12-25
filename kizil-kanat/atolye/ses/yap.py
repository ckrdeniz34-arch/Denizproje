"""Sesleri üretip geçici klasöre (ara/*.npy) koyar, ölçer, resmini çizer.  python yap.py <modül> [ad ad ...] [--resim dosya.png] [--sutun 4]"""
import sys, importlib, time, os, traceback
from sentez import *
def yaz1(n, x, s=0):
    o = olc(x); m = x if x.ndim == 1 else x.mean(0); tl = telefon(m); print(f"{n:14s} {o['sn']:5.2f}s tepe@{o['tepe_an']:.2f} an {o['anlik']:5.1f} tel {anlik(tl):5.1f} mrk {o['merkez']:5d} {o['bant']} | {ad(m, 4)} || tel: {ad(tl, 2)} [{s:.1f}]", flush=True)
def yap(modul, adlar=None):
    m = importlib.import_module(modul); os.makedirs(IS + 'ara', exist_ok=True); O = []
    for ad_, s in m.SES.items():
        if adlar and ad_ not in adlar: continue
        for i in range(s['n']):
            t = time.time()
            try: x = np.asarray(s['f'](i), float); assert np.isfinite(x).all(), 'sonsuz'
            except Exception: print('HATA', ad_, i, traceback.format_exc().strip().splitlines()[-3:], flush=True); continue
            x = x / np.max(np.abs(x)) * .89; np.save(f'{IS}ara/{ad_}.{i}.npy', x.astype('f4')); O.append((f'{ad_}.{i}', x)); yaz1(f'{ad_}.{i}', x, time.time() - t)
    return O
if __name__ == '__main__':
    a = sys.argv[1:]; res = a[a.index('--resim') + 1] if '--resim' in a else None; su = int(a[a.index('--sutun') + 1]) if '--sutun' in a else 4; a = a[:min([a.index(q) for q in ('--resim', '--sutun') if q in a] or [len(a)])]
    O = yap(a[0], a[1:])
    if res: resim(O, res, sutun=su, en=400, boy=120)
