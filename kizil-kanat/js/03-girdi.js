/* Girdi: sol başparmak yüzen çubuk, sağ başparmak düğmeler ve bakış. Bütün dokunuşlar tek katmandan geçer, düğmeleri kendimiz buluruz; HUD yalnız resimlerini çizer.
   Klavye ve fare de çalışır (bilgisayarda denemek için).
   HER ADIM OKUNUR
     KK.Girdi.x .y           sol çubuk -1..1 (y yukarı +); ölü bölge, eksene yapışma, hassasiyet ve ters dikey uygulanmış
     .alev .hiz .fren        basılı mı (ALEV, HIZ, DUR)
     .vur(ad)                yeni basıldı mı: 'top' 'kukre' 'pence' 'takla' -> bir kez true döner; basış 0.2 sn bekler, dolumun son anında basılan boşa gitmez
     .bakX .bakY             sağ parmağın bu adımda çevirdiği bakış (radyan, kamera okur); .bakiyor: parmak basılı
   HUD İÇİN
     .TUS [{ ad, x, y, r, cx, cy, basili, acik }]   ad: alev top hiz dur pence kukre. x y r: sağ alt GÜVENLİ köşeden css px (solak ise sol alttan); cx cy: sahnedeki yeri. 'yerlesim' olayında tazelenir
     .tus[ad]                aynı nesneler ada göre; .goster(ad, acik) görünmeyen düğme basılmaz (pence, kukre)
     .cubuk                  null ya da { ox, oy, kx, ky, r } taban, topuzun tabandan uzaklığı, halkanın yarıçapı (css px)
   OYUN İÇİN
     .ac(true|false)         oyun başlayınca aç, menüde ve filmde kapat (kapanınca her şey bırakılır). Kapalıyken x = y = 0
     .bot = { x, y, alev, hiz, fren, top, takla, pence, kukre, bakX, bakY }   denemelerde oyuncunun yerine geçer (top, takla, pence, kukre bir kez okunur ve silinir)
   OLAYLAR  'cubuk' (doğdu ya da kalktı)  'yerlesim'  'tus' {ad, basili}  'dokun' {x, y} boş yere kısa dokunuş  'duraklat' (P, Esc) */
