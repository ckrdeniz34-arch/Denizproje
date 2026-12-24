/* Hareket: iskelet, klip örnekleme, katmanlı karıştırma, kumaş zincirleri. Çıktı deri matrisleridir (kemik başına 3x4). */
(function (KD) {
  'use strict';
  const H = KD.Har = {}, sqrt = Math.sqrt;
  // ---- klip takımı ----
  H.Klipler = function (j, buf) {
    this.kemik = j.kemik; this.ebeveyn = j.ebeveyn; this.n = j.kemik.length; this.fps = j.fps; this.klip = {};
    for (const a in j.klip) { const k = j.klip[a]; this.klip[a] = { ad: a, n: k.n, dongu: !!k.dongu, hiz: k.hiz, sure: (k.n - 1) / j.fps, q: new Int16Array(buf, k.o, k.n * this.n * 4), k: new Float32Array(buf.slice(k.k, k.k + k.n * 12)) }; }
  };
  // ---- karakter iskeleti (bağlama duruşu) ----
  H.Iskelet = function (j, klipler) {
    const n = this.n = j.kemik.length; this.ad = j.kemik.map(k => k.n); this.eb = Int8Array.from(j.kemik.map(k => k.p)); this.J = new Float32Array(n * 3); this.B = new Float32Array(n * 4); this.ofs = new Float32Array(n * 3); this.yer = {}; this.zincir = j.zincir || []; this.m = klipler ? klipler.n : n; this.klipler = klipler;
    j.kemik.forEach((k, i) => { this.J.set(k.j, i * 3); this.B.set(k.b, i * 4); this.yer[k.n] = i; });
    for (let i = 0; i < n; i++) { const p = this.eb[i]; if (p < 0) continue; const b = this.B, x = this.J[i * 3] - this.J[p * 3], y = this.J[i * 3 + 1] - this.J[p * 3 + 1], z = this.J[i * 3 + 2] - this.J[p * 3 + 2], q = p * 4; dondur(-b[q], -b[q + 1], -b[q + 2], b[q + 3], x, y, z, this.ofs, i * 3); }
    // bacak boyu oranı: kök yüksekliği bununla ölçeklenir
    const J = this.J, d = (a, b) => Math.hypot(J[a * 3] - J[b * 3], J[a * 3 + 1] - J[b * 3 + 1], J[a * 3 + 2] - J[b * 3 + 2]), Y = this.yer; this.oran = j.ek && j.ek.oran || ('thigh_l' in Y ? (d(Y.thigh_l, Y.calf_l) + d(Y.calf_l, Y.foot_l)) / 0.84 : 1);
  };
  function dondur(x, y, z, w, a, b, c, o, i) { const u = 2 * (y * c - z * b), v = 2 * (z * a - x * c), t = 2 * (x * b - y * a); o[i] = a + w * u + y * t - z * v; o[i + 1] = b + w * v + z * u - x * t; o[i + 2] = c + w * t + x * v - y * u; }
  H.dondur = dondur;
  // ---- duruş: yerel kuaterniyonlar + kök ----
  H.Durus = function (n) { this.q = new Float32Array(n * 4); this.k = new Float32Array(3); };
  const D = 1 / 32767;
  H.ornekle = (kl, k, t, o) => { // klip k, t saniye -> duruş o
    const n = kl.n * 4, F = k.n - 1; let f = t * kl.fps; if (k.dongu) { f %= F; if (f < 0) f += F; } else f = f < 0 ? 0 : f > F ? F : f; const i = Math.min(F, f | 0), j = Math.min(F, i + 1), u = f - i, a = i * n, b = j * n, q = k.q, O = o.q, u1 = (1 - u) * D, u2 = u * D;
    for (let e = 0; e < n; e++) O[e] = q[a + e] * u1 + q[b + e] * u2; const K = k.k; o.k[0] = K[i * 3] * (1 - u) + K[j * 3] * u; o.k[1] = K[i * 3 + 1] * (1 - u) + K[j * 3 + 1] * u; o.k[2] = K[i * 3 + 2] * (1 - u) + K[j * 3 + 2] * u; };
  H.karistir = (a, b, w, maske, n) => { // a'ya b'yi w kadar kat (maske: kemik başına çarpan)
    const A = a.q, B = b.q; for (let i = 0; i < n; i++) { const e = i * 4, m = maske ? maske[i] * w : w; if (m <= 0) continue; const s = A[e] * B[e] + A[e + 1] * B[e + 1] + A[e + 2] * B[e + 2] + A[e + 3] * B[e + 3] < 0 ? -m : m, r = 1 - m; A[e] = A[e] * r + B[e] * s; A[e + 1] = A[e + 1] * r + B[e + 1] * s; A[e + 2] = A[e + 2] * r + B[e + 2] * s; A[e + 3] = A[e + 3] * r + B[e + 3] * s; }
    const m = maske ? maske[0] * w : w; for (let i = 0; i < 3; i++) a.k[i] += (b.k[i] - a.k[i]) * m; };
  // ---- örnek (tek birimin iskelet durumu) ----
  H.Beden = function (isk) { const n = isk.n; this.isk = isk; this.d = new H.Durus(isk.m); this.t = new H.Durus(isk.m); this.Q = new Float32Array(n * 4); this.P = new Float32Array(n * 3); this.ekq = null; this.zp = null; };
  // yerel duruştan küresel dönüş ve konumlar; ek: {kemikNo: [x,y,z,w]} yerel ek dönüşler
  H.fk = (b, ek) => {
    const s = b.isk, n = s.n, m = s.m, q = b.d.q, Q = b.Q, P = b.P, eb = s.eb, of = s.ofs, o = s.oran; 
    for (let i = 0; i < n; i++) { const e = i * 4, p = eb[i]; let x, y, z, w; if (i < m) { x = q[e]; y = q[e + 1]; z = q[e + 2]; w = q[e + 3]; const l = 1 / sqrt(x * x + y * y + z * z + w * w); x *= l; y *= l; z *= l; w *= l; } else { // ek kemik: ebeveynle birlikte
        const B = s.B, r = p * 4, ax = -B[r], ay = -B[r + 1], az = -B[r + 2], aw = B[r + 3], bx = B[e], by = B[e + 1], bz = B[e + 2], bw = B[e + 3]; x = aw * bx + ax * bw + ay * bz - az * by; y = aw * by - ax * bz + ay * bw + az * bx; z = aw * bz + ax * by - ay * bx + az * bw; w = aw * bw - ax * bx - ay * by - az * bz; }
      if (ek && ek[i]) { const k = ek[i], a = x, c = y, d = z, f = w; x = f * k[0] + a * k[3] + c * k[2] - d * k[1]; y = f * k[1] - a * k[2] + c * k[3] + d * k[0]; z = f * k[2] + a * k[1] - c * k[0] + d * k[3]; w = f * k[3] - a * k[0] - c * k[1] - d * k[2]; }
      if (p < 0) { Q[e] = x; Q[e + 1] = y; Q[e + 2] = z; Q[e + 3] = w; P[i * 3] = b.d.k[0] * o; P[i * 3 + 1] = b.d.k[1] * o; P[i * 3 + 2] = b.d.k[2] * o; }
      else { const r = p * 4, a = Q[r], c = Q[r + 1], d = Q[r + 2], f = Q[r + 3]; Q[e] = f * x + a * w + c * z - d * y; Q[e + 1] = f * y - a * z + c * w + d * x; Q[e + 2] = f * z + a * y - c * x + d * w; Q[e + 3] = f * w - a * x - c * y - d * z; dondur(a, c, d, f, of[i * 3], of[i * 3 + 1], of[i * 3 + 2], P, i * 3); P[i * 3] += P[p * 3]; P[i * 3 + 1] += P[p * 3 + 1]; P[i * 3 + 2] += P[p * 3 + 2]; } }
  };
  // deri matrisleri: out[ofs + kemik*12] satır satır 3x4
  H.deri = (b, O, o0) => { const s = b.isk, n = s.n, Q = b.Q, P = b.P, B = s.B, J = s.J;
    for (let i = 0; i < n; i++) { const e = i * 4, a = Q[e], c = Q[e + 1], d = Q[e + 2], f = Q[e + 3], bx = -B[e], by = -B[e + 1], bz = -B[e + 2], bw = B[e + 3], x = f * bx + a * bw + c * bz - d * by, y = f * by - a * bz + c * bw + d * bx, z = f * bz + a * by - c * bx + d * bw, w = f * bw - a * bx - c * by - d * bz, o = o0 + i * 12, jx = J[i * 3], jy = J[i * 3 + 1], jz = J[i * 3 + 2];
      const m0 = 1 - 2 * (y * y + z * z), m1 = 2 * (x * y - z * w), m2 = 2 * (x * z + y * w), m3 = 2 * (x * y + z * w), m4 = 1 - 2 * (x * x + z * z), m5 = 2 * (y * z - x * w), m6 = 2 * (x * z - y * w), m7 = 2 * (y * z + x * w), m8 = 1 - 2 * (x * x + y * y);
      O[o] = m0; O[o + 1] = m1; O[o + 2] = m2; O[o + 3] = P[i * 3] - (m0 * jx + m1 * jy + m2 * jz); O[o + 4] = m3; O[o + 5] = m4; O[o + 6] = m5; O[o + 7] = P[i * 3 + 1] - (m3 * jx + m4 * jy + m5 * jz); O[o + 8] = m6; O[o + 9] = m7; O[o + 10] = m8; O[o + 11] = P[i * 3 + 2] - (m6 * jx + m7 * jy + m8 * jz); } };
})(window.KD);
/* Kumaş: pelerin, etek, saç, kuyruk. Kemik zincirleri dünya uzayında yaylı parçacıklarla sallanır, bacak ve gövdeye girmez. */
(function (KD) {
  'use strict';
  const H = KD.Har, A = 1 / 60, R = new Float32Array(3 * 8), V = new Float32Array(3), KAP = [['thigh_l', 'calf_l', 0.10], ['thigh_r', 'calf_r', 0.10], ['calf_l', 'foot_l', 0.075], ['calf_r', 'foot_r', 0.075], ['pelvis', 'spine_02', 0.15], ['spine_02', 'neck', 0.16]];
  H.ruzgar = { x: 0.55, z: 0.25, guc: 1 };
  // u: { x, y, z, yon, olcek }. hedef: {zincirAdı: [x, y, z, güç, kaçıncı nokta]} (kanat açma gibi durumlarda ucu bir yere çeker)
  H.kumas = (b, u, dt, hedef) => {
    const s = b.isk, Z = s.zincir; if (!Z.length) return; const S = Math.sin(u.yon), C = Math.cos(u.yon), k = u.olcek, P = b.P, Q = b.Q, B = s.B, J = s.J, ilk = !b.zp;
    if (ilk) { b.zp = Z.map(z => ({ c: new Float32Array((z.ids.length + 1) * 3), p: new Float32Array((z.ids.length + 1) * 3), l: new Float32Array(z.ids.length) })); b.zf = Math.random() * 9; b.kap = KAP.filter(c => c[0] in s.yer && c[1] in s.yer).map(c => [s.yer[c[0]], s.yer[c[1]], c[2]]); }
    const n = ilk ? 1 : Math.min(3, Math.max(1, Math.round(dt / A))), dun = (x, y, z, o, i) => { o[i] = (x * C + z * S) * k + u.x; o[i + 1] = y * k + u.y; o[i + 2] = (z * C - x * S) * k + u.z; }, t = KD.U.uZaman.value + b.zf;
    const kap = b.kapD || (b.kapD = new Float32Array(b.kap.length * 7)); for (let i = 0; i < b.kap.length; i++) { const c = b.kap[i], o = i * 7; dun(P[c[0] * 3], P[c[0] * 3 + 1], P[c[0] * 3 + 2], kap, o); dun(P[c[1] * 3], P[c[1] * 3 + 1], P[c[1] * 3 + 2], kap, o + 3); kap[o + 6] = c[2] * k; }
    for (let zi = 0; zi < Z.length; zi++) {
      const z = Z[zi], id = z.ids, m = id.length, d = b.zp[zi], c = d.c, p = d.p, e = id[m - 1] * 4, h = hedef && hedef[z.ad];
      for (let i = 0; i < m; i++) dun(P[id[i] * 3], P[id[i] * 3 + 1], P[id[i] * 3 + 2], R, i * 3); // dinlenme noktaları
      { const ax = Q[e], ay = Q[e + 1], az = Q[e + 2], aw = Q[e + 3], bx = -B[e], by = -B[e + 1], bz = -B[e + 2], bw = B[e + 3], j = id[m - 1] * 3; H.dondur(aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz, z.son[0] - J[j], z.son[1] - J[j + 1], z.son[2] - J[j + 2], V, 0); dun(P[j] + V[0], P[j + 1] + V[1], P[j + 2] + V[2], R, m * 3); }
      const uzak = Math.abs(c[0] - R[0]) + Math.abs(c[1] - R[1]) + Math.abs(c[2] - R[2]) > 6;
      if (ilk || uzak) { for (let i = 0; i < (m + 1) * 3; i++) c[i] = p[i] = R[i]; for (let i = 0; i < m; i++) d.l[i] = Math.hypot(R[i * 3 + 3] - R[i * 3], R[i * 3 + 4] - R[i * 3 + 1], R[i * 3 + 5] - R[i * 3 + 2]); }
      const x0 = c[0], y0 = c[1], z0 = c[2], es = H.ruzgar.guc * z.wind, rx = H.ruzgar.x * es * (3.2 + 2.6 * Math.sin(t * 1.3 + zi) + 1.4 * Math.sin(t * 3.7 + zi * 2.1)), rz = H.ruzgar.z * es * (3.2 + 2.6 * Math.sin(t * 1.1 + zi * 1.7) + 1.4 * Math.sin(t * 4.3));
      for (let q = 0; q < n; q++) {
        const f = (q + 1) / n; c[0] = x0 + (R[0] - x0) * f; c[1] = y0 + (R[1] - y0) * f; c[2] = z0 + (R[2] - z0) * f;
        for (let i = 1; i <= m; i++) { const o = i * 3, w = i / m; let vx = (c[o] - p[o]) * z.damp, vy = (c[o + 1] - p[o + 1]) * z.damp, vz = (c[o + 2] - p[o + 2]) * z.damp; const hz = Math.hypot(vx, vy, vz), mx = 0.42 * k; if (hz > mx) { const r = mx / hz; vx *= r; vy *= r; vz *= r; } p[o] = c[o]; p[o + 1] = c[o + 1]; p[o + 2] = c[o + 2]; c[o] += vx + rx * w * A * A; c[o + 1] += vy - 9 * z.grav * A * A * (0.35 + 0.65 * w); c[o + 2] += vz + rz * w * A * A;
          const st = z.stiff * (1 - w * 0.5); c[o] += (R[o] - c[o]) * st; c[o + 1] += (R[o + 1] - c[o + 1]) * st; c[o + 2] += (R[o + 2] - c[o + 2]) * st;
          if (h && i >= (h[4] || 1)) { const g = h[3]; c[o] += (h[0] - c[o]) * g; c[o + 1] += (h[1] - c[o + 1]) * g; c[o + 2] += (h[2] - c[o + 2]) * g; } }
        for (let r = 0; r < 2; r++) for (let i = 1; i <= m; i++) { const o = i * 3, a = o - 3; // gövde kapsülleri, sonra boy
            for (let g = 0; g < b.kap.length; g++) { const y = g * 7, ax = kap[y], ay = kap[y + 1], az = kap[y + 2], ex = kap[y + 3] - ax, ey = kap[y + 4] - ay, ez = kap[y + 5] - az, rr = kap[y + 6] + z.r * k; let w = ((c[o] - ax) * ex + (c[o + 1] - ay) * ey + (c[o + 2] - az) * ez) / (ex * ex + ey * ey + ez * ez + 1e-6); w = w < 0 ? 0 : w > 1 ? 1 : w; const dx = c[o] - ax - ex * w, dy = c[o + 1] - ay - ey * w, dz = c[o + 2] - az - ez * w, l = dx * dx + dy * dy + dz * dz; if (l < rr * rr && l > 1e-8) { const y2 = rr / Math.sqrt(l) - 1; c[o] += dx * y2; c[o + 1] += dy * y2; c[o + 2] += dz * y2; } }
            const ze = u.zemin; if (ze !== undefined && c[o + 1] < ze + 0.03) c[o + 1] = ze + 0.03;
            const dx = c[o] - c[a], dy = c[o + 1] - c[a + 1], dz = c[o + 2] - c[a + 2], l = Math.hypot(dx, dy, dz) + 1e-6, y = d.l[i - 1] / l; c[o] = c[a] + dx * y; c[o + 1] = c[a + 1] + dy * y; c[o + 2] = c[a + 2] + dz * y; }
      }
      // kemik dönüşleri: dinlenme yönünden yeni yöne en kısa yay (gövde uzayında)
      for (let i = 0; i < m; i++) { const o = i * 3, g = id[i]; let ax = R[o + 3] - R[o], ay = R[o + 4] - R[o + 1], az = R[o + 5] - R[o + 2], bx = c[o + 3] - c[o], by = c[o + 4] - c[o + 1], bz = c[o + 5] - c[o + 2]; let T = ax * C - az * S; az = az * C + ax * S; ax = T; T = bx * C - bz * S; bz = bz * C + bx * S; bx = T; const la = 1 / (Math.hypot(ax, ay, az) + 1e-9), lb = 1 / (Math.hypot(bx, by, bz) + 1e-9); ax *= la; ay *= la; az *= la; bx *= lb; by *= lb; bz *= lb;
        let x = ay * bz - az * by, y = az * bx - ax * bz, w2 = ax * by - ay * bx, w = 1 + ax * bx + ay * by + az * bz; if (w < 1e-4) { x = 1; y = 0; w2 = 0; w = 0; } const l = 1 / Math.hypot(x, y, w2, w); x *= l; y *= l; const zq = w2 * l; w *= l; const e4 = g * 4, a = Q[e4], cc = Q[e4 + 1], dd = Q[e4 + 2], ff = Q[e4 + 3]; Q[e4] = w * a + x * ff + y * dd - zq * cc; Q[e4 + 1] = w * cc - x * dd + y * ff + zq * a; Q[e4 + 2] = w * dd + x * cc - y * a + zq * ff; Q[e4 + 3] = w * ff - x * a - y * cc - zq * dd;
        const wx = (c[o] - u.x) / k, wz = (c[o + 2] - u.z) / k; P[g * 3] = wx * C - wz * S; P[g * 3 + 1] = (c[o + 1] - u.y) / k; P[g * 3 + 2] = wz * C + wx * S; }
    }
  };
})(window.KD);
