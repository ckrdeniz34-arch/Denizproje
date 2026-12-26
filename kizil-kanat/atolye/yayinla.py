"""Yayın klasörünü kurar: yayin/ (index.html, css, js, lib, ses, sıkıştırılmış veri). Depoya konmaz.
python3 atolye/yayinla.py            hepsi (değişmeyen resimler önbellekten gelir)
python3 atolye/yayinla.py betik      yalnız betik, biçim, sayfa (bir saniye)
Resimler: adı _renk ile biten (ve gökler) renk resmidir -> kayıplı webp. Ötekiler veri dokusudur -> kanallar gri düzlemler halinde alt alta, webp (js/05-yukle.js birleştirir).
.kkv ve .json: gzip + base64, en çok ~3 MB'lık paketler. Yalnız bir haritanın kullandığı dosya kendi paketine girer: o haritaya geçilirken iner, ilk açılışı uzatmaz.
Deneme: YAYIN_YERI=/tmp/.../klasor (yayin/ yerine), YAYIN_ACIK=gol,liman (hazir: true beklemeden)"""
import os, re, sys, json, gzip, base64, hashlib, shutil, fnmatch, concurrent.futures as cf
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V, YS = K + '/veri/', os.environ.get('YAYIN_YERI') or K + '/yayin'; Y = '/tmp/claude-0/s/783266936784/scratchpad/ej/yayin_yeni/' if YS == K + '/yayin' else YS + '_yeni/'; ON = '/tmp/claude-0/s/783266936784/scratchpad/ej/yayin_onbellek/'; Image.MAX_IMAGE_PIXELS = None
RENK = lambda a: a.endswith('_renk') or a.startswith('gok_') and not a.endswith('_k')
KALITE = [('arazi_*_renk', 76), ('arazi_*_katman', 76), ('arazi_*_iz', 76), ('gok_*_k', 88), ('gok_*', 95), ('ejder_*renk*', 82), ('ejder_*normal', 74), ('ejder_*_ek', 74), ('efekt_*', 80), ('yapi_doku_*', 74), ('yapi_kir', 74), ('yuva_ek', 78), ('arazi_doku_*', 78), ('arazi_tas*', 80), ('*_renk', 84), ('*normal*', 88), ('*', 86)]  # ilk uyan
BUYUK = {'ejder_kanat_normal': 1024, 'ejder_govde_normal': 1536, 'yapi_doku_*': 768}  # ad deseni -> en büyük en (piksel): yayında küçültülecekler (oyun bu boyda kullanır: js/05-yukle.js KUCUK, js/16-yapi.js AYAR.doku)
KATLI = {'yapi_doku_*': 4}  # alt alta kaç karo: her biri kendi içinde (dönerek) küçültülür, komşusunun rengi sızmaz
KKV_RESIM = {'bitki_ek': {'a': 88, 'e': 82}, 'bitki_uzak_ek': {'a': 86, 'e': 80}}  # .kkv içindeki resim gibi bayt dizileri: gri düzlemler halinde webp olur (js/05-yukle.js Y.kkv yerine koyar)
# haritaların kendi dosyaları (desen). Yalnız js/34-bolumler.js'te hazir: true olan haritalarınki pakete girer
HARITA = {'liman': ['arazi_liman*', 'harita_liman*', 'kale_liman*', 'arac_liman*', 'arazi_doku_kiyi*', 'arazi_doku_cim*', 'yapi_fener*', 'yapi_burc*', 'yapi_rihtim*', 'yapi_vinc*', 'yapi_ambar*', 'yapi_liman_*', 'yapi_sandik*', 'yapi_zincir*', 'gok_sis*', 'liman.mp3'],
          'karli': ['arazi_karli*', 'harita_karli*', 'kale_karli*', 'gok_ayaz*', 'karli.mp3', 'akdev*', 'arazi_doku_buz*', 'arazi_doku_kar*', 'su_buz*', 'kanatli*', 'suru*', 'cig*', 'arac_karli*', 'yapi_karli*'], 'firtina': ['arazi_firtina*', 'harita_firtina*', 'kale_firtina*', 'gok_firtina*', 'firtina.mp3'], 'kul': ['arazi_kul.*', 'arazi_kul_*', 'harita_kul.*', 'kale_kul.*', 'gok_kul*', 'su_lav*', 'kul.mp3']}
