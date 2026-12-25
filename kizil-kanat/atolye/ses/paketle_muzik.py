"""Müziği iki ölçülük küçük mp3'lere böler ve art arda tek dosyaya yazar: ses/m_<parça>.mp3; yerleri ara/muzik.json'a (paketle.py tablo -> ses.json).
python paketle_muzik.py [parça ...]     Her dilim: 30. ms'de eşik darbesi, 150. ms'ye kadar sessizlik, 60 ms ön pay, dilim, 60 ms art pay. Oyun dilimleri 24 ms kaynaştırarak dizer."""
import sys, json, os
from alet import *
from paketle import CIK, IM, SR2, mp3, geri, kucult, tablo
O2 = 109760; PAY = 1920; ON = 4800 + PAY; D2 = 2 * O2  # bir ölçü 32 kHz'te 109760 örnek
s_ = lambda *a: [i for b, e in a for i in range(b, e)]
AY = {  # kbit/sn, dilim sırası, nereye döner, girilebilecek cümle başları (sıradaki yer), bitince
    'baslik': (96, s_((0, 12)), 0, None, None),
    'sakin': (96, s_((0, 16), (0, 4), (8, 16), (4, 8), (12, 16)), 0, (0, 4, 8, 12, 16, 20, 24, 28, 32), None),
    'savas': (96, s_((0, 6), (6, 8), (8, 14), (2, 8), (12, 16), (8, 12), (14, 16)), 2, None, None),
    'patron': (96, s_((0, 14), (2, 4), (10, 14), (6, 10), (4, 6)), 2, None, None),
    'zafer': (96, s_((0, 5)), -1, None, 'sakin'), 'huzun': (96, s_((0, 6)), 0, None, None)}
GUR = dict(baslik=1.15, sakin=1.35, savas=1., patron=1.08, zafer=1.6, huzun=1.6)  # oyundaki gürlük payı: uçuşta sahnenin altında, zaferde önde
def bol(ad):
    kb, sira, don, giris, sonra = AY[ad]; x = np.load(f'{IS}ara/m_{ad}.npy').astype(float); olcu = round(x.shape[1] / SR / 3.43); y = kucult(x, True); N = olcu * O2; assert abs(y.shape[1] - N) <= 1, (y.shape, N); y = y[:, :N]; dongu = don >= 0
    if not dongu: y = np.concatenate([y, np.zeros((2, D2))], 1)
    par, veri, G_ = [], b'', []; al = lambda a, b: y[:, np.arange(a, b) % N] if dongu else y[:, np.clip(np.arange(a, b), 0, y.shape[1] - 1)] * (np.arange(a, b) >= 0)
    for i, a in enumerate(range(0, N, D2)):
        n = min(D2, N - a); d = np.zeros((2, 4800)); d[:, IM] = .95; z = np.concatenate([d, al(a - PAY, a + n + PAY), np.zeros((2, 1600))], 1); yol = f'{IS}ara/_dilim.mp3'; mp3(z, yol, kb); b = open(yol, 'rb').read(); par.append([len(veri), len(b), n]); veri += b
        g = geri(yol, 2); k = int(np.argmax(np.abs(g[0, :6000]))) - IM; G_.append(g[:, ON + k - 400:ON + k + n + 400])
    open(f'{CIK}m_{ad}.mp3', 'wb').write(veri); fark = []
    for u, v in zip(sira, sira[1:] + ([sira[don]] if dongu else [])):  # dikişte iki dilimin aynı yeri ne kadar benziyor (doğal sıradaysa aynı olmalı)
        if v == (u + 1) % len(par): p = G_[u][:, -800:]; q = G_[v][:, :800]; fark.append(10 * np.log10(np.mean((p - q) ** 2) / (np.mean(p ** 2) + 1e-12)))
    J = json.load(open(IS + 'ara/muzik.json')) if os.path.exists(IS + 'ara/muzik.json') else {}; e = dict(f='m_' + ad, bpm=round(240 / 3.43, 5), on=ON, par=par, sira=sira, don=don, g=GUR[ad]); 
    if giris: e['giris'] = list(giris)
    if sonra: e['sonra'] = sonra
    J[ad] = e; json.dump(J, open(IS + 'ara/muzik.json', 'w')); print(f'{ad}: {olcu} ölçü, {len(par)} dilim, sıra {len(sira) * 6.86:.0f} sn, {len(veri) / 1024:.0f} KB, dikiş farkı en kötü {max(fark):.0f} dB, LUFS {lufs(y[:, :N], SR2):.1f}, bant {bantlar(x)}')
if __name__ == '__main__':
    for a in sys.argv[1:] or [k for k in AY if os.path.exists(f'{IS}ara/m_{k}.npy')]: bol(a)
    tablo()
