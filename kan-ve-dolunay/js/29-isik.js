/* Lambalar ve ateşler: yüzlercesi olabilir, sahneye en yakın dördü gerçekten ışık verir. Alev ve hale çizimini 41-efekt.js yapar. */
(function (KD) {
  'use strict';
  const L = KD.Isiklar = [], S = KD.Isik = { titre: 1 }, sec = [null, null, null, null], guc = [0, 0, 0, 0], ot = new THREE.Vector3(); let b = 0;
  const VR = [1.9, 0.62, 0.22], KR = [0.35, 1.25, 1.45], AM = [1.7, 1.0, 0.42], o = [0, 0];
  // ek geçici ışık (patlama, güç): S.gecici = { x, y, z, r, renk: [r,g,b], sure }
  S.gecici = null;
  S.guncelle = (x, y, z, dt) => {
    b += dt; if (b > 0.25) { b = 0; for (let i = 0; i < 4; i++) sec[i] = null; for (const l of L) { if (l.sondu) continue; const d = (l.x - x) ** 2 + (l.z - z) ** 2 + (l.y - y) ** 2 * 0.5; if (d > (l.r + 26) ** 2) continue; l.d = d; for (let i = 0; i < 4; i++) if (!sec[i] || d < sec[i].d) { for (let j = 3; j > i; j--) sec[j] = sec[j - 1]; sec[i] = l; break; } } }
    const P = KD.U.uIsikP.value, R = KD.U.uIsikR.value, t = KD.U.uZaman.value; for (let i = 0; i < 4; i++) { const l = sec[i], p = P[i], r = R[i]; if (i === 3 && S.gecici) { const g = S.gecici; g.t = (g.t || 0) + dt; const k = Math.max(0, 1 - g.t / g.sure); p.set(g.x, g.y, g.z, g.r); r.set(g.renk[0] * k, g.renk[1] * k, g.renk[2] * k); if (k <= 0) S.gecici = null; continue; }
      if (!l) { r.set(0, 0, 0); p.w = 1; continue; } KD.Bolge.pay(l.x, l.z, o); const f = 0.86 + 0.14 * Math.sin(t * 9 + l.x) * Math.sin(t * 5.3 + l.z), v = l.sahip ? +(l.sahip === 1) : o[0], k = l.sahip ? +(l.sahip === 2) : o[1], a = Math.max(0, 1 - v - k), W = l.renk === 'amber' ? 1 : 0; p.set(l.x, l.y, l.z, l.r); for (let c = 0; c < 3; c++) { const q = W ? AM[c] : VR[c] * v + KR[c] * k + AM[c] * a * 0.4; ot.setComponent(c, q * f * (l.g || 1)); } r.copy(ot); } };
})(window.KD);
