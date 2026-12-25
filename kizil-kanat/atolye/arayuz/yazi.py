"""Oyunun iki yazısını kurar: Commissioner (c) 2019 The Commissioner Project Authors, SIL Open Font Licence 1.1 (https://openfontlicense.org).
'Kanat Oyma': ucu açılan, taşa oyulmuş gibi kesim (FLAR, VOLM ekseni sonuna kadar): başlıklar ve büyük sayılar. 'Kanat Duz': aynı yazının düz, sakin kesimi, iki kalınlık: geri kalan her şey.
Yalnız oyunun harfleri kalır, woff2 olarak css/arayuz.css içindeki YAZI satırlarının arasına gömülür. Çalıştır: <fontTools ve brotli olan python> atolye/arayuz/yazi.py <fontsource commissioner/files klasörü>"""
import sys, os, base64, io, re
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset, merge
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = sys.argv[1].rstrip('/') + '/'
HARF = 'abcçdefgğhıijklmnoöpqrsştuüvwxyzABCÇDEFGĞHIİJKLMNOÖPQRSŞTUÜVWXYZâîûÂÎÛ'; NOKTA = " .,:;!?…–-’‘“”'\"()/%+&·×°"; SAYI = '0123456789'
KESIM = [('Kanat Oyma', 700, dict(wght=700, FLAR=100, VOLM=100, slnt=0)), ('Kanat Duz', 500, dict(wght=520, FLAR=0, VOLM=0, slnt=0)), ('Kanat Duz', 700, dict(wght=720, FLAR=0, VOLM=0, slnt=0))]
def kes(dosya, eksen, metin):
    f = TTFont(D + dosya); f = instancer.instantiateVariableFont(f, eksen, inplace=False); cm = f.getBestCmap(); h = [c for c in metin if ord(c) in cm]
    o = subset.Options(); o.layout_features = ['kern', 'ccmp', 'locl', 'mark', 'tnum', 'lnum']; o.hinting = False; o.glyph_names = False; o.notdef_outline = True; o.drop_tables += ['DSIG', 'STAT', 'avar', 'HVAR', 'MVAR', 'gvar', 'fvar']; s = subset.Subsetter(o); s.populate(text=''.join(h)); s.subset(f); b = io.BytesIO(); f.flavor = None; f.save(b); b.seek(0); return b, set(h)
css = ''
for ad, kal, eksen in KESIM:
    tum = HARF + NOKTA + SAYI; a, ha = kes('commissioner-latin-full-normal.woff2', eksen, tum); e, he = kes('commissioner-latin-ext-full-normal.woff2', eksen, ''.join(c for c in tum if c not in ha))
    ya, ye = '/tmp/_a.ttf', '/tmp/_e.ttf'; open(ya, 'wb').write(a.read()); open(ye, 'wb').write(e.read()); m = merge.Merger(options=merge.Options(drop_tables=['GDEF'])).merge([ya, ye]); os.remove(ya); os.remove(ye); m.flavor = 'woff2'
    for n in m['name'].names[:]:
        if n.nameID not in (0, 1, 2, 13): m['name'].names.remove(n)
    b = io.BytesIO(); m.save(b); b = b.getvalue(); cm = m.getBestCmap(); gen = {m['hmtx'][cm[ord(c)]][0] for c in SAYI}; print(ad, kal, len(b), 'bayt; eksik harf', [c for c in tum if ord(c) not in cm], 'rakam genişliği', gen, 'em', m['head'].unitsPerEm, 'üst/alt', m['hhea'].ascent, m['hhea'].descent, 'büyük harf', m['OS/2'].sCapHeight, 'küçük', m['OS/2'].sxHeight)
    css += "@font-face{font-family:'%s';font-weight:%d;font-style:normal;font-display:block;src:url(data:font/woff2;base64,%s) format('woff2')}\n" % (ad, kal, base64.b64encode(b).decode())
y = K + '/css/arayuz.css'; s = open(y, encoding='utf8').read(); blok = '/* YAZI (yazi.py yazar) */\n' + css + '/* YAZI SONU */\n'
s = re.sub(r'/\* YAZI \(yazi\.py yazar\) \*/\n.*?/\* YAZI SONU \*/\n', lambda _: blok, s, flags=re.S) if '/* YAZI SONU */' in s else blok + s
open(y, 'w', encoding='utf8').write(s); print('gömülen', len(css), 'harf')
