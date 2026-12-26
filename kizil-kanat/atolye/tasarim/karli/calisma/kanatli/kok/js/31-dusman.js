/* Düşmanlar ve canlılar: okçu mangaları, balistalar, mancınıklar, savaş kayıkları, köylüler, hayvanlar ve yapı hedefleri.
   Yerleşim veriden gelir: KK.Dusman.kur(liste) (biçimi 34-bolumler.js'in başında). Çizim KK.Kal / KK.Arac / KK.Yapi işidir; hiçbiri yokken de (id -1) mantık yürür.
   Görev yürütücüsü grupla konuşur:  sag(grup) kalan   toplam(grup)   yakin(grup, x,y,z) -> en yakın sağ hedef   uyandir(grup) / uyut(grup) makineler ve okçular susar   grupOldur(grup)   baris (true: kimse atmaz)   sus(sn) bu süre kimse yeni nişan almaz
   Savaş çekirdeği çağırır:  yak(x,y,z,r)  savur(x,y,z,r,güç)  kork(x,y,z,r,sn)  yakinVar(x,y,z,r)  tutulur(x,y,z,r)  yapiHedef(id)
   Adalet: aynı 1,5 saniyede en çok 2 balista ve 2 manga atar (jeton); yeni kavganın ilk atışı yakından ıskalar; manga kameranın arkasından atmaz.
   Olay: yapiDustu (yapı hedefi: { ad, tur, grup, p }) */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, O = KK.Oyuncu, B = S.bakis, R = S.rast, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z), TAU = Math.PI * 2;

  /* ==================== SAYILAR ==================== */
  const A = {
    okcu: { fark: 240, en: 20, uzak: 170, nisan: .9, yayil: .45, ara: [3.2, 4.4], hiz: 62, sapma: [2.8, .034], korku: 12 },
    // menzil, en yakın, çıkrık, nişan, son kilit (sn), doldurma, mermi hızı, dönüş (rad/sn), sapma [taban m, metre başına], yukarı/aşağı sınır
    balista: { menzil: 420, en: 13, kur: 1.2, nisan: 1, kilit: .2, doldur: 3.5, hiz: 120, don: 1.7, sapma: [.5, .0045], ust: 1.25, alt: -.6, can: 60, r: 2.3, mermi: 'civata' },
    kucuk: { menzil: 250, en: 11, kur: 1.3, nisan: 1.05, kilit: .22, doldur: 4.2, hiz: 105, don: 1.5, sapma: [.8, .007], ust: 1.2, alt: -.3, can: 50, r: 1.8, mermi: 'kucuk' },
    mancinik: { menzil: 540, en: 85, kur: 2.4, doldur: 5.2, hiz: 54, sapma: 9, can: 80, r: 3 },
    // can, yarıçap, hız, dönüş, kendi kendine yanmaya başladığı hasar payı ve hızı (can/sn), batma süresi
    kayik: { can: 120, r: 5.2, hiz: 5, don: .32, yan: .45, yanHiz: 11, bat: 9 }, gemi: { can: 600, r: 11, hiz: 3.5, don: .12, yan: .4, yanHiz: 14, bat: 16 },
    jeton: 1.5, yeniKavga: 22, yanSure: [1.6, 2.8], yat: 26, kos: 5.2, hayvanKos: 6,
  };
  // birimin durumları ve klipleri
  const DUR = 0, NIS = 1, AT = 2, KORK = 3, KOS = 4, YAN = 5, UCUS = 6, OL = 7, TUT = 8, KLIP = ['dur', 'nisan', 'at', 'kork', 'kos', 'yan', 'ucus', 'ol', 'tut'];
  const HAYVAN = { koyun: 'Koyun', inek: 'İnek', at: 'At', geyik: 'Geyik' };
  const D = KK.Dusman = { AYAR: A, birimler: [], mangalar: [], makineler: [], kayiklar: [], ucanlar: [], yapilar: [], baris: false, yavas: 1, say: { asker: 0, sivil: 0, hayvan: 0, ev: 0, kayik: 0, atis: 0 }, sonAtis: -99, t: 0 };
  let t = 0, no = 0; const onu = { x: 0, y: 0, z: 0 }, dizi = [0, 0, 0], yr = { x: 0, y: 0, z: 0, yon: 0, yx: 0, yy: 0, yz: 0, yyon: 0 };
  // ayağın bastığı yer: toprak ya da (y verilirse) üstünde durulan yapı (teras, avlu)
  const yer = (x, z, y) => { const a = KK.Arazi.yuk(x, z); if (y === undefined || !KK.Yapi.zemin) return a; const b = KK.Yapi.zemin(x, z, y); return b > a ? b : a; }, suY = (x, z, y) => y > 9 ? 0 : KK.Su.yuk(x, z), yonu = (dx, dz) => Math.atan2(dx, -dz), sayi = v => v !== undefined && v !== null && v >= 0 ? v : -1;
  const onde = (x, y, z) => (x - B.gx) * B.bx + (y - B.gy) * B.by + (z - B.gz) * B.bz > -8; // kameranın önünde mi
  const jeton = { bal: [-9, -9], man: [-9, -9] };
  const jetonAl = D.jeton = ad => { const L = jeton[ad]; for (let i = 0; i < 2; i++) if (t - L[i] >= A.jeton * D.yavas) { L[i] = t; return true; } return false; }; D.jetonlar = jeton;
  const atisOldu = () => { D.sonAtis = t; D.say.atis++; };
  // haritanın görme kuralı: D.gor(k) false derse manga ya da makine ejderhayı görmez (Sisli Liman'ın sisi, js/36-liman.js). Tanımlı değilse herkes görür
  const gor = k => !D.gor || D.gor(k);
  D.sus = sn => { jeton.bal[0] = jeton.bal[1] = jeton.man[0] = jeton.man[1] = t + sn - A.jeton * D.yavas; };

  /* ==================== birimler ==================== */
  // yer: 0 serbest zemin, 1 sur çizgisi, 2 kule başı, 3 kayık güvertesi, 4 makine başı. isci: işini KK.Arac yürütür (tayfa). oto: KK.Kal'ın sürüsünde kendi yaşar (hayvan)
  const BR = D.birimler, P1 = { x: 0, y: 0, z: 0, yon: 0 }, P2 = { yon: 0, hedef: { x: 0, y: 0, z: 0 } }, P3 = { hedef: null };
  for (let i = 0; i < 400; i++) {
    const b = { no: i, var: false, id: -1, tur: '', ad: '', x: 0, y: 0, z: 0, yon: 0, vx: 0, vy: 0, vz: 0, durum: DUR, t: 0, sure: 0, klip: '', olu: true, gitti: true, yanik: 0, m: null, yer: 0, evx: 0, evz: 0, hx: 0, hz: 0, kos: 0, x0: 0, z0: 0, x1: 0, z1: 0, tas: null, tx: 0, ty: 0, tz: 0, atis: -1, grup: null, sivil: false, hayvan: false, isci: false, oto: false };
    b.tutuldu = () => { coz(b); if (b.oto && b.id >= 0) { KK.Kal.sil(b.id); b.id = sayi(KK.Kal.koy(b.tur, b.x, b.y, b.z, b.yon)); b.oto = false; b.klip = ''; } durumla(b, TUT); if (b.m) mangaSay(b.m); }; b.tasindi = () => { b.y += .35; koy(b); }; // pençedekinin yeri gövdesinin ortasıdır; sürüden alınan artık sürünün değildir
    b.birakildi = (vx, vy, vz) => ucur(b, vx, vy, vz); b.yendi = () => { b.olu = true; D.say.hayvan++; birak(b); }; BR.push(b);
  }
  const koy = b => { if (b.id < 0) return; P1.x = b.x; P1.y = b.y; P1.z = b.z; P1.yon = b.yon; KK.Kal.ayar(b.id, P1); };
  const klip = (b, ad) => { if (b.klip === ad) return; b.klip = ad; if (b.id >= 0) KK.Kal.klip(b.id, ad); };
  const durumla = (b, d, sure, ad) => { b.durum = d; b.t = 0; b.sure = sure || 0; if (ad !== null && !((b.isci || b.oto) && d <= KOS)) klip(b, ad || KLIP[d]); };
  const birak = b => { if (b.id >= 0) KK.Kal.sil(b.id); b.id = -1; b.var = false; b.gitti = true; b.olu = true; b.m = null; b.tas = null; };
  const coz = b => { if (b.tas) { if (b.id >= 0) KK.Kal.bagla(b.id, -1); b.tas = null; } };
  const bosBirim = () => { for (let i = 0; i < BR.length; i++) if (!BR[i].var) return BR[i]; let e = -1, b = null; for (let i = 0; i < BR.length; i++) if (BR[i].durum === OL && BR[i].t > e) { e = BR[i].t; b = BR[i]; } if (b) birak(b); return b; }; // yer kalmadıysa en eski ölü gider
  const dogur = D.birimKoy = (tur, x, y, z, yon, m, kip, id, oto) => {
    const b = bosBirim(); if (!b) return null; b.var = true; b.gitti = b.olu = false; b.tur = tur; b.hayvan = tur in HAYVAN; b.sivil = tur === 'koylu' || tur === 'kadin'; b.ad = HAYVAN[tur] || (b.sivil ? 'Köylü' : 'Asker'); b.x = b.evx = x; b.y = y; b.z = b.evz = z; b.yon = yon || 0; b.vx = b.vy = b.vz = 0; b.yanik = 0; b.m = m || null; b.yer = kip || 0; b.tas = null; b.atis = -1; b.klip = ''; b.kos = b.hayvan ? A.hayvanKos : A.kos; b.grup = m ? m.grup : null;
    b.oto = !!oto; b.isci = id !== undefined && !oto; b.id = sayi(id !== undefined ? id : KK.Kal.koy(tur, x, y, z, b.yon)); durumla(b, DUR); return b;
  };
  const olduSay = b => { if (b.olu) return; b.olu = true; if (b.sivil) D.say.sivil++; else if (b.hayvan) D.say.hayvan++; else D.say.asker++; if (b.hayvan || b.sivil) S.ses(b.hayvan ? b.tur === 'geyik' ? 'at' : b.tur : 'ciglik', b.x, b.y, b.z, .7, .9 + R() * .3); else S.oldurdu('insan', b.x, b.y, b.z, b.grup); if (b.m) mangaSay(b.m); };
  const tutustur = b => { if (b.olu || b.durum === TUT) return; const kos = b.yer === 0 || b.yer === 4, a = R() * TAU; if (kos) coz(b); durumla(b, YAN, A.yanSure[0] + R() * (A.yanSure[1] - A.yanSure[0]), b.id >= 0 ? null : undefined); if (b.id >= 0) KK.Kal.yak(b.id, kos); b.hx = kos ? b.x + Math.cos(a) * 14 : b.x; b.hz = kos ? b.z + Math.sin(a) * 14 : b.z; olduSay(b); };
  const ucur = (b, vx, vy, vz) => { coz(b); durumla(b, UCUS, 0, b.id >= 0 ? null : undefined); b.vx = vx; b.vy = vy; b.vz = vz; if (b.id >= 0) KK.Kal.firlat(b.id, vx, vy, vz); if (!b.hayvan) olduSay(b); };
  // savaş çekirdeğinin soruları
  D.yak = (x, y, z, r) => { let n = 0; for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu) continue; const dx = b.x - x, dz = b.z - z, dy = b.y + .9 - y; if (dx * dx + dy * dy + dz * dz < r * r) { tutustur(b); n++; } } if (n || no % 4 === 0) korkut(x, y, z, A.okcu.korku + r * .5); return n; };
  D.savur = (x, y, z, r, g) => { for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu || b.durum === TUT) continue; const dx = b.x - x, dz = b.z - z, dy = b.y + .9 - y, d = uz3(dx, dy, dz); if (d > r) continue; const k = g * (1 - d / r * .65), h = Math.sqrt(dx * dx + dz * dz) || 1; if (d < r * .55) b.yanik = .8; ucur(b, dx / h * k * (.7 + R() * .5), k * (.55 + R() * .45) + 2.5, dz / h * k * (.7 + R() * .5)); if (b.hayvan) olduSay(b); } korkut(x, y, z, r + 14); };
  D.kork = (x, y, z, r, sn) => {
    const r2 = r * r; for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu || b.oto || b.durum >= YAN) continue; const dx = b.x - x, dy = b.y - y, dz = b.z - z; if (dx * dx + dy * dy + dz * dz < r2) { b.atis = -1; if (b.isci) { b.durum = KORK; b.t = 0; b.sure = sn; if (b.id >= 0) KK.Kal.klip(b.id, 'kork'); } else durumla(b, KORK, sn * (.8 + R() * .4)); } }
    for (let i = 0; i < D.mangalar.length; i++) { const m = D.mangalar[i]; if (m.durum !== 5 && uz3(m.x - x, m.y - y, m.z - z) < r) { m.durum = 1; m.bekle = Math.max(m.bekle, sn + 1); } } for (let i = 0; i < D.makineler.length; i++) { const k = D.makineler[i]; if (k.sag && uz3(k.x - x, k.y - y, k.z - z) < r) { k.durum = 1; k.t = -sn; k.kur = 0; } }
  };
  D.yakinVar = (x, y, z, r) => { for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu) continue; const dx = b.x - x, dz = b.z - z, dy = b.y + .9 - y; if (dx * dx + dy * dy + dz * dz < r * r) return true; } return false; };
  D.tutulur = (x, y, z, r) => { let en = null, es = r * r; for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu || b.durum >= YAN || b.yer === 3) continue; const dx = b.x - x, dy = b.y + .8 - y, dz = b.z - z; let d = dx * dx + dy * dy + dz * dz; if (b.hayvan) d *= .5; if (d < es) { es = d; en = b; } } return en; };
  // yakına ateş düştü: kaçış. Surda çizgi boyunca uzağa, köşeye sıkışan ve cesareti kırılan aşağı atlar
  const korkut = (x, y, z, r) => { const r2 = r * r; for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu || b.oto || b.isci || b.durum >= KORK) continue; const dx = b.x - x, dz = b.z - z, dy = b.y - y; if (dx * dx + dy * dy + dz * dz < r2) kac(b, x, z); } };
  const kac = (b, x, z) => {
    let dx = b.x - x, dz = b.z - z; const L = Math.sqrt(dx * dx + dz * dz) || 1; dx /= L; dz /= L; b.atis = -1;
    if (b.yer === 1) { const cx = b.x1 - b.x0, cz = b.z1 - b.z0, cl = Math.sqrt(cx * cx + cz * cz) || 1, s = (dx * cx + dz * cz) / cl, u = ((b.x - b.x0) * cx + (b.z - b.z0) * cz) / cl, kalan = s > 0 ? cl - u : u; if (kalan < 3 || R() < .2) { atla(b, x, z); return; } const git = Math.min(kalan - .5, 9 + R() * 8) * (s > 0 ? 1 : -1); b.hx = b.x + cx / cl * git; b.hz = b.z + cz / cl * git; }
    else if (b.yer === 2 || b.yer === 3) { if (R() < (b.yer === 3 ? .5 : .28)) atla(b, x, z); else durumla(b, KORK, 2 + R() * 1.5); return; }
    else if (b.yer === 4) { durumla(b, KORK, 1.6 + R()); return; }
    else { const a = (R() - .5) * 1.2, c = Math.cos(a), s = Math.sin(a), u = 14 + R() * 14; b.hx = b.x + (dx * c - dz * s) * u; b.hz = b.z + (dx * s + dz * c) * u; }
    durumla(b, KOS, 3 + R() * 2, b.hayvan || b.yer === 1 ? 'kos' : 'kac');
  };
  const atla = (b, x, z) => { let dx = b.x - x, dz = b.z - z; if (b.yer === 1) { const cx = b.x1 - b.x0, cz = b.z1 - b.z0, cl = Math.sqrt(cx * cx + cz * cz) || 1, s = R() < .5 ? 1 : -1; dx = -cz / cl * s; dz = cx / cl * s; } else { const L = Math.sqrt(dx * dx + dz * dz) || 1; dx /= L; dz /= L; } ucur(b, dx * 3.4, 3.2, dz * 3.4); };
  // duvara girmez: yapıya değen birim dışarı itilir, gideceği yer de duvar boyunca kayar. Değdiyse true
  const PK = { x: 0, y: 0, z: 0 }, IT = { x: 0, y: 0, z: 0 }, itis = (x, y, z, r) => { if (!KK.Yapi.carp) return 0; PK.x = x; PK.y = y + 1; PK.z = z; IT.x = IT.y = IT.z = 0; return KK.Yapi.carp(PK, r, IT) ? Math.sqrt(IT.x * IT.x + IT.z * IT.z) : 0; };
  const duvar = b => { const l = itis(b.x, b.y, b.z, .5); if (l < .04) return false; const nx = IT.x / l, nz = IT.z / l, u = (b.hx - b.x) * nx + (b.hz - b.z) * nz; b.x += IT.x; b.z += IT.z; if (u < 0) { b.hx -= nx * u; b.hz -= nz * u; } return true; };
  // gerçek gövdenin yeri: yanan ve uçan birimi KK.Kal yürütür
  const izle = b => { const q = KK.Kal.durum(b.id); if (!q) { b.id = -1; birak(b); return null; } b.x = q.x; b.y = q.y; b.z = q.z; b.yon = q.yon; return q; };
  const birimAdim = (b, w) => {
    b.t += w; const g = b.tas; if (g && b.durum < YAN) { const c = Math.cos(g.yon), s = Math.sin(g.yon); b.x = g.x + b.tx * c - b.tz * s; b.z = g.z + b.tx * s + b.tz * c; b.y = g.y + b.ty; }
    switch (b.durum) {
      case NIS:
        if ((no + b.no) % 4 === 0) { b.yon = M.dampAng(b.yon, yonu(O.p.x - b.x, O.p.z - b.z), 9, w * 4); if (b.id >= 0) { P2.yon = b.yon; P2.hedef.x = O.p.x; P2.hedef.y = O.p.y; P2.hedef.z = O.p.z; if (g) KK.Kal.ayar(b.id, HD); else KK.Kal.ayar(b.id, P2); } }
        if (b.atis >= 0) { b.atis -= w; if (b.atis < 0) { b.atis = -1; okAt(b); durumla(b, AT, .8); } } else if (b.t > 3) durumla(b, DUR); return;
      case AT: if (b.t > b.sure) { durumla(b, DUR); if (b.id >= 0) KK.Kal.ayar(b.id, P3); } return;
      case KORK: if (b.t > b.sure) durumla(b, DUR); return;
      case KOS: { const dx = b.hx - b.x, dz = b.hz - b.z, L = Math.sqrt(dx * dx + dz * dz); if (L < .4 || b.t > b.sure) { if (b.yer === 0 && !b.m) { b.evx = b.x; b.evz = b.z; } durumla(b, b.sivil && b.t > 2 ? KORK : DUR, 2); return; }
        const n = Math.min(b.kos * w, L), x = b.x + dx / L * n, z = b.z + dz / L * n; if (b.yer === 0) { const y = yer(x, z, b.y); if (y < suY(x, z, y) + .2 || Math.abs(y - b.y) > .9) { b.hx = b.x - dx; b.hz = b.z - dz; b.t += .4; return; } b.y = y; } b.x = x; b.z = z; if (b.yer === 0 && (no + b.no) % 8 === 0) duvar(b); b.yon = M.dampAng(b.yon, yonu(dx, dz), 10, w); koy(b); return; } // suya ve uçuruma koşmaz, geri döner
      case YAN:
        if (b.id >= 0) { const q = izle(b); if (q && (!q.canli || b.t > 6)) durumla(b, OL, 0, null); return; }
        { const dx = b.hx - b.x, dz = b.hz - b.z, L = Math.sqrt(dx * dx + dz * dz); if (L > .4) { const n = Math.min(b.kos * .85 * w, L); b.x += dx / L * n; b.z += dz / L * n; if (b.yer === 0 || b.yer === 4) b.y = Math.max(yer(b.x, b.z), b.y - 6 * w); } if (b.t > b.sure) durumla(b, OL); } return;
      case UCUS: {
        if (b.id >= 0) { const q = izle(b); if (!q) return; if (!q.havada && b.t > .15) { if (b.hayvan && !b.olu && q.canli) { b.yer = 0; b.m = null; durumla(b, KORK, 2); } else { olduSay(b); durumla(b, OL, 0, null); } } return; }
        b.vy -= 9.81 * w; b.x += b.vx * w; b.y += b.vy * w; b.z += b.vz * w; const ye = yer(b.x, b.z), su = suY(b.x, b.z, b.y); if (b.y > Math.max(ye, su)) return; if (su > ye + .4) { KK.Efekt.sicrat(b.x, b.z, 1, 0, 0); olduSay(b); birak(b); return; }
        b.y = ye; if (b.hayvan && !b.olu && b.vy > -9) { b.yer = 0; b.m = null; durumla(b, KORK, 2); } else { olduSay(b); durumla(b, OL); } return; }
      case OL: if ((no + b.no) % 30 === 0 && (b.t > A.yat && !onde(b.x, b.y, b.z) || b.t > A.yat * 3)) birak(b); return;
      case TUT: return;
      default: if (b.oto) { if ((no + b.no) % 10 === 0 && b.id >= 0) izle(b); } else if ((no + b.no * 7) % 80 === 0) bosluk(b);
    }
  };
  const HD = { hedef: P2.hedef };
  // boş duran canlı: hayvan otlar, köylü kaçar, yerinden ayrılan asker döner, ötekiler ejderhaya bakar
  const bosluk = b => {
    if (b.isci) return; const dx = O.p.x - b.x, dz = O.p.z - b.z, d = Math.sqrt(dx * dx + dz * dz);
    if (b.hayvan || b.sivil) { if (b.yer) return; if (d < 70 && O.p.y - b.y < 60 && !O.olu) { b.kos = b.hayvan ? A.hayvanKos : A.kos; kac(b, O.p.x, O.p.z); return; } if (R() < .25) { const x = b.evx + (R() - .5) * 12, z = b.evz + (R() - .5) * 12; if (yer(x, z) > suY(x, z) + .5) { b.kos = 1.3; b.hx = x; b.hz = z; durumla(b, KOS, 6, 'yuru'); } } return; }
    if (b.yer < 2 && Math.abs(b.x - b.evx) + Math.abs(b.z - b.evz) > 2.5) { b.kos = A.kos * .7; b.hx = b.evx; b.hz = b.evz; durumla(b, KOS, 14, 'kos'); return; } b.kos = A.kos;
    if (d < 260 && !b.tas) { b.yon = yonu(dx, dz); koy(b); if (d < 200) klip(b, 'bak'); } else klip(b, 'dur');
  };

  /* ==================== okçu mangaları ==================== */
  // durum: 0 uyuyor, 1 uyanık, 2 nişanda, 5 bitti
  const mangaSay = m => { let n = 0; for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m === m && b.var && !b.olu && b.durum !== TUT) n++; } m.sag = n; if (!n) m.durum = 5; };
  const mangaKur = D.mangaKur = v => {
    const n = v.n || 8, m = { ad: 'Okçular', tur: 'insan', madde: 'insan', grup: v.grup || null, onem: v.onem || .6, sayilmaz: !!v.sayilmaz, x: v.x, y: v.y, z: v.z, p: { x: v.x, y: v.y + 1.2, z: v.z }, r: 3, can: n, azami: n, birim: [], sag: 0, durum: 0, t: 0, bekle: 1 + R(), ilk: true, sonAtis: -99, tas: v.tas || null, no: D.mangalar.length, uyanik: false, ust: null, engel: v.yapiNo === undefined ? -1 : v.yapiNo };
    for (let i = 0; i < n; i++) { const k = n > 1 ? i / (n - 1) : .5, yon = v.yon || 0; let x = v.x, y = v.y, z = v.z, kip = 0;
      if (v.durak) { const q = v.durak[Math.floor(i * v.durak.length / n) % v.durak.length]; x = q.x + (i >= v.durak.length ? .9 : 0); y = q.y; z = q.z; kip = v.hat ? 1 : 2; } else if (v.hat) { x = M.lerp(v.hat[0], v.hat[2], k); z = M.lerp(v.hat[1], v.hat[3], k); kip = 1; } else if (v.kule) { x += Math.cos(k * TAU) * v.kule; z += Math.sin(k * TAU) * v.kule; kip = 2; } else if (v.tas) kip = 3; else { const s = (k - .5) * n * 1.7, a = (i % 2) * 1.8; x += s * Math.cos(yon) - a * Math.sin(yon); z += s * Math.sin(yon) + a * Math.cos(yon); y = yer(x, z, v.y); if (itis(x, y, z, .55) > .04) { const u = yer(x, z, y + 5); if (u > y + .5) y = u; else { x += IT.x * 1.15; z += IT.z * 1.15; y = yer(x, z, v.y); } } } /* merdivende basamağın üstüne, duvarda dışarı */
      const b = dogur(v.birim || (kip === 0 && i % 4 === 3 ? 'mizrakci' : kip === 1 && n > 6 && i === n >> 1 ? 'yuzbasi' : 'okcu'), x, y, z, yon, m, kip); if (!b) break; if (v.hat) { b.x0 = v.hat[0]; b.z0 = v.hat[1]; b.x1 = v.hat[2]; b.z1 = v.hat[3]; }
      if (v.tas) { const g = v.tas; if (g.id >= 0 && KK.Arac.yer(g.id, 'okcu', i, yr)) { b.tx = yr.yx; b.ty = yr.yy; b.tz = yr.yz; if (b.id >= 0) KK.Kal.bagla(b.id, g.id, yr.yx, yr.yy, yr.yz, yr.yyon); } else { b.tx = (i % 2 ? 1 : -1) * .9; b.ty = 1.1; b.tz = -2.2 + i * 1.3; if (b.id >= 0 && g.id >= 0) KK.Kal.bagla(b.id, g.id, b.tx, b.ty, b.tz, 0); } b.tas = g; }
      m.birim.push(b); }
    m.canli = () => m.sag > 0; m.vur = (mk, x, y, z, tr) => { if (tr === 'nefes') D.yak(x, y, z, 5); }; // topluluk kendisi yanmaz, içindekiler yanar
    m.nokta = p => { let x = 0, y = 0, z = 0, k = 0, e = null, es = 1e9; for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m !== m || !b.var || b.olu || b.durum === TUT) continue; const d = (b.x - p.x) * (b.x - p.x) + (b.z - p.z) * (b.z - p.z); x += b.x; y += b.y; z += b.z; k++; if (d < es) { es = d; e = b; } } if (!k) return; m.x = x / k; m.y = y / k; m.z = z / k; m.can = k; p.x = e.x * .6 + m.x * .4; p.y = e.y + 1; p.z = e.z * .6 + m.z * .4; };
    mangaSay(m); D.mangalar.push(m); S.hedefEkle(m); return m;
  };
  const atabilir = m => { let k = 0; for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m === m && b.var && !b.olu && b.durum <= AT && b.tur !== 'mizrakci') k++; } return k > 0 && gor(m) && onde(m.x, m.y, m.z) && S.gorur(m.x, m.y + 2, m.z, O.p.x, O.p.y, O.p.z, m.engel); };
  const mangaAdim = (m, w) => {
    if (m.durum === 5) return; m.t += w; m.bekle -= w; if ((no + m.no) % 6) return; m.nokta(m.p); if (D.baris || m.uyku || O.olu || !S.acik) { if (m.durum > 1) m.durum = 1; return; }
    const a = A.okcu, d = uz3(O.p.x - m.x, O.p.y - m.y, O.p.z - m.z);
    if (m.durum === 0) { if ((d < a.fark || m.uyanik) && gor(m) && S.gorur(m.x, m.y + 1.8, m.z, O.p.x, O.p.y, O.p.z, m.engel)) { m.durum = 1; m.bekle = Math.max(m.bekle, .8 + R()); m.uyanik = true; } return; }
    if (m.durum === 2 && m.t < a.nisan * .85 && !gor(m)) { for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m === m && b.var && b.durum === NIS) { b.atis = -1; durumla(b, DUR); } } m.durum = 1; m.bekle = .7; return; }
    if (m.durum === 2) { if (m.t > a.nisan + a.yayil + .2) { m.durum = 1; m.ilk = false; m.sonAtis = t; m.bekle = (a.ara[0] + R() * (a.ara[1] - a.ara[0])) * D.yavas; atisOldu(); } return; }
    if (m.bekle > 0 || d < a.en || d > a.uzak) return; if (!atabilir(m)) { m.bekle = .5; return; } if (!jetonAl('man')) { m.bekle = .3 + R() * .4; return; }
    if (t - m.sonAtis > A.yeniKavga) m.ilk = true; m.durum = 2; m.t = 0; S.ses('gicirti', m.x, m.y, m.z, .6, 1.3); for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m === m && b.var && !b.olu && b.durum <= AT && b.tur !== 'mizrakci') { durumla(b, NIS); b.atis = a.nisan + R() * a.yayil; } }
  };
  // ok: ejderhanın varacağı yere, havada kavis çizerek. İlk yaylım önünden geçer
  const okAt = b => {
    const a = A.okcu; let x = b.x, y = b.y + 1.55, z = b.z; if (b.id >= 0) { dizi[0] = x; dizi[1] = y; dizi[2] = z; KK.Kal.uc(b.id, dizi); if (Math.abs(dizi[0] - x) + Math.abs(dizi[1] - y) + Math.abs(dizi[2] - z) < 6) { x = dizi[0]; y = dizi[1]; z = dizi[2]; } }
    let T = uz3(O.p.x - x, O.p.y - y, O.p.z - z) / a.hiz; S.onGor(T, onu); const d = uz3(onu.x - x, onu.y - y, onu.z - z), ilk = b.m && b.m.ilk, s = (a.sapma[0] + d * a.sapma[1]) * (ilk ? 1.4 : 1); T = Math.max(.1, d / a.hiz); S.onGor(T, onu);
    let ex = (R() + R() - 1) * s * 1.7, ey = (R() + R() - 1) * s * 1.1, ez = (R() + R() - 1) * s * 1.7; if (ilk) { const L = uz3(O.v.x, 0, O.v.z) || 1; ex += O.v.x / L * 11; ez += O.v.z / L * 11; ey += 4; }
    S.mermi('ok', x, y, z, (onu.x + ex - x) / T, (onu.y + ey - y) / T + 4.905 * T, (onu.z + ez - z) / T); if ((b.no & 1) === 0) S.ses('yaylim', x, y, z, .7, .9 + R() * .2);
  };

  /* ==================== makineler: balista ve mancınık ==================== */
  // durum: 0 uyuyor, 1 kuruluyor, 2 nişanda, 3 dolduruyor
  const AM = { nisanY: 0, nisanE: 0, kur: 0, parla: 0 }, uc = { x: 0, y: 0, z: 0 };
  const hasarVer = (id, mk, x, y, z, tr) => { KK.Arac.hasar(id, mk, x, y, z, tr === 'nefes' || tr === 'yanma' ? 'ates' : tr); const q = KK.Arac.durum(id); return q ? q.yikik ? 0 : q.can : null; };
  const tayfaSar = (id, grup, kip, tas, L) => { const q = KK.Arac.durum(id), n = q && q.tayfa ? q.tayfa.length : 0; for (let i = 0; i < n; i++) { const k = KK.Kal.durum(q.tayfa[i]); if (!k) continue; const b = dogur(k.tur, k.x, k.y, k.z, k.yon, null, kip, q.tayfa[i]); if (!b) break; if (tas) { b.tas = tas; const dx = k.x - tas.x, dz = k.z - tas.z, c = Math.cos(tas.yon), s = Math.sin(tas.yon); b.tx = dx * c + dz * s; b.tz = -dx * s + dz * c; b.ty = k.y - tas.y; } L.push(b); } return n; };
  const makineKur = D.makineKur = v => {
    const tur = v.tur || 'balista', a = A[v.ayar || tur] || A.balista, man = tur === 'mancinik', g = v.tas || null;
    const k = { tur, ad: man ? 'Mancınık' : 'Balista', madde: 'makine', grup: v.grup || null, onem: v.onem || (man ? 1.15 : 1.35), a, id: -1, tas: g, sag: true, x: v.x, y: v.y, z: v.z, yon: v.yon || 0, p: { x: v.x, y: v.y + 1.2, z: v.z }, r: a.r, can: a.can, azami: a.can, ny: v.yon || 0, ne: .15, kur: 0, parla: 0, durum: 0, t: -R() * 2, los: 0, losT: R() * .3, ilk: true, sonAtis: -99, hx: 0, hy: 0, hz: 0, sinir: v.sinir || 0, yan: 0, birik: 0, ty: v.ty || 1.6, tz: v.tz || 0, ekip: [], no: D.makineler.length, engel: v.yapiNo === undefined ? -1 : v.yapiNo, ust: null, menzil: v.menzil || a.menzil, uyku: !!v.uyku };
    if (!g) { k.id = sayi(KK.Arac.koy(tur, v.x, v.y, v.z, k.yon, { grup: v.grup, tayfa: true })); if (k.id < 0 || !tayfaSar(k.id, v.grup, 4, null, k.ekip)) for (let i = 0; i < 2; i++) { const s = i ? 1 : -1, c = Math.cos(k.yon), n = Math.sin(k.yon), x = v.x + s * 1.6 * c - 1.4 * n, z = v.z + s * 1.6 * n + 1.4 * c, b = dogur('tayfa', x, v.y, z, k.yon, null, 4); if (b) k.ekip.push(b); } }
    k.canli = () => k.sag; k.nokta = p => { p.x = k.x; p.y = k.y + 1.2; p.z = k.z; };
    k.vur = (mk, x, y, z, tr) => { if (!k.sag) return; const c = k.id >= 0 ? hasarVer(k.id, mk, x, y, z, tr) : null; k.can = c === null ? k.can - mk : c; if (tr === 'nefes') { if (!k.yan) { k.yan = .01; S.ses('alev_bas', k.x, k.y, k.z, .5, .8); } D.yak(k.x, k.y + 1, k.z, 3.2); } if (k.can <= 0) makineYik(k); };
    if (!g) S.hedefEkle(k); D.makineler.push(k); return k;
  };
  const makineYik = D.makineYik = k => {
    if (!k.sag) return; k.sag = false; k.can = 0; k.los = 0; if (k.id >= 0) { const q = KK.Arac.durum(k.id); if (q && !q.yikik) KK.Arac.kir(k.id, k.x, k.y + 1, k.z, 1); } for (let i = 0; i < k.ekip.length; i++) { const b = k.ekip[i]; if (b.var && !b.olu && b.durum < YAN) ucur(b, (R() - .5) * 10, 5 + R() * 3, (R() - .5) * 10); }
    if (k.tas) return; S.oldurdu(k.tur, k.x, k.y + 1, k.z, k.grup); if (S.sayma === false) return; KK.Efekt.patla(k.x, k.y + 1, k.z, .55, 'ates'); KK.Yangin.tutustur(k.x, k.z, 3, .8);
  };
  const ucAl = k => { const id = k.id >= 0 ? k.id : k.tas ? k.tas.id : -1, q = id >= 0 ? KK.Arac.durum(id) : null, u = q && q.uc; if (u && Math.abs(u[0] - k.x) < 14 && Math.abs(u[1] - k.y) < 14 && Math.abs(u[2] - k.z) < 14) { uc.x = u[0]; uc.y = u[1]; uc.z = u[2]; } else { uc.x = k.x + Math.sin(k.ny) * 1.6; uc.y = k.y + (k.tur === 'mancinik' ? 5 : 1.7); uc.z = k.z - Math.cos(k.ny) * 1.6; } return uc; };
  const makineAyar = k => { const g = k.tas; if (g) { g.nisanY = M.angDiff(g.yon, k.ny); g.nisanE = k.ne; g.kur = k.kur; g.parla = k.parla; return; } if (k.id < 0) return; AM.nisanY = M.angDiff(k.yon, k.ny); AM.nisanE = k.ne; AM.kur = k.kur; AM.parla = k.parla; KK.Arac.ayar(k.id, AM); };
  const atesle = k => { const id = k.id >= 0 ? k.id : k.tas ? k.tas.id : -1; if (id >= 0) KK.Arac.at(id); k.durum = 3; k.t = 0; k.kur = 0; k.parla = 0; k.ilk = false; k.sonAtis = t; atisOldu(); };
  // tayfa: sağ olan var mı, hepsi mi sinmiş
  const tayfaSag = k => { if (k.tas) return k.tas.sag && (k.tas.tayfa.length ? k.tas.manga.sag + yasayan(k.tas.tayfa) > 0 : k.tas.manga.sag > 0); return !k.ekip.length || yasayan(k.ekip) > 0; }, yasayan = L => { let n = 0; for (let i = 0; i < L.length; i++) if (L[i].var && !L[i].olu) n++; return n; };
  const sinmis = k => { const L = k.ekip; let n = 0; for (let i = 0; i < L.length; i++) { const b = L[i]; if (!b.var || b.olu) continue; n++; if (b.durum < KORK) return false; } return n > 0; };
  // nişan aldığını belli eden çınlama: uzakta da duyulsun diye ejderhanın o yanında çalar
  const nisanSesi = D.nisanSesi = (k, guc) => { const dx = k.x - O.p.x, dy = k.y - O.p.y, dz = k.z - O.p.z, L = uz3(dx, dy, dz) || 1, s = Math.min(1, 22 / L); S.ses('demir_sek', O.p.x + dx * s, O.p.y + dy * s, O.p.z + dz * s, guc || .4, 1.9); };
  const balistaAdim = (k, w) => {
    const a = k.a, u = ucAl(k), dx = O.p.x - u.x, dy = O.p.y - u.y, dz = O.p.z - u.z, d = uz3(dx, dy, dz); k.t += w; k.losT -= w;
    if (k.losT <= 0) { k.losT = .3 + (k.no % 5) * .03; k.los = d < k.menzil && d > a.en && gor(k) && S.gorur(u.x + dx / d * 3, u.y + dy / d * 3 + .4, u.z + dz / d * 3, O.p.x, O.p.y, O.p.z, k.engel) ? 1 : 0; }
    if (k.los && !gor(k)) k.los = 0; if (D.baris || O.olu || !S.acik) { if (k.durum === 2) k.durum = 1; k.parla = 0; k.t = Math.min(k.t, a.kur); return; }
    if (k.durum === 0) { if (k.los) { k.durum = 1; k.t = -.3 - R() * .8; } return; }
    // ejderhanın varacağı yere döner; son anda kilitlenir
    S.onGor(d / a.hiz, onu); const T = uz3(onu.x - u.x, onu.y - u.y, onu.z - u.z) / a.hiz; S.onGor(T, onu); const hx = onu.x + k.hx - u.x, hy = onu.y + k.hy - u.y + S.MER[a.mermi].g * .5 * T * T, hz = onu.z + k.hz - u.z, hY = yonu(hx, hz), hE = M.clamp(Math.atan2(hy, Math.sqrt(hx * hx + hz * hz)), a.alt, a.ust), kilit = k.durum === 2 && k.t > a.nisan - a.kilit, h = a.don * w;
    if (!kilit) { k.ny += M.clamp(M.angDiff(k.ny, hY), -h, h); if (k.sinir) k.ny = k.yon + M.clamp(M.angDiff(k.yon, k.ny), -k.sinir, k.sinir); k.ne = M.yaklas(k.ne, hE, h); } const sap = Math.abs(M.angDiff(k.ny, hY)) + Math.abs(k.ne - hE);
    if (k.durum === 1) {
      k.parla = 0; if (sinmis(k)) { k.t = Math.min(k.t, 0); return; } if (k.t > 0 && k.kur === 0) S.ses('balista_kur', k.x, k.y, k.z, .9, .95 + R() * .1); k.kur = k.t > 0 ? M.clamp(k.t / a.kur, .001, 1) : 0; if (!k.los) { k.t = Math.min(k.t, a.kur); return; } if (k.kur > 0) S.tehdit(k.x, k.y + 1, k.z, k.kur * .3, a.kur + a.nisan - k.t, k.tur);
      if (k.t < a.kur || sap > .5) return; if (!jetonAl('bal')) { k.t = a.kur; return; } k.durum = 2; k.t = 0; if (t - k.sonAtis > A.yeniKavga) k.ilk = true; const s = (a.sapma[0] + d * a.sapma[1]) * (.35 + R() * .9), q = R() * TAU; k.hx = Math.cos(q) * s; k.hy = Math.sin(q) * s; k.hz = Math.sin(q + 1.3) * s;
      if (k.ilk) ilkIska(k, u, 12, 6); nisanSesi(k);
    } else if (k.durum === 2) {
      const s = M.clamp(k.t / a.nisan, 0, 1); k.parla = kilit ? 1 : .25 + .4 * s; if (!kilit && !k.los && k.t > .3 || sinmis(k)) { k.durum = 1; k.t = sinmis(k) ? 0 : a.kur; return; } S.tehdit(k.x, k.y + 1, k.z, .35 + .65 * s, a.nisan - k.t + d / a.hiz, k.tur); nisanCizgi(u, k.ny, k.ne, d, s, kilit);
      if (k.t >= a.nisan) { const ce = Math.cos(k.ne); S.mermi(a.mermi, u.x, u.y, u.z, Math.sin(k.ny) * ce * a.hiz, Math.sin(k.ne) * a.hiz, -Math.cos(k.ny) * ce * a.hiz); S.ses('balista_at', k.x, k.y, k.z, 1, .94 + R() * .1); atesle(k); }
    } else if (k.t >= a.doldur * D.yavas) { k.durum = 1; k.t = -R() * .7; }
  };
  // yeni kavganın ilk civatası burnunun önünden geçer: sapma, atış çizgisi gövdeyi nereden gelirse gelsin kesmeyecek yana verilir
  const ilkIska = D.ilkIska = (k, u, on, yan) => { const L = uz3(O.v.x, 0, O.v.z) || 1, fx = O.v.x / L, fz = O.v.z / L, dx = O.p.x - u.x, dz = O.p.z - u.z, a = dx * fx + dz * fz, b = -dx * fz + dz * fx, y = a * b > 0 ? -yan : yan; k.hx = fx * on - fz * y; k.hz = fz * on + fx * y; k.hy = 2.5 + R() * 1.5; };
  // nişan çizgisi ve parıltı: balistadan kehribar çıkar, ejderhaya varmadan söner (ekranı boydan boya kesmesin); atışa yaklaştıkça hızlı atar, kilitlenince kızarır ve uçta metal parıltısı çakar
  const nisanCizgi = D.nisanCizgi = (u, yo, eg, d, s, kilit, kalin) => { const C = KK.SavasCiz, ce = Math.cos(eg), x = Math.sin(yo) * ce, y = Math.sin(eg), z = -Math.cos(yo) * ce, L = Math.min(d * .94, 480), at = kilit ? 1 : .62 + .38 * Math.sin(TAU * (2.2 * s + 3.4 * s * s)), g = (kilit ? 13 : 3 + 5 * s) * at, p = s < .22 ? 1 - s / .22 : kilit ? 1 : 0; C.serit(u.x + x * 2, u.y + y * 2, u.z + z * 2, u.x + x * L, u.y + y * L, u.z + z * L, (kilit ? .15 : .11) * (kalin || 1), g, g * (kilit ? .11 : .44), g * .05, 1); if (p > 0) C.isilti(u.x, u.y, u.z, M.clamp(d * .042, .7, 9) * (.55 + .45 * p), 10 * p, (kilit ? 3 : 6.5) * p, (kilit ? 1.2 : 2.8) * p); }; // boyu uzaklıkla: ekranda hep küçük bir metal parıltısı
  const mancinikAdim = (k, w) => {
    const a = k.a, dx = O.p.x - k.x, dy = O.p.y - k.y, dz = O.p.z - k.z, d = uz3(dx, dy, dz); k.t += w; if (D.baris || O.olu || !S.acik) return; if (k.durum === 0) { if (d < k.menzil && d > a.en && gor(k)) { k.durum = 1; k.t = -R() * 1.5; } return; } if (d > k.menzil * 1.1) { k.durum = 0; k.kur = Math.max(0, k.kur - w); return; }
    const f = M.angDiff(k.ny, yonu(dx, dz)); k.ny += M.clamp(f, -.5 * w, .5 * w); if (k.durum === 3) { if (k.t > a.doldur * D.yavas) { k.durum = 1; k.t = -R(); } return; }
    if (sinmis(k)) { k.t = Math.min(k.t, 0); return; } if (k.t > 0 && k.kur === 0) S.ses('balista_kur', k.x, k.y, k.z, 1, .72); if (k.t > a.kur * .84 && k.kur < .86 && (Math.abs(f) > .5 || d < a.en || !gor(k))) k.t = a.kur * .84; // hazır değilse kol geride bekler; .86'dan sonrası savuruştur, durmaz
    k.kur = k.t > 0 ? M.clamp(k.t / a.kur, .001, 1) : 0; if (k.t < a.kur) return;
    const T = M.clamp(d / a.hiz, 1.7, 4.4), s = a.sapma * (k.ilk ? 2.2 : 1), u = ucAl(k); S.onGor(T * .92, onu); const hx = onu.x + (R() + R() - 1) * s, hz = onu.z + (R() + R() - 1) * s, hy = Math.max(onu.y + (R() - .5) * s, Math.max(yer(hx, hz), suY(hx, hz)) + 3), m = S.mermi('fici', u.x, u.y, u.z, (hx - u.x) / T, (hy - u.y) / T + 4.905 * T, (hz - u.z) / T); if (m) { m.sure = T; m.hx = hx; m.hy = hy; m.hz = hz; } S.ses('mancinik', k.x, k.y, k.z, 1, .95 + R() * .1); atesle(k);
  };
  const makineAdim = (k, w) => {
    const g = k.tas; if (g) { const c = Math.cos(g.yon), s = Math.sin(g.yon); k.x = g.x - k.tz * s; k.z = g.z + k.tz * c; k.y = g.y + k.ty; k.sag = g.sag; } if (!k.sag) return;
    if (!tayfaSag(k)) { k.kur = k.parla = 0; k.durum = 1; k.t = -1; if (!g && !k.yan) k.yan = .01; } // başsız kalan makine tutuşup yanar
    if (k.yan > 0 && !g && (k.can < k.azami * .6 || !tayfaSag(k))) { k.birik += 13 * w; if (k.birik > 3) { const m = k.birik; k.birik = 0; k.vur(m, k.x, k.y + 1, k.z, 'yanma'); if (!k.sag) return; } } if (!tayfaSag(k) || k.uyku) return;
    const once = k.ny + k.ne * 7 + k.kur * 31 + k.parla * 3; if (k.tur === 'mancinik') mancinikAdim(k, w); else balistaAdim(k, w); if (g || Math.abs(once - (k.ny + k.ne * 7 + k.kur * 31 + k.parla * 3)) > 1e-4) makineAyar(k);
  };

  /* ==================== kayıklar ve gemiler ==================== */
  // yolu suya it: karaya değen köşeler göle doğru kayar
  const suYol = D.suYol = (yol, pay) => { let mx = 0, mz = 0; for (const p of yol) { mx += p[0]; mz += p[1]; } mx /= yol.length; mz /= yol.length; const kuru = (x, z) => { for (let a = 0; a < 8; a++) if (yer(x + Math.cos(a * .785) * pay, z + Math.sin(a * .785) * pay) > -1.2) return true; return false; }; return yol.map(p => { let x = p[0], z = p[1]; for (let i = 0; i < 40 && kuru(x, z); i++) { x += (mx - x) * .06; z += (mz - z) * .06; } return [x, z]; }); };
  const AK = { x: 0, z: 0, yon: 0, kurek: 0, hiz: 0, nisanY: 0, nisanE: 0, kur: 0, parla: 0 };
  const kayikKur = D.kayikKur = v => {
    const tur = v.tur || 'kayik', a = A[tur], yol = v.yol ? suYol(v.yol, 10) : null, x = yol ? yol[0][0] : v.x, z = yol ? yol[0][1] : v.z, yon = yol && yol.length > 1 ? yonu(yol[1][0] - x, yol[1][1] - z) : v.yon || 0, can = v.can || a.can;
    const g = { tur, ad: tur === 'gemi' ? 'Savaş gemisi' : 'Kayık', madde: 'makine', a, id: -1, grup: v.grup || null, onem: v.onem || 1.1, var: true, sag: true, x, y: 0, z, yon, v: { x: 0, y: 0, z: 0 }, p: { x, y: 1.5, z }, r: a.r, can, azami: can, yol, i: 1, hiz: 0, hizli: v.hiz || a.hiz, durum: 0, t: 0, yan: 0, birik: 0, no: D.kayiklar.length, nisanY: 0, nisanE: .1, kur: 0, parla: 0, tayfa: [], manga: null, bal: null };
    g.id = sayi(KK.Arac.koy(tur, x, 0, z, yon, { grup: v.grup, can, tayfa: true })); if (g.id >= 0) tayfaSar(g.id, v.grup, 3, g, g.tayfa); g.manga = mangaKur({ tas: g, n: v.okcu === undefined ? 4 : v.okcu, x, y: 1, z, yon, onem: .25, sayilmaz: true }); if (v.balista !== false) g.bal = makineKur({ ayar: 'kucuk', tas: g, ty: 1.4, tz: -3.4, x, y: 1.4, z, yon });
    g.canli = () => g.sag; g.nokta = p => { p.x = g.x; p.y = g.y + 1.4; p.z = g.z; };
    g.vur = (mk, x, y, z, tr) => { if (!g.sag) return; const c = g.id >= 0 ? hasarVer(g.id, mk, x, y, z, tr) : null; g.can = c === null ? g.can - mk : c; if (tr !== 'yanma') { if (g.can < g.azami * (1 - a.yan) && !g.yan) { g.yan = .01; S.ses('alev_bas', g.x, g.y, g.z, .7, .75); if (g.id >= 0) KK.Arac.yak(g.id, 1); } if (tr === 'nefes') D.yak(x, Math.max(y, g.y + 1), z, 3.4); } if (g.can <= 0) kayikYik(g); };
    S.hedefEkle(g); D.kayiklar.push(g); return g;
  };
  const kayikYik = g => {
    if (!g.sag) return; g.sag = false; g.can = 0; g.durum = 2; g.t = 0; D.say.kayik++; const buyuk = g.tur === 'gemi'; if (g.id >= 0) { const q = KK.Arac.durum(g.id); if (q && !q.yikik) KK.Arac.kir(g.id, g.x, g.y + 1, g.z, 1); }
    for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.tas !== g) continue; if (b.durum === OL) birak(b); else ucur(b, (R() - .5) * 13, 6 + R() * 5, (R() - .5) * 13); } S.oldurdu(g.tur, g.x, g.y + 1.5, g.z, g.grup); if (S.sayma === false) return; /* yarım kalan görev sessiz kurulur */ KK.Efekt.patla(g.x, g.y + 1.2, g.z, buyuk ? 1.6 : .8, 'ates'); KK.Efekt.sicrat(g.x, g.z, buyuk ? 7 : 3.5, 0, 0); S.ses('patlama', g.x, g.y, g.z, .7);
  };
  const kayikAdim = (g, w) => {
    if (!g.var) return; g.t += w; const a = g.a; if (g.durum === 2) { g.hiz *= Math.exp(-1.2 * w); g.y = suY(g.x, g.z) - g.t * .5; if (g.t > a.bat) { g.var = false; if (g.id >= 0) KK.Arac.sil(g.id); g.id = -1; return; } }
    else {
      if (g.yan > 0) { g.birik += a.yanHiz * w; if (g.birik > 2.5) { const m = g.birik; g.birik = 0; g.vur(m, g.x, g.y + 1, g.z, 'yanma'); if (!g.sag) return; } } g.hiz = M.yaklas(g.hiz, g.yol ? g.hizli * (g.yan > 0 ? .6 : 1) : 0, w * 1.4); g.y = suY(g.x, g.z);
      if (g.yol) { let p = g.yol[g.i % g.yol.length], dx = p[0] - g.x, dz = p[1] - g.z; if (dx * dx + dz * dz < 196) { g.i++; p = g.yol[g.i % g.yol.length]; dx = p[0] - g.x; dz = p[1] - g.z; } g.yon += M.clamp(M.angDiff(g.yon, yonu(dx, dz)), -a.don * w, a.don * w); }
    }
    g.v.x = Math.sin(g.yon) * g.hiz; g.v.z = -Math.cos(g.yon) * g.hiz; g.x += g.v.x * w; g.z += g.v.z * w; if (g.id < 0) return; AK.x = g.x; AK.z = g.z; AK.yon = g.yon; AK.hiz = g.hiz; AK.kurek = g.sag && g.yol ? M.clamp(g.hiz / a.hiz, 0, 1) : 0; AK.nisanY = g.nisanY; AK.nisanE = g.nisanE; AK.kur = g.kur; AK.parla = g.parla; KK.Arac.ayar(g.id, AK);
  };

  /* ==================== yapı hedefleri ==================== */
  // yıkılabilir yapı bir hedeftir; nisan: false olan ekranda halkalanmaz ama vurulunca sayılır
  const YID = [], YAD = { kule: 'Kule', sur: 'Sur', kapi: 'Kapı', ev: 'Ev', cadir: 'Çadır', yapi: 'Yapı' }, YANAN = { ev: 1, cadir: 1, kapi: 1 }; D.yapiHedef = id => YID[id] || null;
  D.yapiKoy = v => {
    const id = sayi(v.id !== undefined ? v.id : KK.Yapi.koy(v.tur, v.x, v.y, v.z, v.yon || 0, v)), q = id >= 0 ? KK.Yapi.durum(id) : null, sinif = v.sinif || 'yapi', boy = v.boy || q && q.h || 12, can = v.can || q && q.azami || 200;
    const h = { ad: v.ad || YAD[sinif] || 'Yapı', tur: sinif, madde: v.madde || q && q.madde || (YANAN[sinif] ? 'ahsap' : 'tas'), grup: v.grup || null, onem: v.onem || 1, yapi: id >= 0 ? id : undefined, x: v.x, y: v.y, z: v.z, sag: true, can, azami: can, r: v.r || q && q.r || 5, boy, p: { x: v.x, y: v.y + (v.oy || boy * .6), z: v.z }, say: v.say || null, atesler: null, nisansiz: v.nisan === undefined && v.onem < .2 }; // çit, köprü gözü: patlama yıkar ama nişan oraya takılmaz
    h.canli = () => h.sag;
    h.vur = (mk, x, y, z, tr, dx, dy, dz) => { if (!h.sag) return; if (h.yapi !== undefined) { KK.Yapi.hasar(h.yapi, mk, x, y, z, dx || 0, dy || 0, dz || 0, tr === 'nefes' ? 'ates' : tr); const s = KK.Yapi.durum(h.yapi); h.can = s ? s.yikik ? 0 : s.can : h.can - mk; } else h.can -= mk; if (h.can <= 0) D.yapiYik(h); };
    if (id >= 0) YID[id] = h; if (v.nisan !== false) S.hedefEkle(h); D.yapilar.push(h); return h;
  };
  D.yapiYik = h => {
    if (!h.sag) return; h.sag = false; h.can = 0; const p = h.p; if (h.yapi !== undefined) { const s = KK.Yapi.durum(h.yapi); if (s && !s.yikik) KK.Yapi.hasar(h.yapi, 99999, p.x, p.y, p.z, 0, -1, 0, 'top'); } else { KK.Efekt.patla(p.x, p.y, p.z, 1.1, 'tas'); KK.Efekt.toz(h.x, h.y, h.z, 9); }
    S.oldurdu(h.tur, p.x, p.y, p.z, h.grup, h.yapi !== undefined); if (h.say === 'ev') D.say.ev++; for (const k of D.makineler) if (k.sag && k.ust === h) makineYik(k); for (const m of D.mangalar) if (m.ust === h) for (const b of m.birim) if (b.var && !b.olu && b.m === m) ucur(b, (R() - .5) * 8, 3 + R() * 4, (R() - .5) * 8); // üstündekiler düşer
    if (h.atesler) { for (const a of h.atesler) KK.Efekt.alevSil(a); h.atesler = null; } if ((h.tur === 'kule' || h.tur === 'kapi') && S.sayma !== false && KK.Kamera.goster && uz3(h.x - O.p.x, 0, h.z - O.p.z) < 270) KK.Kamera.goster(h.x, h.y + h.boy * .45, h.z, 1.7); /* yıkılışı görünsün */ KK.yay('yapiDustu', h);
    if (h.tur !== 'kapi') for (const o of D.yapilar) if (o.sag && o.tur === 'kapi' && uz3(o.x - h.x, 0, o.z - h.z) < h.r * .6) D.yapiYik(o); // kapı evi çökerse kapı kanatları havada kalmaz
  };
  // kulenin işaret ateşi sepeti (yapının kendi verisinde varsa), yoksa damın ortası
  D.isaretYeri = (h, o) => { const q = h.yapi !== undefined ? KK.Yapi.durum(h.yapi) : null, T = q && KK.Yapi.turler && KK.Yapi.turler[q.tur], a = T && T.b && T.b.isaret; if (a) { const c = Math.cos(q.yon), s = Math.sin(q.yon); o.x = q.x + a[0] * c - a[2] * s; o.y = q.y + a[1]; o.z = q.z + a[0] * s + a[2] * c; } else { o.x = h.x; o.y = h.y + h.boy + 1; o.z = h.z; } return o; };
  KK.on('yikildi', d => { const h = d && YID[d.id]; if (h && h.sag) D.yapiYik(h); });

  /* ==================== gruplar ==================== */
  const LISTE = [D.yapilar, D.makineler, D.kayiklar, D.ucanlar, D.mangalar], uye = (h, grup) => h.grup === grup && !h.sayilmaz && !(h.tas && h.a);
  D.gez = (grup, f) => { for (const L of LISTE) for (const h of L) if (uye(h, grup)) f(h); };
  D.sag = grup => { let n = 0; for (let j = 0; j < 5; j++) { const L = LISTE[j]; for (let i = 0; i < L.length; i++) if (uye(L[i], grup) && L[i].canli()) n++; } return n; };
  D.toplam = grup => { let n = KK.Kanatli ? KK.Kanatli.toplam(grup) : 0; for (let j = 0; j < 5; j++) { if (j === 3) continue; const L = LISTE[j]; for (let i = 0; i < L.length; i++) if (uye(L[i], grup)) n++; } return n; };
  D.yakin = (grup, x, y, z) => { let en = null, es = 1e12; for (let j = 0; j < 5; j++) { const L = LISTE[j]; if (j === 4 && en) break; for (let i = 0; i < L.length; i++) { const h = L[i]; if (!uye(h, grup) || !h.canli()) continue; if (h.nokta) h.nokta(h.p); const p = h.p, d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y) + (p.z - z) * (p.z - z); if (d < es) { es = d; en = h; } } } return en; };
  D.uyandir = grup => { D.gez(grup, h => { h.uyanik = true; h.uyku = false; }); if (KK.Kanatli) KK.Kanatli.uyandir(grup); }; D.uyut = grup => { D.gez(grup, h => { h.uyku = true; }); if (KK.Kanatli) KK.Kanatli.uyut(grup); };
  const oldur = h => { if (h.tur === 'kanatli') h.oldur(); else if (h.birim) { for (const b of h.birim) if (b.var && b.m === h) birak(b); h.sag = 0; h.durum = 5; } else if (h.manga) kayikYik(h); else if (h.ekip) makineYik(h); else D.yapiYik(h); }; D.grupOldur = grup => { if (KK.Kanatli) KK.Kanatli.grupOldur(grup); D.gez(grup, h => { if (h.canli()) oldur(h); }); };

  /* ==================== kurma ==================== */
  D.kur = l => {
    const kim = {}, ust = v => v.ust !== undefined && kim[v.ust] || null; for (const v of l.yapilar || []) { const h = D.yapiKoy(v); if (v.kimlik !== undefined) kim[v.kimlik] = h; }
    // kapı kapı evinin içindedir: nişan yandan da kapıda kalsın, ev engel sayılmasın (eve değen top kapıyı da sarsar)
    for (const k of D.yapilar) if (k.tur === 'kapi') for (const e of D.yapilar) if (e !== k && e.yapi !== undefined && e.r > k.r && uz3(e.x - k.x, 0, e.z - k.z) < e.r * .6) k.ev = e.yapi;
    // üstüne konulan yapının kendi yuvaları varsa oraya: balista yeri, askerlerin durakları
    const yuva = (h, ad) => { const L = h && h.yapi !== undefined && KK.Yapi[ad] ? KK.Yapi[ad](h.yapi) : null; return L && L.length ? L : null; }, sira = {};
    for (const v of l.makineler || []) { const h = ust(v), o = Object.assign({}, v, { yapiNo: h && h.yapi !== undefined ? h.yapi : undefined }), Y = v.yuva === false ? null : yuva(h, 'balista'); if (Y) { const n = sira[v.ust] = (sira[v.ust] || 0) + 1, q = Y[(n - 1) % Y.length]; o.x = q.x; o.y = q.y; o.z = q.z; if (v.don === undefined) o.yon = q.yon; } makineKur(o).ust = h; } for (const v of l.mangalar || []) { const h = ust(v), Y = v.yuva === false ? null : yuva(h, 'durak'), m = mangaKur(Y ? Object.assign({}, v, { durak: Y }) : v); m.ust = h; if (h && h.yapi !== undefined) m.engel = h.yapi; } for (const v of l.kayiklar || []) kayikKur(v);
    for (const v of l.canlilar || []) { // hayvanlar KK.Kal'ın sürüsünde yaşar; köylüleri biz yürütürüz
      if (v.tur in HAYVAN && KK.Kal.suru) { const L = KK.Kal.suru(v.tur, v.x, yer(v.x, v.z), v.z, v.r || 12, v.n || 1); for (const id of L || []) { const q = KK.Kal.durum(id); if (!q) continue; let x = q.x, z = q.z; if (itis(x, q.y, z, .9) > .04) { x += IT.x * 1.1; z += IT.z * 1.1; KK.Kal.ayar(id, { x, y: yer(x, z), z }); } const b = dogur(v.tur, x, q.y, z, q.yon, null, 0, id, true); if (b) b.grup = v.grup || null; else KK.Kal.sil(id); } continue; }
      for (let i = 0; i < (v.n || 1); i++) { let x = 0, y = 0, z = 0, tamam = false; for (let k = 0; k < 14 && !tamam; k++) { const a = R() * TAU, r = Math.sqrt(R()) * (v.r || 12); x = v.x + Math.cos(a) * r; z = v.z + Math.sin(a) * r; y = yer(x, z); tamam = y > suY(x, z) + .3 && itis(x, y, z, .6) < .04; } if (!tamam) continue; // evin içinde ve suda doğmaz
        const b = dogur(v.tur === 'koylu' && i % 2 ? 'kadin' : v.tur, x, y, z, R() * TAU, null, 0); if (b) b.grup = v.grup || null; } }
    for (const v of l.kuslar || []) if (KK.Kal.suru) KK.Kal.suru(v.tur, v.x, v.y || 26, v.z, v.r || 20, v.n || 6);
    for (const v of l.esyalar || []) S.esyaKoy(v.tur, v.x, v.y === undefined ? yer(v.x, v.z) : v.y, v.z, v); if (l.kanatlilar && KK.Kanatli) KK.Kanatli.kur(l.kanatlilar); return kim;
  };
  // bozgun: patron ölünce kaledekiler silahı bırakır, kaçışır
  D.bozgun = () => { for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.var || b.olu || b.hayvan || b.sivil || b.isci || b.tas || b.durum >= KORK || R() < .35) continue; b.atis = -1; if (b.yer === 0 || b.yer === 1) kac(b, O.p.x, O.p.z); else durumla(b, KORK, 6 + R() * 6); } };
  D.durumla = durumla; D.birak = birak; D.ucur = ucur; D.yanSay = () => { let n = 0; for (const b of BR) if (b.var && b.durum === YAN) n++; return n; };
  D.adim = (dt, w) => { if (w === undefined) w = dt; t += w; D.t = t; no++; const G = D.kayiklar, K = D.makineler, L = D.mangalar; for (let i = 0; i < G.length; i++) kayikAdim(G[i], w); for (let i = 0; i < K.length; i++) makineAdim(K[i], w); for (let i = 0; i < L.length; i++) mangaAdim(L[i], w); for (let i = 0; i < BR.length; i++) if (BR[i].var) birimAdim(BR[i], w); };
  D.temizle = () => { if (KK.Kanatli) KK.Kanatli.temizle(); for (const b of BR) if (b.var) birak(b); for (const k of D.makineler) if (k.id >= 0) KK.Arac.sil(k.id); for (const g of D.kayiklar) if (g.id >= 0) KK.Arac.sil(g.id); for (const L of LISTE) L.length = 0; YID.length = 0; for (const a in D.say) D.say[a] = 0; D.baris = false; D.yavas = 1; D.sonAtis = -99; jeton.bal[0] = jeton.bal[1] = jeton.man[0] = jeton.man[1] = -9; t = 0; };
})(window.KK);
