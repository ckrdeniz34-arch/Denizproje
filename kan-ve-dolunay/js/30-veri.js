/* Oyunun sayıları: bölgeler, dalgalar, tecrübe, güçler, liderlerin hamleleri. Tasarım belgesinden olduğu gibi gelir, kod buradan okur. */
window.KD = window.KD || {};
KD.VERI = {
  bolge: { // k: komşular, r: taş meydanı, nobet: [x, z, yükseklik], tunek: yüksek yer, duvar: 5-8 m aralıklı duvar çifti, ani: anı yeri, ek: [-e, -i, -de, -in]
    3: { ad: "Gül Bahçesi", x: -250, z: -260, k: [1, 5, 10], tas: [-250, -260], r: 16, nobet: [[-236, -214], [-296, -272], [-206, -284]], dogus: [[-243, -291], [-222, -244], [-275, -268]], tunek: [-265, -306, 9], duvar: [-284, -290], ani: [-303, -279, 6], ozel: "kok", odul: "iyilesme", ek: ["Gül Bahçesi'ne", "Gül Bahçesi'ni", "Gül Bahçesi'nde", "Gül Bahçesi'nin"] },
    4: { ad: "Eski Mezarlık", x: 260, z: -250, k: [1, 7, 10], tas: [260, -250], r: 15, nobet: [[216, -236], [272, -288], [286, -220]], dogus: [[268, -225], [273, -273], [231, -250]], tunek: [253, -271, 13], duvar: [278, -296], ani: [316, -268, 0], ozel: "kapak", odul: "kalkis", ek: ["Eski Mezarlık'a", "Eski Mezarlık'ı", "Eski Mezarlık'ta", "Eski Mezarlık'ın"] },
    5: { ad: "Sisliköy", x: -330, z: 0, k: [3, 6, 8], tas: [-330, 0], r: 15, nobet: [[-288, 8], [-334, -46], [-350, 40]], dogus: [[-349, -22], [-307, 13], [-356, 19]], tunek: [-341, -32, 18], duvar: [-312, 10], ani: [-322, 6, 0], ozel: "sis", odul: "fisilti", ek: ["Sisliköy'e", "Sisliköy'ü", "Sisliköy'de", "Sisliköy'ün"] },
    6: { ad: "Gümüşgöl", x: 0, z: 10, k: [5, 7, 10, 11], tas: [0, 16], r: 16, nobet: [[-28, 102], [38, -66], [-11, 8]], dogus: [[-11, 50], [15, -17], [8, 4]], tunek: [-7, -4, 24], duvar: [-14, -6], ani: [14, 40, -5], ozel: "dusur", odul: "gecis", ek: ["Gümüşgöl'e", "Gümüşgöl'ü", "Gümüşgöl'de", "Gümüşgöl'ün"] },
    7: { ad: "Kervansaray", x: 330, z: -10, k: [4, 6, 9], tas: [330, -10], r: 15, nobet: [[290, -10], [352, -10], [330, -46]], dogus: [[352, -22], [352, 4], [326, 10]], tunek: [321, -36, 15], duvar: [330, -40], ani: [346, 6, 0], ozel: "kapan", odul: "yolcu", ek: ["Kervansaray'a", "Kervansaray'ı", "Kervansaray'da", "Kervansaray'ın"] },
    8: { ad: "Değirmentepe", x: -270, z: 250, k: [2, 5, 11], tas: [-262, 262], r: 15, nobet: [[-232, 228], [-286, 300], [-282, 228]], dogus: [[-286, 265], [-257, 239], [-234, 262]], tunek: [-267, 248, 24], duvar: [-280, 292], ani: [-270, 250, 24], ozel: "davul", odul: "guc", ek: ["Değirmentepe'ye", "Değirmentepe'yi", "Değirmentepe'de", "Değirmentepe'nin"] },
    9: { ad: "Eski Maden", x: 270, z: 260, k: [2, 7, 11], tas: [270, 260], r: 15, nobet: [[216, 244], [286, 202], [322, 282]], dogus: [[275, 242], [288, 266], [253, 269]], tunek: [228, 256, 10], duvar: [300, 276], ani: [318, 276, -14], ozel: "kristal", odul: "hasar", ek: ["Eski Maden'e", "Eski Maden'i", "Eski Maden'de", "Eski Maden'in"] },
    10: { ad: "Taşköprü", x: 0, z: -190, k: [1, 3, 4, 6], tas: [0, -190], r: 14, nobet: [[0, -146], [0, -234], [-4, -117]], dogus: [[0, -150], [0, -230]], tunek: [-5, -204, 12], duvar: [18, -190], ani: [-20, -188, -12], ozel: "dusur", odul: "akin", ek: ["Taşköprü'ye", "Taşköprü'yü", "Taşköprü'de", "Taşköprü'nün"] },
    11: { ad: "Karaçam", x: 0, z: 200, k: [2, 6, 8, 9], tas: [-15, 268], r: 14, nobet: [[-54, 240], [18, 238], [-14, 220]], dogus: [[11, 249], [-38, 281], [-14, 240]], tunek: [-26, 236, 13], duvar: [8, 246], ani: [-66, 216, 0], ozel: "boru", odul: "pusu", ek: ["Karaçam'a", "Karaçam'ı", "Karaçam'da", "Karaçam'ın"] }
  },
  ev: { // yol: kuşatmanın başladığı yer, avlu: son dalgalar, arena: [x, z, r], içi 18 m düz
    1: { ad: "Kızılkale", x: 0, z: -390, k: [3, 4, 10], teras: [0, -360], donus: [0, -362], giris: [3.5, -240.8], yol: [31, -251], kapi: [0, -345], avlu: [0, -382], arena: [0, -415, 22], ek: ["Kızılkale'ye", "Kızılkale'yi", "Kızılkale'de", "Kızılkale'nin"] },
    2: { ad: "Uluorman", x: 0, z: 390, k: [8, 9, 11], ucurum: [-15, 300], donus: [1, 339], yol: [10, 285], kapi: [6.6, 329.9], avlu: [0, 338], arena: [0, 372, 24], ek: ["Uluorman'a", "Uluorman'ı", "Uluorman'da", "Uluorman'ın"] }
  },
  oneri: { 1: [10, 4, 7, 6, 3, 5, 11, 8, 9], 2: [11, 8, 5, 6, 9, 7, 10, 3, 4] }, // yarasaların / ulumanın gösterdiği sıra
  odul: { iyilesme: 1.3, kalkisCan: 100, kalkisR: 6, fisiltiTp: 1.1, gecisSn: 2.5, yolcu: 2, guc: 1.2, hasar: 1.12, akin: -2, pusu: 3, pusuTaban: 1.5 },
  ozel: { gorus: 18, gorusGizli: 9, fener: 45, dusurM: 2.5, boruSn: 2.5, boruGrup: "5S1F", boruGelis: 8, kemerSn: 1.5, davulR: 80, davulHiz: 1.25, davulSusSn: 1.5, kristal: 9, kristalR: 5, kristalHasar: 60, kristalDenge: 60, kristalSn: 45, kokCan: 90, kokIyi: 6, kapak: 4, kapakCan: 80, kapakSn: 10, okUyari: 1.2 },
  kademe: { // sıra = s (0-8). S küçük, F savaşçı, R menzilli, H iri: HIS.md 5.1. Kurt sürüsüne karşı yazıldı; kaleye karşı S sayısı kaleS ile büyür
    nobet: [[], ["3S", "2S1F", "3S"], ["3S", "2S1F", "3S"], ["3S1F", "3S", "2S1R"], ["3S1F", "2S1F", "2S1R"], ["3S1F", "2S1F1R", "2S2F"], ["3S1F", "2S1F1R", "2S2F"], ["3S1F", "2S1F1R", "3S1H"], ["3S1F", "2S1F1R", "3S1H"]],
    dalga: [["5S", "5S1F", "5S2F"], ["5S1F", "5S1F"], ["6S1F1R", "6S2F"], ["6S2F1R", "6S2F1R1H"], ["6S3F1R", "6S2F1R1H"], ["8S2F", "6S3F2R1H"], ["8S3F", "6S4F2R1H"], ["8S3F", "5S3F2R2H"], ["8S4F", "6S3F2R2H"]],
    kaleS: { 2: 3, 3: 4, 5: 7, 6: 8, 8: 10 }, komutan: [0, 1, 1, 1, 1, 1, 1, 1, 1], komutanHamle: { 1: ["atilim", "diken"], 2: ["sicrayis", "sarsinti"] }, komutanUyariEk: 0.3,
    yoldas: [4, 4, 6, 6, 6, 6, 8, 8, 8], arka: [0, 0, 8, 10, 12, 14, 16, 18, 20], izin: { 1: [2, 2, 2, 2, 2, 2, 2, 3, 3], 2: [2, 2, 2, 3, 3, 3, 3, 3, 3] }, hasar: [0.7, 0.8, 0.9, 1, 1, 1.05, 1.1, 1.15, 1.2], hasarIlkVampir: 0.55
  },
  can: { komutan: 900, elci: 400, rakip: 2600, rakipPay: [0.65, 0.8, 1], lider: 12000, kafes: 60, makara: 300 },
  denge: { komutan: 240, elci: 120, rakip: 420, lider: 420 },
  iri: { 1: { komutan: [1500, 380], rakip: [5000, 700] }, 2: { komutan: [2600, 600], rakip: [9000, 1200] }, pay: 0.22 }, // oyuncunun tarafına göre [can, denge]; pay: bir bitirişin götürdüğü
  tas: { adM: 90, dalgaPayi: 75, komutanEsigi: 60, komutanPayi: 25, dokunSn: 1, uyandirSn: 1, kendiSn: 4, kalanEsik: 4, tikanmaM: 45, tikanmaSn: 12, birakmaM: 110, hatirlaSn: 180 },
  renk: { hiz1: 38, r1: 120, hiz2: 95, rMax: 365, bitkiSn: 0.4, enCokDalga: 2, kameraGeri: 26, kameraYukari: 14, bakisDerece: -22, atlaSn: 2.5, topluSn: 6.3 },
  ay: { sure: 2.2, tasma: 0.12, tasmaSn: 1.3, durak: [[0, "#E8F0FF"], [0.25, "#F3E6CF"], [0.5, "#F0B98A"], [0.75, "#D85A3C"], [1, "#B3121F"]], isik: ["#C9DBFF", "#FF9A86"], isikPay: 0.7 },
  yoldas: { ilkSn: 10, enCok: 10, bekci: 3 },
  sinir: { yakinDusman: 14, yakinToplam: 24, uzak: 40 },
  firlat: { tasUzak: 24, sutunM: 45, ayYoluM: 90 },
  akin: { enAzBolge: 3, ilkBekleme: 75, araSn: 330, olayAraSn: 150, sessizSn: 75, yuruyus: 4.5, asker: 6, askerBol: 3, enAzAsker: 5, savasciPay: 0.3, bekci: 4, duelloSn: 6, sans: 0.46, sansKomsu: 0.04, sansUst: 0.64, elciSn: 30, korumaSn: 240, enCok: 3, enUzak: 330, pusuTp: 1.5, sicakSn: 600, sicakNobet: "3S1F", sicakDalga: "6S2F" },
  sefer: { enAzBolge: 2, araSn: 330, asker: 6, savasSn: 90, yipranmaSn: 360, eksiNobet: 1, ekYoldas: 2 },
  cagri: { davetSn: 100, davetSure: 90, okM: 120, isinM: 140 },
  isler: { kafes: { bolgeden: [1, 5, 7] }, kosu: { yol: [[8, 5], [11, 6], [7, 4], [10, 3], [9, 7]], altinSn: [30, 28, 26, 26, 28], halka: 12 }, geyik: { enAzBolge: 3, araSn: 720, kovalaSn: 40, hizPay: [0.9, 1.05], iziSn: 180, iziHiz: 1.15 }, tasma: { araSn: 540, sure: 60, hasar: 1.3, dolum: 2 }, rakip: { bolgeden: [2, 6], r: 14, ikinciGuc: { 1: "S4", 2: "P4" } } },
  bul: { elSn: 2, fener: 7, fenerSn: 40, tasSn: 300, pencere: 24, kargaSn: 180, atesSn: 8, kanatM: 24, kanatUcusM: 90, ezgi: 5, fiskiyeSn: 20, fiskiyeM: 30, siluetM: 150 },
  tp: { S: 2, F: 6, R: 5, H: 15, komutan: 40, elci: 25, bolge: 100, bolgeArtis: 10, geriAlma: 50, akin: 60, kafes: 60, kosu: 40, kosuAltin: 80, hatira: 35, geyik: 80, rakip: [70, 90, 120], tutulma: 150, kusatma: 40 },
  seviye: { esik: [0, 110, 330, 590, 880, 1200, 1550, 1930, 2340, 2900, 3700, 4800, 6000], can: 0.035, hasar: 0.03 }, // 1-13. seviyenin toplam tecrübesi; her yeni seviye bir kart
  gucAc: { guc1: 1, guc2: 3, ulti: 0, ultiEsik: 100, ultiTutulma: 70 }, // kaç bölgeden sonra açılır
  zorluk: { bas: 1, enAz: 0.85, enCok: 1.15, temiz: 0.03, dusme: -0.05, bolgeIci: 0.85, bolgeIciEnCok: 3 },
  guc: { // hasar ve denge HIS.md birimiyle; r: metre, sn: saniye, bekle: yeniden dolma
    K1: { can: 8, iri: 30 }, K2: { isirik: 35, yudum: 14, r: 5, korku: 1.5 }, K3: { pay: 0.5, enCok: 35 }, K4: { r: 5, hasar: 30, denge: 22, enCok: 10, can: 2 },
    S1: { hak: 3, hasar: 10, yavas: 30, sn: 2 }, S2: { kanat: 9, r: 4 }, S3: { bekle: 6, sn: 3, r: 7, hasar: 24, patlaR: 3 }, S4: { sn: 3, hiz: 1.6, hasar: 10, denge: 8, her: 0.5, bekle: 18 },
    G1: { adet: 2, her: 3, hasar: 8, r: 12 }, G2: { boy: 14, enCok: 8, havada: 1.4 }, G3: { yoldas: 2, hasar: 1.4 }, G4: { r: 7, sn: 8 },
    P1: { hasar: 4, sn: 4, kat: 3 }, P2: { denge: 1.3 }, P3: { esik: 40, atilma: 5, hasar: 1.3 }, P4: { boy: 8, en: 2, hasar: 32, denge: 30 },
    A1: { eksi: 12 }, A2: { can: 20, sn: 4 }, A3: { solukSn: 7, geri: 18 }, A4: { esik: 20, sn: 4, r: 8, can: 25, bekle: 90 },
    U1: { kurt: 4, sn: 14 }, U2: { pay: 3, r: 15, enCok: 24 }, U3: { yoldas: 2, hasar: 1.25 }, U4: { sonra: 1.5, kurt: 6, hasar: 30, r: 3, her: 5 }
  },
  golGecesi: { bolge: 4, sn: 58, atlaSn: 2, rakipSn: 34, dususSn: 46, dalgaAra: 0.35 },
  tutulma: { bolge: 5, kararmaSn: 6, gecisM: 350, evDusman: "8S4F", liderCanTabani: 0.8, sahneSn: 25, dusukCan: 30, kalkSn: 2, ultiSn: 25, temizlik: "16S4F", temizlikCan: 0.5, isinAra: 0.4 },
  kusatma: { gerekli: 7, yakin: 8, uzak: 24, isinAra: 0.9, okAra: 2.4, okR: 2.5, yolGrup: ["6S2F", "5S3F1R"], makara: 2, makaraX: 18, makaraGrup: "3S2F", avlu: ["8S4F", "6S3F2R2H"], sekizinci: 1, dokuzuncu: 0.9 },
  lider: { // uyari: şeklin görünmesinden ilk vuruşa kadar. ara: ilk vuruşa göre öteki vuruşlar. hasar: tam canın yüzdesi. acik: sana kalan boşluk. mor: durdurulamaz. dizi: evre evre hamle sırası
    faz: [1, 0.65, 0.30], fazIyilesme: 40, bitirici: 0.22, bedava: 0.12, ara: 0.9,
    1: { ad: "Lâl Hatun", can: 32000, denge: 1800, boy: 1.15, hamle: {
      ucadim: { klip: "sword-regular-combo", uyari: 0.95, ara: [0, 0.5, 1.3], hasar: [7, 7, 12], menzil: 3.6, aci: 120, acik: 1.4 },
      atilim: { klip: "sword-dash-rm", uyari: 0.95, ara: [0], hasar: [15], menzil: 14, en: 1.6, acik: 1.2, sutunSersem: 2.5 },
      diken: { klip: "spell-simple-enter", uyari: 1.05, ara: [0], hasar: [6], adet: [5, 7, 9], aci: [70, 90, 110], hiz: 13, acik: 1.5 },
      sis: { klip: "dodge-back-rm", uyari: 0.6, ara: [], hasar: [], mesafe: 8, acik: 0.3 },
      gul: { klip: "levitate-idle", uyari: 1.0, ara: [], hasar: [], adet: 3, can: 60, koruma: 0.2, denge: 140, acik: 0.5 },
      ayna: { klip: "run-stealth", uyari: 1.2, ara: [0, 1.1, 2.2, 3.3], hasar: [10, 10, 10, 10], kopya: 3, bulma: 0.6, sersem: 4.5, acik: 1.0 },
      ay: { klip: "levitate-entrance", uyari: 1.9, ara: [0], hasar: [28], mor: 1, supurme: 270, sure: 4.5, sutun: 4, sersem: 5.5, acik: 0 } },
      dizi: [["ucadim", "atilim", "ucadim", "diken", "sis"], ["atilim", "ayna", "ucadim", "diken", "sis", "atilim"], ["ay", "atilim", "ucadim", "diken", "sis", "ucadim"]] },
    2: { ad: "Karayel", can: 16000, denge: 1000, boy: 1.8, hamle: {
      pence: { klip: "zombie-scratch", uyari: 0.95, ara: [0, 0.55], hasar: [9, 9], menzil: 4.2, aci: 140, acik: 1.3 },
      sicrayis: { klip: "jump-attack", uyari: 1.3, ara: [0], hasar: [15], mor: 1, menzil: 16, r: 3.2, kilit: 0.5, acik: 1.7 },
      sarsinti: { klip: "attack-ground-pound", uyari: 1.1, ara: [0], hasar: [12], mor: 1, halka: 18, hiz: 12, acik: 1.6 },
      uluma: { klip: "zombie-yell", uyari: 1.6, ara: [], hasar: [], kurt: 4, kesVurus: 3, acik: 1.6 },
      kosu: { klip: "zombie-run", uyari: 1.2, ara: [0], hasar: [17], mor: 1, menzil: 28, hiz: 18, bulma: 0.55, sersem: 4.5, acik: 1.3 },
      ruzgar: { klip: "zombie-yell", uyari: 1.4, ara: [0], hasar: [8], mor: 1, sure: 5, itme: 4, acik: 2.0 },
      aydusu: { klip: "land-three-point", uyari: 1.4, ara: [0, 0.7, 1.4], hasar: [12, 12, 15], mor: 1, r: 3.6, sersem: 5.0, acik: 0 } },
      dizi: [["pence", "sicrayis", "pence", "sarsinti"], ["uluma", "kosu", "pence", "sarsinti", "kosu", "sicrayis"], ["ruzgar", "sicrayis", "pence", "aydusu", "pence", "kosu"]] }
  },
  rakipGuc: { K4: { uyari: 0.6, r: 5 }, S4: { sn: 2, her: 12 }, G4: { uyari: 1, r: 6 }, P4: { uyari: 0.8, boy: 12 }, A4: { esik: 25 }, U4: { uyari: 0.9 } }, // ikinci seferde rakip: ilk kahramanın büyük güçleri
  gece: { kayip: 3, dusmanArtis: 0.08, olayAra: 0.6, sampiyonHamle: 2, huy: { kanYagmuru: { iyilesme: 2, izin: 1 }, sessiz: { yoldas: 0, pusu: 4 }, devAy: { dolum: 2 }, kalabalik: { S: 1.5 }, korSis: { gorus: 25 }, elciler: { araSn: 120, tp: 2 } } }
};
