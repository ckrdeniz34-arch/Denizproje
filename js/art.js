/* Çizim altyapısı: bütün görseller kodla çizilir, açılışta tek bir doku atlasına basılır.
   Her parça iki kez basılır: dolgu ("ad") ve dış çizgi silueti ("ad~").
   Dış çizgi ayrı olduğu için karakter parçaları hareket ederken tek gövde gibi görünür. */
(function (DD) {
  'use strict';
  const { TAU } = DD.U;
  const OUT = 1.7;                       // dış çizgi kalınlığı (birim)
  const defs = [];                       // {name, x0, y0, x1, y1, draw, line}

  /* ---- renkler ---- */
  const C = {
    ink: '#2b1036', cream: '#fff1d6', white: '#fffaf0',
    blood: '#e01b3f', bloodD: '#930f33', gum: '#f5768f', gumD: '#d34a6c', tooth: '#fffdf2', toothD: '#d9d3e6',
    pale: '#d9e2cf', paleD: '#a7b0b8', paleL: '#eef3e2',
    cape: '#7a43ad', capeD: '#512a7e', capeIn: '#d92345', capeInD: '#9b1238',
    pj: '#8fd0c9', pjD: '#5a9fa6', pjS: '#f6f0de',
    gold: '#ffc83a', goldD: '#d98a1f', goldL: '#ffe98a',
    skinA: '#f6bd95', skinAD: '#d98d6c', skinB: '#eaa27a', skinBD: '#c0714f', skinC: '#b9774f', skinCD: '#8b5036', skinD: '#ffd3b0', skinDD: '#e59f83',
    wood: '#a8642f', woodD: '#74401f', steel: '#c9d2e3', steelD: '#8590ad',
    garlic: '#f7f0e2', garlicD: '#cdbfd0', leaf: '#6cb052', leafD: '#3f7f45',
    red: '#e8433a', orange: '#f58a2c', yellow: '#ffd447', teal: '#2f9c95', blue: '#3b6fc4', navy: '#28356e', pink: '#f490ae', purple: '#7d4bb0',
  };

  /* ---- yol yardımcıları ---- */
  // Noktalardan geçen yumuşak kapalı eğri. Nokta [x,y] ya da keskin köşe için [x,y,1]
  function blob(g, p) {
    const n = p.length; g.beginPath();
    for (let i = 0; i < n; i++) {
      const a = p[(i - 1 + n) % n], b = p[i], c = p[(i + 1) % n], d = p[(i + 2) % n], k = 1 / 6;
      if (i === 0) g.moveTo(b[0], b[1]);
      const c1x = b[2] ? b[0] : b[0] + (c[0] - a[0]) * k, c1y = b[2] ? b[1] : b[1] + (c[1] - a[1]) * k;
      const c2x = c[2] ? c[0] : c[0] - (d[0] - b[0]) * k, c2y = c[2] ? c[1] : c[1] - (d[1] - b[1]) * k;
      g.bezierCurveTo(c1x, c1y, c2x, c2y, c[0], c[1]);
    }
    g.closePath();
  }
  function curve(g, p) { // açık yumuşak eğri
    g.beginPath(); g.moveTo(p[0][0], p[0][1]);
    for (let i = 0; i < p.length - 1; i++) {
      const a = p[i - 1] || p[i], b = p[i], c = p[i + 1], d = p[i + 2] || c, k = 1 / 6;
      g.bezierCurveTo(b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (d[0] - b[0]) * k, c[1] - (d[1] - b[1]) * k, c[0], c[1]);
    }
  }
  const el = (g, x, y, rx, ry, rot) => { g.beginPath(); g.ellipse(x, y, rx, ry === undefined ? rx : ry, rot || 0, 0, TAU); };
  function rr(g, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  }
  const poly = (g, p) => { g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
  const fill = (g, c) => { g.fillStyle = c; g.fill(); };
  const line = (g, c, w) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); };
  // Tek ışık yönlü gölgeleme: şekli doldur, ışığın tersindeki hilali koyu bırak
  function shaded(g, path, base, shade, dx, dy) {
    g.save(); path(g); g.clip();
    g.fillStyle = shade; g.fillRect(-300, -300, 600, 600);
    g.translate(dx === undefined ? 1.5 : dx, dy === undefined ? -1.5 : dy); path(g); g.fillStyle = base; g.fill();
    g.restore();
  }
  const clipTo = (g, path, fn) => { g.save(); path(g); g.clip(); fn(g); g.restore(); };

  /* Parça tanımı. box: [x0,y0,x1,y1] menteşe noktası (0,0)'a göre. opt.line=false: dış çizgi üretme */
  function def(name, box, draw, opt) { defs.push({ name, x0: box[0], y0: box[1], x1: box[2], y1: box[3], draw, line: !(opt && opt.line === false), res: (opt && opt.res) || 1 }); }

  /* Bütün parçaları tek kanvasa yerleştir. scale: birim başına piksel */
  function build(scale, maxSize) {
    let S = scale, items, aw = 1024, ah = 1024;
    const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; };
    const layout = () => {
      items = [];
      for (const d of defs) {
        const s = S * d.res, w = Math.ceil((d.x1 - d.x0) * s), h = Math.ceil((d.y1 - d.y0) * s);
        items.push({ d, s, o: false, w, h });
        if (d.line) { const e = Math.ceil((OUT + 0.6) * s); items.push({ d, s, o: true, w: w + e * 2, h: h + e * 2, e }); }
      }
      items.sort((a, b) => b.h - a.h || b.w - a.w);
      for (const [sw, sh] of [[1024, 1024], [2048, 1024], [2048, 2048], [4096, 2048], [4096, 4096]]) {
        if (sw > maxSize || sh > maxSize) break; let x = 1, y = 1, row = 0, ok = true;
        for (const it of items) {
          if (it.w + 2 > sw) { ok = false; break; }
          if (x + it.w + 2 > sw) { x = 1; y += row + 2; row = 0; }
          if (y + it.h + 2 > sh) { ok = false; break; }
          it.x = x; it.y = y; x += it.w + 2; row = Math.max(row, it.h);
        }
        if (ok) { aw = sw; ah = Math.min(sh, y + row + 2); return true; } // altta boş kalan yer bellek yemesin
      }
      return false;
    };
    while (!layout()) S *= 0.88;

    const cv = mk(aw, ah), g = cv.getContext('2d'), map = Object.create(null);
    for (const it of items) {
      const d = it.d, s = it.s;
      if (!it.o) {
        g.save(); g.beginPath(); g.rect(it.x, it.y, it.w, it.h); g.clip();
        g.translate(it.x - d.x0 * s, it.y - d.y0 * s); g.scale(s, s); d.draw(g); g.restore();
        map[d.name] = { u0: it.x / aw, v0: it.y / ah, u1: (it.x + it.w) / aw, v1: (it.y + it.h) / ah, x0: d.x0, y0: d.y0, x1: d.x0 + it.w / s, y1: d.y0 + it.h / s };
      } else {
        // silueti beyaza boya, sonra daire üzerinde kaydırarak şişir
        const t = mk(it.w, it.h), q = t.getContext('2d');
        q.save(); q.translate(it.e - d.x0 * s, it.e - d.y0 * s); q.scale(s, s); d.draw(q); q.restore();
        q.globalCompositeOperation = 'source-in'; q.fillStyle = '#fff'; q.fillRect(0, 0, it.w, it.h);
        const r = OUT * s, n = 32;
        g.save(); g.beginPath(); g.rect(it.x, it.y, it.w, it.h); g.clip();
        for (let i = 0; i < n; i++) g.drawImage(t, it.x + Math.cos(i / n * TAU) * r, it.y + Math.sin(i / n * TAU) * r);
        g.drawImage(t, it.x, it.y);
        g.restore();
        map[d.name + '~'] = { u0: it.x / aw, v0: it.y / ah, u1: (it.x + it.w) / aw, v1: (it.y + it.h) / ah, x0: d.x0 - it.e / s, y0: d.y0 - it.e / s, x1: d.x0 - it.e / s + it.w / s, y1: d.y0 - it.e / s + it.h / s };
      }
    }
    return { canvas: cv, map, scale: S, size: aw + 'x' + ah };
  }

  /* ---- genel parçalar ---- */
  def('px', [-2, -2, 2, 2], g => { g.fillStyle = '#fff'; g.fillRect(-2, -2, 4, 4); }, { line: false });
  def('isik', [-32, -32, 32, 32], g => { // yumuşak parlama
    const r = g.createRadialGradient(0, 0, 0, 0, 0, 32); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.22, 'rgba(255,255,255,.5)'); r.addColorStop(0.55, 'rgba(255,255,255,.13)'); r.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = r; g.fillRect(-32, -32, 64, 64);
  }, { line: false, res: 0.5 });
  def('yuvar', [-9, -9, 9, 9], g => { el(g, 0, 0, 8.4); fill(g, '#fff'); }, { line: false });
  def('halka', [-34, -34, 34, 34], g => { el(g, 0, 0, 30.5); line(g, '#fff', 3.4); }, { line: false });
  def('puf', [-9, -9, 9, 9], g => { blob(g, [[-7, 1], [-5, -5], [0, -7.6], [5, -5.4], [7.6, 0], [5.4, 5], [0, 7], [-5.4, 5.6]]); fill(g, '#fff'); }, { line: false });
  def('damla', [-4, -7, 4, 4], g => {
    const p = q => { q.beginPath(); q.moveTo(0, -6.4); q.bezierCurveTo(1.2, -3.4, 3.4, -1.8, 3.4, 0.4); q.arc(0, 0.2, 3.4, 0, Math.PI); q.bezierCurveTo(-3.4, -1.8, -1.2, -3.4, 0, -6.4); q.closePath(); };
    shaded(g, p, C.blood, C.bloodD, 0.9, -0.6); el(g, 1.2, -0.6, 0.8, 1.2, 0.3); fill(g, '#ff9fb0');
  });
  def('yildiz', [-7, -7, 7, 7], g => { g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? 2 : 6.6, a = i * Math.PI / 4 - Math.PI / 2; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); fill(g, '#fff'); }, { line: false });
  def('cizgi', [-1, -8, 1, 8], g => { rr(g, -1, -8, 2, 16, 1); fill(g, '#fff'); }, { line: false });
  def('alev', [-6, -13, 6, 3], g => {
    blob(g, [[0, -12, 1], [3.4, -6], [5, -1], [3, 2.2], [0, 2.6], [-3, 2.2], [-5, -1], [-3.6, -5], [-2, -7]]); fill(g, '#ff7a1f');
    blob(g, [[0.4, -7, 1], [2.6, -2.4], [2.4, 1], [0, 2], [-2.4, 1], [-2.2, -2.6]]); fill(g, '#ffd447');
  }, { line: false });

  DD.Art = { C, def, build, blob, curve, el, rr, poly, fill, line, shaded, clipTo, OUT, defs };
})(window.DD = window.DD || {});
