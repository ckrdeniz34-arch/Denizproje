/* Dokunmatik kontrol. Bütün ekran tek kurala uyar:
     sürükle  = yürü          (nereye basarsan orası kumanda kolu)
     dokun    = dişi fırlat / baston salla
     yukarı fiske = zıpla
   Tek başparmakla da oynanır; iki parmakta dokunuş anında işler.
   Köşedeki düğmeler aynı işi beklemeden yapar. */
(function (DD) {
  'use strict';
  const { clamp } = DD.U;
  const DEAD = 9, FULL = 30, TRAIL = 46, TAP_MS = 400, TAP_PX = 13;

  const I = DD.Input = { move: 0, tap: false, jump: false, hold: false, power: false, on: false, stick: null, urgent: null, onFirst: null };
  const ptr = new Map(); let mover = null; const keys = {};

  function down(e) {
    if (e.target.closest && e.target.closest('.dgm')) return; // düğmeler kendi işini görür
    if (I.onFirst) I.onFirst(); if (!I.on) return; e.preventDefault();
    const p = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, t: e.timeStamp, role: 'bekle', far: 0, ry: e.clientY, rx: e.clientX, rt: e.timeStamp, ly: e.clientY, lx: e.clientX, lt: e.timeStamp };
    ptr.set(e.pointerId, p);
    // Başka parmak yürütürken ya da diş tam dönüyorken: bekletmeden vur
    if (mover || (I.urgent && I.urgent())) { I.tap = true; p.role = mover ? 'vur' : 'vurdu'; }
  }
  function move(e) {
    const p = ptr.get(e.pointerId); if (!p) return; e.preventDefault(); p.x = e.clientX; p.y = e.clientY; const dx = p.x - p.x0, dy = p.y - p.y0; p.far = Math.max(p.far, Math.hypot(dx, dy));
    // Yukarı fiske: parmağın son dönüş noktasından hızlı yükseliş. Parmak kalkmadan tekrar tekrar yapılabilir.
    // Zaman olarak olayın kendi damgası kullanılır, telefon takılsa bile fiske kaçmaz.
    const yuk = p.y < p.ly;
    if (yuk && (!p.yuk || e.timeStamp - p.lt > 200 || (!p.jumped && e.timeStamp - p.rt >= 260))) { p.ry = p.ly; p.rx = p.lx; p.rt = Math.max(p.lt, e.timeStamp - 34); p.jumped = false; }
    const rise = p.ry - p.y; p.yuk = yuk; p.ly = p.y; p.lx = p.x; p.lt = e.timeStamp;
    if (yuk && !p.jumped && rise > 26 && e.timeStamp - p.rt < 260 && rise > Math.abs(p.x - p.rx) * 0.75) { p.jumped = true; I.jump = true; I.hold = true; p.hold = true; }
    if (p.role === 'vur') return;
    if (p !== mover && !mover && Math.abs(dx) > DEAD && Math.abs(dx) > Math.abs(dy) * 0.6) { mover = p; p.role = 'yuru'; }
    if (p === mover) { let d = p.x - p.x0; if (Math.abs(d) > TRAIL) { p.x0 = p.x - Math.sign(d) * TRAIL; d = Math.sign(d) * TRAIL; } const m = Math.abs(d) < DEAD * 0.6 ? 0 : clamp(Math.abs(d) / FULL, 0.35, 1) * Math.sign(d); I.move = m; I.stick = p; }
  }
  function up(e) {
    const p = ptr.get(e.pointerId); if (!p) return; ptr.delete(e.pointerId);
    if (p.role === 'bekle' && I.on && e.timeStamp - p.t < TAP_MS && p.far < TAP_PX) I.tap = true;
    if (p.hold) I.hold = keys.up || false;
    if (p === mover) { mover = null; I.move = 0; I.stick = null; for (const q of ptr.values()) if (q.role === 'bekle') { q.x0 = q.x; q.y0 = q.y; } }
  }
  const press = (el, dn, un) => { el.addEventListener('pointerdown', e => { if (I.onFirst) I.onFirst(); e.preventDefault(); e.stopPropagation(); el.classList.add('basili'); dn(e); }); const r = e => { el.classList.remove('basili'); if (un) un(e); }; el.addEventListener('pointerup', r); el.addEventListener('pointercancel', r); el.addEventListener('pointerleave', r); };

  I.init = (stage, btn) => {
    stage.addEventListener('pointerdown', down, { passive: false }); window.addEventListener('pointermove', move, { passive: false }); window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
    // iOS: kaydırma, büyütme ve uzun basma menüsü oyunu bölmesin
    stage.addEventListener('touchstart', e => { if (I.on && e.cancelable && !(e.target.closest && e.target.closest('.kaydir,button'))) e.preventDefault(); }, { passive: false }); stage.addEventListener('touchmove', e => { if (I.on && e.cancelable) e.preventDefault(); }, { passive: false }); ['gesturestart', 'contextmenu', 'selectstart', 'dblclick'].forEach(n => document.addEventListener(n, e => { if (I.on) e.preventDefault(); }));
    press(btn.dis, () => { if (I.on) I.tap = true; }); press(btn.zip, () => { if (I.on) { I.jump = true; I.hold = true; } }, () => { I.hold = false; }); press(btn.genc, () => { if (I.on) I.power = true; });
    const K = { ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'up', KeyW: 'up', Space: 'tap', KeyJ: 'tap', KeyX: 'tap', KeyE: 'pw', ShiftLeft: 'pw' };
    window.addEventListener('keydown', e => { const k = K[e.code]; if (!k || !I.on) return; if (I.onFirst) I.onFirst(); e.preventDefault(); if (e.repeat) return; keys[k] = true; if (k === 'up') { I.jump = true; I.hold = true; } if (k === 'tap') I.tap = true; if (k === 'pw') I.power = true; if (k === 'l' || k === 'r') I.move = (keys.r ? 1 : 0) - (keys.l ? 1 : 0); });
    window.addEventListener('keyup', e => { const k = K[e.code]; if (!k) return; keys[k] = false; if (k === 'up') I.hold = false; if ((k === 'l' || k === 'r') && !mover) I.move = (keys.r ? 1 : 0) - (keys.l ? 1 : 0); });
  };
  I.clear = () => { ptr.clear(); mover = null; I.move = 0; I.tap = I.jump = I.hold = I.power = false; I.stick = null; Object.keys(keys).forEach(k => { keys[k] = false; }); };
  // Tek seferlik basışları bir simülasyon adımından sonra temizle
  I.consume = () => { I.tap = false; I.jump = false; I.power = false; };
})(window.DD = window.DD || {});
