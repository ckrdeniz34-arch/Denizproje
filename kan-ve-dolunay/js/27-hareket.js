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
