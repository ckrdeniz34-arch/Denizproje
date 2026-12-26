"""Birkaç kamerayı tek seferde çekip yan yana koyar. python kolaj.py AD cikti.png [--sut 2] [--en 700] [--boy 330] [--bitki] [--duzey 2] [kamera ...]
kamera: x,y,z,yon,egim[,aci] ya da bir yerin adı (kale, koy, yuva ...): o yere güneyden, 160 m geriden bakar. Kamera verilmezse haritanın bütün yerleri çekilir"""
import json, math, os, subprocess, sys
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(os.path.dirname(B)); a = sys.argv[1:]; s = dict(sut=2, en=700, boy=330, duzey=2); bitki = '--bitki' in a; a = [q for q in a if q != '--bitki']; d = []; i = 0
while i < len(a):
    if a[i].startswith('--'): s[a[i][2:]] = int(a[i + 1]); i += 2
    else: d.append(a[i]); i += 1
ad, cik, kam = d[0], os.path.abspath(d[1]), d[2:]; Y = json.load(open(f'{K}/veri/harita_{ad}.json'))['yer']; L = []
for k in kam or list(Y):
    if k in Y: y = Y[k]; L.append([y['x'], y['y'] + 34 if k != 'basla' else y['y'], y['z'] + (160 if k not in ('basla', 'yuva') else 0), 0, -7 if k != 'basla' else -2, 64])
    else: L.append(([float(v) for v in k.split(',')] + [64])[:6])
kod = f"KK.Kalite.duzey = {s['duzey']}; const m = await fetch('js/34-bolumler.js').then(() => KK.Bolumler && KK.Bolumler['{ad}']).catch(() => null); await Dene.kur({{ gok: m && m.gok ? m.gok[0] : 'altin', harita: '{ad}', su: m && m.su || true }}); KK.C.foto = 2; {'await KK.Bitki.yukle(%r);' % ad if bitki else ''}" + ''.join(f"Dene.kam({k[0]}, Math.max({k[1]}, KK.Arazi.yuk({k[0]}, {k[2]}) + 9), {','.join(map(str, k[2:]))}); Dene.kare(1); await cek('k{i}');" for i, k in enumerate(L)) + 'return JSON.stringify([KK.C.sayac, KK.hatalar || []]);'
g = cik[:-4] + '_k.js'; open(g, 'w').write(kod); r = subprocess.run(['node', K + '/atolye/foto.cjs', cik, '--kod', g, '--en', str(s['en']), '--boy', str(s['boy']), '--sure', '600'], capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-400:]); os.remove(g)
im = [Image.open(f'{cik[:-4]}-k{i}.png').convert('RGB') for i in range(len(L))]; n = s['sut']; S = Image.new('RGB', (s['en'] * n, s['boy'] * -(-len(im) // n)))
for i, m in enumerate(im): S.paste(m, (i % n * s['en'], i // n * s['boy'])); os.remove(f'{cik[:-4]}-k{i}.png')
S.save(cik); print(cik, S.size)
