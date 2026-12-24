/* Vadinin küçük hayat belirtileri: köyün bacaları tüter, bölge aldıkça karanlık pencereler yanar, dalganın çıkacağı kemer önceden parlar. */
(function (KD) {
  'use strict';
  let t = 0, i = 0, duman = null; const yer = id => { const b = KD.Bolge.id && KD.Bolge.id[id]; return b && b.yer || {}; };
  const pencere = () => { const y = yer('sislikoy'); if (y.pencereYak && y.pencere) y.pencereYak(Math.round(y.pencere.length * KD.Savas.sayi() / 9)); };
  for (const e of ['oyunBasladi', 'bolgeAlindi', 'bolgeDustu', 'zafer']) KD.on(e, pencere);
  KD.on('dalgaGeliyor', d => { const k = d.b.yer && d.b.yer.kemer; if (k) for (const q of k) for (const p of d.yer) if (Math.hypot(q.x - p[0], q.z - p[1]) < 5) { q.yak(true); q.sn = 3; } });
  // her 0,35 saniyede bir bacadan bir tutam duman; uzaktakiler ve düşük kalitede yarısı atlanır
  const adim = dt => {
    const E = KD.Efekt, B = yer('sislikoy').baca; if (!E || !E.tip || !B || !B.length || (t += dt) < .35 * (KD.Kalite.duz ? 1 : 2)) return; t = 0; const g = KD.C.kam.position; if (Math.hypot(g.x + 330, g.z) > 130) return;
    duman = duman || E.tip({ huc: 0, g: -.05, k: .25, kv: .5, om: [4.2, 6.0], b0: [.35, .5], b1: [1.7, 2.6], don: [-.3, .3], ort: 1, bel: .22, r: [['#aeb2c8', '#5c6080']], a0: .17, a1: 0 }); const b = B[i = (i + 1) % B.length]; E.P(duman, b[0], b[1] + .2, b[2], .25 + Math.random() * .3, .75 + Math.random() * .25, .1 + Math.random() * .2, 0, 1); };
  KD.Canli = { adim };
})(window.KD);
