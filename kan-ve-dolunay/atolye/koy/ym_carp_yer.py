"""çarpışma farkının nerede olduğunu yazar (0.35 m'den fazla batan hücreler, 4 m kareler)"""
import sys; ad = sys.argv[1]; kod = open('ym_carp.py').read().split('ims = []')[0]; exec(kod)
j, T = yukle(ad); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); st = .15; nx, nz = int((hi[0] - lo[0]) / st) + 2, int((hi[2] - lo[2]) / st) + 2; A = yuzey(T, lo[0], lo[2], st, nx, nz); B = sekil(j, lo[0], lo[2], st, nx, nz); D = B - A
v = (A > .6) & (B > -50); m = v & (D < -.35); u = v & (D > .35); say = {}
for ad_, q in (('batan', m), ('havada', u)):
    iz, ix = np.nonzero(q); say = {}
    for a, b in zip(iz, ix):
        k = (int((lo[0] + b * st) // 4 * 4), int((lo[2] + a * st) // 4 * 4)); e = say.setdefault(k, [0, 0, 0, 0]); e[0] += 1; e[1] += D[a, b]; e[2] += A[a, b]; e[3] += B[a, b]
    print(ad_, int(q.sum()), 'hücre'); [print('  x %d z %d: %d hücre, fark %.2f, yüzey %.2f, şekil %.2f' % (*k, e[0], e[1] / e[0], e[2] / e[0], e[3] / e[0])) for k, e in sorted(say.items(), key=lambda t: -t[1][0])[:16]]
q = m; h = np.histogram(A[q], bins=[0, 1, 2, 3, 4, 5, 6, 7, 7.5, 8.2, 8.5, 9, 10, 12, 20])[0]; print('batan hücrelerin yüzey kotu dağılımı', list(zip([0, 1, 2, 3, 4, 5, 6, 7, 7.5, 8.2, 8.5, 9, 10, 12], h.tolist())))
