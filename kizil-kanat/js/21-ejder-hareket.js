/* Kızıl Kanat: ejderhanın hareketi. Saf matematik: çizim yok, DOM yok, adımda bellek ayrılmaz; node'da da çalışır.

   const h = KK.EjderHareket.olustur(iskelet[, tohum]);      her karede: h.adim(dt, d);
   Eksenler oyununki: ileri -Z, sağ +X, yukarı +Y; metre, saniye, radyan.

   GİRDİ d: hiz, yunus (+ yukarı), yatis (+ sağa), donus (rad/sn, + sağa), tirman (m/sn), itki 0-1, fren 0-1, dalis 0-1, alev 0-1, nefes 0-1, at (ateş topu: tek adım),
     kukre 0-1 (ilerleme, 0 = yok), bak {x,y,z} (gövde uzayında yön; h.govde EKLENMEMİŞ gövde), uzan 0-1, tut 0-1, kon 0-1, takla -1..1 (ilerleme, işaret = yan), sars {x,y,z} (1 = sert darbe; yükselen kenar sayılır), olum 0-1, su 0-1.
     Eksik, bozuk ya da sınır dışı değer zararsızdır.
     FİLM DURUŞLARI (js/52-film.js, js/24-yuva.js; yalnız kon varken işler, verilmezse hiçbir şey değişmez): egil 0-1 boyun yere iner, gövde öne çöker (baş yine bak'a döner: aşağı bak) · yuru m/sn, ayaklar adım atar (konumu çağıran yürütür, - geri) ·
       sahlan 0-1 ön ayaklar kalkar, gövde dikilir · yat 0-1 yere uzanır (O.p tünekteki gibi 3,10 m kalır, gövde kendisi iner) · sar -1..1 kuyruk ve boyun o yana kıvrılır (+ sağ) · cadir -1..1 o yandaki kanat çadır gibi yana gerilir ·
       duz 0-1 düz yerde durur: kuyruk sarkmaz, yere serilir (kule tepesinde 0)
   ÇIKTI h.q (yerel dönüşler xyzw), h.t (yerel kaymalar), h.agiz, h.gogusIsi, h.kanatGuc (0-1), h.olay = (ad, güç) => {} : 'cirp' her aşağı vuruşun başı, 'kapan' çene kapandı, 'pence' pençe kavradı.
     h.govde = [y, yunus, yatış]: uçuşun duruşuna EKLENİR: T(konum)·Ry(-yön)·Rx(yunus+govde[1])·Rz(-(yatis+govde[2]))·T(0,govde[0],0). Hazır matris: h.matris(M, x, y, z, yön, yunus, yatis).
     Fren ve asılı kalışta gövdenin dikilmesi, taklanın 360 derecesi de govde'nin içindedir; uçuş kodu ayrıca döndürmez.
     Ek: h.P, h.Q (kemiklerin gövde uzayındaki yeri ve dönüşü), h.deri(D, yer) (deri matrisleri, satır satır 3x4), h.yuk[2] (sağ/sol zar yükü: 1 düz uçuş, 3 sert vuruş, eksi = yukarı dönüş), h.tutma (arka pençelerin arası),
     h.agizYer, h.agizYon (ateşin çıkış yeri ve yönü), h.solunum 0-1, h.faz 0-1 (vuruş fazı, 0 = tepede), h.ayar({tempo, genlik, yavru}), h.sifirla().
   Tünek (kon = 1): gövdenin başlangıç noktası zeminden 3,10 m yukarıda durur, ayaklar yere basılı kalır. */
