/* Girdi: sol başparmak yüzen çubuk, sağ başparmak düğmeler ve bakış. Bütün dokunuşlar tek katmandan geçer, düğmeleri kendimiz buluruz.
   Klavye ve fare de çalışır (bilgisayarda denemek için). */
(function (KD) {
  'use strict';
  const G = KD.Girdi = { x: 0, y: 0, buyuk: 0, itme: 0, bakX: 0, bakY: 0, solak: false, bakHiz: 1, acik: false, kilit: false, cubuk: null, dokunuldu: 0 }, M = KD.M;
  // sağdan, alttan uzaklık (px) ve çap: dikey, yatay. Yatayda hepsi sağ alt köşeden 24-48 mm'lik yayın üstündedir; Duraklat sağ üst köşede, büyük güç 360 px'lik ekranda bile üst sıranın altında kalır
  const YER = { saldir: [70, 90, 84, 96, 80, 80], kac: [150, 64, 60, 178, 50, 58], zipla: [60, 182, 66, 66, 166, 62], guc1: [146, 142, 54, 180, 124, 54], guc2: [126, 212, 54, 152, 190, 54], ulti: [56, 266, 62, 97, 232, 60], duraklat: [32, -32, 44, 34, -34, 44] };
  G.tus = {}; for (const a in YER) G.tus[a] = { ad: a, cx: 0, cy: 0, r: 30, acik: a !== 'guc1' && a !== 'guc2' && a !== 'ulti', basili: false, bas: -9, birak: -9, sure: 0, acilma: 0 };
  let t = 0; G.zaman = () => t; const par = new Map();
  G.yerlesim = (W, H) => {
    G.W = W; G.H = H; const dik = H > W, u = G.u = dik ? M.clamp(Math.min(W / 390, H / 640), 0.86, 1.15) : M.clamp(H / 330, 0.8, 1.1); G.dik = dik;
    for (const a in YER) { const y = YER[a], o = dik ? 0 : 3, b = G.tus[a]; b.cx = W - y[o] * u; b.cy = y[o + 1] > 0 ? H - y[o + 1] * u : -y[o + 1] * u; b.r = y[o + 2] / 2 * u; if (G.solak && a !== 'duraklat') b.cx = W - b.cx; }
    G.durak = dik ? { x: 104 * u, y: H - 128 * u } : { x: 118 * u, y: H - 104 * u }; if (G.solak) G.durak.x = W - G.durak.x; KD.yay('yerlesim', G);
  };
  // kenar payı telefonun kendi hareketleri içindir (geri, ana ekran). Sahne çevriliyken telefonun tepesine gelen kenarda böyle bir hareket yoktur; başparmak da çoğu elde tam oraya konar: çubuk kenara kadar doğar
  const sol = () => KD.Ekran.don === 1 ? 4 : 24, sag = () => KD.Ekran.don === -1 ? 4 : 24;
  const cubukta = (x, y) => { const W = G.W, H = G.H, a = G.solak ? W - x : x, k = G.solak ? sag() : sol(); return G.dik ? a > k && a < W * 0.48 && y > H * 0.44 && y < H - 34 : a > k && a < W * 0.42 && y > H * 0.30 && y < H - 34; };
  const bul = (x, y) => { let e = null, m = 1e9; for (const a in G.tus) { const b = G.tus[a]; if (!b.acik) continue; const d = Math.hypot(x - b.cx, y - b.cy); if (d < b.r + 8 && d < m) { m = d; e = b; } } return e; };
  const bas = b => { if (t - b.acilma < 0.25 && b.ad === 'ulti') return; b.basili = true; b.bas = t; b.sure = 0; }, birak = b => { if (b.basili) { b.basili = false; b.birak = t; } };
  G.ac = (ad, ac) => { const b = G.tus[ad]; if (b.acik !== ac) { b.acik = ac; b.acilma = t; if (!ac) b.basili = false; KD.yay('tusAcildi', b); } };
  // bakış: yatay ekranda başparmağın rahat bir çekişi (resmin üçte biri, 4 cm) dünyayı 130-135 derece çevirir; yavaş çeken ince nişan alır, hızlı çeken yarım kat fazla döner, arası yumuşaktır (basamak olsaydı çekişin ortasında bakış sıçrardı)
  const bak = (dx, dy, dt) => { const hz = Math.hypot(dx, dy) / Math.max(dt, 0.004), k = (1 + 0.5 * M.smooth(G.dik ? 600 : 200, 1200, hz)) * G.bakHiz * Math.PI / 180; G.bakX += dx * (G.dik ? 0.42 : 0.43) * k; G.bakY += dy * (G.dik ? 0.26 : 0.28) * k; };
  const cubukHes = p => { // taban parmağı 56 px'ten geriden izler
    const c = G.cubuk; let dx = p.x - c.ox, dy = p.y - c.oy, d = Math.hypot(dx, dy); if (d > 56) { const k = (d - 56) / d; c.ox += dx * k; c.oy += dy * k; c.bx += dx * k; c.by += dy * k; dx = p.x - c.ox; dy = p.y - c.oy; d = 56; }
    c.kx = dx; c.ky = dy; G.itme = d; const m = d < 8 ? 0 : d < 30 ? 0.12 + (d - 8) / 22 * 0.33 : 0.62 + Math.min(1, (d - 30) / 18) * 0.38; G.buyuk = m; G.x = d > 0 ? dx / d * m : 0; G.y = d > 0 ? -dy / d * m : 0; };
  G.birakHepsi = () => { par.clear(); G.x = G.y = G.buyuk = G.itme = 0; G.cubuk = null; for (const a in G.tus) { const b = G.tus[a]; b.basili = b.kaydi = false; b.bas = b.birak = -9; } KD.yay('cubuk', null); };
  G.surdur = ad => { for (const p of par.values()) if (p.b && p.b.ad === ad) p.b.basili = true; }; // ders düğmeyi susturmuştu: parmak hâlâ üstündeyse basılı sayılır, yoksa kahraman oyuncu basarken durur
  G.kur = el => {
    const yer = KD.Ekran.nokta;
    const cubukAl = (p, x, y) => { p.rol = 'cubuk'; const bx = G.solak ? Math.min(x, G.W - 80) : Math.max(80, x), by = Math.min(G.H - 80, y); G.cubuk = { ox: x, oy: y, bx, by, kx: 0, ky: 0 }; G.kilit = false; KD.yay('cubuk', G.cubuk); };
    el.addEventListener('pointerdown', e => {
      if (!G.acik) return; const [x, y] = yer(e); if (e.pointerType === 'touch' && (Math.max(e.width || 0, e.height || 0) > 110)) return; try { el.setPointerCapture(e.pointerId); } catch (_) { } const p = { x, y, x0: x, y0: y, t0: t, son: e.timeStamp || performance.now(), rol: 'bak', b: null, kaydi: false }; const b = bul(x, y);
      if (b) { p.rol = 'tus'; p.b = b; if (b.ad === 'duraklat') p.rol = 'durak'; else bas(b); } else if (x < sol() || x > G.W - sag() || y > G.H - 34) return; else if (!G.cubuk && cubukta(x, y)) cubukAl(p, x, y);
      else if (t - G.dokunuldu < 0.3) KD.yay('ciftDokun', { x, y }); if (p.rol === 'bak') G.dokunuldu = t; par.set(e.pointerId, p); G.parmak = Math.max(G.parmak || 0, par.size); }, { passive: true });
    window.addEventListener('pointermove', e => { let p = par.get(e.pointerId); if (!p) { if (!G.acik || e.pointerType !== 'touch' || G.cubuk || Math.max(e.width || 0, e.height || 0) > 110) return; /* avuç içi değil */ const [x, y] = yer(e); if (bul(x, y) || !cubukta(x, y)) return; p = { x, y, x0: x, y0: y, t0: t, son: e.timeStamp || performance.now(), rol: 'cubuk', b: null, kaydi: false }; par.set(e.pointerId, p); cubukAl(p, x, y); return; } const [x, y] = yer(e), n = e.timeStamp || performance.now(), dt = (n - p.son) / 1000, dx = x - p.x, dy = y - p.y; p.x = x; p.y = y; p.son = n; if (p.rol === 'cubuk') cubukHes(p); else if (p.rol !== 'durak') { if (!p.kaydi && Math.hypot(x - p.x0, y - p.y0) > (p.rol === 'tus' ? 14 : 3)) { p.kaydi = true; p.b && (p.b.kaydi = true); } if (p.kaydi) { bak(dx, dy, dt); G.sonBak = t; } } }, { passive: true });
    const son = e => { const p = par.get(e.pointerId); if (!p) return; par.delete(e.pointerId); if (p.rol !== 'durak' && e.type === 'pointerup' && KD.O.sahne && KD.Kam.sahne && KD.Kam.st > 1.2 && t - p.t0 < 0.25 && Math.hypot(p.x - p.x0, p.y - p.y0) < 12) { if (p.b) { p.b.basili = false; p.b.bas = p.b.birak = -9; p.rol = 'bak'; } else if (p.rol === 'cubuk') KD.yay('dokun', { x: p.x, y: p.y }); } /* filmde düğmelerle çubuk görünmez: başparmağın altı da filmi geçer, o basış oyuna taşmaz. İlk saniyede hâlâ SALDIR'a basan geçmiş sayılmaz */ if (p.rol === 'cubuk') { if (G.kilitAdayi && e.type === 'pointerup') { G.kilit = true; } else G.kilit = false; G.cubuk = null; G.x = G.y = G.buyuk = G.itme = 0; KD.yay('cubuk', null); } else if (p.rol === 'tus') { birak(p.b); setTimeout(() => { p.b.kaydi = false; }, 0); } else if (p.rol === 'durak') { if (Math.hypot(p.x - p.x0, p.y - p.y0) < 10) KD.yay('duraklat'); } else if (!p.kaydi && t - p.t0 < 0.25) KD.yay('dokun', { x: p.x, y: p.y }); };
    window.addEventListener('pointerup', son); window.addEventListener('pointercancel', son); el.addEventListener('lostpointercapture', son);
    // iPhone'da kenardan kaydırma parmağın kalktığını hiç haber vermeyebilir: ekrandaki parmak bizimkilerden azsa en eskileri çoktan kalkmıştır, yoksa kahraman kendi kendine koşar
    el.addEventListener('touchstart', e => { let f = par.size - e.touches.length; if (f < 1) return; for (const id of [...par.keys()]) if (f-- > 0) son({ pointerId: id, type: 'pointercancel' }); const p = [...par.values()].pop(); if (p && p.rol === 'bak' && !G.cubuk && cubukta(p.x, p.y)) cubukAl(p, p.x, p.y); }, { passive: true });
    for (const a of ['touchstart', 'touchmove']) el.addEventListener(a, e => { if (G.acik && e.cancelable) e.preventDefault(); }, { passive: false }); el.addEventListener('contextmenu', e => e.preventDefault());
    const TK = { KeyJ: 'saldir', KeyK: 'kac', Space: 'zipla', KeyU: 'guc1', KeyI: 'guc2', KeyO: 'ulti' }, bz = {}; const yon = () => { const x = (bz.KeyD ? 1 : 0) - (bz.KeyA ? 1 : 0), y = (bz.KeyW ? 1 : 0) - (bz.KeyS ? 1 : 0), l = Math.hypot(x, y) || 1, m = x || y ? (bz.ShiftLeft ? 0.4 : 1) : 0; G.x = x / l * m; G.y = y / l * m; G.buyuk = m; G.itme = m * 56; };
    window.addEventListener('keydown', e => { if (!G.acik || e.repeat) return; if (e.code === 'Escape') KD.yay('duraklat'); const a = TK[e.code]; if (a) { if (G.tus[a].acik) bas(G.tus[a]); e.preventDefault(); } else { bz[e.code] = 1; yon(); } });
    window.addEventListener('keyup', e => { const a = TK[e.code]; if (a) birak(G.tus[a]); else { bz[e.code] = 0; if (G.acik) yon(); } }); window.addEventListener('blur', () => { for (const k in bz) bz[k] = 0; G.birakHepsi(); });
  };
  G.adim = dt => { t += dt; for (const a in G.tus) { const b = G.tus[a]; if (b.basili) b.sure += dt; } };
  // tamponlu basış: son 220 ms içinde basıldıysa bir kez doğru döner
  G.bastiMi = (ad, tampon) => { const b = G.tus[ad]; if (b.acik && t - b.bas < (tampon || 0.22)) { b.bas = -9; return true; } return false; };
  G.bakma = o => { o[0] = G.bakX; o[1] = G.bakY; G.bakX = G.bakY = 0; return o; };
})(window.KD);
