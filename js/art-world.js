/* Dünya: güneş, ay, bulut, binalar, bitkiler, gezegen toprağı ve yıldız dokusu.
   Binaların menteşesi tabanda ortada (0,0). "ad!" uzantılı parçalar gece yanan ışıklardır. */
(function (DD) {
  'use strict';
  const { C, def, blob, curve, el, rr, poly, fill, line, shaded, clipTo } = DD.Art;
  const { TAU, RNG } = DD.U;

  /* ============ GÜNEŞ: fazla neşeli. Tek derdi "günaydın" demek ============ */
  def('gunes', [-46, -46, 46, 46], g => {
    g.beginPath(); for (let i = 0; i < 32; i++) { const a = i / 32 * TAU, r = i % 2 ? 33.5 : 43.5; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); fill(g, '#ff9a2e');
    shaded(g, q => el(q, 0, 0, 32), '#ffd447', '#ffb02e', -3, -3); el(g, -11, -15, 8, 4, -0.6); fill(g, 'rgba(255,255,255,.55)');
    [[-17, 7], [17, 7]].forEach(p => { el(g, p[0], p[1], 5.4, 3.6); fill(g, 'rgba(255,110,60,.6)'); });
  }, { line: false });
  def('gunes_goz', [-8, -9, 8, 9], g => { el(g, 0, 0, 6.4, 7.6); fill(g, '#fff'); line(g, '#7a2b14', 1.1); }, { line: false });
  def('gunes_bebek', [-4, -4, 4, 4], g => { el(g, 0, 0, 3.1, 3.5); fill(g, '#3a1408'); el(g, 1, -1.2, 1); fill(g, '#fff'); }, { line: false });
  def('gunes_agiz', [-15, -5, 15, 14], g => { const m = q => blob(q, [[-12, -2, 1], [0, 0.6], [12, -2, 1], [8.6, 8], [0, 11.4], [-8.6, 8]]); m(g); fill(g, '#7a1c1c'); clipTo(g, m, () => { g.fillStyle = '#fff'; g.fillRect(-14, -4, 28, 6.4); el(g, 0, 11, 6.6, 4.4); fill(g, '#ff7d6b'); }); m(g); line(g, '#7a2b14', 1.2); }, { line: false });
  def('gunes_uyku', [-17, -10, 17, 14], g => { [[-9.6, 0], [9.6, 0]].forEach(p => { curve(g, [[p[0] - 5, p[1] - 1], [p[0], p[1] + 2.6], [p[0] + 5, p[1] - 1]]); line(g, '#7a2b14', 1.5); }); el(g, 0, 9.4, 2.4, 3); fill(g, '#7a1c1c'); }, { line: false });

  def('balcik', [-30, -30, 30, 34], g => { shaded(g, q => blob(q, [[-27, -14], [-10, -26], [12, -25], [27, -10], [25, 4], [18, 8], [17, 24], [10, 26], [7, 11], [-3, 12], [-6, 28], [-13, 26], [-13, 10], [-26, 4]]), '#8a5a3c', '#5e3a30', 3, -3); el(g, -9, -15, 5, 2.4, -0.4); fill(g, 'rgba(255,240,220,.28)'); }, { line: false });

  /* ============ AY: gece takkesiyle horlar ============ */
  def('ay', [-32, -40, 34, 32], g => {
    shaded(g, q => el(q, 0, 0, 26), '#fff3d4', '#d8c8e8', 4, -4); [[-12, 10, 4], [-15, -4, 2.6], [6, 17, 3], [13, 6, 2]].forEach(p => { el(g, p[0], p[1], p[2]); fill(g, '#dccbe6'); });
    curve(g, [[-9, 0], [-5, 2.6], [-1, 0]]); line(g, '#5b4480', 1.6); curve(g, [[7, 0], [11, 2.6], [15, 0]]); line(g, '#5b4480', 1.6); el(g, 4, 9.4, 2.6, 3); fill(g, '#5b4480'); [[-7, 7], [14, 7]].forEach(p => { el(g, p[0], p[1], 3, 1.9); fill(g, 'rgba(244,140,170,.6)'); });
    shaded(g, q => blob(q, [[-24, -12], [-14, -28], [2, -35], [18, -33], [29, -22], [31, -14], [24, -20], [22, -14], [0, -18]]), '#5f7fe0', '#3a4fa8', 3, -3); shaded(g, q => blob(q, [[-26, -10], [-23, -15], [0, -22], [22, -17], [25, -12], [22, -10], [0, -14.6], [-22, -6.6]]), '#fff', '#c9bcdc', 0.8, -1.6); el(g, 31, -11.4, 3.6); fill(g, '#fff');
  }, { line: false });
  def('bulut', [-34, -16, 34, 14], g => { const p = q => blob(q, [[-30, 8], [-31, 0], [-22, -4], [-15, -12], [-2, -13], [6, -7], [15, -9.4], [24, -4], [31, 3], [29, 9], [0, 11]]); shaded(g, p, '#ffffff', '#e4d6f2', 2, -4); }, { line: false });
  def('zzz', [-5, -6, 5, 5], g => { g.beginPath(); g.moveTo(-2.6, -3.6); g.lineTo(2.8, -3.6); g.lineTo(-2.6, 3); g.lineTo(2.8, 3); line(g, '#fff', 1.7); }, { line: false });

  /* ============ BİNALAR ============ */
  function windows(g, list, lit) { list.forEach(w => { rr(g, w[0], w[1], w[2], w[3], w[4] || 1); fill(g, lit ? '#ffd96a' : '#6b7fb8'); if (!lit) line(g, '#fff6ea', 1.1); g.beginPath(); g.moveTo(w[0] + w[2] / 2, w[1]); g.lineTo(w[0] + w[2] / 2, w[1] + w[3]); g.moveTo(w[0], w[1] + w[3] * 0.45); g.lineTo(w[0] + w[2], w[1] + w[3] * 0.45); line(g, lit ? '#d98a1f' : '#fff6ea', 0.8); }); }
  function house(name, box, draw, win) { def(name, box, g => { draw(g); windows(g, win, false); }); def(name + '!', box, g => windows(g, win, true), { line: false }); }

  // cumbalı eski ev
  house('ev', [-27, -56, 27, 3], g => {
    shaded(g, q => rr(q, -17, -25, 34, 27, 1), '#f4e3c4', '#c9a996', 2.4, -1.4); for (let y = -4; y < 2; y += 3) { g.beginPath(); g.moveTo(-17, y); g.lineTo(17, y); line(g, '#c9a996', 0.7); }
    shaded(g, q => rr(q, -22, -43, 44, 19, 1), '#d9705a', '#9b3f4d', 3, -1.6); [[-18, -25], [18, -25]].forEach(p => { poly(g, [[p[0] - 2, p[1]], [p[0] + 2, p[1]], [p[0] * 0.92, p[1] + 5]]); fill(g, '#74401f'); });
    shaded(g, q => poly(q, [[-26, -42], [-14, -54], [14, -54], [26, -42]]), '#b9483a', '#7b2a35', 2, -1.4); for (let x = -20; x < 24; x += 6) { g.beginPath(); g.moveTo(x, -42.6); g.lineTo(x * 0.62, -53.4); line(g, '#7b2a35', 0.8); }
    shaded(g, q => rr(q, 8, -56, 5.4, 9, 0.6), '#a8937f', '#6f6270', 0.8, -0.6); shaded(g, q => { q.beginPath(); q.moveTo(-5.4, 2); q.lineTo(-5.4, -13); q.arc(0, -13, 5.4, Math.PI, 0); q.lineTo(5.4, 2); q.closePath(); }, '#2f9c95', '#1d6370', 1, -0.8); el(g, 3, -7, 0.9); fill(g, C.gold);
  }, [[-18, -39, 7, 11], [-3.5, -39, 7, 11], [11, -39, 7, 11], [-15, -20, 6, 8], [9, -20, 6, 8]]);
  house('ev2', [-22, -46, 24, 3], g => {
    shaded(g, q => rr(q, -17, -29, 34, 31, 1), '#a9d8c9', '#6da9a8', 2.4, -1.4); shaded(g, q => poly(q, [[-21, -28], [0, -44], [21, -28]]), '#d9705a', '#9b3f4d', 2, -1); for (let x = -14; x < 18; x += 6) { g.beginPath(); g.moveTo(x, -28.6); g.lineTo(x * 0.3, -41); line(g, '#9b3f4d', 0.8); }
    shaded(g, q => rr(q, -5, -15, 10, 17, 1), '#8a5a3c', '#5e3a30', 1, -0.8); el(g, 2.8, -6, 0.9); fill(g, C.gold); el(g, 0, -33.4, 2.6); fill(g, '#fff6ea'); el(g, 0, -33.4, 1.6); fill(g, '#6b7fb8');
    [[-15, -7], [9, -7]].forEach(p => { rr(g, p[0], p[1], 7, 2.6, 0.6); fill(g, '#8a5a3c'); [[1.4, C.red], [3.6, C.gold], [5.6, C.red]].forEach(f => { el(g, p[0] + f[0], p[1] - 0.8, 1.4); fill(g, f[1]); }); });
  }, [[-15, -20, 7, 10], [8, -20, 7, 10]]);
  house('apartman', [-20, -96, 20, 3], g => {
    shaded(g, q => rr(q, -17, -86, 34, 88, 1.4), '#f3b562', '#bf7648', 2.6, -1.4); rr(g, -18.6, -88, 37.2, 4, 1); fill(g, '#fff3d6'); [-66, -46, -26].forEach(y => { rr(g, -18, y, 36, 2.4, 0.6); fill(g, '#fff3d6'); });
    shaded(g, q => rr(q, -6, -14, 12, 16, 1), '#54407e', '#38275c', 1, -0.8); poly(g, [[-15, -20], [15, -20], [17, -14.6], [-17, -14.6]]); fill(g, C.red); for (let x = -14; x < 14; x += 8) { poly(g, [[x + 1, -20], [x + 4.6, -20], [x + 5, -14.6], [x + 1, -14.6]]); fill(g, '#fff'); }
    // çanak anten, su deposu, çamaşır
    g.beginPath(); g.moveTo(-11, -88); g.lineTo(-11, -91); line(g, '#8590ad', 1.2); shaded(g, q => el(q, -10, -92.6, 4.4, 2.6, -0.7), '#e9f3ff', '#a9b4cf', 0.8, -0.8); shaded(g, q => rr(q, 5, -95, 9, 7.4, 2), '#5fa8d8', '#3b6fa8', 1, -1);
    curve(g, [[-16, -50.4], [0, -48.8], [16, -50.4]]); line(g, '#6b4a5c', 0.6); [[-13, '#fff'], [-7.6, C.red], [-1.4, '#8fe3d6'], [5, '#fff'], [10, C.gold]].forEach(k => { rr(g, k[0], -49.8, 4.2, 5.2, 0.5); fill(g, k[1]); });
  }, [[-14, -81, 8, 11], [6, -81, 8, 11], [-14, -62, 8, 10], [6, -62, 8, 10], [-14, -42, 8, 11], [6, -42, 8, 11]]);
  house('blok', [-19, -72, 19, 3], g => {
    shaded(g, q => rr(q, -16, -64, 32, 66, 1), '#8fb6e0', '#5a7cb8', 2.6, -1.4); rr(g, -17.4, -66, 34.8, 3.6, 0.8); fill(g, '#e8f1fb'); shaded(g, q => rr(q, -5, -12, 10, 14, 0.8), '#f6f0de', '#c3b8d2', 0.8, -0.8);
    g.beginPath(); g.moveTo(6, -66); g.lineTo(6, -71); g.moveTo(3, -70); g.lineTo(9, -70); line(g, '#5a4a78', 1);
  }, [[-12.4, -59, 6, 8], [-3, -59, 6, 8], [6.4, -59, 6, 8], [-12.4, -45, 6, 8], [-3, -45, 6, 8], [6.4, -45, 6, 8], [-12.4, -31, 6, 8], [-3, -31, 6, 8], [6.4, -31, 6, 8]]);
  house('kule', [-18, -92, 18, 3], g => {
    shaded(g, q => poly(q, [[-13, 2], [-11, -58], [11, -58], [13, 2]]), '#d9c3a0', '#9d8494', 2.4, -1); [[-8, -10], [3, -16], [-5, -26], [5, -34], [-7, -44], [2, -50]].forEach(p => { rr(g, p[0], p[1], 5, 2.6, 0.5); fill(g, '#c2a68c'); });
    shaded(g, q => rr(q, -15, -66, 30, 9, 1), '#e8d6b4', '#a98f98', 2, -1.2); shaded(g, q => rr(q, -11, -76, 22, 11, 1), '#d9c3a0', '#9d8494', 1.6, -1); shaded(g, q => blob(q, [[-14, -75.6, 1], [-6, -83], [0, -91, 1], [6, -83], [14, -75.6, 1]]), '#4e6f9e', '#33497a', 1.6, -1.4);
    shaded(g, q => { q.beginPath(); q.moveTo(-4, 2); q.lineTo(-4, -8); q.arc(0, -8, 4, Math.PI, 0); q.lineTo(4, 2); q.closePath(); }, '#74401f', '#4a2a24', 0.8, -0.6);
  }, [[-9, -74, 4, 7, 1.6], [-2, -74, 4, 7, 1.6], [5, -74, 4, 7, 1.6], [-2, -40, 4, 7, 1.8]]);
  house('klinik', [-28, -58, 28, 3], g => {
    shaded(g, q => rr(q, -24, -40, 48, 42, 1.4), '#ffffff', '#c4c9e4', 2.6, -1.4); rr(g, -25.4, -42, 50.8, 4, 1); fill(g, '#8fe3d6'); shaded(g, q => rr(q, -6, -16, 12, 18, 1), '#8fe3d6', '#4fa7a8', 1, -0.8); g.beginPath(); g.moveTo(0, -16); g.lineTo(0, 2); line(g, '#4fa7a8', 0.8);
    shaded(g, q => blob(q, [[-7, -52], [-3, -56], [0, -54.6], [3, -56], [7, -52], [6, -46], [4, -41, 1], [1.4, -45], [-1.4, -45], [-4, -41, 1], [-6, -46]]), C.tooth, C.toothD, 1.2, -1.2);
  }, [[-20, -33, 9, 10], [11, -33, 9, 10], [-20, -16, 9, 9], [11, -16, 9, 9]]);
  // değirmen gövdesi + dönen kanat (menteşe merkezde)
  house('degirmen', [-17, -52, 17, 3], g => { shaded(g, q => poly(q, [[-13, 2], [-10.6, -34], [10.6, -34], [13, 2]]), '#fffaf0', '#c4b9da', 2.4, -1); shaded(g, q => blob(q, [[-13, -33, 1], [0, -51, 1], [13, -33, 1]]), '#b9483a', '#7b2a35', 1.6, -1.2); shaded(g, q => { q.beginPath(); q.moveTo(-4, 2); q.lineTo(-4, -8); q.arc(0, -8, 4, Math.PI, 0); q.lineTo(4, 2); q.closePath(); }, '#3b6fc4', '#28458f', 0.8, -0.6); }, [[-2.6, -28, 5.2, 6.4, 1.6]]);
  def('kanat', [-24, -24, 24, 24], g => { for (let i = 0; i < 4; i++) { g.save(); g.rotate(i * Math.PI / 2 + 0.3); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -21); line(g, '#74401f', 1.3); shaded(g, q => poly(q, [[0.4, -5], [6, -6.6], [6, -20], [0.4, -21]]), '#fff3d6', '#d8b98f', 0.6, -0.8); g.beginPath(); g.moveTo(0, -12.6); g.lineTo(6, -13); line(g, '#a8642f', 0.6); g.restore(); } el(g, 0, 0, 2); fill(g, '#74401f'); });
  // dönme dolap
  def('dolap_ayak', [-24, -50, 24, 3], g => { [[-20, 0], [20, 0]].forEach(p => { g.beginPath(); g.moveTo(p[0], 1); g.lineTo(0, -46); line(g, '#7d4bb0', 3); }); el(g, 0, -46, 3.4); fill(g, C.gold); });
  def('dolap', [-42, -42, 42, 42], g => { el(g, 0, 0, 34); line(g, '#ff8fb3', 2.6); el(g, 0, 0, 22); line(g, '#ffd447', 1.2); for (let i = 0; i < 8; i++) { const a = i / 8 * TAU; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * 34, Math.sin(a) * 34); line(g, '#fff6ea', 1.1); } for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; el(g, Math.cos(a) * 34, Math.sin(a) * 34, 1.5); fill(g, i % 2 ? '#fff3b0' : '#8ff0ff'); } });
  def('kabin', [-6, -3, 6, 10], g => { g.beginPath(); g.moveTo(0, -2); g.lineTo(0, 1); line(g, '#5b3a78', 1); shaded(g, q => blob(q, [[-5, 3.4], [5, 3.4], [4, 8.4], [-4, 8.4]]), '#8fe3d6', '#4fa7a8', 0.7, -0.8); shaded(g, q => blob(q, [[-5.4, 3, 1], [0, -1.4], [5.4, 3, 1]]), C.red, '#a82a3c', 0.6, -0.6); });
  def('cadir', [-27, -42, 27, 3], g => { shaded(g, q => poly(q, [[-21, 2], [-19, -20], [19, -20], [21, 2]]), '#fffaf0', '#c9bcdc', 2, -1); [-15, -5, 5, 15].forEach(x => { poly(g, [[x - 2.6, 2], [x * 0.92 - 2.4, -20], [x * 0.92 + 2.4, -20], [x + 2.6, 2]]); fill(g, C.red); }); shaded(g, q => blob(q, [[-25, -17, 1], [-10, -27], [0, -39, 1], [10, -27], [25, -17, 1], [12, -19], [0, -17], [-12, -19]]), C.red, '#a3203e', 2, -1.4); curve(g, [[-13, -18.6], [-7, -27], [-1, -37]]); line(g, '#fffaf0', 2.2); curve(g, [[13, -18.6], [7, -27], [1, -37]]); line(g, '#fffaf0', 2.2); g.beginPath(); g.moveTo(0, -38); g.lineTo(0, -42); line(g, '#5b3a78', 1); });

  /* ============ BİTKİLER VE EŞYALAR ============ */
  def('kavak', [-13, -72, 13, 3], g => { rr(g, -2, -14, 4, 16, 1); fill(g, '#74401f'); shaded(g, q => blob(q, [[0, -70, 1], [6, -58], [9, -40], [9.6, -22], [5, -10], [0, -7.6], [-5, -10], [-9.6, -22], [-9, -40], [-6, -58]]), '#4fa069', '#2c6a5e', 2.6, -2); [[2, -52], [4, -38], [3, -24]].forEach(p => { curve(g, [[p[0] - 3, p[1] + 3], [p[0], p[1]], [p[0] + 3, p[1] + 2]]); line(g, '#7cc47f', 1.1); }); });
  def('agac', [-22, -50, 22, 3], g => { blob(g, [[-2.6, 2, 1], [-1.8, -20], [1.8, -20], [2.6, 2, 1]]); fill(g, '#74401f'); shaded(g, q => blob(q, [[-18, -24], [-17, -35], [-8, -43], [2, -47], [13, -42], [18.6, -32], [16, -21], [6, -16], [-6, -16]]), '#5fae5a', '#357558', 3, -2.4); [[-6, -34], [5, -38], [10, -28], [-1, -25]].forEach(p => { el(g, p[0], p[1], 1.9); fill(g, C.red); }); });
  def('kuru', [-20, -52, 20, 3], g => { const b = (p, w) => { curve(g, p); line(g, '#4a3558', w); }; b([[0, 2], [-1, -14], [1, -28], [-2, -42], [-4, -49]], 4.4); b([[0, -18], [8, -26], [12, -36], [17, -40]], 2.6); b([[9.6, -29], [15, -30]], 1.7); b([[0, -27], [-8, -32], [-13, -41]], 2.3); b([[-8, -32], [-15, -33]], 1.5); b([[-1, -38], [5, -45]], 1.6); });
  def('mezar', [-10, -21, 10, 3], g => { shaded(g, q => { q.beginPath(); q.moveTo(-7, 2); q.lineTo(-7, -12); q.arc(0, -12, 7, Math.PI, 0); q.lineTo(7, 2); q.closePath(); }, '#b9b6cc', '#7f7a9e', 1.6, -1.2); curve(g, [[-3.4, -10], [-1, -7], [1.4, -11], [3.6, -9]]); line(g, '#7f7a9e', 1); });
  def('palmiye', [-26, -62, 28, 3], g => { const t = q => blob(q, [[-3, 2, 1], [-1, -18], [4, -38], [9, -50], [6, -51], [0, -38], [-5, -18], [-7, 2, 1]]); shaded(g, t, '#c98a52', '#8a5a3c', 1.2, 0); for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-6 + i * 1.6, -5 - i * 8); g.lineTo(-1 + i * 1.7, -6 - i * 8); line(g, '#8a5a3c', 0.9); } [[[8, -50], [18, -56], [26, -48], [17, -50]], [[8, -50], [16, -46], [20, -36], [12, -43]], [[8, -50], [-4, -58], [-15, -52], [-4, -52]], [[8, -50], [-2, -48], [-10, -38], [-1, -44]], [[8, -50], [8, -60], [17, -61], [11, -55]]].forEach(l => shaded(g, q => blob(q, l), '#4fb06a', '#2c7a5e', 0.6, -1)); [[6, -48], [9.4, -47.4]].forEach(p => { el(g, p[0], p[1], 2.1); fill(g, '#8a4a2a'); }); });
  def('semsiye', [-25, -40, 25, 3], g => { g.beginPath(); g.moveTo(0, 2); g.lineTo(0, -36); line(g, '#fff6ea', 1.8); const p = q => { q.beginPath(); q.moveTo(-22, -22); q.quadraticCurveTo(-18, -38, 0, -38); q.quadraticCurveTo(18, -38, 22, -22); q.quadraticCurveTo(16.6, -26, 11, -22.4); q.quadraticCurveTo(5.4, -26, 0, -22.4); q.quadraticCurveTo(-5.4, -26, -11, -22.4); q.quadraticCurveTo(-16.6, -26, -22, -22); q.closePath(); }; shaded(g, p, '#ff7a59', '#c9433f', 2, -1.6); clipTo(g, p, () => { [[-22, -11], [0, 11]].forEach(k => { g.beginPath(); g.moveTo(0, -38.4); g.lineTo(k[0], -20); g.lineTo(k[1], -20); g.closePath(); fill(g, '#fff3d6'); }); }); el(g, 0, -38.4, 1.4); fill(g, C.gold); });
  def('sezlong', [-15, -12, 16, 3], g => { [[-8, 0], [8, 0]].forEach(p => { g.beginPath(); g.moveTo(p[0], 1.4); g.lineTo(p[0], -4); line(g, '#fff6ea', 1.4); }); shaded(g, q => blob(q, [[-13, -10.6], [-10, -11.4], [-4, -5.6], [13, -5.6], [13.6, -3.4], [-6, -3.2]]), '#38b0c9', '#23728f', 0.4, -1); });
  def('korkuluk', [-19, -48, 19, 3], g => { g.beginPath(); g.moveTo(0, 2); g.lineTo(0, -30); g.moveTo(-15, -25); g.lineTo(15, -25); line(g, '#8a5a3c', 2.2); shaded(g, q => blob(q, [[-14, -28], [14, -28], [14, -21.4], [6, -21], [7, -8], [-7, -8], [-6, -21], [-14, -21.4]]), '#c9574a', '#8a2f43', 1.6, -1.2); [[-3, -14], [3, -18]].forEach(p => { rr(g, p[0] - 1.8, p[1] - 1.8, 3.6, 3.6, 0.4); fill(g, C.gold); }); shaded(g, q => el(q, 0, -34.6, 6.4, 6.6), '#f3d692', '#c9995a', 1.2, -1.2); [[-2, -35.6], [2.8, -35.6]].forEach(p => { el(g, p[0], p[1], 0.9); fill(g, C.ink); }); curve(g, [[-3, -31.4], [0, -30.4], [3.6, -31.6]]); line(g, C.ink, 0.8); shaded(g, q => blob(q, [[-11, -39], [-5, -40.4], [-3, -47], [4, -46.6], [5.4, -40.4], [11, -39], [0, -37.4]]), '#8a5a3c', '#5e3a30', 1, -1); });
  def('tabela', [-14, -66, 14, 3], g => { g.beginPath(); g.moveTo(0, 2); g.lineTo(0, -40); line(g, '#8590ad', 2.4); shaded(g, q => blob(q, [[-11, -57], [-5, -64], [0, -61.6], [5, -64], [11, -57], [9.6, -47], [6.4, -38, 1], [2.4, -46], [-2.4, -46], [-6.4, -38, 1], [-9.6, -47]]), C.tooth, C.toothD, 2, -1.8); [[-3.4, -54], [3.6, -54]].forEach(p => { el(g, p[0], p[1], 1.2, 1.5); fill(g, C.ink); }); curve(g, [[-3, -50.4], [0, -48.8], [3.4, -50.6]]); line(g, C.ink, 1); });
  def('direk', [-6, -50, 13, 3], g => { curve(g, [[0, 2], [0, -40], [3, -46], [8, -46.6]]); line(g, '#4a3f6e', 2.2); shaded(g, q => blob(q, [[4, -47.4], [12, -47.4], [11, -43], [5, -43]]), '#ffe98a', '#d98a1f', 0.6, -0.6); });
  def('buzul', [-20, -56, 20, 3], g => { shaded(g, q => poly(q, [[-17, 2], [-13, -24], [-5, -38], [0, -54], [7, -34], [13, -20], [17, 2]]), '#d9f6ff', '#8fc4ee', 3.4, -1); poly(g, [[0, -54], [7, -34], [2, -20], [-2, -36]]); fill(g, '#ffffff'); });
  def('iglu', [-24, -28, 26, 3], g => { shaded(g, q => { q.beginPath(); q.moveTo(-20, 2); q.arc(0, 0, 20, Math.PI, 0); q.lineTo(20, 2); q.closePath(); }, '#f4fcff', '#a9d0ee', 2.6, -2); [-7, -13].forEach(y => { const w = Math.sqrt(400 - y * y); g.beginPath(); g.moveTo(-w, y); g.lineTo(w, y); line(g, '#a9d0ee', 0.9); }); [[-10, 0, -7], [4, 0, -7], [-3, -7, -13], [10, -7, -13], [3, -13, -19]].forEach(p => { g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(p[0], p[2]); line(g, '#a9d0ee', 0.9); }); shaded(g, q => { q.beginPath(); q.moveTo(9, 2); q.arc(16, -1, 7, Math.PI, 0); q.lineTo(23, 2); q.closePath(); }, '#e4f4ff', '#8fc4ee', 1, -1); g.beginPath(); g.moveTo(12, 2); g.arc(16, 0, 4, Math.PI, 0); g.lineTo(20, 2); g.closePath(); fill(g, '#3a4f86'); });
  def('kardan', [-13, -36, 14, 3], g => { shaded(g, q => el(q, 0, -7, 9.4), '#fff', '#b9d0ee', 1.8, -1.8); shaded(g, q => el(q, 0, -22, 7), '#fff', '#b9d0ee', 1.5, -1.5); rr(g, -5, -34.6, 10, 7, 1); fill(g, '#3b3358'); rr(g, -7.4, -28.6, 14.8, 1.9, 0.9); fill(g, '#3b3358'); [[-1.6, -23.4], [3, -23.4]].forEach(p => { el(g, p[0], p[1], 0.9); fill(g, C.ink); }); poly(g, [[1.4, -21.8], [9.6, -20.4], [1.4, -19.6]]); fill(g, C.orange); curve(g, [[-6, -16.6], [0, -15], [6, -16.6]]); line(g, C.red, 2.6); });
  def('mantar', [-15, -34, 15, 3], g => { shaded(g, q => blob(q, [[-4, 2, 1], [-3, -14], [3, -14], [4.6, 2, 1]]), '#fff3e4', '#d8bfd8', 1.2, 0); shaded(g, q => blob(q, [[-13, -14], [-10, -26], [0, -32], [10, -26], [13, -14], [0, -11.6]]), '#c98af0', '#8a55c0', 2, -2); [[-5, -21, 2.4], [4, -25, 2], [7, -17.6, 1.8], [-1, -15.6, 1.5]].forEach(p => { el(g, p[0], p[1], p[2]); fill(g, '#fff3e4'); }); });
  def('firca', [-9, -74, 10, 3], g => { shaded(g, q => blob(q, [[-3, 2, 1], [-3.4, -30], [-2.4, -50], [-3, -70], [3, -70], [2.8, -50], [3.4, -30], [3, 2, 1]]), '#5fd0c8', '#2f8f95', 1.4, -0.6); for (let i = 0; i < 5; i++) { rr(g, 2.6, -69 + i * 4, 6.4, 3.1, 0.8); fill(g, i % 2 ? '#fff' : '#ffb3cf'); } });
  // yer engelleri
  def('sarim_bitki', [-9, -15, 9, 3], g => { [[-4, -13, -0.4], [0, -14.4, 0], [4, -12.4, 0.4]].forEach(p => { curve(g, [[p[2] * 2, 0], [p[0] * 0.6, -6], [p[0], p[1]]]); line(g, C.leaf, 1.9); }); shaded(g, q => blob(q, [[0, -7, 1], [3, -4], [5, -0.4], [2, 2.4], [-2, 2.4], [-5, -0.4], [-3, -4]]), C.garlic, C.garlicD, 1.4, -1); });
  def('kaktus', [-10, -32, 11, 3], g => { shaded(g, q => blob(q, [[-3.6, 2, 1], [-4, -22], [0, -29], [4, -22], [3.6, 2, 1]]), '#5fae5a', '#357558', 1.6, -0.8); shaded(g, q => blob(q, [[3, -12], [7, -12.6], [6.4, -20], [9.4, -20], [10, -10], [3, -8]]), '#5fae5a', '#357558', 0.8, -0.8); shaded(g, q => blob(q, [[-3, -8], [-7, -9], [-6.4, -15], [-9, -15], [-9.4, -5.6], [-3, -4.4]]), '#5fae5a', '#357558', 0.8, -0.8); el(g, 0, -29, 1.8); fill(g, C.pink); });
  def('rogar', [-10, -4, 10, 3], g => { shaded(g, q => rr(q, -8.4, -2, 16.8, 4, 1.4), '#6f6a8e', '#474069', 1, -0.8); });

  /* ============ GEZEGEN TOPRAĞI ============
     t: tema {rim, rimD, soil:[a,b,c], tuft, stones}, R: yarıçap, ext: dokunun yarı genişliği */
  function drawSoil(t, R, ext, core, size, seed) {
    const cv = document.createElement('canvas'); cv.width = cv.height = size; const g = cv.getContext('2d'), rnd = RNG(seed), k = size / (ext * 2); g.scale(k, k); g.translate(ext, ext);
    const ring = (r, amp, n, c) => { const ph = rnd() * 9, ph2 = rnd() * 9; g.beginPath(); for (let i = 0; i <= n; i++) { const a = i / n * TAU, q = r + Math.sin(a * 7 + ph) * amp + Math.sin(a * 13 + ph2) * amp * 0.6; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } g.closePath(); fill(g, c); };
    // yüzey bitki örtüsü
    if (t.tuft) for (let i = 0; i < 190; i++) { const a = rnd() * TAU, h = rnd.range(1.6, 4.6); g.save(); g.rotate(a); g.translate(R - 1, 0); g.beginPath(); g.moveTo(0, -1.2); g.lineTo(h, rnd.range(-1.4, 1.4)); g.lineTo(0, 1.2); g.closePath(); fill(g, rnd() < 0.5 ? t.rim : t.rimD); g.restore(); }
    el(g, 0, 0, R); fill(g, t.rim); ring(R - 5, 1.3, 180, t.rimD); ring(R - 8.5, 1.8, 180, t.soil[0]); ring(R - 25, 2.6, 160, t.soil[1]); ring(R - 43, 2.6, 140, t.soil[2]);
    const at = (r, a, fn) => { g.save(); g.rotate(a); g.translate(r, 0); g.rotate(Math.PI / 2 + rnd.range(-0.5, 0.5)); fn(); g.restore(); };
    for (let i = 0; i < 70; i++) at(rnd.range(core + 7, R - 13), rnd() * TAU, () => { el(g, 0, 0, rnd.range(0.8, 3), rnd.range(0.7, 1.9)); fill(g, rnd() < 0.5 ? 'rgba(255,240,220,.16)' : 'rgba(30,8,44,.2)'); });
    // gömülü ganimetler
    const bone = '#f3e6d6', items = [
      () => { rr(g, -8, -1.3, 16, 2.6, 1.3); fill(g, bone); [[-8, -1.6], [-8, 1.6], [8, -1.6], [8, 1.6]].forEach(p => { el(g, p[0], p[1], 2); fill(g, bone); }); },
      () => { el(g, 0, -1, 5.6, 5.2); fill(g, bone); rr(g, -3, 2, 6, 4, 1); fill(g, bone); [[-2.1, -1], [2.1, -1]].forEach(p => { el(g, p[0], p[1], 1.4, 1.7); fill(g, t.soil[2]); }); },
      () => { rr(g, -6.4, -1, 12.8, 5.6, 1); fill(g, '#a8642f'); rr(g, -6.4, -4.4, 12.8, 4, 2); fill(g, '#c98a52'); rr(g, -1.2, -1.6, 2.4, 3, 0.4); fill(g, C.gold); },
      () => { poly(g, [[-4, -10], [4, -10], [6.4, -4], [4, 10], [-4, 10], [-6.4, -4]]); fill(g, '#7a3f28'); poly(g, [[-2.6, -8], [2.6, -8], [4.6, -3.6], [2.6, 8], [-2.6, 8], [-4.6, -3.6]]); line(g, C.gold, 0.8); },
      () => { rr(g, -3, -3.4, 6, 4.4, 1.6); fill(g, C.gold); poly(g, [[-2.8, 0], [-0.4, 0], [-1.7, 4.6]]); fill(g, C.gold); poly(g, [[0.4, 0], [2.8, 0], [1.7, 4.6]]); fill(g, C.gold); },
      () => { for (let i = 0; i < 4; i++) { el(g, -4.6 + i * 3, 0, 1.4, 3.4 - Math.abs(i - 1.5) * 0.5); line(g, bone, 1); } g.beginPath(); g.moveTo(-7, 0); g.lineTo(7, 0); line(g, bone, 1.4); },
      () => { poly(g, [[0, -4.6], [4, -1], [2.4, 4], [-2.4, 4], [-4, -1]]); fill(g, '#5fd0e8'); poly(g, [[0, -4.6], [1.2, -1], [0, 4], [-1.2, -1]]); fill(g, '#c9f6ff'); },
    ];
    const n = Math.round(R / 13); for (let i = 0; i < n; i++) at(rnd.range(core + 14, R - 21), (i + rnd.range(-0.25, 0.25)) / n * TAU, items[(i + (seed % 7)) % items.length]);
    // çekirdeğin taş çerçevesi
    el(g, 0, 0, core + 5.4); fill(g, 'rgba(24,6,38,.45)'); el(g, 0, 0, core + 3.2); fill(g, t.frame || '#8c7aa8'); for (let i = 0; i < 22; i++) { g.save(); g.rotate(i / 22 * TAU); g.beginPath(); g.moveTo(core - 1, 0); g.lineTo(core + 3.4, 0); line(g, 'rgba(24,6,38,.4)', 0.8); g.restore(); }
    el(g, 0, 0, core); fill(g, '#2a1140');
    return cv;
  }

  function drawStars(seed) {
    const cv = document.createElement('canvas'); cv.width = cv.height = 512; const g = cv.getContext('2d'), r = RNG(seed || 7); g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 150; i++) { const x = r.range(8, 504), y = r.range(8, 504), s = r.range(0.5, 1.5); el(g, x, y, s); fill(g, r.pick(['#8f84d6', '#c9b8ff', '#ffe9c4', '#ffffff'])); }
    for (let i = 0; i < 22; i++) { const x = r.range(14, 498), y = r.range(14, 498), s = r.range(4, 8); g.save(); g.translate(x, y); g.beginPath(); for (let j = 0; j < 8; j++) { const q = j % 2 ? s * 0.26 : s, a = j * Math.PI / 4; g[j ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q); } g.closePath(); fill(g, r.pick(['#fff3c4', '#ffd9f0', '#d9e6ff'])); g.restore(); }
    return cv;
  }

  Object.assign(DD.Art, { drawSoil, drawStars });
})(window.DD = window.DD || {});
