# fonts/ klasöründeki yazı tiplerini css/yazi.css içine veri olarak gömer.  Kullanım: python3 tools/yazi.py
import base64, pathlib
KOK = pathlib.Path(__file__).resolve().parent.parent
LATIN, EK = 'U+0000-00FF,U+0131,U+0152-0153,U+2000-206F', 'U+0100-0130,U+0132-0151,U+0154-02BA'
YAZILAR = [('Afis', 'shrikhand-latin-400-normal', LATIN), ('Afis', 'shrikhand-latin-ext-400-normal', EK),
           ('Yazi', 'grandstander-latin-700-normal', LATIN), ('Yazi', 'grandstander-latin-ext-700-normal', EK)]
css = '''/* Yazı tipleri (SIL Open Font License 1.1): Shrikhand ve Grandstander.
   Dosya olarak değil veri olarak gömülü, çünkü kum havuzundaki sayfalarda ayrı font dosyası engellenebiliyor.
   tools/yazi.py üretir. */
'''
for ad, dosya, harfler in YAZILAR:
    veri = base64.b64encode((KOK / 'fonts' / (dosya + '.woff2')).read_bytes()).decode()
    css += '@font-face{font-family:%s;src:url(data:font/woff2;base64,%s) format("woff2");unicode-range:%s;font-display:block}\n' % (ad, veri, harfler)
(KOK / 'css' / 'yazi.css').write_text(css, encoding='utf8')
print('css/yazi.css', len(css) // 1024, 'KB')