_b = open(K + '/js/34-bolumler.js', encoding='utf8').read(); ACIK = [h for h in ['gol'] + list(HARITA) if (m := re.search(r'\b' + h + r'\s*[:=]\s*\{.*?\bhazir: (true|false)', _b, re.S)) and m[1] == 'true']; assert 'gol' in ACIK, 'gol haritası hazır görünmüyor'
if os.environ.get('YAYIN_ACIK'): ACIK = os.environ['YAYIN_ACIK'].split(',')
ATLA = [d for h, L in HARITA.items() if h not in ACIK for d in L]   # yayına girmeyecek dosyalar
# yapılar haritalarının kale dosyasında yazar. Yalnız kapalı haritaların kullandığı, ya da hiçbir haritada ve kodda adı geçmeyen yapı modeli pakete girmez
_kale = {h: open(f'{V}kale_{h}.json', encoding='utf8').read() if os.path.exists(f'{V}kale_{h}.json') else '' for h in ['gol'] + list(HARITA)}; _k = ''.join(open(K + '/js/' + f, encoding='utf8').read() for f in os.listdir(K + '/js') if f.endswith('.js'))
yapi_ad = lambda f: (re.match(r'yapi_(\w+)\.kkv$', f) or [0, ''])[1]; kimde = lambda f: [h for h in _kale if yapi_ad(f) and f'"{yapi_ad(f)}"' in _kale[h]]
def bosta(f): a, k = yapi_ad(f), kimde(f); return bool(a) and (not any(h in ACIK for h in k) if k else f"'{a}'" not in _k and not re.search(r'[{,\s]' + a + r':', _k))
BOSTA = [f for f in sorted(os.listdir(V)) if bosta(f)]; ATLA += BOSTA
def sahip(f):  # dosya yalnız bir haritanınsa onun adı; '' ortak ya da ilk harita
    for h, L in HARITA.items():
        if any(fnmatch.fnmatch(f, d) for d in L): return h
    k = kimde(f); return k[0] if len(k) == 1 and k[0] != 'gol' else ''
kal = lambda a: next(q for d, q in KALITE if fnmatch.fnmatch(a, d))
def kucult(im, enb, kat):
    if kat == 1: return im.resize((enb, enb * im.height // im.width), Image.LANCZOS)
    w = im.width; k = im.height // kat; n = enb * k // w; pay = 16; pk = pay * enb // w; o = Image.new(im.mode, (enb, n * kat))  # karo döşenir: kenarına karşı kenarı eklenip küçültülür, sonra kesilir
    for i in range(kat):
        t = im.crop((0, k * i, w, k * (i + 1))); g = Image.new(im.mode, (w + 2 * pay, k + 2 * pay)); [g.paste(t, (pay + x * w, pay + y * k)) for x in (-1, 0, 1) for y in (-1, 0, 1)]; g = g.resize((enb + 2 * pk, n + 2 * pk), Image.LANCZOS); o.paste(g.crop((pk, pk, pk + enb, pk + n)), (0, n * i))
    return o
def kkv_ayir(ad):  # kkv'nin resim gibi dizilerini webp'ye çevir -> (kalan kkv baytları, {dizi: bilgi}, {dosya: boy})
    import struct, numpy as np
    b = open(V + ad + '.kkv', 'rb').read(); hn = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + hn]); bas = 8 + hn; kalan, govde, B, S = [], b'', {}, {}
    for d in h['diziler']:
        q = KKV_RESIM[ad].get(d['ad']); boy = {'f4': 4, 'i2': 2, 'u2': 2, 'u4': 4, 'i4': 4}.get(d['t'], 1) * d['n']; r = b[bas + d['o']:bas + d['o'] + boy]
        if q is None: d = dict(d, o=len(govde)); govde += r; govde += b'\0' * (-len(govde) % 8); kalan.append(d); continue
        assert d['t'] == 'u1'; a = np.frombuffer(r, 'u1')
        if d.get('fark'): u = a.astype('i4'); u = (u >> 1) ^ -(u & 1); a = np.cumsum(u.reshape(-1, d['adim']), 0).reshape(-1).astype('u1')
        hh, w, c = (list(d['s']) + [1])[:3]; a = a.reshape(hh, w, c); on = ON + hashlib.sha1(a.tobytes() + f'{q} kkv1'.encode()).hexdigest()[:16] + '.webp'
        if not os.path.exists(on): Image.fromarray(np.concatenate([a[..., i] for i in range(c)], 0)).save(on, 'WEBP', quality=q, method=5)
        shutil.copy(on, f"{Y}veri/{ad}.{d['ad']}.webp"); S[f"{ad}.{d['ad']}.webp"] = os.path.getsize(on); B[d['ad']] = dict(d=c, w=w, h=hh)
    h['diziler'] = kalan; hb = json.dumps(h, ensure_ascii=False, separators=(',', ':')).encode(); hb += b' ' * (-len(hb) % 8); return b[:4] + struct.pack('<I', len(hb)) + hb + govde, B, S
