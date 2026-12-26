/* Ak Dev: Ak Geçit'in patronu. Kaya tabakalarından, eski kardan ve mavi buzdan 38 metrelik dağ bekçisi. Demir Kral onu zincirleyip buza gömdü; yamacın parçası sanılır, uyanınca yamaç ayağa kalkar.
   Üç bölüm: (1) hareket: iskelet, duruş anahtarları, yaylar, adım atma, ayak ve el yere basma (saf matematik, node'da yürür) (2) dövüş: KK.Patron.TUR.akdev (js/32-patron.js), sayılar A tablosunda (3) çizim: tek kemik dokusu, taş ve buz gölgelendiricisi, kendi gölge haritası, üstünü örten kar yorganı.
   Yontu, ağ, dokular: atolye/akdev/ (veri/akdev.kkv, akdev_renk, _normal, _ek .png)
     await KK.AkDev.yukle()      dosyaları indirir, ağları ve gölgelendiricileri kurar (patron kurulmadan önce, harita yüklenirken)
     KK.Patron.kur({ tur: 'akdev', x, y, z, yon, yuru: [[x, z], ...] evre evre duracağı yerler, kule: { x, z, id? } gürz yapacağı kule, dusus: { x, z } üstüne devrileceği sur noktası, etki: (ad, x, y, z) => {} })
     KK.AkDev.dev                sahnedeki dev ya da null:  .h hareket   .uyku 0-1 kar altında mı   .goz göz ışığı   .kemik(ad, out) dünyadaki yeri      KK.AkDev.poz(ad, t) deneme: eylemi t anında dondurur
     KK.AkDev.uyandir()          film ya da serbest uçuş: uyanışı başlatır (dövüşü P.basla açar)
   P.b (b): durum 0 uykuda, 1 uyanıyor, 2 dövüş, 3 diz çöktü (evre değişiyor), 4 kuleye yürüyor ya da koparıyor, 6 devriliyor, 7 bitti    evre 1-3    odak { x, y, z } işaretin gösterdiği yer    lev [...] sekiz levha (hedef)
   Kural: buz levhası yalnız nefesle erir (3 sn); altındaki çatlak yalnız ateş topuyla yaralanır; iki saldırı aynı anda olmaz, her saldırı önceden görünür ve duyulur.
   Olaylar: patronBasladi  patronEvre {evre}  patronAcildi {x,y,z} (levha düştü)  patronOldu {x,y,z}  devUyandi  devAdim {x,y,z,g}  devVurdu {ad,x,y,z}  levhaEridi {no,kalan} */