(function (KK) {
  'use strict';
  const M = KK.M, D2 = Math.PI / 180, web = typeof document !== 'undefined';
  const AYAR = {
    cubuk: 56, olu: .08, yapis: 10,      // halkanın yarıçapı (px), ölü bölge, eksene yapışma (derece)
    takla: .18, bekle: .2,               // HIZ'a bundan kısa basış takla sayılır; basışın beklediği süre
    bakX: .53, bakY: .30,                // bakış: piksel başına derece
    pay: 10, kal: 24,                    // düğmenin çevresindeki dokunma payı; basılı parmak bu kadar taşsa da düğmede kalır
    kenar: 24,                           // telefonun kendi hareketlerine ayrılan kenar
    // sağ alt güvenli köşeden uzaklık ve yarıçap (css px): ALEV başparmağın doğal yerinde, ötekiler onun çevresindeki yayda
    yer: { alev: [104, 92, 44], hiz: [188, 58, 30], top: [181, 137, 30], kukre: [113, 183, 26], dur: [52, 161, 26], pence: [246, 111, 28] },
  };
  const G = KK.Girdi = { AYAR, x: 0, y: 0, alev: false, hiz: false, fren: false, bakX: 0, bakY: 0, bakiyor: false, acik: false, solak: false, cubuk: null, bot: null, TUS: [], tus: {}, u: 1, W: 852, H: 393, parmak: 0, dokunuldu: false };
  for (const ad in AYAR.yer) { const y = AYAR.yer[ad], b = { ad, x: y[0], y: y[1], r: y[2], cx: 0, cy: 0, basili: false, acik: ad !== 'pence' && ad !== 'kukre', n: 0, t: 0 }; G.TUS.push(b); G.tus[ad] = b; }
  const T = G.tus, bekler = { top: 0, kukre: 0, pence: 0, takla: 0 }, par = new Map(), kl = {}; let kx = 0, ky = 0, hamX = 0, hamY = 0, cub = null, klHiz = 0, olcer = null, pay = [0, 0, 0, 0];

  G.vur = ad => { if (bekler[ad] > 0) { bekler[ad] = 0; return true; } return false; };
  G.bas = ad => { bekler[ad] = AYAR.bekle; };
  G.goster = (ad, ac) => { const b = T[ad]; if (!b || b.acik === !!ac) return; b.acik = !!ac; if (!ac) { b.basili = false; b.n = 0; for (const p of par.values()) if (p.on) p.on.delete(b); } KK.yay('yerlesim', G); };

  // ---- yerleşim: güvenli paylar ölçülür, küçük ekranda düğmeler az küçülür. Yalnız ekran ya da ayar değişince çağrılır ----
  G.yerlesim = () => {
    const E = KK.Ekran, W = G.W = E ? E.w : G.W, H = G.H = E ? E.h : G.H, s = KK.Ayar ? !!KK.Ayar.solak : G.solak, u = G.u = M.clamp(Math.min(H / 372, W / 700), .84, 1.18); G.solak = s;
    if (web && E) { if (!olcer) { olcer = document.createElement('i'); olcer.style.cssText = 'position:absolute;visibility:hidden;pointer-events:none;width:0;height:0;padding:var(--gu,0px) var(--gs,0px) var(--ga,0px) var(--gl,0px)'; E.kok.appendChild(olcer); } const c = getComputedStyle(olcer); pay = [c.paddingTop, c.paddingRight, c.paddingBottom, c.paddingLeft].map(v => parseFloat(v) || 0); }
    for (const b of G.TUS) { const y = AYAR.yer[b.ad]; b.r = Math.round(y[2] * u); b.x = Math.max(Math.round(y[0] * u), b.r + AYAR.kenar); b.y = Math.max(Math.round(y[1] * u), b.r + AYAR.kenar); b.cx = s ? pay[3] + b.x : W - pay[1] - b.x; b.cy = H - pay[2] - b.y; }
    G.pay = pay; KK.yay('yerlesim', G);
  };

  // ---- düğmeler ----
  const bas = (b, p, kaydi) => { p.on.add(b); if (b.n++ === 0) { b.basili = true; b.t = p.t; if (b.ad === 'top' || b.ad === 'pence' || b.ad === 'kukre') G.bas(b.ad); KK.yay('tus', b); } };
  // nasil: 'kalk' parmak kalktı, 'kay' öteki düğmeye kaydı, 'iptal' telefon dokunuşu elimizden aldı
  const birak = (b, p, nasil) => { p.on.delete(b); if (b.n > 0 && --b.n === 0) { b.basili = false; if (b.ad === 'hiz' && nasil === 'kalk' && p.t - b.t < AYAR.takla * 1000) G.bas('takla'); KK.yay('tus', b); } };
  const bul = (x, y) => { let e = null, m = 1e9; for (const b of G.TUS) { if (!b.acik) continue; const d = Math.hypot(x - b.cx, y - b.cy) - b.r; if (d < AYAR.pay && d < m) { m = d; e = b; } } return e; };
  // basılı parmak kayınca: yeni düğmenin içine giren ona da basar, eskisinden iyice çıkan onu bırakır. Boşluğa taşan parmak düğmesinde kalır (oyuncu ekrana bakıyor, parmağına değil)
  const kaydir = p => { let var1 = false; for (const b of G.TUS) if (b.acik && Math.hypot(p.x - b.cx, p.y - b.cy) < b.r + (p.on.has(b) ? AYAR.kal : 0)) var1 = true; if (!var1) return;
    for (const b of G.TUS) { if (!b.acik) continue; const d = Math.hypot(p.x - b.cx, p.y - b.cy), on = p.on.has(b); if (!on && d < b.r - (b.ad === 'top' || b.ad === 'pence' || b.ad === 'kukre' ? 6 : 0)) bas(b, p, true); else if (on && d > b.r + AYAR.kal) birak(b, p, 'kay'); } };

  // ---- çubuk ---- kenar payı telefonun kendi hareketleri içindir (geri, bildirim). Sahne çevriliyken telefonun tepesine gelen kenarda böyle bir hareket yoktur, başparmak da çoğu elde tam oraya konar
  const sol = () => KK.Ekran && KK.Ekran.don === 1 ? 4 : AYAR.kenar, sag = () => KK.Ekran && KK.Ekran.don === -1 ? 4 : AYAR.kenar;
  const kenarda = (x, y) => x < sol() || x > G.W - sag() || y > G.H - 8 || y < 4;
  const cubukta = (x, y) => (G.solak ? x > G.W * .5 : x < G.W * .5) && !kenarda(x, y);
  const cubukAl = p => { p.rol = 'cubuk'; cub = G.cubuk = { ox: p.x, oy: p.y, kx: 0, ky: 0, r: AYAR.cubuk }; kx = ky = 0; KK.yay('cubuk', cub); };
  const cubukHes = p => {
    const R = AYAR.cubuk / Math.pow(M.clamp(KK.Ayar && KK.Ayar.hassas || 1, .5, 2), .65); let dx = p.x - cub.ox, dy = p.y - cub.oy, d = Math.hypot(dx, dy);
    if (d > R) { const k = (d - R) / d; cub.ox += dx * k; cub.oy += dy * k; dx = p.x - cub.ox; dy = p.y - cub.oy; d = R; } // taban parmağı geriden izler: geri dönüş hep hemen karşılık bulur
    cub.kx = dx / R * AYAR.cubuk; cub.ky = dy / R * AYAR.cubuk;
    // ekranın kenarına yakın doğan çubukta o yana yer kalmaz: orada tam sapma daha kısa yolda dolar
    const yer = (b, k) => M.clamp(b - k, 22, R), sx = dx < 0 ? yer(cub.ox, 6) : yer(G.W - cub.ox, 6), sy = dy < 0 ? yer(cub.oy, 6) : yer(G.H - cub.oy, 10); let x = M.clamp(dx / sx, -1, 1), y = M.clamp(-dy / sy, -1, 1); const m = Math.min(1, Math.hypot(x, y)); if (m < AYAR.olu) { kx = ky = 0; return; }
    // eksene yapışma: yana çekilen çubuk az yukarı kaysa da dümdüz döndürür
    let a = Math.atan2(Math.abs(y), Math.abs(x)) / D2; const s = AYAR.yapis; a = M.clamp((a - s) / (90 - 2 * s), 0, 1) * 90 * D2; const g = Math.min(1, (m - AYAR.olu) / (1 - AYAR.olu - .04)); kx = Math.sign(x) * Math.cos(a) * g; ky = Math.sign(y) * Math.sin(a) * g;
  };
  const cubukBirak = () => { cub = G.cubuk = null; kx = ky = 0; KK.yay('cubuk', null); };

  G.sifirla = () => { for (const p of par.values()) if (p.on) p.on.clear(); par.clear(); for (const b of G.TUS) { if (b.basili) { b.basili = false; b.n = 0; KK.yay('tus', b); } b.n = 0; } for (const a in bekler) bekler[a] = 0; for (const k in kl) kl[k] = 0; klHiz = 0; kx = ky = hamX = hamY = 0; G.x = G.y = G.bakX = G.bakY = 0; G.alev = G.hiz = G.fren = G.bakiyor = false; if (cub) cubukBirak(); };
  G.ac = d => { d = d !== false; if (d === G.acik) return; G.acik = d; G.sifirla(); if (d) G.yerlesim(); };

  // ---- dinleyiciler ----
  G.kur = el => {
    if (!web || G.kuruldu) return; G.kuruldu = true; el = el || KK.Ekran.kok; const nokta = KK.Ekran.nokta, bizim = e => { const t = e.target; return t === el || t.id === 'c' || t.id === 'kat' || t.id === 'arayuz'; }, avuc = e => e.pointerType === 'touch' && Math.max(e.width || 0, e.height || 0) > 170 /* avuç içi; geniş basan başparmak (110-130) parmaktır, düğmeye inen hiç elenmez */, an = e => e.timeStamp || performance.now();
    el.addEventListener('pointerdown', e => {
      if (!G.acik || !bizim(e) || e.pointerType === 'mouse' && e.button !== 0) return; const [x, y] = nokta(e); if (avuc(e) && !bul(x, y)) return; if (par.has(e.pointerId)) son(e, 'iptal'); const p = { x, y, x0: x, y0: y, t: an(e), t0: an(e), rol: 'bak', on: new Set(), kaydi: false }; try { el.setPointerCapture(e.pointerId); } catch (_) { /* parmak çoktan kalkmış */ }
      par.set(e.pointerId, p); G.parmak = Math.max(G.parmak, par.size); G.dokunuldu = true; const b = bul(x, y); if (b) { p.rol = 'tus'; bas(b, p); } else if (!cub && e.pointerType !== 'mouse' && cubukta(x, y)) cubukAl(p); }, { passive: true });
    addEventListener('pointermove', e => {
      let p = par.get(e.pointerId); if (!p) { // oyun açılmadan konmuş ya da kenardan içeri giren parmak: çubuk ondan doğar
        if (!G.acik || e.pointerType !== 'touch' || cub || avuc(e) || !bizim(e)) return; const [x, y] = nokta(e); if (bul(x, y) || !cubukta(x, y)) return; p = { x, y, x0: x, y0: y, t: an(e), t0: an(e), rol: 'cubuk', on: new Set(), kaydi: false }; par.set(e.pointerId, p); cubukAl(p); return; }
      const [x, y] = nokta(e), dx = x - p.x, dy = y - p.y; p.x = x; p.y = y; p.t = an(e); if (p.rol === 'cubuk') { if (cub) cubukHes(p); } else if (p.rol === 'tus') kaydir(p); else { if (!p.kaydi && Math.hypot(x - p.x0, y - p.y0) > 6) p.kaydi = true; if (p.kaydi) { const k = D2 * Math.pow(KK.Ayar && KK.Ayar.hassas || 1, .5); hamX += dx * AYAR.bakX * k; hamY -= dy * AYAR.bakY * k; } } }, { passive: true });
    const son = (e, nasil) => { const p = par.get(e.pointerId); if (!p) return; par.delete(e.pointerId); p.t = an(e); nasil = nasil || (e.type === 'pointerup' ? 'kalk' : 'iptal'); for (const b of [...p.on]) birak(b, p, nasil); if (p.rol === 'cubuk') cubukBirak(); else if (p.rol === 'bak' && nasil === 'kalk' && !p.kaydi && p.t - p.t0 < 280) KK.yay('dokun', { x: p.x, y: p.y }); };
    addEventListener('pointerup', son); addEventListener('pointercancel', son); el.addEventListener('lostpointercapture', son);
    // iPhone'da kenardan kaydırma parmağın kalktığını hiç haber vermeyebilir: ekrandaki parmak bizimkilerden azsa en eskileri çoktan kalkmıştır, yoksa ejderha kendi kendine döner
    el.addEventListener('touchstart', e => { let f = par.size - e.touches.length; if (f < 1) return; for (const id of [...par.keys()]) if (f-- > 0) son({ pointerId: id, type: 'pointercancel' }); const p = [...par.values()].pop(); if (p && p.rol === 'bak' && !cub && cubukta(p.x, p.y)) cubukAl(p); }, { passive: true });
    el.addEventListener('touchend', e => { if (!e.touches.length && par.size) for (const [id, p] of [...par]) if (performance.now() - p.t > 60) son({ pointerId: id, type: 'pointercancel' }); }, { passive: true });
    for (const a of ['touchstart', 'touchmove']) el.addEventListener(a, e => { if (G.acik && e.cancelable && bizim(e)) e.preventDefault(); }, { passive: false }); el.addEventListener('contextmenu', e => e.preventDefault());
    // klavye
    const TK = { Space: 'alev', ShiftLeft: 'hiz', ShiftRight: 'hiz', KeyC: 'fren', KeyF: 'top', KeyE: 'pence', KeyQ: 'kukre' };
    addEventListener('keydown', e => { if (!G.acik || e.repeat || /^(INPUT|TEXTAREA|SELECT)$/.test((e.target || {}).tagName || '')) return; if (e.code === 'KeyP' || e.code === 'Escape') { KK.yay('duraklat'); return; } const a = TK[e.code]; kl[a || e.code] = 1; if (a === 'hiz') klHiz = an(e); else if (a === 'top' || a === 'pence' || a === 'kukre') G.bas(a); if (a || /^Arrow/.test(e.code)) e.preventDefault(); });
    addEventListener('keyup', e => { const a = TK[e.code]; if (a === 'hiz' && kl.hiz && an(e) - klHiz < AYAR.takla * 1000) G.bas('takla'); kl[a || e.code] = 0; });
    addEventListener('blur', () => G.sifirla()); document.addEventListener('visibilitychange', () => { if (document.hidden) G.sifirla(); }); KK.on('ekran', o => { if (o && o.dondu) G.sifirla(); G.yerlesim(); }); KK.on('ayar', () => G.yerlesim()); G.yerlesim();
  };

  // ---- her adımın başında ----
  let tx = 0, ty = 0; // klavye yumuşatması
  G.adim = dt => {
    if (!G.acik && (par.size || cub)) G.sifirla(); for (const a in bekler) if (bekler[a] > 0) bekler[a] = Math.max(0, bekler[a] - dt);
    const b = G.bot; if (b) { G.x = M.clamp(b.x || 0, -1, 1); G.y = M.clamp(b.y || 0, -1, 1); G.alev = !!b.alev; G.hiz = !!b.hiz; G.fren = !!b.fren; G.bakX = b.bakX || 0; G.bakY = b.bakY || 0; G.bakiyor = !!(b.bakX || b.bakY || b.bakiyor); for (const a in bekler) if (b[a]) { G.bas(a); b[a] = false; } return; }
    const kxx = (kl.KeyD || kl.ArrowRight ? 1 : 0) - (kl.KeyA || kl.ArrowLeft ? 1 : 0), kyy = (kl.KeyW || kl.ArrowUp ? 1 : 0) - (kl.KeyS || kl.ArrowDown ? 1 : 0), l = kxx && kyy ? .7071 : 1; tx = M.damp(tx, kxx * l, 11, dt); ty = M.damp(ty, kyy * l, 11, dt); if (!kxx && Math.abs(tx) < .01) tx = 0; if (!kyy && Math.abs(ty) < .01) ty = 0;
    G.x = M.clamp(kx + tx, -1, 1); G.y = M.clamp(ky + ty, -1, 1); if (KK.Ayar && KK.Ayar.ters) G.y = -G.y; G.alev = T.alev.basili || !!kl.alev; G.hiz = T.hiz.basili || !!kl.hiz; G.fren = T.dur.basili || !!kl.fren;
    G.bakX = hamX; G.bakY = hamY; hamX = hamY = 0; let bk = false; for (const p of par.values()) if (p.rol === 'bak' && p.kaydi) bk = true; G.bakiyor = bk;
  };
  if (web && KK.Ekran) G.kur();
})(window.KK);
