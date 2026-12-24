# galeri: verilen modelleri yan yana dizer, her satır için bir kamera. ts_galeri.py cikti sahip gece 'ad:aralık,ad,...;satır2' [yaw] [w h] [uzaklık]
import sys, json, subprocess
out, sahip, gece, sat = sys.argv[1:5]; don = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5; W, H = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (900, 420); uz = float(sys.argv[8]) if len(sys.argv) > 8 else 9
Y, C, kar = {}, [], []; z0 = -290
for i, s in enumerate(sat.split(';')):
    a = [q.split(':') for q in s.split(',')]; w = [float(q[1]) if len(q) > 1 else 2.4 for q in a]; x = 260 - sum(w) / 2; z = z0 + i * 26
    for q, g in zip(a, w): Y.setdefault(q[0], []).append([x + g / 2, z, don]); x += g
    C.append([260, 21.4 + 1.9, z + uz, 0, -.02, 46])
opt = dict(kar=[dict(ad='zifir', klip='insan', adet=2)], yer=[260, -205, 0], sahip=int(sahip), gece=float(gece), yapi=[dict(ad=k, koy=v) for k, v in Y.items()], bak=C, w=W, h=H)
print(subprocess.run(['node', 'ts_oyna.cjs', out, json.dumps(opt)], capture_output=True, text=True, timeout=95).stdout[-600:])
from PIL import Image
im = Image.open(out).convert('RGB'); print(im.size); n = im.width // W; r = Image.new('RGB', (W, H * n)); [r.paste(im.crop((i * W, 0, i * W + W, H)), (0, i * H)) for i in range(n)]; r.save(out)
