/* Demir Nine: Sisli Liman'ın patronu, 60 metrelik demir kaplı sancak gemisi. Kendini KK.Patron.TUR tablosuna ekler (js/32-patron.js); çizimi js/29-arac-liman.js. Çizim yoksa da (id -1) dövüş yürür.
   Filo yanınca rıhtımdan ayrılır, haritanın 'rota'sı boyunca açık denize kaçar; yolun sonunda son kayanın dibinde durup bekler (kaybetmek yok, yalnız daha sert).
   Sıra: üç yelken yanar (her biri gemiyi yavaşlatır) -> iki borda (iskele, sancak: dörder balista) yalnız demir kapakları açıkken yara alır -> kıç kasarası açılır -> ikiye ayrılır, kıçı havada batar; yumurtanın sandığı köpüklerin arasında kalır.
   Silahları: ejderhanın bulunduğu yandaki borda balistaları (art arda dört civata), güvertedeki okçular, ağ atıcılar (ağ yavaşlatır ve aşağı çeker; HIZ ya da takla kurtarır), kıçtan atılan yanan fıçılar, baştaki mahmuz.
   P.b (b): durum 0 rıhtımda, 1 ayrılıyor, 2 yelkenler, 3 bordalar, 4 kasara, 6 batıyor, 7 bitti    evre 1-3    odak { x, y, z } işaretin gösterdiği yer    parca [...] hedefler    sandik { x, z }
   Olaylar: patronBasladi  patronEvre {evre}  patronAcildi (kapak açıldı)  patronOldu  yelkenYandi {no, kalan}  agTakildi  zincirTakildi / zincirKoptu (HUD aynı düğmeyi yaksın diye) */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, D = KK.Dusman, P = KK.Patron, O = KK.Oyuncu, L = KK.Liman, R = S.rast, TAU = Math.PI * 2, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z), { clamp } = M;

  /* ==================== SAYILAR ==================== */
  const A = P.AYAR.demirnine = {
    ad: 'Demir Nine', acil: 70,                                                       // acil: rıhtımdan bu kadar uzaklaşınca yelken açar
    hiz: [5, 7.2, 9.6, 12.4], kasaraHiz: 3.6, ivme: .85, don: .13, menzil: 1440, yarik: 62, // sağlam yelken sayısına göre hız (m/sn); menzil: merkezden bu kadar uzakta durur; yarik: çevresinde açılan sisin yarıçapı
    yelken: { can: 200, r: 7.6, onem: 1.7, sonuk: .4, yanHiz: 12, sarili: .4 },   // sonuk: canı bu payın altına inince kendi kendine yanar; sarili: rıhtımdan ayrılırken toplu yelken bu kadar zor tutuşur
    guverte: { can: 400, r: 7.5, onem: 1.8, kapali: .06, erken: .45 },              // kapali: kapak kapalıyken geçen yara payı; erken: yelkenler dururken güverte bu payın altına inmez
    kasara: { can: 560, r: 8, onem: 2 },
    // borda salvosu: [yelken evresi, borda evresi, son kaya]; ara: kapalı bekleme, ac: açılma, nisan: nişan, n: art arda civata, sik: aralarındaki süre, acik: sonra açık kalma (en zayıf an); kor: görmese de bu kadar beklemeden sonra kör atar; yay: bordanın çevirebildiği açı
    salvo: { menzil: 330, en: 16, ara: [6.5, 2.2, 1.5], ac: .8, nisan: [1.7, 1.45, 1.2], n: [2, 4, 4], sik: .32, acik: 1.9, kilit: .22, hiz: 114, sapma: [.9, .008], don: 2.2, mermi: 'kucuk', yay: 62 * Math.PI / 180, kor: 5.5, korSapma: 16 },
    ag: { menzil: 135, en: 20, kur: 1.25, ara: [[9, 13], [8, 11], [5.5, 8]], hiz: 62, omur: 2, r0: 1.4, r: 7, ac: .5, sure: 4.6, agir: 1.45, asagi: 19, kopar: .32, sapma: 3 },
    fici: { ara: [2.7, 1.9], hiz: 50, sapma: 8, en: 30, menzil: 300 },
    mahmuz: { r: 9, ara: 2.5 }, okcu: 7,
    bom: [.25, .7, 1.15, 1.6, 2.1], yar: 2.35, sandik: 9.5, kalk: 28,             // batış: art arda patlamalar, ikiye ayrılma, sandığın çıkması, enkazın kaldırılması (sn)
  };
  S.AYAR.madde.bez = [26, 62]; S.VUR.mahmuz = [16, 15, .8, 'carpma', 18];
  // çizim yokken kullanılan yerler (gemi uzayı, metre: +x sancak, -z baş)
  const YER = { yelken: [[0, 22, -18], [0, 25, 0], [0, 20, 17]], kapakI: [[-7.4, 4.7, -12], [-7.4, 4.7, -4], [-7.4, 4.7, 4], [-7.4, 4.7, 12]], kapakS: [[7.4, 4.7, -12], [7.4, 4.7, -4], [7.4, 4.7, 4], [7.4, 4.7, 12]], kasara: [[0, 11, 24.5]], ag: [[0, 10, -24], [0, 16.8, 21]], fener: [[-3.6, 17.6, 31], [0, 19.6, 31.4], [3.6, 17.6, 31], [-1, 6.6, -32], [1, 6.6, -32]], mahmuz: [[0, .3, -37]] }, YAN = ['kapakI', 'kapakS'];
  const varMi = ad => { const t = KK.Arac._ && KK.Arac._.tur; return !t || !!t[ad]; };
  const YR = { x: 0, y: 0, z: 0, yon: 0, yx: 0, yy: 0, yz: 0, yyon: 0 }, AY = { x: 0, z: 0, yon: 0, hiz: 0, kurek: 0, dumenA: 0, yelken: 0, yel1: 0, yel2: 0, yel3: 0, kapakI: 0, kapakS: 0, guvI: 0, guvS: 0, nisanY: 0, nisanE: 0, kur: 0, parla: 0, kasara: 0, ag0: 0, ag1: 0, agY0: 0, agY1: 0 }, onu = { x: 0, y: 0, z: 0 }, EV = { evre: 1 }, OE = { x: 0, y: 0, z: 0 }, YE = { no: 0, kalan: 0 }, ZE = { nasil: '' }, su = (x, z) => KK.Su.yuk(x, z) || 0;
  // geminin üstündeki bir yer dünyada nerede
  const nokta = (b, ad, i, o) => { if (b.id >= 0 && KK.Arac.yer(b.id, ad, i, YR)) { o.x = YR.x; o.y = YR.y; o.z = YR.z; return o; } const q = YER[ad][i] || YER[ad][0], c = Math.cos(b.yon), s = Math.sin(b.yon); o.x = b.x + q[0] * c - q[2] * s; o.y = b.y + q[1]; o.z = b.z + q[0] * s + q[2] * c; return o; };
  const borda = (b, g, o) => { const a = YAN[g]; nokta(b, a, 1, o); const x = o.x, y = o.y, z = o.z; nokta(b, a, 2, o); o.x = (o.x + x) / 2; o.y = (o.y + y) / 2; o.z = (o.z + z) / 2; return o; }; // bordanın ortası
  const yaz = (m, sn) => L.yaz(m, sn), bir = ad => L.bir(ad), gorev = () => KK.Gorev.aktif && !KK.Gorev.serbest;

  /* ==================== rota ==================== */
  // köşeleri yuvarlatılmış, on metrede bir noktalı yol; merkezden 'menzil' kadar uzakta biter
  const rotaKur = r => { let p = r.map(q => [q[0], q[1]]); for (let k = 0; k < 4; k++) { const n = [p[0]]; for (let i = 0; i < p.length - 1; i++) { const a = p[i], b = p[i + 1]; n.push([a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]); } n.push(p[p.length - 1]); p = n; }
    const y = [[p[0][0], p[0][1]]]; let kal = 10; for (let i = 0; i < p.length - 1; i++) { let [x, z] = p[i]; const [X, W] = p[i + 1]; let u = uz3(X - x, 0, W - z); while (u >= kal) { x += (X - x) / u * kal; z += (W - z) / u * kal; u -= kal; kal = 10; y.push([x, z]); } kal -= u; } let n = y.length; for (let i = Math.ceil(n * .4); i < n; i++) if (uz3(y[i][0], 0, y[i][1]) > A.menzil) { n = i; break; } y.length = n; return y; };
  const yolda = (b, s, o) => { const y = b.rota, n = y.length - 1, u = clamp(s / 10, 0, n), i = Math.min(n - 1, Math.floor(u)), k = u - i; o.x = M.lerp(y[i][0], y[i + 1][0], k); o.z = M.lerp(y[i][1], y[i + 1][1], k); return o; }, Y1 = { x: 0, z: 0 };

  /* ==================== kurma ==================== */
  // parçalar: hedef listesine ayrı ayrı girer; ortak can çubuğu hepsinin toplamıdır
  const parca = (b, tur, i, o, ad) => { const h = Object.assign({ ad, tur, no: i, grup: 'patron', madde: 'makine', b, v: b.v, p: { x: b.x, y: 8, z: b.z }, azami: o.can, can: o.can, r: o.r, onem: o.onem }, null); b.parca.push(h); return h; };
  P.TUR.demirnine = {
    kur(v) {
      const b = { tur: 'demirnine', a: A, ad: A.ad, grup: 'patron', madde: 'demir', x: v.x, y: 0, z: v.z, yon: v.yon || 0, v: { x: 0, y: 0, z: 0 }, hiz: 0, s: 0, durum: 0, evre: 1, t: 0, sure: 0, can: 1, azami: 1, sag: true, parca: [], yelken: [], guverte: [], kasara: null, rota: rotaKur(v.rota || [[v.x, v.z], [v.x, v.z + 400]]), odak: { x: v.x, y: 12, z: v.z }, sandik: null, manga: null, var: true, durdu: false, bom: 0, yarik: false, ficT: 3, mahT: 0, kurek: 0, sek: -9, ses: -1, yelken_: 0, yel: [0, 0, 0], ny: 0, ne: .1, kur_: 0, parla: 0, agK: [0, 0], agY: [0, 0], ks: 0 };
      const id = KK.Arac.koy(varMi('demirnine') ? 'demirnine' : 'gemi', b.x, 0, b.z, b.yon, { grup: 'patron', can: 1e9, tayfa: true, kafes: true, olcek: varMi('demirnine') ? undefined : 1.8 }); b.id = id >= 0 ? id : -1;
      for (let i = 0; i < 3; i++) { const h = parca(b, 'yelken', i, A.yelken, 'Yelken'); h.madde = 'bez'; h.yan = false; h.canli = () => h.can > 0 && b.durum > 0 && b.durum < 6; h.nokta = p => nokta(b, 'yelken', i, p); h.vur = (mk, x, y, z, tr) => yelkenVur(b, h, mk, x, y, z, tr); b.yelken.push(h); }
      for (let g = 0; g < 2; g++) { const h = parca(b, 'guverte', g, A.guverte, g ? 'Sancak bordası' : 'İskele bordası'); Object.assign(h, { hal: 0, t: 0, ac: 0, bek: 0, hx: 0, hy: 0, hz: 0, atis: 0, ilk: true, uk: 0, karsi: 0 }); h.canli = () => h.can > 0 && b.durum > 1 && b.durum < 6 && (b.durum > 2 || h.ac > .5); h.kapali = () => h.ac < .45; h.nokta = p => borda(b, g, p); h.vur = (mk, x, y, z, tr) => guverteVur(b, h, mk, x, y, z, tr); b.guverte.push(h); }
      { const h = b.kasara = parca(b, 'kasara', 0, A.kasara, 'Kıç kasarası'); h.canli = () => h.can > 0 && b.durum === 4; h.nokta = p => nokta(b, 'kasara', 0, p); h.vur = (mk, x, y, z, tr) => kasaraVur(b, h, mk, x, y, z, tr); }
      // demir gövde: su kesimine gelen top sekip söner, hedef halkası oraya konmaz
      b.govde = []; for (let i = 0; i < 5; i++) { const h = { ad: 'Demir gövde', tur: 'govde', grup: null, madde: 'demir', nisansiz: true, b, v: b.v, r: 4.6, onem: 0, can: 1, azami: 1, p: { x: b.x, y: 1, z: b.z }, canli: () => b.durum > 0 && b.durum < 6, nokta: p => { const u = -22 + i * 11; p.x = b.x - u * Math.sin(b.yon); p.y = 1; p.z = b.z + u * Math.cos(b.yon); }, vur: (mk, x, y, z, tr) => sek(b, x, y, z, tr) }; b.govde.push(h); }
      let n = 0; for (const h of b.parca) n += h.azami; b.azami = b.can = n; for (const q of AG) agSil(q); return b; },
    basla(b) {
      b.durum = 1; b.t = 0; for (const h of b.parca) S.hedefEkle(h); for (const h of b.govde) S.hedefEkle(h); b.manga = D.mangaKur({ tas: b, n: A.okcu, x: b.x, y: 6, z: b.z, yon: b.yon, onem: .2, sayilmaz: true, grup: 'patron' }); b.manga.uyanik = true;
      S.ses('boru', b.x, 20, b.z, 1.5, .8); b.ses = S.dongu('can', b.x, 18, b.z, .8); L.sonra(5, 'yaz', gorev() ? 'Yumurtan o gemide. Kaçırma!' : 'Demir Nine demir aldı.', 3.4); KK.yay('patronBasladi', b); },
    adim(b, dt, w) {
      b.t += w; if (b.durum === 0) { b.y = su(b.x, b.z); return; } if (b.durum === 7) { batik(b); agAdim(b, w); return; } if (b.durum === 6) { batis(b, w); agAdim(b, w); return; }
      if (!O.olu) b.sure += w; yuru(b, w); b.yelken_ = M.yaklas(b.yelken_, b.durum > 1 ? 1 : 0, w * .4); const kapaliYer = O.olu || !S.acik || D.baris;
      if (b.durum === 1 && b.s > A.acil) { b.durum = 2; b.t = 0; S.ses('kanat_topla', b.x, 20, b.z, 1.4, .6); if (b.ses !== -1) { KK.Ses.donguSil(b.ses, 2); b.ses = -1; } }
      for (let i = 0; i < 3; i++) yelkenAdim(b, b.yelken[i], w); for (let g = 0; g < 2; g++) guverteAdim(b, b.guverte[g], w, kapaliYer); agAdim(b, w); if (b.durum > 1) for (let i = 0; i < 2; i++) agKur(b, i, w, kapaliYer); if (b.durum === 4) ficiAdim(b, w, kapaliYer); mahmuz(b, w); odakBul(b); isiklar(b); gonder(b);
      let n = 0; for (let i = 0; i < b.parca.length; i++) n += b.parca[i].can; b.can = n; if (b.durum > 1) L.yarik(b.x, b.z, A.yarik); },
    // yarım kalan görev: gemi çoktan batmış sayılır
    atla(b) { b.durum = 7; b.yarik = true; for (const h of b.parca) { h.can = 0; S.hedefSil(h); } for (const h of b.govde) S.hedefSil(h); b.can = 0; if (b.id >= 0) KK.Arac.sil(b.id); b.id = -1; b.t = 99; },
    sil(b) { for (const h of b.parca) S.hedefSil(h); for (const h of b.govde) S.hedefSil(h); for (const q of AG) agSil(q); agBirak('sure'); if (b.ses !== -1) KK.Ses.donguSil(b.ses, .3); b.ses = -1; if (b.id >= 0) KK.Arac.sil(b.id); b.id = -1; },
  };

  /* ==================== yürüyüş ==================== */
  const yuru = (b, w) => {
    const sag = (b.yelken[0].can > 0) + (b.yelken[1].can > 0) + (b.yelken[2].can > 0), uz = (b.rota.length - 1) * 10, h = b.durum === 1 ? 5 : b.durum === 4 ? A.kasaraHiz : A.hiz[sag], kalan = uz - b.s, ist = Math.min(h, kalan * .06 + .01); b.hiz = M.yaklas(b.hiz, b.durdu ? 0 : ist, A.ivme * w); if (!b.durdu && kalan < 12) dur(b);
    const x0 = b.x, z0 = b.z; b.s = Math.min(uz, b.s + b.hiz * w); yolda(b, b.s, Y1); const k = 1 - Math.exp(-1.6 * w); if (!b.durdu) { b.x += (Y1.x - b.x) * Math.min(1, k * 2); b.z += (Y1.z - b.z) * Math.min(1, k * 2); yolda(b, b.s + 26, Y1); } const f = b.durdu ? bordaDon(b) : M.angDiff(b.yon, Math.atan2(Y1.x - b.x, -(Y1.z - b.z))), d = b.durdu ? .05 : A.don; if (!b.durdu && kalan > 30 || b.durdu) b.yon = M.wrap(b.yon + clamp(f * .9, -d, d) * w);
    if (w > 0) { b.v.x = (b.x - x0) / w; b.v.z = (b.z - z0) / w; } b.y = su(b.x, b.z); b.kurek = M.yaklas(b.kurek, b.durum === 1 || !sag && !b.durdu ? 1 : 0, w * .5); b.dumen = clamp(f * 1.2, -.5, .5); };
  // durunca sağlam bordasını ejderhaya çevirir
  const bordaDon = b => { const ro = M.angDiff(b.yon, Math.atan2(O.p.x - b.x, -(O.p.z - b.z))), I = b.guverte[0].can > 0, S1 = b.guverte[1].can > 0; if (!I && !S1) return .3; const h = I && S1 ? ro < 0 ? -1 : 1 : I ? -1 : 1; return M.angDiff(h * Math.PI / 2, ro); };
  const gonder = b => { if (b.id < 0) return; const g = b.guverte; AY.x = b.x; AY.z = b.z; AY.yon = b.yon; AY.hiz = b.hiz; AY.kurek = b.kurek; AY.dumenA = b.dumen || 0; AY.yelken = b.yelken_; AY.yel1 = b.yel[0]; AY.yel2 = b.yel[1]; AY.yel3 = b.yel[2]; AY.kapakI = g[0].ac; AY.kapakS = g[1].ac; AY.guvI = 1 - g[0].can / g[0].azami; AY.guvS = 1 - g[1].can / g[1].azami; AY.nisanY = M.angDiff(b.yon, b.ny); AY.nisanE = b.ne; AY.kur = b.kur_; AY.parla = b.parla; AY.kasara = b.ks; AY.ag0 = b.agK[0]; AY.ag1 = b.agK[1]; AY.agY0 = b.agY[0]; AY.agY1 = b.agY[1]; KK.Arac.ayar(b.id, AY); };
  // yolun sonu: kaçamadı ama sıkıştırılmış hayvan gibi sertleşir
  const dur = b => { b.durdu = true; b.ofke = true; S.ses('boru', b.x, 20, b.z, 1.3, .74); if (bir('sonkaya')) yaz('Demir Nine son kayanın dibinde durdu. Seni bekliyor.', 3.8); };
  const isiklar = b => { if (!KK.Isik) return; nokta(b, 'fener', 1, onu); KK.Isik.ekle(onu.x, onu.y, onu.z, 46, FENER, 1.2); nokta(b, 'fener', 3, onu); KK.Isik.ekle(onu.x, onu.y, onu.z, 26, KIZIL, .5); if (b.durum === 4) { nokta(b, 'kasara', 0, onu); KK.Isik.ekle(onu.x, onu.y, onu.z, 30, KIZIL, .8 + .3 * Math.sin(b.t * 7)); } }, FENER = [6, 2.6, .7], KIZIL = [9, 2.6, .5];
  // işaret: evrenin en yakın sağlam parçası; güvertede açık olan öne geçer
  const odakBul = b => { let en = null, es = 1e9; for (let i = 0; i < b.parca.length; i++) { const h = b.parca[i]; if (!(h.can > 0)) continue; const uygun = b.durum < 3 ? h.tur === 'yelken' : b.durum === 3 ? h.tur === 'guverte' : h.tur === 'kasara'; if (!uygun) continue; h.nokta(h.p); let d = uz3(h.p.x - O.p.x, h.p.y - O.p.y, h.p.z - O.p.z); if (h.tur === 'guverte') d -= 90 * h.ac; if (h === b._od) d -= 14; if (d < es) { es = d; en = h; } } b._od = en; if (en) { b.odak.x = en.p.x; b.odak.y = en.p.y; b.odak.z = en.p.z; } };

  /* ==================== yara ==================== */
  const sek = (b, x, y, z, tr) => { if (S.t - b.sek < .2) return; b.sek = S.t; if (tr !== 'nefes') S.sektir(x, y, z); else KK.Efekt.kivilcim(x, y, z, 2, 5); if (tr === 'top' && b.durum < 3 && bir('demirgovde')) yaz('Demir gövde ateş almaz. Yelkenlerini yak.', 3.4); };
  const yelkenVur = (b, h, mk, x, y, z, tr) => {
    if (!(h.can > 0)) return; if (b.durum === 1) mk *= A.yelken.sarili; h.can -= mk; if (tr !== 'yanma') { if (!h.yan && h.can < h.azami * A.yelken.sonuk) { h.yan = true; S.ses('tutustu', x, y, z, 1.1); } KK.Efekt.kivilcim(x, y, z, tr === 'top' ? 16 : 2, 9); } if (h.can > 0) return;
    h.can = 0; h.yan = false; /* ölen parça hedef listesinden burada çıkarılmaz: patlama o an listeyi geziyor; canli() yanlış döner */ nokta(b, 'yelken', h.no, onu); S.oldurdu('yelken', onu.x, onu.y, onu.z, 'patron'); if (KK.Kamera.goster && gorev()) KK.Kamera.goster(onu.x, onu.y, onu.z, 1.5); let n = 0; for (let i = 0; i < 3; i++) if (b.yelken[i].can > 0) n++; YE.no = h.no; YE.kalan = n; KK.yay('yelkenYandi', YE);
    if (n) yaz(n === 2 ? 'Bir yelkeni gitti. Yavaşlıyor.' : 'Tek yelkeni kaldı.', 2.6); else evre(b, 3, 2, 'Yelkensiz kaldı. Balistaları demir kapakların altında.'); };
  const yelkenAdim = (b, h, w) => { b.yel[h.no] = h.can > 0 ? Math.max(b.yel[h.no], (1 - h.can / h.azami) * .45) : Math.min(1, b.yel[h.no] + w / 6); /* ölen yelken altı saniyede yanıp gider */ if (h.yan && h.can > 0) { h.bir = (h.bir || 0) + A.yelken.yanHiz * w; if (h.bir > 2) { const m = h.bir; h.bir = 0; h.nokta(h.p); yelkenVur(b, h, m, h.p.x, h.p.y, h.p.z, 'yanma'); } } };
  const guverteVur = (b, h, mk, x, y, z, tr) => {
    if (!(h.can > 0) || b.durum < 2 || b.durum > 5) return; const acik = h.ac > .45 || tr === 'top' && S.t - h.kapT < 1.4; /* açıkken atılan top yoldayken kapak kapandıysa boşa gitmez */ if (!acik) { sek(b, x, y, z, tr); mk *= A.guverte.kapali; if (tr === 'top' && b.durum === 3 && bir('kapak')) yaz('Kapaklar ateş ederken açılıyor. O an vur.', 3.6); }
    h.can -= mk; if (b.durum === 2) h.can = Math.max(h.can, h.azami * A.guverte.erken); if (acik && tr === 'nefes') D.yak(x, y, z, 4); if (acik && tr === 'top') { KK.Efekt.kivilcim(x, y, z, 20, 15); S.ses('ahsap_kir', x, y, z, 1); } if (h.can > 0) return;
    h.can = 0; h.hal = 9; h.ac = 1; b.kur_ = b.parla = 0; borda(b, h.no, onu); S.oldurdu('guverte', onu.x, onu.y, onu.z, 'patron'); KK.Efekt.patla(onu.x, onu.y, onu.z, 1.6, 'barut'); S.ses('patlama', onu.x, onu.y, onu.z, 1.1); if (KK.Kamera.salla) KK.Kamera.salla(.6, onu.x, onu.y, onu.z);
    if (b.guverte[0].can > 0 || b.guverte[1].can > 0) yaz(h.no ? 'Sancağı sustu. Şimdi öteki yanı.' : 'İskelesi sustu. Şimdi öteki yanı.', 3); else evre(b, 4, 3, 'Kıç kasarası açıldı. Bitir onu!'); };
  const kasaraVur = (b, h, mk, x, y, z, tr) => { if (!(h.can > 0) || b.durum !== 4) return; h.can -= mk; if (tr === 'top') { KK.Efekt.kivilcim(x, y, z, 20, 16); S.ses('demir_sek', x, y, z, .9, .8); S.ses('ahsap_kir', x, y, z, 1); } b.ks = Math.max(b.ks, .3 + .7 * (1 - Math.max(h.can, 0) / h.azami)); if (h.can <= 0) { h.can = 0; ol(b); } };
  const evre = (b, durum, no, m) => { b.durum = durum; b.t = 0; b.evre = no; EV.evre = no; b.ficT = 2.5; S.ses('boru', b.x, 18, b.z, 1.2, .86); if (durum === 4) { b.ks = .3; nokta(b, 'kasara', 0, onu); KK.Efekt.patla(onu.x, onu.y, onu.z, 1.1, 'ates'); S.ses('demir_sek', onu.x, onu.y, onu.z, 1.5, .5); } yaz(m, 3.6); KK.yay('patronEvre', EV); };

  /* ==================== borda balistaları ==================== */
  // hal: 0 kapalı, 1 açılıyor, 2 nişanda, 3 art arda atıyor, 4 açık bekliyor (en zayıf an), 9 yıkık. Yalnız ejderhanın bulunduğu yanın kapakları açılır
  const uv = { x: 0, y: 0, z: 0 }, K1 = { x: 0, y: 0, z: 0, tas: null }, namlu = (b, g, i) => { const q = b.id >= 0 && varMi('demirnine') ? KK.Arac.durum(b.id) : null, u = q && q.uc; if (u && uz3(u[0] - b.x, 0, u[2] - b.z) < 32) { uv.x = u[0]; uv.y = u[1]; uv.z = u[2]; } else nokta(b, YAN[g], i % 4, uv); return uv; };
  const guverteAdim = (b, h, w, sus) => {
    const s = A.salvo, g = h.no, e = b.ofke ? 2 : b.durum > 2 ? 1 : 0; h.t += w; if (h.hal === 9) { h.onem = 0; return; } h.ac = M.yaklas(h.ac, h.hal ? 1 : 0, w / s.ac); if (b.durum < 2 || b.durum > 3) { if (h.hal) kapat(b, h); return; }
    h.nokta(h.p); const dx = O.p.x - h.p.x, dy = O.p.y - h.p.y, dz = O.p.z - h.p.z, d = uz3(dx, dy, dz), yz = Math.atan2(dx, -dz), f = M.angDiff(b.yon + (g ? 1 : -1) * Math.PI / 2, yz), karsi = h.karsi = Math.abs(f) < s.yay; h.onem = A.guverte.onem * (h.ac > .45 ? 1.4 : Math.abs(f) < 1.65 ? .8 : .12); K1.x = h.p.x; K1.y = h.p.y; K1.z = h.p.z; const gorur = L.gorur(K1), ye = karsi && d < s.menzil && d > s.en;
    if (h.hal === 0) { h.bek += w * (ye ? 1 : .35) / D.yavas; const son = s.ara[e]; if (sus || h.bek < son || !ye || !gorur && h.bek < son + s.kor) return; h.kor = !gorur; h.hal = 1; h.t = 0; h.atis = 0; b.ny = b.yon + (g ? 1 : -1) * Math.PI / 2; S.ses('demir_sek', h.p.x, h.p.y, h.p.z, 1.4, .55); S.ses('balista_kur', h.p.x, h.p.y, h.p.z, 1, .9); KK.yay('patronAcildi', h.p); return; }
    const u = namlu(b, g, h.atis), ux = u.x, uy = u.y, uz = u.z, ud = uz3(O.p.x - ux, O.p.y - uy, O.p.z - uz) || 1, ns = s.nisan[e] * (.6 + .4 * D.yavas), kilit = h.hal === 2 && h.t > ns - s.kilit;
    if (h.hal === 1 || h.hal === 2 && !kilit || h.hal === 3) { if (h.kor && h.uk <= 0) { h.uk = 1; h.hx = (R() - .5) * 2 * s.korSapma; h.hy = R() * s.korSapma * .6; h.hz = (R() - .5) * 2 * s.korSapma; } S.onGor(ud / s.hiz, onu); const T = uz3(onu.x - ux, onu.y - uy, onu.z - uz) / s.hiz; S.onGor(T, onu); const hx = onu.x + h.hx - ux, hy = onu.y + h.hy - uy + S.MER[s.mermi].g * .5 * T * T, hz = onu.z + h.hz - uz, k = s.don * w * (h.hal === 3 ? .5 : 1) /* salvo sürerken ağır izler: sert dönen kurtulur */, yo = b.yon + (g ? 1 : -1) * Math.PI / 2; b.ny += clamp(M.angDiff(b.ny, Math.atan2(hx, -hz)), -k, k); b.ny = yo + clamp(M.angDiff(yo, b.ny), -s.yay, s.yay); b.ne = M.yaklas(b.ne, clamp(Math.atan2(hy, uz3(hx, 0, hz)), -.25, .95), k); }
    b.kur_ = h.hal === 1 ? clamp(h.t / s.ac, 0, 1) : h.hal === 2 || h.hal === 3 ? 1 : 0; const si = h.hal === 2 ? clamp(h.t / ns, 0, 1) : 0; b.parla = h.hal === 2 ? kilit ? 1 : .25 + .4 * si : h.hal === 3 ? 1 : 0;
    if (h.hal === 1) { if (h.t >= s.ac) { h.hal = 2; h.t = 0; sapmaVer(b, h, ud); D.nisanSesi(b, .6); } }
    else if (h.hal === 2) { if (sus || !karsi && !kilit && h.t > .5) { kapat(b, h); return; } S.tehdit(ux, uy, uz, .35 + .65 * si, ns - h.t + ud / s.hiz, 'patron'); D.nisanCizgi(uv, b.ny, b.ne, ud, si, kilit, 1.4); if (h.t < ns) return; h.hal = 3; h.t = s.sik; }
    else if (h.hal === 3) { S.tehdit(ux, uy, uz, 1, ud / s.hiz, 'patron'); if (h.t < s.sik) return; h.t = 0; const c = Math.cos(b.ne), n = s.n[e]; S.mermi(s.mermi, ux, uy, uz, Math.sin(b.ny) * c * s.hiz, Math.sin(b.ne) * s.hiz, -Math.cos(b.ny) * c * s.hiz); if (b.id >= 0) KK.Arac.at(b.id); S.ses('balista_at', ux, uy, uz, 1.1, .86 + R() * .1); D.sonAtis = D.t; if (++h.atis >= n || sus) { h.hal = 4; h.t = 0; b.kur_ = b.parla = 0; } else sapmaVer(b, h, ud); }
    else if (h.t >= s.acik) kapat(b, h); };
  const kapat = (b, h) => { if (!h.hal) return; h.hal = 0; h.t = 0; h.bek = 0; h.uk = 0; h.kapT = S.t; b.kur_ = b.parla = 0; S.ses('demir_sek', h.p.x, h.p.y, h.p.z, 1.1, .5); };
  const sapmaVer = (b, h, d) => { if (h.kor) return; const s = A.salvo, m = (s.sapma[0] + d * s.sapma[1]) * (.4 + R()), q = R() * TAU; h.hx = Math.cos(q) * m; h.hy = Math.sin(q) * m; h.hz = Math.sin(q + 1.3) * m; if (h.ilk) { h.ilk = h.atis < 1; D.ilkIska(h, uv, 12, 6); } };

  /* ==================== ağ ==================== */
  // uçan ağ yarım saniyede açılır, ejderhaya değerse sarar: hız düşer, ağırlık aşağı çeker. HIZ'a basmak ya da yuvarlanmak yırtar
  const AG = []; for (let i = 0; i < 4; i++) AG.push({ canli: false, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, t: 0, g: -1 }); const AK = [{ t: -1, bek: 6 }, { t: -1, bek: 9 }], TU = { t: 0, hiz: 0, g: -1 };
  const agSil = q => { q.canli = false; if (q.g !== -1) { KK.Arac.mermiSil(q.g); q.g = -1; } };
  const agKur = (b, i, w, sus) => {
    const a = A.ag, k = AK[i], e = b.ofke ? 2 : b.durum > 2 ? 1 : 0; b.agK[i] = 0; if (i === 0 && b.durum === 4) return; nokta(b, 'ag', i, onu); const x = onu.x, y = onu.y, z = onu.z, dx = O.p.x - x, dy = O.p.y - y, dz = O.p.z - z, d = uz3(dx, dy, dz), ny = Math.atan2(dx, -dz); K1.x = x; K1.y = y; K1.z = z;
    if (k.t < 0) { k.bek -= w / D.yavas; if (k.bek > 0 || sus || TU.t > 0 || d > a.menzil || d < a.en || !L.gorur(K1) || AK[1 - i].t >= 0) return; k.t = 0; S.ses('mancinik_kur', x, y, z, 1.2, 1.25); if (bir('ag')) yaz('Ağ atıyorlar. Yuvarlan ya da sert dön.', 3); }
    k.t += w; const s = clamp(k.t / a.kur, 0, 1); b.agK[i] = s; b.agY[i] = M.angDiff(b.yon, ny); S.tehdit(x, y, z, .3 + .6 * s, a.kur - k.t + d / a.hiz, 'ag'); if (sus || d > a.menzil * 1.3) { k.t = -1; k.bek = 2; return; } if (k.t < a.kur) return;
    k.t = -1; k.bek = a.ara[e][0] + R() * (a.ara[e][1] - a.ara[e][0]); let q = null; for (const c of AG) if (!c.canli) { q = c; break; } if (!q) return; const T = d / a.hiz; S.onGor(T, onu); const hx = onu.x + (R() - .5) * 2 * a.sapma - x, hy = onu.y + (R() - .5) * a.sapma - y + 2.2 * T * T, hz = onu.z + (R() - .5) * 2 * a.sapma - z, l = uz3(hx, hy, hz) || 1; q.canli = true; q.t = 0; q.x = x; q.y = y; q.z = z; q.vx = hx / l * a.hiz; q.vy = hy / l * a.hiz; q.vz = hz / l * a.hiz; if (varMi('ag')) { const m = KK.Arac.mermi('ag', x, y, z, hx / l, hy / l, hz / l); q.g = m === undefined || m === null ? -1 : m; } b.agK[i] = 0; if (b.id >= 0 && KK.Arac.nine && KK.Arac.nine.agAt) KK.Arac.nine.agAt(b.id, i); S.ses('mancinik', x, y, z, 1.1, 1.3); };
  const agAdim = (b, w) => {
    const a = A.ag; for (let i = 0; i < AG.length; i++) { const q = AG[i]; if (!q.canli) continue; q.t += w; q.vy -= 4.4 * w; q.x += q.vx * w; q.y += q.vy * w; q.z += q.vz * w; const l = uz3(q.vx, q.vy, q.vz) || 1, r = M.lerp(a.r0, a.r, clamp(q.t / a.ac, 0, 1)); if (q.g !== -1) KK.Arac.mermiAyar(q.g, q.x, q.y, q.z, q.vx / l, q.vy / l, q.vz / l); if (q.t > a.omur || q.y < su(q.x, q.z) - .5) { if (q.y < 1) KK.Efekt.sicrat(q.x, q.z, 1.8, 0, 0); agSil(q); continue; } if (!O.olu && TU.t <= 0 && S.acik && S.govde(q.x, q.y, q.z) < r - 1.2 && !S.guvende()) { agSil(q); agTak(b); } }
    if (TU.t <= 0) return; TU.t -= w; if (O.olu || !S.acik) { agBirak('sure'); return; } if (KK.Girdi.hiz) TU.hiz += w; if (O.takla) { agBirak('takla'); return; } if (TU.hiz > a.kopar) { agBirak('hiz'); return; } if (TU.t <= 0) { agBirak('sure'); return; }
    const k = a.agir * w; S.it(-O.v.x * k, -a.asagi * w, -O.v.z * k); if (TU.g !== -1) KK.Arac.mermiAyar(TU.g, O.p.x, O.p.y, O.p.z, S.eks.f[0], S.eks.f[1], S.eks.f[2]); };
  const agTak = b => { TU.t = A.ag.sure; TU.hiz = 0; O.baglan = b; if (varMi('agsarili')) { const m = KK.Arac.mermi('agsarili', O.p.x, O.p.y, O.p.z, S.eks.f[0], S.eks.f[1], S.eks.f[2]); TU.g = m === undefined || m === null ? -1 : m; } S.ses('kanat_topla', O.p.x, O.p.y, O.p.z, 1.3, .8); S.ses('ejder_aci', O.p.x, O.p.y, O.p.z, .6, 1.1); if (KK.Kamera.salla) KK.Kamera.salla(.35, O.p.x, O.p.y, O.p.z); yaz('Ağa takıldın! Kanat düğmesine bas, yırt.', 2.6); KK.yay('agTakildi', b); KK.yay('zincirTakildi', b); };
  const agBirak = nasil => { if (O.baglan && P.zincir.t <= 0) O.baglan = null; if (TU.g !== -1) { KK.Arac.mermiSil(TU.g); TU.g = -1; } const v = TU.t > 0 || TU.hiz > 0; TU.t = 0; TU.hiz = 0; if (!v) return; S.ses('ahsap_kir', O.p.x, O.p.y, O.p.z, .6, 1.4); KK.Efekt.kivilcim(O.p.x, O.p.y, O.p.z, 8, 9); ZE.nasil = nasil; KK.yay('zincirKoptu', ZE); };
  P.ag = TU;

  /* ==================== yanan fıçı, mahmuz ==================== */
  const ficiAdim = (b, w, sus) => {
    const a = A.fici, e = b.ofke ? 1 : 0; b.ficT -= w / D.yavas; if (b.ficT > 0 || sus) return; nokta(b, 'kasara', 0, onu); const x = onu.x, y = onu.y + 4, z = onu.z, d = uz3(O.p.x - x, O.p.y - y, O.p.z - z); K1.x = x; K1.y = y; K1.z = z; if (d > a.menzil || d < a.en || !L.gorur(K1)) { b.ficT = .4; return; } b.ficT = a.ara[e];
    const T = clamp(d / a.hiz, 1.5, 4); S.onGor(T * .92, onu); const hx = onu.x + (R() + R() - 1) * a.sapma, hz = onu.z + (R() + R() - 1) * a.sapma, hy = Math.max(onu.y + (R() - .5) * a.sapma, su(hx, hz) + 3), m = S.mermi('fici', x, y, z, (hx - x) / T, (hy - y) / T + 4.905 * T, (hz - z) / T); if (m) { m.sure = T; m.hx = hx; m.hy = hy; m.hz = hz; } S.ses('mancinik', x, y, z, 1, .9 + R() * .1); D.sonAtis = D.t; };
  const mahmuz = (b, w) => { b.mahT -= w; if (b.mahT > 0 || b.hiz < 2.5) return; const s = Math.sin(b.yon), c = Math.cos(b.yon), x = b.x + s * 34, z = b.z - c * 34, dx = O.p.x - x, dy = O.p.y - 3, dz = O.p.z - z; if (uz3(dx, dy, dz) > A.mahmuz.r) return; b.mahT = A.mahmuz.ara; S.oyuncuVur('mahmuz', x, 3, z, s * .7, .5, -c * .7, 1); };

  /* ==================== batış ==================== */
  const ol = b => {
    b.durum = 6; b.t = 0; b.bom = 0; agBirak('sure'); S.sustur(); if (b.ses !== -1) { KK.Ses.donguSil(b.ses, .5); b.ses = -1; } if (KK.Ana && KK.Ana.yavaslat) KK.Ana.yavaslat(.3, 1.5); S.oldurdu('patron', b.x, 10, b.z, 'patron'); if (KK.Kamera.goster) KK.Kamera.goster(b.x, 9, b.z, 4);
    // sandık kıçın yanına düşer; orada su derin olsun
    nokta(b, 'kasara', 0, onu); const c = Math.cos(b.yon), s = Math.sin(b.yon); b.sandik = { x: onu.x + c * 24, z: onu.z + s * 24 }; for (const [i, j] of [[24, 0], [-24, 0], [30, 24], [-30, 24], [34, -20], [-34, -20]]) { const x = onu.x + c * i - s * j, z = onu.z + s * i + c * j; if (KK.Arazi.yuk(x, z) < -6) { b.sandik.x = x; b.sandik.z = z; break; } } };
  const batis = (b, w) => {
    b.hiz *= Math.exp(-.5 * w); const s = Math.sin(b.yon), c = Math.cos(b.yon); if (!b.yarik) { b.x += s * b.hiz * w; b.z -= c * b.hiz * w; b.y = su(b.x, b.z); b.kurek = 0; for (const h of b.guverte) h.ac = Math.max(h.ac, .4); for (let i = 0; i < 3; i++) b.yel[i] = Math.min(1, b.yel[i] + (b.yelken[i].can > 0 ? 0 : w / 6)); gonder(b); }
    while (b.bom < A.bom.length && b.t > A.bom[b.bom]) { const i = b.bom++, u = -20 + i * 10, y = i % 2 ? 4 : -4, x = b.x - u * s + y * c, z = b.z + u * c + y * s; KK.Efekt.patla(x, 6 + (i % 3) * 3, z, 1.1 + i * .22, i % 2 ? 'barut' : 'ates'); S.ses('patlama', x, 6, z, 1, .8 + i * .05); if (KK.Kamera.salla) KK.Kamera.salla(.5, x, 6, z); }
    if (!b.yarik && b.t > A.yar) { b.yarik = true; KK.Efekt.patla(b.x, 5, b.z, 3, 'barut'); KK.Efekt.sok(b.x, 3, b.z, 80); KK.Efekt.sicrat(b.x, b.z, 18, 0, 0); S.ses('kule', b.x, 5, b.z, 1.5, .8); S.ses('ahsap_kir', b.x, 5, b.z, 1.6, .6); if (KK.Kamera.salla) KK.Kamera.salla(1, b.x, 5, b.z); L.delik(b.x, b.z, L.AYAR.delik.nine[0], L.AYAR.delik.nine[1]); for (let i = 0; i < D.birimler.length; i++) { const k = D.birimler[i]; if (k.var && k.tas === b && !k.olu) D.ucur(k, (R() - .5) * 14, 6 + R() * 5, (R() - .5) * 14); } if (b.id >= 0) KK.Arac.kir(b.id, b.x, 3, b.z, 1.4); }
    if (b.t > A.sandik) { b.durum = 7; KK.Efekt.sicrat(b.sandik.x, b.sandik.z, 5, 0, 0); OE.x = b.sandik.x; OE.y = 0; OE.z = b.sandik.z; KK.yay('patronOldu', OE); } };
  const batik = b => { if (b.id >= 0 && b.t > A.kalk + 8) { KK.Arac.sil(b.id); b.id = -1; } };
  { const b0 = P.birak; P.birak = () => { agBirak('sure'); b0(); }; } // görev bırakılınca ağ da çözülür
  KK.on('oldu', () => { if (TU.t > 0) agBirak('sure'); }); KK.on('dogdu', () => { for (const q of AG) agSil(q); AK[0].t = AK[1].t = -1; AK[0].bek = Math.max(AK[0].bek, 5); AK[1].bek = Math.max(AK[1].bek, 7); });
})(window.KK);
