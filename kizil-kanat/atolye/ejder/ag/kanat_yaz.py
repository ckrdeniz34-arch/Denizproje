"""Kanat ağını (S/kanat/kanat.npz) oyun biçimine çevirir -> veri/ejder_kanat.kkv. Kökte küçük düzeltme: kolun gövde içinde kalan ilk halkaları incelir; ön zarın gövdeye giren ucu derine gömülür ve omuzla döner (katlanınca göğüsten dışarı çıkmasın).
Ek dizi 'ek' (u1 Nx4): sis (zarın vuruşta şişmesi), titre (arka kenarın titremesi), kok (1 omuzda .. 0 kolun üçte birinde: gövde rengine geçiş payı), 0."""
import numpy as np, sys; from ortak import *
def kay(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def yukle(yol=S + 'kanat/kanat.npz'):
    d = dict(np.load(yol)); v = d['v'].astype(float); t = d['tur_v']; W = yogun(d['kb'], d['ka']); x, y, z = v.T
    on = (t == 1) & (z < -1.45) & (x < 1.6); k = on * .85 * (1 - kay(1.10, 1.5, x)) * kay(.70, .90, x); h = np.zeros(len(AD), np.float32); h[NO['kol_r']] = 1; W = W * (1 - k[:, None]) + h * k[:, None]
    g = on * (1 - kay(.70, 1.0, x)); v = v + g[:, None] * np.array([-.13, -.03, .12]); d['v'] = v.astype(np.float32); d['kb'], d['ka'] = agirlik4(W); d['bolge'] = t; K0, K1 = EK[NO['kol_r']], EK[NO['onkol_r']]; e = bir(K1 - K0); s_ = (v - K0) @ e; kk = (t == 0) * (1 - kay(.18, .62, s_)); ek_ = K0 + s_[:, None] * e; v = np.where((kk > 0)[:, None], ek_ + (v - ek_) * (1 - .55 * kk)[:, None] - e * (.10 * kk)[:, None] - np.array([0, .10, 0]) * kk[:, None], v); d['v'] = v.astype(np.float32); d['kok'] = np.where(t == 0, 1 - kay(.45, 1.25, (v - K0) @ e), .85 * (1 - kay(.25, .75, np.linalg.norm(np.stack([x - .75, (z + .6) * .28], 1), axis=1)))); return d
if __name__ == '__main__':
    d = yukle(sys.argv[1]) if len(sys.argv) > 1 else yukle(); ek = np.round(np.clip(np.stack([d['sis'], d['titre'], d['kok'], 0 * d['sis']], 1), 0, 1) * 255).astype('u1'); print(govde_yaz(VERI + 'ejder_kanat.kkv', d, [d['f'], d['f1'], d['f2'], d['f3']], dict(ek=ek), dict(ek='u1 Nx4: sis, titre, kok, 0')))
