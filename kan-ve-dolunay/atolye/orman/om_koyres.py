# orman.png -> veri/orman.bin (düzlem düzlem, yatay farklar: gzip iyi sıkıştırsın) + veri/orman.json
import json, numpy as np, gzip; from PIL import Image; G = '/home/user/Denizproje/kan-ve-dolunay/veri/'; a = np.array(Image.open('om_out/orman.png').convert('RGB')).astype('i2'); g = a[..., 1]; b = a[..., 2]
g[g < 14] = 0; b[b < 14] = 0; a[..., 0] = (a[..., 0] // 3) * 3 # gürültüyü at
o = []
for k in range(3): p = a[..., k]; d = np.diff(p, axis=1, prepend=0); o.append((d & 255).astype('u1').tobytes())
o = b''.join(o); open(G + 'orman.bin', 'wb').write(o); J = json.load(open('om_out/orman.json')); json.dump([dict(ad=r['ad'], kare=[round(v, 5) for v in r['kare']], boy=[round(v, 3) for v in r['boy']]) for r in J], open(G + 'orman.json', 'w')); print('orman.bin', len(o) // 1024, 'KB, gzip', len(gzip.compress(o, 9)) // 1024, 'KB', len(J), 'resim')
