/* Kendi kendine oynayan bot. Giriş ekranında arka planda oynar; denge testlerinde ustalığı ayarlanır.
   usta: 0 (acemi) .. 1 (çok iyi). Tepki süresi, zamanlama hatası ve dikkat buna bağlı. */
(function (root) {
  'use strict';
  const DD = root.DD, { angDiff, sign, clamp, RNG, TAU } = DD.U;
  DD.Bot = (usta, seed) => {
    const r = RNG(seed || 1), s = { next: 0, mv: 0, err: 0, jt: 0, last: 9, plan: 0, tapT: 0 };
    const gauss = () => (r() + r() + r() + r() - 2) * 0.9;
    return (w, dt) => {
      const p = w.p, T = w.T, inp = { move: s.mv, tap: false, jump: false, hold: false, power: false }; s.jt -= dt; s.next -= dt; s.tapT -= dt;
      // hareket kararı: belli aralıkla yeniden düşün
      if (s.next <= 0) {
        s.next = 0.09 + (1 - usta) * 0.22; const mid = angDiff(p.a, w.nightMid()), edge = Math.PI / 2 - (w.suns.length > 1 ? w.suns[1].off : 0); let mv = 0;
        if (Math.abs(mid) > edge * (0.35 + 0.25 * r())) mv = sign(mid);
        if (w.phase === 'tabut' && w.coffin && w.coffin.land) { const d = angDiff(p.a, w.coffin.a); mv = Math.abs(d) * w.R > 7 ? sign(d) : 0; if (p.h > 4) mv = Math.abs(d) * w.R > 12 ? sign(d) : 0; }
        else if ((T.st === 'ground' || T.st === 'held') && T.by !== w.boss) { const d = angDiff(p.a, T.a); if (!p.lit || Math.abs(d) < 0.8 || p.burn < 0.3) mv = sign(d); }
        else if (T.st === 'held' && w.boss) { const d = angDiff(p.a, w.boss.a); mv = sign(d); }
        if (p.lit && p.burn > 0.35 && w.phase !== 'tabut') mv = sign(mid);
        // tehditten uzaklaş
        for (const c of w.cones) { const d = angDiff(c.a, p.a) * w.R * c.face; if (d > -4 && d < c.len + 12 && r() < 0.4 + usta * 0.6) mv = c.face; }
        for (const c of w.clouds) if (Math.abs(angDiff(p.a, c.a)) * w.R < 26) mv = -sign(angDiff(p.a, c.a)) || 1;
        s.mv = mv; inp.move = mv;
      }
      if (p.young > 0) { let best = null, bd = 9; for (const P of w.people) { const d = Math.abs(angDiff(p.a, P.a)); if (d < bd) { bd = d; best = P; } } const tgt = w.boss && w.boss.tip !== 'peri' ? w.boss : best; if (tgt) inp.move = s.mv = sign(angDiff(p.a, tgt.a)) || 1; if (r() < dt * 2) inp.tap = true; return inp; }
      if (w.run.bar >= 1 && r() < dt * (0.6 + usta)) inp.power = true;
      // yüzünü dolu tarafa çevirip fırlat
      if (T.st === 'mouth' && p.grace <= 0 && s.tapT <= 0 && p.stun <= 0 && w.phase !== 'bitti') { s.tapT = 0.25 + (1 - usta) * 0.7 * r(); inp.tap = r() < 0.9; if (r() < usta) { let L = 0, R = 0; for (const P of w.people) { const d = angDiff(p.a, P.a), k = (P.A.tur === 'tehdit' ? 3 : 1) / (0.4 + Math.abs(d)); if (d > 0) R += k; else L += k; } if (w.boss) { const d = angDiff(p.a, w.boss.a); if (d > 0) R += 4; else L += 4; } const f = R > L ? 1 : -1; if (f !== p.face) { inp.move = f; inp.tap = false; s.tapT = 0.03; } } s.err = gauss() * (0.16 - 0.115 * usta); s.plan = r() < 0.35 + usta * 0.62 ? 1 : 0; s.swung = false; }
      if (T.st === 'fly' && s.last < 0.5 && T.ttc > 2) { s.err = gauss() * (0.16 - 0.115 * usta); s.plan = r() < (0.35 + usta * 0.62) * (T.lv > 3 + usta * 7 ? 0.6 : 1) ? 1 : 0; s.swung = false; }
      if (T.st === 'fly' && s.plan && !s.swung && T.ttc < 0.05 + s.err + dt && T.ttc < 0.6) { inp.tap = true; s.swung = true; }
      if (T.st === 'mouth' && p.grace > 0 && s.plan && !s.swung && s.err < 0) { inp.tap = true; s.swung = true; }
      s.last = T.ttc;
      // zıplama: gelen mermi, engel, matkap
      const see = 0.32; let need = false; for (const q of w.shots) { if (q.own) continue; const gap = ((p.a - q.a) * q.dir % TAU + TAU) % TAU, t = gap * w.R / Math.max(40, q.v - q.dir * p.v); if (t < see && t > 0.12 && q.h < 40) need = true; } for (const e of w.engel) { const d = angDiff(p.a, e.a) * w.R * (sign(p.v) || 1); if (d > 4 && d < 34 && Math.abs(p.v) > 40) need = true; } if (w.boss && w.boss.st === 'matkap') { const B = w.boss, gap = ((p.a - B.a) * B.dir % TAU + TAU) % TAU; if (gap * w.R / 240 < see) need = true; } if (w.boss && w.boss.st === 'dalis') { const B = w.boss, gap = ((p.a - B.a) * B.dir % TAU + TAU) % TAU; if (gap * w.R / 165 < see + 0.04) need = true; }
      if (need && p.ground && s.jt <= 0) { s.jt = 0.35; if (r() < 0.25 + 0.72 * usta) inp.jump = true; }
      if (w.boss && w.boss.tip === 'peri' && T.st === 'mouth' && p.ground && s.jt <= 0 && r() < usta * dt * 6) { inp.jump = true; s.jt = 0.8; s.tapT = 0.17; }
      return inp;
    };
  };
})(typeof globalThis !== 'undefined' ? globalThis : window);
