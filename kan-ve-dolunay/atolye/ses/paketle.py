"""Efektleri tek şeride dizer (32 kHz tek kanal), müziği yazar, MP3'e çevirir, tabloyu (ses.json) üretir.
python paketle.py efekt | muzik | tablo"""
import sys, json, os, subprocess, importlib, time
from kit import *
import kit as K
CIK = '/home/user/Denizproje/kan-ve-dolunay/ses/'; os.makedirs(CIK, exist_ok=True); SR2 = 32000; IM = 960  # im: dosya başındaki eşik darbesi 30 ms'de
alt = lambda x: sg.resample_poly(x, 2, 3)
def don32(x): N = len(x); m = N * 2 // 3; X = rfft(x); Y = np.zeros(m // 2 + 1, complex); k = min(len(X), len(Y)); Y[:k] = X[:k]; return irfft(Y, m) * m / N
def mp3(x, ad, kbps, kes=None):
    yaz(f'ara/{ad}.wav', x, SR2); k = ['ffmpeg', '-y', '-loglevel', 'error', '-i', f'ara/{ad}.wav', '-ac', '1', '-ar', '32000', '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-compression_level', '0', '-write_xing', '0', '-id3v2_version', '0', '-map_metadata', '-1']; k += ['-cutoff', str(kes)] if kes else []; subprocess.run(k + [CIK + ad + '.mp3'], check=True)
    b = os.path.getsize(CIK + ad + '.mp3'); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', CIK + ad + '.mp3', '-c:a', 'pcm_s16le', f'ara/{ad}_geri.wav'], check=True); y, _ = oku(f'ara/{ad}_geri.wav'); i = int(np.argmax(np.abs(y[:6000]))); kay = i - IM; n = min(len(x), len(y) - kay); d = y[kay:kay + n] if kay >= 0 else np.concatenate([np.zeros(-kay), y])[:n]; g = 10 * np.log10(np.mean(x[:n] ** 2) / np.mean((x[:n] - d) ** 2)); print(f'{ad}.mp3 {b/1024:.0f} KB  eşik {i} (kayma {kay})  SNR {g:.1f} dB'); return b
TOH = json.load(open('tohum.json')) if os.path.exists('tohum.json') else {}  # kulağın seçtiği çekimler
DOL = dict(uyandir=1.1, sicradi=1.1, inis_agir=1, yere_vur=1, vurus_agir=.8, vurus_pence=.6, vurus_kilic=.5, muhur_kirildi=.8, nobet_dustu=.6, kanli_ay_patla=.8, yer_catlak=.7, kalp=1.3, dusus_k=.7, inis_cizme=.7, inis_pati=.7, dortnal=.9, hasar_v=.7, hasar_k=.7, komutan=.4, v4_kesik=.5, emis_v=.5, tutulma=.3, adim_ot=.5, adim_tas=.3, adim_pati=.6, yer_adi=.4, tekme=.5, kapma=.4, isirik=.6, yudum=.6, kalkan=.2, kalkan_kir=.4, dolunay=.4, tas_uyandi_v=.2, tas_uyandi_k=.2, bolge_dustu=.4, kart_sec=.3, insana_don=.3, sicra=.4)
def dolgun(x, k):  # telefon hoparlörü bası çalamaz: kalın vuruşun üst seslerini üret, tepeyi yuvarla
    x = x / (np.max(np.abs(x)) + 1e-9); lo = ag(x, 230, 2); e = izle(lo, .0015, .05); h = np.tanh(lo / (e + .015) * 2.2) * e; h = yg(ag(h, 1700, 2), 260, 2); y = x + 1.7 * k * h; y = y / np.max(np.abs(y)); s = 1 + 1.5 * k; return np.tanh(y * s) / np.tanh(s)
def gurluk(y):  # 32 kHz ses: telefonda 120 ms içindeki en yüksek K ağırlıklı seviye
    q = np.concatenate([sg.resample_poly(y, 3, 2), np.zeros(ns(.13))]); w = ns(.12); f = lambda z: 10 * np.log10(np.max(np.convolve(z * z, np.ones(w) / w, 'valid')[::64]) + 1e-12); return .7 * f(raf2(telefon(q), SR)) + .3 * f(raf2(q, SR))
