"""Yayın klasörünü kurar: yayin/ altında index.html, css, js, lib, ses ve sıkıştırılmış veri (webp + gzip'li paketler).
Çalıştır: python3 atolye/yayinla.py   (kan-ve-dolunay klasöründen; Pillow ve numpy ister)
Yalnız betik ya da biçim değiştiyse: python3 atolye/yayinla.py betik   (bir saniye; veri paketleri olduğu gibi kalır)"""
import os, re, json, gzip, base64, hashlib, shutil, sys, numpy as np
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V, Y = K + '/veri/', K + '/yayin/'
os.system(f'{sys.executable} {K}/atolye/liste.py')
html = open(K + '/index.html', encoding='utf8').read(); js = re.findall(r'<script src="([^"]+)"', html); css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html)

def betikler(liste_js):  # betikler iki dosyada: açılış resmi (küçük, en önce), sonra three.js, sonra oyunun kalanı. Kopan bağlantıda elli küçük dosyadan biri eksik kalmasın
    oku = lambda f: open(f'{K}/js/{f}', encoding='utf8').read(); ad = [os.path.basename(j) for j in js if j.startswith('js/')]; once = ['00-temel.js', '03-ortak.js', '44-baslik.js']; assert all(f in ad for f in once)
    kat = lambda L: ''.join(f'/* ==== {f} ==== */\n{oku(f)}\n;\n' for f in L); os.makedirs(Y + 'js', exist_ok=True)
    for f in [j for j in js if j.startswith('lib/')] + css: os.makedirs(os.path.dirname(Y + f), exist_ok=True); shutil.copy(f'{K}/{f}', Y + f)
    # sürüm damgası: telefon dosyalardan birini önbellekten eski verirse sahne ile oyun ayrı ekran bilir (resim gerilir ya da yükleme takılır). Damgalar tutmazsa dosyalar tazelenir, sayfa bir kez yeniden açılır.
    # Çerçeve yenilemeye izin vermezse (sayfa dört saniye sonra hâlâ buradaysa) ve oyun hiç başlamadıysa taze dosyalar aynı sayfada açılır; yoksa oyuncu yükleme resminde kalırdı
    d = 's' + hashlib.sha1((html + liste_js + ''.join(oku(f) for f in ad) + ''.join(open(f'{K}/{c}', encoding='utf8').read() for c in css)).encode()).hexdigest()[:8]; dosya = json.dumps(css + ['js/acilis.js', 'js/oyun.js'])
    taze = "KD.tazele = () => { if (KD.taz) return true; if (/taze$/.test(location.hash)) return false; KD.taz = 1; Promise.all(%s.map(u => fetch(u, { cache: 'reload' }).catch(() => 0))).then(() => { location.hash += (location.hash ? '&' : '') + 'taze'; location.reload(); setTimeout(() => { if (KD.OYUN_SURUM) return; document.getElementById('arayuz').textContent = ''; window.KD = {}; for (const u of ['js/acilis.js', 'js/oyun.js']) { const s = document.createElement('script'); s.async = false; s.src = u; document.body.appendChild(s); } }, 4000); }); return true; };\n" % dosya
    bak = "KD.SURUM = '%s'; addEventListener('load', () => { if (KD.OYUN_SURUM !== KD.SURUM || KD.Ekran.kok === document.body || getComputedStyle(document.documentElement).getPropertyValue('--surum').trim() !== KD.SURUM) KD.tazele(); });\n" % d
    open(Y + css[0], 'a', encoding='utf8').write('\n:root{--surum:%s}\n' % d)
    open(Y + 'js/acilis.js', 'w', encoding='utf8').write(kat(once[:1]) + taze + bak + liste_js + kat(once[1:]) + "KD.Baslik.kur(document.getElementById('arayuz'));\n")
    open(Y + 'js/oyun.js', 'w', encoding='utf8').write("if (KD.SURUM !== '%s') { %s if (KD.tazele()) throw new Error('eski dosya, sayfa tazeleniyor'); } KD.OYUN_SURUM = '%s';\nKD.Baslik.ilerle(.06);\n" % (d, taze.strip(), d) + kat([f for f in ad if f not in once]))
    h, c = re.subn(r'(?:<script src="[^"]+"></script>\s*)+', '<script src="js/acilis.js"></script>\n<script src="lib/three.js"></script>\n<script src="js/oyun.js"></script>\n', html, count=1); assert c == 1 and h.count('<script src') == 3; open(Y + 'index.html', 'w', encoding='utf8').write(h)
if 'betik' in sys.argv:
    m = re.search(r'/\* yayin betiği üretir.*?\*/\nKD\.Y0 = .*?;\n', open(Y + 'js/acilis.js', encoding='utf8').read()); betikler(m.group(0)); print('betikler, biçim ve sayfa yenilendi; veri olduğu gibi'); sys.exit()
