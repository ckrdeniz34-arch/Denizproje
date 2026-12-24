# madende açıya göre arazi kesiti: her yönde basamakların başladığı/bittiği yarıçap
import numpy as np
d = np.load('dunya/arazi.npz', allow_pickle=True); H = d['H']; YM = d['YOL']
def y(x, z):
    u, v = (x + 640) / 1.25 - .5, (z + 640) / 1.25 - .5; i, j = int(np.floor(u)), int(np.floor(v)); a, b = u - i, v - j; return float((H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b)
if __name__ == '__main__':
    print('açı: 0 = kuzey (-z), 90 = doğu. r: kot'); R = [14, 18, 20, 22, 23, 24, 25, 26, 27, 28, 30, 32, 33, 34, 35, 36, 37, 38, 40, 42, 43, 44, 45, 46, 48, 50, 54]; print('      ' + ' '.join(f'{r:5d}' for r in R))
    for a in range(0, 360, 15): s, c = np.sin(np.radians(a)), -np.cos(np.radians(a)); print(f'{a:4d}  ' + ' '.join(f'{y(270 + s * r, 260 + c * r):5.1f}' for r in R))
    for n, (a, b) in dict(kule=(230.5, 254), k2=(229, 252), k3=(232, 256), kopru=(222, 254), rim=(220, 254)).items(): print(n, round(y(a, b), 1))
