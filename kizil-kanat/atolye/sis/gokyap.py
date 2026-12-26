# Sisli Liman'ın sabah göğü: `umhlanga_sunrise` (HDRI Haven, CC0, Kubric kümesi) atolye/gok/gok.py ile veri/gok_sis.* biçimine getirilir.
#   python atolye/sis/gokyap.py C     sonuç <CIKTI>/gokC/veri/ altında; seçilen: C. A ve B denenen öteki hâller. Kaynak .hdr dosyasının yeri gok.py'deki HD klasörüdür
import sys, os
_A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, _A + '/gok'); sys.path.insert(0, _A)
import gok, numpy as np
S = os.environ.get('CIKTI', '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/sis').rstrip('/') + '/'
lum = gok.lum
def boya_a(im, az, el, g):  # umhlanga: mavi gök, güneşe ve ufka doğru şeftali
    w = np.clip((.95 * np.exp(-g / 34) + .42 * np.exp(-np.maximum(el, 0) / 10)), 0, 1)[..., None]; im = im * (np.array([.90, .985, 1.10], np.float32) * (1 - w) + np.array([1.34, .95, .70], np.float32) * w); l = lum(im); return np.maximum(l + (im - l) * (1.35 - .25 * w), 0) * (1 + .55 * np.exp(-g / 18))[..., None]
def boya_b(im, az, el, g):
    l = lum(im); im = im / np.maximum(l, 1e-6) * (l / np.median(l)) ** .62; w = np.clip((.95 * np.exp(-g / 40) + .35 * np.exp(-np.maximum(el, 0) / 9)), 0, 1)[..., None]; im = im * (np.array([.86, 1.0, 1.06], np.float32) * (1 - w) + np.array([1.26, .97, .66], np.float32) * w); l = lum(im); return np.maximum(l + (im - l) * (1.25 - .1 * w), 0)
def boya_c(im, az, el, g):  # A'nın yumuşağı: soluk mavi, eflatuna yakın; güneşe ve ufka doğru şeftali
    w = np.clip((.95 * np.exp(-g / 36) + .46 * np.exp(-np.maximum(el, 0) / 11)), 0, 1)[..., None]; im = im * (np.array([1.02, .95, 1.04], np.float32) * (1 - w) + np.array([1.36, .94, .70], np.float32) * w); l = lum(im); return np.maximum(l + (im - l) * (1.02 + .06 * w), 0) * (1 + .60 * np.exp(-g / 18))[..., None]
V = {
 'A': dict(hdr='umhlanga_sunrise', gunes=(38, 8.0), foto=35.8, ufuk=[(-180, 4.5), (-172, 4.5), (-164, 7), (-158, 6.5), (-150, 9), (-141, 9.4), (-138, 8), (-132, 9.4), (-118, 9.8), (-108, 9.6), (-98, 9.6), (-92, 8.6), (-80, 8.2), (-72, 6.8), (-66, 7), (-60, 6), (-58, 10.6), (-48.5, 10.6), (-47, 5.5), (-42, 7), (-32, 6.6), (-28, 4.5), (-24, 2), (-20, .8), (20, .8), (26, 2.2), (29, 4.2), (43, 4.2), (46, 2.2), (52, .8), (155, .8), (160, 1.6), (166, 3.4), (172, 4.2), (180, 4.5)], gr=((1.0, .60, .30), 3.0), ust=.34, boya=boya_a),
 'B': dict(hdr='kiara_1_dawn', gunes=(38, 8.0), foto=45, ufuk=[(-180, 6.6), (-168, 7.4), (-160, 7), (-150, 6.4), (-140, 5), (-132, 3.8), (-126, 2.6), (-110, 2.6), (-104, 4), (-95, 5.2), (-80, 5), (-68, 4), (-60, 5.4), (-46, 6), (-38, 7.6), (-27, 9), (-15, 8.2), (-5, 7), (0, 6.8), (4, 7.2), (12, 4.6), (22, 3.8), (32, 4.8), (40, 5.4), (47, 4), (54, 3.4), (70, 4.4), (80, 5.8), (92, 6.8), (100, 5.4), (112, 7.4), (118, 8.2), (126, 9.6), (136, 10.2), (143, 8), (150, 8.6), (158, 10.4), (164, 10.6), (172, 8.2), (180, 6.8)], gr=((1.0, .60, .30), 3.0), ust=.34, boya=boya_b),
}
V['C'] = dict(V['A'], boya=boya_c, gr=((1.0, .60, .30), 3.4))
for a in sys.argv[1:]:
    gok.K = S + 'gok' + a; gok.GOK['sis'] = V[a]; gok.nb.set_num_threads(3); gok.yap('sis')
