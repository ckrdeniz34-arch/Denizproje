"""Hareketleri oyunun okuduğu biçime yazar. Küresel dönüşler kaynaktan gelir, yerel (ebeveyne göre) int16 kuaterniyon olarak saklanır.
yaz('insan', isk, {'dur': ('idle-a', dict(dongu=1)), ...})  seçenekler: dongu, hiz, bas, son (kare), duzelt {kemik: q}, islev(RQ, RP, isk) -> (RQ, RP)"""
import json, numpy as np, rig
def ayna(RQ, RP, isk):
    """hareketi sağ-sol çevir: bağlama duruşundan sapmalar aynalanır (iskelet simetrik olmalı)"""
    B = np.array(isk.B); es = [isk.id(n[:-1] + {'l': 'r', 'r': 'l'}[n[-1]]) if n.endswith(('_l', '_r')) else i for i, n in enumerate(isk.names)]; D = rig.qmul(RQ, rig.qinv(B)); D = D[:, es] * [1, -1, -1, 1]; P = RP[:, es] * [-1, 1, 1]; return rig.qnorm(rig.qmul(D, B)), P
def yaz(out, isk, liste, fps=30, olcek=1.0):
    n = len([1 for z in isk.src if z is not None]); assert all(x is not None for x in isk.src[:n]), 'ek kemikler sonda olmalı'; blob, H = b'', dict(fps=fps, kemik=isk.names[:n], ebeveyn=isk.parent[:n], klip={})
    for ad, (src, o) in liste.items():
        Q, P = isk.k.clip(src) if isinstance(src, str) else src; b, s = o.get('bas', 0), o.get('son'); Q, P = Q[b:s], P[b:s]; RQ, RP = isk.poz(Q, P, olcek=1.0, duzelt=o.get('duzelt'))
        if o.get('ayna'): RQ, RP = ayna(RQ, RP, isk)
        if 'islev' in o: RQ, RP = o['islev'](RQ, RP, isk)
        RQ, RP = RQ[:, :n], RP[:, :n]; L = np.zeros_like(RQ)
        for i in range(n): p = isk.parent[i]; L[:, i] = RQ[:, i] if p < 0 else rig.qmul(rig.qinv(RQ[:, p]), RQ[:, i])
        L = rig.qnorm(L)
        for f in range(1, len(L)): L[f] *= np.where((L[f] * L[f - 1]).sum(-1, keepdims=True) < 0, -1, 1)
        kok = RP[:, 0].copy(); yer = None
        if o.get('kok'): yer = kok - kok[0]; kok = kok - np.stack([yer[:, 0], 0 * yer[:, 1], yer[:, 2]], 1)  # kök hareketi ayrı sakla
        H['klip'][ad] = dict(o=len(blob), n=len(L), dongu=int(o.get('dongu', 0)), hiz=o.get('hiz', 1.0), kaynak=src if isinstance(src, str) else 'ozel'); blob += np.round(L * 32767).astype('<i2').tobytes(); H['klip'][ad]['k'] = len(blob); blob += kok.astype('<f4').tobytes()
    open(out + '.bin', 'wb').write(blob); json.dump(H, open(out + '.json', 'w')); print(out.split('/')[-1], n, 'kemik', len(liste), 'klip', round(len(blob) / 1024), 'KB')
