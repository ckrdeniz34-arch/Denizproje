"""Oyunun tek ikili kap biçimi (.kkv). Okuyan: js/05-yukle.js
yaz('veri/ad.kkv', bilgi=dict(...), poz=np.array(..., 'i2'), ind=np.array(..., 'u4'), ...)   diziler: f4 i2 u2 i1 u1 u4 i4, C sırası; şekil başlıkta saklanır
fark=('ind', ...): bu diziler komşu farkı ve bayt düzlemleriyle yazılır (gzip'te yarıya iner); yalnız tamsayı diziler. Son boyut kadar adımla fark alınır."""
import json, struct, numpy as np
TIP = {'f4', 'i2', 'u2', 'i1', 'u1', 'u4', 'i4'}
def yaz(yol, bilgi=None, fark=(), **diziler):
    h, g, o = [], [], 0
    for ad, a in diziler.items():
        a = np.ascontiguousarray(a); t = a.dtype.str[1:]; assert t in TIP, (ad, a.dtype); d = dict(ad=ad, t=t, n=int(a.size), s=list(a.shape), o=o)
        if ad in fark:
            assert t != 'f4'; k = a.shape[-1] if a.ndim > 1 else 1; r = a.reshape(-1, k).astype(np.int64); e = np.diff(r, axis=0, prepend=0).ravel(); by = a.dtype.itemsize; m = (1 << (8 * by)) - 1
            e = (e + (1 << (8 * by - 1))) % (1 << (8 * by)) - (1 << (8 * by - 1))
            z = ((e << 1) ^ (e >> 63)) & m; b = b''.join(((z >> (8 * i)) & 255).astype('u1').tobytes() for i in range(by)); d.update(fark=1, adim=k)
        else: b = a.tobytes()
        b += b'\0' * (-len(b) % 4); g.append(b); o += len(b); h.append(d)
    j = json.dumps(dict(bilgi=bilgi or {}, diziler=h), ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(yol, 'wb').write(b'KKV1' + struct.pack('<I', len(j)) + j + b''.join(g))
def oku(yol):
    b = open(yol, 'rb').read(); assert b[:4] == b'KKV1'; n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = {'bilgi': h['bilgi']}
    for d in h['diziler']:
        t = np.dtype('<' + d['t']); p = 8 + n + d['o']
        if d.get('fark'):
            by = t.itemsize; z = sum(np.frombuffer(b, 'u1', d['n'], p + i * d['n']).astype(np.int64) << (8 * i) for i in range(by)); e = (z >> 1) ^ -(z & 1); a = np.cumsum(e.reshape(-1, d['adim']), axis=0); a = (a & ((1 << (8 * by)) - 1)).astype('u8').astype(f'<u{by}').view(t).reshape(d['s'])
        else: a = np.frombuffer(b, t, d['n'], p).reshape(d['s'])
        o[d['ad']] = a
    return o
if __name__ == '__main__':  # kendini sına
    r = np.random.default_rng(1); v = dict(a=r.integers(-32768, 32767, (1000, 3)).astype('i2'), b=r.integers(0, 90000, 3000).astype('u4'), c=r.random(77).astype('f4'), d=r.integers(0, 255, (33, 4)).astype('u1'), e=r.integers(-2**31, 2**31 - 1, 500).astype('i4'), f=r.integers(0, 2**32 - 1, 500).astype('u4'))
    yaz('/tmp/claude-0/s/783266936784/scratchpad/ej/dene/k.kkv', dict(x=1), ('a', 'b', 'd', 'e', 'f'), **v); g = oku('/tmp/claude-0/s/783266936784/scratchpad/ej/dene/k.kkv'); print({k: bool((g[k] == v[k]).all()) for k in v})
