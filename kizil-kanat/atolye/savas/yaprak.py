# Bir klasördeki oyun resimlerini tek yaprakta toplar: python3 atolye/savas/yaprak.py <klasör ya da ön ek> [çıktı.jpg] [sütun 3] [genişlik 568] [ilk-son]
import sys, glob, os
from PIL import Image, ImageDraw
A = sys.argv[1:]; K = sorted(glob.glob(A[0] + ('/*.png' if os.path.isdir(A[0]) else '*.png'))); cik = A[1] if len(A) > 1 else A[0].rstrip('/') + '-yaprak.jpg'; s = int(A[2]) if len(A) > 2 else 3; w = int(A[3]) if len(A) > 3 else 568
if len(A) > 4: a, b = A[4].split('-'); K = K[int(a):int(b)]
if not K: print('resim yok'); sys.exit(1)
g = Image.open(K[0]); h = round(w * g.height / g.width); n = (len(K) + s - 1) // s; Y = Image.new('RGB', (s * w, n * (h + 13)), (16, 16, 16)); d = ImageDraw.Draw(Y)
for i, f in enumerate(K):
    x, y = i % s * w, i // s * (h + 13); Y.paste(Image.open(f).convert('RGB').resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 4, y + h + 1), os.path.basename(f)[:-4], fill=(255, 250, 210))
Y.save(cik, quality=88); print(cik, Y.size, len(K))
