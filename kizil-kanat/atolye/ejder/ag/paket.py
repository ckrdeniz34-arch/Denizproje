"""UV adalarını 2048 karesine yerleştirir: ızgara maskeleri satır aralıklarıyla (numba), en çok temas eden boş yer. Dönüş 90 derecenin katları; küçük parçalar önce en dar kutularına çevrilir."""
import numpy as np, numba as nb, cv2, time
def _maske(uv, tri, olc, pay):
    k = int(np.ceil(pay / olc)) + 2; w, h = np.ceil(uv.max(0) / olc).astype(int) + 2 * k + 1; ss = 4; M = np.zeros((h * ss, w * ss), np.uint8); P = np.round((uv / olc + k) * ss * 16).astype(np.int32)[tri]
    for p in P: cv2.fillConvexPoly(M, p, 255, cv2.LINE_8, 4)
    r = pay / olc * ss; q = int(np.ceil(r)); yy, xx = np.mgrid[-q:q + 1, -q:q + 1]; M = cv2.dilate(M, (xx * xx + yy * yy <= r * r + .5).astype(np.uint8)); M = M.reshape(h, ss, w, ss).max((1, 3)) > 0; ys, xs = np.nonzero(M); y0, x0 = ys.min(), xs.min(); return M[y0:ys.max() + 1, x0:xs.max() + 1], np.array([k - x0, k - y0]) * olc
def dondur(uv, r): x, y = uv.T; u = [np.stack([x, y], 1), np.stack([-y, x], 1), np.stack([-x, -y], 1), np.stack([y, -x], 1)][int(r)]; return u - u.min(0)
def araliklar(M):
    """Maske satırlarının dolu aralıkları (y, a, b), geniş olan önce; ve çevre hücreleri."""
    A = []
    for y in range(M.shape[0]):
        d = np.diff(np.r_[0, M[y].astype(np.int8), 0]); a, b = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]; A += [(y, p, q) for p, q in zip(a, b)]
    A = np.array(A, np.int32); A = A[np.argsort(-(A[:, 2] - A[:, 1]), kind='stable')]; G = np.zeros((M.shape[0] + 2, M.shape[1] + 2), np.uint8); G[1:-1, 1:-1] = M; H = cv2.dilate(G, np.ones((3, 3), np.uint8)) - G; ys, xs = np.nonzero(H); return A, np.stack([ys, xs], 1).astype(np.int32)
@nb.njit(cache=True)
def _kos(D):
    G = D.shape[0]; R = np.zeros((G, G), np.int32)
    for y in range(G):
        s = 0
        for x in range(G - 1, -1, -1): s = 0 if D[y, x] else s + 1; R[y, x] = s
    return R
@nb.njit(cache=True, parallel=True, fastmath=True)
def _ara(R, K, A, C, h, w, ky, kx):
    """Satır satır tarar; dolu yerleri atlayarak ilerler. Aday: boş aralığın sol ve sağ ucu."""
    G = R.shape[0]; n = G - h + 1; puan = np.full(n, -1e9); yx = np.zeros(n, np.int64); step = max(1, len(C) // 200); son = G - w
    for y in nb.prange(n):
        x = 0
        while x <= son:
            bos = 1 << 30; atla = 0
            for i in range(len(A)):
                k = R[y + A[i, 0], x + A[i, 1]] - (A[i, 2] - A[i, 1])
                if k < 0: atla = R[y + A[i, 0], x + A[i, 1]] + 1; break
                if k < bos: bos = k
            if atla: x += atla; continue
            u = min(x + bos, son)
            for q in (x, u):
                t = 0; m = 0
                for i in range(0, len(C), step): t += K[y + C[i, 0], q + C[i, 1]]; m += 1
                p = t / m - ky * (y + h) / G - kx * (q + w) / G
                if p > puan[y]: puan[y] = p; yx[y] = q
                if u == x: break
            x = u + 1
    j = int(np.argmax(puan)); return puan[j], j, yx[j]
def hazir(adalar, D, olc, ara, kucuk):
    L = []
    for uv, tri in adalar:
        q = []
        for r in range(4):
            M, kay = _maske(dondur(uv * D, r), tri, olc, ara / 2); q.append((M, kay, *araliklar(M)))
        L.append(q)
    return L
def yerlestir(adalar, D, N=2048, olc=4, ara=8, tohum=0, ky=.35, kx=.12, L=None):
    G = N // olc; dol = np.zeros((G, G), np.uint8); K = np.ones((G + 2, G + 2), np.uint8); K[1:-1, 1:-1] = 0; r_ = np.random.default_rng(tohum); L = L or hazir(adalar, D, olc, ara, None); al = np.array([q[0][0].sum() for q in L], float); kut = np.array([max(q[0][0].shape) for q in L], float); sira = np.argsort(-(np.sqrt(al) * .5 + kut * .5) * (1 + (0 if tohum == 0 else .22) * r_.uniform(-1, 1, len(al)))); yer = [None] * len(adalar)
    for i in sira:
        R = _kos(dol); en = (-1e9, None)
        for r in range(4):
            M, kay, A, C = L[i][r]; h, w = M.shape
            if h > G or w > G: continue
            p, y, x = _ara(R, K, A, C, h, w, ky, kx)
            if p > en[0]: en = (p, (r, y, x))
        if en[1] is None: return None
        r, y, x = en[1]; M, kay = L[i][r][:2]; dol[y:y + M.shape[0], x:x + M.shape[1]] |= M; K[1 + y:1 + y + M.shape[0], 1 + x:1 + x + M.shape[1]] |= M; yer[i] = (r, x * olc + kay[0], y * olc + kay[1])
    return yer
def paketle(adalar, D0, N=2048, ara=8, sure=60, say=print, olc=4):
    """Artan yoğunlukla dener; her yoğunlukta birkaç sıra/ağırlık."""
    t = time.time(); D = D0 * .90; iyi = None; A_ = [(.35, .12), (.15, .15), (.6, .05), (.05, .05), (.3, .3)]
    while time.time() - t < sure:
        L = hazir(adalar, D, olc, ara, None); y = None
        for toh in range(40):
            y = yerlestir(adalar, D, N, olc, ara, toh, *A_[toh % 5], L)
            if y or time.time() - t > sure: break
        say(f'    yoğunluk {D:.1f}', f'sığdı (deneme {toh})' if y else 'sığmadı', f'{time.time() - t:.0f} s')
        if y: iyi = (D, y); D *= 1.01
        elif iyi is None: D *= .96
        else: break
    return iyi