(function (KK) {
  'use strict';
  const PI = Math.PI, TAU = PI * 2, DR = PI / 180, sin = Math.sin, cos = Math.cos, exp = Math.exp, sqrt = Math.sqrt, abs = Math.abs, atan2 = Math.atan2, asin = Math.asin, acos = Math.acos, floor = Math.floor, max = Math.max, min = Math.min;

  // Kanat kanalları (sağ kanada göre, sol ayna): omuz yukarı, omuz öne, kol burulması (+ ön kenar yukarı), dirsek kapanma, dirsek yukarı, bilek kapanma, bilek yukarı, bilek burulma, yelpaze kapanma (yüzde), parmak yukarı
  const KAL = 0, SUP = 1, BUR = 2, DIR = 3, DIY = 4, BIL = 5, BIY = 6, BIB = 7, KAP = 8, PAR = 9, NK = 10;

  /* ==================== AYAR TABLOSU (açılar derece) ==================== */
  const AYAR = {
    // saniyedeki vuruş (Hz) ve genlik (G): suz = rahat seyir, is = çalışırken, asili = havada asılı / fren; dip = vuruşun dibi, basla / son = süzülmeye giriş çıkış fazı
    ritim: { suzHz: .70, isHz: 1.14, asiliHz: 1.30, suzG: .74, isG: 1, asiliG: 1, dip: .5, basla: .66, son: .95 },
    // vuruş anahtarları: faz 0 = kanat tepede, .50 = dipte; satır = kanal. gecik: dirsek önce, bilek sonra, yelpaze en son
    faz: [0, .07, .16, .28, .40, .50, .60, .71, .82, .92], gecik: [0, .01, .01, -.015, 0, .02, .02, .03, .045, .04],
    seyir: [
      [33, 32, 24, 5, -12, -20, -17, -5, 14, 28], [-4, -3, 0, 5, 9, 8, 3, -4, -8, -7], [2, -4, -9, -11, -7, 0, 8, 11, 9, 6], [15, 4, -3, -4, 0, 6, 24, 38, 40, 28], [0, 2, 4, 4, 1, -2, -5, -6, -4, -2],
      [17, 5, -3, -4, 0, 7, 20, 33, 36, 28], [-10, 0, 6, 6, 1, -8, -20, -25, -22, -17], [0, -3, -6, -7, -4, 1, 6, 8, 6, 3], [16, 4, -4, -5, -1, 5, 18, 31, 33, 26], [-4, -1, 1, 1, 0, -3, -8, -10, -9, -7]],
    guc: [
      [47, 46, 37, 8, -21, -34, -31, -12, 16, 38], [-8, -6, 0, 9, 14, 13, 5, -6, -14, -14], [4, -5, -12, -15, -10, 0, 11, 16, 14, 10], [22, 6, -4, -5, 0, 9, 32, 52, 54, 40], [0, 3, 6, 6, 2, -3, -8, -9, -6, -3],
      [26, 8, -4, -5, 0, 9, 28, 46, 52, 42], [-16, 0, 8, 8, 2, -11, -28, -34, -31, -25], [0, -5, -9, -10, -5, 2, 8, 11, 8, 4], [24, 6, -5, -7, -2, 7, 26, 44, 48, 38], [-6, -2, 2, 2, 0, -4, -11, -14, -13, -10]],
    asili: [
      [54, 50, 35, 6, -19, -31, -28, -8, 23, 46], [-28, -24, -11, 13, 32, 37, 27, 3, -19, -30], [12, -4, -14, -16, -7, 10, 30, 35, 28, 20], [18, 4, -5, -6, 0, 10, 34, 50, 46, 32], [0, 3, 6, 6, 2, -3, -8, -9, -6, -3],
      [20, 6, -5, -6, 0, 9, 28, 42, 42, 32], [-14, 1, 9, 9, 2, -11, -28, -34, -30, -23], [0, -5, -9, -10, -4, 6, 14, 16, 11, 5], [18, 4, -7, -8, -2, 7, 24, 38, 38, 28], [-5, -1, 2, 2, 0, -4, -11, -13, -12, -9]],
    // duran pozlar (kanal sırasıyla)
    poz: {
      suzul: [9, 3, 2, -2, 1, -2, -12, -2, -4, 0], hizli: [7, -10, -2, 25, -1, 21, -13, -2, 15, 0], dalis: [11, -22, -6, 62, -2, 54, -8, 0, 54, -2], takla: [-4, -46, -26, 108, 12, 58, -4, 2, 82, 4], fren: [20, 9, 18, -5, 4, -6, 5, 0, -8, 0],
      uzan: [21, -9, 10, 8, 3, 5, 2, 0, 0, 0], kon: [-10, -54, -34, 114, 14, 56, -5, 4, 81, 2], olum: [46, -16, 8, 38, 6, 32, 12, 0, 36, 2], kukre: [30, 13, 14, -6, 5, -8, 3, 0, -10, 5], arma: [44, 4, 2, 10, 5, 8, -8, 0, -4, 5], esneme: [-20, -30, -14, 30, -4, 14, -12, 0, 8, -8]
    },
    // poza eklenenler (kanal sırasıyla): ic / dis = yatışta iç ve dış kanat, yatHiz = yatma hızı (yatHizIc: yalnız alçalan kanat), yuk = taşınan yük, darbe, silkin = tünekte kanat düzeltme, ruzgar (ruzgarIc: yalnız kırılan kanat)
    ek: {
      ic: [-11, -4, 0, 21, 0, 14, -3, 0, 11, 0], dis: [6, 3, 8, 0, 0, 0, 4, 5, -6, 0], yatHiz: [-4, 0, -8, 0, 0, 0, 0, -6, 0, 0], yatHizIc: [0, 0, 0, 13, 0, 8, 0, 0, 0, 0], yuk: [2.6, 0, 0, 0, 0, 0, 2.2, 0, 0, 0],
      darbe: [9, 0, 0, 27, 0, 19, 0, 0, 17, 0], silkin: [13, 7, 0, -20, 0, -10, 0, 0, -9, 0], ruzgar: [-4.5, 0, -3, 0, 0, 0, 0, 0, 0, 0], ruzgarIc: [0, 0, 0, 15, 0, 11, 0, 0, 8, 0]
    },
    // süzülürken küçük düzeltmeler [genlik, hız]; tit = hızda titreme; olum = ölü kanadın savrulması
    gurultu: { kanat: [[1.7, .27], [1.8, .21], [2.6, .62], [4.2, .33], [0, 0], [3.6, .45], [2.4, .57], [0, 0], [4, .39], [0, 0]], tit: [[0, 0], [0, 0], [.7, 4.1], [0, 0], [0, 0], [0, 0], [.9, 5.3], [0, 0], [.9, 6.1], [0, 0]], olum: [[10, 1.1], [0, 0], [0, 0], [16, .9], [0, 0], [16, 1.3], [12, 1.6], [0, 0], [0, 0], [0, 0]] },
    // parmaklar p1..p4: yelpaze kapanırken ve gerilirken dönüş; hava yükünde yukarı bükülme (a, b, c eklemleri); tit = uç titremesi
    parmak: { kapan: [84, 54, 26, 0], ac: [84, 36, -10, -45], yuk: [[1.4, 2.7, 4.8], [1.8, 3.2, 5.2], [2.2, 4, 6.4], [2, 3.6, 6]], tit: .9 },
    // boyun1..boyun6 (+ yukarı): pay = dönüş payı, hz = dönüş yayının hızı, denge = başın çırpışta sabit kalma payı
    boyun: {
      pay: [.09, .12, .15, .17, .17, .15], hz: [.95, 1.1, 1.3, 1.55, 1.85, 2.2], denge: .95,
      seyir: [3, 3, 1, -1, -2, -2], hizli: [-7, -6, -4, -2, 1, 3], dalis: [-9, -8, -5, -3, 0, 2], fren: [-2, 0, -4, -10, -14, -14], kon: [10, 13, 8, -2, -9, -13], uzan: [-4, -3, -3, -4, -5, -4], olum: [6, 8, 8, 5, 1, -3],
      nefes: [11, 13, 5, -9, -15, -12], vur: [-9, -9, -4, 5, 9, 8], alev: [10, 11, 5, -5, -11, -10], kukreCek: [10, 12, 5, -8, -13, -10], kukreAt: [9, 8, 4, 0, -2, -3]
    },
    // kuyruk1..kuyruk9 (+ aşağı); hz = kas yayı dipte ve uçta, geri = arkadaki halkanın öne tepkisi, hava = akıma uyma, surt = hava direnci, savrul = kabarmaya tepki, yukari = yukarı kıvrılmaya karşı ek sertlik (kamera arkada: kuyruk görüşü kapatmasın)
    kuyruk: {
      seyir: [.5, 1, 1.5, 1.8, 1.2, .4, -.8, -1.6, -2], hizli: [.3, .3, .3, .2, .2, 0, 0, 0, 0], fren: [5, 6, 7, 7, 6, 5, 3, 1, -1], kon: [3, 9, 14, 15, 12, 8, 1, -7, -11], uzan: [-3, -3, -3, -2, -1, 0, 1, 2, 2], su: [-3, -3, -2, -1, 0, 0, 0, 0, 0],
      hz: [2.8, 1.7], sonum: .45, geri: .5, hava: 5, surt: 1.2, yercek: .4, savrul: .3, yukari: 2.6
    },
    // bacaklar: kalça (omuz) ileri, yana açılma, diz (dirsek), bilek, parmak kapanma, parmak açılma
    on: { seyir: [-36, 2, 80, -98, 42, 0], hizli: [-44, 0, 100, -106, 48, -4], fren: [8, 9, 20, -34, -4, 10], uzan: [28, 6, -26, -8, -28, 18], tut: [-12, 2, 44, -60, 30, 0], su: [-22, 4, 54, -78, 30, 0], olum: [30, 16, 20, -30, 22, 6] },
    ar: { seyir: [-59, 3, 35, -68, 38, 0], hizli: [-73, 0, 33, -74, 42, -4], fren: [15, 11, -10, 6, -8, 12], uzan: [27, 8, 10, -16, -30, 20], tut: [-14, 2, 10, -14, 50, 4], su: [-6, 6, 18, -30, -4, 12], olum: [20, 18, -6, -10, 26, 6] },
    // gövde: kaldir = vuruşun kaldırma ivmesi, tepki = kanat ağırlığının tepkisi, yunus = vuruşta burun oynaması, dik = fren duruşu, ileri = vuruşta öne atılma (m), kon = tünekte burun, comel = çömelme (m), kukre = kükrerken şahlanma
    govde: { kaldir: 10.5, tepki: .06, yunus: 6.75, dik: 50, ileri: .16, kon: 7.5, comel: .12, kukre: 19 },
    // film duruşları (egil, yuru, sahlan, yat, sar, cadir). boyun: eklem başına + yukarı; kuyrukSar, boyunSar: eklem başına yan dönüş; ayak*: ön ve arka ayağın yerde kayması (m, ileri +)
    film: {
      egilBoyun: [-19, -15, -8, 1, 8, 9], egilYunus: -8, egilIn: .50, egilAyak: [.30, 0], yatBoyun: [-22, -14, -4, 6, 10, 8], yatIn: 1.86, yatYunus: -5, yatAyak: [1.05, .55], yatYan: [.16, .34], yatKuyruk: .45, sahlan: 24, sahlanKalk: .62,
      boyunSar: [5, 7, 8, 9, 9, 8], kuyrukSar: [7, 11, 15, 18, 20, 22, 23, 24, 24], govdeSar: 5, cadir: [16, -6, -16, 6, -10, 10, -26, 4, -2, -14], adim: 2.1, duty: .62, kaldir: .52, salin: .055
    },
    bakis: { don: .62, yat: .42, duz: .74 }, // baş: dönüş hızına bakış, yatma hızına erken bakış, yatışta ufka uyma payı
    ceneAci: 37, kapakAci: 58,
    // yaylar: [hız Hz, sönüm]
    yay: {
      girdi: [2.2, 1], tavir: [3, 1], agir: [.95, 1], dik: [1.2, 1], kon: [.55, 1], kalkis: [1.5, 1], hizliAc: [3.6, .85], takla: [6.5, .9], omuz: [6.2, .9], dirsek: [5, .82], bilek: [4.2, .72], parmak: [3.6, .68], yuk1: [3.4, .46], yuk2: [2.7, .4], yuk3: [2.1, .34],
      kalk: [.42, .55], yunus: [.62, .5], yatis: [.7, .5], artik: [1.3, .85], bas: [1.8, .88], basHizli: [3.4, .8], goz: [6, 1], cene: [4.6, .72], ceneKapa: [7.5, .9], kapak: [9, 1], irkil: [1.5, .42], vur: [2.3, .5], esne: [1.4, .5],
      but: [1.45, .5], diz: [1.8, .42], ayak: [2.2, .36], tirnak: [3.2, .55], isi: [1.1, 1], nefesAl: [6, .95], kap: [3, .95], sahlan: [2, .95], butH: [2.8, .75], dizH: [3.2, .7], ayakH: [3.6, .65], ruzgar: [.8, .6], yavas: [.35, 1], film: [.85, 1], filmAgir: [.45, 1], duz: [1.2, 1]
    }
  };

  // ---------------- küçük matematik (büyük işlevlere ondalık sayı değil dizi ve yer verilir: sayılar kutulanmaz, çöp çıkmaz) ----------------
  const kis = (x, a, b) => x < a ? a : x > b ? b : x, kar = (a, b, t) => a + (b - a) * t, yum1 = x => x * x * (3 - 2 * x), yum = (a, b, x) => yum1(kis((x - a) / (b - a), 0, 1)), sar = a => a - TAU * floor((a + PI) / TAU);
  const al = (v, a, b, y) => v >= a ? (v <= b ? +v : b) : v < a ? a : y; // girdi süzgeci: sayı değilse y
  const carp = (o, i, a, j, b, k) => { const x = a[j], y = a[j + 1], z = a[j + 2], w = a[j + 3], p = b[k], r = b[k + 1], s = b[k + 2], u = b[k + 3]; o[i] = w * p + x * u + y * s - z * r; o[i + 1] = w * r - x * s + y * u + z * p; o[i + 2] = w * s + x * r - y * p + z * u; o[i + 3] = w * u - x * p - y * r - z * s; };
  const eslen = (o, i, a, j) => { o[i] = -a[j]; o[i + 1] = -a[j + 1]; o[i + 2] = -a[j + 2]; o[i + 3] = a[j + 3]; };
  const dondur = (o, i, a, j, b, k) => { const x = b[k], y = b[k + 1], z = b[k + 2], qx = a[j], qy = a[j + 1], qz = a[j + 2], w = a[j + 3], u = 2 * (qy * z - qz * y), v = 2 * (qz * x - qx * z), t = 2 * (qx * y - qy * x); o[i] = x + w * u + qy * t - qz * v; o[i + 1] = y + w * v + qz * u - qx * t; o[i + 2] = z + w * t + qx * v - qy * u; };
  // eksen (dizi, yer) ve açı (dizi, yer) -> dönüş
  const eks = (o, i, e, j, a, k) => { const t = a[k] * .5, s = sin(t); o[i] = e[j] * s; o[i + 1] = e[j + 1] * s; o[i + 2] = e[j + 2] * s; o[i + 3] = cos(t); };
  // dönüş vektörü -> dönüş
  const vektorden = (o, i, b, k) => { const x = b[k], y = b[k + 1], z = b[k + 2], a = sqrt(x * x + y * y + z * z), s = a < 1e-7 ? .5 : sin(a * .5) / a; o[i] = x * s; o[i + 1] = y * s; o[i + 2] = z * s; o[i + 3] = a < 1e-7 ? 1 : cos(a * .5); };
  // dönüş -> dönüş vektörü; açı en çok lim[l]
  const vektore = (o, i, a, j, lim, l) => { const w = abs(a[j + 3]), v = sqrt(max(1e-14, 1 - w * w)); T1[0] = 2 * atan2(v, w); if (T1[0] > lim[l]) T1[0] = lim[l]; T1[0] /= a[j + 3] < 0 ? -v : v; o[i] = a[j] * T1[0]; o[i + 1] = a[j + 1] * T1[0]; o[i + 2] = a[j + 2] * T1[0]; };
  const T1 = new Float64Array(1);
  const birim = v => { const l = 1 / Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]); return [v[0] * l, v[1] * l, v[2] * l]; }, capraz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], fark = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], boy = v => Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
  const GT = new Float64Array(257); { let s = 90210; for (let i = 0; i < 256; i++) { s = Math.imul(s ^ s >>> 15, 1 | s) + 0x6D2B79F5 | 0; GT[i] = ((s ^ s >>> 14) >>> 0) / 2147483648 - 1; } GT[256] = GT[0]; } // düzgün gürültünün tohum tablosu
  const EKS = new Float64Array([1, 0, 0, 0, 1, 0, 0, 0, 1]), eX = 0, eY = 3, eZ = 6, BOS = {};

  // vuruş tablosu: anahtarlardan dönemli kübik eğri, kanal başına 128 örnek
  const NF = 128;
  function vurusTablosu(faz, satir, gecik) {
    const T = new Float64Array(NK * (NF + 1)), m = faz.length;
    for (let k = 0; k < NK; k++) for (let e = 0; e <= NF; e++) {
      let x = (e % NF) / NF - gecik[k]; x -= Math.floor(x); let i = m - 1; while (i > 0 && faz[i] > x) i--;
      const F = j => faz[((j % m) + m) % m] + Math.floor(j / m), S = j => satir[k][((j % m) + m) % m], h = F(i + 1) - F(i), h0 = F(i) - F(i - 1), h2 = F(i + 2) - F(i + 1), u = (x - F(i)) / h, e1 = (S(i + 1) - S(i)) / h;
      const a = (e1 * h0 + (S(i) - S(i - 1)) / h0 * h) / (h + h0), b = ((S(i + 2) - S(i + 1)) / h2 * h + e1 * h2) / (h + h2), u2 = u * u, u3 = u2 * u;
      T[k * (NF + 1) + e] = (2 * u3 - 3 * u2 + 1) * S(i) + (u3 - 2 * u2 + u) * h * a + (3 * u2 - 2 * u3) * S(i + 1) + (u3 - u2) * h * b;
    }
    return T;
  }

  /* ==================== ÖRNEK ==================== */
  let sayac = 0;
  function olustur(isk, tohum) {
    const A = AYAR, F64 = a => Float64Array.from(a), n = isk.kemik.length, eb = new Int16Array(n), J = new Float64Array(n * 3), L = new Float64Array(n * 3), no = {};
    isk.kemik.forEach((k, i) => { eb[i] = k.ana; no[k.ad] = i; for (let j = 0; j < 3; j++) { J[i * 3 + j] = k.p[j]; L[i * 3 + j] = k.p[j] - (k.ana < 0 ? 0 : J[k.ana * 3 + j]); } });
    const B = ad => ad in no ? no[ad] : -1, nok = ad => { const i = no[ad] * 3; return [J[i], J[i + 1], J[i + 2]]; }, uc = isk.uc;
    const q = new Float32Array(n * 4), t = new Float32Array(n * 3), Q = new Float32Array(n * 4), P = new Float32Array(J), govde = new Float32Array(3), yuk = new Float32Array(2), tutma = new Float32Array(3), agizYer = new Float32Array(3), agizYon = new Float32Array(3), T = new Float64Array(96);
    for (let i = 0; i < n; i++) q[i * 4 + 3] = Q[i * 4 + 3] = 1;
    const h = { q, t, govde, P, Q, yuk, tutma, agizYer, agizYon, agiz: .001, gogusIsi: .001, kanatGuc: .001, solunum: .001, faz: .001, olay: null, n, iskelet: isk }, olay = (ad, g) => { if (h.olay) h.olay(ad, g); };

    // ---- yaylar: x'' = w²(hedef - x) - 2zw x'. Kesin çözüm: her adım boyunda kararlı. X yer, V hız, H hedef, TY tür ----
    const YT = Object.keys(A.yay), Y = {}, YW = [], YZ = [], tur = []; YT.forEach((a, i) => { Y[a] = i; YW.push(A.yay[a][0] * TAU); YZ.push(A.yay[a][1]); }); A.boyun.hz.forEach((f, i) => { Y['boy' + i] = YW.length; YW.push(f * TAU); YZ.push(.82); });
    const NT = YW.length, C = new Float64Array(NT * 4), KC = new Float64Array([-1, 0]), yer = (a, m) => { const o = tur.length; for (let i = 0; i < (m || 1); i++) tur.push(Y[a]); return o; }, son = () => tur.length;
    const HIZ = yer('girdi'), YUN = yer('tavir'), YAT = yer('tavir'), DON = yer('girdi'), TIR = yer('girdi'), ITK = yer('girdi'), DAL = yer('agir'), ALE = yer('hizliAc'), NEF = yer('girdi'), UZA = yer('kap'), TUT = yer('girdi'), KON = yer('kon'), SUY = yer('agir'), OLU = yer('agir'),
      TAK = yer('takla'), ART = yer('artik'), IRK = yer('irkil'), VUR = yer('vur'), DIK = yer('dik'), KUK1 = yer('hizliAc'), KUK2 = yer('hizliAc'), YOL = yer('girdi'), EGI = yer('film'), SHL = yer('film'), YRU = yer('girdi'), UZN = yer('filmAgir'), SAR = yer('filmAgir'), CDR = yer('filmAgir'), DUZ = yer('duz'), Y1 = son();
    const VW = yer('agir'), HAM = yer('girdi'), GEN = yer('girdi'), ASI = yer('girdi'), Y2 = son(), KN = son(); for (let s = 0; s < 2; s++) ['omuz', 'omuz', 'omuz', 'dirsek', 'dirsek', 'bilek', 'bilek', 'bilek', 'parmak', 'parmak'].forEach(a => yer(a)); const Y3 = son();
    const KALK = yer('kalk'), GP = yer('yunus'), GR = yer('yatis'), GPD = yer('agir'), KAY = yer('girdi'), ESN = yer('esne'), INIS = yer('esne'), Y4 = son(), PRM = son(); for (let i = 0; i < 24; i++) yer('yuk' + (i % 3 + 1)); const Y5 = son();
    const BYAW = yer('bas'), BPIT = yer('bas'), RYAW = yer('basHizli'), RPIT = yer('basHizli'), BROL = yer('bas'), GYAW = yer('goz'), GPIT = yer('goz'), BYL = son(); for (let i = 0; i < 6; i++) yer('boy' + i, 3); const Y6 = son(), BAC = son(); for (let i = 0; i < 4; i++) ['but', 'but', 'diz', 'ayak', 'tirnak', 'tirnak'].forEach(a => yer(a)); const Y7 = son();
    const AGZ = yer('cene'), KPK = yer('kapak'), ISI = yer('isi'), YRL = yer('esne'), YSL = yer('yavas'), SLK = yer('hizliAc'), GER = yer('agir'), NY = son(), X = new Float64Array(NY), V = new Float64Array(NY), H = new Float64Array(NY), TY = Uint8Array.from(tur);
    function yaylar(a, b) { for (let i = a; i < b; i++) { const c = TY[i] * 4, g = H[i], d = X[i] - g, v = V[i]; X[i] = g + C[c] * d + C[c + 1] * v; V[i] = C[c + 2] * d + C[c + 3] * v; } }

    // ---- durum, girdi ve ara adımın ortak değerleri (sıra numaraları) ----
    let s0 = 0; const S = new Float64Array(80), sy1 = () => s0++;
    const sDT = sy1(), sZAMAN = sy1(), sGT = sy1(), sFAZ = sy1(), sDUR = sy1(), sKALAN = sy1(), sSURE = sy1(), sTEMPO = sy1(), sGEN = sy1(), sASIM = sy1(), sGUC = sy1(), sFO = sy1(), sKOLO = sy1(), sKOL = sy1(), sTAKA = sy1(), sTAKH = sy1(), sBAKT = sy1(), sBAKY = sy1(), sBAKP = sy1(), sKIRP = sy1(), sKIRPT = sy1(), sTOP = sy1(), sTOPT = sy1(), sKAYT = sy1(), sKAYH = sy1(),
      sNEFES = sy1(), sIVME = sy1(), sACIK = sy1(), sISTEK = sy1(), sKONO = sy1(), sTUTO = sy1(), sSARS = sy1(), sOLUO = sy1(), sKUYF = sy1(), sKAFAR = sy1(), sKAFAO = sy1(), sKAFAV = sy1(), sBIS = sy1(), sHAMLE = sy1(), sHAMB = sy1(), sOYUN = sy1(), sYAN = sy1(), sKAPT = sy1(), sYUNO = sy1(), sYATO = sy1();
    const dKON = sy1(), dHAVA = sy1(), dOLU = sy1(), dTAK = sy1(), dDL = sy1(), dHS = sy1(), dTA = sy1(), dSG = sy1(), dYG = sy1(), dAKIM = sy1(), dVX = sy1(), dVY = sy1(), dCY = sy1(), dSY = sy1(), dCR = sy1(), dSR = sy1(), dYATT = sy1(), dVR = sy1(), dVL = sy1(), dTI = sy1(), OM = s0; s0 += 3; const sADIM = sy1(); // OM: gövdenin dönme hızı; sADIM: yürüyüşün fazı
    const G = new Float64Array(32), gEGI = 20, gSHL = 21, gYRU = 22, gUZN = 23, gSAR = 24, gCDR = 25, gDUZ = 26, gHIZ = 0, gYUN = 1, gYAT = 2, gDON = 3, gTIR = 4, gITK = 5, gFRE = 6, gDAL = 7, gALE = 8, gNEF = 9, gKUK = 10, gBX = 11, gBY = 12, gBZ = 13, gUZA = 14, gTUT = 15, gKON = 16, gTAK = 17, gOLU = 18, gSU = 19;
    const AY = new Float64Array([1, 1, 0, 1, 1]), aTEMPO = 0, aGENLIK = 1, aYAVRU = 2, aYAYT = 3, aVURT = 4; let ilk = true; // küçük ejderha ayarları
    const RS = new Int32Array(1), rast = () => { let s = RS[0] = RS[0] + 0x6D2B79F5 | 0; s = Math.imul(s ^ s >>> 15, 1 | s); s = s + Math.imul(s ^ s >>> 7, 61 | s) ^ s; return ((s ^ s >>> 14) >>> 0) / 4294967296; }, aralik = (a, b) => a + (b - a) * rast(), tohum0 = (tohum === undefined ? 7 + 13 * sayac++ : tohum) | 0; // tohum verilmezse her ejderha kendi ritminde uçar

    // ---- gürültü kanalları: GN[k] = düzgün gürültü(zaman · hız + kayma) ----
    const nf = [], np = [], gk = (f, p) => { nf.push(f); np.push(p + (tohum0 * 37.77) % 200 * f); return nf.length - 1; };
    const nKAN = nf.length; for (let s = 0; s < 2; s++) A.gurultu.kanat.forEach((a, k) => gk(a[1], 61.3 * s * a[1] + k * 17.3)); const nTIT = nf.length; for (let s = 0; s < 2; s++) A.gurultu.tit.forEach((a, k) => gk(a[1], 61.3 * s * a[1] + k * 11.9)); const nOLK = nf.length; for (let s = 0; s < 2; s++) A.gurultu.olum.forEach((a, k) => gk(a[1], 61.3 * s * a[1] + k * 7.7));
    const nPAR = nf.length; for (let i = 0; i < 24; i++) gk(6.7 + (i % 3) * 1.9, i * 13.7 + (i > 11 ? 211 : 0)); const nKUY = nf.length; for (let i = 0; i < 9; i++) gk(.2, 30 + i * .3); const nKUO = nf.length; for (let i = 0; i < 18; i++) gk(i < 9 ? .9 : .8, i * .4 + (i < 9 ? 0 : 20)); const nBAC = nf.length; for (let i = 0; i < 4; i++) [[.29, 0], [.23, 9], [.33, 17], [.41, 27], [.37, 37], [.9, 5], [.8, 14], [7, 3]].forEach(a => gk(a[0], a[1] + i * 23.1 * a[0]));
    const nYAT = gk(.31, 14), nYATO = gk(.43, 80), nYUNO = gk(.5, 60), nKDA = gk(.13, 77), nKUC = gk(.16, 50), nBP = gk(.5, 3), nBR = gk(.37, 21), nBYO = gk(.45, 66), nBRO = gk(.5, 31), nISI = gk(5, 0), NG1 = nf.length;
    const nTIR = nf.length; for (let i = 0; i < 6; i++) gk(11, i * 1.7); const nTB = gk(13, 5); gk(12, 15); gk(10, 25); const nTC = gk(14, 35), nDIL = gk(3, 0); gk(4, 9); const NG2 = nf.length, NFR = F64(nf), NPH = F64(np), GN = new Float64Array(NG2);
    function gurultu(a, b, z) { const g = S[z]; for (let k = a; k < b; k++) { const x = g * NFR[k] + NPH[k], f = floor(x), u = x - f, i = f & 255; GN[k] = GT[i] + (GT[i + 1] - GT[i]) * u * u * u * (u * (u * 6 - 15) + 10); } }

    // ---- tablolar ----
    const VS = vurusTablosu(A.faz, A.seyir, A.gecik), VG = vurusTablosu(A.faz, A.guc, A.gecik), VA = vurusTablosu(A.faz, A.asili, A.gecik), tablo = (K, m) => { const o = {}; for (const a in K) if (K[a].length === m && typeof K[a][0] === 'number') o[a] = F64(K[a]); return o; };
    const poz = tablo(A.poz, NK), ek = tablo(A.ek, NK), FL = A.film, flm = { egil: F64(FL.egilBoyun), yat: F64(FL.yatBoyun), sar: F64(FL.boyunSar), kuy: F64(FL.kuyrukSar), cadir: F64(FL.cadir), ayE: F64(FL.egilAyak), ayY: F64(FL.yatAyak), ayX: F64(FL.yatYan) }, gG = { kanat: F64(A.gurultu.kanat.map(a => a[0])), tit: F64(A.gurultu.tit.map(a => a[0])), olum: F64(A.gurultu.olum.map(a => a[0])) }, boyD = tablo(A.boyun, 6), kuyD = tablo(A.kuyruk, 9), bacD = [tablo(A.on, 6), tablo(A.ar, 6)], PK = F64(A.parmak.kapan), PA = F64(A.parmak.ac), PY = F64([].concat(...A.parmak.yuk));
    const WK = new Float64Array(NK), WA = F64([.42, .28, .42, .16, .16, .08, .08, .08, .04, .04]); // tünekte kapanış sırası: önce yelpaze ve bilek, sonra dirsek, en son omuz gövdeye iner

    // ---- eklem programı: her kemiğin dönüşü sabit eksenler etrafında ardışık açılardır; açı ACI[] içine yazılır ----
    const ox = [], pk = [], eklem = (kemik, sol, ...e) => { const o = ox.length / 3; e.forEach(v => ox.push(v[0], v[1], v[2])); if (kemik >= 0) pk.push(kemik, o, e.length, sol); return o; }, ex = [1, 0, 0], ey = [0, 1, 0], ez = [0, 0, 1], eksi = v => [-v[0], -v[1], -v[2]], pson = () => pk.length / 4;
    const kKOK = B('kok'), kKAFA = B('kafa'), kBOY = [1, 2, 3, 4, 5, 6].map(i => B('boyun' + i)), kKALC = B('kalca');
    const aG1 = eklem(B('gogus1'), 0, ey, ex), aG2 = eklem(B('gogus2'), 0, ey, ex), aBEL = eklem(B('bel'), 0, ey, ex), aKLC = eklem(kKALC, 0, ey, ex), aKUY = ox.length / 3; for (let i = 1; i <= 9; i++) eklem(B('kuyruk' + i), 0, ey, ex, ez); const E1 = pson();
    const aCEN = eklem(B('cene'), 0, ex), aDIL = eklem(B('dil1'), 0, ex); eklem(B('dil2'), 0, ex); const aGOZ = eklem(B('goz_r'), 0, ey, ex); eklem(B('goz_l'), 0, ey, ex); const kapE = birim([-.64, 0, -.77]), aKPK = eklem(B('kapak_r'), 0, kapE); eklem(B('kapak_l'), 1, kapE);
    // kanat eksenleri (sağ kanat, dinlenme): kol boyunca, dirsek ve bilek düzleminin dikmesi, yukarı bükülme eksenleri
    const O = nok('kol_r'), E = nok('onkol_r'), W = nok('bilek_r'), uA = birim(fark(E, O)), uB = birim(fark(W, E)), nA = birim(capraz(uA, uB)), nH = birim(capraz(fark(nok('p4b_r'), nok('p4a_r')), fark(nok('p1b_r'), nok('p1a_r')))), eB = birim(capraz(uB, nA)), eW = birim(capraz([Math.cos(-22 * DR), 0, -Math.sin(-22 * DR)], nH)), aKAN = [0, 0], kKOL = [B('kol_r'), B('kol_l')];
    const PE = [1, 2, 3, 4].map(p => { const N = ['a', 'b', 'c'].map(c => nok('p' + p + c + '_r')); N.push(uc['p' + p + '_r']); return [0, 1, 2].map(j => birim(capraz(fark(N[j + 1], N[j]), nH))); });
    for (let s = 0; s < 2; s++) { const k = s ? '_l' : '_r'; aKAN[s] = eklem(kKOL[s], s, ez, ey, uA); eklem(B('onkol' + k), s, nA, eB); eklem(B('bilek' + k), s, eksi(nH), eW, uB); for (let p = 0; p < 4; p++) { eklem(B('p' + (p + 1) + 'a' + k), s, eksi(nH), PE[p][0]); eklem(B('p' + (p + 1) + 'b' + k), s, PE[p][1]); eklem(B('p' + (p + 1) + 'c' + k), s, PE[p][2]); } eklem(B('basparmak' + k), s, ez); }
    // bacaklar: 0 ön sağ, 1 ön sol, 2 arka sağ, 3 arka sol. LB kemikler (üst, alt, ayak, 4 parmak), LG ters kinematik ölçüleri (boylar, dinlenme açısı, eklem ekseni)
    const LB = new Int16Array(28), LG = new Float64Array(24), aBAC = new Int16Array(4);
    ['on', 'ar'].forEach((a, i) => ['r', 'l'].forEach((s, j) => {
      const k = i * 2 + j, o = k * 7, ad = m => a + m + '_' + s; for (let m = 0; m < 3; m++) LB[o + m] = B(ad(m + 1)); for (let m = 0; m < 4; m++) LB[o + 3 + m] = B(a + 'p' + (m + 1) + '_' + s);
      aBAC[k] = eklem(LB[o], j, ez, ex); eklem(LB[o + 1], j, ex); eklem(LB[o + 2], j, ex); for (let m = 0; m < 4; m++) eklem(LB[o + 3 + m], j, ey, ex);
      const u = fark(nok(ad(2)), nok(ad(1))), v = fark(nok(ad(3)), nok(ad(2))), l1 = boy(u), l2 = boy(v); LG.set([l1, l2, Math.acos((u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / (l1 * l2)), ...birim(capraz(u, v))], k * 6);
    }));
    const E2 = pson(), OX = F64(ox), PKB = Int16Array.from(pk), ACI = new Float64Array(ox.length / 3), bac0 = Math.min(...LB);
    function kur(a, b) { // eklem programını çalıştır
      for (let e = a; e < b; e++) {
        const p = e * 4, o = PKB[p + 1], m = o + PKB[p + 2], k = PKB[p] * 4, y = PKB[p + 3] ? -1 : 1; let x = 0, r = 0, z = 0, w = 1;
        for (let i = o; i < m; i++) { const u = ACI[i] * .5, s = sin(u), c = cos(u), ax = OX[i * 3] * s, ay = OX[i * 3 + 1] * s, az = OX[i * 3 + 2] * s, x1 = w * ax + x * c + r * az - z * ay, r1 = w * ay - x * az + r * c + z * ax, z1 = w * az + x * ay - r * ax + z * c; w = w * c - x * ax - r * ay - z * az; x = x1; r = r1; z = z1; }
        q[k] = x; q[k + 1] = r * y; q[k + 2] = z * y; q[k + 3] = w;
      }
    }
    function fk(a, b) { // ileri kinematik
      for (let i = a; i < b; i++) {
        const p = eb[i], e = i * 4, c = i * 3, lx = L[c] + t[c], ly = L[c + 1] + t[c + 1], lz = L[c + 2] + t[c + 2], x = q[e], y = q[e + 1], z = q[e + 2], w = q[e + 3]; if (p < 0) { Q[e] = x; Q[e + 1] = y; Q[e + 2] = z; Q[e + 3] = w; P[c] = lx; P[c + 1] = ly; P[c + 2] = lz; continue; }
        const f = p * 4, g = p * 3, qx = Q[f], qy = Q[f + 1], qz = Q[f + 2], qw = Q[f + 3], u = 2 * (qy * lz - qz * ly), v = 2 * (qz * lx - qx * lz), s = 2 * (qx * ly - qy * lx);
        Q[e] = qw * x + qx * w + qy * z - qz * y; Q[e + 1] = qw * y - qx * z + qy * w + qz * x; Q[e + 2] = qw * z + qx * y - qy * x + qz * w; Q[e + 3] = qw * w - qx * x - qy * y - qz * z;
        P[c] = P[g] + lx + qw * u + qy * s - qz * v; P[c + 1] = P[g + 1] + ly + qw * v + qz * u - qx * s; P[c + 2] = P[g + 2] + lz + qw * s + qx * v - qy * u;
      }
    }
    // kuyruk zinciri: gövdeye göre açı (x aşağı, y sağa, z burulma), hız, kas eğrisi. Boyun ve baş ölçüleri
    const NZ = 9, ZA = new Float64Array(NZ * 3), ZV = new Float64Array(NZ * 3), ZR = new Float64Array(NZ * 2 + 2), ZK = new Float64Array(NZ + 1), ZC = new Float64Array(NZ + 1); for (let i = 0; i < NZ; i++) { const f = kar(A.kuyruk.hz[0], A.kuyruk.hz[1], i / (NZ - 1)) * TAU; ZK[i] = f * f; ZC[i] = 2 * A.kuyruk.sonum * f; }
    const kK1 = B('kuyruk1') * 3, KB = new Float64Array(NZ), KR = new Float64Array(NZ), KE = new Float64Array(NZ); { const kes = isk.kesit, yr = z => { let i = 0; while (i < kes.length - 2 && z > kes[i + 1][0]) i++; const a = kes[i], b = kes[i + 1], t = kis((z - a[0]) / (b[0] - a[0]), 0, 1); return kar(a[4], b[4], t); }; for (let i = 0; i < NZ; i++) { const a = nok('kuyruk' + (i + 1)), b = i < NZ - 1 ? nok('kuyruk' + (i + 2)) : uc.kuyruk; KB[i] = boy(fark(b, a)); KE[i] = Math.atan2(a[1] - b[1], b[2] - a[2]); KR[i] = (kes ? yr(b[2]) : .1) * .9 + .02; } } // kuyruk halkalarının boyu, dinlenmedeki eğimi, alt yarıçapı
    const jz = i => J[i * 3 + 2], KOLF = (jz(kBOY[0]) + jz(kBOY[1]) - jz(kBOY[4]) - jz(kBOY[5])) / 2, HQ = new Float64Array([0, 0, 0, 1]), LIM = new Float64Array([2.05, 1.08]), LKAFA = L.subarray(kKAFA * 3, kKAFA * 3 + 3), AGIZ = new Float64Array([0, -.24, -1.55, 0, 0, -1]), BAY = new Int16Array(kBOY);

    function katsayi() { // yay katsayıları adım boyuna göre (adım değişmedikçe yeniden hesaplanmaz)
      const dt = S[sDT]; if (dt === KC[0] && AY[aYAYT] === KC[1]) return; KC[0] = dt; KC[1] = AY[aYAYT]; for (let i = 0; i < NT; i++) {
        const w = YW[i] * AY[aYAYT], z = YZ[i], c = i * 4;
        if (z >= .999) { const e = exp(-w * dt); C[c] = e * (1 + w * dt); C[c + 1] = e * dt; C[c + 2] = -e * w * w * dt; C[c + 3] = e * (1 - w * dt); }
        else { const d = w * sqrt(1 - z * z), e = exp(-z * w * dt), k = cos(d * dt), s = sin(d * dt) / d; C[c] = e * (k + z * w * s); C[c + 1] = e * s; C[c + 2] = -e * w * w * s; C[c + 3] = e * (k - z * w * s); }
      }
    }

    // ==================== GİRDİ ====================
    function oku(d) {
      G[gHIZ] = al(d.hiz, 0, 140, 26); G[gDON] = al(d.donus, -4, 4, 0); G[gTIR] = al(d.tirman, -90, 90, 0); G[gITK] = al(d.itki, 0, 1, 0); G[gFRE] = al(d.fren, 0, 1, 0); G[gDAL] = al(d.dalis, 0, 1, 0); G[gALE] = al(d.alev, 0, 1, 0); G[gNEF] = al(d.nefes, 0, 1, 0);
      G[gUZA] = al(d.uzan, 0, 1, 0); G[gTUT] = al(d.tut, 0, 1, 0); G[gKON] = al(d.kon, 0, 1, 0); G[gTAK] = al(d.takla, -1, 1, 0); G[gOLU] = al(d.olum, 0, 1, 0); G[gSU] = al(d.su, 0, 1, 0); G[gKUK] = al(d.kukre, 0, 1, 0);
      G[gEGI] = al(d.egil, 0, 1, 0); G[gSHL] = al(d.sahlan, 0, 1, 0); G[gYRU] = al(d.yuru, -5, 5, 0); G[gUZN] = al(d.yat, 0, 1, 0); G[gSAR] = al(d.sar, -1, 1, 0); G[gCDR] = al(d.cadir, -1, 1, 0); G[gDUZ] = al(d.duz, 0, 1, 0);
      oku2(d); olaylar(d);
    }
    function oku2(d) { // yunus ve yatış: tur atlaması açılır, biriken tur geri alınır; bakış birim yapılır
      const y = sar(al(d.yunus, -50, 50, 0)), r = sar(al(d.yatis, -50, 50, 0)); G[gYUN] += sar(y - S[sYUNO]); G[gYAT] += sar(r - S[sYATO]); S[sYUNO] = y; S[sYATO] = r;
      for (let i = 0; i < 2; i++) { const g = i ? gYAT : gYUN, x = i ? YAT : YUN, a = G[g] > TAU ? -TAU : G[g] < -TAU ? TAU : 0; G[g] += a; X[x] += a; }
      const b = d.bak; let x = 0, v = 0, z = -1; if (b) { x = al(b.x, -1e3, 1e3, 0); v = al(b.y, -1e3, 1e3, 0); z = al(b.z, -1e3, 1e3, -1); } const l = sqrt(x * x + v * v + z * z), k = l > 1e-4 ? 1 / l : 0; G[gBX] = x * k; G[gBY] = v * k; G[gBZ] = k ? z * k : -1;
    }
    function olaylar(d) {
      const s = d.sars, dt = S[sDT]; let x = 0, y = 0, z = 0; if (s) { x = al(s.x, -3, 3, 0); y = al(s.y, -3, 3, 0); z = al(s.z, -3, 3, 0); } const b = sqrt(x * x + y * y + z * z), k = b > S[sSARS] + .02 ? (b - S[sSARS]) / b : 0; S[sSARS] = b; T[90] = x * k; T[91] = y * k; T[92] = z * k; T[93] = b * k; if (k > 0 && !ilk) darbe(); // yalnız yükselen kenar
      if (d.at && !ilk) { V[VUR] += 23; V[AGZ] += 13; X[ISI] = max(X[ISI], .9); V[GP] -= 5; S[sACIK] = .3; }
      // takla: ilerleme -> dönüş açısı (uçlarda yavaş, ortada hızlı); ani kesilirse kalan açı yayla söner
      const p = abs(G[gTAK]), a = (G[gTAK] < 0 ? -1 : 1) * (TAU * p - .86 * sin(TAU * p)), f = sar(a - S[sTAKA]), en = 45 * dt + .05, g = kis(f, -en, en); X[ART] += g - f; S[sTAKH] = dt > 0 ? g / dt : 0; S[sTAKA] = a;
      if (!ilk) { if (G[gTUT] > .5 && S[sTUTO] <= .5) olay('pence', 1); if (G[gKON] > .92 && S[sKONO] <= .92) { V[INIS] -= 1.5; V[GP] -= 16; S[sTOP] = aralik(1.6, 3); } if (G[gOLU] > .03 && S[sOLUO] <= .03) { V[IRK] += 9; V[GP] += 30; } }
      S[sTUTO] = G[gTUT]; S[sKONO] = G[gKON]; S[sOLUO] = G[gOLU];
    }
    function darbe() { // T[90..92] yön, T[93] büyüklük: gövde savrulur, boyun ve kuyruk geride kalır, kanatlar ve bacaklar toplanır
      const x = T[90], y = T[91], z = T[92], b = T[93]; V[GR] += 85 * x; V[GP] += 34 * z + 16 * y; V[KALK] += 1.6 * y; V[IRK] += 13 * b; V[BYAW] += 2.2 * x; V[BPIT] -= 1.5 * y - 1.2 * z; V[BROL] -= 1.6 * x;
      for (let i = 0; i < 6; i++) { V[BYL + i * 3 + 1] += x * (1.6 - i * .12); V[BYL + i * 3] -= z * 1.1 + y * .7; } for (let i = 0; i < NZ; i++) { ZV[i * 3 + 1] -= x * (.8 + i * .28); ZV[i * 3] += y * (.7 + i * .2); } for (let i = 0; i < 4; i++) { V[BAC + i * 6] += 40 * b - z * 90; V[BAC + i * 6 + 1] += (i & 1 ? 80 : -80) * x; }
    }

    // ==================== ARA ADIM (en çok 1/120 sn) ====================
    function alt() {
      const dt = S[sDT], g = dt * AY[aYAYT]; S[sZAMAN] += dt; S[sGT] += g; gurultu(0, NG1, sGT);
      girdiler(); ritim(); yaylar(Y1, Y2); algi(); kanatlar(); yaylar(KN, Y3); govdeAdim(); yaylar(KALK, Y4); parmaklar(); yaylar(PRM, Y5); kuyruk(); bas(); yaylar(BYAW, Y6); bacaklar(); yaylar(BAC, Y7); yuz(); beyin(); yaylar(AGZ, NY);
    }
    function girdiler() {
      const kr = G[gKUK], tp = abs(G[gTAK]);
      H[HIZ] = G[gHIZ]; H[YUN] = G[gYUN]; H[YAT] = G[gYAT]; H[DON] = G[gDON]; H[TIR] = G[gTIR]; H[ITK] = G[gITK]; H[DAL] = G[gDAL]; H[ALE] = G[gALE]; H[NEF] = G[gNEF]; H[UZA] = G[gUZA]; H[TUT] = G[gTUT]; H[KON] = G[gKON]; H[SUY] = G[gSU]; H[OLU] = G[gOLU];
      TY[NEF] = G[gNEF] < X[NEF] ? Y.hizliAc : Y.nefesAl; TY[KON] = G[gKON] < X[KON] ? Y.kalkis : Y.kon; // nefes çabuk boşalır, kalkış inişten çabuktur
      H[TAK] = yum(0, .12, tp) * (1 - yum(.72, .95, tp)); H[DIK] = max(G[gFRE], yum(15, 5, G[gHIZ])) * (G[gKON] > .5 ? 0 : 1) * (1 - G[gDAL]); H[KUK1] = yum(.01, .16, kr) * (1 - yum(.2, .3, kr)); H[KUK2] = yum(.2, .32, kr) * (1 - yum(.8, .98, kr)); H[YOL] = asin(kis(G[gTIR] / max(G[gHIZ], 5), -1, 1));
      const yk = yum(.3, .9, X[KON]); H[EGI] = G[gEGI] * yk; H[SHL] = G[gSHL] * yk; H[YRU] = G[gYRU] * yk; H[UZN] = G[gUZN] * yk; H[SAR] = G[gSAR] * yk; H[CDR] = G[gCDR] * yk; H[DUZ] = G[gDUZ] * yk; S[sADIM] += X[YRU] / FL.adim * S[sDT]; S[sADIM] -= floor(S[sADIM]); // film duruşları
      yaylar(HIZ, Y1);
    }

    // çırpış beyni: ne zaman vurur, ne zaman süzülür
    function ritim() {
      const R = A.ritim, dt = S[sDT], hz = X[HIZ], fr = X[DIK], yv = AY[aYAVRU], kalkar = G[gKON] < .75 && X[KON] > .06, ser = (1 - X[DAL]) * (1 - kis(kalkar ? (X[KON] - .3) * 2.2 : X[KON] * 2.2, 0, 1)) * (1 - kis(X[OLU] * 3, 0, 1)) * (1 - X[TAK]) * (1 - .8 * X[UZA]) * (1 - .85 * X[KUK2]);
      let is = X[ITK] * .8 + kis(X[TIR] / 14, 0, 1) * .42 + yum(23, 5, hz) * .7 + X[TUT] * .16 + yv * .3;
      is *= (1 - .7 * yum(.35, .85, abs(sin(X[YAT]))) * (1 - yum(.6, .9, X[ITK]))) * (1 - .55 * yum(34, 56, hz) * (1 - yum(.6, .9, X[ITK]))); is = max(is, fr) * ser; // dik dönüşte ve hızda kanat açık süzülür
      if (is > .56 && S[sISTEK] <= .56) S[sSURE] = 0; S[sISTEK] = is;
      if (G[gITK] - X[ITK] > .3 && S[sHAMB] <= 0 && ser > .5) { S[sHAMLE] = 2; S[sHAMB] = 3.5; } S[sHAMB] -= dt; H[HAM] = S[sHAMLE] > 0 ? 1 : 0; // hamle: itki birden artınca iki vuruş daha hızlı ve derin
      const g = yum(.18, .95, is), ta = yum(.25, .9, fr), f = kar(kar(R.suzHz, R.isHz, g), R.asiliHz, ta) * S[sTEMPO] * AY[aVURT] * (1 + .16 * X[HAM]), a = kar(kar(R.suzG, R.isG, g), R.asiliG, ta) * AY[aGENLIK] * (1 + .12 * X[HAM]);
      if (S[sDUR] < .5) { // süzülme: faz üst duraksamaya kadar akar ve bekler
        if (S[sFAZ] < R.son) S[sFAZ] = min(R.son, S[sFAZ] + f * dt); S[sSURE] -= dt * (.35 + is * 1.6);
        if (ser > .5 && ((S[sSURE] <= 0 && is > .04) || S[sSURE] < -4)) { S[sDUR] = 1; S[sBIS] = is; if (X[VW] < .12) S[sFAZ] = kalkar ? .8 : R.basla; S[sKALAN] = is > .12 ? 2 + floor(is * 6 + aralik(0, 2.2)) : 1; if (is <= .12) S[sGEN] = .62; }
      } else {
        const o = S[sFAZ]; let y = o + f * dt;
        if (o < R.dip && y >= R.dip) { S[sKALAN] -= 1; if (S[sHAMLE] > 0) S[sHAMLE] -= .5; if (((is < .48 || hz > 44 && fr < .3) && S[sKALAN] <= 0) || is < min(.48, S[sBIS] * .55) || ser < .5) { S[sDUR] = 0; S[sSURE] = aralik(1.5, 3.2); } }
        if (ser < .3) S[sDUR] = 0;
        if (y >= 1) { y -= 1; if (S[sHAMLE] > 0) S[sHAMLE] -= .5; S[sTEMPO] = 1 + aralik(-.045, .045); S[sGEN] = 1 + aralik(-.07, .06); S[sASIM] = aralik(-.07, .07); olay('cirp', kis(a * S[sGEN] * (.55 + .45 * g), 0, 1)); } S[sFAZ] = y;
      }
      H[VW] = S[sDUR]; H[GEN] = S[sGEN]; H[ASI] = S[sASIM]; S[sGUC] = a * X[GEN]; S[dSG] = g; S[dTA] = ta;
    }

    function algi() { // gövdenin dünyaya göre duruşu, dönme hızı (gövde ekseninde), taşıdığı yük, akım yönü
      const kon = kis(X[KON], 0, 1), hava = 1 - kon, hiz = X[HIZ], don = X[DON], tp = abs(G[gTAK]), yun = X[YUN] + (X[GP] + X[GPD]) * DR, yat = X[YAT] + X[GR] * DR + X[ART] + S[sTAKA], cy = cos(yun), sy = sin(yun), cr = cos(yat), sr = sin(yat), pr = V[YUN] + (V[GP] + V[GPD]) * DR, rr = V[YAT] + V[GR] * DR + V[ART] + S[sTAKH], r = sin(X[YOL] - yun);
      S[dKON] = kon; S[dHAVA] = hava; S[dOLU] = kis(X[OLU], 0, 1); S[dTAK] = kis(X[TAK], 0, 1); S[dDL] = X[DAL] * (1 - S[dTA]); S[dHS] = yum(26, 58, hiz); S[dYATT] = yat; S[dCY] = cy; S[dSY] = sy; S[dCR] = cr; S[dSR] = sr;
      S[OM] = pr * cr + don * cy * sr; S[OM + 1] = pr * sr - don * cy * cr; S[OM + 2] = don * sy - rr; S[dVY] = r * cr; S[dVX] = -r * sr; S[dAKIM] = min(hiz * hiz / 676, 2.6) * hava;
      S[dYG] = kis(cy * cr + hiz * (V[YUN] * cr + don * cy * sr) / 9.81, -1.5, 5) * hava + kon; // 1 = düz uçuş
      S[dTI] = (G[gTAK] < 0 ? -1 : 1) * (yum(0, .05, tp) * (1 - yum(.1, .22, tp)) - .8 * yum(.76, .86, tp) * (1 - yum(.9, 1, tp))); // taklayı ters kanat başlatır, sonunda açılan kanat durdurur
    }

    function kanatlar() { for (let k = 0; k < NK; k++) WK[k] = yum1(kis((S[dKON] - WA[k]) / .56, 0, 1)) * (1 - S[dOLU] * .4); kanatHedef(0); kanatHedef(1); }
    function kanatHedef(s) {
      const y = s ? -1 : 1, o = KN + s * NK, kon = S[dKON], hava = S[dHAVA], tak = S[dTAK], olu = S[dOLU], w = X[VW], dik = X[DIK], uza = X[UZA], hs = S[dHS], sg = S[dSG], ta = S[dTA], dl = S[dDL], k2 = X[KUK2], ic = y * sin(X[YAT]) * hava * (1 - tak), ro = y * kis(V[YAT], -2.6, 2.6) * hava * (1 - tak), rop = max(ro, 0);
      const sak = hava * (1 - .55 * w) * (1 - tak) * (1 + AY[aYAVRU]), yf = kis(S[dYG] - 1, -1.4, 3) * hava, tit = S[dAKIM] * (.25 + dl) * hava, ru = X[YSL] * y * sak, rup = max(ru, 0), irk = X[IRK], ye = X[YRL] * (1 + y * .18) * kon, ge = X[GER] * (y === S[sYAN] ? 1 : .1) * (1 - k2), xf = S[sFAZ] * NF, fi = min(NF - 1, floor(xf)), fu = xf - fi, g = s * NK;
      const a = w * S[sGUC] * (1 + y * X[ASI]) * (1 - (ic > 0 ? .2 : .14) * ic) * (1 - .28 * X[SUY]), a1 = ic > 0 ? ic : 0, a2 = ic < 0 ? -ic : 0, cdr = kis(y * X[CDR], 0, 1);
      for (let k = 0; k < NK; k++) {
        const j = k * (NF + 1) + fi, z = kar(kar(VS[j], VG[j], sg), VA[j], ta) * (1 - fu) + kar(kar(VS[j + 1], VG[j + 1], sg), VA[j + 1], ta) * fu; // vuruş eğrisi: seyir, güç, asılı karışımı
        let v = kar(poz.suzul[k], poz.hizli[k], hs); v += (poz.fren[k] - v) * dik; v += (poz.uzan[k] - v) * uza; v += (z - v) * a; v += (poz.dalis[k] - v) * dl; v += (poz.kukre[k] - v) * k2 * .9 * hava; v += (poz.takla[k] - v) * tak; v += (kar(poz.kon[k], poz.arma[k], k2 * .86) - v) * WK[k]; v += (poz.esneme[k] - v) * ge; v += (poz.olum[k] - v) * olu; v += (flm.cadir[k] - v) * cdr;
        v += ek.ic[k] * a1 + ek.dis[k] * a2 + ek.yatHiz[k] * ro + ek.yatHizIc[k] * rop + ek.yuk[k] * yf + ek.darbe[k] * irk + ek.silkin[k] * ye + ek.ruzgar[k] * ru + ek.ruzgarIc[k] * rup + gG.kanat[k] * GN[nKAN + g + k] * sak + gG.tit[k] * GN[nTIT + g + k] * tit + gG.olum[k] * GN[nOLK + g + k] * olu;
        H[o + k] = v;
      }
      const ti = y * S[dTI]; H[o + KAL] += 7 * X[SUY] * (1 - a) + ti * (ti > 0 ? 14 : 24) + kon * (1.6 * X[YSL] + y * 1.1); H[o + BUR] += 3 * ye * sin(S[sZAMAN] * 17 + s); H[o + DIR] += olu * y * 9;
    }

    function govdeAdim() { // vuruş kuvveti kanadın gerçek aşağı hızından çıkar; gövde ona göre kabarır, burnunu oynatır, öne atılır
      const dt = S[sDT], hava = S[dHAVA], olu = S[dOLU], kon = S[dKON], GV = A.govde, vn = 165 * AY[aVURT], vr = -V[KN] / vn, vl = -V[KN + NK] / vn, fr = (vr > 0 ? vr : .45 * vr) * (1 - .55 * kis(X[KN + DIR] / 80, 0, 1)) * hava, fl = (vl > 0 ? vl : .45 * vl) * (1 - .55 * kis(X[KN + NK + DIR] / 80, 0, 1)) * hava, F = (fr + fl) * .5, eo = 1 - exp(-dt * 1.1);
      S[sFO] += (F - S[sFO]) * eo; const Fd = (F - S[sFO]) * hava, kol = 1.65 * (sin((X[KN + KAL] + 9) * DR) + sin((X[KN + NK + KAL] + 9) * DR)) + 1.4 * sin((X[KN + BIY] + X[KN + NK + BIY]) * .5 * DR), w0 = YW[Y.kalk] * AY[aYAYT]; S[sKOLO] += (kol - S[sKOLO]) * eo; S[sKOL] = kol - S[sKOLO]; S[dVR] = vr; S[dVL] = vl;
      H[KALK] = GV.kaldir * Fd / (w0 * w0); S[sIVME] = kis(-w0 * w0 * (X[KALK] - H[KALK]) - 2 * YZ[Y.kalk] * w0 * V[KALK], -14, 14); // kabarma ivmesi: kuyruk ve bacaklar buna uyar
      H[GP] = GV.yunus * Fd + olu * 14 * GN[nYUNO]; H[GR] = (fl - fr) * 9 + hava * (1.6 * GN[nYAT] + 5 * X[YSL] * (1 - .6 * X[VW])) * (1 + 1.6 * AY[aYAVRU]) + olu * (30 * sin(S[sGT] * 1.15) + 34 * GN[nYATO]);
      const dik = X[DIK]; H[GPD] = dik * kis(GV.dik - 12 * yum(8, 30, X[HIZ]) - X[YUN] / DR, -10, 65) * (1 - olu) + (6 * X[SUY] + 9 * X[UZA]) * (1 - dik) + (GV.kon * (1 - X[UZN]) + FL.egilYunus * X[EGI] + FL.sahlan * X[SHL] + FL.yatYunus * X[UZN]) * kon * (1 - dik) + (2 * X[ALE] + GV.kukre * X[KUK2] - 5 * X[KUK1]) * hava - olu * hava * kis(62 + X[YUN] / DR, 0, 34); H[KAY] = -GV.ileri * Fd; H[ESN] = Fd; H[INIS] = 0; TY[GPD] = G[gKUK] > 0 ? Y.sahlan : Y.agir;
    }

    function parmaklar() { // hava yükü parmakları yukarı büker, uçlar geriden gelir
      const kon = S[dKON], hava = S[dHAVA], tt = A.parmak.tit * S[dAKIM] * (.35 + S[dDL]);
      for (let s = 0; s < 2; s++) {
        const o = PRM + s * 12, yk = kis((.62 * S[dYG] * min(X[HIZ] / 24, 1.25) + 1.2 * S[s ? dVL : dVR]) * hava * (1 - .55 * kis(X[KN + s * NK + DIR] / 90, 0, 1)) + S[dOLU] * .9, -1.4, 4.2), e = yk / sqrt(1 + .09 * yk * yk); yuk[s] = yk;
        for (let i = 0; i < 12; i++) { const j = i % 3; H[o + i] = PY[i] * e + tt * j * GN[nPAR + s * 12 + i] + kon * (j ? -5 * j : -3); }
      }
    }

    function kuyruk() { // zincir: gövde dönünce halkalar dünyada geride kalır, kas yayı ve hava onları çeker; kamçı gibi dalga geçer
      const K = A.kuyruk, dt = S[sDT], kon = S[dKON], hava = S[dHAVA], olu = S[dOLU], dik = X[DIK], uza = X[UZA], suy = X[SUY], akim = S[dAKIM], ht = max(S[dHS], S[dDL]), don = kis(X[DON], -1.4, 1.4) * hava, sal = (1 - .75 * ht) * hava, a0 = X[ESN] * 3 * DR, ay = S[sIVME], yg = S[dYG], vy = kis(S[dVY], -.8, .8), vx = kis(-S[dVX], -.8, .8);
      S[sKUYF] += dt * kar(.42, .13, kon) * AY[aYAYT]; const kf = S[sKUYF] * TAU, ucSal = kon * (.5 + .5 * GN[nKUC]), dal = sal * (.65 + .5 * GN[nKDA]);
      for (let i = 0; i < NZ; i++) { // kas eğrisi (eklem başına)
        const f = i / (NZ - 1); let r = kar(kuyD.seyir[i], kuyD.hizli[i], ht); r += (kuyD.fren[i] - r) * dik; r += (kuyD.uzan[i] - r) * uza + kuyD.su[i] * suy; r += (kuyD.kon[i] - r) * kon; r -= r * X[UZN] * (1 - FL.yatKuyruk); r -= r * olu;
        ZR[i * 2] = (r + sal * 1.5 * sin(kf - i * .75) + kon * 1.6 * sin(kf * .7 - i * .5 + 1)) * DR; ZR[i * 2 + 1] = (don * 5.2 * (1 - .5 * f) + dal * (1.5 + 2.3 * f) * sin(kf * .61 - i * .62 + 2) + kon * (1.2 + 5.4 * f) * sin(kf - i * .5) + ucSal * f * f * 13 * sin(kf * 2.6 - i * .7) + 2.2 * GN[nKUY + i] * (.4 + f) + X[SAR] * flm.kuy[i]) * DR;
      }
      for (let i = 0; i < NZ; i++) {
        const o = i * 3, f = .4 + i / (NZ - 1), u = i ? o - 3 : -1, k = ZK[i], c = ZC[i], sn = i === NZ - 1, k2 = sn ? 0 : ZK[i + 1] * K.geri, c2 = sn ? 0 : ZC[i + 1] * K.geri, hw = K.hava * akim * f, sw = K.surt * (.4 + akim) * f, m = sn ? o : o + 3;
        const px = u < 0 ? a0 : ZA[u], py = u < 0 ? 0 : ZA[u + 1], pz = u < 0 ? 0 : ZA[u + 2], qx = u < 0 ? S[OM] : ZV[u], qy = u < 0 ? S[OM + 1] : ZV[u + 1], qz = u < 0 ? S[OM + 2] : ZV[u + 2];
        const ex = ZA[o] - px - ZR[i * 2], ax = -k * (ex < 0 ? K.yukari : 1) * ex - c * (ZV[o] - qx) + hw * (vy - ZA[o]) - sw * ZV[o] + (K.yercek * (yg - 1) + K.savrul * ay) * (f + .1) + k2 * (ZA[m] - ZA[o] - ZR[i * 2 + 2]) + c2 * (ZV[m] - ZV[o]) + olu * 9 * GN[nKUO + i];
        const by = -k * (ZA[o + 1] - py - ZR[i * 2 + 1]) - c * (ZV[o + 1] - qy) + hw * (vx - ZA[o + 1]) - sw * ZV[o + 1] + k2 * (ZA[m + 1] - ZA[o + 1] - ZR[i * 2 + 3]) + c2 * (ZV[m + 1] - ZV[o + 1]) + olu * 9 * GN[nKUO + 9 + i];
        const az = -k * 1.6 * (ZA[o + 2] - pz) - c * 1.5 * (ZV[o + 2] - qz) - sw * ZV[o + 2] + k2 * 1.6 * (ZA[m + 2] - ZA[o + 2]) + c2 * 1.5 * (ZV[m + 2] - ZV[o + 2]);
        ZV[o] = kis(ZV[o] + ax * dt, -14, 14); ZV[o + 1] = kis(ZV[o + 1] + by * dt, -14, 14); ZV[o + 2] = kis(ZV[o + 2] + az * dt, -16, 16);
      }
      const dz = S[OM + 2] * dt, cz = cos(dz), sz = sin(dz), en = .46, duz = X[DUZ] * kon, gp = X[YUN] + govde[1], bp = gp + ACI[aBEL + 1] + ACI[aKLC + 1]; let hy = 3.1 + (P[kK1 + 1] + govde[0]) * cos(gp) - P[kK1 + 2] * sin(gp); // duz: halkanın ucu yere değince daha aşağı inmez
      for (let i = 0; i < NZ; i++) { // gövde yatınca sapma da döner; eklem sınırı 26°
        const o = i * 3, x = ZA[o] + (ZV[o] - S[OM]) * dt, y = ZA[o + 1] + (ZV[o + 1] - S[OM + 1]) * dt, px = i ? ZA[o - 3] : a0, py = i ? ZA[o - 2] : 0, pz = i ? ZA[o - 1] : 0;
        ZA[o] = px + kis(x * cz + y * sz - px, -en, en); ZA[o + 1] = py + kis(y * cz - x * sz - py, -en, en); ZA[o + 2] = pz + kis(ZA[o + 2] + (ZV[o + 2] - S[OM + 2]) * dt - pz, -.34, .34);
        if (duz > .01) { const L = KB[i], a = asin(kis((hy - KR[i]) / L, -.5, 1)) - bp - KE[i]; if (ZA[o] > a) { ZA[o] += (a - ZA[o]) * duz; if (ZV[o] > 0) ZV[o] *= 1 - .5 * duz; } hy -= L * sin(ZA[o] + bp + KE[i]); }
      }
    }

    function bas() { // önce göz, sonra baş, sonra boyun döner
      bakis(); boyunHedef();
    }
    function bakis() {
      const dt = S[sDT], kon = S[dKON], hava = S[dHAVA], olu = S[dOLU], ates = max(G[gALE], G[gNEF], S[sACIK] > 0 ? 1 : 0), BK = A.bakis; S[sBAKT] -= dt; if (S[sBAKT] <= 0) etrafaBak();
      // istenen yön (yatay çerçevede): verilen bakış, yoksa uçuş yönü + dönüşe erken bakış + merak
      const cb = cos(X[YAT]), sb = sin(X[YAT]), ct = cos(X[YUN]), st = sin(X[YUN]), bx = G[gBX], by = G[gBY], bz = G[gBZ], wb = max(yum(.03, .2, 1 + bz), ates), x1 = bx * cb + by * sb, y1 = by * cb - bx * sb, y2 = y1 * ct - bz * st, z2 = y1 * st + bz * ct, don = X[DON], tr = 1 - kis(abs(don) * 1.2, 0, 1), k2 = X[KUK2];
      let hy = kis(BK.don * don + BK.yat * V[YAT] * cb, -1, 1) * hava + S[sBAKY] * (hava * tr * (1 - X[DAL]) * (1 - yum(.45, .8, X[ITK])) + kon), hp = kar(X[YOL] * .9, -.16, X[DIK]) * hava + S[sBAKP] * (hava * tr + kon) - .42 * X[UZA] + .02 * GN[nBP]; hy = kar(hy, atan2(x1, -z2), wb); hp = kar(hp, asin(kis(y2, -1, 1)), wb);
      hy += k2 * .55 * sin((G[gKUK] - .3) * 9.5) - X[GER] * S[sYAN] * .45 + olu * .5 * GN[nBYO]; hp += .5 * k2 - .22 * X[KUK1] + .06 * X[NEF] - .1 * X[VUR]; hp = kar(hp, X[YUN] + X[GPD] * DR + .5, olu);
      TY[BYAW] = TY[BPIT] = ates > .3 ? Y.basHizli : Y.bas; H[BYAW] = kis(hy, -2.4, 2.4); H[BPIT] = kis(hp, -1.35, 1.35); H[GYAW] = kis((hy - X[BYAW]) * .8, -.45, .45); H[GPIT] = kis((hp - X[BPIT]) * .8, -.3, .3);
    }
    function boyunHedef() {
      // bakış yönü dünyada yumuşatılır, sonra gövde eksenine çevrilir ve boynun sınırlarına alınır (ters uçuşta da kopmaz)
      const cp = cos(X[BPIT]), dx = sin(X[BYAW]) * cp, dy = sin(X[BPIT]), dz = -cos(X[BYAW]) * cp, cy = S[dCY], sy = S[dSY], cr = S[dCR], sr = S[dSR], y3 = dy * cy + dz * sy, z3 = dz * cy - dy * sy, yk = sar(S[dYATT]), kon = S[dKON], olu = S[dOLU];
      H[RYAW] = kis(atan2(dx * cr - y3 * sr, -z3), -1.85, 1.85); H[RPIT] = kis(asin(kis(dx * sr + y3 * cr, -1, 1)), -1.25, 1.3);
      H[BROL] = (yk * A.bakis.duz * (1 - yum(1.25, 2.3, abs(yk))) * cos(X[RYAW]) - .05 * GN[nBR] - (kon > .5 && S[sBAKP] < -.1 ? .16 * S[sBAKY] : 0)) * (1 - olu) + olu * .5 * GN[nBRO]; // yatışta baş ufka yakın kalır; gövde ters dönerken direnmeyi bırakır, sonra önden toplar
      ACI3[0] = -X[RYAW]; ACI3[1] = X[RPIT]; ACI3[2] = X[BROL]; eks(T, 0, EKS, eY, ACI3, 0); eks(T, 4, EKS, eX, ACI3, 1); carp(T, 8, T, 0, T, 4); eks(T, 4, EKS, eZ, ACI3, 2); carp(HQ, 0, T, 8, T, 4); vektore(T, 12, HQ, 0, LIM, 0);
      for (let i = 0; i < 6; i++) { H[BYL + i * 3] = T[12]; H[BYL + i * 3 + 1] = T[13]; H[BYL + i * 3 + 2] = T[14]; }
    }
    const ACI3 = new Float64Array(8);
    function etrafaBak() { const m = rast(); if (S[dKON] > .5) { S[sBAKY] = m < .22 ? 0 : aralik(-1.35, 1.35); S[sBAKP] = aralik(-.34, .16); S[sBAKT] = aralik(1.3, 4.2); } else { const duz = m < .62; S[sBAKY] = duz ? 0 : aralik(-.5, .5); S[sBAKP] = duz ? 0 : aralik(-.26, .08); S[sBAKT] = duz ? aralik(2.5, 6) : aralik(.8, 1.8); } }

    function bacaklar() { // poz + atalet: hızlanınca geride kalır, kabarmada sallanır, yatışta savrulur
      const hava = S[dHAVA], olu = S[dOLU], dik = X[DIK], uza = X[UZA], suy = X[SUY], irk = X[IRK], iv = kis(-V[HIZ] * .85, -15, 15) * hava, ay = S[sIVME], ht = max(S[dHS] * .85, S[dDL]), rz = kis(-S[OM + 2], -4, 4) * 5, cab = G[gUZA] > .5 || S[sKAPT] > 0; S[sKAPT] = G[gUZA] > .5 ? .5 : max(0, S[sKAPT] - S[sDT]); // kapma çabuktur
      for (let i = 0; i < 4; i++) {
        const on = i < 2, y = i & 1 ? -1 : 1, D = bacD[on ? 0 : 1], o = BAC + i * 6, g = nBAC + i * 8, tu = X[TUT] * (on ? .35 : 1), sv = V[o];
        TY[o] = TY[o + 1] = cab ? Y.butH : Y.but; TY[o + 2] = cab ? Y.dizH : Y.diz; TY[o + 3] = cab ? Y.ayakH : Y.ayak;
        for (let k = 0; k < 6; k++) { let v = kar(D.seyir[k], D.hizli[k], ht); v += (D.fren[k] - v) * dik; v += (D.su[k] - v) * suy; v += (D.uzan[k] - v) * uza; if (on) v += (D.fren[k] - v) * X[SHL]; v += (D.tut[k] - v) * tu; v += (D.olum[k] - v) * olu; H[o + k] = v; }
        H[o] += iv + ay * (on ? .5 : 1) - S[OM] * 7 + 3 * GN[g] + (on ? 0 : y * 2.4) + 9 * olu * GN[g + 5] + irk * 14; H[o + 1] += y * rz + 1.6 * GN[g + 1] + 7 * olu * GN[g + 6]; H[o + 2] += 3 * GN[g + 2] - ay * .9 - sv * .035 + (on ? y * 3 : 0); H[o + 3] += ay * 1.1 - sv * .05 + 3.4 * GN[g + 3] + suy * 5 * GN[g + 7] - irk * 12; H[o + 4] += 5 * GN[g + 4] + irk * 20;
      }
    }

    function yuz() { // ağız, göğüs ısısı, göz kapağı
      const dt = S[sDT], kon = S[dKON], olu = S[dOLU], nef = X[NEF], k2 = X[KUK2], irk = X[IRK]; S[sACIK] = max(0, S[sACIK] - dt);
      let ag = max(X[VW] * (.05 + .07 * S[dSG]) * (1 + sin(TAU * S[sFAZ])) * .5, .26 * nef + .34 * yum(.75, 1, nef)); ag = max(ag, G[gALE] * .92); ag = max(ag, S[sACIK] > 0 ? 1 : 0); ag = max(ag, k2 > .3 ? .96 : .18 * X[KUK1]); ag = max(ag, irk * .5); ag = max(ag, olu * .42); if (kon > .5 && G[gALE] < .1 && G[gKUK] === 0) ag = max(ag, .035 * (1 + sin(S[sNEFES] * TAU)));
      TY[AGZ] = ag < X[AGZ] ? Y.ceneKapa : Y.cene; H[AGZ] = ag; if (X[AGZ] < 0) { X[AGZ] = 0; V[AGZ] = max(0, V[AGZ]); } if (T[95] > .1 && X[AGZ] <= .1 && V[AGZ] < -1.6) olay('kapan', kis(-V[AGZ] / 7, .2, 1)); T[95] = X[AGZ];
      H[ISI] = max(max(nef, G[gALE] * (.8 + .2 * GN[nISI])), max(k2 * .35, .05 + .03 * sin(S[sNEFES] * TAU)));
      S[sKIRP] -= dt; if (S[sKIRP] <= 0) { S[sKIRPT] = .17; S[sKIRP] = rast() < .18 ? .34 : aralik(2.4, 6.5); } S[sKIRPT] = max(0, S[sKIRPT] - dt); H[KPK] = max(max(S[sKIRPT] > 0 ? 1 : .08, .34 * max(X[ALE], max(k2, S[dDL]))), max(.8 * irk, olu * .62));
    }

    function beyin() { // soluk, tünekte kanat silkeleme ve ağırlık aktarma, havada rüzgâr düzeltmesi
      const dt = S[sDT], tunek = S[dKON] > .5; S[sNEFES] += dt * kar(.24 + .3 * X[VW] * S[dHAVA], .3, X[TUT] * S[dHAVA]) * (1 + .6 * AY[aYAVRU]); if (S[sNEFES] > 1e4) S[sNEFES] -= 1e4;
      S[sTOP] -= dt; if (S[sTOP] <= 0) { const m = rast(); S[sTOP] = aralik(6.5, 14); S[sOYUN] = m < .5 ? 0 : m < .75 ? 1 : 2; S[sYAN] = rast() < .5 ? -1 : 1; S[sTOPT] = S[sOYUN] === 2 ? 3.4 : 1.15; } S[sTOPT] = max(0, S[sTOPT] - dt); const oy = S[sOYUN], ts = S[sTOPT];
      H[YRL] = oy < 2 && ts > .35 ? 1 : 0; H[SLK] = oy === 1 && ts > .25 ? S[dKON] : 0; H[GER] = oy === 2 && ts > .9 ? S[dKON] : 0; // tünek oyunları: kanat düzeltir, silkinir, tek kanadını gerer
      S[sKAYT] -= dt; if (S[sKAYT] <= 0) { const y = S[sKAYH]; S[sKAYT] = tunek ? aralik(4, 9) : y === 0 ? aralik(.5, .9) : aralik(2.2, 6); S[sKAYH] = tunek ? aralik(-1, 1) : y === 0 ? (rast() < .5 ? -1 : 1) * aralik(.5, 1) : 0; } TY[YSL] = tunek ? Y.yavas : Y.ruzgar; H[YSL] = S[sKAYH];
    }

    // ==================== POZU KEMİKLERE YAZ ====================
    function yaz() {
      gurultu(NG1, NG2, sZAMAN); govdeYaz(); kuyrukYaz(); kur(0, E1); fk(0, BAY[0]); boyunYaz(); kafaYaz(); kanatYaz(0); kanatYaz(1); bacakYaz(); kur(E1, E2); fk(BAY[0], n); if (yereBas()) fk(bac0, n); noktalar();
    }
    const yuA = () => kis(abs(X[YRU]) * 1.6, 0, 1); // yürüyüşün gücü
    function govdeYaz() {
      const kon = S[dKON], hava = S[dHAVA], GV = A.govde, ne = sin(S[sNEFES] * TAU), esn = X[ESN], don = kis(X[DON], -1.4, 1.4) * hava, dik = X[DIK], nef = X[NEF], k = kKOK * 3;
      govde[0] = X[KALK] - GV.tepki * S[sKOL] * hava + X[INIS] * .11 + kon * (.03 * ne - GV.comel - FL.egilIn * X[EGI] - FL.yatIn * X[UZN] + FL.sahlanKalk * X[SHL] + yuA() * .035 * sin(S[sADIM] * TAU * 2)) + yum(0, .5, kon) * .7 * max(0, sin((X[GPD] - 9) * DR)); govde[1] = (X[GP] + X[GPD] + kon * .5 * ne) * DR; govde[2] = X[GR] * DR + X[ART] + S[sTAKA] + kon * .024 * X[YSL];
      t[k] = kon * (.07 * X[YSL] * (1 - X[UZN]) + yuA() * FL.salin * sin(S[sADIM] * TAU + .9)); t[k + 2] = X[KAY];
      // omurga: vuruşta sırt esner, dönüşte gövde kavis alır, nefes göğsü kaldırır
      const sr = X[SAR] * FL.govdeSar * DR; ACI[aG1] = 2.4 * don * -DR - sr; ACI[aG1 + 1] = (3 * nef + 3 * X[KUK2] + 4 * dik - 1.5 * esn + .55 * ne * (1 + kon)) * DR; ACI[aG2] = 2.6 * don * -DR - sr; ACI[aG2 + 1] = (3 * nef - 2 * X[VUR] + 3 * dik - 1.2 * esn + .9 * ne) * DR;
      ACI[aBEL] = 2.4 * don * DR + sr; ACI[aBEL + 1] = (1.6 * esn + 5 * dik * hava + 2 * kon) * DR; ACI[aKLC] = 2.6 * don * DR + sr; ACI[aKLC + 1] = (1.8 * esn + 6 * dik * hava + 3 * kon) * DR;
    }
    function kuyrukYaz() { let px = X[ESN] * 3 * DR, py = 0, pz = 0; for (let i = 0; i < NZ; i++) { const o = i * 3, a = aKUY + o; ACI[a] = ZA[o + 1] - py; ACI[a + 1] = ZA[o] - px; ACI[a + 2] = ZA[o + 2] - pz; px = ZA[o]; py = ZA[o + 1]; pz = ZA[o + 2]; } }
    function boyunYaz() { // duruş eğrisi + dönüş payı (dipten başa artan hız)
      const kon = S[dKON], hs = max(S[dHS], .8 * X[HAM]), dl = X[DAL] * (1 - X[DIK]), dik = X[DIK], uza = X[UZA], nef = X[NEF], vur = X[VUR], ale = X[ALE], k1 = X[KUK1], k2 = X[KUK2], olu = S[dOLU], sars = (ale * .8 + k2 * 1.3) * DR, ne = .008 * sin(S[sNEFES] * TAU), slk = X[SLK];
      for (let i = 0; i < 6; i++) {
        let r = kar(boyD.seyir[i], boyD.hizli[i], hs); r += (boyD.dalis[i] - r) * dl; r += (boyD.fren[i] - r) * dik; r += (boyD.kon[i] - r) * kon; r += (flm.egil[i] - r) * X[EGI]; r += (flm.yat[i] - r) * X[UZN]; r += boyD.uzan[i] * uza + boyD.nefes[i] * nef + boyD.vur[i] * vur + boyD.alev[i] * ale * (1 - nef) + boyD.kukreCek[i] * k1 + boyD.kukreAt[i] * k2; r += (boyD.olum[i] - r) * olu;
        const b = BYL + i * 3, p = boyD.pay[i], k = BAY[i]; ACI3[3] = r * DR + sars * (.3 + i * .14) * GN[nTIR + i] + (i < 3 ? ne : -ne); T[80] = X[b] * p; T[81] = X[b + 1] * p - X[SAR] * flm.sar[i] * DR; T[82] = X[b + 2] * p + slk * i * .022 * sin(S[sZAMAN] * 25 - i * .6); vektorden(T, 0, T, 80); eks(T, 4, EKS, eX, ACI3, 3); carp(q, k * 4, T, 0, T, 4); fk(k, k + 1);
      }
      // gövde çırpışla kabarırken başın gerçek sapması ölçülür, boynun dibi ve üstü ters bükülerek geri alınır: baş havada asılı gibi durur
      const kb = BAY[5], g1 = govde[1]; dondur(T, 32, Q, kb * 4, LKAFA, 0); const y0 = (P[kb * 3 + 1] + T[33]) * cos(g1) - (P[kb * 3 + 2] + T[34]) * sin(g1) + govde[0]; if (S[sKAFAV] === 0) { S[sKAFAV] = 1; S[sKAFAR] = S[sKAFAO] = y0; }
      S[sKAFAR] += ((y0 + S[sKAFAO]) * .5 - S[sKAFAR]) * (1 - exp(-S[sDT] / 1.1)); S[sKAFAO] = y0; const sp = -kar(A.boyun.denge, -.45, AY[aYAVRU]) * (y0 - S[sKAFAR]) / KOLF * (1 - kon * .5) * (1 - olu); ACI3[4] = sp / sqrt(1 + 5 * sp * sp) * .5; ACI3[5] = -ACI3[4];
      for (let i = 0; i < 6; i++) if (i < 2 || i > 3) { const e = BAY[i] * 4; eks(T, 4, EKS, eX, ACI3, i < 2 ? 4 : 5); carp(T, 8, q, e, T, 4); q[e] = T[8]; q[e + 1] = T[9]; q[e + 2] = T[10]; q[e + 3] = T[11]; } fk(BAY[0], BAY[5] + 1);
    }
    function kafaYaz() { // kafa hedef dönüşe tam oturur, eklem sınırı 62°; çene, dil, göz, kapak
      const ag = kis(X[AGZ], 0, 1.12), sars = (X[ALE] * .8 + X[KUK2] * 1.3) * DR; eslen(T, 20, Q, BAY[5] * 4); carp(T, 24, T, 20, HQ, 0); vektore(T, 80, T, 24, LIM, 1); T[80] += X[AGZ] * 8 * DR; vektorden(T, 0, T, 80); T[84] = sars * GN[nTB]; T[85] = sars * GN[nTB + 1]; T[86] = sars * .7 * GN[nTB + 2] + X[SLK] * .2 * sin(S[sZAMAN] * 25 - 3.4); vektorden(T, 4, T, 84); carp(q, kKAFA * 4, T, 0, T, 4);
      ACI[aCEN] = -(ag * A.ceneAci + sars * 60 * GN[nTC]) * DR; ACI[aDIL] = ag * (9 + 5 * GN[nDIL]) * DR; ACI[aDIL + 1] = ag * (10 + 8 * GN[nDIL + 1]) * DR; ACI[aGOZ] = ACI[aGOZ + 2] = -X[GYAW]; ACI[aGOZ + 1] = ACI[aGOZ + 3] = X[GPIT]; ACI[aKPK] = ACI[aKPK + 1] = X[KPK] * A.kapakAci * DR;
    }
    function kanatYaz(s) {
      const o = KN + s * NK, u = PRM + s * 12, a = aKAN[s], c = kKOL[s] * 3, hava = S[dHAVA], kl = X[o + KAL] / 45 * hava, kp = X[o + KAP] / 100, pr = X[o + PAR]; t[c] = (s ? .03 : -.03) * abs(kl); t[c + 1] = .07 * kl; t[c + 2] = X[o + SUP] / -300 * hava; // kürek kemiği kayar
      for (let i = 0; i < 8; i++) ACI[a + i] = X[o + i] * DR;
      for (let p = 0; p < 4; p++) { const e = a + 8 + p * 4, i = u + p * 3; ACI[e] = kp * (kp < 0 ? PA[p] : PK[p]) * DR; ACI[e + 1] = (pr * .6 + X[i]) * DR; ACI[e + 2] = (pr * .7 + X[i + 1]) * DR; ACI[e + 3] = (pr * .8 + X[i + 2]) * DR; } ACI[a + 24] = (kis(X[o + BIL], 0, 60) * .3 + 4) * DR;
    }
    function bacakYaz() {
      const w0 = basma(); for (let i = 0; i < 4; i++) { const wi = w0 * (i < 2 ? 1 - yum(.08, .4, X[SHL]) : 1), o = BAC + i * 6, a = aBAC[i], kv = X[o + 4] * (1 - wi) + wi * 4, ac = X[o + 5] * (1 - wi) * DR; ACI[a] = X[o + 1] * DR; ACI[a + 1] = X[o] * DR; ACI[a + 2] = X[o + 2] * DR; ACI[a + 3] = X[o + 3] * DR; for (let j = 0; j < 4; j++) { ACI[a + 4 + j * 2] = j === 0 ? ac : j === 2 ? -ac : 0; ACI[a + 5 + j * 2] = kv * (j === 3 ? .9 : -1 - .06 * j) * DR; } }
    }
    const basma = () => yum(.35, .95, S[dKON]) * (1 - yum(.1, .6, S[dOLU])) * yum(.76, .93, cos(X[YUN] + govde[1] - FL.sahlan * X[SHL] * DR) * cos(X[YAT] + govde[2])); // ayak yere ne kadar basar; gövde çok eğikse tutunmaz
    // ayağın yerdeki yeri (gövdenin altındaki düz yere göre): dinlenme yeri + yürüyüşün adımı + film duruşlarının kayması
    const AYK = new Float64Array(3), FZ = F64([.75, .25, .5, 0]); // yürüyüş sırası: sol arka, sol ön, sağ arka, sağ ön
    function ayakYer(i, a2, yu) {
      const on = i < 2 ? 0 : 1, y = i & 1 ? -1 : 1; AYK[0] = J[a2 * 3] + y * flm.ayX[on] * X[UZN]; AYK[1] = J[a2 * 3 + 1] - .12 /* pençe kayaya gömülür, taban değer: dinlenme duruşunda taban yerden 15-20 cm yukarıdaydı */; AYK[2] = J[a2 * 3 + 2] - flm.ayE[on] * X[EGI] - flm.ayY[on] * X[UZN]; if (yu <= 0) return;
      let p = S[sADIM] + FZ[i]; p -= floor(p); const D = FL.duty, L = FL.adim * D * .5, q = p < D ? 0 : (p - D) / (1 - D), z = p < D ? L * (1 - 2 * p / D) : L * (2 * yum1(q) - 1); AYK[2] -= z * yu; AYK[1] += FL.kaldir * sin(PI * q) * yu;
    }
    function yereBas() { // tünekte ayaklar yerinden oynamaz: iki kemikli ters kinematik
      const w0 = basma(), yu = yuA(); if (w0 <= 0) return false; ACI3[0] = X[YAT] + govde[2]; ACI3[1] = -(X[YUN] + govde[1]); eks(T, 0, EKS, eZ, ACI3, 0); eks(T, 4, EKS, eX, ACI3, 1); carp(T, 28, T, 0, T, 4); // yer düzlemi gövdeye göre
      for (let i = 0; i < 4; i++) {
        const b = i * 7, a0 = LB[b], a1 = LB[b + 1], a2 = LB[b + 2], p = eb[a0], g = i * 6, l1 = LG[g], l2 = LG[g + 1], ll = l1 + l2, wi = w0 * (i < 2 ? 1 - yum(.08, .4, X[SHL]) : 1); ayakYer(i, a2, yu); dondur(T, 32, T, 28, AYK, 0); T[36] = T[32] - P[a0 * 3]; T[37] = T[33] - govde[0] - P[a0 * 3 + 1]; T[38] = T[34] - P[a0 * 3 + 2]; eslen(T, 40, Q, p * 4); dondur(T, 44, T, 40, T, 36);
        const d = sqrt(T[44] * T[44] + T[45] * T[45] + T[46] * T[46]), wa = wi * (1 - yum(1.02, 1.3, d / ll)), en = .99 * ll, es = .94 * ll, dm = max(d > es ? es + (en - es) * (1 - exp(-(d - es) / (en - es))) : d, .35 * ll), di = 1 / max(d, 1e-6), u = T[44] * di, v = T[45] * di, r = T[46] * di;
        ACI3[2] = PI - acos(kis((l1 * l1 + l2 * l2 - dm * dm) / (2 * l1 * l2), -1, 1)) - LG[g + 2]; eks(T, 48, LG, g + 3, ACI3, 2); dondur(T, 52, T, 48, L, a2 * 3); let x = L[a1 * 3] + T[52], y = L[a1 * 3 + 1] + T[53], z = L[a1 * 3 + 2] + T[54]; const l = 1 / sqrt(x * x + y * y + z * z); x *= l; y *= l; z *= l;
        let w = 1 + x * u + y * v + z * r, qx = y * r - z * v, qy = z * u - x * r, qz = x * v - y * u; if (w < 1e-4) { qx = 1; qy = qz = 0; } const m = 1 / sqrt(qx * qx + qy * qy + qz * qz + w * w); T[56] = qx * m; T[57] = qy * m; T[58] = qz * m; T[59] = w * m; T[94] = wa;
        carp(T, 60, Q, p * 4, T, 56); carp(T, 64, T, 60, T, 48); eslen(T, 60, T, 64); carp(T, 64, T, 60, T, 28); karis(a0, 56); karis(a1, 48); karis(a2, 64);
      }
      return true;
    }
    const karis = (i, j) => { const e = i * 4, w = T[94], s = q[e] * T[j] + q[e + 1] * T[j + 1] + q[e + 2] * T[j + 2] + q[e + 3] * T[j + 3] < 0 ? -w : w, r = 1 - w, x = q[e] * r + T[j] * s, y = q[e + 1] * r + T[j + 1] * s, z = q[e + 2] * r + T[j + 2] * s, u = q[e + 3] * r + T[j + 3] * s, m = 1 / sqrt(x * x + y * y + z * z + u * u); q[e] = x * m; q[e + 1] = y * m; q[e + 2] = z * m; q[e + 3] = u * m; };
    function noktalar() { // oyuna yarayan noktalar ve sayılar
      const a = LB[16] * 3, b = LB[23] * 3, k = kKAFA * 3; for (let j = 0; j < 3; j++) tutma[j] = (P[a + j] + P[b + j]) * .5; tutma[1] -= .75; dondur(T, 0, Q, kKAFA * 4, AGIZ, 0); for (let j = 0; j < 3; j++) agizYer[j] = P[k + j] + T[j]; dondur(agizYon, 0, Q, kKAFA * 4, AGIZ, 3);
      h.agiz = kis(X[AGZ], 0, 1); h.gogusIsi = kis(X[ISI], 0, 1); h.kanatGuc = kis((V[KN] + V[KN + NK]) / (-760 * AY[aVURT]), 0, 1) * S[dHAVA]; h.solunum = .5 + .5 * sin(S[sNEFES] * TAU); h.faz = S[sFAZ];
    }

    // ==================== DIŞARI ====================
    h.adim = (dt, d) => {
      dt = al(dt, 0, .1, 0); S[sDT] = dt; oku(d || BOS);
      if (ilk) { C.fill(0); KC[0] = -1; S[sDT] = 0; for (let i = 0; i < 6; i++) alt(); let x = 0, y = 0; for (let i = 0; i < NZ; i++) { x += ZR[i * 2]; y += ZR[i * 2 + 1]; ZA[i * 3] = x; ZA[i * 3 + 1] = y; ZA[i * 3 + 2] = 0; } ZV.fill(0); ilk = false; } // ilk adımda poz doğrudan yerine oturur
      if (dt > 0) { const m = max(1, Math.ceil(dt * 120 - 1e-6)); S[sDT] = dt / m; katsayi(); for (let i = 0; i < m; i++) alt(); }
      S[sDT] = dt; let s = 0; for (let i = 0; i < NY; i++) s += X[i] + V[i]; for (let i = 0; i < NZ * 3; i++) s += ZA[i] + ZV[i]; if (!(abs(s) < 1e9)) { h.sifirla(); return h; } yaz(); return h;
    };
    h.sifirla = () => { for (const a of [X, V, H, S, ZA, ZV, G]) a.fill(0); RS[0] = tohum0 * 7919 + 13; S[sTEMPO] = S[sGEN] = 1; S[sFAZ] = A.ritim.son; S[sSURE] = 1.2; S[sBAKT] = 2; S[sKIRP] = 2.5; S[sTOP] = 5; S[sKAYT] = 3; X[HIZ] = 26; T[95] = 0; HQ[0] = HQ[1] = HQ[2] = 0; HQ[3] = 1; ilk = true; };
    h.ayar = o => { if (o) { if (o.tempo !== undefined) AY[aTEMPO] = al(+o.tempo, .3, 4, 1); if (o.genlik !== undefined) AY[aGENLIK] = al(+o.genlik, .2, 1.6, 1); if (o.yavru !== undefined) AY[aYAVRU] = al(+o.yavru, 0, 1, 0); } AY[aYAYT] = Math.pow(AY[aTEMPO], .75) * (1 + .3 * AY[aYAVRU]); AY[aVURT] = AY[aTEMPO] * (1 + .5 * AY[aYAVRU]); return h; };
    h.deri = (D, o0) => { // dinlenme noktasını yeni yerine taşıyan 3x4 matrisler
      o0 = o0 | 0; for (let i = 0; i < n; i++) {
        const e = i * 4, c = i * 3, x = Q[e], y = Q[e + 1], z = Q[e + 2], w = Q[e + 3], a = J[c], b = J[c + 1], d = J[c + 2], o = o0 + i * 12, m0 = 1 - 2 * (y * y + z * z), m1 = 2 * (x * y - z * w), m2 = 2 * (x * z + y * w), m3 = 2 * (x * y + z * w), m4 = 1 - 2 * (x * x + z * z), m5 = 2 * (y * z - x * w), m6 = 2 * (x * z - y * w), m7 = 2 * (y * z + x * w), m8 = 1 - 2 * (x * x + y * y);
        D[o] = m0; D[o + 1] = m1; D[o + 2] = m2; D[o + 3] = P[c] - (m0 * a + m1 * b + m2 * d); D[o + 4] = m3; D[o + 5] = m4; D[o + 6] = m5; D[o + 7] = P[c + 1] - (m3 * a + m4 * b + m5 * d); D[o + 8] = m6; D[o + 9] = m7; D[o + 10] = m8; D[o + 11] = P[c + 2] - (m6 * a + m7 * b + m8 * d);
      } return D;
    };
    h.matris = (M, x, y, z, yon, yunus, yatis) => { // gövdenin dünya matrisi, sütun sütun 4x4 (three.js düzeni)
      ACI3[5] = -yon; ACI3[6] = yunus + govde[1]; ACI3[7] = -(yatis + govde[2]); eks(T, 0, EKS, eY, ACI3, 5); eks(T, 4, EKS, eX, ACI3, 6); carp(T, 8, T, 0, T, 4); eks(T, 0, EKS, eZ, ACI3, 7); carp(T, 4, T, 8, T, 0); const a = T[4], b = T[5], c = T[6], w = T[7], g = govde[0];
      M[0] = 1 - 2 * (b * b + c * c); M[1] = 2 * (a * b + c * w); M[2] = 2 * (a * c - b * w); M[3] = 0; M[4] = 2 * (a * b - c * w); M[5] = 1 - 2 * (a * a + c * c); M[6] = 2 * (b * c + a * w); M[7] = 0; M[8] = 2 * (a * c + b * w); M[9] = 2 * (b * c - a * w); M[10] = 1 - 2 * (a * a + b * b); M[11] = 0; M[12] = x + M[4] * g; M[13] = y + M[5] * g; M[14] = z + M[6] * g; M[15] = 1; return M;
    };
    h._ic = { X, V, S, ZA, KN, PRM, BAC, KON, VW }; // yalnız deneme için
    h.ayar(); h.sifirla(); return h;
  }
  KK.EjderHareket = { olustur, AYAR };
  if (typeof module === 'object' && module.exports) module.exports = KK.EjderHareket;
})(typeof window !== 'undefined' ? (window.KK = window.KK || {}) : (globalThis.KK = globalThis.KK || {}));
