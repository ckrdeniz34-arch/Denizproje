/* Küçük eşyalar, göstergeler ve harf atlası (yazı tipleri yüklendikten sonra kurulur) */
(function (DD) {
  'use strict';
  const { C, def, blob, curve, el, rr, poly, fill, line, shaded, clipTo } = DD.Art;

  def('ok', [-8, -9, 9, 9], g => { blob(g, [[-6, -7.4, 1], [1.4, -7.4, 1], [7.6, 0, 1], [1.4, 7.4, 1], [-6, 7.4, 1], [-0.4, 0, 1]]); fill(g, '#fff'); });
  def('terlik', [-11, -6, 11, 6], g => {
    shaded(g, q => blob(q, [[-9.4, 0], [-8, -3.6], [-1, -3], [5, -4.4], [9.4, -2.6], [10, 1], [7, 3.8], [0, 2.8], [-7, 3.8]]), '#ff8fb3', '#c9537f', 0.6, -1.4);
    shaded(g, q => blob(q, [[1, -4.6], [6.4, -5], [7.4, 0], [6.4, 4.6], [1, 4], [2.4, 0]]), '#7d4bb0', '#54307f', 0.5, -1.2); el(g, 4.6, -0.4, 1.3); fill(g, C.gold);
  });
  def('peynir', [-13, -13, 13, 13], g => {
    shaded(g, q => el(q, 0, 0, 11), '#fff3c4', '#d9b978', 1.8, -1.8); el(g, 0, 0, 8.6); line(g, '#ecd08a', 1.2); poly(g, [[0, 0], [11, -5], [11, 5]]); fill(g, '#e9f0c0');
    [[-4, -3], [3, 5], [-6, 4], [-1, -7], [4, -6], [-2, 2]].forEach(p => { g.beginPath(); g.moveTo(p[0] - 1.6, p[1]); g.lineTo(p[0] + 1.4, p[1] - 1.2); line(g, C.leafD, 1); });
  });
  def('yirmilik', [-8, -9, 8, 10], g => { shaded(g, q => blob(q, [[-6, -4], [-3.4, -7.4], [0, -6], [3.4, -7.4], [6, -4], [5.4, 1], [3.6, 8, 1], [1.4, 3], [-1.4, 3], [-3.6, 8, 1], [-5.4, 1]]), '#efe6ff', '#b99be6', 1.2, -1.2); [[-1.8, -2.4], [2.2, -2.4]].forEach(p => { el(g, p[0], p[1], 0.8, 1); fill(g, C.ink); }); curve(g, [[-1.4, 0.4], [0.3, 1.2], [2, 0.2]]); line(g, C.ink, 0.7); });

  /* Harfler: 'g' afiş harfi (büyük, dış çizgili), 'y' konuşma harfi */
  const glyph = DD.Art.glyph = Object.create(null);
  const POSTER = 'ABCÇDEFGĞHIİJKLMNOÖPQRSŞTUÜVWXYZabcçdefgğhıijklmnoöprsştuüvyz0123456789×+!?.,\'-:%/&';
  const TALK = POSTER + 'qwx"()…♪♫';
  DD.Art.glyphs = (poster, talk) => {
    if (DD.Art.glyphsDone) return; DD.Art.glyphsDone = true;
    const g = document.createElement('canvas').getContext('2d');
    const add = (pre, chars, font, size, track, lined) => {
      g.font = font.replace('$', size * 10);
      for (const ch of chars) { const m = g.measureText(ch), w = m.width / 10; glyph[pre + ch] = w + track; const l = Math.max(w / 2, (m.actualBoundingBoxLeft || 0) / 10 + w / 2 * 0) + 3, x1 = Math.max(w / 2, (m.actualBoundingBoxRight || 0) / 10 - w / 2) + 3; def(pre + ch, [-Math.max(l, w / 2 + 3), -size * 0.78, Math.max(x1, w / 2 + 3), size * 0.68], q => { q.font = font.replace('$', size); q.textAlign = 'center'; q.textBaseline = 'alphabetic'; q.fillStyle = '#fff'; q.fillText(ch, 0, size * 0.34); }, { line: lined }); }
    };
    add('g', POSTER, poster, 26, -0.6, true); add('y', TALK, talk, 17, 0.1, false);
  };
})(window.DD = window.DD || {});
