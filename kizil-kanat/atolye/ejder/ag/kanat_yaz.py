"""Kanat ağını (S/kanat/kanat.npz) oyun biçimine çevirir -> veri/ejder_kanat.kkv. Ek dizi 'ek' (u1 Nx2): sis (zarın vuruşta şişmesi 0-1), titre (arka kenarın titremesi 0-1)."""
import numpy as np, sys; from ortak import *
def yukle(yol=S + 'kanat/kanat.npz'): d = np.load(yol); return {k: d[k] for k in d.files}
if __name__ == '__main__':
    d = yukle(sys.argv[1]) if len(sys.argv) > 1 else yukle(); d['bolge'] = d['tur_v']; d['kb'], d['ka'] = agirlik4(yogun(d['kb'], d['ka'])); ek = np.round(np.stack([d['sis'], d['titre']], 1) * 255).astype('u1'); print(govde_yaz(VERI + 'ejder_kanat.kkv', d, [d['f'], d['f1'], d['f2'], d['f3']], dict(ek=ek), dict(ek='u1 Nx2: sis, titre')))