shutil.rmtree(Y, ignore_errors=True); os.makedirs(Y + 'veri'); kaynak = ''.join(open(f'{K}/{j}', encoding='utf8').read() for j in js if not j.startswith('lib/'))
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
# alfasında veri taşıyanlar ikiye ayrılır: iPhone'un resim çözücüsü alfası 0 olan noktanın rengini siler (js/40-varlik.js: ikiz)
IKIZ = ('arazi1', 'arazi2', 'yaprak')
for ad in IKIZ:
    r, g, b, a = Image.open(V + ad + '.png').convert('RGBA').split(); Image.merge('RGB', (r, g, b)).save(f'{Y}veri/{ad}.webp', quality=DOKU[ad], method=6); a.convert('RGB').save(f'{Y}veri/{ad}_a.webp', method=6, **(dict(quality=90) if ad == 'arazi1' else dict(lossless=True, quality=100)))
for a in kul:
    for s, q in (('renk', 86), ('normal', 88), ('ek', 84)):
        if os.path.exists(f'{V}{a}_{s}.png'): webp(f'{a}_{s}', q, 0 if s == 'renk' else 512)  # normal ve ek dokular 512: grafik belleği
def kot(ad, n):  # yükseklik: 16 bit, komşusundan farkı, üst ve alt baytlar ayrı
    h = np.fromfile(f'{V}{ad}.bin', '<f4').reshape(n, n); a, b = float(h.min()), float(h.max()); q = np.round((h - a) / (b - a) * 65535).astype(np.int64); p = np.zeros_like(q); p[0, 1:] = q[0, :-1]; p[1:, 0] = q[:-1, 0]; p[1:, 1:] = q[1:, :-1] + q[:-1, 1:] - q[:-1, :-1]
    r = (q - p + 32768) % 65536 - 32768; e = ((r << 1) ^ (r >> 63)) & 65535; return [a, b], np.concatenate([(e >> 8).astype('u1').ravel(), (e & 255).astype('u1').ravel()]).tobytes()
KB = {'yuk': kot('yuk', 1024), 'su': kot('su', 256)}; KOT = {k: v[0] for k, v in KB.items()}
# ---- paketler: json ve bin'ler, her biri en çok ~3 MB ----
liste, pk, boy, n = {}, {}, 0, 0
def yaz():
    global pk, boy, n
    if pk: json.dump(pk, open(f'{Y}veri/paket-{n}.json', 'w')); n += 1; pk, boy = {}, 0
# birinci aşamada (seçim ekranından önce) gerekenler ayrı paketlerde: hareketler, iki kahraman, orman
orman = open(K + '/js/45-yer-orman.js', encoding='utf8').read() if os.path.exists(K + '/js/45-yer-orman.js') else ''
ilk = ['k_insan', 'k_kurtadam', 'k_kurt', 'zifir', 'ayaz', 'kankilici'] + [a for a in kul if re.search(r"""['"`]%s['"`]""" % re.escape(a), orman) or a == 'orman']; ilk = [a for i, a in enumerate(ilk) if a in kul and a not in ilk[:i]]
sira = ilk + ['|'] + [a for a in kul if a not in ilk]
def ekle(ad, b):
    global boy
    t = base64.b64encode(gzip.compress(b, 9, mtime=0)).decode()
    if boy + len(t) > 3e6: yaz()
    pk[ad] = t; boy += len(t); liste[ad] = n
for k, v in KB.items(): ekle(k + '.kot', v[1])
for a in sira:
    if a == '|': yaz(); n1 = n; print('birinci aşama paketleri', n, 'adet:', ' '.join(ilk)); continue
    for e in ('.json', '.bin'):
        ekle(a + e, open(V + a + e, 'rb').read())
yaz()
boyut = lambda p: sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs)
# ilk aşamanın baytı: başlık çubuğu buna göre dolar (dünya dokuları, iki kahraman, ilk paketler)
ilkbayt = sum(os.path.getsize(f'{Y}veri/{f}') for f in os.listdir(Y + 'veri') if re.match(r'(zifir|ayaz)_', f) or f[:-5] in DOKU or f[:-7] in IKIZ and f.endswith('_a.webp') or f in [f'paket-{i}.json' for i in range(n1)])
liste_js = '/* yayin betiği üretir: hangi dosya hangi pakette */\nKD.Y0 = ' + json.dumps(dict(liste=liste, kot=KOT, bayt=boyut(Y + 'veri'), ilk=ilkbayt, n1=n1), separators=(',', ':')) + ';\n'
betikler(liste_js)
fs = sorted(((os.path.getsize(os.path.join(d, f)), os.path.relpath(os.path.join(d, f), Y)) for d, _, q in os.walk(Y) for f in q), reverse=True); print('dosya', len(fs), 'toplam MB', round(boyut(Y) / 1e6, 2)); [print(f'{b / 1024:8.0f} KB {f}') for b, f in fs[:24]]
