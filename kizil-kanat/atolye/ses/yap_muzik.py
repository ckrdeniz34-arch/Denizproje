"""Müziği çalar (hesaplar).  python yap_muzik.py sakin savas ...   -> ara/m_<parça>.npy (2, n) 44,1 kHz, ara/g_<parça>.npz (dört grup: ezgi, eslik, koro, vurma), resim/m_<parça>.png
python yap_muzik.py --usta sakin ...   notaları yeniden çalmadan gruplardan yeni denge ve son dokunuş (PAY tablosu; parça başına ~20 sn). Sonra paketle_muzik.py"""
import sys, time, muzik, muzik2
from muzik import *
PARCA = dict(muzik.PARCA, **muzik2.PARCA)
PAY = {}  # {'patron': {'vurma': -1.5}} : grup dengesi, dB
def kroma(x, b0, b1):  # ölçülerin nota içeriği (12 perde)
    m = x.mean(0)[int(b0 * O * SR):int(b1 * O * SR)]; X = np.abs(rfft(m * np.hanning(len(m)))) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); k = (f > 60) & (f < 2000); p = np.round(69 + 12 * np.log2(f[k] / 440)).astype(int) % 12; c = np.bincount(p, X[k], 12) ** .5; return c / c.max()
def yaz_(ad_, x, t):
    np.save(f'{IS}ara/m_{ad_}.npy', x.astype('f4')); n = x.shape[1] / SR / O; print(f"{ad_}: {x.shape[1] / SR:.1f} sn = {n:.2f} ölçü, LUFS {lufs(x):.1f}, tepe {20 * np.log10(np.abs(x).max()):.1f}, bant {bantlar(x)}, telefon {lufs(telefon(x.mean(0))):.1f}, {time.time() - t:.0f} sn sürdü | {ad(x.mean(0), 9)}", flush=True)
    AD = 'C C# D Eb E F F# G Ab A Bb B'.split(); print('   ' + ' | '.join(' '.join(AD[i] for i in np.argsort(-kroma(x, b, b + 1))[:4]) for b in range(int(n + .01))), flush=True); e = [round(float(lufs(x[:, int(b * O * SR):int((b + 1) * O * SR)])), 0) for b in range(int(n + .01))]; print('   ölçü gürlükleri', [int(q) for q in e], flush=True)
    resim([(ad_, x.mean(0))], f'{IS}resim/m_{ad_}.png', en=1500, boy=230, sutun=1)
if __name__ == '__main__':
    a = sys.argv[1:]; yeni = '--usta' not in a
    for ad_ in [q for q in a if q != '--usta']:
        t = time.time()
        if yeni: x, k = PARCA[ad_](); np.savez(f'{IS}ara/g_{ad_}.npz', son=np.array(k.son), **k.grup)
        else:
            g = np.load(f'{IS}ara/g_{ad_}.npz'); h, tv, sk = [float(q) for q in g['son']]; x = usta(karistir({k: g[k] for k in g.files if k != 'son'}, **PAY.get(ad_, {})), h, tv, sk)
            if ad_ == 'zafer': x = sonla(x, .002, 1.2)
        yaz_(ad_, x, t)
