"""Zarın gerilim yüzeyi: kuşbakışı düzlemde yükseklik alanı. Kemikler ve yan çizgisi sabit, arka ve ön kenar serbest, paneller arada sarkar."""
from ortak import *
import cv2, numba as nb
OLC = 2  # çözüm ızgarası: PX/OLC piksel/metre
def pik(q, o=1.): return (np.asarray(q, float) - [X0, Z0]) * PX / o - .5  # düzlem -> piksel merkezi
def maske(poli, g=GEN, h=YUK, o=1.):
    m = np.zeros((h, g), np.uint8); cv2.fillPoly(m, [np.round(pik(poli, o) * 256).astype(np.int32)], 255, cv2.LINE_8, 8); return m > 0

KOL_E, KOL_DIR = kol_eksen()
def kol_r_kaba(t): return np.interp(t, [0, .2, .42, .5, .62, .8, .95, 1], [.40, .31, .22, .215, .20, .135, .13, .16])
def zar_kolu():
    """Zarın kola girdiği çizgi: kol ekseninin biraz altında."""
    q = KOL_E.copy(); t = np.linspace(0, 1, len(q)); q[:, 1] -= .22 * kol_r_kaba(t); return q
ZKOL = zar_kolu()
# paneller (kapalı çokgenler)
def panel_poli():
    c = {p: xz(PARMAK[p][0]) for p in PARMAK}; k = xz(ZKOL); R = {}
    for a, b in (('p1', 'p2'), ('p2', 'p3'), ('p3', 'p4')): R[a + b] = np.concatenate([c[a], ARKA[a + b][1:-1], c[b][::-1]])
    R['p4g'] = np.concatenate([c['p4'], ARKA['p4g'][1:-1], xz(YAN)[::-1], k[1:]]); R['on'] = np.concatenate([ON, k[::-1]]); return R
PANEL = panel_poli(); PAD = ['on', 'p4g', 'p3p4', 'p2p3', 'p1p2']  # etiket 1..5

@nb.njit(cache=True, fastmath=True)
def sor(H, tip, F, w, n):
    h, g = H.shape  # tip: 0 dış, 1 serbest, 2 sabit ; serbest kenar: dış komşu yok sayılır (Neumann)
    for it in range(n):
        for renk in range(2):
            for y in range(1, h - 1):
                for x in range(1 + (y + renk) % 2, g - 1, 2):
                    if tip[y, x] != 1: continue
                    s = 0.; k = 0
                    if tip[y - 1, x]: s += H[y - 1, x]; k += 1
                    if tip[y + 1, x]: s += H[y + 1, x]; k += 1
                    if tip[y, x - 1]: s += H[y, x - 1]; k += 1
                    if tip[y, x + 1]: s += H[y, x + 1]; k += 1
                    if k: H[y, x] += w * ((s - F[y, x]) / k - H[y, x])
    return H

def ciz_yukseklik(H, tip, C, o):
    """3B eğriyi sabit yükseklik olarak ızgaraya basar."""
    q = pik(xz(C), o); n = int(np.abs(np.diff(q, axis=0)).max(1).sum() * 3) + 2; u = np.linspace(0, len(q) - 1, n); i = np.arange(len(q)); x = np.interp(u, i, q[:, 0]); y = np.interp(u, i, q[:, 1]); h = np.interp(u, i, C[:, 1]); a = np.round(x).astype(int), np.round(y).astype(int)
    ic = (a[0] >= 0) & (a[1] >= 0) & (a[0] < H.shape[1]) & (a[1] < H.shape[0]); H[a[1][ic], a[0][ic]] = h[ic]; tip[a[1][ic], a[0][ic]] = 2

# panel başına sarkma yükü (1/m): geniş açıklık çok sarkar
YUKLER = dict(on=.24, p4g=.135, p3p4=.40, p2p3=.40, p1p2=.38)
def coz(yuk=YUKLER, o=OLC, n=2600):
    g, h = GEN // o, YUK // o; etiket = np.zeros((h, g), np.uint8)
    for i, a in enumerate(PAD): etiket[maske(PANEL[a], g, h, o)] = i + 1
    tip = (etiket > 0).astype(np.uint8); H = np.where(tip, 1.1, 0.).astype(np.float64); F = np.zeros((h, g)); dx = o / PX
    for i, a in enumerate(PAD): F[etiket == i + 1] = yuk[a] * dx * dx
    # arka kenara doğru yük artar: kenar aşağı kıvrılır
    _y, _x = np.mgrid[0:h, 0:g]; ka = np.concatenate([ARKA[k] for k in ('p1p2', 'p2p3', 'p3p4', 'p4g')])[::6]; from scipy.spatial import cKDTree; dk = cKDTree(ka).query(np.stack([X0 + (_x + .5) * dx, Z0 + (_y + .5) * dx], -1).reshape(-1, 2), workers=2)[0].reshape(h, g); F *= .82 + .75 * np.exp(-dk / .55)
    for C in [PARMAK[p][0] - np.stack([0 * u, .34 * parmak_r(u), 0 * u], 1) for p in PARMAK for u in [np.linspace(0, 1, len(PARMAK[p][0]))]] + [ZKOL, YAN]: ciz_yukseklik(H, tip, C, o)
    H = sor(H, tip, F, 1.985, n); return H, tip, etiket
def genislet(A, m, k=24):
    """Maske dışına değer taşır (örnekleme ve mip için)."""
    A = A.astype(np.float32).copy(); m = m.copy(); ker = np.ones((3, 3), np.float32)
    for _ in range(k):
        w = cv2.filter2D(m.astype(np.float32), -1, ker, borderType=cv2.BORDER_CONSTANT); s = cv2.filter2D(np.where(m[..., None] if A.ndim == 3 else m, A, 0), -1, ker, borderType=cv2.BORDER_CONSTANT); y = (~m) & (w > 0)
        A[y] = s[y] / (w[y][:, None] if A.ndim == 3 else w[y]); m |= y
    return A
if __name__ == '__main__':
    import time; t = time.time(); H, tip, et = coz(); print('çözüm', round(time.time() - t, 2), 's', H[tip > 0].min(), H[tip > 0].max()); H = genislet(H, tip > 0)
    np.savez(B + 'yuzey.npz', H=H, etiket=et); g = (np.clip((H - .1) / 1.5, 0, 1) * 255).astype(np.uint8); g[tip == 0] = 0; cv2.imwrite(B + 'd_yuzey.png', cv2.applyColorMap(g, cv2.COLORMAP_TURBO))
