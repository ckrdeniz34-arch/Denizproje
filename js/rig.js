/* İskelet çizimi: küçük bir dönüşüm yığını + parça/şerit basma.
   Bir karakterin çizimi tek fonksiyondur ve iki kez çağrılır: önce dış çizgi, sonra dolgu. */
(function (DD) {
  'use strict';
  const { pack, packFx } = DD.GL;

  let R = null, map = null;
  let a = 1, b = 0, c = 0, d = 1, e = 0, f = 0;
  const st = new Float32Array(6 * 32); let sp = 0;
  let outline = false, col = 0xffffffff, fx = 0, ocol = 0xffffffff, ofx = 0;
  const FX_LIT = packFx(1, 0, false), FX_RAW = packFx(0, 0, false), FX_ADD = packFx(0, 0, true);
  const WHITE = 0xffffffff;

  const G = DD.Rig = {
    init(r, m) { R = r; map = m; },
    setMap(m) { map = m; },
    has: n => !!map[n],
    FX_LIT, FX_RAW, FX_ADD, WHITE,

    reset() { a = 1; b = 0; c = 0; d = 1; e = 0; f = 0; sp = 0; outline = false; col = WHITE; fx = FX_LIT; },
    save() { st[sp] = a; st[sp + 1] = b; st[sp + 2] = c; st[sp + 3] = d; st[sp + 4] = e; st[sp + 5] = f; sp += 6; },
    restore() { sp -= 6; a = st[sp]; b = st[sp + 1]; c = st[sp + 2]; d = st[sp + 3]; e = st[sp + 4]; f = st[sp + 5]; },
    set(x, y, r, sx, sy) { const k = Math.cos(r), s = Math.sin(r); a = k * sx; b = s * sx; c = -s * sy; d = k * sy; e = x; f = y; },
    tr(x, y) { e += a * x + c * y; f += b * x + d * y; },
    rot(t) { const k = Math.cos(t), s = Math.sin(t), a0 = a, b0 = b; a = a0 * k + c * s; b = b0 * k + d * s; c = c * k - a0 * s; d = d * k - b0 * s; },
    sc(x, y) { a *= x; b *= x; c *= y; d *= y; },
    // yerel noktayı kamera uzayına çevir
    px: (x, y) => a * x + c * y + e,
    py: (x, y) => b * x + d * y + f,
    get outline() { return outline; },

    /* fn'i iki geçişte çiz: önce siluet (oc renginde), sonra dolgu */
    both(fn, o, oc, fillCol, fillFx) {
      const A = a, B = b, C = c, D = d, E = e, F = f;
      if (oc) { outline = true; ocol = oc; ofx = FX_RAW; fn(o); a = A; b = B; c = C; d = D; e = E; f = F; }
      outline = false; col = fillCol === undefined ? WHITE : fillCol; fx = fillFx === undefined ? FX_LIT : fillFx; fn(o);
      a = A; b = B; c = C; d = D; e = E; f = F; col = WHITE; fx = FX_LIT;
    },

    // Parça bas (o anki matrisle). cc: renk çarpanı
    spr(name, cc) {
      let m = map[name]; if (!m) return;
      let k = cc === undefined ? col : cc, x = fx;
      if (outline) { m = m.o; if (!m) return; k = ocol; x = ofx; }
      const x0 = m.x0, y0 = m.y0, x1 = m.x1, y1 = m.y1;
      R.quad(a * x0 + c * y0 + e, b * x0 + d * y0 + f, a * x1 + c * y0 + e, b * x1 + d * y0 + f, a * x1 + c * y1 + e, b * x1 + d * y1 + f, a * x0 + c * y1 + e, b * x0 + d * y1 + f, m.u0, m.v0, m.u1, m.v1, k, x);
    },

    // Matristen bağımsız tek parça (parçacıklar, efektler)
    at(name, x, y, r, sx, sy, cc, xx) {
      const m = map[name]; if (!m) return;
      const k = Math.cos(r), s = Math.sin(r), A = k * sx, B = s * sx, Cc = -s * sy, Dd = k * sy, x0 = m.x0, y0 = m.y0, x1 = m.x1, y1 = m.y1;
      R.quad(A * x0 + Cc * y0 + x, B * x0 + Dd * y0 + y, A * x1 + Cc * y0 + x, B * x1 + Dd * y0 + y, A * x1 + Cc * y1 + x, B * x1 + Dd * y1 + y, A * x0 + Cc * y1 + x, B * x0 + Dd * y1 + y, m.u0, m.v0, m.u1, m.v1, cc, xx);
    },
    outlineAt(name, x, y, r, sx, sy, cc) { const m = map[name]; if (!m || !m.o) return; const keep = map[name]; map[name] = m.o; G.at(name, x, y, r, sx, sy, cc, FX_RAW); map[name] = keep; },

    /* Kamera uzayında esnek şerit: pts = [x,y,x,y...], n nokta, w(i) yarı genişlik */
    strip(name, pts, n, w, cc, xx, pad) {
      const m = map[name]; if (!m) return;
      let lx = 0, ly = 0, rx = 0, ry = 0;
      const p = pad || 0;
      for (let i = 0; i < n; i++) {
        const i0 = i > 0 ? i - 1 : 0, i1 = i < n - 1 ? i + 1 : n - 1;
        let tx = pts[i1 * 2] - pts[i0 * 2], ty = pts[i1 * 2 + 1] - pts[i0 * 2 + 1]; const L = Math.sqrt(tx * tx + ty * ty) || 1; tx /= L; ty /= L;
        const h = w(i) + p; let x = pts[i * 2], y = pts[i * 2 + 1];
        if (p) { if (i === 0) { x -= tx * p; y -= ty * p; } else if (i === n - 1) { x += tx * p; y += ty * p; } }
        const nlx = x + ty * h, nly = y - tx * h, nrx = x - ty * h, nry = y + tx * h;
        if (i > 0) { const v0 = m.v0 + (m.v1 - m.v0) * (i - 1) / (n - 1), v1 = m.v0 + (m.v1 - m.v0) * i / (n - 1); R.quad(lx, ly, rx, ry, nrx, nry, nlx, nly, m.u0, v0, m.u1, v1, cc, xx); }
        lx = nlx; ly = nly; rx = nrx; ry = nry;
      }
    },
    pack, packFx,
  };
})(window.DD = window.DD || {});