def resim(ad):
    p = V + ad + '.png'; enb = next((v for d, v in BUYUK.items() if fnmatch.fnmatch(ad, d)), 0); kat = next((v for d, v in KATLI.items() if fnmatch.fnmatch(ad, d)), 1); h = hashlib.sha1(open(p, 'rb').read() + f'{kal(ad)} {enb} 2'.encode()).hexdigest()[:16]; on = ON + h
    if not os.path.exists(on + '.json'):
        im = Image.open(p)
        if enb and im.width > enb: im = kucult(im, enb, kat)
        if RENK(ad): im.convert('RGB').save(on + '.webp', quality=kal(ad), method=5); b = None
        else:
            if im.mode not in ('L', 'RGB', 'RGBA', 'LA'): im = im.convert('RGB' if im.mode == 'P' else 'L')
            k = im.split(); w, hh = im.size; t = Image.new('L', (w, hh * len(k))); [t.paste(c, (0, hh * i)) for i, c in enumerate(k)]; t.save(on + '.webp', quality=kal(ad), method=5) if t.height < 16384 else sys.exit(f'{ad}: düzlemler çok uzun'); b = dict(d=len(k), w=w, h=hh)
        json.dump(b, open(on + '.json', 'w'))
    shutil.copy(on + '.webp', f'{Y}veri/{ad}.webp'); return ad, json.load(open(on + '.json')), os.path.getsize(on + '.webp')
def veri():
    shutil.rmtree(Y + 'veri', ignore_errors=True); os.makedirs(Y + 'veri'); os.makedirs(ON, exist_ok=True); ads = sorted((f for f in os.listdir(V) if not any(fnmatch.fnmatch(f, d) for d in ATLA)), key=lambda f: (sahip(f), f))
    with cf.ProcessPoolExecutor(3) as ex: R = list(ex.map(resim, [f[:-4] for f in ads if f.endswith('.png')]))
    # paketler: aynı ön ekten (modülden) gelenler yan yana; her paket tek ön ekin dosyalarını taşır ki harita değişince gereksiz veri inmesin
    liste, n, pk, boy, on, B, KR, KB = {}, 0, {}, 0, None, {}, {}, {}
    def yaz():
        nonlocal pk, boy, n
        if pk: json.dump(pk, open(f'{Y}veri/paket-{n}.json', 'w')); B[n] = os.path.getsize(f'{Y}veri/paket-{n}.json'); n += 1; pk, boy = {}, 0
    for f in ads:
        if not f.endswith(('.kkv', '.json')): continue
        ham = open(V + f, 'rb').read()
        if f[:-4] in KKV_RESIM: ham, KR[f[:-4]], sb = kkv_ayir(f[:-4]); KB.update(sb)
        t = base64.b64encode(gzip.compress(ham, 9, mtime=0)).decode(); o = sahip(f) + ':' + re.split(r'[._]', f)[0] + ('_' + re.split(r'[._]', f)[1] if f.startswith(('arazi_', 'harita_', 'kale_', 'bitki_')) else '')
        if pk and (boy + len(t) > 3e6 or o != on): yaz()
        on = o; pk[f] = t; boy += len(t); liste[f] = n
    yaz(); R0 = {a: b for a, b, _ in R if b}; boyR = {a: s for a, _, s in R}; return dict(liste=liste, resim=R0, kkvR=KR, bayt={**{f'{a}.webp': s for a, s in boyR.items()}, **KB, **{f'paket-{i}.json': s for i, s in B.items()}})
