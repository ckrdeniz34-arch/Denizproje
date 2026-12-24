"""Kan kılıcı: kandan namlu (kılıç biçimi: geriye kavisli, uca doğru yalmanı geniş) + koyu maden kabza. Çalıştır: bl/bin/python karakter/kankilici.py [png]
Başlangıç noktası kabzanın ortası, namlu +z, kesen ağız +x (41-efekt.js el eksenleri: x parmak yönü, y başparmak yönü; dosyada namlu +y, ağız +x). 'cam' katmanı isik=1; UV tek bir cam parçasının içine sabitlenir (kurşun çizgiler görünmez)."""
import sys, math, numpy as np; sys.path[:0] = ['bl_lib', 'karakter']; import sahne, bpy; from statik import Statik, onizle; from kahraman import birim, yonu_duzelt
sahne.temiz(); PI = math.pi; s = Statik('kankilici'); PARLAK, KOYU = (.426, .172), (.166, .088)  # cam dokusunda parlak ve koyu turuncu parçanın ortası
def cevrik(o): V = np.array([v.co[:] for v in o.data.vertices]); o.data.vertices.foreach_set('co', np.stack([-V[:, 1], V[:, 0], V[:, 2]], 1).astype('f').ravel()); o.data.update(); return o  # ağız -y'den +x'e
def cam(o, renk, uv, isik=1.0): s.ekle(cevrik(o), 'cam', renk=renk, isik=isik, sert=None, uv=np.tile(uv, (len(o.data.loops), 1))); return o
# --- namlu: 1.05 m, 12 dilim; ortasında açık renk öz ---
N = 11; t = np.array([0, .08, .20, .34, .48, .60, .70, .79, .88, .95, 1.0]); zz = .086 + 1.040 * t; yy = .170 * np.clip((t - .10) / .90, 0, 1) ** 2.0; D = birim(np.stack([0 * t, np.gradient(yy, zz), np.ones(N)], 1)); E = np.stack([0 * t, -D[:, 2], D[:, 1]], 1)  # E: kesen ağız yönü
w1 = np.interp(t, [0, .10, .45, .60, .72, .84, .93, 1], [.022, .026, .024, .026, .036, .032, .019, 0]); w2 = np.interp(t, [0, .10, .60, .70, .84, .93, 1], [.020, .017, .016, .022, .016, .008, 0]); k = np.interp(t, [0, .6, .85, 1], [.0085, .0070, .0055, 0]); C = np.stack([0 * t, yy, zz], 1); X = np.array([1.0, 0, 0])
dalga = .0022 * np.sin(t * 31)  # sıvı gibi hafif dalgalı ağız
agiz, sirt = C + E * (w1 + dalga * (w1 > 0))[:, None], C - E * w2[:, None]; o1 = lambda x: C + E * (w1 * .30)[:, None] + X * (k * x)[:, None]; o2 = lambda x: C - E * (w2 * .25)[:, None] + X * (k * x)[:, None]
def serit(ad, A, B): return sahne.ag(ad, np.concatenate([A, B]), [(i, i + 1, i + 1 + N, i + N) for i in range(N - 1)])
def duz(o, x): # yüzler x yönünde dışa baksın
    n = np.array([p.normal[:] for p in o.data.polygons]).mean(0)
    if n[0] * x < 0: o.data.flip_normals()
    return o
for x in (1, -1):
    cam(duz(serit('n1', agiz, o1(x)), x), (1.27, .15, .22), KOYU); cam(duz(serit('oz', o1(x), o2(x)), x), (1.27, .92, .95), PARLAK); cam(duz(serit('n2', o2(x), sirt), x), (1.27, .15, .22), KOYU)
# --- sırttan geriye kıvrılan kan damarı dikenleri ---
def diken(i, boy, kal): p, d = sirt[i], birim(-E[i] * .8 + D[i] * .75); q = p + d * boy * .55 + D[i] * boy * .10; u = p + d * boy * .8 + D[i] * boy * .55; a = p - D[i] * kal * 1.7 + E[i] * .004; b = p + D[i] * kal * 1.7 + E[i] * .004; V = [a, b, q - D[i] * kal * .7 + X * kal * .5, q - D[i] * kal * .7 - X * kal * .5, u, p + X * kal * .6, p - X * kal * .6]; return yonu_duzelt(sahne.ag('d', V, [(0, 5, 2), (5, 1, 2), (0, 3, 6), (6, 3, 1), (2, 1, 4), (1, 3, 4), (0, 2, 4), (3, 0, 4)]))
for i, boy, kal in ((1, .055, .006), (3, .040, .005)): cam(diken(i, boy, kal), (1.27, .15, .22), KOYU)
# --- kabza: siper iki küçük yarasa kanadı, sarılı tutamak, yakutlu topuz ---
def donel(prof, seg): V = [(r * math.cos(i / seg * 2 * PI), r * 1.18 * math.sin(i / seg * 2 * PI), z) for r, z in prof for i in range(seg)]; F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range((len(prof) - 1) * seg, len(prof) * seg))]; return yonu_duzelt(sahne.ag('k', V, F))
s.ekle(cevrik(donel([(.0150, -.080), (.0185, -.045), (.0160, 0), (.0185, .040), (.0150, .066)], 6)), 'demir', renk=(.62, .50, .56), sert=50)
for y in (1, -1):
    dis = [(.010, .062), (.034, .058), (.050, .066), (.062, .060), (.098, .108), (.060, .086), (.030, .092), (.010, .094)]; n = len(dis); V = [(0, y * a, z) for a, z in dis] + [(.0125, y * .026, .076), (-.0125, y * .026, .076)]; s.ekle(cevrik(yonu_duzelt(sahne.ag('siper', V, [(i, (i + 1) % n, n) for i in range(n)] + [((i + 1) % n, i, n + 1) for i in range(n)]))), 'demir', renk=(1.05, .98, 1.12), sert=60)
s.ekle(cevrik(donel([(.0165, .064), (.0205, .074), (.0165, .090)], 6)), 'altin', renk=(1.1, 1, .9), sert=60); s.ekle(cevrik(donel([(.0150, -.092), (.0200, -.084), (.0150, -.076)], 6)), 'altin', renk=(1.1, 1, .9), sert=60)
cam(donel([(.0090, -.122), (.0175, -.110), (.0165, -.096), (.0100, -.089)], 6), (1.27, .15, .22), KOYU, .7)
if len(sys.argv) > 1: onizle(s, sys.argv[1], views=(0, 30, 90), size=1.35, center=(-.05, 0, .50), res=(300, 760), samples=8)
s.yaz(ao=False)
