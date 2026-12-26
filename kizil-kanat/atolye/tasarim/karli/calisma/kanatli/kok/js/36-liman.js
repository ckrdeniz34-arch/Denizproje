/* Sisli Liman (ikinci harita): görevin verisi (KK.Bolumler.liman) ve yalnız bu haritada geçen kurallar (KK.Liman). Motor 30-34'tür; patron js/37-demirnine.js, sisin kendisi js/27-sis.js.
   KURALLAR
     Görme     sisin içinde ağzı kapalı ejderhayı kimse görmez. Sisin üstünde, 45 m'den yakında, ateş ederken ve fenerin ışığı değince 6 sn görülür. Düşmanlar KK.Dusman.gor(k) ile sorar (js/31-dusman.js)
     Işık      deniz fenerinin huzmesi döner; bulduğu anda çanlar çalar, herkes nişan alır. Fener yıkılınca biter
     Barut     mavna patlayınca 55 m içindeki gemiler birer birer havaya uçar, yandaki mavna da tutuşur. Aynı kıvılcımdan batan gemiler sayılır ("Fitil")
     Filo      demirdeki gemiler uyur; gürültüyle uyanır. İkisi demir alıp açık denize kaçar
     Zincir    bir burç düşünce limanın ağzındaki zincir suya iner
     Yumurta   batan Demir Nine'nin sandığında yüzer; suyu sıyırarak üstünden geçen pençe onu kendiliğinden kapar
   KK.Liman (L)
     .AYAR sayılar   .goz { gizli, g 0-1, ates sn, isik sn, bulunma, acikta: kaç saniyedir sisin dışında }   .tepe(x, z) sisin üstü (m; yoksa 0)   .delik(x, z, r, sn, ad)   .isikYon() huzmenin yönü ya da null   .isikKalan() huzmenin ejderhaya varmasına kalan sn (yoksa 99)
     .mavnalar [{ sag, x, z, h }]   .can { i, n }   .feneri null | { x, y, z }   .yaz(yazı, sn)   .bir(ad) bu uçuşta ilk kez mi   .sonra(sn, tür, nesne, no) zamanlı iş   .dogum(G, h) sisin içinde doğuş yeri
   KK.Sis yoksa aynı kuralları resimsiz bir vekil yürütür (denemeler, akıcı görüntü düzeyi).
   Olaylar: 'isikBuldu' { n }   'mavnaPatladi' { x, y, z, no }   'gemiKacti' { x, z }   'gizlendi' { acik }   'balina' { x, z } */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, D = KK.Dusman, P = KK.Patron, G = KK.Gorev, O = KK.Oyuncu, R = S.rast, TAU = Math.PI * 2, DER = Math.PI / 180, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z), { clamp, smooth } = M;

  /* ==================== SAYILAR (metre, saniye) ==================== */
  const A = {
    guc: 1.15,                                   // düşman gücü: oyuncunun yarası bununla çarpılır, doldurma süreleri buna bölünür
    sabir: { fener: [60, 45, 2], burc: [100, 50, 2], filo: [90, 50, 2], patron: [170, 60, 2.5] }, // takılan oyuncu için: aşama bu kadar saniyeyi geçince hedefi zayıflar [başlangıç sn, bir kat için sn, en çok ek kat]; motorun ortak sabrından büyükse geçerlidir
    hizli: 540, son: [70, 130, 60],              // "Dokuz dakika"; son: rafa bu kadar yaklaşınca biter [küre], ya da [yatay, en çok yükseklik]
    // gir, cik: gizlilik eşikleri (KK.Sis.gizli 0-1); girS, cikS: o kadar sürerse; yakin: bu uzaklıkta sis de saklamaz; ates, top: alevin ve topun ele verdiği süre; isik: huzmenin bulduğu süre, esik: huzmede sayılma payı
    gor: { gir: .55, cik: .35, girS: .2, cikS: .75, yakin: 45, ates: 1.3, top: 1.9, isik: 6, esik: .3, hizli: .7 /* bulununca doldurma süresinin çarpanı */, acikta: [6, 8, .32] /* sisten bu kadar saniye uzak kalana nişan oturur: sonraki 8 saniyede doldurma süreleri %32 kısalır; sise dalan sıfırlar */ },
    huzme: { tur: 9, egim: -4 * DER, aci: 3.2 * DER, tut: 2.2 }, // tut: bulduğu ejderhayı bu kadar süre bırakmaz (gölgesi sise düşer), sonra dönmeye devam eder
    sis: { tepe: 34, dalga: 6, gir: 1.6, alt: 4 },  // tepe ve dalga harita_liman.json'dan; gir: sisin içinde geçirilecek süre (1. aşama)
    can: { r: 58, buyu: 1.1, ust: 16, cal: 260 }, // şamandıranın çevresi: r, saniyede genişlemesi, sisin üstünde en çok bu kadar yüksekten; çanı bu uzaklıktan duyulur
    fener: { can: 540 }, burc: { can: 720, kule: 170 },
    filo: { can: 420, okcu: 7, yan: .45, uyan: [9, 15], gurultu: 270, isik: 340, kac: [3, 24], kacHiz: 6.6, kacar: 2, cik: 430 }, // uyan: aşama başlayınca ilk iki geminin uyanması; gurultu: patlama bu uzaklıktakileri uyandırır; kac: ilk gemi batınca ya da aşama başlayınca kaçış; cik: ağızdan bu kadar açılan kaçmış sayılır
    // mavna: can, patlama yarıçapı, gemilerin yandığı yarıçap, zincirleme yarıçapı, yanıştan patlamaya fitil, zincirde fitil; ara: iki mavna arası; kur: çevredeki gemiler [boyuna, enine, yön kayması]
    mavna: { can: 26, r: 55, yak: 86, zincir: 80, fitil: [.55, .3], zincirF: [.55, .5], ara: 62, itme: 17, itR: 80,
      kume: [[[-6, 41, -8], [9, -42, 12]], [[-30, 42, -6], [30, 45, 9], [-34, -41, 5], [28, -43, -10], [76, 4, 3]]] },
    devriye: { okcu: 3, r: 34 },
    yumurta: { r: 24, buyu: .55, en: 60, yuk: 9, hiz: 60, renk: 1, isik: [.28, 1.6, .75] /* sis ışığı dağıtır: 1. haritadakinin yarısı */ },
    balina: { on: 120, yan: 46, derin: -9, sure: 4.2 },
    delik: { kukre: [150, 10], mavna: [90, 14], fener: [130, 16], nine: [110, 18] },
    lamba: { r: 150, k: [4.6, 2.1, .62], gemi: [3.8, 1.7, .5] },
    dogum: { y: 19, r: [180, 230, 290], uzak: 130 },
  };
  // yeni hedeflerin kazancı: kor, zincire katkısı, ses, sarsıntı (js/30-savas.js OLUS)
  S.OLUS.mavna = [12, .4, null, 0]; S.OLUS.yelken = [12, .35, 'tutustu', .1]; S.OLUS.guverte = [24, .5, 'ahsap_kir', .5]; S.OLUS.gemi = [26, .45, 'ahsap_kir', .4]; // gemi yalnız bu haritada var: sekizi zincirleme batınca kor taşmasın

  const L = KK.Liman = { AYAR: A, goz: { gizli: false, g: 0, t: 0, ates: 0, isik: 0, bulunma: 0, acikta: 0 }, can: { i: 0, n: 0, t: 0 }, mavnalar: [], feneri: null, kurulu: false, sisT: 0, kacan: 0, enZincir: 0 };
  const GZ = L.goz, BR = L.mavnalar, bende = () => G.id === 'liman' && G.hazir && L.kurulu, su = (x, z) => KK.Su.yuk(x, z) || 0, yuk = (x, z) => KK.Arazi.yuk(x, z);
  const yaz = L.yaz = (m, sn) => { if (KK.Hud.altyazi) KK.Hud.altyazi(m, sn || 3.2); }, SOZ = {}, bir = L.bir = ad => { if (SOZ[ad]) return false; SOZ[ad] = 1; return true; };
  const YR = { x: 0, y: 0, z: 0, yon: 0, yx: 0, yy: 0, yz: 0, yyon: 0 }, varMi = ad => { const t = KK.Arac._ && KK.Arac._.tur; return !t || !!t[ad]; }; // varMi: modelin paketi indi mi (vekil araçta hepsi var sayılır)

  /* ==================== SİS: KK.Sis yoksa aynı kuralların resimsiz hali ==================== */
  const V = { h: null, d: [], yon: 0, on: 0, tut: 0, tp: null,
    tepe: (x, z) => { const t = KK.U.uZaman.value.x; let y = A.sis.tepe + A.sis.dalga * (.6 * Math.sin(x * .021 + t * .05) * Math.cos(z * .017 - t * .04) + .4 * Math.sin(x * .009 - z * .012 + t * .03)); if (yuk(x, z) > y - 3) return 0; for (const q of V.d) if (q.t > 0) { const u = uz3(x - q.x, 0, z - q.z) / q.r; if (u < 1) y *= smooth(.55, 1, u) * Math.min(1, q.t) + 1 - Math.min(1, q.t); } return y < 3 ? 0 : y; },
    gizli: p => { const t = V.tepe(p.x, p.z); return t ? smooth(-1, 9, t - p.y) : 0; },
    huzme: o => { V.h = o; V.tut = 0; }, huzmeYon: () => V.h && V.h.acik ? V.yon : null, huzmeTut: (p, sn) => { V.tp = p; V.tut = sn; },
    huzmede: p => { const h = V.h; if (!h || !h.acik) return 0; const dx = p.x - h.x, dz = p.z - h.z, u = uz3(dx, 0, dz), a = Math.atan2(dx, -dz), gen = Math.abs(M.angDiff(V.on, V.yon)), f = M.angDiff(V.on, a), pay = h.aci + 9 / Math.max(u, 20), yan = f > -pay && f < gen + pay, dik = Math.abs(p.y - (h.y + Math.tan(h.egim) * u)); return yan ? smooth(Math.tan(h.aci) * u + 7, Math.tan(h.aci) * u * .7 + 3, dik) * smooth(900, 700, u) : 0; },
    delik: (x, z, r, sn, ad) => { let q = ad && V.d.find(k => k.ad === ad && k.t > 0) || V.d.find(k => k.t <= 0); if (!q) { if (V.d.length < 6) V.d.push(q = {}); else q = V.d.reduce((a, b) => a.t < b.t ? a : b); } q.x = x; q.z = z; q.r = r; q.t = sn; q.ad = ad || null; },
    adim: w => { for (let i = 0; i < V.d.length; i++) V.d[i].t -= w; const h = V.h; V.on = V.yon; if (!h || !h.acik) return; if (V.tut > 0) { V.tut -= w; V.yon = Math.atan2(V.tp.x - h.x, -(V.tp.z - h.z)); } else V.yon = M.wrap(V.yon + TAU / h.tur * w); } };
  const Z = () => KK.Sis && KK.Sis.acik ? KK.Sis : V;
  L.tepe = (x, z) => Z().tepe(x, z) || 0; L.delik = (x, z, r, sn, ad) => { if (Z().delik) Z().delik(x, z, r, sn, ad); };
  // geminin çevresinde onunla yürüyen yarık: aynı adla her adımda yeniden çağrılır, delik onunla gider; çağrı kesilince kapanır
  L.yarik = (x, z, r) => L.delik(x, z, r, 2.4, 'nine');
  L.isikYon = () => { const z = Z(); return !L.feneri ? null : z.huzmeYon ? z.huzmeYon() : null; };
  L.isikKalan = () => { const y = L.isikYon(), f = L.feneri; if (y === null || y === undefined || !f) return 99; const a = M.angDiff(y, Math.atan2(O.p.x - f.x, -(O.p.z - f.z))); return (a < 0 ? a + TAU : a) / TAU * A.huzme.tur; };

  /* ==================== GÖRME ==================== */
  // düşmanın sorusu: bu manga ya da makine ejderhayı seçebiliyor mu (dağ ve duvar ayrıca bakılır). Uyuyan geminin adamları hiçbir şeyi görmez
  const Y2 = A.gor.yakin * A.gor.yakin, gorur = L.gorur = k => { if (k.tas && k.tas.uyur) return false; if (GZ.isik > 0 || GZ.ates > 0 || !GZ.gizli) return true; const dx = O.p.x - k.x, dy = O.p.y - k.y, dz = O.p.z - k.z; return dx * dx + dy * dy + dz * dz < Y2; };
  D.gor = k => G.id !== 'liman' || gorur(k);
  const GE = { acik: false }, IB = { n: 0 }; let canId = -1, yavas0 = 1;
  const bulundu = () => {
    const ilk = GZ.isik <= 0; GZ.isik = A.gor.isik; if (!ilk) return; GZ.bulunma++; const f = L.feneri; if (canId === -1 && f) canId = S.dongu('can', f.x, f.y, f.z, 1); S.ses('boru', f ? f.x : O.p.x, f ? f.y : O.p.y, f ? f.z : O.p.z, .9, 1.06); if (GZ.bulunma < 4 || GZ.bulunma % 3 === 0) yaz('Işık seni buldu!', 2.2); if (Z().huzmeTut) Z().huzmeTut(O.p, A.huzme.tut); if (KK.C && KK.C.efekt) beyaz = .34;
    // herkes nişan alır: balistalar kurulmuş beklemektedir, okçular yaylarını kaldırır, yakındaki gemiler uyanır
    for (let i = 0; i < D.makineler.length; i++) { const k = D.makineler[i]; if (!k.sag || k.uyku || k.tas || k.tur !== 'balista') continue; if (k.durum === 0) { k.durum = 1; k.t = 0; } if (k.durum === 1) k.t = Math.max(k.t, k.a.kur * .7); k.losT = 0; } for (let i = 0; i < D.mangalar.length; i++) { const m = D.mangalar[i]; m.uyanik = true; if (m.durum < 2) m.bekle = Math.min(m.bekle, .3 + R() * .7); }
    gurultu(O.p.x, O.p.z, A.filo.isik, 1.5, 3); IB.n = GZ.bulunma; KK.yay('isikBuldu', IB); };
  const canSus = sn => { if (canId !== -1) { KK.Ses.donguSil(canId, sn === undefined ? 1.6 : sn); canId = -1; } };
  let beyaz = 0; const gormeAdim = w => {
    const g = GZ.g = Z().gizli(O.p) || 0, a = A.gor, film = !!G.durum.film; if (S.nefes.acik) GZ.ates = a.ates; else if (GZ.ates > 0) GZ.ates -= w; if (GZ.isik > 0) { GZ.isik -= w * (GZ.gizli ? 2 : 1); /* sise dalan daha çabuk unutulur */ if (GZ.isik <= 0) canSus(); }
    const h = GZ.gizli ? g < a.cik : g > a.gir; GZ.t = h ? GZ.t + w : 0; if (GZ.t > (GZ.gizli ? a.cikS : a.girS)) { GZ.gizli = !GZ.gizli; GZ.t = 0; GE.acik = GZ.gizli; KK.yay('gizlendi', GE); if (GZ.gizli && G.aktif && !G.serbest && !film && bir('sakla')) yaz('Sis seni saklar.', 2.8); }
    if (L.feneri && S.acik && !O.olu && !film && !GZ.gizli && !S.guvende() && !D.baris && Z().huzmede(O.p) > a.esik) bulundu();
    GZ.acikta = GZ.gizli || !S.acik || D.baris || film || O.olu ? 0 : GZ.acikta + w; const ac = 1 - a.acikta[2] * clamp((GZ.acikta - a.acikta[0]) / a.acikta[1], 0, 1); D.yavas = G.serbest ? GZ.isik > 0 ? a.hizli : 1 /* serbest uçuşta son görevin gücü de biriken nişan da yok */ : yavas0 * (GZ.isik > 0 ? Math.min(a.hizli, ac) : ac); if (beyaz > 0) { const e = KK.C.efekt; beyaz = Math.max(0, beyaz - w * 1.6); e.beyaz = beyaz * beyaz * 2.4; } };
  // düşman gücü: 33-gorev.js her aşamada ve her doğuşta sayıları baştan yazar; limanın payı hemen ardından eklenir
  const gucKoy = () => { if (G.id !== 'liman') return; const n = Math.min(G.dusmeAsama, 3); S.kolay = [1, .8, .65, .5][n] * A.guc; yavas0 = [1, 1.15, 1.35, 1.6][n] / A.guc; D.yavas = yavas0; };
  KK.on('asama', () => { L.sureA = 0; gucKoy(); }); KK.on('dogdu', () => { if (G.id !== 'liman') return; if (G.aktif && !G.serbest) gucKoy(); GZ.isik = GZ.ates = 0; canSus(.4); });

  /* ==================== ZAMANLI İŞLER ==================== */
  // patlamalar art arda gelsin diye küçük bir sıra: tür 'gemi' (no: kıvılcımın numarası), 'mavna', 'yapi', 'uyan', 'yaz', 'ses'
  const IS = []; for (let i = 0; i < 48; i++) IS.push({ t: -1, tur: '', o: null, no: 0, a: 0, b: 0 });
  const sonra = L.sonra = (sn, tur, o, no) => { for (let i = 0; i < IS.length; i++) { const q = IS[i]; if (q.t >= 0) continue; q.t = sn; q.tur = tur; q.o = o; q.no = no || 0; return; } };
  const isAdim = w => { for (let i = 0; i < IS.length; i++) { const q = IS[i]; if (q.t < 0) continue; q.t -= w; if (q.t >= 0) continue; q.t = -1; const o = q.o; q.o = null; if (q.tur === 'gemi') { if (o.sag) { o.zNo = q.no; o.vur(9e3, o.x, o.y + 2, o.z, 'top'); } } else if (q.tur === 'mavna') mavnaPatla(o, q.no); else if (q.tur === 'yapi') { if (o.sag) D.yapiYik(o); } else if (q.tur === 'uyan') uyandir(o); else if (q.tur === 'yaz') yaz(o, q.no || 3); } };

  /* ==================== BARUT MAVNALARI ==================== */
  const ZN = new Int16Array(64), MP = { x: 0, y: 0, z: 0, no: 0 }; let kivNo = 0;
  const mavnaKur = (x, z, yon) => {
    const b = { ad: 'Barut mavnası', tur: 'mavna', madde: 'makine', grup: null, onem: 1.5, r: 5.6, can: A.mavna.can, azami: A.mavna.can, x, y: 0, z, yon, p: { x, y: 2.4, z }, sag: true, fitil: -1, no: 0, id: -1, ses: 0, kiv: 0 }; const id = KK.Arac.koy(varMi('barut') ? 'barut' : 'kayik', x, 0, z, yon, { can: 1e6, tayfa: true }); b.id = id >= 0 ? id : -1;
    b.canli = () => b.sag; b.nokta = p => { p.x = b.x; p.y = 2.4; p.z = b.z; };
    b.vur = (mk, vx, vy, vz, tr) => { if (!b.sag) return; b.can -= mk; if (tr === 'nefes' && b.fitil < 0 && b.can > 0 && b.can < b.azami * .75 && !b.ses) { b.ses = 1; S.ses('tutustu', b.x, 2, b.z, 1); } if (b.can <= 0 && b.fitil < 0) mavnaYak(b, tr === 'nefes' ? A.mavna.fitil[0] + R() * A.mavna.fitil[1] : .05, 0); };
    BR.push(b); S.hedefEkle(b); return b; };
  // fitil: no 0 ise yeni bir kıvılcım başlar; zincirde aynı numara sürer
  const mavnaYak = (b, sn, no) => { if (!b.sag || b.fitil >= 0) return; b.fitil = sn; b.no = no || (kivNo = kivNo % 60 + 1, ZN[kivNo] = 0, kivNo); if (sn > .2) { S.ses('cizirti', b.x, 2, b.z, 1.2); if (b.id >= 0) KK.Arac.yak(b.id, 1); } sonra(sn, 'mavna', b, b.no); };
  const mavnaSil = b => { b.sag = false; b.can = 0; S.hedefSil(b); if (b.id >= 0) KK.Arac.sil(b.id); b.id = -1; };
  const mavnaPatla = (b, no) => {
    if (!b.sag) return; const a = A.mavna, x = b.x, z = b.z; b.sag = false; b.can = 0; const buyuk = ZN[no] === 0 && !b.zincir;
    S.patlat(x, 2.2, z, 36, 1.2, 'fici', -1); KK.Efekt.patla(x + 5, 7, z - 4, 2.5, 'ates'); KK.Efekt.patla(x - 6, 3, z + 5, 2, 'barut'); KK.Efekt.sok(x, 2, z, 95); KK.Efekt.sicrat(x, z, 17, 0, 0); KK.Efekt.kivilcim(x, 6, z, 40, 34); KK.Efekt.toz(x, 3, z, 15); if (KK.Su.halka) KK.Su.halka(x, z, 2.4);
    S.ses('patlama', x, 3, z, 1.5, .72); S.ses('kule', x, 8, z, 1, .78); if (KK.Kamera.salla) KK.Kamera.salla(1, x, 2, z); if (b.id >= 0) KK.Arac.kir(b.id, x, 1.2, z, 2); if (buyuk && KK.Ana && KK.Ana.yavaslat && !O.olu) KK.Ana.yavaslat(.32, 1); L.delik(x, z, A.delik.mavna[0], A.delik.mavna[1]);
    const dx = O.p.x - x, dy = O.p.y - 3, dz = O.p.z - z, d = uz3(dx, dy, dz) || 1; if (d < a.itR && !O.olu) { const k = a.itme * (1 - d / a.itR); S.it(dx / d * k, dy / d * k * .6 + k * .35, dz / d * k); }
    S.oldurdu('mavna', x, 3, z, null); MP.x = x; MP.y = 3; MP.z = z; MP.no = no; KK.yay('mavnaPatladi', MP);
    for (let i = 0; i < D.kayiklar.length; i++) { const g = D.kayiklar[i]; if (!g.sag) continue; const u = Math.max(0, uz3(g.x - x, 0, g.z - z) - g.a.r * .7); if (u < a.r) sonra(.22 + u / 95 + R() * .45, 'gemi', g, no); else if (u < a.yak) { g.zNo = no; g.vur(g.azami * (A.filo.yan + .08), g.x, 3, g.z, 'top'); } }
    for (let i = 0; i < BR.length; i++) { const q = BR[i]; if (q === b || !q.sag || q.fitil >= 0 || uz3(q.x - x, 0, q.z - z) > a.zincir) continue; q.zincir = true; mavnaYak(q, a.zincirF[0] + R() * a.zincirF[1], no); } gurultu(x, z, A.filo.gurultu, .8, 3.4); };
  const mavnaAdim = w => { for (let i = 0; i < BR.length; i++) { const b = BR[i]; if (!b.sag || b.fitil < 0) continue; b.kiv -= w; if (b.kiv <= 0) { b.kiv = .07; KK.Efekt.kivilcim(b.x + (R() - .5) * 5, 2.6, b.z + (R() - .5) * 5, 4, 7); } } };

  /* ==================== FİLO ==================== */
  // demirdeki gemiler uyur (nöbetçi bile): adamı ve balistası susar. Gürültü uyandırır
  const uyut = g => { g.uyur = true; g.uyan = false; if (g.bal) { g.bal.uyku = true; g.bal.ty = 3.4; g.bal.tz = -2.5; } }, uyandir = g => { if (!g.sag || !g.uyur) return; g.uyur = false; if (g.bal) { g.bal.uyku = false; g.bal.durum = 1; g.bal.t = -R(); } S.ses('bagir', g.x, 6, g.z, 1); };
  const gurultu = (x, z, r, a, b) => { for (let i = 0; i < D.kayiklar.length; i++) { const g = D.kayiklar[i]; if (!g.uyur || g.uyan || !g.sag) continue; const u = uz3(g.x - x, 0, g.z - z); if (u < r) { g.uyan = true; sonra(a + b * u / r + R() * .8, 'uyan', g, 0); } } };
  // kaçış: ağza en yakın iki sağlam gemi demir alır, Demir Nine'nin çıkacağı yoldan açılır
  const kacir = () => {
    const B = G.Y.burc1, r = L.rota; let n = 0; for (let k = 0; k < A.filo.kacar; k++) { let en = null, es = 1e9; for (let i = 0; i < D.kayiklar.length; i++) { const g = D.kayiklar[i]; if (g.grup !== 'filo' || !g.sag || g.kacar || g.yan > 0 || g.zNo) continue; const u = Math.abs(g.z - B.z) + (g.can < g.azami ? 60 : 0); if (u < es) { es = u; en = g; } } if (!en || !r) break;
      const s = k ? 1 : -1, y = [[en.x, en.z]]; for (let i = 1; i < r.length - 1; i++) { const p = r[i], q = r[i + 1], h = Math.atan2(q[0] - p[0], -(q[1] - p[1])); y.push([p[0] + Math.cos(h) * 30 * s, p[1] + Math.sin(h) * 30 * s]); } y.push([r[r.length - 1][0] + 60 * s, r[r.length - 1][1]]); en.yol = y; en.i = 1; en.hizli = A.filo.kacHiz; en.kacar = true; uyandir(en); n++; }
    if (n) { S.ses('boru', G.Y.koy_ici.x, 20, G.Y.koy_ici.z, 1.1, 1.1); yaz(n > 1 ? 'İki gemi demir aldı, kaçıyor!' : 'Bir gemi demir aldı, kaçıyor!', 3); } return n; };
  const GK = { x: 0, z: 0 }; let ilkBatan = 0, kacT = 0, filoT = 0;
  const filoAdim = w => {
    let batan = 0; for (let i = 0; i < D.kayiklar.length; i++) { const g = D.kayiklar[i]; if (!g.sag) { if (g.zNo && !g.zSay) { g.zSay = true; if (++ZN[g.zNo] > L.enZincir) L.enZincir = ZN[g.zNo]; if (ZN[g.zNo] === 4) G.madalyaVer('fitil'); } if (g.grup === 'filo') { batan++; if (!g.duydu) { g.duydu = true; gurultu(g.x, g.z, A.filo.gurultu * .7, .6, 3); /* batan geminin barutu yanındaki mavnayı da yakar */ for (let j = 0; j < BR.length; j++) { const b = BR[j]; if (b.sag && b.fitil < 0 && uz3(b.x - g.x, 0, b.z - g.z) < 46) mavnaYak(b, 1 + R(), g.zNo || 0); } } } continue; } if (g.uyur && !g.uyan && g.can < g.azami) { g.uyan = true; sonra(.5, 'uyan', g, 0); }
      if (g.kacar && g.z > G.Y.burc1.z + A.filo.cik) { g.sag = false; g.var = false; S.hedefSil(g); if (g.id >= 0) KK.Arac.sil(g.id); g.id = -1; for (const b of D.birimler) if (b.var && b.tas === g) D.birak(b); L.kacan++; GK.x = g.x; GK.z = g.z; KK.yay('gemiKacti', GK); yaz(bir('kacti') ? 'Biri sisin içinde kayboldu.' : 'Öteki de kaçtı.', 2.6); } }
    if (as() !== 'filo') { filoT = 0; return; } filoT += w; if (batan && !ilkBatan) ilkBatan = filoT; if (!kacT && (ilkBatan && filoT > ilkBatan + A.filo.kac[0] || filoT > A.filo.kac[1])) { kacT = 1; kacir(); } };
  const as = () => G.aktif && !G.serbest ? G.durum.asama : null;

  /* ==================== ŞAMANDIRALAR ==================== */
  const SM = [], SF = { fener: 0 }; let smSes = -1, smAd = -1; const SG = { x: 0, y: 0, z: 0, guc: 0, perde: 1.7 };
  const samandiraAdim = w => {
    const c = L.can, y = G.Y.sm; if (!SM.length) return; let k = -1; if (as() === 'can') { k = Math.min(c.i, SM.length - 1); const q = SM[k]; y.x = q.x; y.y = su(q.x, q.z) + 3.2; y.z = q.z; c.t += w; const d = uz3(q.x - O.p.x, 0, q.z - O.p.z), t = L.tepe(q.x, q.z) || A.sis.tepe; if (c.i < SM.length && d < A.can.r + c.t * A.can.buyu && O.p.y < t + A.can.ust + c.t * .5) { c.i++; c.t = 0; S.ses('onay', q.x, 4, q.z, .5, 1 + c.i * .12); KK.Efekt.kivilcim(q.x, 4.5, q.z, 10, 6); if (KK.Su.halka) KK.Su.halka(q.x, q.z, .5); } }
    else { let e = 1e9; for (let i = 0; i < SM.length; i++) { const d = uz3(SM[i].x - O.p.x, 0, SM[i].z - O.p.z); if (d < e) { e = d; k = i; } } if (e > A.can.cal) k = -1; }
    if (k !== smAd) { if (smSes !== -1) KK.Ses.donguSil(smSes, .8); smSes = -1; smAd = k; if (k >= 0) { SG.x = SM[k].x; SG.y = 4; SG.z = SM[k].z; SG.guc = as() === 'can' ? .62 : .3; const id = KK.Ses.dongu('can', SG); smSes = id === undefined || id === null ? -1 : id; } }
    for (let i = 0; i < SM.length; i++) { const q = SM[i]; if (uz3(q.x - O.p.x, 0, q.z - O.p.z) > 420) continue; const g = i === k ? 1 : .5; if (q.id >= 0) { if (q.g !== g) { q.g = SF.fener = g; KK.Arac.ayar(q.id, SF); } if (KK.Arac.yer(q.id, 'fener', 0, YR)) { isik(YR.x, YR.y, YR.z, 34, A.lamba.k, 1.5 * g); continue; } } isik(q.x, 4.4, q.z, 34, A.lamba.k, 1.5 * g); } };

  /* ==================== IŞIKLAR ==================== */
  // duran fenerler (rıhtım, sokak, zincir) ile gemilerin fenerleri sisin içinde ışıyan toptur (KK.Sis.fenerler); kameranın yanındakiler KK.Isik ile çevresini de aydınlatır
  const LM = [], FN = [], isik = (x, y, z, r, k, g) => { if (KK.Isik) KK.Isik.ekle(x, y, z, r, k, g); }, FY = { x: 0, y: 0, z: 0 };
  const gemiFeneri = g => { const b = g.tur === 'gemi', n = b ? 13 : 7; FY.x = g.x - Math.sin(g.yon) * n; FY.y = g.y + (b ? 9.4 : 3.6); FY.z = g.z + Math.cos(g.yon) * n; return FY; };
  const fenerKoy = () => { FN.length = 0; const l = LM.map(q => [q[0], q[1], q[2], q[3]]); for (const q of SM) l.push([q.x, 4.4, q.z, 12]); for (const b of BR) { FN.push({ i: l.length, o: b, g: 1 }); l.push([b.x, 3.4, b.z, 6]); } for (const g of D.kayiklar) { const y = gemiFeneri(g); FN.push({ i: l.length, o: g, g: 1 }); l.push([y.x, y.y, y.z, g.tur === 'gemi' ? 8 : 6]); } if (KK.Sis && KK.Sis.fenerler) KK.Sis.fenerler(l); };
  const zincirSon = [1e9, 1e9]; // zincirin fenerleri LM'de hangi aralıkta: düşünce söner
  const isikAdim = () => {
    const c = KK.U.uGoz.value, r2 = A.lamba.r * A.lamba.r, Q = KK.Sis && KK.Sis.fenerAyar ? KK.Sis : null; for (let i = 0; i < LM.length; i++) { const q = LM[i], dx = q[0] - c.x, dz = q[2] - c.z; if (dx * dx + dz * dz < r2 * (Q ? .2 : 1) && !(L.zincirYok && i >= zincirSon[0] && i < zincirSon[1])) isik(q[0], q[1], q[2], q[3] * 1.6, A.lamba.k, .5); }
    for (let i = 0; i < FN.length; i++) { const q = FN[i], g = q.o; if (!g.sag) { if (q.g) { q.g = 0; if (Q) Q.fenerAyar(q.i, g.x, -9, g.z, 0); } continue; } const b = g.tur === 'mavna', y = b ? g.p : gemiFeneri(g); if (Q && g.hiz > .2) Q.fenerAyar(q.i, y.x, y.y, y.z, 1); const dx = y.x - c.x, dz = y.z - c.z; if (dx * dx + dz * dz < r2 * (Q ? .4 : 2)) isik(y.x, y.y + (b ? 1 : 0), y.z, b ? 15 : g.tur === 'gemi' ? 24 : 16, A.lamba.gemi, b && g.fitil >= 0 ? 2.4 : .7); } };

  /* ==================== KEMERLER ==================== */
  // taş kemerden geçiş: kapının düzlemini genişliği ve boyu içinde kesmek. İkisinden de geçene madalya
  const KM = []; const kemerAdim = () => { for (let i = 0; i < KM.length; i++) { const q = KM[i], k = q.k; if (q.gecti) continue; const s = Math.sin(k.yon), c = Math.cos(k.yon), dx = O.p.x - k.x, dz = O.p.z - k.z, il = dx * s - dz * c, ya = dx * c + dz * s, y = O.p.y - (k.y || 0), f = il < 0 ? -1 : 1; if (Math.abs(il) < 30 && q.yan && f !== q.yan && Math.abs(ya) < k.acik[0] * .5 && y < k.acik[1] + 2 && y > -1) { q.gecti = true; let n = 0; for (const a of KM) if (a.gecti) n++; if (n === KM.length && !G.serbest) G.madalyaVer('kemerler'); else yaz(n === 1 ? 'Kemerin altından geçtin. Bir tane daha var.' : 'Kemerden geçtin!', 2.8); } q.yan = Math.abs(il) < 30 ? f : 0; } };

  /* ==================== YUMURTA: köpüklerin arasındaki sandık ==================== */
  const KS = { id: -1, x: 0, y: 0, z: 0, yon: 0, vx: 0, vz: 0, t: 0 }, EK = { renk: 1, yon: 0 }, YA = { x: 0, y: 0, z: 0, yon: 0 };
  const kasaKoy = (x, z, yon) => { if (KS.id >= 0) KK.Arac.sil(KS.id); KS.x = x; KS.z = z; KS.yon = yon || 0; KS.vx = (R() - .5) * .8; KS.vz = (R() - .5) * .8; KS.t = 0; const id = KK.Arac.koy(varMi('kasa') ? 'kasa' : 'kafes', x, su(x, z), z, KS.yon, { renk: -1 }); KS.id = id >= 0 ? id : -1; EK.renk = A.yumurta.renk; EK.yon = KS.yon; return S.esyaKoy('yumurta', x, su(x, z) + .4, z, EK); };
  // gemi battığı yerin yanında; patron yoksa (yarım kalan görev) rotanın ortasında
  const yumurtaKoy = () => { const b = P.b, r = L.rota; let x, z; if (b && b.sandik) { x = b.sandik.x; z = b.sandik.z; } else { const i = Math.min(r.length - 1, 2); x = (r[1][0] + r[i][0] * 2) / 3; z = (r[1][1] + r[i][1] * 2) / 3; } return kasaKoy(x, z, R() * 6); };
  const kapta = e => { const pn = S.pence; if (pn.tut || pn.gel || O.olu) return; pn.hedef = null; pn.gel = e; pn.t = 0; pn.bx = e.x; pn.by = e.y; pn.bz = e.z; KK.Efekt.sicrat(e.x, e.z, 3.4, O.v.x * .3, O.v.z * .3); S.ses('su_buyuk', e.x, 1, e.z, .8, 1.15); };
  const yumurtaAdim = w => {
    const e = G.yumurta; if (KS.id >= 0) { KS.t += w; KS.x += KS.vx * w; KS.z += KS.vz * w; if (KS.t > 20) KS.vx = KS.vz = 0; KS.yon += .05 * w; YA.x = KS.x; YA.z = KS.z; YA.yon = KS.yon; if (!varMi('kasa')) YA.y = su(KS.x, KS.z) - .5; else delete YA.y; KK.Arac.ayar(KS.id, YA); }
    if (!e || !G.aktif || S.pence.gel === e) return; if (e.yer === 1) { if (KS.id >= 0 && KK.Arac.yer(KS.id, 'yuk', 0, YR)) { e.x = YR.x; e.y = YR.y; e.z = YR.z; } else { e.x = KS.x; e.z = KS.z; e.y = su(e.x, e.z) + .25; } if (e.id >= 0) KK.Arac.ayar(e.id, e); isik(e.x, e.y + 1.4, e.z, 26, A.yumurta.isik, .8 + .4 * Math.sin(T * 2.4)); if ((T * 3 | 0) !== ((T - w) * 3 | 0) && KK.Su.halka) KK.Su.halka(e.x + (R() - .5) * 3, e.z + (R() - .5) * 3, .16);
      if (as() !== 'yumurta') return; const a = A.yumurta, c = L.alT += w, d = uz3(e.x - O.p.x, 0, e.z - O.p.z), hz = uz3(O.v.x, O.v.y, O.v.z); if (d < Math.min(a.en, a.r + Math.max(0, c - 12) * a.buyu) && O.yer < a.yuk + Math.max(0, c - 14) * .5 && hz < a.hiz) kapta(e); } };

  /* ==================== BALİNA ==================== */
  const BL = { id: -1, t: 0, x: 0, z: 0 }, BE = { x: 0, z: 0 }, BO = { x: 0, z: 0, yon: 0, boy: 1 };
  const balina = L.balina = () => { // önünde, güneşten yana sisi yarıp sıçrar
    const s = Math.sin(O.yon), c = Math.cos(O.yon), a = A.balina; for (const [u, y] of [[a.on, a.yan], [a.on, -a.yan], [a.on * 1.4, a.yan * .5], [a.on * 1.4, -a.yan], [a.on * .9, a.yan * 1.6]]) { const x = O.p.x + s * u + c * y, z = O.p.z - c * u + s * y; let kuru = false; for (let k = 0; k < 8 && !kuru; k++) if (yuk(x + Math.cos(k * .785) * 20, z + Math.sin(k * .785) * 20) > a.derin) kuru = true; if (kuru) continue;
      if (BL.id >= 0) KK.Arac.sil(BL.id); const id = varMi('balina') ? KK.Arac.koy('balina', x, -8, z, O.yon + (y > 0 ? -.5 : .5), BO) : -1; BL.id = id >= 0 ? id : -1; BL.x = x; BL.z = z; BO.x = x; BO.z = z; BO.yon = O.yon + (y > 0 ? -.5 : .5); const q = KK.Arac.balina, sn = q && q.oyna && BL.id >= 0 ? q.oyna(BL.id, 'sicra', BO) : 0; BL.t = (sn || 0) + 2.5; L.delik(x, z, 46, 9, 'balina'); if (!sn) { KK.Efekt.sicrat(x, z, 11, 0, 0); S.ses('su_buyuk', x, 2, z, 1.4, .7); }
      if (KK.Kamera.goster) KK.Kamera.goster(x, 9, z, a.sure); BE.x = x; BE.z = z; KK.yay('balina', BE); return true; } return false; };

  /* ==================== EKRANDAKİ TEK İŞARET ==================== */
  // gizliyken resmin kenarı usulca soğur. Yalnız saydamlık değişir
  let pr = null, prK = 0; const perdeKur = () => { if (pr || KK.NODE || typeof document === 'undefined') return; const k = document.querySelector('.hud'); if (!k) return; pr = document.createElement('div'); pr.style.cssText = 'left:0;top:0;width:25%;height:25%;transform-origin:0 0;transform:scale(4.02);opacity:0;transition:opacity .55s;pointer-events:none;background:radial-gradient(ellipse at center,rgba(38,82,112,0) 46%,rgba(30,72,104,.30) 78%,rgba(16,44,70,.60) 100%)'; k.insertBefore(pr, k.firstChild); };
  const perdeAdim = () => { if (!pr) return; const h = bende() && G.aktif && !G.durum.film && !O.olu && GZ.gizli && GZ.ates <= 0 && GZ.isik <= 0 ? 1 : 0; if (h !== prK) { prK = h; pr.style.opacity = h ? '.9' : '0'; } };

  /* ==================== DOĞUŞ YERİ ==================== */
  // sisin içinde, hedefe bakan, kayasız bir su şeridi; balistaların dibinde değil
  const YN = { x: 0, y: 0, z: 0 }, YI = { x: 0, y: 0, z: 0 };
  L.dogum = (g, h) => { if (!h) return null; const a = A.dogum, e = g.Y.basla, m = P.b && P.durum ? P.b : null; let en = null, ep = -1e9; for (let k = 0; k < 20; k++) { const c = k / 20 * TAU; for (const r of a.r) { const x = h.x + Math.sin(c) * r, z = h.z + Math.cos(c) * r; if (uz3(x, 0, z) > 1690 || yuk(x, z) > -4) continue; const L0 = uz3(h.x - x, 0, h.z - z), sx = (h.x - x) / L0, sz = (h.z - z) / L0; let p = -uz3(x - e.x, 0, z - e.z) * .015, kapali = 0; for (let u = -34; u < Math.min(150, L0 - 50); u += 14) { YN.x = x + sx * u; YN.y = 14; YN.z = z + sz * u; YI.x = YI.y = YI.z = 0; if (yuk(YN.x, YN.z) > -1 || KK.Arazi.carp(YN, 13, YI) || KK.Yapi.carp(YN, 13, YI)) kapali += u < 60 ? 3 : 1; } p -= kapali * 30;
        for (const q of D.makineler) { const u = q.sag && !q.uyku ? uz3(q.x - x, 0, q.z - z) : 999; if (u < 210) p -= (210 - u) * (q.tas ? .4 : .8); if (u < a.uzak && !q.tas) p -= 90; } if (m) p += 45 * -Math.cos(Math.atan2(x - h.x, -(z - h.z)) - m.yon); /* kaçan geminin arkasından */ if (p > ep) { ep = p; en = en || { x: 0, y: a.y, z: 0, yon: 0 }; en.x = x; en.y = clamp((L.tepe(x, z) || A.sis.tepe) - 9, 9, a.y); en.z = z; en.yon = Math.atan2(h.x - x, -(h.z - z)); } } } return en; };

  /* ==================== ADIM ==================== */
  let T = 0, sonL = null; const adim = (dt, w) => {
    if (!bende()) { /* harita kapandı: çalan çan başka ekranda sürmesin */ if (canId !== -1) canSus(.3); if (smSes !== -1) { KK.Ses.donguSil(smSes, .3); smSes = smAd = -1; } if (pr) perdeAdim(); return; } uyutHepsi(); T += w; if (Z() === V) V.adim(w); const film = !!G.durum.film; gormeAdim(w); isAdim(w); mavnaAdim(w); zincirAdim(w); filoAdim(w); samandiraAdim(w); isikAdim(); yumurtaAdim(w); if (BL.id >= 0 && (BL.t -= w) <= 0) { KK.Arac.sil(BL.id); BL.id = -1; }
    if (G.aktif && !film && !O.olu) { kemerAdim(); const a = as(), d = G.durum, i = G.isaret, sb = A.sabir[a]; if (sb) { L.sureA += w; S.sabirK = Math.max(S.sabirK, 1 + clamp((L.sureA - sb[0]) / sb[1], 0, sb[2])); } if (a === 'sis') { const t = L.tepe(O.p.x, O.p.z) || A.sis.tepe, f = O.p.y - t; if (f < -A.sis.alt * .5 || L.asT > 25 && f < (L.asT - 25) * .8) /* inemeyene giderek hoşgörülü */ L.sisT += w; L.asT += w; if (i) { i.m = Math.max(0, Math.round(f + A.sis.alt)); i.sayi = true; } } else if (a === 'patron' && P.b && P.b.odak && i) { /* işaret geminin ortasında değil, şu an vurulacak yerinde */ const o = P.b.odak; i.p.x = o.x; i.p.y = o.y + 3; i.p.z = o.z; d.uzaklik = uz3(o.x - O.p.x, o.y - O.p.y, o.z - O.p.z); } }
    else if (!G.aktif && smSes !== -1) { KK.Ses.donguSil(smSes, .6); smSes = -1; smAd = -1; } if (!G.aktif && canId !== -1) canSus(.6); perdeAdim(); };
  let sistemVar = false; const sistem = () => { if (sistemVar || !KK.Ana) return; sistemVar = true; KK.Ana.sistem({ ad: 'liman', sira: 31, adim }); };

  /* ==================== OLAYLAR ==================== */
  KK.on('kontrol', o => { if (o && o.bolum === 'liman' && o.veri) o.veri.isik = GZ.bulunma; }); // ışığa yakalanma sayısı kontrol noktasına yazılır, yarım kalan görev onu geri okur (surdur)
  KK.on('topAt', () => { if (G.id === 'liman') GZ.ates = Math.max(GZ.ates, A.gor.top); });
  KK.on('kukredi', q => { if (bende()) L.delik(q.x, q.z, A.delik.kukre[0], A.delik.kukre[1]); });
  KK.on('patladi', q => { if (bende() && q.kim !== 'dusman') gurultu(q.x, q.z, A.filo.gurultu * .55, 1, 4); });
  KK.on('yapiDustu', h => {
    if (!bende() || !h) return; const say = S.sayma !== false; if (h.grup === 'fener') { fenerSondu(say); return; }
    if (h.grup === 'burc') { if (say) gurultu(h.x, h.z, 600, 3, 9); if (!L.zincirYok) { L.zincirYok = true; zincirDus.t = say ? 1.1 : 0; zincirDus.v = uz3(h.x - G.Y.burc2.x, 0, h.z - G.Y.burc2.z) < 60 ? 1 : 0; if (!say) zincirAdim(0); else sonra(3.2, 'yaz', 'Zincir düştü. Limanın ağzı açık.', 3); } } });
  // liman zinciri (iki yarım, tür zincir1 ve zincir2; hedef değildir): düşen burcun tarafından boşalır
  const zincirDus = { t: -1, v: 0 }, zincirAdim = w => { if (zincirDus.t < 0) return; zincirDus.t -= w; if (zincirDus.t > 0) return; zincirDus.t = -1; const y = KK.Yapi.liste || []; for (let i = 0; i < y.length; i++) { const a = y[i].t && y[i].t.ad || y[i].tur; if (a !== 'zincir1' && a !== 'zincir2') continue; if (KK.Yapi.yik) KK.Yapi.yik(y[i].id, 0, 0, 'top', zincirDus.v); if (KK.Sis && KK.Sis.fenerAyar) for (let k = zincirSon[0]; k < zincirSon[1]; k++) KK.Sis.fenerAyar(k, LM[k][0], -9, LM[k][2], 0); } };
  // fener söndü: huzme biter, sis yırtılır, çanlar susar. Işığa hiç yakalanmayana madalya
  const fenerSondu = say => { const f = L.feneri; if (!f) return; L.feneri = null; GZ.isik = 0; canSus(); huzmeKoy(false, f); if (!say) return; L.delik(f.x, f.z, A.delik.fener[0], A.delik.fener[1]); if (G.aktif && !G.serbest) { sonra(1.7, 'yaz', 'Fener söndü. Artık kör bakıyorlar.', 3.4); if (!GZ.bulunma) G.madalyaVer('golge'); } };
  const huzmeKoy = (acik, f) => { const o = { x: f.x, y: f.y, z: f.z, tur: A.huzme.tur, egim: A.huzme.egim, aci: A.huzme.aci, acik }; V.huzme(o); if (KK.Sis && KK.Sis.huzme) KK.Sis.huzme(o); };

  /* ==================== YERLEŞİM ==================== */
  // yerin kendi ekseninde (sağ, ileri) -> harita
  const yer = KK.BolumYer, yonu = (dx, dz) => Math.atan2(dx, -dz);
  // çevresi r kadar derin su olan en yakın yer (devriyenin turu kayaya binmesin)
  const acikSu = L.acikSu = (x, z, r, uz) => { const iyi = (a, b) => { for (let i = 0; i < 12; i++) for (const k of [.35, .7, 1]) if (yuk(a + Math.cos(i * .5236) * r * k, b + Math.sin(i * .5236) * r * k) > -2.5) return false; return yuk(a, b) < -2.5; }; if (iyi(x, z)) return [x, z]; for (let u = 14; u <= uz; u += 14) for (let i = 0; i < 16; i++) { const a = x + Math.cos(i * .3927) * u, b = z + Math.sin(i * .3927) * u; if (iyi(a, b)) return [a, b]; } return [x, z]; };
  // kale_liman.json'daki bir yeri oturt; f(yapı) dosyadaki kaydı bu görevin sayılarına çevirir
  const oturt = (l, Y, K, ad, f) => {
    const p = Y[ad], k = K && K[ad]; if (!p || !k || !k.yapilar) return false; const q = Object.assign({}, k, { yapilar: k.yapilar.map(y => f ? f(Object.assign({}, y)) || y : y) }); KK.Yapi.yerlestir(l, p, q); const t = KK.Yapi.turler && KK.Yapi.turler.mangal, a = t && t.b && t.b.isaret || [0, 1.55, 0, .45];
    for (const m of k.yapilar) if (m.tur === 'mangal') { const n = yer(p, m.sag, m.ileri, 0); l.mangallar.push({ x: n.x, y: (m.kot === undefined ? yuk(n.x, n.z) : m.kot) + a[1], z: n.z, r: a[3] * 1.35, alarm: false }); } if (ad === 'burc1') zincirSon[0] = LM.length; for (const i of k.isiklar || []) LM.push([i[0], i[1], i[2], i[3] || 8]); if (ad === 'burc1') zincirSon[1] = LM.length; return true; }; // isiklar: dünya koordinatı
  // yapı verisi yoksa: yalın fener ve burçlar
  const yalin = (l, Y) => { const f = Y.fener, q = yer(f, 0, 24, f.y); l.yapilar.push({ tur: 'kule_fener', x: q.x, y: f.y, z: q.z, yon: f.yon, sinif: 'kule', grup: 'fener', kimlik: 'fener', can: A.fener.can, onem: 1.4, boy: 38, r: 5, ad: 'Deniz feneri' }); l.mangalar.push(Object.assign(yer(f, 3, 6), { yon: f.yon, n: 5, grup: 'fenerOkcu' })); for (const ad of ['burc1', 'burc2']) { const p = Y[ad]; l.yapilar.push({ tur: 'kule_burc', x: p.x, y: p.y, z: p.z, yon: p.yon, sinif: 'kule', grup: 'burc', kimlik: ad, can: A.burc.can, onem: 1.3, boy: 18, r: 13, ad: 'Liman burcu' }); for (const [s, i, d] of [[-7.5, 4, -1.08], [0, 8.5, 0], [7.5, 4, 1.08]]) l.makineler.push(Object.assign(yer(p, s, i, p.y + 18.4), { tur: 'balista', yon: p.yon + d, grup: 'savunma', ust: ad })); l.makineler.push(Object.assign(yer(p, -6, -25), { tur: 'mancinik', yon: p.yon, grup: 'avluMancinik' })); l.mangalar.push(Object.assign(yer(p, 0, 9, p.y + 18), { yon: p.yon, n: 6, kule: 8, grup: 'burcOkcu', ust: ad })); } };
  const yerlesim = (Y, K) => {
    const l = { yapilar: [], makineler: [], mangalar: [], kayiklar: [], canlilar: [], esyalar: [], kuslar: [], mangallar: [], patron: null, kafes: null }, H = KK.Arazi.harita && KK.Arazi.harita.yer ? KK.Arazi.harita : {}, ko = Y.koy_ici; sistem(); perdeKur();
    // bu uçuşun durumu baştan
    L.sureA = 0; canSus(.1); if (smSes !== -1) KK.Ses.donguSil(smSes, .1); smSes = smAd = -1; for (const a in SOZ) delete SOZ[a]; for (const q of IS) { q.t = -1; q.o = null; } BR.length = SM.length = KM.length = LM.length = FN.length = V.d.length = 0; ZN.fill(0); kivNo = 0; Object.assign(GZ, { gizli: false, g: 0, t: 0, ates: 0, isik: 0, bulunma: 0, acikta: 0 }); L.can.i = L.can.t = 0; L.sisT = L.asT = L.alT = L.kacan = L.enZincir = 0; L.zincirYok = false; zincirDus.t = -1; zincirSon[0] = zincirSon[1] = 1e9; ilkBatan = kacT = filoT = 0; KS.id = BL.id = -1; beyaz = 0; T = 0; if (KK.C && KK.C.efekt) KK.C.efekt.beyaz = 0;
    if (H.sis) { A.sis.tepe = H.sis.tepe || A.sis.tepe; A.sis.dalga = H.sis.dalga === undefined ? A.sis.dalga : H.sis.dalga; } Y.kale = Y.burc1; /* motor 'kale' adını boru sesinin yeri olarak okur */ L.rota = H.rota || [[ko.x + 190, ko.z - 310], [ko.x, ko.z + 540], [ko.x - 180, ko.z + 1230], [ko.x - 630, ko.z + 2080]];
    // yapılar
    const fk = y => { if (y.tur === 'fener') y.can = A.fener.can; return y; }, bk = y => { if (y.grup === 'burc1' || y.grup === 'burc2') { y.grup = 'burc'; y.can = A.burc.can; } else if (y.grup === 'burcKule') y.can = A.burc.kule; return y; }, lk = y => { if (y.sinif === 'ev') y.say = 'ev'; return y; };
    if (!(oturt(l, Y, K, 'fener', fk) && oturt(l, Y, K, 'burc1', bk) && oturt(l, Y, K, 'burc2', bk))) { l.yapilar.length = l.makineler.length = l.mangalar.length = 0; yalin(l, Y); } oturt(l, Y, K, 'liman', lk);
    const f = Y.fener, m = K && K.fener && K.fener.mercek, fy = m && m.x !== undefined ? m : yer(f, 0, 24, f.y + 33); L.feneri = { x: fy.x, y: fy.y, z: fy.z }; huzmeKoy(true, L.feneri);
    // şamandıralar ve yanlarından geçen iki devriye kayığı
    for (const s of H.samandira || [[-1020, 1195], [-790, 840], [-590, 560]]) { const id = varMi('samandira') ? KK.Arac.koy('samandira', s[0], 0, s[1], R() * 6) : -1; SM.push({ x: s[0], z: s[1], id: id >= 0 ? id : -1 }); } L.can.n = SM.length; Y.sm = { x: SM[0].x, y: 3, z: SM[0].z, yon: 0 };
    for (let i = 0; i < SM.length - 1; i++) { const a = SM[i], b = SM[i + 1], h = yonu(b.x - a.x, b.z - a.z), r = A.devriye.r, c = acikSu((a.x + b.x) / 2 + Math.cos(h) * 60, (a.z + b.z) / 2 + Math.sin(h) * 60, r + 14, 170); l.kayiklar.push({ grup: 'devriye', okcu: A.devriye.okcu, yol: [0, 1, 2, 3].map(k => [c[0] + Math.cos(k * 1.571 + i) * r, c[1] + Math.sin(k * 1.571 + i) * r]) }); }
    // filo: gemiler barut mavnalarının çevresine demirlemiştir; biri ağza yakın, tek başına
    const B = H.barut && H.barut.length > 2 ? H.barut : [[ko.x - 80, ko.z - 70], [ko.x + 150, ko.z - 140], [ko.x + 270, ko.z - 90]], bx = B[2][0] - B[1][0], bz = B[2][1] - B[1][1], bu = uz3(bx, 0, bz) || 1, ex = bx / bu, ez = bz / bu, rz = 190 * DER, mv = A.mavna, gemi = (x, z, yon) => l.kayiklar.push({ tur: 'gemi', grup: 'filo', okcu: A.filo.okcu, can: A.filo.can, onem: 1.15, x, z, yon });
    const kume = [[B[0][0], B[0][1], Math.cos(.5), Math.sin(.5)], [B[1][0] + ex * mv.ara / 2, B[1][1] + ez * mv.ara / 2, ex, ez]]; mavnaKur(B[0][0], B[0][1], rz + .4); mavnaKur(B[1][0], B[1][1], rz - .3); mavnaKur(B[1][0] + ex * mv.ara, B[1][1] + ez * mv.ara, rz + .2); kume.forEach((q, i) => { for (const [u, e, d] of mv.kume[i]) gemi(q[0] + q[2] * u - q[3] * e, q[1] + q[3] * u + q[2] * e, rz + d * DER); });
    const T1 = H.gemi && H.gemi.length ? H.gemi[H.gemi.length - 1] : [ko.x, ko.z + 240, 180]; gemi(T1[0], T1[1], T1[2] * DER);
    // kemerler, kuşlar
    for (const a of ['kemer1', 'kemer2']) if (Y[a] && Y[a].acik) KM.push({ k: Y[a], yan: 0, gecti: false });
    l.kuslar.push({ tur: 'marti', x: SM[0].x + 90, y: 46, z: SM[0].z - 60, n: 8, r: 34 }, { tur: 'marti', x: f.x, y: f.y + 48, z: f.z + 40, n: 7, r: 40 }, { tur: 'marti', x: Y.liman.x, y: 44, z: Y.liman.z + 60, n: 9, r: 60 }, { tur: 'karga', x: Y.burc2.x, y: Y.burc2.y + 40, z: Y.burc2.z, n: 5, r: 26 });
    // Demir Nine taş rıhtıma iskele yanıyla yanaşmıştır; oradan rotasına çıkar
    const i1 = Y.iskele1, yp = i1 ? Object.assign(yer(i1, 3, 12.4, 0), { yon: M.wrap(i1.yon - Math.PI / 2) }) : { x: L.rota[0][0], z: L.rota[0][1], yon: yonu(L.rota[1][0] - L.rota[0][0], L.rota[1][1] - L.rota[0][1]) }; l.patron = { tur: 'demirnine', x: yp.x, y: 0, z: yp.z, yon: yp.yon, rota: i1 ? [[yp.x, yp.z], [yp.x + Math.sin(yp.yon) * 95, yp.z - Math.cos(yp.yon) * 95 + 8]].concat(L.rota) : L.rota };
    // başlangıçlar: görev açık denizde, serbest uçuş fenerin karşısında sisin üstünde
    const bs = Y.basla; if (!(BB.ilk && BB.ilk.elle)) { /* harita sınırının rüzgârı (KK.Ucus.AYAR.sinir) ilk saniyede oyuncuyu çevirmesin: ilk şamandıraya doğru içeri alınır */ let x = bs.x, z = bs.z; const h = yonu(SM[0].x - x, SM[0].z - z), en = KK.Ucus.AYAR && KK.Ucus.AYAR.sinir ? KK.Ucus.AYAR.sinir.ic - 60 : 1770; for (let i = 0; i < 40 && uz3(x, 0, z) > en; i++) { x += Math.sin(h) * 10; z -= Math.cos(h) * 10; } BB.ilk = { x, y: bs.y, z, yon: h, hiz: 30 }; } { const q = Y.burc1, o = Y.burc2, mx = (q.x + o.x) / 2, mz = (q.z + o.z) / 2, h = yonu(ko.x - mx, ko.z - mz); BB.serbest = { x: mx - Math.sin(h) * 620 - Math.cos(h) * 210, y: 62, z: mz + Math.cos(h) * 620 - Math.sin(h) * 210, yon: h + .3, hiz: 32 }; } L.kurulu = true; return l; };
  // 33-gorev.js listeyi kurduktan sonra bir kez: gemiler uyutulur (yerleşim listesinde uyku diye bir şey yoktur)
  const uyutHepsi = () => { if (G.liste === sonL) return; sonL = G.liste; for (const g of D.kayiklar) if (g.grup === 'filo') uyut(g); fenerKoy(); };

  /* ==================== GÖREV ==================== */
  const sagAl = g => D.sag(g), kor = () => KK.Oyun && KK.Oyun.yavrular && KK.Oyun.yavrular.includes('gol'), git = ad => { const y = G.Y[ad]; return uz3(y.x - O.p.x, 0, y.z - O.p.z); };
  const BB = KK.Bolumler.liman = {
    ad: 'Sisli Liman', alt: 'Sisin içinde uyuyan savaş filosu', hazir: true, gok: ['sis', {}], su: { hal: 'liman' }, sisDenizi: true, hizli: A.hizli, kukre: true, yumurtaIsik: A.yumurta.isik, yumurtaKoy, surdur: v => { GZ.bulunma = v.isik | 0; uyutHepsi(); },
    yerler: { basla: { x: -1300, y: 60, z: 1500, yon: .698 }, yuva: { x: -955, y: 2.5, z: 931, yon: .66 } }, basla: { x: -1300, y: 60, z: 1500, yon: .698 }, ilk: null, serbest: null,
    tur: { yapi: null, arac: ['balista', 'mancinik', 'kayik', 'gemi', 'araba', 'kafes', 'yumurta', 'fici', 'kaya', 'barut', 'samandira', 'demirnine', 'balina', 'kasa'], kal: ['okcu', 'mizrakci', 'tayfa', 'yuzbasi', 'koylu', 'kadin', 'marti', 'karga'] },
    madalya: { golge: ['Gölge', 'Fenerin ışığına hiç yakalanma'], fitil: ['Fitil', 'Tek kıvılcımla dört gemi batır'], kemerler: ['İki kemer', 'İki taş kemerin de altından geç'], dusmeden: ['Düşmeyen', 'Hiç düşmeden bitir'], hizli: ['Dokuz dakika', 'Dokuz dakikanın altında bitir'] },
    yerlesim,
    asamalar: [
      { ad: 'sis', yazi: 'Sise sokul', etiket: 'SİSE', hedef: { ileri: 190 }, bitis: () => L.sisT >= A.sis.gir, kontrol: true, muzik: 'sakin', film: 'acilis', ipucu: ['sise', 'Sise doğru in', 'cubuk'], anlar: [{ sn: 1.2, f: g => g.yoldas(6, 7) }] },
      { ad: 'can', yazi: 'Çan seslerini izle', etiket: 'ÇANA', hedef: { yer: 'sm', ust: 3 }, bitis: () => L.can.i >= L.can.n || sagAl('fener') === 0 || git('fener') < 190, muzik: 'sakin',
        anlar: [{ sn: 3.6, yazi: 'Her çanın üstünde bir fener yanar.' }, { sn: 6, kosul: () => L.can.i === 1, f: () => { if (kor()) yaz('Kor hemen yanında. Sesini kaybetme.', 3); } }, { sn: 6, kosul: () => L.can.i === 2, yazi: 'Kayalar yakın. Yavaş ve alçak.', kus: ['marti', 6, 150] }] },
      { ad: 'fener', yazi: 'Feneri söndür', etiket: 'FENERE', hedef: { grup: 'fener' }, bitis: { yok: 'fener' }, kontrol: true, muzik: 'sakin', dogum: L.dogum, ipucu: ['top', 'Taşı ateş topu yıkar', 'top'], anlar: [{ sn: 1.8, yazi: 'Işık dönüyor. Sana gelince sise dal.', kal: 4 }] },
      { ad: 'burc', yazi: 'Burçları yık', etiket: 'BURCA', hedef: { grup: 'burc' }, bitis: { yok: 'burc' }, kontrol: true, muzik: 'savas', dogum: L.dogum, ipucu: ['hiz', 'Kısa dokun, yuvarlan', 'hiz'], anlar: [{ sn: 2, yazi: 'Sisin içinden dik çık, duvarın üstüne vur.', kal: 4 }] },
      { ad: 'filo', yazi: 'Filoyu yak', etiket: 'GEMİYE', hedef: { grup: 'filo' }, bitis: { yok: 'filo' }, kontrol: true, muzik: 'savas', dogum: L.dogum, atla: () => { for (const b of BR) if (b.sag) mavnaSil(b); }, giris: () => { uyutHepsi(); if (KK.Muzik && KK.Muzik.yukle) KK.Muzik.yukle(['patron']); let n = 0; for (const g of D.kayiklar) if (g.grup === 'filo' && g.sag && g.uyur && n < 2) { g.uyan = true; sonra(A.filo.uyan[n++], 'uyan', g, 0); } }, anlar: [{ sn: 1.6, yazi: 'Barut mavnasına bir kıvılcım yeter.', kal: 3.6 }] },
      { ad: 'patron', yazi: 'Demir Nine’yi batır', etiket: 'DEMİR NİNE', hedef: { patron: 1 }, bitis: { patron: 1 }, kontrol: true, gezer: true, muzik: 'patron', film: 'patron', dogum: L.dogum, ipucu: ['kukre2', 'Kükre, sisi dağıt', 'kukre'], baslik: ['Demir Nine', 'DEMİR KRAL’IN SANCAK GEMİSİ'] },
      { ad: 'yumurta', yazi: 'Yumurtanı sudan al', etiket: 'YUMURTAYA', hedef: { yumurta: 1 }, bitis: { tut: 'yumurta' }, kontrol: true, baris: true, gezer: true, muzik: 'huzun', film: 'batis', dogum: L.dogum, sesler: [{ ad: 'kalp', yer: 'yumurta', guc: 1.2 }], ipucu: ['siyirAl', 'Suyu sıyır, üstünden geç', 'cubuk'], giris: () => { L.alT = 0; }, anlar: [{ sn: 1.4, yazi: 'Sandık köpüklerin arasında yüzüyor.' }] },
      { ad: 'yuva', yazi: 'Eve dön', etiket: 'EVE', hedef: { yer: 'raf', ust: 6 }, bitis: () => { const y = G.Y.raf, d = uz3(y.x - O.p.x, 0, y.z - O.p.z); return uz3(d, y.y + 6 - O.p.y, 0) < A.son[0] || d < A.son[1] && O.p.y < A.son[2]; }, kontrol: true, baris: true, muzik: 'zafer', sesler: [{ ad: 'kalp', yer: 'yumurta', guc: .7 }], giris: () => { L.eveU = 0; if (KK.Sis && KK.Sis.altin) KK.Sis.altin(1, 25); }, dogum: L.dogum,
        anlar: [{ sn: 3.2, yazi: 'Kalbi dalgalar gibi atıyor.' }, { sn: 8, kosul: () => { const u = git('raf'); if (!L.eveU) L.eveU = u; return u < L.eveU * .62 + 60; }, f: () => { balina(); } }, { sn: 13, kosul: () => SOZ.balina !== undefined || git('raf') < 420, yazi: 'Sis altına döndü. Kimse peşinde değil.' }, { uz: 480, yazi: 'Üç kardeşi daha var. Onları da bulacaksın.', kal: 4 }, { uz: 240, yazi: 'Şu kayanın dibinde küçük bir havuz var.' }], sonFilm: 'son' },
    ],
  };
  KK.on('balina', () => { SOZ.balina = 1; });
})(window.KK);