if 'betik' not in sys.argv:  # ejderhanın ağı ile dokuları aynı pişirmeden olmalı (atolye/ejder/oyun/denetle.py: KÖTÜ 0)
    PY = '/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python'
    if os.path.exists(PY):
        import subprocess; r = subprocess.run([PY, K + '/atolye/ejder/oyun/denetle.py'], capture_output=True, text=True); son = (r.stdout.strip().splitlines() or ['?'])[-1]
        if son != 'KÖTÜ 0': sys.exit('ejderha dosyaları tutmuyor, paket kurulmadı:\n' + '\n'.join([l for l in r.stdout.splitlines() if l.startswith('!!')][:12] + [son, r.stderr[-400:]]))
html = open(K + '/index.html', encoding='utf8').read(); js = re.findall(r'<script src="([^"]+)"', html); css = re.findall(r'<link rel="stylesheet" href="([^"]+)"', html); YD = Y + 'veri.json.txt'
# paket ayrı bir klasörde kurulur, en sonda yer değiştirir: yayin/ hiçbir an yarım kalmaz
shutil.rmtree(Y, ignore_errors=True); shutil.copytree(YS, Y, copy_function=os.link) if 'betik' in sys.argv else os.makedirs(Y)
if 'betik' in sys.argv: Y0 = json.load(open(YD))
else:
    Y0 = veri(); json.dump(Y0, open(YD, 'w'))
    for k in ('ses', 'fonts'):
        shutil.rmtree(Y + k, ignore_errors=True)
        if os.path.isdir(f'{K}/{k}'): shutil.copytree(f'{K}/{k}', Y + k, ignore=lambda _, L: [f for f in L if any(fnmatch.fnmatch(f, d) for d in ATLA)])
# başlığa kadar istenen dosyalar (atolye/paket/dene.cjs --ilk 1 gerçek açılıştan yazar): oyun hepsini baştan birlikte ister, ilerleme çizgisi toplamı buradan bilir. '@ad': o parçanın paketi
IL = K + '/atolye/paket/ilk.json'; Y0['ilk'] = []; Y0['ilkB'] = 0
if os.path.exists(IL):
    for u in json.load(open(IL)):
        if u[0] == '@': u = f"veri/paket-{Y0['liste'][u[1:]]}.json" if u[1:] in Y0['liste'] else None
        if u and u not in Y0['ilk'] and os.path.exists(Y + os.path.normpath(u)): Y0['ilk'].append(u); Y0['ilkB'] += os.path.getsize(Y + os.path.normpath(u))
# her haritanın kendi dosyaları: oraya geçilirken hepsi birlikte istenir (js/91-oyun.js dunya -> KK.Y.onden)
Y0['hl'] = {}
for h in ACIK:
    L = HARITA.get(h, [f'arazi_{h}*', f'harita_{h}*', f'kale_{h}*']); uy = lambda f: sahip(f) == h or any(fnmatch.fnmatch(f, d) for d in L); Y0['hl'][h] = sorted({f"veri/paket-{n}.json" for f, n in Y0['liste'].items() if uy(f)} | {f'veri/{f}' for f in Y0['bayt'] if f.endswith('.webp') and uy(f)})
for k in ('ses',):  # seslerin boyu da: eski önbellek dosyası yakalansın (js/05-yukle.js indir)
    if os.path.isdir(Y + k): Y0['bayt'].update({f'../{k}/{f}': os.path.getsize(f'{Y}{k}/{f}') for f in sorted(os.listdir(Y + k))})
