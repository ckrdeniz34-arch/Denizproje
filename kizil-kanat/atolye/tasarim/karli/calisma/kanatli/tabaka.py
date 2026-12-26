# temas tabakasi: python tabaka.py cikti.jpg sutun en resim...
import sys
from PIL import Image
o, k, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
L = [Image.open(a).convert('RGB') for a in sys.argv[4:]]
L = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in L]
R = [L[i:i + k] for i in range(0, len(L), k)]
H = [max(i.height for i in r) for r in R]
T = Image.new('RGB', (w * k, sum(H)), (30, 30, 30))
y = 0
for r, h in zip(R, H):
    for j, i in enumerate(r): T.paste(i, (j * w, y))
    y += h
T.save(o, quality=88)
print(T.size)
