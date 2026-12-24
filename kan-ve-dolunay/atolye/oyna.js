/* Geliştirme sayfası: seçeneklerle sahne kurar, elle ya da botla oynatır. window.DENE seçenekleri, window.oynat(liste) adımları işler. */
window.hazir = (async () => {
  const D = window.DENE || {}, C = KD.C, A = KD.Ana, O = KD.O, DV = KD.Dovus, B = KD.B, G = KD.Girdi, V = KD.Varlik;
  if (!C.kur(document.getElementById('c'))) return 'webgl2 yok';
  C.golgeKur(1024); KD.Kal.kur(); C.dGolgeKur(2048, 80); await V.dunya(); await V.klipler();
  for (const b of KD.Bolge.liste) b.sahip = D.sahip === undefined ? 2 : D.sahip; KD.Bolge.boya(); KD.Gok.gece(D.gece === undefined ? 0 : D.gece);
  for (const k of D.kar || []) await V.karakter(k);
  for (const y of D.yapi || []) {
    await V.yapi(y.ad, y.o || { adet: 200 }); for (const k of y.koy || []) V.koy(y.ad, ...k);
    if (y.sac) { const r = KD.M.RNG(y.sac[4] || 1); for (let i = 0; i < y.sac[0]; i++) { const a = r() * 6.28, d = Math.sqrt(r()) * y.sac[3]; V.koy(y.ad, y.sac[1] + Math.cos(a) * d, y.sac[2] + Math.sin(a) * d, r() * 6.28, 0.8 + r() * 0.5, 0.85 + r() * 0.3, -0.1); } }
  }
  if (D.yerler) { for (const y of D.yerler) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = `js/45-yer-${y}.js`; s.onload = ok; s.onerror = () => no(new Error('yok: ' + s.src)); document.body.appendChild(s); }); await V.yerlestir(); }
  const boy = () => { C.boyut(innerWidth, innerHeight, D.oran || Math.min(devicePixelRatio, 1.8), 0); G.yerlesim(innerWidth, innerHeight); }; addEventListener('resize', boy); boy(); G.kur(document.getElementById('kat')); G.acik = true;
  KD.Savas.kur(); O.kur(D.taraf || 1); O.koy(...(D.yer || [-60, 150, Math.PI])); KD.Kam.sifirla(D.yaw || 0); O.acikGuc = D.guc === undefined ? 2 : D.guc; O.ozel = D.ozel || 0; Object.assign(KD.YOL, D.yol || {});
  for (const b of D.birim || []) B.dogur(b[0], b[1], b[2], Object.assign({ yon: Math.atan2(O.x - b[1], O.z - b[2]) }, b[3]));
  if (D.savas) { KD.Savas.yeniOyun(O.taraf); for (const id of D.benim || []) KD.Bolge.id[id].sahip = O.taraf; KD.Bolge.boya(); KD.Savas.uygula(); KD.Savas.acik = true; KD.Savas.ilkKisa = !!D.ilkKisa; if (D.guc !== undefined) O.acikGuc = D.guc; }
  if (D.lider) { O.koy(D.lider.x, D.lider.z + 10, Math.PI); KD.Lider.basla({ taraf: 3 - O.taraf, x: D.lider.x, z: D.lider.z, arena: [D.lider.x, D.lider.z, 22], sutun: [[12, 12], [-12, 12], [12, -12], [-12, -12]].map(q => ({ x: D.lider.x + q[0], z: D.lider.z + q[1] })), can: D.lider.can }); }
  const LG = window.OLAY = []; for (const e of ['vurus', 'olum', 'sersem', 'hasarAldi', 'tamZamani', 'bitiris', 'guc', 'ulti', 'kalkan', 'kalkanKir', 'dustu', 'kalkti', 'beyaz', 'savur', 'bolgeyeGir', 'nobetDustu', 'muhurKirildi', 'tasBasla', 'dalga', 'komutanGeldi', 'uyandirHazir', 'uyandir', 'bolgeAlindi', 'bolgeDustu', 'akin', 'seviye', 'kartlar', 'kartSecildi', 'yoldasGeldi', 'liderBasla', 'liderHamle', 'liderFaz', 'liderYenildi', 'ulumaKesildi', 'sutunYikildi']) KD.on(e, d => { if (LG.length < 4000) LG.push([G.zaman().toFixed(2), e, d && (d.ad || d.id || (d.b && d.b.t ? d.b.t.id : '') || ''), d && d.hasar ? Math.round(d.hasar) : '', d && d.oldu ? 'OLDU' : ''].join(' ')); });
  const KP = { suzul: 'suzul', yarasa: 'yarasa' };
  A.sistemler.push({
    adim: (dt, w) => { O.adim(dt); DV.adim(dt, w); B.adim(w); KD.Lider.adim(w); KD.Bolge.guncelle(dt); KD.Savas.adim(dt, w); if (D.oyku) KD.Oyku.adim(dt); },
    ciz: (a, dt) => {
      O.ciz(a, dt); B.ciz(a, dt); KD.Isik.guncelle(O.cx, O.cy, O.cz, dt); const dv = DV.yakin < 14 && O.durum !== 'suzul' && O.durum !== 'yarasa'; KD.Kam.kip_(KP[O.durum] || (O.dort && O.hiz > 6 ? 'dortnal' : dv ? 'dovus' : O.depar ? 'kosu' : 'kesif'), dv ? 0.6 : 0.45); C.gMerkez = { x: O.cx, y: O.cy + 1, z: O.cz };
      KD.Kam.guncelle(dt, { x: O.cx, y: O.cy, z: O.cz, hiz: O.hiz, yonK: O.hiz > 0.5 && !dv ? O.cyon : null, havada: !O.yerde, donus: O.dort ? 60 : O.depar ? 55 : O.durum === 'yarasa' ? 75 : 45 }, dv && DV.hedef ? { x: DV.hedef.x, z: DV.hedef.z } : null);
    } });
  const bas = (a, v) => { const b = G.tus[a]; if (v && !b.basili) { b.basili = true; b.bas = G.zaman(); b.sure = 0; } else if (!v && b.basili) { b.basili = false; b.birak = G.zaman(); } };
  let kc = 0; const adim = () => { A.adim(1 / 60); if (++kc % (D.seyrek || 1) === 0) for (const s of A.sistemler) if (s.ciz) s.ciz(1, (D.seyrek || 1) / 60); };
  const canli = () => B.liste.filter(b => !b.olu && b.taraf !== O.taraf).length;
  // bot: yaklaşır, basılı tutar, beyazda kaçar (usta: kaçma payı 0..1)
  const bot = (sn, izle, usta) => {
    const L = []; let kacacak = null, kac = 0;
    for (let i = 0; i < sn * 60; i++) {
      let t = null; for (const s of DV.isaretler) if (s.kahraman && s.kalan < 0.16 && s.kalan > 0.02 && DV.icinde(s, O.x, O.z, 0.4)) t = s;
      if (t && t.b !== kacacak) { kacacak = t.b; if (Math.random() < (usta === undefined ? 1 : usta)) kac = 4; } if (!t) kacacak = null; bas('kac', kac > 0); kac--;
      const h = DV.hedefSec(30, true); if (h && DV.yakin > 3) { const a = Math.atan2(h.x - O.x, h.z - O.z), y = KD.Kam.yaw; G.x = Math.cos(y) * Math.sin(a) - Math.sin(y) * Math.cos(a); G.y = -Math.sin(y) * Math.sin(a) - Math.cos(y) * Math.cos(a); G.buyuk = 1; G.itme = 40; } else G.x = G.y = G.buyuk = 0;
      bas('saldir', DV.yakin < 6); if (D.gucsuz !== 1) { bas('guc1', DV.yakin < 7 && i % 40 < 4); bas('guc2', DV.yakin < 7 && i % 60 < 4); bas('ulti', i % 50 < 4); } adim();
      if (izle && i % (izle * 60) === 0) L.push((KD.Lider.u ? `LIDER ${(KD.Lider.u.can / KD.Lider.u.canM * 100).toFixed(0)}% f${KD.Lider.faz} ${KD.Lider.u.durum} ` : '') + `t${(i / 60).toFixed(0)} ${O.durum} can ${O.can.toFixed(0)}/${O.canM} ozel ${O.ozel.toFixed(0)} dusman ${canli()} yakin ${DV.yakin.toFixed(1)}`);
      if (!canli() || (KD.Lider.u && KD.Lider.u.durum === 'yenik')) { L.push(`BITTI ${(i / 60).toFixed(1)} sn can ${O.can.toFixed(0)} dusme ${DV.dusSay || 0} tam ${DV.tamSay || 0} bitiris ${DV.bitSay || 0}`); break; }
    } A.ciz(1, 1 / 60); return L; };
  // öykü botu: ipuçlarına ve hedefe uyar, baştan sona oynar
  let ip = null; KD.on('ipucu', d => { ip = d; }); const YAZI = []; for (const e of ['ipucu', 'soz', 'serit', 'adKarti']) KD.on(e, d => { if (d) YAZI.push(`${G.zaman().toFixed(0)}s ${e}: ${d.kim ? d.kim + ': ' : ''}${d.metin || d.ad}${d.alt ? ' / ' + d.alt : ''}`); });
  const oykuBot = (sn, izle, usta, dur) => {
    const S = KD.Savas, OY = KD.Oyku, L = []; let kacacak = null, kac = 0, son = '', yz = YAZI.length, tk = 0, px = O.x, pz = O.z;
    const yuru = (x, z) => { const a = Math.atan2(x - O.x, z - O.z), y = KD.Kam.yaw; G.x = Math.cos(y) * Math.sin(a) - Math.sin(y) * Math.cos(a); G.y = -Math.sin(y) * Math.sin(a) - Math.cos(y) * Math.cos(a); G.buyuk = 1; G.itme = 56; };
    for (let i = 0; i < sn * 60; i++) {
      let t = null; for (const s of DV.isaretler) if (s.kahraman && s.kalan < 0.16 && s.kalan > 0.02 && DV.icinde(s, O.x, O.z, 0.4)) t = s; if (t && t !== kacacak) { kacacak = t; if (Math.random() < usta) kac = 4; } if (!t) kacacak = null; if (ip && ip.tus === 'kac' && i % 30 < 4) kac = 2; bas('kac', kac > 0); kac--;
      G.x = G.y = G.buyuk = G.itme = 0; let sal = false, zip = false; const h = DV.hedefSec(30, true), b = S.aktif, sv = b && b.sv;
      if (ip && ip.tus === 'saldir' && ip.metin === 'KALK') sal = true; else if (h && h.uyanik && Math.hypot(h.x - O.x, h.z - O.z) < 30 && O.durum !== 'suzul') { const d = Math.hypot(h.x - O.x, h.z - O.z); if (d > 2.8 + h.r) yuru(h.x, h.z); sal = d < 6 && i % 60 < 60 * (0.55 + 0.45 * usta); }
      else if (sv && sv.asama === 1) { for (let k = 0; k < 3; k++) if (sv.nobet[k] !== 2) { yuru(b.yer.nobet[k][0], b.yer.nobet[k][1]); break; } } else if (sv && sv.asama > 1) { if (Math.hypot(b.tx - O.x, b.tz - O.z) > 2.4) yuru(b.tx, b.tz); if (DV.dokunHazir) sal = true; }
      else if (S.hedefYer) { yuru(S.hedefYer.x, S.hedefYer.z); if (DV.dokunHazir) sal = true; } else if (O.taraf === 1 && !OY.bayrak.indi) yuru(0, -200); else if (O.taraf === 2 && !OY.bayrak.ilk && !b) yuru(-15, O.z > 303 ? 299 : 268); else if (!OY.is) { const e = OY.yonGoster(); if (e) yuru(e.tx, e.tz); }
      if (ip && ip.tus === 'zipla') zip = i % 34 < 26; if (O.durum === 'suzul') zip = true; if (O.durum === 'nisan') zip = O.nis < 21; const yol = Math.hypot(O.x - px, O.z - pz); if (i % 60 === 0) { tk = G.buyuk && yol < 1.5 ? tk + 1 : 0; px = O.x; pz = O.z; } if (tk > 2 && i % 60 < 20) zip = true; if (tk > 5) { tk = 0; const q = S.hedefYer || (b ? { x: b.tx, z: b.tz } : null); if (q) { const a = Math.atan2(q.x - O.x, q.z - O.z); O.koy(O.x + Math.sin(a) * 12, O.z + Math.cos(a) * 12, a); L.push('  (takildi, 12 m ileri kondu ' + O.x.toFixed(0) + ',' + O.z.toFixed(0) + ')'); } }
      bas('saldir', sal); bas('zipla', zip); if (O.acikGuc) { bas('guc1', (DV.yakin < 7 || (ip && ip.tus === 'guc1')) && i % 90 < 4); bas('guc2', (DV.yakin < 7 || (ip && ip.tus === 'guc2')) && i % 130 < 4); } bas('ulti', (DV.yakin < 9 || (ip && ip.tus === 'ulti')) && i % 50 < 4); adim(); if (S.secim && i % 40 === 0) S.secim.sec(Math.floor(Math.random() * S.secim.liste.length));
      while (yz < YAZI.length) L.push('  ' + YAZI[yz++]); const a = `${sv ? b.id + ' ' + sv.asama : '-'} s${S.sayi()} sev${S.seviye}`; if (a !== son || (izle && i % (izle * 60) === 0)) { son = a; L.push(`t${G.zaman().toFixed(0)} [${a}] ${O.durum} can ${O.can.toFixed(0)}/${O.canM} oz ${O.ozel.toFixed(0)} d${canli()} y${B.liste.filter(b => b.yoldas && !b.olu).length} (${O.x.toFixed(0)},${O.y.toFixed(0)},${O.z.toFixed(0)}) dus ${DV.dusSay || 0}${KD.Lider.u ? ' LIDER ' + (KD.Lider.u.can / KD.Lider.u.canM * 100).toFixed(0) + '% f' + KD.Lider.faz : ''}`); }
      if (OY.bitti) { L.push('OYUN BITTI ' + (S.sn / 60).toFixed(1) + ' dk, dusme ' + (DV.dusSay || 0) + ', seviye ' + S.seviye); break; } if (dur && S.sayi() >= dur) { L.push('DUR s=' + dur); break; } }
    A.ciz(1, 1 / 60); return L; };
  // savaş botu: bölgeyi alana kadar nöbetlere koşar, dövüşür, taşa dokunur
  const savasBot = (id, sn, izle, usta) => {
    const S = KD.Savas, b = KD.Bolge.id[id], L = [], yuru = (x, z) => { const a = Math.atan2(x - O.x, z - O.z), y = KD.Kam.yaw; G.x = Math.cos(y) * Math.sin(a) - Math.sin(y) * Math.cos(a); G.y = -Math.sin(y) * Math.sin(a) - Math.cos(y) * Math.cos(a); G.buyuk = 1; G.itme = 56; }; let son = '';
    if (Math.hypot(O.x - b.tx, O.z - b.tz) > 120) { const a = Math.atan2(-b.tx, -b.tz); O.koy(b.tx + Math.sin(a) * 90, b.tz + Math.cos(a) * 90, a + Math.PI); }
    let kacacak = null, kac = 0; for (let i = 0; i < sn * 60; i++) {
      let t = null; for (const s of DV.isaretler) if (s.kahraman && s.kalan < 0.16 && s.kalan > 0.02 && DV.icinde(s, O.x, O.z, 0.4)) t = s; if (t && t.b !== kacacak) { kacacak = t.b; if (Math.random() < usta) kac = 4; } if (!t) kacacak = null; bas('kac', kac > 0); kac--;
      const sv = b.sv, h = DV.hedefSec(26, true); G.x = G.y = G.buyuk = G.itme = 0; let sal = false; if (h && (h.uyanik || DV.yakin < 20) && Math.hypot(h.x - O.x, h.z - O.z) < 26) { const d = Math.hypot(h.x - O.x, h.z - O.z); if (d > 3) yuru(h.x, h.z); sal = d < 6 && i % 60 < 60 * (0.55 + 0.45 * usta); } else if (sv && sv.asama === 1) { for (let k = 0; k < 3; k++) if (sv.nobet[k] !== 2) { yuru(b.yer.nobet[k][0], b.yer.nobet[k][1]); break; } } else { const d = Math.hypot(b.tx - O.x, b.tz - O.z); if (d > 2.6) yuru(b.tx, b.tz); if (DV.dokunHazir) sal = true; }
      bas('saldir', sal); if (O.acikGuc) { bas('guc1', DV.yakin < 7 && i % 90 < 4); bas('guc2', DV.yakin < 7 && i % 130 < 4); } bas('ulti', DV.yakin < 9 && i % 50 < 4); adim(); if (S.secim && i % 30 === 0) S.secim.sec(0);
      const a = sv ? `${sv.asama}:${sv.nobet.join('')}:${sv.dalga}:${Math.round(sv.dolum * 100)}` : '-'; if (a !== son || (izle && i % (izle * 60) === 0)) { son = a; L.push(`t${(i / 60).toFixed(0)} [${a}] ${O.durum} can ${O.can.toFixed(0)}/${O.canM} ozel ${O.ozel.toFixed(0)} dusman ${canli()} yoldas ${B.liste.filter(b => b.yoldas && !b.olu).length} (${O.x.toFixed(0)},${O.z.toFixed(0)}) dus ${DV.dusSay || 0} tam ${DV.tamSay || 0} bit ${DV.bitSay || 0}`); }
      if (b.sahip === O.taraf && i > 60 && !KD.Bolge.dalga) { L.push(`ALINDI ${(i / 60).toFixed(0)} sn, seviye ${S.seviye} tp ${S.tp.toFixed(0)} s ${S.sayi()}`); break; } }
    A.ciz(1, 1 / 60); return L; };
  if (D.oyku) { KD.Kayit.d = KD.Kayit.tamam(null); KD.Savas.yeniOyun(O.taraf); KD.Oyku.basla(); }
  window.oynat = (l, izle) => { if (l.oyku) return oykuBot(l.oyku, l.izle, l.usta === undefined ? 0.6 : l.usta, l.dur); if (l.savas) return savasBot(l.savas, l.sn || 240, l.izle, l.usta === undefined ? 0.6 : l.usta);
    if (l.bot) return bot(l.bot, l.izle, l.usta); const L = [];
    for (const [n, g] of l) { G.x = g.x || 0; G.y = g.y || 0; G.buyuk = Math.hypot(G.x, G.y); G.itme = G.buyuk * 56; for (const a in G.tus) bas(a, !!g[a]); for (let i = 0; i < n; i++) { adim(); if (izle && i % izle === 0) L.push([O.durum, O.x.toFixed(1), O.y.toFixed(1), O.z.toFixed(1), O.hiz.toFixed(1)].join(' ')); } }
    A.ciz(1, 1 / 60); return L; };
  // süre ölçümü: sn boyunca bot oynar, benzetim ve çizim hazırlığı kaç ms
  window.olc = sn => { const say = {}, sar = (o, ad, et) => { const f = o[ad]; o[ad] = function () { const t = performance.now(), r = f.apply(this, arguments); say[et] = (say[et] || 0) + performance.now() - t; return r; }; }; sar(O, 'adim', 'oyuncu adim'); sar(DV, 'adim', 'dovus adim'); sar(B, 'adim', 'birim adim'); sar(KD.Savas, 'adim', 'savas adim'); sar(O, 'ciz', 'oyuncu ciz'); sar(B, 'ciz', 'birim ciz'); sar(KD.Kam, 'guncelle', 'kamera'); sar(KD.Arazi, 'guncelle', 'arazi'); sar(KD.Ot, 'guncelle', 'ot'); sar(KD.Yapi, 'guncelle', 'yapi'); sar(KD.Kal, 'guncelle', 'kalabalik'); sar(C, 'ciz', 'three ciz'); const n = sn * 60, t0 = performance.now(); for (let i = 0; i < n; i++) { const h = DV.hedefSec(30, true); G.buyuk = h && DV.yakin > 3 ? 1 : 0; G.y = G.buyuk; bas('saldir', DV.yakin < 6 && i % 50 < 30); A.adim(1 / 60); A.ciz(1, 1 / 60); } const T = performance.now() - t0; const L = Object.entries(say).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + (v / n).toFixed(3)); L.unshift('toplam ' + (T / n).toFixed(2) + ' ms/kare, birim ' + B.liste.length + ' ' + JSON.stringify(C.sayac)); return L; };
  // serbest kamera: x, y (mutlak kot), z, yaw, pitch, fov
  window.bak = (x, y, z, yaw, pitch, fov) => { const k = C.kam; k.clearViewOffset(); k.position.set(x, y, z); k.rotation.set(pitch || 0, yaw || 0, 0, 'YXZ'); k.fov = fov || 60; k.updateProjectionMatrix(); k.updateMatrixWorld(); KD.U.uGoz.value.copy(k.position); C.gMerkez = { x, y, z }; KD.Isik.guncelle(x, y, z, 1); KD.Arazi.guncelle(k); KD.Ot.guncelle(k); KD.Yapi.guncelle(k); C.dGolgeYenile(x - Math.sin(yaw || 0) * 30, z - Math.cos(yaw || 0) * 30, true); KD.Kal.guncelle(k); C.ciz(); return JSON.stringify(C.sayac); };
  if (!D.elle) A.basla(); return 'tamam';
})();
