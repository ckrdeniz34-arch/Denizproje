/* Drakula (yaşlı ve delikanlı hali), takma dişler, tabut, dolmuş */
(function (DD) {
  'use strict';
  const { C, def, blob, curve, el, rr, poly, fill, line, shaded, clipTo } = DD.Art;

  /* ============ YAŞLI DRAKULA (sağa bakar) ============ */
  function face(q) { blob(q, [[-6.5, -7], [-6.2, -14.5], [-0.5, -19], [6.5, -18], [10.2, -13], [10, -8], [10.4, -3.6], [8.2, 1], [2, 1.6], [-3.6, -1.4]]); }
  function head(g, teeth) {
    // arka saç tutamları
    shaded(g, q => blob(q, [[-3, -14.5], [-8, -14.2], [-11.2, -10.6], [-8.8, -9.2], [-11.8, -5.6], [-8, -4.8], [-8.6, -1], [-3, -2.4]]), '#fbf7ff', '#b9b0d8', 1, -1.4);
    // sivri kulak
    shaded(g, q => blob(q, [[-2.2, -5.5], [-4.6, -9], [-8.6, -15.6, 1], [-1.4, -12.6], [0.6, -8.6]]), C.pale, C.paleD, 1.4, -0.4);
    shaded(g, face, C.pale, C.paleD, 2, -2);
    clipTo(g, face, () => { el(g, 6.5, -14.5, 5, 3.4, -0.2); fill(g, C.paleL); });
    // kulak içi önden
    blob(g, [[-2.8, -7], [-6.6, -12.8, 1], [-1.8, -10.8]]); fill(g, C.paleD);
    // göz torbası, göz, ağır kapak
    curve(g, [[3.2, -7.6], [5.6, -6.4], [8.4, -7.4]]); line(g, C.paleD, 0.9);
    el(g, 6.2, -10, 3.1, 2.7, 0); fill(g, '#fffdf4');
    el(g, 7.3, -9.7, 1.45, 1.6, 0); fill(g, C.blood); el(g, 7.6, -9.7, 0.7, 0.85, 0); fill(g, C.ink); el(g, 7.9, -10.4, 0.42, 0.42); fill(g, '#fff');
    clipTo(g, q => { q.beginPath(); q.rect(2, -13.6, 8.4, 2.9); }, () => { el(g, 6.2, -10, 3.4, 3, 0); fill(g, C.paleD); });
    curve(g, [[2.9, -10.6], [6.2, -11.1], [9.4, -10.5]]); line(g, C.ink, 0.75);
    // gür beyaz kaş
    shaded(g, q => blob(q, [[1.6, -13.4], [5.6, -15.4], [10.6, -14.4], [11.8, -12.6], [7, -12.6], [2.6, -11.8]]), '#fff', '#b9b0d8', 0.4, -0.8);
    // sarkık koca burun
    const nose = q => blob(q, [[8.6, -11.6], [12.6, -12], [16.8, -9.2], [18.3, -5.2], [16.6, -2.8], [13.8, -4.2], [11.4, -4.8], [8.8, -5.6]]);
    shaded(g, nose, C.pale, C.paleD, 0.6, -1.9);
    el(g, 14.2, -8.6, 1.9, 1.1, 0.5); fill(g, C.paleL);
    curve(g, [[11.8, -4.6], [10.4, -5.4], [9.2, -7]]); line(g, C.paleD, 0.8);
    if (teeth) {
      // takma dişli sırıtış
      const m = q => blob(q, [[2.4, -3.8, 1], [7, -2.6], [12.4, -3.6, 1], [11.4, 0.6], [7.2, 2], [3.8, 0.2]]);
      m(g); fill(g, '#5b0d2a');
      clipTo(g, m, () => {
        rr(g, 1.6, -4.6, 12, 2.4, 0.6); fill(g, C.gum);
        for (let i = 0; i < 6; i++) { rr(g, 2.8 + i * 1.65, -2.9, 1.5, 2, 0.4); fill(g, C.tooth); }
        poly(g, [[3.9, -2.9], [6.1, -2.9], [5.1, 1.6]]); fill(g, C.tooth); poly(g, [[8.9, -2.9], [11.1, -2.9], [10, 1.6]]); fill(g, C.tooth);
        rr(g, 2, 1, 10, 2, 0.6); fill(g, C.gum);
      });
      m(g); line(g, C.ink, 0.7);
    } else {
      // dişsiz: içe çökmüş büzük ağız, burna yaklaşan çene
      shaded(g, q => blob(q, [[6.8, -0.2], [10.6, -1.8], [13, 0.2], [11.6, 3], [7.8, 3.2]]), C.pale, C.paleD, 0.8, -1.2);
      curve(g, [[5, -1.9], [7.4, -2.6], [9.6, -1.7], [12.2, -2.5]]); line(g, C.ink, 0.95);
      [[6.3, -3.9, 6.6, -2.8], [8.4, -4.2, 8.5, -3], [6.6, -1, 6.4, 0], [8.8, -0.9, 8.9, 0.1]].forEach(l => { g.beginPath(); g.moveTo(l[0], l[1]); g.lineTo(l[2], l[3]); line(g, C.paleD, 0.75); });
    }
    curve(g, [[0.6, -3.2], [1.8, -1.6], [1.6, 0.2]]); line(g, C.paleD, 0.8);
    // gece takkesinin kafaya oturan kısmı
    const cap = q => blob(q, [[-7.6, -13.4], [-6.6, -19], [-1.4, -23.4], [5.6, -21.8], [9.4, -17.8], [9.6, -15.8], [1, -16.4]]);
    shaded(g, cap, '#d92345', '#93103a', 1.6, -1.8);
    clipTo(g, cap, () => { [[-3, -20], [3.2, -20.6], [7, -18.2]].forEach(p => { el(g, p[0], p[1], 1.15, 1.15); fill(g, '#ffd9c9'); }); });
    shaded(g, q => blob(q, [[-8.8, -14.4], [-7.4, -16.8], [1, -18.6], [9.8, -17.6], [11.2, -15.4], [9.6, -13.9], [1, -15], [-7, -12.4]]), '#fff6ea', '#cdb9dc', 0.6, -1.2);
  }
  def('dr_bas0', [-13, -26, 20, 5], g => head(g, false));
  def('dr_bas1', [-13, -26, 20, 5], g => head(g, true));
  def('dr_kirp', [1, -15, 12, -5], g => { el(g, 6.2, -10, 3.4, 3); fill(g, C.pale); curve(g, [[2.9, -9], [6.2, -8.1], [9.4, -9.1]]); line(g, C.ink, 0.95); }, { line: false });
  def('dr_ponpon', [-4, -4, 4, 4], g => shaded(g, q => blob(q, [[-3.2, 0], [-2.2, -2.6], [0.4, -3.4], [2.9, -2], [3.3, 0.6], [1.8, 2.9], [-0.8, 3.2], [-2.8, 2]]), '#fffaf0', '#cdb9dc', 0.8, -0.9));
  def('dr_takke', [-6, 0, 6, 16], g => { const p = q => { q.beginPath(); q.rect(-6, 0, 12, 16); }; p(g); fill(g, '#d92345'); g.fillStyle = '#93103a'; g.fillRect(-6, 0, 3.4, 16); [[1.4, 3], [2.6, 8.4], [0.8, 13]].forEach(q => { el(g, q[0], q[1], 1.1); fill(g, '#ffd9c9'); }); }, { line: false });

  // çizgili pijama gövde: menteşe kalçada
  const torso = q => blob(q, [[-6.8, 1.6], [-8, -5], [-6, -12.6], [-1, -16], [5, -14.6], [8, -8.6], [8.4, -2.6], [6.6, 2]]);
  def('dr_govde', [-10, -18, 10, 4], g => {
    shaded(g, torso, C.pjS, '#c3b8d2', 2, -1.6);
    clipTo(g, torso, () => {
      for (let i = -3; i < 5; i++) { curve(g, [[i * 3.4 - 1.6, 4], [i * 3.7 - 0.6, -6], [i * 3 + 0.6, -18]]); line(g, i % 1 === 0 ? C.pj : C.pjD, 1.7); }
      g.globalAlpha = 0.35; blob(g, [[-10, 4], [-10, -18], [-5.4, -14], [-6, -5], [-4.4, 4]]); fill(g, C.pjD); g.globalAlpha = 1;
    });
    [[5.2, -10.4], [6.3, -6], [6, -1.6]].forEach(p => { el(g, p[0], p[1], 0.85); fill(g, C.ink); });
  });
  // dik pelerin yakası (başın arkasında)
  def('dr_yaka', [-16, -18, 15, 6], g => {
    shaded(g, q => blob(q, [[-7, 2.6], [-12.4, -13.4, 1], [-3, -7.6], [6, -8.2], [12, -12.8, 1], [8.6, 1.4], [0, 3.4]]), C.capeIn, C.capeInD, 1.8, -1.6);
    blob(g, [[-7, 2.6], [-12.4, -13.4, 1], [-8.6, -10.4], [-5.4, -2], [-3, 3]]); fill(g, C.cape);
  });
  def('dr_kol', [-3, -3, 4, 13], g => {
    const p = q => blob(q, [[-2.4, -1.4], [0, -2.6], [2.4, -1.2], [2.9, 4], [2.7, 8.6], [-1.6, 8.8], [-2.4, 4]]);
    shaded(g, p, C.pjS, '#c3b8d2', 0.8, -0.8); clipTo(g, p, () => { [1.2, 4.4, 7.6].forEach(y => { g.beginPath(); g.moveTo(-4, y); g.lineTo(5, y - 0.7); line(g, C.pj, 1.5); }); });
    shaded(g, q => blob(q, [[-1.3, 8.2], [2.4, 8], [3, 10.2], [1.6, 12], [-0.6, 11.8], [-1.6, 10.2]]), C.pale, C.paleD, 0.6, -0.7);
  });
  def('dr_bacak', [-4, -2, 7, 13], g => {
    const p = q => blob(q, [[-2.8, -1.4], [2.6, -1.4], [2.8, 4], [2.2, 9.4], [-2.2, 9.4], [-2.8, 4]]);
    shaded(g, p, C.pjS, '#c3b8d2', 0.9, -0.6); clipTo(g, p, () => { [-1.6, 1.6].forEach(x => { g.beginPath(); g.moveTo(x, -2); g.lineTo(x, 10); line(g, C.pj, 1.3); }); });
    // ekose terlik
    shaded(g, q => blob(q, [[-3, 8.4], [1.4, 7.8], [5.6, 9.2], [6.4, 11.6], [3, 12.2], [-2.8, 12.2], [-3.6, 10.4]]), '#c65f33', '#8a3422', 0.6, -1);
    el(g, 3.9, 9, 1.35, 1.1); fill(g, '#ffd447');
  });
  // baston: menteşe tutma yerinde
  def('dr_baston', [-4, -8, 9, 24], g => {
    g.beginPath(); g.moveTo(0, 20.4); g.lineTo(0, -1); g.bezierCurveTo(0, -5.4, 6.2, -4.6, 3.6, -0.6); line(g, C.woodD, 3); g.beginPath(); g.moveTo(-0.3, 19); g.lineTo(-0.3, -1); g.bezierCurveTo(-0.2, -4.6, 5, -4.2, 3.3, -1); line(g, C.wood, 1.6);
    rr(g, -1.5, 18.6, 3, 2.8, 0.8); fill(g, C.ink);
  });
  // pelerin şeridi: u = en, v = boy. Dış yüz mor, ortadan içi kırmızı görünür
  def('dr_pelerin', [-12, 0, 12, 32], g => {
    g.beginPath(); g.moveTo(-12, 0); g.lineTo(12, 0); g.lineTo(12, 28);
    for (let i = 0; i < 4; i++) { const x = 12 - i * 6; g.quadraticCurveTo(x - 3, 22, x - 6, 30.5 - (i === 3 ? 2.5 : 0)); }
    g.closePath(); fill(g, C.cape);
    g.save(); g.clip(); g.fillStyle = C.capeD; g.fillRect(-12, 0, 5.4, 32); g.globalAlpha = 0.6; curve(g, [[1, 0], [2.6, 14], [1.4, 32]]); line(g, C.capeD, 1.6); curve(g, [[7, 0], [8.6, 14], [7.8, 32]]); line(g, '#9a63cc', 1.5); g.restore();
  }, { line: false });
  // dış çizgi için aynı etek kesiminin beyaz, biraz taşkın hali
  def('dr_pelerin_o', [-12, 0, 12, 32], g => {
    g.beginPath(); g.moveTo(-12, 0); g.lineTo(12, 0); g.lineTo(12, 29.4); for (let i = 0; i < 4; i++) { const x = 12 - i * 6; g.quadraticCurveTo(x - 3, 25, x - 6, 32 - (i === 3 ? 2.6 : 0)); } g.closePath(); fill(g, '#fff');
  }, { line: false });
  def('dr_pelerin_ic', [-12, 0, 12, 32], g => {
    g.beginPath(); g.moveTo(-12, 0); g.lineTo(12, 0); g.lineTo(12, 28); for (let i = 0; i < 4; i++) { const x = 12 - i * 6; g.quadraticCurveTo(x - 3, 22, x - 6, 30.5 - (i === 3 ? 2.5 : 0)); } g.closePath(); fill(g, C.capeIn);
    g.save(); g.clip(); g.fillStyle = C.capeInD; g.fillRect(-12, 0, 6, 32); g.restore();
  }, { line: false });

  /* ============ DELİKANLI (gençlik modu) ============ */
  def('dl_bas', [-13, -29, 18, 6], g => {
    const f = q => blob(q, [[-6, -7], [-6, -14], [0, -18], [7, -17], [9.6, -12], [9.4, -7], [9, -1.6], [5.6, 2.2], [0.4, 1.4], [-4, -2.4]]);
    shaded(g, q => blob(q, [[-2.4, -5], [-4.6, -8.6], [-8.4, -15, 1], [-1.4, -12]]), C.pale, C.paleD, 1.2, -0.4);
    shaded(g, f, C.pale, C.paleD, 2, -1.8);
    // favori + kabarık briyantinli saç
    const hair = q => blob(q, [[-3, -4.6, 1], [-7.2, -8], [-8.8, -15], [-5.6, -21], [1, -24.4], [8.6, -25.6], [13.8, -21.6], [12, -17.4], [6.4, -16.4], [1.4, -15.4], [-1.6, -11.4], [-1.4, -6]]);
    shaded(g, hair, '#2c1a55', '#160a2e', 1.8, -2); curve(g, [[-4, -18], [2, -21.6], [9.6, -22.6]]); line(g, '#7d5fd0', 1.3);
    // güneş gözlüğü
    shaded(g, q => blob(q, [[1.6, -12.6, 1], [11.4, -12.4, 1], [10.6, -8], [7.2, -7], [3.4, -7.8]]), '#1c0f33', '#0d0620', 0.6, -0.8); poly(g, [[4, -12], [6, -12], [4.4, -8.6], [3.4, -9.4]]); fill(g, '#8f7bff');
    g.beginPath(); g.moveTo(1.8, -11.8); g.lineTo(-4, -11); line(g, '#1c0f33', 1.1);
    shaded(g, q => blob(q, [[8.4, -10], [11.6, -8], [12.8, -5.4], [9.2, -4.8]]), C.pale, C.paleD, 0.4, -1);
    // çapkın sırıtış, gerçek dişler
    const m = q => blob(q, [[3, -3.4, 1], [7, -2.6], [10.6, -4, 1], [9.4, -0.4], [6, 0.6]]); m(g); fill(g, '#5b0d2a');
    clipTo(g, m, () => { g.fillStyle = C.tooth; g.fillRect(2, -4, 10, 2.4); poly(g, [[4, -2], [6, -2], [5, 1.4]]); fill(g, C.tooth); poly(g, [[7.8, -2.2], [9.8, -2.4], [8.9, 1]]); fill(g, C.tooth); }); m(g); line(g, C.ink, 0.7);
    curve(g, [[1.6, -14.4], [5, -15.4], [9.6, -14.4]]); line(g, '#160a2e', 1.4);
  });
  def('dl_govde', [-10, -19, 10, 4], g => {
    const p = q => blob(q, [[-5, 1.6], [-6.4, -6], [-8.4, -13], [-3, -17], [4, -16.6], [8.8, -12.6], [6.6, -5], [5.6, 1.8]]);
    shaded(g, p, '#fff6ea', '#cbb9dd', 2, -1.4);
    poly(g, [[0.4, -16.8], [6.6, -15.4], [4, -6]]); fill(g, C.pale); [[2.6, -13], [4, -12], [3, -10.6], [4.4, -9.8]].forEach(q => { g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(q[0] + 0.9, q[1] + 1); line(g, C.ink, 0.5); });
    curve(g, [[0, -16.6], [2.4, -11], [5.8, -15.6]]); line(g, C.gold, 0.9); el(g, 3, -10.4, 1.9); fill(g, C.goldD); el(g, 3.2, -10.7, 1.4); fill(g, C.gold);
  });
  def('dl_kol', [-3, -3, 4, 13], g => { shaded(g, q => blob(q, [[-2.4, -1.4], [0, -2.6], [2.6, -1.2], [2.6, 4], [2.4, 9], [-1.4, 9], [-2.2, 4]]), '#fff6ea', '#cbb9dd', 0.8, -0.8); shaded(g, q => blob(q, [[-1.2, 8.6], [2.2, 8.4], [2.8, 10.6], [1.4, 12.2], [-0.8, 11.8]]), C.pale, C.paleD, 0.6, -0.7); });
  def('dl_bacak', [-4, -2, 7, 13], g => { shaded(g, q => blob(q, [[-2.4, -1.4], [2.4, -1.4], [2.2, 4], [3.4, 10], [-2.8, 10], [-2, 4]]), '#fff6ea', '#cbb9dd', 0.9, -0.6); shaded(g, q => blob(q, [[-2.8, 9.4], [2, 9], [6, 11], [6, 12.4], [-3, 12.4]]), '#2c1a55', '#160a2e', 0.5, -0.7); });

  /* ============ TAKMA DİŞLER ============
     Üst ve alt parça ayrı; çene açılıp kapanır. Menteşe arkada (-6,0). Sağa doğru ısırır. */
  function plate(g, top, gum, gumD, tooth, toothD) {
    const k = top ? 1 : -1;
    g.save(); g.scale(1, k);
    const base = q => blob(q, [[-7.4, -1], [-7.6, -5.4], [-3.4, -8], [3, -7.8], [7.4, -5.4], [8, -1.6], [7.4, -0.6], [-6.6, 0]]);
    if (top) shaded(g, base, gum, gumD, 1, -1.4); else shaded(g, base, gum, gumD, 1, 1.4);
    if (top) { el(g, 2.4, -6, 2.8, 0.9, 0.12); fill(g, 'rgba(255,255,255,.55)'); }
    for (let i = 0; i < 6; i++) { const x = -5.6 + i * 2.2; rr(g, x, -1.8, 2.05, 3.3, 0.7); fill(g, i < 2 ? toothD : tooth); }
    // köpek dişleri
    const L = top ? 6 : 3.6;
    [[0.6, 2.9], [5.2, 2.6]].forEach(f => { const p = q => { q.beginPath(); q.moveTo(f[0], -1.6); q.lineTo(f[0] + f[1], -1.6); q.quadraticCurveTo(f[0] + f[1] * 0.9, L * 0.55, f[0] + f[1] * 0.5, L); q.quadraticCurveTo(f[0] + f[1] * 0.1, L * 0.5, f[0], -1.6); q.closePath(); }; shaded(g, p, tooth, toothD, 0.7, 0); });
    g.restore();
  }
  const TEETH = {
    dis: [C.gum, C.gumD, C.tooth, C.toothD],
    disk: ['#ff9a3c', '#e0481e', '#fff3b0', '#ffd447'],   // kızgın
    disa: ['#f4a8b8', '#c9708c', '#ffd447', '#d98a1f'],    // altın
    disc: ['#8c98b8', '#59658c', '#e6ecf7', '#a9b4cf'],    // çelik
    dism: ['#b98cf0', '#7d4bb0', '#efe6ff', '#c3aee6'],    // hayalet
    disy: ['#7ec26a', '#3f7f45', '#fbffd9', '#c9d79a'],    // timsah
  };
  Object.keys(TEETH).forEach(k => {
    def(k + '_u', [-9, -10, 10, 8], g => plate(g, true, ...TEETH[k]));
    def(k + '_a', [-9, -8, 10, 10], g => plate(g, false, ...TEETH[k]));
  });

  /* ============ TABUT ============ menteşe altta ortada, dik durur */
  const cof = q => poly(q, [[-8, 0], [-12, -30], [-7, -42], [7, -42], [12, -30], [8, 0]]);
  def('tabut', [-15, -46, 15, 2], g => {
    shaded(g, cof, '#7a3f28', '#4e2320', 2.4, -1.5);
    clipTo(g, cof, () => { [-5, 0, 5].forEach(x => { g.beginPath(); g.moveTo(x, 0); g.lineTo(x * 1.2, -42); line(g, '#4e2320', 0.8); }); });
    g.save(); g.translate(0, -21); g.scale(0.82, 0.84); g.translate(0, 21); cof(g); line(g, C.gold, 1.3); g.restore();
    // kabartma: altın takma diş
    shaded(g, q => blob(q, [[-5.4, -29], [-4, -32.4], [0, -31.4], [4, -32.4], [5.4, -29], [4.6, -26], [3.6, -20.6, 1], [1.6, -25.4], [-1.6, -25.4], [-3.6, -20.6, 1], [-4.6, -26]]), C.gold, C.goldD, 0.9, -0.9);
    [[-8, -30], [8, -30], [-5.4, -3], [5.4, -3]].forEach(p => { el(g, p[0], p[1], 1); fill(g, C.gold); });
  });
  def('tabut_ic', [-15, -46, 15, 2], g => {
    shaded(g, cof, '#4e2320', '#2d1220', 1, -1); g.save(); g.translate(0, -21); g.scale(0.84, 0.88); g.translate(0, 21); shaded(g, cof, C.blood, C.bloodD, 2, -1);
    clipTo(g, cof, () => { for (let y = -38; y < 0; y += 7) for (let x = -9; x < 12; x += 6) { el(g, x + (y / 7 % 2 ? 3 : 0), y, 0.8); fill(g, C.bloodD); } }); g.restore();
    shaded(g, q => rr(q, -6, -39, 12, 7, 3), '#fff6ea', '#cbb9dd', 0.8, -1);
  });
  def('tabut_kapak', [-15, -46, 15, 2], g => { DD.Art.defs.find(d => d.name === 'tabut').draw(g); });
  def('jet', [-8, 0, 8, 26], g => { blob(g, [[-6, 0, 1], [6, 0, 1], [5, 10], [0, 25, 1], [-5, 10]]); fill(g, '#ff7a1f'); blob(g, [[-3.4, 0, 1], [3.4, 0, 1], [2.6, 7], [0, 16, 1], [-2.6, 7]]); fill(g, '#ffe98a'); }, { line: false });

  /* ============ UÇAN DOLMUŞ ============ menteşe ortada, sağa gider */
  def('dolmus', [-27, -15, 27, 15], g => {
    const b = q => blob(q, [[-23, 8, 1], [-24, -6], [-21, -11.6], [8, -12], [15, -9], [21, -2], [24, 2], [24, 8, 1]]);
    shaded(g, b, '#ffce3a', '#dd8d1c', 1.6, -2.2);
    clipTo(g, b, () => { g.fillStyle = '#2f8fd0'; g.fillRect(-30, 1, 60, 3); g.fillStyle = '#fffaf0'; g.fillRect(-30, 4, 60, 1.2); });
    [[-20, -8.4, 7, 7], [-11.6, -8.4, 7, 7], [-3.2, -8.4, 7, 7]].forEach(w => { rr(g, w[0], w[1], w[2], w[3], 1.6); fill(g, '#fff3c4'); el(g, w[0] + 3.5, w[1] + 5, 2.4, 3); fill(g, '#7a4a78'); });
    blob(g, [[6.4, -8.6, 1], [12, -8], [18, -1.4, 1], [6.4, -1.4, 1]]); fill(g, '#cfeef5'); el(g, 9.8, -3.4, 2, 2.6); fill(g, '#7a4a78');
    rr(g, -9, -14.6, 14, 4, 1.4); fill(g, '#fffaf0'); g.fillStyle = C.blood; g.font = 'bold 3.1px sans-serif'; g.textAlign = 'center'; g.fillText('DOLMUŞ', -2, -11.7);
    el(g, 22.6, 4.8, 1.6, 2); fill(g, '#fff'); [[-14, 8], [12, 8]].forEach(p => { el(g, p[0], p[1], 4.6); fill(g, C.ink); el(g, p[0], p[1], 2.1); fill(g, '#cbd3e4'); });
    rr(g, -25.6, 5, 3, 3, 0.8); fill(g, C.red);
  });
})(window.DD = window.DD || {});
