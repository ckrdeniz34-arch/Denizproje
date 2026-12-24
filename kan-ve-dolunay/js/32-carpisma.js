/* Çarpışma: zemin yüksekliği, duvarlar, üstünde yürünen yapılar. Şekiller: silindir (s), kutu (k), rampa (r: kutu gibi ama üstü eğik).
   Yapıların şekilleri modelin json'undan gelir (carp listesi, model uzayında), yerleştirirken dünyaya çevrilir. */
(function (KD) {
  'use strict';
  const HU = 16, C = KD.Carp = { liste: [] }, izg = new Map(), an = (i, j) => i * 4096 + j, gor = new Int32Array(8192); let dam = 1;
  C.temizle = () => { C.liste.length = 0; izg.clear(); };
  // o: { t:'s', x,z, r, y0,y1 } | { t:'k', x,z, hx,hz, a (dönme), y0,y1 } | { t:'r', ..., y0 (alt), y1 (z- ucunun üstü), y2 (z+ ucunun üstü) }; ince: yalnız duvar, kamera geçer; at: üstüne çıkılmaz
  C.ekle = o => { const n = C.liste.length; if (o.t !== 's') { o.c = Math.cos(o.a || 0); o.s = Math.sin(o.a || 0); o.R = Math.hypot(o.hx, o.hz); } else o.R = o.r; o.ym = o.t === 'r' ? Math.max(o.y1, o.y2) : o.y1; C.liste.push(o); for (let j = Math.floor((o.z - o.R - 1) / HU); j <= Math.floor((o.z + o.R + 1) / HU); j++) for (let i = Math.floor((o.x - o.R - 1) / HU); i <= Math.floor((o.x + o.R + 1) / HU); i++) { const k = an(i + 512, j + 512); let l = izg.get(k); if (!l) izg.set(k, l = []); l.push(n); } return o; };
  C.sil = o => { o.yok = true; };
  // model kopyasını ekle: x,y,z, yön (radyan), ölçek
  C.model = (carp, x, y, z, yon, k) => { const s = Math.sin(yon), c = Math.cos(yon), L = []; for (const q of carp) { const o = Object.assign({}, q); o.x = x + (q.x * c + q.z * s) * k; o.z = z + (q.z * c - q.x * s) * k; o.y0 = y + q.y0 * k; o.y1 = y + q.y1 * k; if (q.t === 's') o.r = q.r * k; else { o.hx = q.hx * k; o.hz = q.hz * k; o.a = (q.a || 0) + yon; if (q.t === 'r') o.y2 = y + q.y2 * k; } L.push(C.ekle(o)); } return L; };
  const tara = (x, z, r, f) => { dam++; for (let j = Math.floor((z - r) / HU); j <= Math.floor((z + r) / HU); j++) for (let i = Math.floor((x - r) / HU); i <= Math.floor((x + r) / HU); i++) { const l = izg.get(an(i + 512, j + 512)); if (l) for (let e = 0; e < l.length; e++) { const n = l[e]; if (gor[n] === dam) continue; gor[n] = dam; const o = C.liste[n]; if (!o.yok) f(o); } } };
  // kutunun içindeki yerel konum: lx, lz
  let lx = 0, lz = 0; const yerel = (o, x, z) => { const dx = x - o.x, dz = z - o.z; lx = dx * o.c - dz * o.s; lz = dx * o.s + dz * o.c; }, ust = o => o.t === 'r' ? o.y1 + (o.y2 - o.y1) * KD.M.clamp((lz + o.hz) / (2 * o.hz), 0, 1) : o.y1;
  // yakındaki nesneleri bir kez topla (kapanış yaratmadan): sonuç BU[0..BN)
  const BU = new Array(256); let BN = 0; const topla = (x, z, r) => { dam++; BN = 0; const i0 = Math.floor((x - r) / HU), i1 = Math.floor((x + r) / HU), j0 = Math.floor((z - r) / HU), j1 = Math.floor((z + r) / HU); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const l = izg.get(an(i + 512, j + 512)); if (l) for (let e = 0; e < l.length; e++) { const n = l[e]; if (gor[n] === dam) continue; gor[n] = dam; const o = C.liste[n]; if (!o.yok && BN < 256) BU[BN++] = o; } } };
  // (x,z) noktasında, y+adım'ı aşmayan en yüksek basılacak yer. C.uzerinde: basılan nesne ya da null (toprak)
  C.zemin = (x, z, y, adim) => { let h = KD.Arazi.y(x, z), e = null; const m = y + (adim === undefined ? 0.6 : adim); topla(x, z, 0.1); for (let i = 0; i < BN; i++) { const o = BU[i]; if (o.at) continue; if (o.t === 's') { const dx = x - o.x, dz = z - o.z; if (o.y1 <= m && o.y1 > h && dx * dx + dz * dz < o.r * o.r) { h = o.y1; e = o; } } else { yerel(o, x, z); if (Math.abs(lx) <= o.hx && Math.abs(lz) <= o.hz) { const t = ust(o); if (t <= m && t > h) { h = t; e = o; } } } } C.uzerinde = e; return h; };
  // gövdeyi (yarıçap r, ayak y, boy b) duvarlardan dışarı it. p: {x,z}. C.duvar: en çok iten yüzün normali {nx,nz,o} ya da null
  const D = { nx: 0, nz: 0, o: null, d: 0 }; C.it = (p, r, y, b, adim) => {
    C.duvar = null; D.d = 0; const as = adim === undefined ? 0.6 : adim;
    for (let t = 0; t < 2; t++) { topla(p.x, p.z, r + 0.2); if (!BN) return null; for (let q = 0; q < BN; q++) { const o = BU[q]; if (o.ym <= y + as || o.y0 >= y + b) continue; let nx, nz, g;
        if (o.t === 's') { const dx = p.x - o.x, dz = p.z - o.z, R = o.r + r, k = dx * dx + dz * dz; if (k >= R * R) continue; const l = Math.sqrt(k) || 1e-4; nx = dx / l; nz = dz / l; g = R - l; }
        else { yerel(o, p.x, p.z); if (o.t === 'r' && ust(o) <= y + as) continue; const cx = KD.M.clamp(lx, -o.hx, o.hx), cz = KD.M.clamp(lz, -o.hz, o.hz); let dx = lx - cx, dz = lz - cz; const k = dx * dx + dz * dz; if (k >= r * r) continue; if (k > 1e-8) { const l = Math.sqrt(k); dx /= l; dz /= l; g = r - l; } else { const ax = o.hx - Math.abs(lx), az = o.hz - Math.abs(lz); if (ax < az) { dx = lx < 0 ? -1 : 1; dz = 0; g = ax + r; } else { dx = 0; dz = lz < 0 ? -1 : 1; g = az + r; } } nx = dx * o.c + dz * o.s; nz = -dx * o.s + dz * o.c; }
        p.x += nx * g; p.z += nz * g; if (g > D.d) { D.d = g; D.nx = nx; D.nz = nz; D.o = o; C.duvar = D; } } }
    return C.duvar; };
  // ışın: a'dan b'ye giderken ilk engelin oranı (0..1). r: küre yarıçapı. Araziye ve kalın nesnelere çarpar (ince olanlara değil)
  C.isin = (ax, ay, az, bx, by, bz, r) => { let en = 1; const dx = bx - ax, dy = by - ay, dz = bz - az, L = Math.hypot(dx, dy, dz) || 1e-5, n = Math.max(2, Math.ceil(L / 0.8)); for (let i = 1; i <= n; i++) { const t = i / n, h = KD.Arazi.y(ax + dx * t, az + dz * t) + r; if (ay + dy * t < h) { const t0 = (i - 1) / n, h0 = KD.Arazi.y(ax + dx * t0, az + dz * t0) + r, g0 = ay + dy * t0 - h0, g1 = h - (ay + dy * t); en = t0 + (t - t0) * KD.M.clamp(g0 / (g0 + g1 + 1e-6), 0, 1); break; } }
    tara((ax + bx) / 2, (az + bz) / 2, L / 2 + r, o => { if (o.ince) return; let t0 = 0, t1 = en; // dilim yöntemi
      if (o.t === 's') { const X = ax - o.x, Z = az - o.z, R = o.r + r, a = dx * dx + dz * dz, b = X * dx + Z * dz, c = X * X + Z * Z - R * R, k = b * b - a * c; if (c < 0 || a < 1e-9) { if (c >= 0) return; } else { if (k < 0) return; const s = Math.sqrt(k); t0 = Math.max(t0, (-b - s) / a); t1 = Math.min(t1, (-b + s) / a); if (t0 > t1) return; } }
      else { yerel(o, ax, az); const X = lx, Z = lz, vx = dx * o.c - dz * o.s, vz = dx * o.s + dz * o.c; for (const [p, v, h] of [[X, vx, o.hx + r], [Z, vz, o.hz + r]]) { if (Math.abs(v) < 1e-7) { if (Math.abs(p) > h) return; } else { let a = (-h - p) / v, b = (h - p) / v; if (a > b) { const q = a; a = b; b = q; } t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) return; } }
        if (o.t === 'r') { const eg = (o.y2 - o.y1) / (2 * o.hz), G0 = ay - o.y1 - eg * (Z + o.hz) - r, G1 = dy - eg * vz; if (Math.abs(G1) < 1e-7) { if (G0 >= 0) return; } else { const q = -G0 / G1; if (G1 < 0) t0 = Math.max(t0, q); else t1 = Math.min(t1, q); if (t0 > t1) return; } } } // rampanın eğik üstü
      const l = o.y0 - r, u = o.ym + r; if (Math.abs(dy) < 1e-7) { if (ay < l || ay > u) return; } else { let a = (l - ay) / dy, b = (u - ay) / dy; if (a > b) { const q = a; a = b; b = q; } t0 = Math.max(t0, a); t1 = Math.min(t1, b); if (t0 > t1) return; } if (t0 < en && t0 > 0) en = t0; }); return en; };
  // yakındaki nesneler (ağaç gövdesinden sakınma, kırılacaklar): f(o)
  C.yakin = tara;
})(window.KD);