(function (KK) {
  'use strict';
  const M = KK.M, { clamp, lerp, smooth, damp } = M, sin = Math.sin, cos = Math.cos, kok = Math.sqrt, PI = Math.PI, TAU = PI * 2, DER = PI / 180, uz3 = (x, y, z) => kok(x * x + y * y + z * z);
  const AD = KK.AkDev = { hazir: false, dev: null };

  /* ==================== SAYILAR ==================== */
  const A = AD.AYAR = {
    ad: 'Ak Dev', can: 1000, evre: [.60, .30], r: 15, menzil: 460,                 // evre: canın bu payında diz çöker; menzil: ejderha daha uzaktaysa saldırmaz, bekler
    yuru: { adim: 1.55, boy: 8.6, kalk: 2.7, don: 46 * DER, ara: 12.4 },             // bir adımın süresi, boyu, ayağın kalktığı yükseklik, bir adımda dönüş, ayakların arası
    ara: [[2.2, 3.3], [1.6, 2.5], [1.0, 1.8]], tempo: [1, 1.12, 1.24],               // iki saldırı arası (sn) ve hareketin hızı, evreye göre
    levha: { can: 96, onem: 1.7, geri: 30, buz: 32, topar: [14, 3] },                                // buz: nefesin saniyedeki etkisi (96 / 32 = 3 sn); geri: vurulmayan çatlak bu kadar saniyede yeniden donar; topar: yarım bırakılan buz [sn sonra, saniyede] toparlanır
    catlak: { hak: 200, onem: 2.4, koz: 1 },                                         // hak: bir çatlağın verebileceği yara (iki top); koz: ateş topunun çarpanı
    sabir: [60, 55],                                                                  // dövüş bu kadar saniyeyi geçince yara yavaşça artar (ikinci sayı kadar sürede iki katına, en çok üç)
    kaya: { hiz: 58, g: 13, r: 2.6, kalan: 11, en: 52, menzil: 400, sapma: [1, .012] }, // kalan: yere düşünce saçtığı taşın yarıçapı
    savur: { menzil: 47, r: 4.2, dik: [-52 * DER, 48 * DER] },
    alkis: { hiz: 64, kal: 7, uzak: 125, dik: 15, it: 34, menzil: [30, 118] },
    nefes: { boy: 165, aci: 17 * DER, don: .30, sn: 3.0, ara: .25, it: 26, menzil: [36, 150] },
    gurz: { menzil: 66, r: 5.4, yer: 15 },
    diz: 2.6, uyan: 9.4, dus: 9.6,                                                    // diz çöküşün, uyanışın ve devrilişin süresi
  };
  // oyuncuya gelen vuruşlar: can, itme, sarsıntı, ses, kıvılcım (30-savas.js S.VUR tablosuna girer)
  const VURUS = { devkol: [24, 26, .9, 'carpma', 0], devkaya: [22, 16, .8, 'carpma', 0], devtas: [9, 8, .4, 'carpma', 0], devalkis: [9, 0, .5, 'carpma', 0], devnefes: [2.4, 0, .16, null, 0], devgurz: [30, 28, 1, 'carpma', 0] };

  /* ==================== (1) HAREKET ==================== */
  // iskelet: atolye/akdev/iskelet.py ile aynı sıra. [ad, ana, dinlenme yeri]; ileri -Z, sağ +X, kök iki ayağın arasında yerde
  const ORTA = [['kok', -1, 0, 15.6, .6], ['bel', 'kok', 0, 18.6, .5], ['gogus', 'bel', 0, 22.4, .2], ['gogus2', 'gogus', 0, 26.6, -.2], ['boyun', 'gogus2', 0, 30.9, -2], ['kafa', 'boyun', 0, 32.7, -3.9], ['cene', 'kafa', 0, 32.1, -4.9], ['sakal', 'cene', 0, 30.9, -6.6]],
    YAN = [['kurek', 'gogus2', 3.4, 29.6, .2], ['kol', 'kurek', 9.7, 28.8, .2], ['onkol', 'kol', 13.2, 21, .9], ['el', 'onkol', 14.3, 12.2, -1.5], ['bas1', 'el', 12.2, 10, -3], ['bas2', 'bas1', 11.2, 7.9, -4.3], ['p1a', 'el', 12.75, 7.5, -3.6], ['p1b', 'p1a', 12.8, 5, -4.45], ['p2a', 'el', 14.6, 7, -2.75], ['p2b', 'p2a', 14.7, 4.4, -3.35], ['p3a', 'el', 16.3, 7.5, -1.4], ['p3b', 'p3a', 16.45, 5.1, -1.85],
      ['but', 'kok', 4.2, 14.9, .5], ['baldir', 'but', 5.6, 8.4, -.9], ['ayak', 'baldir', 5.95, 2.4, .7], ['parmak', 'ayak', 6.3, 1, -3]], ZN = [['zsag', 9], ['zsol', 7], ['zboyA', 6], ['zboyB', 5]];
  const KEM = ORTA.map(k => k.slice()); for (const s of [1, -1]) for (const k of YAN) { const e = s > 0 ? '_r' : '_l'; KEM.push([k[0] + e, k[1] === 'gogus2' || k[1] === 'kok' ? k[1] : k[1] + e, k[2] * s, k[3], k[4]]); } for (const z of ZN) for (let i = 0; i < z[1]; i++) KEM.push([z[0] + i, 'kok', 0, 0, 0]);
  KEM.push(['kaya0', 'kok', 26, 3, 0], ['kaya1', 'kok', 35, 3, 0], ['gurz', 'kok', 60, 8, 0], ['bilezik0', 'gogus2', 0, 30.7, -2], ['bilezik1', 'onkol_r', 14.05, 14.6, -.95], ['bilezik2', 'onkol_l', -14.05, 14.6, -.95]);
  const NO = {}; KEM.forEach((k, i) => { NO[k[0]] = i; }); const NK = KEM.length, ANA = new Int32Array(NK), J = new Float64Array(NK * 3); KEM.forEach((k, i) => { ANA[i] = k[1] === -1 ? -1 : NO[k[1]]; J[i * 3] = k[2]; J[i * 3 + 1] = k[3]; J[i * 3 + 2] = k[4]; });
  const SAG = NO.kurek_r, SOL = NO.kurek_l, Z0 = NO.zsag0, KY = NO.kaya0, GZ = NO.gurz, BZ = NO.bilezik0; AD.KEM = KEM; AD.NO = NO;

  // duruşun kanalları. a: açı (tabloda derece). Kol açıları omuzdan bakınca: az yana açılma (0 ileri, 90 yana), el yükseklik (-90 sarkar), r uzanma payı, pol dirseğin dönüşü, beg / bbu bilek, yum yumruk, kat yere (dünya noktasına) basma payı
  const KN = ['px', 'py', 'pz', 'pdon', 'peg', 'pyat', 'seg', 'sdon', 'syat', 'beg', 'bdon', 'byat', 'bak', 'cene', 'om', 'gom', 'Raz', 'Rel', 'Rr', 'Rpol', 'Rbeg', 'Rbbu', 'Ryum', 'Rkat', 'Laz', 'Lel', 'Lr', 'Lpol', 'Lbeg', 'Lbbu', 'Lyum', 'Lkat', 'Rdz', 'Rdy', 'Rdeg', 'Rdis', 'Ldz', 'Ldy', 'Ldeg', 'Ldis'], NC = KN.length, KI = {}; KN.forEach((k, i) => { KI[k] = i; });
  const ACI = /^(pdon|peg|pyat|seg|sdon|syat|beg|bdon|byat|om|.az|.el|.pol|.beg|.bbu|.deg)$/, ayI = new Int32Array(NC), ayS = new Float64Array(NC); KN.forEach((k, i) => { ayI[i] = k[0] === 'R' ? KI['L' + k.slice(1)] : k[0] === 'L' ? KI['R' + k.slice(1)] : i; ayS[i] = /^(px|pdon|pyat|sdon|syat|bdon|byat)$/.test(k) ? -1 : 1; });
  const DUR = { px: 0, py: -2.3, pz: .5, pdon: 0, peg: 7, pyat: 0, seg: 26, sdon: 0, syat: 0, beg: 0, bdon: 0, byat: 0, bak: 1, cene: .04, om: 0, gom: 0 }, KOL = { az: 42, el: -64, r: .93, pol: 0, beg: 0, bbu: 0, yum: .32, kat: 0, dz: 0, dy: 0, deg: 0, dis: 0 }; for (const k in KOL) { DUR['R' + k] = KOL[k]; DUR['L' + k] = KOL[k]; }
  const deg = (k, v) => ACI.test(k) ? v * DER : v, D0 = new Float64Array(NC); KN.forEach((k, i) => { D0[i] = deg(k, DUR[k]); });
  // yaylar [sıklık rad/sn, sönüm]: gövde ağır, el hafif; el gövdeden sonra gelir ve az öteye savrulur
  const YAY = new Float64Array(NC * 2); KN.forEach((k, i) => { const y = /^(p|g)/.test(k) ? [8, .95] : /^(s|om)/.test(k) ? [8.5, .85] : /^b/.test(k) ? [8, .8] : /yum|bbu|beg/.test(k) ? [12, .62] : /^[RL](az|el|r|pol)$/.test(k) ? [10.5, .74] : k === 'cene' ? [15, .7] : /kat/.test(k) ? [16, 1] : [11, .95]; YAY[i * 2] = y[0]; YAY[i * 2 + 1] = y[1]; });

  /* ---------------- eylemler ---------------- anahtarlar [sn, değişen kanallar]; verilmeyen kanal olduğu yerden yumuşakça geçer, sonunda duruşa döner (kal: 1 dönmez). R taraf vuran koldur, sol için aynalanır */
  const EYLEM = {
    kaya: { sure: 3.9, at: 2.42, a: [
      [.30, { py: -4, seg: 40, sdon: 10, Rel: -58, Ryum: 0, om: 6 }], [.72, { py: -8.2, pz: 1.2, peg: 24, seg: 58, sdon: 20, syat: 6, pyat: 3, Raz: 16, Rel: -78, Rr: 1, Rkat: 1, Ryum: .1, Lkat: 0, Laz: 30, Lel: -48, Lr: .72, Lyum: .5, bak: .35 }],
      [1.02, { py: -8.8, seg: 60, Rkat: 1, Ryum: .72 }], [1.22, { py: -7.9, seg: 52, sdon: 24, Rkat: .9, Rr: 1 }], [1.60, { py: -4.0, peg: 8, seg: 16, sdon: 32, syat: 0, Rkat: 0, Raz: 52, Rel: -14, Rr: .82, Rpol: -20, bak: 1, Laz: 26, Lel: -20, Lr: .8 }],
      [2.02, { py: -3.2, pz: -1.8, peg: -4, seg: -12, sdon: 46, pdon: 14, Raz: 112, Rel: 52, Rr: .84, Rbeg: -22, Laz: 0, Lel: 8, Lr: .95, Lyum: .1, om: 10 }], [2.20, { sdon: 48, seg: -14, Raz: 114, Rel: 56 }],
      [2.42, { py: -2.4, pz: 2.2, peg: 9, seg: 24, sdon: 4, Raz: 30, Rel: 52, Rr: 1, Rbeg: 14, Ryum: .1, Laz: 40, Lel: -30 }], [2.72, { py: -4.4, pz: 3.0, peg: 16, seg: 52, sdon: -44, pdon: -12, Raz: -22, Rel: -28, Rr: .97, Laz: 88, Lel: -28, Lr: .85 }], [3.15, { py: -4.4, seg: 48, sdon: -40, Raz: -16, Rel: -50 }]] },
    savur: { sure: 3.1, at: 1.18, a: [
      [.42, { py: -3.4, sdon: 30, pdon: 8, seg: 20, Raz: 96, Rel: -24, Rr: .92, Ryum: .25 }], [.86, { py: -4.6, pz: -1.4, sdon: 54, pdon: 20, seg: 12, syat: -4, Raz: 128, Rel: 0, Rr: .93, Rbeg: -16, Laz: 20, Lel: -36, Lr: .8, om: 8 }], [1.10, { sdon: 58, pdon: 22, Raz: 134, Rel: 2 }],
      [1.30, { sdon: 20, pdon: 6, pz: 1.4, Raz: 74, Rel: 0, Rr: 1 }], [1.48, { sdon: -22, pdon: -10, pz: 2.4, seg: 30, Raz: 14, Rel: 0, Rr: 1, Rbeg: 10 }], [1.68, { sdon: -58, pdon: -22, seg: 36, Raz: -44, Rel: -4, Rr: .96, Laz: 96, Lel: -30, Lr: .8 }], [2.05, { py: -4.4, sdon: -64, seg: 38, Raz: -56, Rel: -22, Rr: .92 }]] },
    alkis: { sure: 3.2, at: 1.46, a: [
      [.50, { py: -3.2, seg: 6, Raz: 74, Rel: -10, Laz: 74, Lel: -10, Ryum: .1, Lyum: .1, bak: .7 }], [1.02, { py: -1.6, pz: -1.4, peg: -5, seg: -13, Raz: 108, Rel: 16, Rr: .97, Laz: 108, Lel: 16, Lr: .97, om: 12, beg: -10, Ryum: 0, Lyum: 0, Rbbu: -60, Lbbu: -60 }], [1.22, { seg: -15, Raz: 112, Rel: 17, Laz: 112, Lel: 17 }],
      [1.46, { py: -3.8, pz: 1.6, peg: 8, seg: 27, Raz: -25, Rel: -3, Rr: .93, Laz: -25, Lel: -3, Lr: .93, om: 2, beg: 0 }], [1.75, { py: -4.4, seg: 31, Raz: -25, Rel: -8, Laz: -25, Lel: -8 }], [2.25, { seg: 30, Raz: -6, Rel: -34, Laz: -6, Lel: -34, Rbbu: 0, Lbbu: 0 }]] },
    nefes: { sure: 5.8, at: 1.42, a: [
      [.55, { py: -2.6, seg: 8, cene: .15, Raz: 70, Rel: -48, Laz: 70, Lel: -48, om: 10 }], [1.12, { py: -1.4, pz: -1.8, peg: -6, seg: -16, beg: -20, cene: .32, Raz: 112, Rel: -36, Rr: .9, Laz: 112, Lel: -36, Lr: .9, om: 15, Ryum: .7, Lyum: .7 }], [1.28, { seg: -18, beg: -22 }],
      [1.50, { py: -4.4, pz: 1.8, peg: 10, seg: 38, beg: -3, cene: 1, Raz: 72, Rel: -52, Rr: .9, Laz: 72, Lel: -52, Lr: .9, om: 4, bak: 1, Ryum: 1, Lyum: 1 }], [2.4, { py: -4.8, seg: 40, cene: .92 }], [4.45, { py: -4.6, seg: 39, cene: 1, beg: -3 }], [4.75, { cene: .25, seg: 34 }]] },
    gurz: { sure: 3.9, at: 1.74, a: [ // kopardığı kuleyi başının üstünden indirir
      [.55, { py: -3.6, seg: 16, sdon: 22, Raz: 60, Rel: 10, Rr: .8, Ryum: 1, Laz: 30, Lel: -30 }], [1.20, { py: -1.2, pz: -2, peg: -8, seg: -18, sdon: 24, Raz: 48, Rel: 82, Rr: .86, Rbeg: -26, Laz: 12, Lel: 12, Lr: .92, om: 14, bak: .8 }], [1.48, { seg: -20, Rel: 86, Rbeg: -30 }],
      [1.74, { py: -5.6, pz: 3.2, peg: 18, seg: 50, sdon: -8, Raz: 6, Rel: -14, Rr: 1, Rbeg: 14, Laz: 74, Lel: -44 }], [1.98, { py: -7.4, seg: 60, sdon: -14, Raz: 2, Rel: -40, Rr: .98 }], [2.6, { py: -7, seg: 56, Rel: -42 }]] },
    gurzyan: { sure: 3.5, at: 1.40, a: [
      [.55, { py: -3.4, sdon: 34, pdon: 10, seg: 16, Raz: 100, Rel: -6, Rr: .88, Ryum: 1 }], [1.12, { py: -4.6, pz: -1.6, sdon: 56, pdon: 24, seg: 10, Raz: 132, Rel: 8, Rr: .92, Rbeg: -20, Laz: 14, Lel: -30, om: 8 }], [1.32, { sdon: 60, Raz: 136 }],
      [1.54, { sdon: 18, pdon: 4, pz: 1.6, Raz: 72, Rel: 0, Rr: 1 }], [1.74, { sdon: -26, pdon: -12, pz: 2.6, seg: 30, Raz: 10, Rel: 0, Rr: 1, Rbeg: 8 }], [1.98, { sdon: -60, pdon: -22, seg: 36, Raz: -44, Rel: -6, Laz: 96, Lel: -28 }], [2.4, { sdon: -64, Raz: -54, Rel: -26, Rr: .92 }]] },
    diz: { sure: 3.4, at: 1.0, a: [ // yaralanınca bir dizine düşer, soluklanır, kükreyerek doğrulur
      [.32, { py: -4, seg: 8, sdon: 14, syat: 8, beg: 16, Raz: 60, Rel: -20 }], [.80, { py: -8.4, pz: 1.0, peg: 16, seg: 44, sdon: 8, Rdz: -7.6, Rdy: 1.5, Rdeg: 58, Raz: 24, Rel: -72, Rr: .96, Rkat: 1, Ryum: 1, Laz: 34, Lel: -42, Lr: .7, Lyum: .6, bak: .2, beg: 22, cene: .3 }], [1.75, { py: -8.8, peg: 18, seg: 50, Rkat: 1, beg: 24, bak: .2, Rdz: -7.6, Rdy: 1.5, Rdeg: 58 }],
      [2.15, { py: -7, seg: 34, beg: -6, bak: 1, cene: .5, Rkat: .6, Rdz: -6, Rdy: 1.8, Rdeg: 40 }], [2.62, { py: -2.2, pz: 0, peg: -4, seg: -14, beg: -24, cene: 1, Rkat: 0, Rdz: 0, Rdy: 0, Rdeg: 0, Raz: 96, Rel: -10, Rr: .95, Laz: 96, Lel: -10, Lr: .95, om: 14, Ryum: 1, Lyum: 1 }], [3.0, { seg: -10, beg: -20, cene: .9 }]] },
    sok: { sure: 4.2, at: 2.55, a: [ // kuleyi iki eliyle kavrar, burar, kökünden söker
      [.60, { py: -4, seg: 24, Raz: -18, Rel: -14, Rr: .95, Ryum: .1, Laz: -18, Lel: -26, Lr: .95, Lyum: .1, bak: .6 }], [.95, { py: -4.6, pz: 1.6, seg: 28, Ryum: .8, Lyum: .8 }], [1.45, { sdon: 16, syat: 6, py: -5.4 }], [1.95, { sdon: -18, syat: -7, py: -5.8, seg: 32 }], [2.35, { sdon: 10, py: -6.6, seg: 34 }],
      [2.70, { py: -2.4, pz: -1.4, peg: -5, seg: -8, sdon: 26, syat: 0, Raz: 34, Rel: 26, Rr: .9, Ryum: 1, Laz: 50, Lel: -8, Lr: .85, Lyum: .2, om: 10 }], [3.20, { seg: -14, Raz: 44, Rel: 62, Rr: .88, beg: -20, cene: 1, Laz: 96, Lel: -14 }]] },
    irkil: { sure: 1.5, at: 0, a: [[.12, { seg: 6, syat: 12, sdon: 16, py: -3.2, beg: 14, cene: .55, Raz: 70, Rel: -30 }], [.42, { seg: 40, syat: 5, sdon: 9, py: -5, beg: 18, cene: .4, Raz: 12, Rel: -8, Rr: .62, Ryum: .8 }], [.95, { seg: 36, sdon: 4, py: -4, Raz: 14, Rel: -14, Rr: .66 }]] },
    uyku: { sure: .1, kal: 1, a: [[.1, { gom: -21, py: -8.2, pz: 0, peg: -13, seg: 14, beg: 14, bak: 0, cene: 0, Raz: 26, Rel: -58, Rr: .7, Ryum: .8, Laz: 26, Lel: -58, Lr: .7, Lyum: .8, Rdz: 4, Ldz: 4 }]] },
    // yamaç titrer, iki ışık açılır, omuzlar yorganı yarar, eller karın içinden çıkıp yere basar, gövde yükselir, dikilir, kükrer
    uyan: { sure: 10.4, at: 9.4, a: [
      [1.7, { gom: -21, beg: 14, bak: 0, seg: 14 }], [2.25, { gom: -20.2, beg: -2, bak: .5, seg: 9, cene: .22, om: 10 }], [2.98, { gom: -18.2, seg: 20, peg: -4, beg: -8, bak: .8, om: 16, cene: .1, Raz: 26, Rel: -56, Rr: .68, Ryum: .8, Laz: 26, Lel: -56, Lr: .68, Lyum: .8 }], [3.45, { gom: -17.4, seg: 22, Raz: 34, Rel: 34, Rr: .92, Ryum: .1, sdon: -10, Laz: 26, Lel: -54, Lr: .68 }],
      [3.95, { gom: -16.6, seg: 34, Raz: 24, Rel: -20, Rr: .94, Rkat: 1, Ryum: 0, sdon: 6, Laz: 40, Lel: 30, Lr: .9, Lyum: .1 }], [4.55, { gom: -15.4, seg: 40, sdon: 0, Rkat: 1, Laz: 24, Lel: -20, Lkat: 1, Lyum: 0, om: 4 }], [5.2, { gom: -13.6, py: -8.4, seg: 46, peg: 8, Rkat: 1, Lkat: 1, beg: -6 }],
      [6.3, { gom: -6.2, py: -8.2, seg: 44, peg: 14, Rkat: 1, Lkat: 1, Rr: 1, Lr: 1, bak: .9 }], [7.0, { gom: -1.6, py: -7.6, seg: 40, peg: 13, Rkat: .4, Lkat: .4, Rdz: 0, Ldz: 0 }], [7.6, { gom: 0, py: -5.4, seg: 28, peg: 8, Rkat: 0, Lkat: 0, Raz: 44, Rel: -50, Laz: 44, Lel: -50, bak: .7 }],
      [8.35, { py: -1.6, seg: 2, peg: -2, Raz: 70, Rel: -30, Laz: 70, Lel: -30, om: 8, beg: -8 }], [8.85, { py: -1.2, pz: -1.4, seg: -15, peg: -6, beg: -26, cene: .35, Raz: 104, Rel: -12, Rr: .95, Laz: 104, Lel: -12, Lr: .95, Ryum: .3, Lyum: .3, om: 16 }], [9.2, { py: -2.4, pz: .8, seg: 8, beg: -22, cene: 1, Raz: 96, Rel: -26, Laz: 96, Lel: -26, Ryum: 1, Lyum: 1 }], [9.95, { py: -2.6, seg: 12, beg: -16, cene: .9 }]] },
    // sendeler, gözü titrer, iki dizine çöker, son kez bakar; ağır ağır, giderek hızlanarak surun üstüne devrilir
    dus: { sure: 9.6, at: 6.05, kal: 1, a: [
      [.40, { py: -2, pz: -2.4, seg: -10, sdon: 20, syat: 8, beg: 20, cene: .6, Raz: 100, Rel: 10, Laz: 80, Lel: -10, Ryum: 0, Lyum: 0 }], [1.05, { py: -3.4, pz: -1, seg: 24, sdon: -10, syat: -6, beg: 24, Raz: 40, Rel: -40, Laz: 24, Lel: -10, Lr: .6 }], [1.75, { py: -3.6, seg: 18, sdon: 6, bak: .5, beg: 6 }],
      [2.35, { py: -8.2, pz: 1.4, peg: 6, seg: 26, sdon: 2, syat: 0, Rdz: -7, Rdy: 1.5, Rdeg: 56, Ldz: -7, Ldy: 1.5, Ldeg: 56, Raz: 46, Rel: -66, Laz: 46, Lel: -66, Rr: .95, Lr: .95, beg: 10, cene: .3 }], [2.60, { py: -9, seg: 34, beg: 18 }], [3.45, { py: -8.6, seg: 16, peg: 3, bak: 1, beg: -8, cene: .12 }], [4.25, { py: -8.6, seg: 14, peg: 6, bak: .8, beg: 2 }],
      [4.95, { py: -8.8, pz: 3, peg: 20, seg: 16, bak: .2, beg: 6, Raz: 40, Rel: -40, Laz: 48, Lel: -46 }], [5.45, { py: -9, pz: 5.4, peg: 38, seg: 18, bak: 0, Raz: 30, Rel: -8, Laz: 44, Lel: -14, Ryum: 0, Lyum: 0 }], [5.80, { py: -9.3, pz: 7.6, peg: 58, seg: 18, Raz: 36, Rel: 6, Laz: 52, Lel: 2, Rdz: -10, Ldz: -9.4 }],
      [6.05, { py: -9.8, pz: 9, peg: 75, seg: 14, sdon: 6, Raz: 48, Rel: 4, Rr: .94, Laz: 64, Lel: 0, Lr: .9, beg: -10, bdon: 24, Rdz: -12.6, Rdy: 1.2, Rdeg: 76, Ldz: -11.8, Ldy: 1.2, Ldeg: 76, cene: .2, bak: 0 }], [6.28, { py: -9.2, peg: 71, seg: 11 }], [6.6, { py: -9.9, peg: 74, seg: 15, Rel: -4, Lel: -8 }], [9.6, { py: -10.2, peg: 74.5, seg: 16, Rel: -6, Lel: -10, beg: -8, bdon: 27, Ryum: .3, Lyum: .3 }]] },
  };
  // anahtarları kanal kanal, eğimleriyle hazırla: tepe ve dip noktalarda durur, arada akar
  for (const ad in EYLEM) { const e = EYLEM[ad], K = e.k = []; for (let c = 0; c < NC; c++) { const T = [], V = []; for (const [t, o] of e.a) if (o[KN[c]] !== undefined) { T.push(t); V.push(deg(KN[c], o[KN[c]])); } if (!T.length) { K.push(null); continue; } if (!e.kal && T[T.length - 1] < e.sure) { T.push(e.sure); V.push(D0[c]); } K.push({ t: Float64Array.from(T), v: Float64Array.from(V), m: new Float64Array(T.length) }); } }
  const egimler = (k, t0, v0) => { const n = k.t.length; for (let i = 0; i < n; i++) { const ta = i ? k.t[i - 1] : t0, va = i ? k.v[i - 1] : v0; if (i === n - 1) { k.m[i] = 0; continue; } const d0 = (k.v[i] - va) / Math.max(k.t[i] - ta, 1e-3), d1 = (k.v[i + 1] - k.v[i]) / (k.t[i + 1] - k.t[i]); k.m[i] = d0 * d1 <= 0 ? 0 : 2 * d0 * d1 / (d0 + d1); } };
  const oku = (k, t, v0) => { const n = k.t.length; if (t >= k.t[n - 1]) return k.v[n - 1]; let i = 0; while (k.t[i] < t) i++; const ta = i ? k.t[i - 1] : 0, va = i ? k.v[i - 1] : v0, ma = i ? k.m[i - 1] : 0, L = k.t[i] - ta, u = (t - ta) / L, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * L * ma + (3 * u2 - 2 * u3) * k.v[i] + (u3 - u2) * L * k.m[i]; };
  AD.EYLEM = EYLEM;
