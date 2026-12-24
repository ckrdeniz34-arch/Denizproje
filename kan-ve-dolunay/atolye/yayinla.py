"""Yayın klasörünü kurar: yayin/ altında index.html, css, js, lib, ses ve sıkıştırılmış veri (webp + gzip'li paketler).
Çalıştır: python3 atolye/yayinla.py   (kan-ve-dolunay klasöründen; Pillow ve numpy ister)"""
import os, re, json, gzip, base64, shutil, sys, numpy as np
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V, Y = K + '/veri/', K + '/yayin/'
os.system(f'{sys.executable} {K}/atolye/liste.py')
html = open(K + '/index.html', encoding='utf8').read(); js = re.findall(r'<script src="([^"]+)"', html); css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html)
shutil.rmtree(Y, ignore_errors=True); os.makedirs(Y + 'veri'); kaynak = ''.join(open(f'{K}/{j}', encoding='utf8').read() for j in js if not j.startswith('lib/'))
for f in js + css: os.makedirs(os.path.dirname(Y + f), exist_ok=True); shutil.copy(f'{K}/{f}', Y + f)
if os.path.isdir(K + '/ses'): shutil.copytree(K + '/ses', Y + 'ses')
# ---- kullanılan modeller: yerleşim dosyalarında ve oyun listesinde adı geçenler ----
adlar = sorted({f[:-5] for f in os.listdir(V) if f.endswith('.json')}); kul = [a for a in adlar if re.search(r"""['"`/]%s['"`.]""" % re.escape(a), kaynak) or a in ('k_insan', 'k_kurtadam', 'k_kurt')]; print('modeller:', ' '.join(kul)); print('kullanilmayan:', ' '.join(a for a in adlar if a not in kul))
# ---- resimler ----
DOKU = {'arazi1': 90, 'arazi2': 90, 'zemin_renk': 86, 'zemin_yuk': 80, 'zemin_normal': 86, 'yapi_renk': 84, 'yapi_normal': 84, 'dalga': 88, 'yaprak': 88, 'efekt': 90}
def webp(ad, q, enb=0):
    im = Image.open(V + ad + '.png')
    if enb and im.width > enb: im = im.resize((enb, enb * im.height // im.width), Image.LANCZOS)
    im.save(Y + 'veri/' + ad + '.webp', quality=q, method=6, alpha_quality=100, exact=True)
for ad, q in DOKU.items():
    if os.path.exists(V + ad + '.png'): webp(ad, q)
for a in kul:
    for s, q in (('renk', 86), ('normal', 88), ('ek', 84)):
        if os.path.exists(f'{V}{a}_{s}.png'): webp(f'{a}_{s}', q, 0 if s == 'renk' else 512)  # normal ve ek dokular 512: grafik belleği
def kot(ad, n):
    h = np.fromfile(f'{V}{ad}.bin', '<f4').reshape(n, n); a, b = float(h.min()), float(h.max()); q = np.round((h - a) / (b - a) * 65535).astype(int); Image.fromarray(np.stack([q >> 8, q & 255, 0 * q], -1).astype('u1')).save(f'{Y}veri/{ad}.webp', lossless=True, quality=100, method=6, exact=True); return [a, b]
KOT = {'yuk': kot('yuk', 1024), 'su': kot('su', 256)}
# ---- paketler: json ve bin'ler, her biri en çok ~3 MB ----
liste, pk, boy, n = {}, {}, 0, 0
def yaz():
    global pk, boy, n
    if pk: json.dump(pk, open(f'{Y}veri/paket-{n}.json', 'w')); n += 1; pk, boy = {}, 0
# birinci aşamada (seçim ekranından önce) gerekenler ayrı paketlerde: hareketler, iki kahraman, orman
orman = open(K + '/js/45-yer-orman.js', encoding='utf8').read() if os.path.exists(K + '/js/45-yer-orman.js') else ''
ilk = ['k_insan', 'k_kurtadam', 'k_kurt', 'zifir', 'ayaz', 'kankilici'] + [a for a in kul if re.search(r"""['"`]%s['"`]""" % re.escape(a), orman) or a == 'orman']; ilk = [a for i, a in enumerate(ilk) if a in kul and a not in ilk[:i]]
sira = ilk + ['|'] + [a for a in kul if a not in ilk]
for a in sira:
    if a == '|': yaz(); print('birinci aşama paketleri', n, 'adet:', ' '.join(ilk)); continue
    for e in ('.json', '.bin'):
        b = open(V + a + e, 'rb').read(); t = base64.b64encode(gzip.compress(b, 9, mtime=0)).decode()
        if boy + len(t) > 3e6: yaz()
        pk[a + e] = t; boy += len(t); liste[a + e] = n
yaz()
boyut = lambda p: sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)
top = boyut(Y); open(Y + 'js/02-liste.js', 'w', encoding='utf8').write('/* yayin betiği üretir: hangi dosya hangi pakette */\nKD.Y0 = ' + json.dumps(dict(liste=liste, kot=KOT, bayt=boyut(Y + 'veri')), separators=(',', ':')) + ';\n')
h = html.replace('<script src="js/00-temel.js"></script>', '<script src="js/00-temel.js"></script>\n<script src="js/02-liste.js"></script>'); open(Y + 'index.html', 'w', encoding='utf8').write(h)
fs = sorted(((os.path.getsize(os.path.join(d, f)), os.path.relpath(os.path.join(d, f), Y)) for d, _, q in os.walk(Y) for f in q), reverse=True); print('dosya', len(fs), 'toplam MB', round(boyut(Y) / 1e6, 2)); [print(f'{b / 1024:8.0f} KB {f}') for b, f in fs[:24]]