def serit(moduller, dosya, ad, kbps):
    T = {}; par = [np.zeros(IM), np.array([.95]), np.zeros(4800 - IM - 1)]; t = 4800; SES = {}
    for m in moduller: SES.update(importlib.import_module(m).SES)
    for nm, s in SES.items():
        if s.get('dosya', 'efekt') != dosya or s.get('atla'): continue
        T[nm] = dict(p=[], g=1); LL = [];
        if s.get('tp'): T[nm]['tp'] = s['tp']
        for i in range(s['cesit']):
            K.tohum(TOH.get(f'{nm}{i}', sum(map(ord, nm)) * 97 + i * 13 + 5)); x = s['f'](i); 
            if s.get('dongu'): X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); x = irfft(X / (1 + (45 / np.maximum(f, 1)) ** 4) ** .5, len(x)); x = dolgun(np.tile(x, 3), DOL[nm])[len(x):2 * len(x)] if nm in DOL else x; y = don32(x); y = y / np.max(np.abs(y)) * db(-3); LL.append(gurluk(y)); q = 2400; par += [y[-q:], y, y[:q], np.zeros(800)]; T[nm]['p'].append([t + q, len(y)]); T[nm]['d'] = 1; t += len(y) + 2 * q + 800
            else:
                x = sonla(yg(x, 45, 2), .0008, s.get('kuyruk', .03)); x = sonla(dolgun(x, DOL[nm]), .0005, .02) if nm in DOL else x; y = alt(x); y = y / np.max(np.abs(y)) * db(-3); LL.append(gurluk(y)); e = np.max(np.abs(y[::-1].reshape(-1)[:len(y) // 32 * 32].reshape(-1, 32)), 1); k = np.argmax(e > db(-46)); y = y[:len(y) - k * 32]; m = min(len(y), 1200); y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2; par += [y, np.zeros(1200)]; T[nm]['p'].append([t, len(y)]); t += len(y) + 1200
        T[nm]['g'] = round(min(1.12, db(-11.5 - float(np.mean(LL)))), 3); T[nm]['L'] = round(float(np.mean(LL)), 1)
    print(' '.join(f"{k}:{v['L']}" for k, v in sorted(T.items(), key=lambda q: q[1]['L'])))
    x = np.concatenate(par); b = mp3(x, ad, kbps); json.dump(dict(T=T, n=len(x), bayt=b), open(f'ara/{ad}.json', 'w')); print(ad, len(T), 'ses', sum(len(v['p']) for v in T.values()), 'parça', round(len(x) / SR2, 1), 'sn'); u = sorted(((sum(p[1] for p in v['p']) / SR2, k) for k, v in T.items()), reverse=True)[:40]; print('en uzunlar', ' '.join(f'{k}:{s:.1f}' for s, k in u))
MZ = dict(tekay_kan=(12, 44, -17), tekay_dolunay=(12, 44, -17), kizilsis=(16, 44, None), kizilsis_ezgi=(16, 36, None), gumusyol=(16, 48, None), gumusyol_ezgi=(16, 36, None), baskin=(8, 52, -16), sontas=(16, 44, -17), kosu=(2, 48, -17), ofke=(2, 48, -17))
def muzik(adlar):
    from calgi import usta, OLCU_N
    J = json.load(open('ara/muzik.json')) if os.path.exists('ara/muzik.json') else {}
    for ad in adlar:
        o, kb, h = MZ[ad]; x = np.load(f'ara/{ad}.npy').astype(float); x = x.mean(0) if x.shape[0] == 2 else x[0]
        if h is not None: x = x * db(h - lufs(x))
        else: x = x * db(3)  # yatak ve ezgi: birlikte -16, tek kanalda yaklaşık yarım güç kaybı geri verilir
        pk = np.max(np.abs(x)); x = x if pk < db(-1.2) else usta(x[None], lufs(x), -1.5)[0]; y = don32(x); q = 3200; assert len(y) == 106668 * o, (len(y), 106668 * o)
        z = np.concatenate([np.zeros(IM), [.95], np.zeros(4800 - IM - 1), y[-q:], y, y[:q], np.zeros(1600)]); b = mp3(z, ad, kb); J[ad] = dict(bas=4800 + q, uz=len(y), olcu=o, bayt=b); print('   LUFS', round(lufs(x), 1), 'tepe', round(20 * np.log10(np.max(np.abs(x))), 1))
        # dikiş: döngü noktasında fark, komşu farklarla aynı büyüklükte mi
        g, _ = oku(f'ara/{ad}_geri.wav'); i0 = int(np.argmax(np.abs(g[:6000]))) - IM + 4800 + q; d = abs(g[i0 + len(y)] - g[i0]); s = np.sqrt(np.mean((g[i0:i0 + 400] - g[i0 + len(y):i0 + len(y) + 400]) ** 2)); print(f'   dikiş: ani fark {d:.4f}, çevre farkı {s:.4f}, ses {np.std(g[i0:i0+4000]):.3f}')
    json.dump(J, open('ara/muzik.json', 'w'))
def tablo():
    J = json.load(open('ara/muzik.json')); O = {'im': IM, 'sr': SR2, 'olcu': 106668, 'dosya': {}, 'ses': {}, 'muzik': {}}
    for ad in ('efekt', 'hikaye'):
        if not os.path.exists(f'ara/{ad}.json'): continue
        S = json.load(open(f'ara/{ad}.json')); O['dosya'][ad] = [S['n'], S['bayt']]
        for k, v in S['T'].items(): O['ses'][k] = {a: b for a, b in v.items() if a != 'L'}; O['ses'][k].update({'f': ad} if ad != 'efekt' else {})
    for k, v in J.items(): O['muzik'][k] = [v['bas'], v['uz'], v['olcu'], v['bayt']]
    json.dump(O, open(CIK + 'ses.json', 'w'), separators=(',', ':')); top = sum(os.path.getsize(CIK + f) for f in os.listdir(CIK)); print('ses.json', os.path.getsize(CIK + 'ses.json'), 'bayt; klasör', round(top / 1e6, 2), 'MB'); print({f: round(os.path.getsize(CIK + f) / 1024) for f in sorted(os.listdir(CIK))})
if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'efekt': serit(['efekt4'], 'efekt', 'efekt', int(sys.argv[2]) if len(sys.argv) > 2 else 48)
    elif a == 'hikaye': serit(['efekt4'], 'hikaye', 'hikaye', 48)
    elif a == 'muzik': muzik(sys.argv[2:] or [k for k in MZ if os.path.exists(f'ara/{k}.npy')])
    tablo() if os.path.exists('ara/muzik.json') else None
