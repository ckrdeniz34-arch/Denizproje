"""Üretilmiş sesleri (ara/*.npy) şeritlere dizer, eşit duyulan gürlüğe ayarlar, mp3 yapar, ses/ses.json'u yazar.
python paketle.py [şerit ...]   (boş: hepsi)     python paketle.py tablo   (yalnız json)
Her şeridin başında 30. ms'de tek örneklik bir darbe vardır: tarayıcılar mp3'ü değişik uzunlukta boşlukla açar, oyun yerleri bu darbeye göre bulur."""
import sys, json, os, subprocess, glob
from alet import *
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); CIK = KOK + '/ses/'; IM = 960; SR2 = 32000; HEDEF = -14.
SERIT = {  # ad: (kbit/sn, kanal, sesler)
    'ejder': (96, 1, 'dokun onay geri yukselt yildiz kilit kor top_hazir top_yok kalp_az kukreme kukre_kisa ejder_aci ejder_olum kukre_uzak hirla nefes_al nefes_ver burun cene kanat kanat_kalk kanat_topla inis pence pul ye firlat alev alev_bas alev_bit top_at top_uc ruzgar1 ruzgar2 ruzgar3 dalis su_yala su_buyuk su_kucuk'),
    'savas': (80, 1, 'patlama fici tutustu ates orman_atesi cizirti tas_vur tas_yikil kule moloz cam ahsap_kir balista_kur mancinik_kur balista_nisan balista_at dev_balista mancinik civata_gec ok_gec ok_vizilti ok_at yaylim yay_ger ok_yagmuru ok_saplan civata_saplan civata_yer demir_sek fici_gec carpma can boru ciglik bagir panik cenk koyun inek at marti karga gicirti kiyi selale kalp yumurta_al catla dogum yavru'),
    'gol': (96, 2, 'ort_gol'), 'liman': (96, 2, 'ort_liman'), 'karli': (96, 2, 'ort_karli cig'), 'firtina': (96, 2, 'ort_firtina gok_gur'), 'kul': (96, 2, 'ort_kul lav')}
