/* Ana döngü: 60 Hz sabit benzetim, ekran hızında çizim. Duraklatma, yavaşlatma ve oyun durumları burada. */
(function (KD) {
  'use strict';
  const M = KD.M, A = KD.Ana = { kip: 'bos', yavas: 1, yavasSure: 0, yavasH: 1, cizK: 1, elle: false }, ADIM = 1 / 60; let son = 0, bir = 0, sayac = 0;
  KD.HATA = m => { if (KD.GELISTIR) console.error(m); };
  A.sistemler = []; // { adim(dt, dünya dt), ciz(a, dt) } sırayla çağrılır
  // dünyayı yavaşlat: k hız, sn süre; kahraman tam hızda kalır
  A.yavaslat = (k, sn) => { A.yavas = k; A.yavasSure = sn; };
  A.adim = dt => { KD.Girdi.adim(dt); if (A.yavasSure > 0) { A.yavasSure -= dt; if (A.yavasSure <= 0) A.yavas = 1; } A.yavasH = M.damp(A.yavasH, A.yavas, 16, dt); const w = dt * A.yavasH; KD.U.uZaman.value += w; for (const s of A.sistemler) if (s.adim) s.adim(dt, w); };
  A.ciz = (a, dt) => { for (const s of A.sistemler) if (s.ciz) s.ciz(a, dt); const c = KD.C.kam; KD.U.uGoz.value.copy(c.position); KD.Arazi.guncelle(c); KD.Ot.guncelle(c); KD.Yapi.guncelle(c); KD.C.dGolgeYenile(c.position.x, c.position.z); KD.Kal.guncelle(c); if (!KD.Kalite.bos || A.dur) KD.C.ciz(); };
  A.kare = t => { requestAnimationFrame(A.kare); KD.Kalite.tazele(t); if (t - son < KD.Kalite.esik) return; // 120 Hz ekranda iki karede bir çiz: telefon ısınmasın
    let dt = (t - son) / 1000; son = t; if (document.hidden || !(dt < 0.25) || A.dur || A.elle) { bir = 0; return; } const n = Math.max(1, Math.round(dt * 60)); if (Math.abs(dt - n / 60) < 0.0028) dt = n / 60; bir = Math.min(bir + dt, 0.067); const t0 = performance.now(); while (bir >= ADIM - 1e-5) { A.adim(ADIM); bir -= ADIM; } A.ciz(M.clamp(bir / ADIM, 0, 1), dt); const ms = performance.now() - t0; A.ms = (A.ms || ms) + (ms - (A.ms || ms)) * .05; A.enMs = Math.max((A.enMs || 0) * .995, ms); };
  A.basla = () => { son = performance.now(); requestAnimationFrame(A.kare); };
})(window.KD);
