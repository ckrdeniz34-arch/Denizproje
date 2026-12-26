/* Ana döngü: 60 Hz sabit benzetim, ekran hızında çizim. Sistemler sırayla çağrılır.
   KK.Ana.sistem({ ad, sira, adim(dt, dunyaDt), ciz(a, dt) }): adim 60 Hz'de; ciz her karede, a = son iki adım arasındaki yer (0-1).
   KK.Ana.dur = true: oyun durur; görüntü birkaç kare daha durulup kalır, ekran kartı dinlenir (duruşta değişen bir şey varsa KK.Ana.uyan() bir süre daha çizdirir). KK.Ana.elle: deneme sayfası kendi yürütür */
(function (KK) {
  'use strict';
  const M = KK.M, A = KK.Ana = { dur: false, elle: false, yavas: 1, yavasH: 1, yavasSure: 0, kareNo: 0, ms: 0, enMs: 0 }, ADIM = 1 / 60, S = []; let hata = null, son = 0, bir = 0, basladi = false, durK = 0, tam = 0, one = 0;
  A.sistem = o => { S.push(o); S.sort((a, b) => (a.sira || 0) - (b.sira || 0)); return o; };
  A.yavaslat = (k, sn) => { A.yavas = k; A.yavasSure = sn; }; // dünyayı ağır çekime al: k hız, sn gerçek süre
  A.uyan = () => { durK = 0; }; document.addEventListener('visibilitychange', A.uyan); // geri dönünce tuval boş olabilir: duruştayken de bir kez çizilsin
  // bir sistemin hatası ötekileri ve resmi durdurmasın: kare tamamlanır, hata kare başına bir kez KK.HATA('kare') ile bildirilir (oyun, uzun süre üst üste gelirse 'yeniden aç' der). Deneme sayfasında olduğu gibi fırlatılır
  const yakala = A.yakala = e => { if (A.elle) throw e; if (!hata) hata = e; };
  A.adim = dt => { if (KK.Isik) KK.Isik.n = 0; /* yakındaki alevlerin listesi her adımda baştan yazılır: bir karede iki adım olunca iki kat parlamaz, adımsız karede (120 Hz) sönmez */ if (A.yavasSure > 0) { A.yavasSure -= dt; if (A.yavasSure <= 0) A.yavas = 1; } A.yavasH = M.damp(A.yavasH, A.yavas, 9, dt); const w = dt * A.yavasH, z = KK.U.uZaman.value; z.x += w; z.y += dt; z.w = w; for (let i = 0; i < S.length; i++) if (S[i].adim) try { S[i].adim(dt, w); } catch (e) { yakala(e); } };
  A.ciz = (a, dt) => { A.kareNo++; KK.U.uZaman.value.z = A.kareNo & 1023; for (let i = 0; i < S.length; i++) if (S[i].ciz) try { S[i].ciz(a, dt); } catch (e) { yakala(e); } KK.Isik.topla(); if (!KK.Kalite.bos) KK.C.ciz(dt); };
  A.kare = t => {
    requestAnimationFrame(A.kare); const Q = KK.Kalite; if (Q.kareAtla && Q.kareAtla(t)) return; let dt = (t - son) / 1000; son = t;
    // gizliyken, uzun bir aradan sonra (sekme değişimi, ekran kilidi) ve elle yürütülürken benzetim birikmez
    if (document.hidden || !(dt < .25) || A.elle) { bir = 0; return; }
    const n = Math.max(1, Math.round(dt * 60)); if (Math.abs(dt - n / 60) < .0028) dt = n / 60; const t0 = performance.now(); // saat titremesi: her kareye tam bir adım düşsün
    try { if (A.dur) { bir = 0; if (durK++ < 40) A.ciz(1, 0); } else { durK = 0; bir = Math.min(bir + dt, .067); while (bir >= ADIM - 1e-5) { A.adim(ADIM); bir -= ADIM; } const r = M.clamp(bir / ADIM, 0, 1);
      // ekran adımla aynı tempoda gidiyorsa (60 ya da 30 Hz) son adımın kendisi çizilir: ara değer hep bir önceki adımı gösterir, dokunuşa 16 ms gecikme eklerdi. Geçiş yumuşaktır, tempo bozulunca ara değere döner
      tam = r < .002 ? Math.min(tam + 1, 99) : 0; one = tam > 30 ? Math.min(1, one + .05) : Math.max(0, one - .25); A.ciz(r + (1 - r) * one, dt); } } catch (e) { if (!hata) hata = e; } if (hata) { const e = hata; hata = null; KK.HATA('kare', e); }
    const ms = performance.now() - t0; A.ms += (ms - A.ms) * .05; A.enMs = Math.max(A.enMs * .995, ms); if (!A.dur && Q.kare) Q.kare(dt, ms); };
  A.basla = () => { if (basladi) return; basladi = true; son = performance.now(); requestAnimationFrame(A.kare); };
})(window.KK);