def tepe_an(x): e = np.convolve(x * x, np.ones(256) / 256, 'same'); return int(np.argmax(e))
def seviye(x): return .45 * anlik(x) + .55 * anlik(telefon(x))  # kulaklık ve telefon hoparlörü birlikte
def kucult(x, dongu):  # 44,1 -> 32 kHz
    if dongu:
        N = x.shape[-1]; m = int(round(N * SR2 / SR)); X = rfft(x); Y = np.zeros(x.shape[:-1] + (m // 2 + 1,), complex); k = min(X.shape[-1], Y.shape[-1]); Y[..., :k] = X[..., :k]; return irfft(Y, m) * m / N
    return sg.resample_poly(x, 320, 441, axis=-1)
def mp3(x, yol, kbps, sr=SR2):
    import soundfile as sf; w = IS + 'ara/_gecici.wav'; sf.write(w, np.clip(np.atleast_2d(x).T, -1, 1), sr, subtype='FLOAT'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', w, '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-compression_level', '0', '-write_xing', '0', '-id3v2_version', '0', '-map_metadata', '-1', yol], check=True)
def geri(yol, kanal, sr=SR2): b = subprocess.run(['ffmpeg', '-v', 'error', '-i', yol, '-f', 'f32le', '-ac', str(kanal), '-'], capture_output=True, check=True).stdout; return np.frombuffer(b, '<f4').reshape(-1, kanal).T
def serit(ad):
    kb, kn, adlar = SERIT[ad]; z = lambda n: np.zeros((kn, n)); d = z(4800); d[:, IM] = .95; par = [d]; t = 4800; T = {}; top = []
    for s in adlar.split():
        F = sorted(glob.glob(f'{IS}ara/{s}.[0-9].npy'))
        if not F: print('  YOK', s); continue
        X = [np.load(f).astype(float) for f in F]; don = DONGU.get(s, 0); L = [seviye(x if x.ndim == 1 else x.mean(0)) for x in X]; Y = []
        for x, l in zip(X, L):
            x = np.atleast_2d(x); x = x * db(np.mean(L) - l); x = np.repeat(x, kn, 0) if x.shape[0] < kn else x.mean(0, keepdims=True) if x.shape[0] > kn else x; Y.append(x)
        p = max(np.max(np.abs(x)) for x in Y); k = db(-2.) / p; P = []
        for x in Y:
            y = kucult(x * k, don); m = np.abs(y).max(0)
            if don: q = 2400; n = y.shape[1]; par += [y[:, -q:], y, y[:, :q], z(640)]; P.append([t + q, n]); t += n + 2 * q + 640; continue
            e = np.array([m[i:i + 160].max() for i in range(0, len(m), 160)]); u = np.where(e > db(-50) * m.max())[0]; a = max(0, u[0] * 160 - 32) if u[0] > 1 else 0; e2 = np.where(e > db(-39 if len(m) > 48000 else -43) * m.max())[0]; b = min(len(m), (e2[-1] + 1) * 160); y = y[:, a:b].copy(); f = min(1600, y.shape[1] // 4); y[:, -f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2; P.append([t, y.shape[1], tepe_an(y.mean(0))]); par += [y, z(960)]; t += y.shape[1] + 960
        T[s] = dict(f=ad, p=P, g=round(float(db(HEDEF - (np.mean(L) + 20 * np.log10(k)))), 3)); top.append((sum(q[1] for q in P) / SR2, s))
        if don: T[s]['d'] = 1
    x = np.concatenate(par, 1); yol = CIK + ad + '.mp3'; os.makedirs(CIK, exist_ok=True); mp3(x, yol, kb); y = geri(yol, kn); i = int(np.argmax(np.abs(y[0, :6000]))); kay = i - IM; n = min(x.shape[1], y.shape[1] - max(0, kay)); a = x[:, :n]; g = y[:, kay:kay + n] if kay >= 0 else np.concatenate([np.zeros((kn, -kay)), y], 1)[:, :n]; snr = 10 * np.log10(np.mean(a ** 2) / np.mean((a - g) ** 2)); print(f'{ad}: {len(T)} ses, {x.shape[1] / SR2:.1f} sn, {os.path.getsize(yol) / 1024:.0f} KB, kayma {kay}, SNR {snr:.1f} dB, çözülünce {x.size * 4 / 1e6:.1f} MB'); print('   en uzunlar', ' '.join(f'{b}:{a:.1f}' for a, b in sorted(top, reverse=True)[:14])); print('   kazanç', ' '.join(f"{k}:{v['g']}" for k, v in sorted(T.items(), key=lambda q: -q[1]['g'])[:60]))
    json.dump(dict(T=T, n=x.shape[1], bayt=os.path.getsize(yol), kanal=kn), open(f'{IS}ara/{ad}.json', 'w'))
def tablo():
    O = dict(v=1, sr=SR2, im=IM, serit={}, ses={}, muzik={})
    for ad in SERIT:
        p = f'{IS}ara/{ad}.json'
        if os.path.exists(p) and os.path.exists(CIK + ad + '.mp3'): d = json.load(open(p)); O['serit'][ad] = dict(n=d['n'], bayt=d['bayt'], kanal=d['kanal']); O['ses'].update(d['T'])
    p = IS + 'ara/muzik.json'
    if os.path.exists(p): O['muzik'] = json.load(open(p))
    json.dump(O, open(CIK + 'ses.json', 'w'), separators=(',', ':')); print('ses.json', os.path.getsize(CIK + 'ses.json'), 'bayt;', len(O['ses']), 'ses,', sum(len(v['p']) for v in O['ses'].values()), 'çeşit; klasör', round(sum(os.path.getsize(CIK + f) for f in os.listdir(CIK)) / 1e6, 2), 'MB')
DONGU = {k: 1 for k in 'alev top_uc ruzgar1 ruzgar2 ruzgar3 dalis su_yala ates orman_atesi can panik cenk kiyi selale kalp ort_gol ort_liman ort_karli ort_firtina ort_kul lav'.split()}
if __name__ == '__main__':
    a = sys.argv[1:]
    if a != ['tablo']:
        for s in a or SERIT: serit(s)
    tablo()
