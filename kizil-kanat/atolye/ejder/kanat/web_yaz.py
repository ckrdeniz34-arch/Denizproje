"""WebGL sınaması için veri: kanat.npz + poz matrisleri -> web/kanat.json"""
import base64; from ortak import *
import poz as Z
d = np.load(B + 'kanat.npz'); y = lambda a, t: base64.b64encode(np.ascontiguousarray(a, t).tobytes()).decode(); HP = Z.hareket_pozlari(); M = {}
for a, (R, T, J) in {**{k: Z.dunya(v) for k, v in Z.POZ.items()}, **{'h_' + k: v for k, v in HP.items()}}.items(): m = np.zeros((len(AD), 16), np.float32); m[:, [0, 1, 2]] = R[:, :, 0]; m[:, [4, 5, 6]] = R[:, :, 1]; m[:, [8, 9, 10]] = R[:, :, 2]; m[:, [12, 13, 14]] = T; m[:, 15] = 1; M[a] = y(m, np.float32)
json.dump(dict(v=y(d['v'], np.float32), n=y(d['n'], np.float32), teg=y(d['teg'], np.float32), uv=y(d['uv'], np.float32), kb=y(d['kb'], np.uint8), ka=y(np.round(d['ka'] * 255), np.uint8), sis=y(d['sis'], np.float32), titre=y(d['titre'], np.float32), f=y(np.concatenate([d['f'][d['tur_v'][d['f'][:, 0]] == 0], d['f'][d['tur_v'][d['f'][:, 0]] == 1]]), np.uint32), nkol=int((d['tur_v'][d['f'][:, 0]] == 0).sum()), poz=M), open(B + 'web/kanat.json', 'w'))
