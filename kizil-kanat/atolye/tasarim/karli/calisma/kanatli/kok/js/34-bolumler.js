/* Bölümler: haritalar, yerleşim, görev aşamaları. Motor 33-gorev.js'tedir; burada yalnız veri ve veriyi haritaya oturtan küçük yardımcılar var.
   KK.Bolumler[id] = {
     ad, alt, hazir (oynanır mı), gok [ad, ayar], su ayarı, yuva { x, y, z, yon } (başlıkta ejderhanın durduğu çıkıntı), basla { x, y, z, yon }, ilk { x, y, z, yon, hiz } (açılış filminin bıraktığı yer: filmsiz başlayan da oradan uçar), serbest { ... } (serbest uçuşun başı),
     madalya: { ad: [başlık, açıklama] }, hizli: sn, kukre: kükreme bu bölümde var mı, tur: { yapi, arac, kal } yüklenecek türler,
     yerlesim(Y, K) -> liste    Y: harita_<id>.json'daki yerler, K: kale_<id>.json ({ yer adı: { yapilar, makineler, mangalar, ... } }, yerin kendi ekseninde) ya da null
     asamalar: [...] (aşağıda) }
   Yerleşim listesi (KK.Dusman.kur):
     yapilar   { tur, x, y, z, yon, sinif: 'kule'|'sur'|'kapi'|'ev'|'cadir'|'yapi', grup, kimlik, can, onem, nisan, say, boy, r }
     makineler { tur: 'balista'|'mancinik', x, y, z, yon, grup, ust: kimlik, sinir }      mangalar { x, y, z, yon, n, grup, ust, hat: [x0,z0,x1,z1] | kule: yarıçap }
     kayiklar  { tur, yol: [[x,z]...] ya da x, z, yon, grup, okcu }      canlilar { tur, x, z, n, r, grup }      esyalar { tur: 'fici'|'kaya'|'araba', x, y, z }      kuslar { tur, x, y, z, n, r }
     mangallar { x, y, z, r, alarm: haber gelince mi yansın, ust: kimlik (o yapı yıkılınca söner) }      kafes { x, y, z, yon } yumurtanın kafesi      patron { tur, x, y, z, yon, ust, destek }
   Aşama: { ad, yazi (amaç satırı), etiket (işaretin yazısı), olcu: 'su' (uzaklık yerine sudan yükseklik), hedef, bitis, kontrol: true, muzik, film, sonFilm, baris: true (kimse atmaz, askerler dağılır), sakin: true (ilk ateşi oyuncu açar), baslik: [büyük, küçük], ipucu: [ad, yazı, tuş], anlar: [{ uz: hedefe kalan m | sn: aşamanın saniyesi, yazi, ses, kus: [tür, adet] }], sesler: [{ ad, yer, guc }], isaret: { grup, film, yer, yazi }, giris(G), cikis(G), dogum: yer | { yer, y: üstünde kaç m } (tam bu noktada doğ, hedefe bak), on: yer (o yerin ön yüzünden doğ) }
     hedef: { grup } en yakın sağ üyesi | { yer, yakin, grup, etiket } uzaktayken yer, yaklaşınca grup | { patron: 1 } | { yumurta: 1 } | { ileri: m } önündeki su
     bitis: { yok: grup } | { siyir: sn } | { patron: 1 } | { tut: tür } | { varis: [yer, r] } | { sure: sn } | işlev(G) */
