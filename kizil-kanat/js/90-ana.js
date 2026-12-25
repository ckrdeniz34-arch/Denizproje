/* Ana döngü: 60 Hz sabit benzetim, ekran hızında çizim. Sistemler sırayla çağrılır.
   KK.Ana.sistem({ ad, sira, adim(dt, dunyaDt), ciz(a, dt) }): adim 60 Hz'de; ciz her karede, a = son iki adım arasındaki yer (0-1) */
(function (KK) {
  'use strict';
  const M = KK.M, A = KK.Ana = { dur: false, elle: false, yavas: 1, yavasH: 1, yavasSure: 0, kareNo: 0, ms: 0 }, ADIM = 1 / 60, S = []; let son = 0, bir = 0, basladi = false;
  A.sistem = o => { S.push(o); S.sort((a, b) => (a.sira || 0) - (b.sira || 0)); return o; };
  A.yavaslat = (k, sn) => { A.yavas = k; A.yavasSure = sn; }; // dünyayı ağır çekime al: k hız, sn gerçek süre
  A.adim = dt => { if (A.yavasSure > 0) { A.yavasSure -= dt; if (A.yavasSure <= 0) A.yavas = 1; } A.yavasH = M.damp(A.yavasH, A.yavas, 9, dt); const w = dt * A.yavasH, z = KK.U.uZaman.value; z.x += w; z.y += dt; z.w = w; for (let i = 0; i < S.length; i++) if (S[i].adim) S[i].adim(dt, w); };
  A.ciz = (a, dt) => { A.kareNo++; KK.U.uZaman.value.z = A.kareNo & 1023; for (let i = 0; i < S.length; i++) if (S[i].ciz) S[i].ciz(a, dt); KK.Isik.topla(); KK.C.ciz(dt); };
  A.kare = t => { requestAnimationFrame(A.kare); if (KK.Kalite && KK.Kalite.kareAtla && KK.Kalite.kareAtla(t)) return; let dt = (t - son) / 1000; son = t; if (document.hidden || !(dt < .25) || A.elle) { bir = 0; return; } const n = Math.max(1, Math.round(dt * 60)); if (Math.abs(dt - n / 60) < .0028) dt = n / 60; const t0 = performance.now(); try { if (A.dur) { A.ciz(1, 0); } else { bir = Math.min(bir + dt, .067); while (bir >= ADIM - 1e-5) { A.adim(ADIM); bir -= ADIM; } A.ciz(M.clamp(bir / ADIM, 0, 1), dt); } } catch (e) { KK.HATA('kare', e); } const ms = performance.now() - t0; A.ms += (ms - A.ms) * .05; if (KK.Kalite && KK.Kalite.kare) KK.Kalite.kare(dt, ms); };
  A.basla = () => { if (basladi) return; basladi = true; son = performance.now(); requestAnimationFrame(A.kare); };
})(window.KK);
