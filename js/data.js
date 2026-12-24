/* Oyunun içeriği: temalar, gezegenler, ahali, deyim kartları, takma diş takımları, metinler.
   Burada mantık yok, sadece veri. Denge ayarı yapılacaksa ilk bakılacak yer. */
(function (root) {
  'use strict';
  const DD = root.DD = root.DD || {};
  const rgb = h => [parseInt(h.slice(1, 3), 16) / 255, parseInt(h.slice(3, 5), 16) / 255, parseInt(h.slice(5, 7), 16) / 255];

  /* ---------- temalar ---------- */
  const NIGHT = { nightA: '#1c1146', nightB: '#2e1c72', nightT: '#8a7fdc', nightS: '#beb4ff', dayT: '#fffaf0', dayS: '#fffdf8', bloodA: '#ff3358', bloodB: '#8f0f33', glass: '#3f2468', cone: '#ffe38a' };
  const theme = o => { const p = Object.assign({}, NIGHT, o.pal), r = {}; Object.keys(p).forEach(k => { r[k] = rgb(p[k]); }); o.rgb = r; o.css = p; return o; };

  const THEMES = {
    koy: theme({
      ad: 'Köy', pal: { dayA: '#ffdc8c', dayB: '#ff9f70', ray: '#fff0b8', dusk: '#ff6d7f' },
      soil: { rim: '#8fcf5a', rimD: '#4f9a4c', soil: ['#a8623c', '#86452f', '#66302c'], tuft: true, frame: '#a88f9a' },
      yapi: ['ev', 'kavak', 'degirmen', 'agac', 'ev2', 'kavak'],
    }),
    bostan: theme({
      ad: 'Sarımsak Bostanı', pal: { dayA: '#f3f7a0', dayB: '#8fd07a', ray: '#fdffd0', dusk: '#f08a5a' },
      soil: { rim: '#b5d957', rimD: '#6ea645', soil: ['#8a5a34', '#6d402c', '#532d2b'], tuft: true, frame: '#9a9a78' },
      yapi: ['korkuluk', 'ev2', 'agac', 'korkuluk', 'degirmen'], engel: 'sarim_bitki',
    }),
    sahil: theme({
      ad: 'Yazlık', pal: { dayA: '#c9fff2', dayB: '#46c8dc', ray: '#eafff8', dusk: '#ff8f7a' },
      soil: { rim: '#ffe29a', rimD: '#ecb866', soil: ['#d99a5a', '#b0714a', '#7f4a42'], tuft: false, frame: '#d9b08a' },
      yapi: ['semsiye', 'palmiye', 'semsiye', 'ev2', 'palmiye', 'semsiye'],
    }),
    sehir: theme({
      ad: 'Mahalle', pal: { dayA: '#ffd0b0', dayB: '#f47a92', ray: '#ffe8d4', dusk: '#b04fc0' },
      soil: { rim: '#8f8aa8', rimD: '#615c84', soil: ['#6f5a78', '#54436a', '#3f3058'], tuft: false, frame: '#8a86ac' },
      yapi: ['apartman', 'direk', 'blok', 'kule', 'apartman', 'direk'],
    }),
    safari: theme({
      ad: 'Safari', pal: { dayA: '#ffeaa0', dayB: '#f3a548', ray: '#fff6c8', dusk: '#e8505a' },
      soil: { rim: '#e8c45a', rimD: '#c08a3c', soil: ['#b8683a', '#94482f', '#6d312c'], tuft: true, frame: '#b89070' },
      yapi: ['kuru', 'agac', 'kaktus', 'kuru', 'agac'],
    }),
    klinik: theme({
      ad: 'Diş Kliniği', pal: { dayA: '#f2fffb', dayB: '#8fe3d2', ray: '#ffffff', dusk: '#ff8fae' },
      soil: { rim: '#e4f3f7', rimD: '#a4cfdc', soil: ['#6fa9b8', '#4f8298', '#3b6180'], tuft: false, frame: '#bcd8e2' },
      yapi: ['klinik', 'tabela', 'blok', 'tabela'],
    }),
    lunapark: theme({
      ad: 'Lunapark', pal: { dayA: '#ffd9ef', dayB: '#d08cf0', ray: '#fff0fa', dusk: '#ff6a9a' },
      soil: { rim: '#ff9fc4', rimD: '#d9648f', soil: ['#a04a90', '#7b3a80', '#572c68'], tuft: false, frame: '#d9a0d0' },
      yapi: ['dolap', 'cadir', 'direk', 'cadir'],
    }),
    kutup: theme({
      ad: 'Kutup', pal: { dayA: '#ffffff', dayB: '#a9d6fa', ray: '#ffffff', dusk: '#9a8cff' },
      soil: { rim: '#f6fcff', rimD: '#bfe0f7', soil: ['#8dbfe8', '#6597d0', '#4a70b0'], tuft: false, frame: '#b9d6f2' },
      yapi: ['buzul', 'iglu', 'kardan', 'buzul', 'iglu'], buz: true,
    }),
    peri: theme({
      ad: 'Peri Bahçesi', pal: { dayA: '#ffe6fb', dayB: '#a78cf5', ray: '#fff4ff', dusk: '#ff7ac0' },
      soil: { rim: '#c9f08a', rimD: '#7cc06a', soil: ['#b06ac0', '#8650a8', '#5f3a8a'], tuft: true, frame: '#e0b0e8' },
      yapi: ['mantar', 'firca', 'mantar', 'firca', 'mantar'],
    }),
  };

  // Yapıların yüksekliği (gölge için), yarı genişliği, gece ışığı var mı
  const YAPI = {
    ev: [53, 23, 1], ev2: [42, 18, 1], apartman: [88, 17, 1], blok: [66, 16, 1], kule: [84, 12, 1], klinik: [44, 24, 1], degirmen: [48, 11, 1],
    dolap: [88, 26, 0], cadir: [36, 21, 0], kavak: [68, 7, 0], agac: [45, 14, 0], kuru: [46, 7, 0], palmiye: [54, 11, 0], semsiye: [37, 20, 0],
    korkuluk: [44, 9, 0], tabela: [62, 9, 0], direk: [47, 2, 0], buzul: [52, 10, 0], iglu: [20, 20, 0], kardan: [33, 8, 0], mantar: [31, 11, 0], firca: [70, 5, 0], kaktus: [28, 6, 0],
  };

  /* ---------- ahali ----------
     hp: kaç ısırık, kan: verdiği kan, v: yürüyüş hızı, hz: ses perdesi, tur: dost | tehdit | odul */
  const AHALI = {
    koylu: { ad: 'Dayı', hp: 1, kan: 1, v: 15, hz: 150, tur: 'dost', boyun: 'boyun_b' },
    genc: { ad: 'Kulaklıklı Genç', hp: 1, kan: 1, v: 19, hz: 210, tur: 'dost', boyun: 'boyun_c', duymaz: true },
    teyze: { ad: 'Teyze', hp: 1, kan: 1, v: 12, hz: 290, tur: 'dost', boyun: 'boyun_a', terlik: true },
    turist: { ad: 'Turist', hp: 1, kan: 2, v: 14, hz: 235, tur: 'dost', boyun: 'boyun_d', flas: true },
    hasta: { ad: 'Boyunluklu', hp: 1, zirh: 1, kan: 2, v: 11, hz: 190, tur: 'dost', boyun: 'boyun_d' },
    patron: { ad: 'Ensesi Kalın', hp: 3, kan: 2, v: 10, hz: 105, tur: 'odul', boyun: 'boyun_kalin' },
    zurafa: { ad: 'Zürafa', hp: 5, kan: 2, v: 13, hz: 95, tur: 'odul' },
    avci: { ad: 'Avcı', hp: 1, kan: 2, v: 12, hz: 135, tur: 'tehdit', boyun: 'boyun_a' },
    sarim: { ad: 'Sarımsakçı', hp: 1, kan: 2, v: 12, hz: 165, tur: 'tehdit', boyun: 'boyun_c', kokulu: true },
    bekci: { ad: 'Bekçi', hp: 1, kan: 2, v: 22, hz: 128, tur: 'tehdit', boyun: 'boyun_b' },
    horoz: { ad: 'Horoz', hp: 1, kan: 3, v: 14, hz: 420, tur: 'tehdit' },
    disci: { ad: 'Dişçi', hp: 1, kan: 3, v: 24, hz: 175, tur: 'tehdit', boyun: 'boyun_a' },
  };
  const BOSS = {
    helsing: { ad: 'Vanlı Helsing', unvan: 'Van\'dan geldi, otlu peynirini de getirdi', hp: 8, kan: 20, hz: 100 },
    basdisci: { ad: 'Prof. Dr. Azı', unvan: 'Başdişçi. "Bir bakalım şu dişlere."', hp: 13, kan: 30, hz: 120 },
    peri: { ad: 'Diş Perisi', unvan: 'Dişini yastığın altına değil, avucuna istiyor', hp: 11, kan: 40, hz: 520 },
  };

  /* ---------- gezegen türleri ----------
     Haritada seçilir. agirlik: kim ne sıklıkta gelir. zorluk arttıkça tehdit payı büyür. */
  const GEZEGEN = {
    koy: { tema: 'koy', ad: 'Çıtırköy', not: 'Sakin. Horozu saymazsak.', dost: { koylu: 5, teyze: 3, genc: 1 }, tehdit: { horoz: 3, avci: 2 }, r: 128 },
    bostan: { tema: 'bostan', ad: 'Sarımsaklı', not: 'Kokudan yanına yaklaşılmıyor. Kan 1,3 kat.', dost: { koylu: 4, teyze: 3, hasta: 1 }, tehdit: { sarim: 5, avci: 1, horoz: 1 }, r: 130, odul: { kan: 1.3 } },
    sahil: { tema: 'sahil', ad: 'Yazlıklar', not: 'Gölge az, flaş çok.', dost: { turist: 6, genc: 2, teyze: 2 }, tehdit: { bekci: 2, avci: 2 }, r: 126, sun: 1.12 },
    sehir: { tema: 'sehir', ad: 'Üst Mahalle', not: 'Uzun binalar, uzun gölgeler. Ensesi kalınlar burada.', dost: { genc: 4, teyze: 2, koylu: 2, patron: 2 }, tehdit: { bekci: 4, avci: 2 }, r: 142 },
    safari: { tema: 'safari', ad: 'Zürafa Safarisi', not: 'Bu kadar boynu bir arada görmedin.', dost: { zurafa: 5, turist: 3, koylu: 1 }, tehdit: { avci: 4 }, r: 136 },
    klinik: { tema: 'klinik', ad: 'Klinikler', not: 'Dişçiler takma dişine göz dikti. Kan 1,25 kat.', dost: { hasta: 5, teyze: 2, genc: 1 }, tehdit: { disci: 5, bekci: 1 }, r: 128, odul: { kan: 1.25 } },
    lunapark: { tema: 'lunapark', ad: 'Lunapark', not: 'Kalabalık. Sarımsakçısı da var, horozu da.', dost: { genc: 4, turist: 3, koylu: 2, teyze: 2 }, tehdit: { horoz: 2, sarim: 2, bekci: 2 }, r: 134, dolmus: 1.7 },
    kutup: { tema: 'kutup', ad: 'Kuzey Kutbu', not: 'Yerler buz, frene güvenme.', dost: { turist: 3, hasta: 3, koylu: 3 }, tehdit: { avci: 3, bekci: 2, horoz: 1 }, r: 124 },
    b_helsing: { tema: 'bostan', ad: 'Otlu Peynir Yaylası', not: 'Vanlı Helsing seni bekliyor.', dost: { koylu: 4, teyze: 2 }, tehdit: { horoz: 1 }, r: 134, boss: 'helsing' },
    b_basdisci: { tema: 'klinik', ad: 'Fakülte Hastanesi', not: 'Başdişçi matkabı ısıtıyor.', dost: { hasta: 4, genc: 2 }, tehdit: { disci: 1 }, r: 134, boss: 'basdisci' },
    b_peri: { tema: 'peri', ad: 'Yastık Altı', not: 'Diş Perisi\'nin evi.', dost: { teyze: 2, turist: 2, genc: 2 }, tehdit: { bekci: 1 }, r: 138, boss: 'peri' },
  };
  const SECILEBILIR = ['koy', 'bostan', 'sahil', 'sehir', 'safari', 'klinik', 'lunapark', 'kutup'];

  /* Gezegen ekleri: seçimi risk/ödül kararına çevirir */
  const EK = {
    cift: { ad: 'Çift güneş', not: 'Gece dar, kan 1,5 kat', cift: 1.05, kan: 1.5, risk: 2 },
    kumes: { ad: 'Kümes', not: 'Horozlar güneşi kışkırtır, kan 1,3 kat', ek: { horoz: 3 }, kan: 1.3, risk: 1 },
    zurafa: { ad: 'Kaçak zürafa', not: 'Bir zürafa kayıp, bul ve ısır', ek: { zurafa: 1 }, risk: 0 },
    sefer: { ad: 'Dolmuş seferi', not: 'Dolmuş durmadan yolcu indiriyor', dolmus: 1.8, risk: 0 },
    av: { ad: 'Av mevsimi', not: 'Avcı çok, kan 1,4 kat', ek: { avci: 2 }, kan: 1.4, risk: 1 },
    sifa: { ad: 'Kan bankası', not: 'Tabuta girince 1 can dolar', can: 1, risk: 0 },
    uzun: { ad: 'Uzun gece', not: 'Güneş ağır dönüyor', sun: 0.6, risk: 0 },
  };

  /* ---------- deyim kartları ----------
     Hepsi bildiğin deyimin kelimesi kelimesine uygulanmış hali. en: en çok kaç kez alınır, n: nadirlik (1 sık .. 3 nadir) */
  const KART = {
    bile: { ad: 'Diş Bilemek', not: 'Her volede çarpan 1 fazla artar.', en: 2, n: 2, tip: 'dis' },
    doymaz: { ad: 'Gözü Doymaz', not: 'Diş doymadan önce 2 boyun fazla ısırır.', en: 3, n: 1, tip: 'dis' },
    kopek: { ad: 'Köpek Dişi', not: 'Diş boyun kokusu alır, yüksekliğini kendi ayarlar.', en: 1, n: 1, tip: 'dis' },
    sut: { ad: 'Süt Dişleri', not: 'Her 3 ısırıkta bir minik diş kopar, o da ısırır.', en: 3, n: 1, tip: 'dis' },
    yirmilik: { ad: 'Yirmilik Diş', not: 'Gezegeni kendi kendine turlar, önüne geleni ısırır.', en: 3, n: 2, tip: 'dis' },
    gecir: { ad: 'Diş Geçirmek', not: 'Boyunluk, sarımsak, kerpeten fark etmez: geçirir.', en: 1, n: 2, tip: 'dis' },
    tel: { ad: 'Diş Teli', not: 'Her 3 ısırığın birinde elektrik atlar, yandaki boynu da alır.', en: 3, n: 1, tip: 'dis' },
    ip: { ad: 'Diş İpi', not: 'Dişi attığın yere ip gerilir. Koşan kapaklanır, gelen kazık takılır.', en: 2, n: 1, tip: 'dis' },
    gicirt: { ad: 'Diş Gıcırdatmak', not: 'Yere düşen diş koşa koşa sana döner, yoluna çıkanı ısırır.', en: 1, n: 1, tip: 'dis' },
    gargara: { ad: 'Gargaraya Getirmek', not: 'Dişi yakalayınca püskürtürsün: çevrendeki herkes sersemler.', en: 2, n: 1, tip: 'dis' },
    kanal: { ad: 'Cana Can Katmak', not: 'Her 20 ısırıkta 1 can dolar, gecede en çok 2.', en: 1, n: 2, tip: 'can' },
    kaplama: { ad: 'Altın Kaplama', not: 'Kazandığın kan yüzde 35 artar.', en: 2, n: 1, tip: 'kan' },
    sik: { ad: 'Dişini Sıkmak', not: 'Öldürücü darbede 1 canla ayakta kalırsın. Her gezegende 1 kez.', en: 1, n: 3, tip: 'can' },
    tirnak: { ad: 'Dişinden Tırnağından Artırmak', not: 'Her gecenin sonunda kanına yüzde 20 faiz işler (en çok 40).', en: 2, n: 1, tip: 'kan' },
    disedis: { ad: 'Dişe Diş', not: 'Canın yanınca dört yana süt dişi saçılır.', en: 2, n: 1, tip: 'can' },
    soguk: { ad: 'Soğukkanlı', not: 'Diş yaklaşırken zaman ağırlaşır, vole kolaylaşır.', en: 2, n: 2, tip: 'kan' },
    beyin: { ad: 'Kan Beynine Sıçramak', not: 'Canın yanınca 5 saniye diş hızlanır, kan 2 katına çıkar.', en: 1, n: 1, tip: 'kan' },
    uyku: { ad: 'Kan Uykusu', not: 'Tabuta her girişte 1 can dolar.', en: 1, n: 2, tip: 'can' },
    ense: { ad: 'Ense Yapmak', not: 'Karanlıkta kıpırdamadan durursan Delikanlı barı dolar.', en: 2, n: 1, tip: 'kan' },
    boza: { ad: 'Ensesinde Boza Pişirmek', not: 'Isırdığının yanındakiler korkudan donakalır.', en: 1, n: 1, tip: 'kan' },
    tokat: { ad: 'Osmanlı Tokadı', not: 'Tam zamanında vole, yakındakileri uçurur.', en: 2, n: 2, tip: 'dis' },
    etek: { ad: 'Etekleri Tutuşmak', not: 'Güneşte yanarken yüzde 50 daha hızlı koşarsın.', en: 1, n: 1, tip: 'can' },
    krem: { ad: 'Güneş Kremi 50+', not: 'Güneşte yüzde 45 daha yavaş yanarsın.', en: 2, n: 1, tip: 'can' },
    tansiyon: { ad: 'Tansiyon Hapı', not: 'Fazladan 1 canın olur, dolu gelir.', en: 3, n: 2, tip: 'can' },
    terlik: { ad: 'Pabuç Bırakmamak', not: '5 saniyede bir terlik uçar, en yakın tehdidi sersemletir.', en: 2, n: 1, tip: 'can' },
    kanter: { ad: 'Kan Ter İçinde', not: 'Tek canın kaldıysa hızın ve kazandığın kan yüzde 50 artar.', en: 1, n: 1, tip: 'kan' },
    balcik: { ad: 'Güneş Balçıkla Sıvanmaz', not: 'Sıvanmaz ama denersin: 20 saniyede bir güneş 5 saniye kararır, yakmaz.', en: 2, n: 2, tip: 'can' },
    delikan: { ad: 'Kanı Kaynamak', not: 'Delikanlılık 3 saniye daha uzun sürer, barı da çabuk dolar.', en: 2, n: 2, tip: 'kan' },
  };

  /* ---------- takma diş takımları (kalıcı açılır) ---------- */
  const TAKIM = {
    dis: { ad: 'Emekli Protezi', not: 'Devletin verdiği standart takım. İş görür.', fiyat: 0 },
    disc: { ad: 'Çelik Köprü', not: 'Ağırdır, yavaş uçar ama vurması kolaydır. Boyunluğu da tek geçişte kırar.', fiyat: 60, hiz: 0.9, zirhDel: true, vole: 1.5 },
    disy: { ad: 'Timsah', not: 'Koca ağız: uzaktan kapar, 5 boyunda doyar, kalın enseyi 2 sayar.', fiyat: 120, menzil: 1.5, guc: 2, mide: 1 },
    disa: { ad: '24 Ayar', not: 'Kan 2 katından fazla akar. Ama 1 can eksik başlarsın.', fiyat: 200, kan: 2.2, can: -1 },
    dism: { ad: 'Hayalet Diş', not: 'Dişçi de peri de tutamaz. Hızlıdır, vole zamanı daha dar.', fiyat: 320, hiz: 1.14, hayalet: true, vole: 0.8 },
  };

  /* ---------- kalıcı geliştirmeler ---------- */
  const KALICI = {
    kalp: { ad: 'Emekli Sandığı', not: 'Oyuna 1 fazla canla başla.', en: 2, fiyat: [50, 140] },
    kart: { ad: 'Fazladan Muayene', not: 'Her gece 1 kez yaprakları bedava yenile.', en: 2, fiyat: [40, 110] },
    kan: { ad: 'Kan Grubu Kartı', not: 'Oyuna 60 kan fazlayla başla.', en: 3, fiyat: [30, 70, 130] },
    bar: { ad: 'Kuvvet Macunu', not: 'Delikanlı barı yarı dolu başlar, gençlik 2 saniye uzun sürer.', en: 1, fiyat: [90] },
  };

  /* ---------- metinler ---------- */
  const SOZ = {
    korku: ['Ensemde bir şey var!', 'Dişler uçuyor!', 'Dede n\'apıyon?', 'Kaçıııın!', 'Annem boğazlı giy demişti!', 'Ocağın altı açık kaldı!', 'Atkımı almalıydım!', 'Kolonya getirin!', 'O dişler kimin?!'],
    isirik: ['Ay!', 'Enseeem!', 'Tansiyonum!', 'Pffft!', 'Boynum!', 'Anneeem!', 'Oyy!', 'Gıdıklandım!'],
    dissiz: ['Dede dişini takmamışsın!', 'Gıdıklanıyorum!', 'Isırdın mı şimdi?', 'Önce dişini bul!', 'Çorba ister misin?', 'Bu masaj mıydı?'],
    genc: ['...', '♪♫♪', 'Hı?', 'Şarjım bitti.'],
    terlik: ['Terbiyesiz!', 'Al sana terlik!', 'Yaşından başından utan!'],
    turist: ['Selfie!', 'So exotic!', 'Cheese!'],
    avci: ['Kıpırdama!', 'Gördüm seni!'],
    sarim: ['Sarımsak iyi gelir!', 'Kokla bunu!', 'Al sana bir diş!'],
    bekci: ['Kimlik!', 'Kim var orda?', 'Işığa gel!'],
    disci: ['Ağzını aç!', 'Bunlar çürük!', 'Bir bakayım!'],
    disciKap: ['Bu protez bende kalsın!', 'Emanete aldım!'],
    disciBirak: ['Iyy, bu takma!', 'Garanti dışı!'],
    peri: ['Dişler benim!', 'Yastığın hazır mı?', 'Kaça satarsın?'],
    periBirak: ['Aaa, takmaymış bu!'],
    horoz: ['Ü-ürü-üüü!'],
    dolmus: ['İnecek var!', 'Müsait bir yerde!', 'Köşede bırak kaptan!', 'Para üstü alamadım!'],
    halay: ['Halaya gel dede!', 'Hoppa!', 'Mendili sallaaa!', 'Omuz omuza!'],
    dede: ['Oy belim!', 'Dişim nerde?', 'Gençlik işte...', 'Nerde o eski geceler!', 'Ağzımın tadı kalmadı.'],
    kendi: ['Erken salladım, ensem!', 'Acele ettim, oy ensem!', 'Bu benim boynum!'],
    gunes: ['GÜNAYDIN!', 'Sonunda sarıldık!', 'Bir daha sarılalım!', 'Çok özledim yaaa!'],
    gunesGordu: ['Sarılsak mı?', 'Nerdesin dedem?', 'Saklambaç mı oynuyoruz?', 'Bi\' öpeyim!', 'Beni özledin mi?', 'Azıcık gelsene!', 'Bulurum ben seni!'],
    gunesKacti: ['Tüh!', 'Yaa...', 'Sözümü kesme!', 'Küstüm!', 'Gitme yaa!'],
    gunesKalk: ['Tabut mu? Dur, ben de geleyim!', 'Gitme, daha sarılmadık!', 'Bekle beniii!'],
    gunesHoroz: ['Uyandım uyandım!', 'Biri beni mi çağırdı?'],
    gunesBalcik: ['Gözüme bir şey kaçtı!', 'Kim kapattı ışığı?'],
    helsing: ['Van\'dan buraya geldim!', 'Van kahvaltım yarım kaldı!', 'Peynirin otlusu makbul!', 'Seni kazıklarım!'],
    basdisci: ['Sıradaki hasta!', 'Azıcık acıyacak.', 'Kanal lazım buna.'],
    tam: ['TAM VAKTİNDE!', 'CUK!', 'NEFİS!'],
  };

  /* İlk karşılaşmada bir kez gösterilen tanışma notları (önem sırasıyla) */
  const TANIS = {
    horoz: 'Öterse güneş heyecanlanıp sana koşar. Ötmeden ısır.',
    avci: 'Attığı kazık gezegeni dolanır. Üstünden zıpla ya da tam önüne gelince dokun, baston geri çaksın.',
    disci: 'Önünden gelen dişi kapar, bakar, geri fırlatır. Sırtını döndüğü an gönder.',
    sarim: 'Sarımsak kolyesi ilk dişi geri sektirir. Kolye kopunca bir daha gönder.',
    bekci: 'Feneri güneş gibi yakar. Işığının önünde durma.',
    turist: 'Fotoğraf çekerken önünde durma, flaşı yakar.',
    hasta: 'İlk ısırık boyunluğunu kırar, ikincisi boynunu bulur.',
    patron: 'Ensesi kalın, üç ısırıkta anca.',
    zurafa: 'Boyun uzun, bereket bol: tam beş ısırık.',
    sarim_bitki: 'Yerdeki sarımsaklara basma, üstünden zıpla.',
    b_helsing: 'Çelik boyunluğu soğuk dişi önden sektirir. Arkasından vur ya da iki voleyle kızdırıp gönder. Kazık tam önüne gelince dokun, baston geri çaksın.',
    b_basdisci: 'Önünden gelen dişi kapar, arkasından vur. Kaparsa yanına koş, geri al. Matkapla gelince üstünden zıpla.',
    b_peri: 'Yüksekte uçar. Zıplarken fırlat ya da dalışa geçtiği an vur. Yerdeki dişini sakın unutma.',
  };
  const TANIS_AD = { sarim_bitki: 'Sarımsak tarlası' };

  // Harita ekranının altındaki ipuçları
  const IPUCU = [
    'Zıplarken fırlatırsan diş yüksekten uçar. Dolmuşu vurursan herkes iner.',
    'Güneş sana en kısa yoldan gelir. Bir yana koşup kandır, öbür yana kaç.',
    'Binaların gölgesinde güneş yakmaz.',
    'Hızlanan diş boyunluğu da sarımsağı da deler geçer.',
    'Kazık tam önüne gelince dokun, baston onu sahibine geri yollasın.',
    'Yüzün ne yana dönükse diş o yana gider. Önce belalıyı ısır.',
    'Üst üste üç tam vole, çarpana bir tane daha ekler.',
    'Yere düşen diş zıplaya zıplaya sana döner. Ama koşup alırsan dişçiye kaptırmazsın.',
    'Horozun boynunu öterken yakalarsan fazladan kan alırsın.',
    'Yan yana duranları tek atışta toplamak için kalabalık yöne dön.',
  ];

  /* Oyun sonu: kurbanların yorumları. [koşul, yıldız, isim, yorum] */
  const YORUM = [
    [null, 1, 'Nermin T.', 'Boynum tutulmuş, klimadan sandım. Klima değilmiş.'],
    [null, 2, 'Hüsnü D.', 'Isırık temiz ama kolonya ikram edilmedi.'],
    [null, 1, 'Selin K.', 'Kargo sandım, kapıyı açtım. Paket yok, diş var.'],
    [null, 3, 'Rıza B.', 'Yörüngeye çıktım, manzara güzeldi. Dönüş yolu belirsiz.'],
    [null, 4, 'Cemile H.', 'Tansiyonum 18\'di, 12\'ye indi. Haftaya yine gelsin.'],
    [null, 4, 'Kaan Y.', 'Kulaklık takılıydı, fark etmedim bile. Tavsiye ederim.'],
    [null, 2, 'Muzaffer A.', 'Apartman grubuna yazdım, kimse dişi sahiplenmedi.'],
    ['zurafa', 5, 'Zürafa', 'Beş kere ısırıldım. Boyun uzun olunca hizmet de uzun.'],
    ['patron', 1, 'Cevdet Bey', 'Üç kere ısırdı, muhasebeye bildirdim.'],
    ['turist', 5, 'Klaus', 'Sehr authentisch! Fotoğrafta çıkmadı ama.'],
    ['horoz', 1, 'Çil Horoz', 'Lafımı böldü. Güneşe söyleyeceğim.'],
    ['disci', 2, 'Dt. Oğuz', 'Protezi inceledim. Kırk yıllık. Saygı duydum.'],
    ['kendi', 5, 'Kendi ensem', 'En sadık müşterisiyim.'],
    ['dolmus', 1, 'Dolmuşçu Vedat', 'Yolcular düştü, para üstü bende kaldı.'],
    ['halay', 5, 'Halay başı Yusuf', 'Mendil havada kaldı ama ritim bozulmadı.'],
    ['terlik', 3, 'Şükran Teyze', 'Terliğimi geri istiyorum. Tekini.'],
    ['yandi', 5, 'Güneş', 'Sonunda sarıldık. Biraz fazla sıkmışım galiba, çok utandım.'],
    ['kazik', 1, 'Avcı Tahsin', 'Kendi kazığım bana döndü. İade etmek istiyorum.'],
  ];

  // Oyun sonu: dede neden gitti
  const SON = {
    gunes: 'Başına güneş geçti. Güneş hâlâ el sallıyor.', fener: 'Bekçinin fenerine yakalandı. Kimliği de yoktu.', flas: 'Flaş patladı, dede karardı.',
    ayna: 'Başdişçi aynayla güneşi yüzüne tuttu.', matkap: 'Kanal tedavisi yarıda kaldı.', kazik: 'Kazık yerini buldu.', sarimsak: 'Sarımsak çarptı. Tansiyona iyi gelir derlerdi.',
    peynir: 'Otlu peynirin altında kaldı.', para: 'Para çarptı, hem de bozuk para.', peri: 'Peri hem dişi hem dedeyi götürdü.',
  };

  // Oyun sonu manşetleri: ulaşılan geceye göre
  const MANSET = [
    [1, 'SON DAKİKA: Yaşlı adam dişini düşürdü'], [2, 'SON DAKİKA: Köyde dişli saldırı, dişin sahibi aranıyor'],
    [3, 'SON DAKİKA: Boğazlı kazak karaborsaya düştü'], [5, 'SON DAKİKA: Dişçiler Odası acil toplandı'],
    [7, 'SON DAKİKA: Horoz istifa etti'], [9, 'SON DAKİKA: Güneş rötar yaptı, sebep bir dede'],
    [11, 'SON DAKİKA: Diş Perisi dişe doydu'], [13, 'SON DAKİKA: Diş Perisi iflas bayrağını çekti'],
    [15, 'SON DAKİKA: Dişsiz Drakula milli takıma çağrıldı'],
  ];

  DD.Data = { rgb, THEMES, YAPI, AHALI, TANIS, TANIS_AD, IPUCU, BOSS, GEZEGEN, SECILEBILIR, EK, KART, TAKIM, KALICI, SOZ, YORUM, SON, MANSET };
})(typeof globalThis !== 'undefined' ? globalThis : window);
