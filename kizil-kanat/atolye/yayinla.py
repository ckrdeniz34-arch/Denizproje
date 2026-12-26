"""Yayın klasörünü kurar: yayin/ (index.html, css, js, lib, ses, sıkıştırılmış veri). Depoya konmaz.
python3 atolye/yayinla.py            hepsi (değişmeyen resimler önbellekten gelir)
python3 atolye/yayinla.py betik      yalnız betik, biçim, sayfa (bir saniye)
Resimler: adı _renk ile biten (ve gökler) renk resmidir -> kayıplı webp. Ötekiler veri dokusudur -> kanallar gri düzlemler halinde alt alta, webp (js/05-yukle.js birleştirir).
.kkv ve .json: gzip + base64, en çok ~3 MB'lık paketler."""
import os, re, sys, json, gzip, base64, hashlib, shutil, fnmatch, concurrent.futures as cf
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V, Y = K + '/veri/', K + '/yayin/'; ON = '/tmp/claude-0/s/783266936784/scratchpad/ej/yayin_onbellek/'; Image.MAX_IMAGE_PIXELS = None
RENK = lambda a: a.endswith('_renk') or a.startswith('gok_') and not a.endswith('_k')
KALITE = [('gok_*_k', 88), ('gok_*', 95), ('ejder_*renk*', 90), ('yapi_doku_*', 74), ('yapi_kir', 74), ('*_renk', 84), ('*normal*', 88), ('*', 86)]  # ilk uyan
BUYUK = {}  # ad deseni -> en büyük en (piksel): yayında küçültülecekler
ATLA = ['gok_ayaz*', 'gok_firtina*', 'gok_kul*', 'gok_sis*', 'su_lav*']   # yayına girmeyecek veri dosyaları (desen): açılmamış haritaların gökleri
kal = lambda a: next(q for d, q in KALITE if fnmatch.fnmatch(a, d))
def resim(ad):
    p = V + ad + '.png'; enb = next((v for d, v in BUYUK.items() if fnmatch.fnmatch(ad, d)), 0); h = hashlib.sha1(open(p, 'rb').read() + f'{kal(ad)} {enb} 2'.encode()).hexdigest()[:16]; on = ON + h
    if not os.path.exists(on + '.json'):
        im = Image.open(p)
        if enb and im.width > enb: im = im.resize((enb, enb * im.height // im.width), Image.LANCZOS)
        if RENK(ad): im.convert('RGB').save(on + '.webp', quality=kal(ad), method=5); b = None
        else:
            if im.mode not in ('L', 'RGB', 'RGBA', 'LA'): im = im.convert('RGB' if im.mode == 'P' else 'L')
            k = im.split(); w, hh = im.size; t = Image.new('L', (w, hh * len(k))); [t.paste(c, (0, hh * i)) for i, c in enumerate(k)]; t.save(on + '.webp', quality=kal(ad), method=5) if t.height < 16384 else sys.exit(f'{ad}: düzlemler çok uzun'); b = dict(d=len(k), w=w, h=hh)
        json.dump(b, open(on + '.json', 'w'))
    shutil.copy(on + '.webp', f'{Y}veri/{ad}.webp'); return ad, json.load(open(on + '.json')), os.path.getsize(on + '.webp')
def veri():
    shutil.rmtree(Y + 'veri', ignore_errors=True); os.makedirs(Y + 'veri'); os.makedirs(ON, exist_ok=True); ads = [f for f in sorted(os.listdir(V)) if not any(fnmatch.fnmatch(f, d) for d in ATLA)]
    with cf.ProcessPoolExecutor(3) as ex: R = list(ex.map(resim, [f[:-4] for f in ads if f.endswith('.png')]))
    # paketler: aynı ön ekten (modülden) gelenler yan yana; her paket tek ön ekin dosyalarını taşır ki harita değişince gereksiz veri inmesin
    liste, n, pk, boy, on, B = {}, 0, {}, 0, None, {}
    def yaz():
        nonlocal pk, boy, n
        if pk: json.dump(pk, open(f'{Y}veri/paket-{n}.json', 'w')); B[n] = os.path.getsize(f'{Y}veri/paket-{n}.json'); n += 1; pk, boy = {}, 0
    for f in ads:
        if not f.endswith(('.kkv', '.json')): continue
        t = base64.b64encode(gzip.compress(open(V + f, 'rb').read(), 9, mtime=0)).decode(); o = re.split(r'[._]', f)[0] + ('_' + re.split(r'[._]', f)[1] if f.startswith(('arazi_', 'harita_', 'kale_', 'bitki_')) else '')
        if pk and (boy + len(t) > 3e6 or o != on): yaz()
        on = o; pk[f] = t; boy += len(t); liste[f] = n
    yaz(); R0 = {a: b for a, b, _ in R if b}; boyR = {a: s for a, _, s in R}; return dict(liste=liste, resim=R0, bayt={**{f'{a}.webp': s for a, s in boyR.items()}, **{f'paket-{i}.json': s for i, s in B.items()}})
html = open(K + '/index.html', encoding='utf8').read(); js = re.findall(r'<script src="([^"]+)"', html); css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html); os.makedirs(Y, exist_ok=True); YD = Y + 'veri.json.txt'
if 'betik' in sys.argv: Y0 = json.load(open(YD))
else:
    Y0 = veri(); json.dump(Y0, open(YD, 'w'))
    for k in ('ses', 'fonts'):
        shutil.rmtree(Y + k, ignore_errors=True)
        if os.path.isdir(f'{K}/{k}'): shutil.copytree(f'{K}/{k}', Y + k)
# betikler: önce açılış (küçük: temel, ekran, yükleme, açılış resmi), sonra three.js, sonra oyunun kalanı
ILK = ['00-temel.js', '02-ekran.js', '04-acilis.js']; oku = lambda f: open(f'{K}/js/{f}', encoding='utf8').read(); ad = [os.path.basename(j) for j in js if j.startswith('js/')]; once = [f for f in ILK if f in ad]; kat = lambda L: ''.join(f'/* ==== {f} ==== */\n{oku(f)}\n;\n' for f in L)
for d in ('js', 'css', 'lib'): shutil.rmtree(Y + d, ignore_errors=True); os.makedirs(Y + d)
for f in [j for j in js if j.startswith('lib/')] + css: shutil.copy(f'{K}/{f}', Y + f)
y0 = '/* yayın betiği üretir: hangi dosya hangi pakette, hangi resim kaç düzlem */\nKK.Y0 = ' + json.dumps(Y0, separators=(',', ':')) + ';\n'
d = 's' + hashlib.sha1((html + y0 + ''.join(oku(f) for f in ad) + ''.join(open(f'{K}/{c}', encoding='utf8').read() for c in css)).encode()).hexdigest()[:8]
# sürüm damgası: telefon dosyalardan birini önbellekten eski verirse damgalar tutmaz; dosyalar tazelenir, sayfa bir kez yeniden açılır
taze = "KK.tazele = () => { if (KK.taz) return true; if (/taze$/.test(location.hash)) return false; KK.taz = 1; Promise.all(%s.map(u => fetch(u, { cache: 'reload' }).catch(() => 0))).then(() => { location.hash += (location.hash ? '&' : '') + 'taze'; location.reload(); }); return true; };\n" % json.dumps(css + ['js/acilis.js', 'js/oyun.js'])
bak = "KK.SURUM = '%s'; addEventListener('load', () => { if (KK.OYUN_SURUM !== KK.SURUM || getComputedStyle(document.documentElement).getPropertyValue('--surum').trim() !== KK.SURUM) KK.tazele(); });\n" % d
open(Y + css[0], 'a', encoding='utf8').write('\n:root{--surum:%s}\n' % d)
open(Y + 'js/acilis.js', 'w', encoding='utf8').write(kat(once[:1]) + taze + bak + y0 + kat(once[1:]))
open(Y + 'js/oyun.js', 'w', encoding='utf8').write("if (KK.SURUM !== '%s') { %s if (KK.tazele()) throw new Error('eski dosya, sayfa tazeleniyor'); } KK.OYUN_SURUM = '%s';\n" % (d, taze.strip(), d) + kat([f for f in ad if f not in once]))
h, c = re.subn(r'(?:<script src="[^"]+"></script>\s*)+', '<script src="js/acilis.js"></script>\n<script src="lib/three.js"></script>\n<script src="js/oyun.js"></script>\n', html, count=1); assert c == 1 and h.count('<script src') == 3, h.count('<script src'); open(Y + 'index.html', 'w', encoding='utf8').write(h)
fs = sorted(((os.path.getsize(os.path.join(d, f)), os.path.relpath(os.path.join(d, f), Y)) for d, _, q in os.walk(Y) for f in q if f != 'veri.json.txt'), reverse=True); print('sürüm', d, 'dosya', len(fs), 'toplam MB', round(sum(b for b, _ in fs) / 1e6, 2))
if 'betik' not in sys.argv:
    g = {}
    for b, f in fs: k = f.split('/')[0] if not f.startswith('veri/') else 'veri/' + ('paket' if 'paket-' in f else re.split(r'[._]', f[5:])[0]); g[k] = g.get(k, 0) + b
    for k, b in sorted(g.items(), key=lambda x: -x[1]): print(f'{b / 1024:9.0f} KB  {k}')