# betikler: önce açılış (küçük: temel, ekran, yükleme, açılış resmi), sonra three.js, sonra oyunun kalanı
ILK = ['00-temel.js', '02-ekran.js', '04-acilis.js']; oku = lambda f: open(f'{K}/js/{f}', encoding='utf8').read(); ad = [os.path.basename(j) for j in js if j.startswith('js/')]; once = [f for f in ILK if f in ad]; kat = lambda L: ''.join(f'/* ==== {f} ==== */\n{oku(f)}\n;\n' for f in L)
for d in ('js', 'css', 'lib'): shutil.rmtree(Y + d, ignore_errors=True); os.makedirs(Y + d)
for f in [j for j in js if j.startswith('lib/')] + css: shutil.copy(f'{K}/{f}', Y + f)
y0 = '/* yayın betiği üretir: hangi dosya hangi pakette, hangi resim kaç düzlem */\nKK.Y0 = ' + json.dumps(Y0, separators=(',', ':')) + ';\n'
d = 's' + hashlib.sha1((html + y0 + ''.join(oku(f) for f in ad) + ''.join(open(f'{K}/{c}', encoding='utf8').read() for c in css)).encode()).hexdigest()[:8]
# sayfanın sonundaki bekçi: betiklerden ya da biçim dosyasından biri inmediyse (bağlantı koptu, 404, yerine giriş sayfası geldi) onu sunucudan yeniden ister (altı kez, araları açılarak, on beş saniye); olmazsa ne olduğunu söyler, 'Yeniden dene' sayfayı kapatmadan baştan ister. Hepsi indiyse hiçbir şey yapmaz. Eski telefonda da yürüsün diye yalın yazılır. Deneme: atolye/arayuz/ag.cjs
BEKCI = '''<script>
(function () {
  var W = window, D = document, n = 0, m = 0, bek = 0, son = '', ilk = '', CSS = '%s', L = [['js/acilis.js', function () { return W.KK && KK.Acilis; }], ['%s', function () { return W.THREE; }], ['js/oyun.js', function () { return W.KK && KK.Oyun; }]]; W.BEKCI = 1;
  function eksik() { for (var i = 0; i < L.length; i++) if (!L[i][1]()) return L[i][0]; return ''; }
  function getir(u, f) { if ((D.hidden || navigator.onLine === false) && bek++ < 240) { setTimeout(getir, 500, u, f); return; } var z = setTimeout(bit, 25000, false), b = 0; function bit(v) { if (b++) return; clearTimeout(z); f(v); } if (!W.fetch) { bit(true); return; } fetch(u, { cache: 'reload' }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) { bit(!/^\\s*</.test(t)); }).catch(function () { bit(false); }); }
  function koy(u) { var s = D.createElement('script'); s.src = u; s.onload = function () { if (eksik() === u) n = 6; bak(); }; s.onerror = bak; D.body.appendChild(s); }
  function bak() { var u = eksik(); if (!u || W.KK && KK.taz) return; if (u !== son) { son = u; n = 0; ilk = ilk || u; } if (n >= 6) { yok(u); return; } if (!n && u !== ilk) { n = 1; koy(u); return; } setTimeout(getir, n ? 250 << n : 0, u, function (v) { if (v) koy(u); else bak(); }); n++; }
  function yok(u) { var A = W.KK && KK.Acilis; function yine() { son = ilk = ''; bek = 0; bak(); } if (A) A.hata(new Error('failed to fetch ' + u), function () { A.ac({ etiket: 'GÖLE' }); yine(); }); else soz(yine); }
  function soz(f) { var e = D.createElement('div'), d = D.createElement('button'), q = D.getElementById('eski'); if (q) q.style.display = 'none'; e.id = 'bekci'; e.style.cssText = "position:fixed;left:0;top:0;right:0;bottom:0;z-index:9;padding:34vh 24px 0;background:#120a08;color:#FBF1DC;text-align:center;font:17px/1.5 'Kanat Duz',sans-serif"; e.innerHTML = 'Dosyalar inmedi. Bağlantını yokla.<br>'; d.type = 'button'; d.textContent = 'Yeniden dene'; d.style.cssText = "padding:14px 24px;border:0;background:none;color:#FFC46B;font:bold 21px 'Kanat Oyma',sans-serif"; d.onclick = function () { D.body.removeChild(e); f(); }; e.appendChild(d); D.body.appendChild(e); }
  function bicim() { if (getComputedStyle(D.documentElement).getPropertyValue('--surum')) return; if (m >= 6) { soz(function () { m = bek = 0; bicim(); }); return; } setTimeout(getir, m ? 250 << m : 0, CSS, function (v) { if (!v) { bicim(); return; } var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = CSS; l.onload = function () { if (W.KK && KK.yay) KK.yay('ekran', { dondu: false }); bicim(); }; l.onerror = bicim; D.head.appendChild(l); }); m++; }
  bak(); bicim();
})();
</script>
''' % (css[0], next(j for j in js if j.startswith('lib/')))
# sürüm damgası: telefon dosyalardan birini önbellekten eski verirse damgalar tutmaz; dosyalar tazelenir, sayfa bir kez yeniden açılır. Hiç inmeyen dosya (boş damga) bekçinin işidir
taze = "KK.tazele = () => { if (KK.taz) return true; if (/taze$/.test(location.hash)) return false; KK.taz = 1; Promise.all(%s.map(u => fetch(u, { cache: 'reload' }).catch(() => 0))).then(() => { location.hash += (location.hash ? '&' : '') + 'taze'; location.reload(); }); return true; };\n" % json.dumps(css + [j for j in js if j.startswith('lib/')] + ['js/acilis.js', 'js/oyun.js'])
bak = "KK.SURUM = '%s'; addEventListener('load', () => { const b = window.BEKCI, eski = v => v !== KK.SURUM && !(b && !v); if (eski(KK.OYUN_SURUM) || eski(getComputedStyle(document.documentElement).getPropertyValue('--surum').trim())) KK.tazele(); });\n" % d
open(Y + css[0], 'a', encoding='utf8').write('\n:root{--surum:%s}\n' % d)
open(Y + 'js/acilis.js', 'w', encoding='utf8').write(kat(once[:1]) + taze + bak + y0 + kat(once[1:]))
open(Y + 'js/oyun.js', 'w', encoding='utf8').write("if (KK.SURUM !== '%s') { %s if (KK.tazele()) throw new Error('eski dosya, sayfa tazeleniyor'); } if (!window.THREE) throw new Error('three.js inmedi'); /* bekçi önce onu getirir, sonra bu dosyayı baştan yürütür */ KK.OYUN_SURUM = '%s';\n" % (d, taze.strip(), d) + kat([f for f in ad if f not in once]))
h, c = re.subn(r'(?:<script src="[^"]+"></script>\s*)+', '<script src="js/acilis.js"></script>\n<script src="lib/three.js"></script>\n<script src="js/oyun.js"></script>\n', html, count=1); h = h.replace('</body>', BEKCI + '</body>'); assert c == 1 and h.count('<script src') == 3 and h.count('W.BEKCI') == 1, h.count('<script src'); os.path.exists(Y + 'index.html') and os.remove(Y + 'index.html'); open(Y + 'index.html', 'w', encoding='utf8').write(h)
eski = Y[:-1] + '_eski'; shutil.rmtree(eski, ignore_errors=True); os.path.isdir(YS) and os.rename(YS, eski); os.rename(Y[:-1], YS); shutil.rmtree(eski, ignore_errors=True); Y = YS + '/'
fs = sorted(((os.path.getsize(os.path.join(d, f)), os.path.relpath(os.path.join(d, f), Y)) for d, _, q in os.walk(Y) for f in q if f != 'veri.json.txt'), reverse=True)
if 'betik' not in sys.argv and BOSTA: print('pakete girmeyen yapılar:', ' '.join(f[5:-4] for f in BOSTA))
print('sürüm', d, 'haritalar', ' '.join(ACIK), 'dosya', len(fs), 'toplam MB', round(sum(b for b, _ in fs) / 1e6, 2))
if 'betik' not in sys.argv:
    g = {}
    for b, f in fs: k = f.split('/')[0] if not f.startswith('veri/') else 'veri/' + ('paket' if 'paket-' in f else re.split(r'[._]', f[5:])[0]); g[k] = g.get(k, 0) + b
    for k, b in sorted(g.items(), key=lambda x: -x[1]): print(f'{b / 1024:9.0f} KB  {k}')