(function (KK) {
  'use strict';
  const TAU = Math.PI * 2;
  // yerin kendi ekseninde (sağ, ileri) verilen noktayı haritaya çevirir; yükseklik verilmezse araziden
  const yer = KK.BolumYer = (p, sag, ileri, y) => { const c = Math.cos(p.yon || 0), s = Math.sin(p.yon || 0), x = p.x + sag * c + ileri * s, z = p.z + sag * s - ileri * c; return { x, y: y === undefined ? KK.Arazi.yuk(x, z) : y, z }; };
  const koy = (p, sag, ileri, don, o) => { const q = yer(p, sag, ileri, o && o.y); return Object.assign({}, o, { x: q.x, y: q.y, z: q.z, yon: (p.yon || 0) + (don || 0) }); };

  /* ==================== ortak kurucular ==================== */
  // gözcü kulesi: üstünde balista, çevresinde okçular, dibinde birkaç fıçı
  const kule = (L, p, ad, o) => {
    const t = Object.assign({ tur: 'kule_gozcu', boy: 26, r: 6 }, o); L.yapilar.push(koy(p, 0, 0, 0, { tur: t.tur, sinif: 'kule', grup: 'kule', kimlik: ad, can: 250, onem: 1.25, boy: t.boy, r: t.r, ad: 'Gözcü kulesi' }));
    const y = p.y + t.boy; L.makineler.push(koy(p, 0, 0, 0, { tur: 'balista', y, grup: 'kuleBalista', ust: ad })); L.mangalar.push(koy(p, 0, 0, 0, { y, n: 5, kule: t.r * .62, grup: 'kuleOkcu', ust: ad }));
    for (const [a, b] of [[8, 5], [9.4, 4.2], [-8, 6]]) L.esyalar.push(koy(p, a, b, 0, { tur: 'fici' })); L.mangalar.push(koy(p, -6, 9, 0, { n: 4, grup: 'kuleOkcu' }));
  };
  // köy: evler iki sıra, ortada meydan; koyunlar yamaçta
  const koyKur = (L, p) => {
    const E = [[-46, 14, .1], [-28, 24, -.2], [-9, 20, .05], [12, 25, .15], [33, 18, -.1], [50, 6, .3], [-38, -14, 3.3], [-14, -18, 3.0], [22, -16, 3.2], [44, -20, 2.9]];
    E.forEach((e, i) => L.yapilar.push(koy(p, e[0], e[1], e[2], { tur: i % 4 === 3 ? 'ahir' : 'ev', sinif: 'ev', can: 60, onem: .3, say: 'ev', nisan: true, grup: 'koy', boy: 8, r: 5.5 })));
    const m = yer(p, 0, 2), a = yer(p, 58, -34), b = yer(p, -52, -36); L.canlilar.push({ tur: 'koylu', x: m.x, z: m.z, n: 12, r: 34, grup: 'koylu' }, { tur: 'koyun', x: a.x, z: a.z, n: 8, r: 16 }, { tur: 'inek', x: b.x, z: b.z, n: 4, r: 14 });
  };
  // kamp: çadırlar, iki mancınık, barut ve askerler
  const kampKur = (L, p) => {
    for (let i = 0; i < 9; i++) { const a = i / 9 * TAU, r = 30 + (i % 3) * 7; L.yapilar.push(koy(p, Math.cos(a) * r, Math.sin(a) * r * .72 - 6, a, { tur: 'cadir', sinif: 'cadir', can: 30, onem: .25, boy: 4, r: 3.4, grup: 'kampCadir' })); }
    L.makineler.push(koy(p, -30, 34, 0, { tur: 'mancinik', grup: 'kamp' }), koy(p, 30, 36, 0, { tur: 'mancinik', grup: 'kamp' })); L.mangalar.push(koy(p, -4, 30, 0, { n: 8, grup: 'kampAsker' }), koy(p, 6, -14, 0, { n: 6, grup: 'kampAsker' }));
    for (const [a, b] of [[-26, 28], [-25, 29.4], [-27, 29.6], [25, 30], [26.4, 31], [3, 4], [4.4, 5], [2.4, 5.6], [40, -10], [-40, -8]]) L.esyalar.push(koy(p, a, b, 0, { tur: 'fici' })); L.esyalar.push(koy(p, -12, 8, .7, { tur: 'araba' }), koy(p, 16, 14, -.5, { tur: 'araba' }), koy(p, 46, 24, 0, { tur: 'kaya' }), koy(p, 48, 21, 0, { tur: 'kaya' }));
    const h = yer(p, -48, 2); L.canlilar.push({ tur: 'at', x: h.x, z: h.z, n: 4, r: 7 });
  };
  // kale verisi gelmediyse kullanılan yalın kale: dört köşe kulesi, surlar, kapı, iç kale
  const yalinKale = (L, p) => {
    const y = p.y, W = 74, D = 62, H = 14; for (const [i, s, f] of [[0, -W, D], [1, W, D], [2, -W, -D], [3, W, -D]]) L.yapilar.push(koy(p, s, f, 0, { tur: 'kule_kose', y, sinif: 'kule', kimlik: 'kose' + i, can: 250, grup: 'kaleKule', boy: 24, r: 6.5, onem: .8 }));
    for (const [s, f, d, en, ad] of [[-41, D, 0, 27, 'on1'], [41, D, 0, 27, 'on2'], [0, -D, 0, 66, 'arka'], [-W, 0, Math.PI / 2, 54, 'bati'], [W, 0, Math.PI / 2, 54, 'dogu']]) L.yapilar.push(koy(p, s, f, d, { tur: 'sur', y, sinif: 'sur', kimlik: ad, can: 400, grup: 'kaleSur', boy: H, r: 9, onem: .5, boyut: [en, H, 3] }));
    L.yapilar.push(koy(p, 0, D, 0, { tur: 'kapi', y, sinif: 'kapi', kimlik: 'kapi', can: 300, grup: 'kapi', boy: 12, r: 7, onem: 1.3, ad: 'Kale kapısı' }), koy(p, 0, -22, 0, { tur: 'ickale', y, sinif: 'yapi', kimlik: 'ickale', can: 1e9, nisan: false, boy: 38, r: 16, madde: 'demir' }));
    for (const [i, s, f] of [[0, -W, D], [1, W, D], [2, -W, -D], [3, W, -D]]) L.makineler.push(koy(p, s, f, 0, { tur: 'balista', y: y + 24, grup: 'savunma', ust: 'kose' + i }));
    const hat = (s0, f0, s1, f1, ust, n) => { const a = yer(p, s0, f0, y + H), b = yer(p, s1, f1, y + H); L.mangalar.push({ x: (a.x + b.x) / 2, y: y + H, z: (a.z + b.z) / 2, yon: p.yon, n, grup: 'surOkcu', ust, hat: [a.x, a.z, b.x, b.z] }); }; hat(-62, D, -18, D, 'on1', 8); hat(18, D, 62, D, 'on2', 8); hat(-W, 40, -W, -20, 'bati', 6); hat(W, 40, W, -20, 'dogu', 6);
    L.mangalar.push(koy(p, 0, 30, 0, { y, n: 8, grup: 'avlu' })); L.makineler.push(koy(p, -34, 14, 0, { tur: 'mancinik', y, grup: 'patronDestek' }), koy(p, 34, 14, 0, { tur: 'mancinik', y, grup: 'patronDestek' })); for (const [a, b] of [[-20, 40], [-21.6, 41], [22, 38], [40, 20], [41, 21.6]]) L.esyalar.push(koy(p, a, b, 0, { tur: 'fici', y })); L.esyalar.push(koy(p, 12, 34, 1, { tur: 'araba', y }), koy(p, 9, 70, .4, { tur: 'araba' }), koy(p, -10, 69, 0, { tur: 'fici' }), koy(p, -11.4, 70, 0, { tur: 'fici' })); // kapının önündeki barut arabası: akıllı oyuncunun kestirme yolu
   
    L.patron = koy(p, 0, -22, 0, { tur: 'ejderkiran', y: y + 38, ust: 'ickale', destek: 'patronDestek' });
  };

  // yerin yapıları kale_<id>.json'da varsa oradan (KK.Yapi.yerlestir oturtur), yoksa buradaki yalın kurucudan
  const oturt = (L, Y, K, ad, yedek) => { if (K && K[ad] && K[ad].yapilar && K[ad].yapilar.length && KK.Yapi.yerlestir) {
      const p = Y[ad], k = K[ad], q = k.kafes; KK.Yapi.yerlestir(L, p, k); if (q) L.kafes = koy(p, q.sag, q.ileri, q.don || 0, { y: p.y + (q.dy || 0) }); // yumurtanın kafesi
      const t = KK.Yapi.turler && KK.Yapi.turler.mangal, a = t && t.b && t.b.isaret || [0, 1.55, 0, .45]; // ateşin yeri mangalın kendi verisinden
      for (const m of k.yapilar) if (m.tur === 'mangal') { const n = yer(p, m.sag, m.ileri, 0); L.mangallar.push({ x: n.x, y: (m.zemin ? KK.Arazi.yuk(n.x, n.z) : p.y) + (m.dy || 0) + a[1], z: n.z, r: a[3] * (ad === 'kale' ? 3.2 : 1.35), alarm: ad === 'kale' }); }
    } else yedek(); };

  /* ==================== ALTIN GÖL ==================== */
  const gol = {
    ad: 'Altın Göl', alt: 'Granit duvarların arasında altın bir göl', hazir: true, gok: ['altin', {}], su: { hal: 'gol' }, hizli: 360, kukre: false,
    yuva: { x: -566, y: 252, z: 1088, yon: .20944 }, basla: { x: 0, y: 45, z: 1750, yon: 0 },
    ilk: { x: -447, y: 63, z: 812, yon: 1.135, hiz: 55 }, serbest: { x: -150, y: 46, z: -470, yon: .12, hiz: 34 }, // serbest uçuş kalenin karşısında, güneşe doğru başlar: yakacak şey hemen önünde
    tur: { yapi: null, arac: ['balista', 'ejderkiran', 'mancinik', 'kayik', 'araba', 'kafes', 'yumurta', 'fici', 'kaya'], kal: ['okcu', 'mizrakci', 'tayfa', 'yuzbasi', 'koylu', 'kadin', 'koyun', 'inek', 'at', 'marti', 'karga'] },
    madalya: { hizli: ['Rüzgâr kanat', 'Altı dakikanın altında bitir'], filo: ['Göl temiz', 'Bütün kayıkları yak'], kemer: ['Taş kemer', 'Kemerin altından geç'], dusmeden: ['Düşmeyen', 'Hiç düşmeden bitir'], koy: ['Merhamet ya da kül', 'Köye hiç dokunma ya da taş üstünde taş bırakma'] },
    yerlesim(Y, K) {
      const L = { yapilar: [], makineler: [], mangalar: [], kayiklar: [], canlilar: [], esyalar: [], kuslar: [], mangallar: [], patron: null, kafes: null }; for (const a of ['kule1', 'kule2']) oturt(L, Y, K, a, () => kule(L, Y[a], a)); for (const a of ['kule1', 'kule2']) for (const s of [-4.7, 4.7]) L.mangallar.push(koy(Y[a], s, 4.7, 0, { y: Y[a].y + 27.7, r: .62, ust: a })); /* kulenin göle bakan köşelerinde iki meşale: koyu yarın önünde uzaktan seçilsin */ oturt(L, Y, K, 'koy', () => koyKur(L, Y.koy)); oturt(L, Y, K, 'kamp', () => kampKur(L, Y.kamp)); oturt(L, Y, K, 'kale', () => yalinKale(L, Y.kale)); oturt(L, Y, K, 'ada', () => { });
      // devriye: üç kayık, filmin bıraktığı yerin tam önünde; biri yolda, ikisi az ötede (aralarında ikişer yüz metre), sonuncusundan birinci kuleye geçilir. limandakiler demirli
      L.kayiklar.push({ grup: 'devriye', okcu: 4, yol: [[-150, 670], [-20, 640], [20, 720], [-110, 760]] }, { grup: 'devriye', okcu: 4, yol: [[-120, 560], [-10, 520], [-40, 430], [-140, 460]] }, { grup: 'devriye', okcu: 5, yol: [[-260, 520], [-180, 430], [-240, 340], [-310, 430]] });
      L.kayiklar.push({ grup: 'liman', okcu: 3, x: 316, z: -596, yon: 2.6 }, { grup: 'liman', okcu: 3, x: 300, z: -520, yon: 2.9 }, { grup: 'liman', okcu: 4, x: -30, z: -992, yon: 1.4 });
      // uzun yolların ortasında iki kayık önünü keser: kuleden kampa, kamptan kaleye giderken de yapacak iş olsun (filo madalyasına sayılır)
      L.kayiklar.push({ grup: 'liman', okcu: 3, yol: [[70, -300], [210, -330], [230, -440], [90, -420]] }, { grup: 'liman', okcu: 3, yol: [[210, -720], [90, -790], [40, -700], [160, -640]] });
      L.kuslar.push({ tur: 'marti', x: -20, y: 26, z: 1500, n: 8, r: 34 }, { tur: 'marti', x: -190, y: 44, z: 900, n: 6, r: 28 }, { tur: 'marti', x: 300, y: 34, z: -830, n: 6, r: 30 }, { tur: 'karga', x: Y.kale.x, y: Y.kale.y + 62, z: Y.kale.z, n: 7, r: 40 }); L.esyalar.push({ tur: 'kaya', x: Y.ada.x, z: Y.ada.z }, { tur: 'kaya', x: Y.ada.x + 3, z: Y.ada.z + 2 }); return L;
    },
    asamalar: [
      { ad: 'siyir', yazi: 'Suya in, gölü sıyır', etiket: 'SUYA', olcu: 'su', hedef: { ileri: 190 }, bitis: { siyir: 3 }, kontrol: true, muzik: 'sakin', film: 'acilis', ipucu: ['cubuk', 'Suya doğru in', 'cubuk'], anlar: [{ sn: .6, kosul: () => KK.Oyuncu.altSu && KK.Oyuncu.yer < 16, f: G => G.yoldas(8, 6) }], sakin: true, giris: () => KK.Dusman.uyut('kuleBalista') /* kulenin balistası sırası gelene kadar susar */ },
      { ad: 'kayik', yazi: 'Devriye kayıklarını yak', etiket: 'KAYIĞA', hedef: { grup: 'devriye' }, bitis: { yok: 'devriye' }, kontrol: true, muzik: 'sakin', giris: () => { KK.Dusman.uyut('kuleBalista'); KK.Dusman.sus(3.5); /* yeni gelen önce alevi öğrenir, sonra ok yer */ }, ipucu: ['alev', 'Yaklaş, basılı tut', 'alev'] },
      { ad: 'kule', yazi: 'Gözcü kulelerini yık', etiket: 'KULEYE', hedef: { grup: 'kule' }, bitis: { yok: 'kule' }, kontrol: true, muzik: 'sakin', giris: () => KK.Dusman.uyandir('kuleBalista'), ipucu: ['top', 'Taşı ateş topu yıkar', 'top'], isaret: { grup: 'kule', film: 'isaret', yer: 'kale', yazi: 'Kule haber verdi. Kale uyandı.' } },
      { ad: 'kamp', yazi: 'Kamptaki mancınıkları yak', etiket: 'KAMPA', hedef: { yer: 'kamp', yakin: 330, grup: 'kamp', etiket: 'MANCINIĞA' }, bitis: { yok: 'kamp' }, kontrol: true, muzik: 'sakin', ipucu: ['hizlan', 'Basılı tut, hızlan', 'hiz'] },
      { ad: 'kale', yazi: 'Kaleye saldır, balistaları sustur', etiket: 'KALEYE', hedef: { yer: 'kale', yakin: 400, grup: 'savunma', etiket: 'BALİSTAYA' }, bitis: { yok: 'savunma' }, kontrol: true, on: 'kale', muzik: 'savas', sesler: [{ ad: 'can', yer: 'kale' }], ipucu: ['hiz', 'Kısa dokun, yuvarlan', 'hiz'] },
      { ad: 'kapi', yazi: 'Kapıyı parçala', etiket: 'KAPIYA', hedef: { grup: 'kapi' }, bitis: { yok: 'kapi' }, on: 'kale', ipucu: ['dur', 'Basılı tut, asılı kal', 'dur'], muzik: 'savas', sesler: [{ ad: 'can', yer: 'kale' }] },
      { ad: 'patron', yazi: 'Ejder Kıran’ı yok et', etiket: 'EJDER KIRAN', hedef: { patron: 1 }, bitis: { patron: 1 }, kontrol: true, muzik: 'patron', film: 'patron', ipucu: ['kepenk', 'Kepenk açılınca ateş topu at', 'top'] /* tek başparmakla yapılabilen iş */, giris: () => { for (const g of ['surOkcu', 'avlu']) KK.Dusman.uyut(g); } /* dövüş patronladır: surdaki yüz okçu ondan çok can alıyordu */, baslik: ['Ejder Kıran', 'DEMİR KRAL’IN DEV BALİSTASI'] },
      { ad: 'yumurta', yazi: 'Yumurtanı al', etiket: 'YUMURTAYA', hedef: { yumurta: 1 }, bitis: { tut: 'yumurta' }, kontrol: true, baris: true, muzik: 'huzun', sesler: [{ ad: 'kalp', yer: 'yumurta', guc: 1.2 }], ipucu: ['pence', 'Yavaşla, pençele', 'pence'] },
      { ad: 'yuva', yazi: 'Yuvaya dön', etiket: 'YUVAYA', hedef: { yer: 'yuva' }, bitis: { varis: ['yuva', 70] }, kontrol: true, ipucu: ['hizlan2', 'Basılı tut, hızlan', 'hiz'],
        anlar: [{ sn: 4.5, yazi: 'Kalbi atıyor.' }, { uz: 1830, yazi: 'Kale arkanda kaldı. Artık kimse alamaz.' }, { uz: 1500, f: G => G.yoldas(10, 16) }, { uz: 1330, yazi: 'Isındı. Seni tanıyor.' }, { uz: 1000, yazi: 'Dört kardeşi daha var. Onları da bulacaksın.', kal: 4 }, { uz: 640, yazi: 'Yuva şu kayanın tepesinde.', kus: ['marti', 7] }, { uz: 260, yazi: 'Geldik.' }], dogum: { yer: 'kule2', y: 74 }, baris: true, muzik: 'zafer', sesler: [{ ad: 'kalp', yer: 'yumurta', guc: .7 }], sonFilm: 'son' },
    ],
  };
  KK.Bolumler = {
    gol,
    liman: { ad: 'Sisli Liman', alt: 'Sisin içinde uyuyan savaş filosu', hazir: true, /* kendisi js/36-liman.js'te; buradaki satırı atolye/yayinla.py okur */ gok: null, asamalar: [], madalya: {}, tur: {} },
    karli: { ad: 'Ak Geçit', alt: 'Çığların beklediği yüksek geçit', hazir: false, gok: null, asamalar: [], madalya: {}, tur: {} },
    firtina: { ad: 'Fırtına Burnu', alt: 'Dalgaların dövdüğü deniz kalesi', hazir: false, gok: null, asamalar: [], madalya: {}, tur: {} },
    kul: { ad: 'Kül Dağı', alt: 'Son yumurta, son düşman', hazir: false, gok: null, asamalar: [], madalya: {}, tur: {} },
  };
})(window.KK);
