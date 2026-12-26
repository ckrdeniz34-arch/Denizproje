/* Bölüm sonu düşmanları. Şimdilik biri: "Ejder Kıran", iç kalenin damındaki dev balista. Yeni patron = TUR tablosuna yeni satır ({ kur, basla, adim, sil }).
   KK.Patron.kur({ tur, x, y, z, yon, ust, destek }) yerine koyar (uykuda)   .basla() dövüşü açar   .adim(dt, w)   .temizle()   .durum null | { ad, can, azami, evre, acik }
   ust: üstünde durduğu yapı hedefi (KK.Dusman.yapiKoy'un döndürdüğü); ölünce damı çöker.   destek: ikinci evrede uyanan grup (avludaki mancınıklar)
   Olaylar: patronBasladi  patronEvre {evre}  patronAcildi  patronOldu {x,y,z}  zincirTakildi  zincirKoptu {nasil: 'hiz'|'takla'|'sure'} */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, D = KK.Dusman, O = KK.Oyuncu, R = S.rast, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);
  const A = {
    ejderkiran: {
      ad: 'Ejder Kıran', can: 820, evre2: .5, r: 5.2, menzil: 520, don: 1.15, // en yakın sınırı yoktur: dibinde asılı kalana da açılır ve atar (yoksa kepenk hiç açılmıyor, dövüş ilerlemiyordu)
      // [birinci, ikinci evre]: kepenk kapalı kurulma, açılma, nişan, atıştan sonra açık kalma, tayfa yanınca sersemleme (sn)
      kapali: [2.4, 2.0], acilma: [.5, .4], nisan: [2.2, 1.7], acik: [1.5, 1.2], sersem: 3.8, kilit: .26,
      hiz: 128, sapma: [.6, .004], yelpaze: 7 * Math.PI / 180, civata: ['dev', 'yelpaze'],
      cokus: 29.9, // dam çökünce balistanın enkazı bu kadar aşağıya, yıkıntının içindeki molozun üstüne düşer (m; iç kalenin yıkım izinden ölçüldü)
      nefes: 1.25, top: 1, tayfa: 45, pencere: .27, sabir: [55, 55], // pencere: bir açılışta alabileceği yaranın payı; sabir: bu kadar saniyeden sonra hasar yavaşça artar (ikinci sayı kadar sürede iki katına, en çok üç); vuramayan da takılıp kalmaz. nefes, top, tayfa: alevin ve topun hasar çarpanı; tayfası yanınca eklenen hasar
    },
    zincir: { sure: 2, cekim: 46, kopar: .4 },
  };
  const P = KK.Patron = { AYAR: A, TUR: {}, b: null, durum: null }, DU = { ad: '', can: 0, azami: 1, evre: 1, acik: false }, uc = { x: 0, y: 0, z: 0 }, onu = { x: 0, y: 0, z: 0 }, EV = { evre: 1 }, OE = { x: 0, y: 0, z: 0 }, ZE = { nasil: '' };
  const AP = { nisanY: 0, nisanE: 0, kur: 0, parla: 0, kepenk: 1 };

  /* ==================== Ejder Kıran ==================== */
  // durum: 0 uyku, 1 kapalı (kuruluyor), 2 açılıyor, 3 nişanda, 4 attı (açık), 5 sersem (açık), 6 yıkılıyor, 7 bitti
  P.TUR.ejderkiran = {
    kur(v) {
      const a = A.ejderkiran, b = { tur: 'ejderkiran', a, ad: a.ad, madde: 'makine', grup: 'patron', onem: 2.2, x: v.x, y: v.y, z: v.z, yon: v.yon || 0, ny: v.yon || 0, ne: .1, kur_: 0, kepenk: 1, parla: 0, can: a.can, azami: a.can, r: a.r, p: { x: v.x, y: v.y + 2.6, z: v.z }, durum: 0, t: 0, evre: 1, tayfa: [], tayfaT: 0, hx: 0, hy: 0, hz: 0, los: true, losT: 0, ipucu: 0, v0: v, ust: v.ust || null, destek: v.destek || null, atis: 0, sure: 0, bom: 0, duman: -1, alev: -1 };
      const id = KK.Arac.koy('ejderkiran', v.x, v.y, v.z, b.yon, { can: a.can, grup: 'patron', tayfa: true }); b.id = id >= 0 ? id : -1;
      b.canli = () => b.durum > 0 && b.durum < 6; b.kapali = () => b.kepenk > .6; b.nokta = p => { p.x = b.x; p.y = b.y + 2.6; p.z = b.z; };
      b.vur = (mk, x, y, z, tr) => {
        if (b.durum < 1 || b.durum > 5 || tr === 'yanma') return; const yetisti = tr === 'top' && b.durum === 1 && b.acildi && b.t < 1.5; /* açıkken atılan top yolda iken kepenk kapandıysa boşa gitmez */ if (!yetisti && (b.durum === 1 || b.kepenk > .6)) { if (S.t - (b.sekT || -9) > .18) { b.sekT = S.t; S.sektir(x, y, z); } if (!b.ipucu && tr === 'top') { b.ipucu = 1; if (KK.Hud.altyazi) KK.Hud.altyazi('Demir kepenkler kapalı. Nişan alırken açılıyorlar, o anı bekle.', 4); } return; }
        const k = mk * (tr === 'nefes' ? a.nefes : a.top) * (b.ofke ? .15 : 1); hasar(b, k, x, y, z, tr); if (tr === 'nefes' && !b.ofke && b.durum > 1 && b.durum < 5) { b.isi = (b.isi || 0) + mk; if (b.isi > 16) { b.isi = 0; sersemlet(b); } }
      }; return b;
    },
    basla(b) { b.durum = 1; b.t = -1; S.hedefEkle(b); KK.yay('patronBasladi', b); },
    adim(b, dt, w) {
      const a = b.a, e = b.evre - 1; b.t += w; if (b.durum > 0 && b.durum < 6 && !O.olu) b.sure += w; if (b.durum === 7) return; if (b.durum === 6) { yikilis(b, dt, w); return; }
      const u = ucAl(b), dx = O.p.x - u.x, dy = O.p.y - u.y, dz = O.p.z - u.z, d = uz3(dx, dy, dz), dur = O.olu || !S.acik || D.baris; b.losT -= w; if (b.losT <= 0) { b.losT = .3; b.los = d < a.menzil && S.gorur(u.x + dx / d * 5, u.y + dy / d * 5 + .5, u.z + dz / d * 5, O.p.x, O.p.y, O.p.z, b.ust && b.ust.yapi !== undefined ? b.ust.yapi : -1); }
      // ejderhanın varacağı yere ağır ağır döner; son anda kilitlenir
      S.onGor(d / a.hiz, onu); const T = uz3(onu.x - u.x, onu.y - u.y, onu.z - u.z) / a.hiz; S.onGor(T, onu); const hx = onu.x + b.hx - u.x, hy = onu.y + b.hy - u.y + .8 * T * T, hz = onu.z + b.hz - u.z, yo = Math.atan2(hx, -hz), eg = M.clamp(Math.atan2(hy, uz3(hx, 0, hz)), -.75, 1.35), kilit = b.durum === 3 && b.t > a.nisan[e] - a.kilit, h = a.don * w * (b.durum === 1 ? .6 : 1.4);
      if (b.durum !== 5 && !kilit) { b.ny += M.clamp(M.angDiff(b.ny, yo), -h, h); b.ne = M.yaklas(b.ne, eg, h); }
      const sap = Math.abs(M.angDiff(b.ny, yo)) + Math.abs(b.ne - eg); b.kepenk = M.yaklas(b.kepenk, b.durum === 1 ? 1 : 0, w / (b.durum === 1 ? .55 : a.acilma[e]));
      if (b.durum === 1) { b.parla = 0; b.kur_ = M.clamp(b.t / a.kapali[e], 0, 1); if (b.t > 0 && !b.kurS) { b.kurS = true; S.ses('balista_kur', b.x, b.y, b.z, 1.6, .6); } if (dur) { b.t = Math.min(b.t, .2); } else if (b.t >= a.kapali[e] && b.los && sap < 1.2) { b.durum = 2; b.t = 0; b.kurS = false; b.acildi = true; S.ses('demir_sek', b.x, b.y, b.z, 1.6, .55); KK.yay('patronAcildi', b); } }
      else if (b.durum === 2) { b.parla = .3; if (b.t >= a.acilma[e]) { b.durum = 3; b.t = 0; b.isi = 0; const s = (a.sapma[0] + d * a.sapma[1]) * (.4 + R()), q = R() * 6.283; b.hx = Math.cos(q) * s; b.hy = Math.sin(q) * s; b.hz = Math.sin(q + 1.3) * s; if (!b.atis) D.ilkIska(b, u, 13, 7); D.nisanSesi(b, .7); } }
      else if (b.durum === 3) {
        const s = M.clamp(b.t / a.nisan[e], 0, 1); b.parla = kilit ? 1 : .3 + .4 * s; if (dur) { b.durum = 4; b.t = 0; } S.tehdit(b.x, b.y + 2, b.z, .4 + .6 * s, a.nisan[e] - b.t + d / a.hiz, 'patron'); const n = e ? 3 : 1; if (!kilit) b.yel = Math.max(a.yelpaze, Math.atan(5.5 / Math.max(d, 8))); /* yakındakine yelpaze açılır: üçü birden saplanmasın, aralarından geçilebilsin */ for (let i = 0; i < n; i++) D.nisanCizgi(u, b.ny + (i - (n - 1) / 2) * b.yel, b.ne, d, s, kilit, 1.7);
        if (!b.los && !kilit && b.t > .8) { b.durum = 1; b.t = a.kapali[e] * .5; } else if (b.t >= a.nisan[e]) ates(b, u, e); }
      else if (b.durum === 4) { b.parla = 0; b.kur_ = 0; if (b.t >= (b.ofke ? .4 : a.acik[e])) kapan(b); }
      else if (b.durum === 5) { b.parla = 0; b.ne = M.yaklas(b.ne, -.15, w * .5); if (b.t >= a.sersem) { tayfaGel(b); kapan(b); } }
      AP.nisanY = M.angDiff(b.yon, b.ny); AP.nisanE = b.ne; AP.kur = b.kur_; AP.parla = b.parla; AP.kepenk = b.kepenk; if (b.id >= 0) KK.Arac.ayar(b.id, AP); zincirAdim(b, w);
    },
    sil(b) { S.hedefSil(b); if (b.duman >= 0) KK.Efekt.dumanSil(b.duman); if (b.alev >= 0) KK.Efekt.alevSil(b.alev); if (b.id >= 0) KK.Arac.sil(b.id); KK.Arac.zincirSil(0); },
  };
  const kapan = b => { b.durum = 1; b.t = 0; b.isi = 0; b.pen = 0; b.ofke = false; S.ses('demir_sek', b.x, b.y, b.z, 1.4, .48); };
  const ucAl = b => { const q = b.id >= 0 ? KK.Arac.durum(b.id) : null, u = q && q.uc; if (u && Math.abs(u[0] - b.x) < 20 && Math.abs(u[1] - b.y) < 20 && Math.abs(u[2] - b.z) < 20) { uc.x = u[0]; uc.y = u[1]; uc.z = u[2]; } else { uc.x = b.x + Math.sin(b.ny) * 6; uc.y = b.y + 4; uc.z = b.z - Math.cos(b.ny) * 6; } return uc; };
  const ates = (b, u, e) => {
    const a = b.a, n = e ? 3 : 1; for (let i = 0; i < n; i++) { const y = b.ny + (i - (n - 1) / 2) * (b.yel || a.yelpaze), c = Math.cos(b.ne), m = S.mermi(a.civata[e], u.x, u.y, u.z, Math.sin(y) * c * a.hiz, Math.sin(b.ne) * a.hiz, -Math.cos(y) * c * a.hiz); if (m && !e) { Z.m = m; Z.mt = m.no; } }
    if (b.id >= 0) KK.Arac.at(b.id); S.ses('dev_balista', b.x, b.y, b.z, 1.2); KK.Efekt.toz(u.x, u.y, u.z, 4); if (KK.Kamera.salla) KK.Kamera.salla(.4, b.x, b.y, b.z); b.durum = 4; b.t = 0; b.kur_ = 0; b.atis++; D.sonAtis = D.t;
  };
  // tayfa: yanınca balista sahipsiz kalır, biraz sonra delikten yenileri çıkar
  const tayfaYak = b => { const q = b.id >= 0 ? KK.Arac.durum(b.id) : null, L = q && q.tayfa; if (L) for (let i = 0; i < L.length; i++) KK.Kal.yak(L[i], false); for (const k of b.tayfa) if (k.var && !k.olu) KK.Dusman.yak(k.x, k.y + 1, k.z, 1); };
  const tayfaGel = b => { b.tayfa.length = 0; for (let i = 0; i < 3; i++) { const c = Math.cos(b.yon), s = Math.sin(b.yon), x = (i - 1) * 2.4, z = 3.4, k = D.birimKoy('tayfa', b.x + x * c - z * s, b.y, b.z + x * s + z * c, b.yon, null, 4); if (k) b.tayfa.push(k); } };
  const sersemlet = b => { const a = b.a; b.durum = 5; b.t = 0; b.kur_ = 0; tayfaYak(b); hasar(b, a.tayfa, b.x, b.y + 2, b.z, 'nefes'); S.ses('ciglik', b.x, b.y, b.z, 1); if (b.durum === 5 && b.ipucu < 2) { b.ipucu = 2; if (KK.Hud.altyazi) KK.Hud.altyazi('Tayfası yandı, balista sahipsiz. Çıkrığa vur!', 3); } };
  const hasar = (b, k, x, y, z, tr) => {
    const q = b.a.sabir; if (b.sure > q[0]) k *= Math.min(3, 1 + (b.sure - q[0]) / q[1]); b.can -= k; if (b.id >= 0) KK.Arac.hasar(b.id, Math.min(k, b.can > 1 ? k : 0), x, y, z, tr === 'nefes' ? 'ates' : 'top'); if (tr === 'top') { KK.Efekt.kivilcim(x, y, z, 20, 16); S.ses('ahsap_kir', x, y, z, 1); S.ses('demir_sek', x, y, z, .8, .8); }
    if (b.can <= 0) { ol(b); return; } b.pen = (b.pen || 0) + k; if (b.pen > b.azami * b.a.pencere && !b.ofke && b.durum > 1 && b.durum < 6) { /* bir açılışta ancak bu kadar yara alır: ağır yaralanınca öfkeyle hemen kilitlenip ateşler, sonra kepenklerini çarpar */ b.ofke = true; const n = b.a.nisan[b.evre - 1]; if (b.durum === 5) { tayfaGel(b); b.durum = 3; b.t = n - .95; } else if (b.durum < 4) { b.durum = 3; b.t = Math.max(b.t, n - .65); } if (KK.Kamera.salla) KK.Kamera.salla(.25, b.x, b.y, b.z); S.ses('demir_sek', b.x, b.y, b.z, 1.5, .7); }
    if (b.evre === 1 && b.can <= b.azami * b.a.evre2) { b.evre = 2; EV.evre = 2; if (b.destek) D.uyandir(b.destek); S.ses('boru', b.x, b.y, b.z, 1.2); if (KK.Hud.altyazi) KK.Hud.altyazi('Üç dev ok birden geliyor. Aralarından geç!', 3.5); KK.yay('patronEvre', EV); if (b.durum === 5) tayfaGel(b); if (b.durum > 1) kapan(b); b.t = -2.2; /* evre değişirken kapanır, soluklanır */ }
  };
  const ol = b => { b.can = 0; b.durum = 6; b.t = 0; b.bom = 0; koptu('sure'); S.hedefSil(b); S.sustur(); if (KK.Ana && KK.Ana.yavaslat) KK.Ana.yavaslat(.28, 1.5); if (b.id >= 0) KK.Arac.kir(b.id, b.x, b.y + 2, b.z, 1); S.ses('ahsap_kir', b.x, b.y, b.z, 1.4, .7); S.oldurdu('patron', b.x, b.y + 3, b.z, 'patron'); KK.Efekt.patla(b.x, b.y + 2, b.z, 2, 'ates'); KK.Efekt.sok(b.x, b.y + 2, b.z, 40); D.savur(b.x, b.y, b.z, 26, 16); };
  // üstünde durduğu kat çöker; kafes kulenin darağacında asılı kalır (yıkılmaz iç kalenin kendi yıkım izi: KK.Yapi.hasar 99999). Enkaz da katla birlikte iner: yoksa alevi ve dumanıyla boşlukta asılı kalıyordu
  P.damYik = b => { if (b.ust && b.ust.sag) D.yapiYik(b.ust); b.enkazY = Math.max(b.y - (b.a.cokus || 0), KK.Arazi.yuk(b.x, b.z)); if (b.id >= 0 && KK.Arac.dusur) KK.Arac.dusur(b.id, b.enkazY); oluKaldir(b); }; const oluKaldir = b => { if (b.ust && KK.Kal.kaldir) KK.Kal.kaldir(b.x, b.enkazY + 2, b.z, 18); }; // damdaki ölüler patlamanın altında kalır
  // çıkrık patlar, dam çöker: art arda patlamalar, sonra sessizlik
  const BOM = [.35, .7, 1.05, 1.5], yikilis = (b, dt, w) => {
    while (b.bom < BOM.length && b.t > BOM[b.bom]) { const i = b.bom++, q = i * 2.4 + 1; KK.Efekt.patla(b.x + Math.cos(q) * 5, b.y + (i % 2) * 3, b.z + Math.sin(q) * 5, 1 + i * .25, i % 2 ? 'tas' : 'ates'); S.ses(i % 2 ? 'tas_yikil' : 'patlama', b.x, b.y, b.z, .9, .85); if (KK.Kamera.salla) KK.Kamera.salla(.5, b.x, b.y, b.z); if (i === 2) { KK.Efekt.toz(b.x, b.y, b.z, 16); P.damYik(b); b.duman = KK.Efekt.duman(b.x, b.enkazY + 1, b.z, 4.5, 1); b.alev = KK.Efekt.alev(b.x, b.enkazY + 1, b.z, 2.6, 1); } }
    if (b.t > 2.4) { b.durum = 7; oluKaldir(b); OE.x = b.x; OE.y = b.y; OE.z = b.z; KK.yay('patronOldu', OE); }
  };

  /* ==================== zincir ==================== */
  // zincirli civata tutarsa ejderhayı kaleye çeker; HIZ ya da takla koparır
  const Z = P.zincir = { t: 0, m: null, mt: 0, hiz: 0, acik: false };
  P.zincirTak = () => { const b = P.b; if (O.olu /* bu vuruş öldürdüyse zincir de yazısı da yok */ || !b || b.durum > 5 || Z.t > 0) return; Z.t = A.zincir.sure; Z.hiz = 0; Z.m = null; O.baglan = b; S.ses('demir_sek', O.p.x, O.p.y, O.p.z, 1.3, .7); if (KK.Hud.altyazi) KK.Hud.altyazi('Zincir tuttu! Kanat düğmesine bas, kopar.', 2); KK.yay('zincirTakildi', b); };
  const koptu = nasil => { Z.m = null; if (Z.acik) { KK.Arac.zincirSil(0); Z.acik = false; } if (Z.t <= 0) return; Z.t = 0; O.baglan = null; S.ses('demir_sek', O.p.x, O.p.y, O.p.z, 1.3, 1.25); S.ses('ahsap_kir', O.p.x, O.p.y, O.p.z, .5, 1.3); KK.Efekt.kivilcim(O.p.x, O.p.y - 1, O.p.z, 14, 14); ZE.nasil = nasil; KK.yay('zincirKoptu', ZE); };
  const zincirAdim = (b, w) => {
    const u = uc; if (Z.t > 0) { Z.t -= w; const dx = u.x - O.p.x, dy = u.y - O.p.y, dz = u.z - O.p.z, L = uz3(dx, dy, dz) || 1; if (O.olu) { koptu('sure'); return; } if (KK.Girdi.hiz) Z.hiz += w; if (O.takla) { koptu('takla'); return; } if (Z.hiz > A.zincir.kopar) { koptu('hiz'); return; } if (Z.t <= 0) { Z.t = .001; koptu('sure'); return; } if (L > 26) { const k = A.zincir.cekim * w / L; S.it(dx * k, dy * k, dz * k); } KK.Arac.zincir(0, u.x, u.y, u.z, O.p.x + S.eks.u[0] * 1.1 + S.eks.f[0], O.p.y + S.eks.u[1] * 1.1 + S.eks.f[1], O.p.z + S.eks.u[2] * 1.1 + S.eks.f[2], 1.5); /* sırttan bağlanır: karından bağlanınca kanadın ardında kalıp görünmüyordu */ Z.acik = true; return; }
    const m = Z.m; if (m && m.canli && m.no === Z.mt && !m.sapli && m.t < 3) { KK.Arac.zincir(0, u.x, u.y, u.z, m.x, m.y, m.z, 3 + m.t * 4); Z.acik = true; } else if (Z.acik) { KK.Arac.zincirSil(0); Z.acik = false; Z.m = null; }
  };

  /* ==================== ortak ==================== */
  P.kur = v => { P.temizle(); const T = P.TUR[v.tur || 'ejderkiran']; P.b = T.kur(v); P.b.T = T; return P.b; };
  P.basla = () => { if (P.b && P.b.durum === 0) P.b.T.basla(P.b); };
  P.oldu = () => !!P.b && P.b.durum >= 7;
  P.adim = (dt, w) => { if (w === undefined) w = dt; const b = P.b; if (!b) { P.durum = null; return; } b.T.adim(b, dt, w); if (b.durum > 0 && b.durum < 7) { DU.ad = b.ad; DU.can = Math.max(0, b.can); DU.azami = b.azami; DU.evre = b.evre; DU.acik = b.durum > 1; P.durum = DU; } else P.durum = null; };
  P.birak = () => { koptu('sure'); O.baglan = null; }; // görev bırakıldı: zincir çözülür, balista yerinde durur
  P.temizle = () => { koptu('sure'); O.baglan = null; if (P.b) P.b.T.sil(P.b); P.b = null; P.durum = null; };
})(window.KK);
