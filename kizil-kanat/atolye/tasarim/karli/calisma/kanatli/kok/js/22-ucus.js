/* Uçuş: ejderhanın fiziği. Ağır ama hemen karşılık veren uçuş; su yastığı, uçuş yardımı, sürtünen temas, takla, asılı kalma, sınır rüzgârı, düşüş, tünek (bayrak arkasında).
   KK.Oyuncu (O) HERKES OKUR
     p (THREE.Vector3) ağırlık merkezi, v gerçek hız m/sn, q (THREE.Quaternion) gövde duruşu, yon, yunus (+ yukarı), yatis (+ sağ), hiz, donus (rad/sn, + sağ), e: ejderha (20-ejder.js)
     durum: 'ucus' | 'dusus' | 'tunek' | 'film';  fren 0-1 (asılı kalma payı)  itis 0-1 (HIZ payı)  siyir 0-1 (suyu sıyırma)  dalis 0-1  yer: altındaki yüzeye uzaklık, altSu: altı su mu
     takla: -1..1 (0 = yok; dönerken vurulmaz)  taklaDolum 0-1  temas 0-1 (sürtünme)  tunek: konulan nokta ya da null
     can, azami, kor, top... savaş çekirdeğinindir (30-savas.js)
   KK.Ucus (U)
     kur({ renk })  ejderhayı doğurur, girdi + uçuş + kamera sistemlerini ana döngüye bir kez ekler (KK.Ejder.yukle() bitmiş olmalı)
     koy(x, y, z, yon, hiz)  oraya yerleştir (doğuş, bölüm başı); kamera kesilir.   it(x, y, z) savur (m/sn, söner)   dus() can bitti: düşüş; koy() ya da 'dogdu' olayı bitirir
     film(f)  f(dt, O, d) her adım ejderhayı kendisi yürütür (O.p, O.yon, O.yunus, O.yatis, O.hiz, d.*); film(null): kaldığı hız ve yönden uçuş sürer, kare atlamaz
     yurut({ x, y, z, hiz })  kendi kendine o noktaya uçar (film ve sınır için), null bırakır       tunekler: [{ x, y, z, yon }]  TUNEK: true olunca DUR ile konulur
   OLAYLAR (KK.on)  'siyir' {acik, sure}  'sicradi' {guc, x, z}  'surttu' {guc, x, y, z}  'takla' {yan}  'hizlandi' (HIZ 0,17 sn basılı kalınca)  'sinir'  'kondu' {t}  'havalandi' */
(function (KK) {
  'use strict';
  const M = KK.M, T = THREE, D2 = Math.PI / 180, PI = Math.PI, { sin, cos, abs, min, max, sqrt, exp, asin, atan2 } = Math, { clamp, lerp, smooth, damp } = M;

  /* ==================== AYAR TABLOSU (açılar derece, süreler sn, hızlar m/sn) ==================== */
  const A = {
    hiz: { seyir: 26, hizli: 52, azami: 78, tirman: 8, viraj: 2.2, siyir: .10, yuklu: .92, asili: 0 },
    // hız değişiminin süresi (üstel) ve en büyük ivme
    ivme: { hizlan: .43, yavas: 1.12, dalis: 3.1, kalk: .66, fren: .44, enCok: 38, enCokFren: 52, cekim: 22 },
    donus: { hiz: [0, 7, 22, 26, 52, 78], rad: [1.7, 1.7, 1.0, .94, .72, .60], asili: 1.7, hemen: .36, hemenHz: 13 }, // hemen: yatışı beklemeden gelen dönüş payı
    yatis: { azami: 62, asili: 15, hz: 7.0 },
    yunus: { yukari: 50, asagi: 65, hz: 6.2, yardimHz: 9.5, asili: 10, azami: 62 },
    yol: [.105, .17],                       // hızın burnu izleme süresi: seyirde, 78 m/sn'de
    asili: { dusey: 10, sure: .26, ac: 5.2, kapa: 3.2 },
    su: { alt: 1.45, orta: 1.85, yakin: 3.3, tutun: 5.5, sert: .50, yumusak: 1.35, sicra: 9.5 }, // sıyırma yüksekliği (çubuk aşağıda, ortada); sert: çubukla bastırılan dalışta yastığın gücü
    kara: { pay: 4.7, orman: 15, asili: 8.4, guc: 1.2, govde: 2.5, bas: 1.15 }, // yerden pay, ağaçların tepesi, asılı kalırken pay (gövde dik, kuyruk sarkar); gövde ve baş küresi (m)
    yardim: { sure: 1.4, sureHizli: 1.85, bas: .98, son: .46, yan: 11.5, yanHiz: 7.5, genis: 3.8, tavan: 58, uzat: 1.4 }, // uzat: kaçış adaylarına bu kat ileri bakılır (bir engelden kaçarken arkasındakine sapmasın)
    takla: { sure: .55, yol: 14, asiliYol: 11, bekle: 1.2, guvenli: .5 },
    itme: 2.9,                              // savrulmanın sönmesi (1/sn)
    sinir: { ic: 1830, dis: 1960, duvar: 2020, tavan: 650 },
    olum: { cekim: 15, sure: 2.5 },
    tunek: { yer: 3.1, ara: 62, hiz: 40, sure: 1.9 },
  };

  const O = KK.Oyuncu = Object.assign(KK.Oyuncu || {}, { p: new T.Vector3(0, 60, 0), v: new T.Vector3(0, 0, -26), q: new T.Quaternion(), yon: 0, yunus: 0, yatis: 0, hiz: 26, donus: 0, durum: 'ucus', fren: 0, itis: 0, siyir: 0, dalis: 0, yer: 60, altSu: true, takla: 0, taklaDolum: 1, temas: 0, tunek: null, olu: false, can: 100, azami: 100, kor: 1, top: 3, e: null });
  const U = KK.Ucus = { AYAR: A, TUNEK: false, tunekler: [], kuruldu: false, tani: null };
  const p = O.p;

  /* ==================== durum sayıları ==================== */
  const S = {
    om: 0, hx: 0, ya: 0, yaV: 0, yu: 0, yuV: 0, hz: 26, f: 0, b: 0, vx: 0, vy: 0, vz: -26, ix: 0, iy: 0, iz: 0, basT: 0, t: 0,
    su: 0, suT: 0, siyirT: 0, sek: 0, sekS: 0, sekV: 0, itki: .2, taT: -1, taY: 0, taB: 0, taSon: 1, temT: 0, temB: -9, nisD: 0, hasB: 0, sik: 0, kac: 0, dar: 0, rx: 0, ry: 0, rz: 0, nx: 0, ny: 1, nz: 0, sinT: -9,
    yk: 0, yom: 0, yth: 0, yfr: 0, kIx: 0, kEn: 1e9, kOm: 0, kTh: 0, kTv: 0, kTvY: 0, kTr: 0, yanS: 1, kTaraf: 0, dR: 99, dL: 99, gR: 14, gL: 14, gec: 0, gecT: 0, yanV: 0, tb: 99, pv: 0, gv: 0, kay: false, kn: [0, 1, 0], ol: 0, olYer: false, gvT: 0, gx: 0, gy: 60, gz: 0, gyon: 0,
    kon: 0, tuT: 0, tuS: 0, kalk: 0, ux: 0, uy: 0, uz: 0, hizV: 0, film: null, yurut: null, ses: 0, kuT: 0, kuS: -9,
  };
  const S0 = Object.assign({}, S); // koy() her şeyi buradan sıfırlar
  const guc = ad => KK.guc ? KK.guc(ad) || 1 : 1, egri = x => x * (.5 + .5 * x * x); // çubuğun ortası yumuşak
  const tablo = (X, Y, x) => { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x < X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); return Y[Y.length - 1]; };
  // kritik sönümlü yay (kesin çözüm, her adım boyunda kararlı): S[a] konum, S[b] hız
  const yay = (a, b, h, w, dt) => { const d = S[a] - h, e = exp(-w * dt), k = (S[b] + w * d) * dt; S[a] = h + (d + k) * e; S[b] = (S[b] - w * k) * e; };
  const ses = (ad, x, y, z, g, perde) => { SP.x = x; SP.y = y; SP.z = z; SP.guc = g; SP.perde = perde || 1; KK.Ses.cal(ad, SP); }, SP = { x: 0, y: 0, z: 0, guc: 1, perde: 1 };
  const salla = (g, x, y, z) => { if (KK.Kamera && KK.Kamera.salla) KK.Kamera.salla(g, x, y, z); };
  const toz = (x, y, z, r) => { const m = KK.Arazi.ad; KK.Efekt.toz(x, y, z, r, m === 'karli' ? 'kar' : m === 'kul' ? 'kul' : 'tas'); };
  const EV = { acik: false, sure: 0, guc: 0, x: 0, y: 0, z: 0, yan: 0, t: null };

  /* ==================== dünya ==================== */
  const kara = (x, z) => KK.Arazi.yuk(x, z);
  const itis = { x: 0, y: 0, z: 0 };
  // ormanın tepesi (yerden, metre): yardım açıkken ağaçların arasına değil üstüne süzülünür
  const tac = U.tac = (x, z) => { const f = KK.Arazi.orman; if (!f) return 0; const o = (f(x - 3, z - 3) + f(x + 3, z - 3) + f(x - 3, z + 3) + f(x + 3, z + 3)) * .25; return o < .1 ? 0 : A.kara.orman * smooth(.1, .5, o); };
  // küre dağın içindeyse dışarı: çevrede sekiz yön (dik yamaç yana iter), sonra alttan
  const RX = [1, .7071, 0, -.7071, -1, -.7071, 0, .7071], RZ = [0, .7071, 1, .7071, 0, -.7071, -1, -.7071];
  function araziIt(q, r) {
    let var1 = false; for (let k = 0; k < 3; k++) {
      const h = kara(q.x, q.z); let ax = 0, az = 0, en = 0; if (h < q.y) for (let i = 0; i < 8; i++) { if (kara(q.x + RX[i] * r, q.z + RZ[i] * r) <= q.y) continue; let a = 0, b = r; for (let j = 0; j < 5; j++) { const m = (a + b) / 2; if (kara(q.x + RX[i] * m, q.z + RZ[i] * m) > q.y) b = m; else a = m; } const c = r - a; ax -= RX[i] * c; az -= RZ[i] * c; if (c > en) en = c; }
      if (en > .1) { const l = sqrt(ax * ax + az * az); if (l > 1e-4) { q.x += ax / l * en; q.z += az / l * en; var1 = true; } } else en = 0;
      const y = kara(q.x, q.z) + r * .96; if (q.y < y) { q.y += min(y - q.y, .9); var1 = true; } else if (!en) break; }
    return var1; }
  // küreyi dağdan, kayalardan, yapılardan ve gemilerden çıkar; bir şeye değdiyse true
  function cikar(q, r) {
    let var1 = araziIt(q, r); for (let k = 0; k < 3; k++) { let bu = false;
      itis.x = itis.y = itis.z = 0; if (KK.Arazi.carp(q, r, itis) && itis.x * itis.x + itis.y * itis.y + itis.z * itis.z > 1e-8) { q.x += itis.x; q.y += itis.y; q.z += itis.z; bu = true; }
      itis.x = itis.y = itis.z = 0; if (KK.Yapi.carp(q, r, itis) && itis.x * itis.x + itis.y * itis.y + itis.z * itis.z > 1e-8) { q.x += itis.x; q.y += itis.y; q.z += itis.z; bu = true; }
      if (KK.Arac && KK.Arac.carp) { itis.x = itis.y = itis.z = 0; if (KK.Arac.carp(q, r, itis) && itis.x * itis.x + itis.y * itis.y + itis.z * itis.z > 1e-8) { q.x += itis.x; q.y += itis.y; q.z += itis.z; bu = true; } } // gemi, kayık
      if (!bu) break; var1 = true; }
    return var1; }
  // dağ, kaya, yapı, gemi: ışının ilk değdiği uzaklık, yoksa -1 (kamera da bunu kullanır)
  const isin = (ox, oy, oz, dx, dy, dz, u) => { let e = -1; const a = KK.Arazi.isin(ox, oy, oz, dx, dy, dz, u); if (a >= 0) e = a; let y = KK.Yapi.isin(ox, oy, oz, dx, dy, dz, e >= 0 ? e : u); if (y && (e < 0 || y.uz < e)) e = y.uz; if (KK.Arac && KK.Arac.isin) { y = KK.Arac.isin(ox, oy, oz, dx, dy, dz, e >= 0 ? e : u); if (y && (e < 0 || y.uz < e)) e = y.uz; } return e; }; U.isin = isin;

  /* ==================== ileri bakış ==================== */
  /* Yer ve su: yol boyunca örnekler alınır, "şimdi toparlanmaya başlasam yeter mi" diye bakılır; dönen: şu an gereken en az düşey hız. Suya bilerek bastırılan dalışta yastık zayıftır: büyük sıçrama */
  const NT = 11; let gereken = 0;
  function tabanBak(yrd, bas) {
    const T0 = lerp(A.yardim.sure, A.yardim.sureHizli, smooth(30, 78, S.hz)), hs = max(S.hz * cos(S.yu * .5), 3) * (1 - .75 * S.f), hv = max(S.hz, 9), gec = .13 + .05 * smooth(40, 78, S.hz), om = S.om; let x = p.x, z = p.z, ps = O.yon, on = 0, en = -1e9;
    const yat = abs(sin(S.ya)), agac = yrd ? 1 - .8 * smooth(.45, .95, -bas) : 0, cSu = lerp(lerp(A.su.orta, A.su.alt, smooth(.1, .5, -bas)) + 4.2 * max(0, yat - .2), A.kara.asili - .8, S.f), aSu = hv * lerp(A.su.yumusak, A.su.sert, smooth(.45, .9, -bas) * smooth(-.35, -.7, S.yu)), aKa = hv * A.kara.guc, cKa = lerp(yrd ? A.kara.pay : 3, A.kara.asili, S.f);
    const dam = yrd && KK.Yapi.zemin; // surun, kulenin üstü de yer sayılır
    for (let i = 1; i <= NT; i++) {
      const t = T0 * Math.pow(i / NT, 1.3), d = t - on; on = t; ps += om * d; x += sin(ps) * hs * d; z -= cos(ps) * hs * d; let k = kara(x, z); if (dam && p.y - k < 90) k = max(k, KK.Yapi.zemin(x, z, p.y - 1)); let F, a; if (k < S.su - .15) { F = S.su + cSu; a = aSu; } else { if (!yrd && t > .45) continue; F = k + cKa + (agac > 0 ? tac(x, z) * agac : 0); a = aKa; }
      const tt = max(0, t - gec), g = (F - p.y - .5 * a * tt * tt), v = g / (g > 0 ? max(t, .3) : t); if (v > en) en = v; }
    gereken = en; return en; }

  /* Duvar, kule, kaya, kemer: gidilecek yol eğrisi taranır. Kapalıysa yakın yollar denenir, oyuncunun istediğine en yakın açık yol seçilir: önünde geçit varsa ona az, düz duvarda çok bükülür */
  const ku = { x: 0, y: 0, z: 0 };
  // hızın burundan geri kalan açıları (S.pv, S.gv) adımda bir hesaplanır; süreler gerçek uçuşa uyduruldu (1,4 sn sonrası ~1 m içinde tutar)
  function yolBasi() { const n = sqrt(S.nx * S.nx + S.ny * S.ny + S.nz * S.nz); S.kay = S.t - S.temB < .3 && n > .3; if (S.kay) { S.kn[0] = S.nx / n; S.kn[1] = S.ny / n; S.kn[2] = S.nz / n; } const y = sqrt(S.vx * S.vx + S.vz * S.vz); if (y < 4) { S.pv = 0; S.gv = S.yu; return; } S.pv = M.angDiff(O.yon, atan2(S.vx, -S.vz)); S.gv = atan2(S.vy, y); }
  function yolBak(om, th, T0, genis, NY) { // -> ilk çarpma anı (sn) ya da T0
    let x = p.x, y = p.y, z = p.z, ps = O.yon, pv = ps + S.pv, o = S.om, g = S.yu, gv = S.gv, ax = x, ay = y, az = z, at = 0, sa = sin(pv), ca = cos(pv); const h = max(S.hz, 10), d = T0 / NY, kO = 1 - exp(-d / .28), kG = 1 - exp(-d / .34), kV = 1 - exp(-d / .22); const kay = S.kay; if (kay) { ax = x += S.kn[0] * 1.3; ay = y += S.kn[1] * 1.3; az = z += S.kn[2] * 1.3; } // sürtünürken yol da duvar boyunca kayar, burun dışarı dönünce ayrılır; yarı yolda hâlâ duvara bastıran yol kapalı sayılır
    for (let i = 1; i <= NY; i++) {
      o += (om - o) * kO; g += (th - g) * kG; ps += o * d; pv += (ps - pv) * kV; gv += (g - gv) * kV; const cg = cos(gv), sg = sin(gv), sp = sin(pv), cp = cos(pv), c = cg * h * d; let mx = sp * c, my = sg * h * d, mz = -cp * c; if (kay) { const q = mx * S.kn[0] + my * S.kn[1] + mz * S.kn[2]; if (q < 0) { if (i > NY * .5) return d * (i - .5); mx -= q * S.kn[0]; my -= q * S.kn[1]; mz -= q * S.kn[2]; } } x += mx; y += my; z += mz;
      const k = kara(x, z); if (y < S.su + 1.4 && k < S.su) y = S.su + 1.4; if (y < k + 2.8) return max(.02, d * (i - .5));
      // külah, mazgal gibi ince uçları ışın kaçırır: örnek noktalarda küre. Şu an değdiği yerden uzaklaşan yol açık sayılır
      ku.x = x; ku.y = y - .3; ku.z = z; itis.x = itis.y = itis.z = 0; if (KK.Yapi.carp(ku, 3.1, itis) && !(d * i < .5 && itis.x * sp * cg + itis.y * sg - itis.z * cp * cg > .25 * sqrt(itis.x * itis.x + itis.y * itis.y + itis.z * itis.z))) return max(.02, d * (i - .5));
      if (i % 4) continue; let dx = x - ax, dy = y - ay, dz = z - az; const L = sqrt(dx * dx + dy * dy + dz * dz);
      if (L > .1) { dx /= L; dy /= L; dz /= L; let u = isin(ax, ay - 2, az, dx, dy, dz, L + 3); if (at === 0 && u >= 0 && u < .06) u = -1; // duvara yaslanmışken ışın duvarın içinden başlar: o ışın sayılmaz, küreler karar verir
        for (let s = -1; s < 2; s += 2) { const q = isin(ax + ca * s * genis, ay + .8, az + sa * s * genis, dx, dy, dz, L + 2.2); if (q >= 0 && (u < 0 || q < u) && !(at === 0 && q < .06)) u = q; } if (u >= 0) return max(.02, at + max(0, u - 2.5) / h); }
      ax = x; ay = y; az = z; at = d * i; sa = sp; ca = cp; }
    return T0; }
  const ADAY = [[.28, 0], [-.28, 0], [.6, 0], [-.6, 0], [0, .42], [1.1, 0], [-1.1, 0], [.55, .42], [-.55, .42], [0, .85], [1.25, .5], [-1.25, .5], [2, 0], [-2, 0], [0, -.32], [.4, -.25], [-.4, -.25]];
  function duvarBak(dt, om, th, omA) {
    yolBasi(); const T0 = lerp(A.yardim.sure, A.yardim.sureHizli, smooth(30, 78, S.hz)), T1 = T0 * A.yardim.uzat, t0 = yolBak(om, th, T0, A.yardim.genis, 12); S.tb = t0;
    if (t0 >= T0) { S.kEn = 1e9; S.kIx = 0; S.kTv = 0; S.yk = damp(S.yk, 0, 5, dt); S.yfr = damp(S.yfr, 0, 5, dt); if (S.yk < .02) S.kTaraf = 0; return; }
    // adımda beş aday; dört adımda tur biter, en iyisi seçilir. İlk turda beklemeden hepsine bakılır
    const hepsi = !S.kTv, n = hepsi ? ADAY.length : 5; let bit = false; for (let i = 0; i < n; i++) { const a = ADAY[S.kIx], o = clamp(om + a[0] * omA, -1.35 * omA, 1.35 * omA), g = clamp(th + a[1], -.9, A.yardim.tavan * D2), t = yolBak(o, g, T1, A.yardim.genis, 16), tr = a[0] > 0 ? 1 : a[0] < 0 ? -1 : 0, m = abs(a[0]) + abs(a[1]) * 1.5 + (T1 - t) / T1 * 7 + (S.kTaraf && tr && tr !== S.kTaraf ? 1 : 0); if (m < S.kEn) { S.kEn = m; S.kOm = o; S.kTh = g; S.kTvY = t; S.kTr = tr; } if (++S.kIx >= ADAY.length) { S.kIx = 0; bit = true; } }
    if (bit) { S.yom = S.kOm; S.yth = S.kTh; S.kTv = S.kTvY; S.kTaraf = S.kTr || S.kTaraf; S.kEn = 1e9; }
    const ac = smooth(A.yardim.bas * T0, A.yardim.son * T0, t0); S.yk = damp(S.yk, ac, 14, dt); S.yfr = damp(S.yfr, smooth(1.2, .6, S.kTv || t0) * smooth(1.1, .6, t0) * .9, 12, dt); // hiçbir yol açık değilse kanat açıp yavaşlar
  }
  // kanat payı: yandaki duvardan usulca uzaklaş; iki yan da yakınsa (kapı, kemer) ortala
  function yanBak(dt, yrd) {
    const ca = cos(O.yon), sa = sin(O.yon), s = (S.yanS = -S.yanS), ox = p.x + S.vx * .15, oz = p.z + S.vz * .15; let d = 14; for (let u = 4.5; u < 14; u += 3) if (kara(ox + ca * s * u, oz + sa * s * u) > p.y - 1.2) { d = u; break; } const i = isin(ox, p.y, oz, ca * s, 0, sa * s, 14); if (i >= 0 && i < d) d = i;
    if (s > 0) S.dR = d < S.dR ? d : damp(S.dR, d, 8, dt); else S.dL = d < S.dL ? d : damp(S.dL, d, 8, dt); const g = A.yardim.yan, a = clamp((g - S.dL) / (g - 3), 0, 1), b = clamp((g - S.dR) / (g - 3), 0, 1); S.yanV = damp(S.yanV, yrd ? (a - b) * A.yardim.yanHiz : 0, 5, dt);
    // kapı, kemer, iki kule arası: iki yan da kanat açıklığından darsa ejderha kanatlarını toplayıp geçer (0,6 sn önceden bakılır)
    const e = isin(p.x + S.vx * .6, p.y + S.vy * .6, p.z + S.vz * .6, ca * s, 0, sa * s, 14), u = e >= .6 ? e : 14; if (s > 0) S.gR = u < S.gR ? u : damp(S.gR, u, 9, dt); else S.gL = u < S.gL ? u : damp(S.gL, u, 9, dt); S.gecT = max(S.gR, S.gL) < 11.5 ? .6 : max(0, S.gecT - dt); S.gec = damp(S.gec, S.gecT > 0 ? 1 - S.f : 0, S.gecT > 0 ? 12 : 5, dt); } // nokta katının içindeyse (önü duvar) sayılmaz

  /* ==================== uçuş adımı ==================== */
  function ucus(dt) {
    const G = KK.Girdi, yrd = !KK.Ayar || KK.Ayar.yardim !== false, kn = guc('kanat'), yuklu = O.tut ? 1 : 0, H = A.hiz; let gx = G.x, gy = G.y, hizli = G.hiz, fr = G.fren;
    if (S.yurut) { const y = S.yurut, dx = y.x - p.x, dz = y.z - p.z, u = sqrt(dx * dx + dz * dz), f = M.angDiff(O.yon, atan2(dx, -dz)); gx = clamp(f * 1.6, -1, 1); gy = clamp((y.y - p.y) / max(u, 20) * 2.2 - S.yu * .4, -1, 1); hizli = y.hiz > 40; fr = false; }
    // sınır: 1830 m'den sonra karşı rüzgâr, ejderha usulca geri döner
    const r2 = sqrt(p.x * p.x + p.z * p.z), sn = smooth(A.sinir.ic, A.sinir.dis, r2); if (sn > 0) { const f = M.angDiff(O.yon, atan2(-p.x, p.z)); if (abs(f) > .35) gx = lerp(gx, f > 0 ? 1 : -1, min(1, sn * 1.6)); if (sn > .15 && S.t - S.sinT > 9) { S.sinT = S.t; KK.yay('sinir', O); if (KK.Hud.altyazi) KK.Hud.altyazi('Buradan ötesi fırtına. Rüzgâr seni geri çeviriyor.', 3); } }
    // nişan desteği: ateş basılıyken çubuk ortadaysa gövde kilitli hedefe usulca döner; sol başparmak boşken de hedefin yanından geçip gidilmez
    { const h = yrd && G.alev && !S.yurut && KK.Savas.nefes.acik && abs(gx) < .25 ? KK.Savas.hedef : null; let y = 0; if (h) { const dx = h.p.x - p.x, dz = h.p.z - p.z, u = sqrt(dx * dx + dz * dz), d = M.angDiff(O.yon, atan2(dx, -dz)); if (u < 200 && abs(d) < 1.2) y = clamp(d * 1.6, -.6, .6) * smooth(20, 45, u); } S.nisD = damp(S.nisD, y, 5, dt); if (abs(S.nisD) > .002) gx += S.nisD * (1 - min(1, abs(G.x) / .25)); }
    const sx = egri(clamp(gx, -1, 1)), sy = egri(clamp(gy, -1, 1));

    // ---- asılı kalma ve hız ----
    S.f = damp(S.f, fr ? 1 : 0, fr ? A.asili.ac : A.asili.kapa, dt); if (S.f < .002) S.f = 0; const f = S.f; S.b = damp(S.b, hizli && !fr ? 1 : 0, 6, dt); { const b0 = S.basT; S.basT = hizli && !fr ? b0 + dt : 0; if (b0 < .17 && S.basT >= .17) KK.yay('hizlandi', O); } // kısa dokunuş takladır: hızlanma olayı ancak basılı kalınca
    const hizliH = H.hizli * (1 + (kn - 1) * .6), yk = yuklu ? H.yuklu : 1; let hed = (hizli ? hizliH : H.seyir * (1 + (kn - 1) * .25)) * yk * (1 + H.siyir * O.siyir); const sp = sin(S.yu); if (sp > 0) hed -= H.tirman * min(1, sp / .766) * (yuklu ? 1.25 : 1); hed -= H.viraj * O.hizK * abs(S.om) / .95; hed *= 1 - .38 * sn; if (fr) hed = H.asili; else if (S.yfr > .02) hed = lerp(hed, min(hed, 11), S.yfr); if (S.sek > 0) S.sek -= dt;
    const I = A.ivme, ds = smooth(-.05, -.5, sp), fark = hed - S.hz; let a = fr ? fark / I.fren : S.yfr > .1 ? fark / lerp(I.yavas, .3, S.yfr) : fark > 0 ? fark / (S.hz < 20 ? I.kalk : I.hizlan) : fark / lerp(I.yavas, I.dalis, ds); a = clamp(a, -I.enCokFren, I.enCok); if (fark > 0 && O.e && O.e.h) a *= lerp(1, .58 + 1.15 * O.e.h.kanatGuc, smooth(3, 10, fark)); /* güç kanattan gelir: her inişte bir hamle */ if (sp < 0 && !fr) a -= sp * I.cekim * (1 - f); if (a > 0) a *= smooth(H.azami + 1, H.azami - 9, S.hz); const o0 = S.hz; S.hz = clamp(S.hz + a * dt, 0, H.azami); S.hizV = (S.hz - o0) / dt;

    // ---- istenen dönüş ve yunus ----
    const omA = lerp(tablo(A.donus.hiz, A.donus.rad, S.hz), A.donus.asili, f) * (1 + (kn - 1) * .5) * (yuklu ? .9 : 1), Y = A.yunus; let om = sx * omA, th = (sy > 0 ? sy * Y.yukari : sy * Y.asagi) * D2; if (yuklu && th > 0) th *= .88;
    // suyun üstünde çubuk ortadaysa sıyırma yüksekliğinde kalır
    const cSu = p.y - S.su, altSu = O.altSu; if (altSu && abs(gy) < .12 && cSu < A.su.tutun && f < .3) th = asin(clamp((A.su.orta - cSu) * 1.15, -1.8, 1.6) / max(S.hz, 12)); if (S.sek > 0) th = max(th, 9 * D2 * min(1, S.sek * 3));
    const tv = A.sinir.tavan - p.y; if (tv < 130) th = min(th, asin(clamp(tv / 1.6 / max(S.hz, 12), -.6, 1))); // tavan

    // ---- yer ve su: gereken en az düşey hız ----
    let wY = Y.hz; const gv = tabanBak(yrd, gy), ti = O.durum === 'ucus'; if (ti) { const k = gv / max(S.hz, 9), en = Y.azami * D2, dik = k > .95 ? lerp(en, 24 * D2, smooth(.95, 2.2, k)) : asin(clamp(k, -1, .88)); if (th < dik) { const z = clamp((dik - th) * 2.5, 0, 1); th = min(dik, en); wY = lerp(Y.hz, Y.yardimHz, z); } }

    // ---- duvar ve kaya yardımı ----
    if (yrd && f < .7) { duvarBak(dt, om, th, omA); if (S.yk > .01) { om = lerp(om, S.yom, S.yk); th = lerp(th, S.yth, S.yk); wY = lerp(wY, Y.yardimHz, S.yk); } } else { S.yk = damp(S.yk, 0, 6, dt); S.yfr = damp(S.yfr, 0, 6, dt); S.tb = 99; } yanBak(dt, yrd);
    if (S.t - S.temB < .3 && S.nx * S.nx + S.nz * S.nz > .3) { const sa = sin(O.yon), ca = cos(O.yon), ic = S.nz * ca - S.nx * sa, ar = S.nx * ca + S.nz * sa; if (ic > .08) { const yan = ic > .4 && abs(sx) > .2 ? Math.sign(sx) : ar < 0 ? -1 : 1; if (om * yan < 0) om *= smooth(.3, .08, ic); om += yan * omA * .7 * smooth(.2, .7, ic); } } // sürtünürken burun duvarın içine dönmez, onunla paralel kayar; dik girdiyse oyuncunun istediği yana döner
    if (S.kac > 0) { om = 0; th = 8 * D2; }

    // ---- yatış: yere ve suya yakınken kanat ucu gömülmesin ----
    const acik = altSu ? (cSu + 4) / 13 : (O.yer - .6) / 13, enY = min(lerp(A.yatis.azami, A.yatis.asili, max(f, smooth(17, 6, S.hz))) * D2, asin(clamp(acik, .24, .99))), oran = clamp(om / max(omA, .01), -1.25, 1.25); yay('ya', 'yaV', oran * enY, A.yatis.hz, dt);
    // dönüş: bir payı hemen, kalanı yatışla birlikte gelir
    S.hx = damp(S.hx, oran, A.donus.hemenHz, dt); const hm = lerp(A.donus.hemen, 1, max(f, smooth(17, 6, S.hz))); S.om = omA * (hm * S.hx + (1 - hm) * clamp(S.ya / enY, -1.3, 1.3)); O.yon = M.wrap(O.yon + S.om * dt);
    // yunus
    const asY = clamp(sy * Y.asili * D2, -.3, .3); yay('yu', 'yuV', lerp(th, asY, f), wY, dt); const enV = lerp(2.4, 1.7, smooth(40, 78, S.hz)); S.yuV = clamp(S.yuV, -enV, enV); S.yu = clamp(S.yu, -(Y.asagi + 6) * D2, (Y.azami + 6) * D2);

    // ---- yol: hız burnu az geriden izler; ağırlık buradan gelir ----
    const ca = cos(O.yon), sa = sin(O.yon), cb = cos(S.yu), dV = clamp(sy * A.asili.dusey, max(-A.asili.dusey, gv), 99); let hvx = sa * cb * S.hz, hvy = sin(S.yu) * S.hz, hvz = -ca * cb * S.hz; if (f > 0) { hvy = lerp(hvy, max(dV, min(gv, 8)), f); hvx = lerp(hvx, sa * S.hz, f); hvz = lerp(hvz, -ca * S.hz, f); }
    const k = 1 - exp(-dt / lerp(lerp(A.yol[0], A.yol[1], smooth(26, 78, S.hz)), A.asili.sure, f)); S.vx += (hvx - S.vx) * k; S.vy += (hvy - S.vy) * k; S.vz += (hvz - S.vz) * k;
    if (sn > 0 && r2 > 1) { const w = sn * sn * 9 * dt * 3; S.ix -= p.x / r2 * w; S.iz -= p.z / r2 * w; }
    O.itis = S.b * (1 - f); O.fren = max(f, S.yfr * .8);
  }

  /* ==================== takla ==================== */
  let tN = 0; { for (let i = 0; i < 200; i++) tN += sin(PI * Math.pow((i + .5) / 200, .72)) / 200; } // yana atılışın hız eğrisi: başı sert, sonu yumuşak
  function taklaBasla() {
    let y = abs(KK.Girdi.x) > .22 ? Math.sign(KK.Girdi.x) : 0; if (!y) { const L = KK.Savas.tehditler; if (L && L.length) { const q = L[0].p, d = (q.x - p.x) * cos(O.yon) + (q.z - p.z) * sin(O.yon); if (abs(d) > 1) y = d > 0 ? -1 : 1; } if (!y) y = -S.taSon; const a = y > 0 ? S.dR : S.dL, b = y > 0 ? S.dL : S.dR; if (a < 9 && b > a + 2) y = -y; }
    S.taT = 0; S.taY = S.taSon = y; EV.yan = y; KK.yay('takla', EV); ses('kanat_topla', p.x, p.y, p.z, 1.2, 1.1); salla(.12, p.x, p.y, p.z);
  }
  function takla(dt) { // -> bu adımdaki yan hız
    const K = A.takla, bek = K.bekle / guc('kanat'); if (S.taT < 0) { if (S.taB > 0) S.taB -= dt; O.taklaDolum = clamp(1 - S.taB / bek, 0, 1); O.takla = 0; if (S.taB <= 0 && O.durum === 'ucus' && KK.Girdi.vur('takla')) taklaBasla(); if (S.taT < 0) return 0; }
    S.taT += dt; const u = S.taT / K.sure; if (u >= 1) { S.taT = -1; S.taB = bek; O.takla = 0; O.taklaDolum = 0; return 0; } O.takla = S.taY * max(u, .001); O.taklaDolum = 0; return S.taY * lerp(K.yol, K.asiliYol, S.f) / K.sure * sin(PI * Math.pow(u, .72)) / tN; }

  /* ==================== yürütme ve temas ==================== */
  const bs = { x: 0, y: 0, z: 0 };
  function yuru(dt, yan) {
    const ca = cos(O.yon), sa = sin(O.yon), sv = exp(-A.itme * dt), yv = yan + S.yanV; let vx = S.vx + S.ix + ca * yv, vy = S.vy + S.iy, vz = S.vz + S.iz + sa * yv; S.ix *= sv; S.iy *= sv; S.iz *= sv; const x0 = p.x, y0 = p.y, z0 = p.z, V = sqrt(vx * vx + vy * vy + vz * vz), n = clamp(Math.ceil(V * dt / .8), 1, 8), d = dt / n; S.dar = damp(S.dar, S.kac > 0 ? 1 : 0, S.kac > 0 ? 20 : 2.5, dt); const R = A.kara.govde - .7 * S.dar; /* sıkışınca ejderha büzülür, dar aralıktan sıyrılır */ let ix = 0, iy = 0, iz = 0, deg = false;
    for (let i = 0; i < n; i++) {
      const px = p.x, py = p.y, pz = p.z; p.x += vx * d; p.y += vy * d; p.z += vz * d; const ex = p.x, ey = p.y, ez = p.z; let bu = cikar(p, R);
      // baş: önden çarpan önce burnuyla değer
      const kb = S.kon > 0 ? 0 : (1 - .6 * S.f) * (1 - S.dar); if (kb > .1) { const c = cos(S.yu), hx = sa * c * 5.2 * kb, hy = sin(S.yu) * 5.2 * kb + 1.1, hz = -ca * c * 5.2 * kb; bs.x = p.x + hx; bs.y = p.y + hy; bs.z = p.z + hz; if (cikar(bs, A.kara.bas)) { p.x = bs.x - hx; p.y = bs.y - hy; p.z = bs.z - hz; bu = true; cikar(p, R); } }
      // itiş, bu ara adımda girilen yoldan uzun olamaz (kalanı sonraki adımlara): gövde hiç sıçramaz. Merkez yine de yerin altında kaldıysa son iyi yere dön
      if (bu) { let ox = p.x - ex, oy = p.y - ey, oz = p.z - ez; const L = sqrt(ox * ox + oy * oy + oz * oz); const en = V * d * 1.15 + .12; if (L > en) { const s = en / L; p.x = ex + ox * s; p.y = ey + oy * s; p.z = ez + oz * s; } if (p.y < kara(p.x, p.z) + .9) { p.x = px; p.y = max(py, min(kara(px, pz) + .9, py + .3)); p.z = pz; } ox = p.x - ex; oy = p.y - ey; oz = p.z - ez; ix += ox; iy += oy; iz += oz; deg = true; if (L > 1e-4) { const q = 1 / L, nx = ox * q, ny = oy * q, nz = oz * q, vn = vx * nx + vy * ny + vz * nz; if (vn < 0) { vx -= nx * vn; vy -= ny * vn; vz -= nz * vn; } } }
    }
    const L = sqrt(ix * ix + iy * iy + iz * iz); if (deg && L > .003) degdi(dt, ix / L, iy / L, iz / L); else S.temT = 0; O.temas = damp(O.temas, deg ? 1 : 0, deg ? 20 : 5, dt);
    const g = 1 / dt; O.v.set((p.x - x0) * g, (p.y - y0) * g, (p.z - z0) * g);
    // köşeye sıkışma: değerken gerçekten yol alamıyorsa (geriden gelen konuma göre ölçülür; titreyen anlık hıza göre değil) duvardan geri tepilir, burun açığa döner
    const kr = 1 - exp(-dt / .25); S.rx += (p.x - S.rx) * kr; S.ry += (p.y - S.ry) * kr; S.rz += (p.z - S.rz) * kr; const ex = p.x - S.rx, ey = p.y - S.ry, ez = p.z - S.rz; if (O.temas > .3 && S.f < .5 && ex * ex + ey * ey + ez * ez < 1.9) S.sik += dt; else S.sik = max(0, S.sik - dt * 2); if (S.sik > .3 && S.kac <= 0) { S.kac = .9; S.sik = 0; }
    if (S.kac > 0) { S.kac -= dt; S.ix = damp(S.ix, S.nx * 11, 9, dt); S.iz = damp(S.iz, S.nz * 11, 9, dt); S.iy = damp(S.iy, 5 + S.ny * 6, 9, dt); if (abs(S.nx) + abs(S.nz) > .2) { const f = M.angDiff(O.yon, atan2(S.nx, -S.nz)), dn = clamp(f, -3.6 * dt, 3.6 * dt); O.yon = M.wrap(O.yon + dn); } S.hz = min(S.hz, 14); }
  }
  function degdi(dt, nx, ny, nz) {
    const vn = S.vx * nx + S.vy * ny + S.vz * nz, in1 = S.ix * nx + S.iy * ny + S.iz * nz; if (in1 < 0) { S.ix -= nx * in1; S.iy -= ny * in1; S.iz -= nz * in1; } S.nx = damp(S.nx, nx, 14, dt); S.ny = damp(S.ny, ny, 14, dt); S.nz = damp(S.nz, nz, 14, dt); const yeni = S.temT <= 0 && S.t - S.temB > .35, V = sqrt(S.vx * S.vx + S.vy * S.vy + S.vz * S.vz), sert = max(0, -vn); S.temT += dt; S.temB = S.t;
    if (vn < 0) { // duvara giren pay silinir, kalan boyunca kayar; sert vuruşta az geri teper
      const e = 1 + .28 * smooth(12, 34, sert); S.vx -= nx * vn * e; S.vy -= ny * vn * e; S.vz -= nz * vn * e; let hx = S.vx, hy = S.vy, hz = S.vz; const K = sqrt(hx * hx + hy * hy + hz * hz); S.hz = max(min(S.hz, K + 1.5), 7);
      if (K < 9 && abs(ny) < .8) { const ca = cos(O.yon), sa = sin(O.yon), l = sqrt(nx * nx + nz * nz) || 1, tx = -nz / l, tz = nx / l, s = tx * sa - tz * ca + .5 * KK.Girdi.x * (tx * ca + tz * sa) >= 0 ? 1 : -1, w = 1 - K / 9; hx += tx * s * 12 * w + nx * 5 * w; hz += tz * s * 12 * w + nz * 5 * w; hy += 4 * w; }
      // burun kayılan yöne döner: hızı en çok 5 rad/sn
      const yh = sqrt(hx * hx + hz * hz); if (yh > 2) { const h = atan2(hx, -hz), d = clamp(M.angDiff(O.yon, h) * (1 - exp(-13 * dt)), -5 * dt, 5 * dt); O.yon = M.wrap(O.yon + d); const g = atan2(hy, yh), dg = clamp((g - S.yu) * (1 - exp(-11 * dt)), -4 * dt, 4 * dt); if (dg > 0 || ny < .3) { S.yu += dg; if (S.yuV * dg < 0) S.yuV *= .5; } } }
    // görüntü, ses, küçük hasar
    const x = p.x - nx * 2.4, y = p.y - ny * 2.4, z = p.z - nz * 2.4; if (yeni && V > 6) { const g = clamp(sert / 26 + V / 160, .12, 1); EV.guc = g; EV.x = x; EV.y = y; EV.z = z; KK.yay('surttu', EV); ses('carpma', x, y, z, g, 1.05 - g * .2); salla(.16 + g * .5, x, y, z); KK.Efekt.toz(x, y, z, 2 + g * 4); if (V > 40 && sert > 5 && S.t - S.hasB > .9 && KK.Savas.oyuncuVur) { S.hasB = S.t; KK.Savas.oyuncuVur('carpma', x, y, z, nx, ny, nz, clamp((V - 40) / 38, 0, 1) * .8 + clamp(sert / 40, 0, 1) * .5); } }
    S.ses -= dt; if (S.ses <= 0 && V > 9) { S.ses = .045; KK.Efekt.kivilcim(x, y, z, V > 30 ? 5 : 3, V * .35); if (V > 18) salla(.045, x, y, z); }
  }

  // kanat ucu duvarı yalar, alçak uçuş toz kaldırır: hasarsız, yalnız görüntü ve his
  function sinirda(dt) {
    S.kuT -= dt; if (O.durum !== 'ucus' || S.taT >= 0 || S.hz < 14) return; if (abs(S.ya) < .75) for (let s = -1; s < 2; s += 2) { const d = s > 0 ? S.dR : S.dL; if (d > 10.4 || S.kuT > 0) continue; S.kuT = .05; const ca = cos(O.yon) * s, sa = sin(O.yon) * s, x = p.x + ca * d, z = p.z + sa * d, y = p.y + 1; KK.Efekt.kivilcim(x, y, z, 3, S.hz * .3); salla(.02, x, y, z); if (S.t - S.kuS > 1.4) { ses('carpma', x, y, z, .35, 1.35); KK.Efekt.toz(x, y, z, 1.6); } S.kuS = S.t; }
    if (!O.altSu && O.yer < 8.5 && S.hz > 22 && S.kuT <= 0) { S.kuT = .11; toz(p.x - S.vx * .16, p.y - O.yer + .3, p.z - S.vz * .16, 1.2 + (8.5 - O.yer) * .3); } }

  /* ==================== su ==================== */
  function su(dt) {
    const k = kara(p.x, p.z), yak = p.y < 24; if (yak) { const w = KK.Su.yuk(p.x, p.z), w2 = KK.Su.yuk(p.x + S.vx * .2, p.z + S.vz * .2); S.su = damp(S.su, max(w * .55 + w2 * .45, -2.5), 7, dt); } else S.su = damp(S.su, 0, 2, dt); O.altSu = k < S.su - .15; O.yer = p.y - max(k, S.su); const c = p.y - S.su;
    if (O.altSu && O.durum !== 'tunek') {
      if (c < A.su.alt - .15 || c < A.su.alt + .3 && S.vy < -A.su.sicra) { // yüzeye vurdu
        if (S.vy < -A.su.sicra && S.t - S.suT > .5) { const g = clamp((-S.vy - 7) / 42, .12, 1); S.suT = S.t; S.hz *= lerp(.92, .70, smooth(.1, .5, g)); S.iy = max(S.iy, 0); S.sek = S.sekS = .32 + .5 * g; S.sekV = 3.5 + 6 * g; S.yuV = max(S.yuV, 0) + 1.6 * g; EV.guc = g; EV.x = p.x; EV.z = p.z; KK.yay('sicradi', EV); KK.Efekt.sicrat(p.x, p.z, 2.5 + 8 * g, S.vx * .4, S.vz * .4); KK.Su.halka(p.x, p.z, .6 + g); KK.Efekt.damla(.35 + .65 * g); ses(g > .3 ? 'su_buyuk' : 'su_kucuk', p.x, S.su, p.z, .5 + .5 * g, 1.1 - .3 * g); salla(.25 + .55 * g, p.x, p.y, p.z); }
        else if (S.vy < 0 && S.sek <= 0) S.vy *= exp(-22 * dt); p.y += max(0, A.su.alt - c) * (1 - exp(-10 * dt)); if (p.y < S.su + .35) p.y = S.su + .35; }
      if (S.sek > 0 && S.sekS - S.sek < .16) { S.vy = damp(S.vy, S.sekV, 17, dt); S.vx *= exp(-1.1 * dt); S.vz *= exp(-1.1 * dt); } } // suya giren gövde birkaç karede yavaşlar, sonra fırlar
    // sıyırma: pençeler suda
    const s = O.altSu && O.durum === 'ucus' ? smooth(A.su.yakin, 2.3, c) * (1 - S.f) * smooth(9, 18, S.hz) : 0, on = O.siyir > .5; O.siyir = damp(O.siyir, s, s > O.siyir ? 9 : 6, dt); if (O.siyir < .003) O.siyir = 0; const sm = O.siyir > .5; S.siyirT = sm ? (on ? S.siyirT + dt : 0) : 0; if (sm !== on) { EV.acik = sm; EV.sure = S.siyirT; KK.yay('siyir', EV); if (sm) ses('su_kucuk', p.x, S.su, p.z, .6); }
    if (O.altSu && O.durum === 'ucus') { if (O.siyir > .05) { KK.Su.iz(p.x, p.z, S.hz, O.siyir); KK.Efekt.serpinti(p.x, p.z, O.siyir * smooth(10, 45, S.hz) * .8 + O.siyir * .2, S.vx, S.vz); } else if (c < 9 && S.hz > 20) KK.Su.iz(p.x, p.z, S.hz, .28 * smooth(9, 4, c));
      // kanat ucu suyu çizer
      const y = S.ya > 0 ? 1 : -1, sa = sin(O.yon), ca = cos(O.yon), uy = p.y + 1 * cos(S.ya) - 11.2 * abs(sin(S.ya)); if (abs(S.ya) > .15 && uy < S.su + .35 && S.hz > 14) { const q = 11.2 * cos(S.ya) * y; KK.Efekt.serpinti(p.x + ca * q, p.z + sa * q, clamp((S.su + .9 - uy) * .5, .15, .9), S.vx, S.vz); KK.Su.iz(p.x + ca * q, p.z + sa * q, S.hz, .35); } }
  }

  /* ==================== düşüş ==================== */
  function dusus(dt) {
    const s = A.olum; S.ol += dt; const k = exp(-.35 * dt); S.vx = (S.vx + S.ix * dt * 3) * k; S.vz = (S.vz + S.iz * dt * 3) * k; S.vy -= s.cekim * dt; S.vy = max(S.vy, -46); if (!S.olYer) { S.om = damp(S.om, S.taSon * 1.1, 1.6, dt); yay('ya', 'yaV', S.taSon * .75, 2.2, dt); yay('yu', 'yuV', clamp(atan2(S.vy, max(4, sqrt(S.vx * S.vx + S.vz * S.vz))) * .55, -.8, .3), 2.4, dt); } else { S.om = damp(S.om, 0, 3, dt); yay('ya', 'yaV', S.taSon * .22, 3, dt); yay('yu', 'yuV', 0, 3, dt); } O.yon = M.wrap(O.yon + S.om * dt); S.hz = sqrt(S.vx * S.vx + S.vz * S.vz);
    const vy0 = S.vy; yuru(dt, 0); if (O.temas > .5 && S.vy > -3 && !S.olYer && vy0 < -4) { S.olYer = true; toz(p.x, p.y - 2, p.z, 9); ses('carpma', p.x, p.y, p.z, 1, .7); salla(.8, p.x, p.y, p.z); } if (S.olYer) { S.vx *= exp(-2.6 * dt); S.vz *= exp(-2.6 * dt); }
    const w = KK.Su.yuk(p.x, p.z); if (kara(p.x, p.z) < w && p.y < w - .2) { if (!S.olYer) { S.olYer = true; KK.Efekt.sicrat(p.x, p.z, 9, S.vx * .3, S.vz * .3); KK.Su.halka(p.x, p.z, 1.6); KK.Efekt.damla(1); ses('su_buyuk', p.x, w, p.z, 1.2, .75); salla(.8, p.x, p.y, p.z); S.vy *= .12; } S.vy = damp(S.vy, (w - 1.1 - p.y) * 1.5, 6, dt); }
  }
  U.dus = () => { if (O.durum === 'dusus') return; O.durum = 'dusus'; O.tunek = null; S.ol = 0; S.olYer = false; S.taT = -1; O.takla = 0; S.f = 0; S.kac = 0; S.taSon = S.ya < 0 ? -1 : 1; S.film = null; S.yurut = null; };

  /* ==================== tünek (kuleye, kayaya konma) ==================== */
  const TB = { x: 0, y: 0, z: 0, yon: 0 };
  function tunekBul() { if (!U.TUNEK || S.hz > A.tunek.hiz) return null; let e = null, m = A.tunek.ara; for (let i = 0; i < U.tunekler.length; i++) { const t = U.tunekler[i], dx = t.x - p.x, dy = t.y + A.tunek.yer - p.y, dz = t.z - p.z, d = sqrt(dx * dx + dy * dy + dz * dz); if (d < m && dx * sin(O.yon) - dz * cos(O.yon) > -d * .3) { m = d; e = t; } } return e; }
  function konBasla(t) { O.tunek = t; O.durum = 'tunek'; S.kon = 0; S.tuT = 0; TB.x = p.x; TB.y = p.y; TB.z = p.z; S.ux = S.vx; S.uy = S.vy; S.uz = S.vz; const d = sqrt((t.x - p.x) ** 2 + (t.y - p.y) ** 2 + (t.z - p.z) ** 2); S.tuS = clamp(d / 17, .9, 3); S.kalk = 0; S.taT = -1; O.takla = 0; }
  function tunek(dt) {
    const t = O.tunek, G = KK.Girdi, hy = t.y + A.tunek.yer; if (S.tuT < S.tuS) { // yaklaşma: başta kendi hızı, sonda sıfır; tünekten biraz yukarıdan gelir
      S.tuT = min(S.tuS, S.tuT + dt); const u = S.tuT / S.tuS, s = S.tuS, a = 1 - u, h00 = (1 + 2 * u) * a * a, h10 = u * a * a * s, h01 = u * u * (3 - 2 * u), y1 = 16 * u * u * a * a * 2.2, x0 = p.x, y0 = p.y, z0 = p.z; p.x = h00 * TB.x + h10 * S.ux + h01 * t.x; p.y = h00 * TB.y + h10 * S.uy + h01 * hy + y1; p.z = h00 * TB.z + h10 * S.uz + h01 * t.z; const g = 1 / dt; S.vx = (p.x - x0) * g; S.vy = (p.y - y0) * g; S.vz = (p.z - z0) * g; O.v.set(S.vx, S.vy, S.vz); S.hz = sqrt(S.vx * S.vx + S.vz * S.vz);
      const h = t.yon !== undefined ? t.yon : O.yon; O.yon = M.dampAng(O.yon, h, 1 + 5 * u, dt); S.om = 0; yay('ya', 'yaV', 0, 5, dt); yay('yu', 'yuV', 0, 5, dt); S.f = damp(S.f, smooth(.25, .6, u), 6, dt); S.kon = smooth(s - .75, s - .05, S.tuT); if (S.tuT >= S.tuS) { S.vx = S.vy = S.vz = 0; S.hz = 0; EV.t = t; KK.yay('kondu', EV); toz(p.x, t.y, p.z, 3); ses('inis', p.x, p.y, p.z, 1); salla(.3, p.x, p.y, p.z); } O.fren = S.f; return; }
    // tünekte: çubuk olduğu yerde çevirir, nişan serbest; HIZ ya da yukarı çekilen çubuk havalandırır
    S.kon = damp(S.kon, 1, 6, dt); S.f = damp(S.f, 0, 4, dt); O.fren = S.f; const om = egri(G.x) * 1.15; S.om = damp(S.om, om, 7, dt); O.yon = M.wrap(O.yon + S.om * dt); p.set(t.x, hy, t.z); O.v.set(0, 0, 0); S.vx = S.vy = S.vz = 0; S.hz = 0; S.kalk = G.y > .55 ? S.kalk + dt : 0; if (G.hiz || S.kalk > .22 || !KK.Yapi || t.yok) kalk(); }
  function kalk() { O.durum = 'ucus'; O.tunek = null; S.hz = 15; S.vx = sin(O.yon) * 13; S.vz = -cos(O.yon) * 13; S.vy = 9; S.yu = 14 * D2; S.yuV = 0; S.kon = .6; S.kac = 0; S.sik = 0; S.sek = .35; KK.yay('havalandi', O); ses('kanat', p.x, p.y, p.z, 1.3, .9); salla(.18, p.x, p.y, p.z); }
  U.kalk = () => { if (O.durum === 'tunek') kalk(); }; U.kon = t => { if (O.durum === 'ucus' && t) konBasla(t); };

  /* ==================== hareket modülünün girdisi ==================== */
  function hareket(dt) {
    const e = O.e, d = e && e.d; if (!d) return; if (d.sars) { const k = exp(-11 * dt); d.sars.x *= k; d.sars.y *= k; d.sars.z *= k; } if (S.film) return; const f = S.f, tr = O.v.y; d.hiz = S.hz; d.yunus = S.yu; d.yatis = S.ya; d.donus = S.om; d.tirman = tr; d.takla = O.takla; d.su = O.siyir; d.kon = S.kon; d.fren = clamp(O.fren, 0, 1);
    O.dalis = smooth(-.24, -.72, S.yu) * smooth(24, 40, S.hz) * (1 - f) * (O.durum === 'ucus' ? 1 : 0); d.dalis = max(O.dalis, S.gec * .85);
    // itki: ne kadar güç gerekiyorsa. Seyirde az (vuruş, süzülüş), hızlanırken ve tırmanırken çok, dalışta hiç
    const ac = clamp(S.hizV / 16, 0, 1), tk = clamp(sin(S.yu) / .72, 0, 1); let g = .2 + .85 * ac + .62 * tk + .24 * O.itis + (O.tut ? .15 : 0); if (O.itis > .3 && ac > .25) g = 1; g *= 1 - .95 * smooth(-.1, -.42, S.yu) * (1 - ac * .5); if (S.kon > .5 || O.durum === 'dusus') g = 0; g = clamp(max(g, f * .9), 0, 1); S.itki = damp(S.itki, g, g > S.itki ? 40 : 8, dt); d.itki = S.itki;
    d.olum = O.durum === 'dusus' ? max(d.olum || 0, smooth(0, .8, S.ol)) : O.olu ? d.olum : 0;
  }
  const E1 = new T.Euler(0, 0, 0, 'YXZ');
  const durus = () => { O.yunus = S.yu; O.yatis = S.ya; O.hiz = S.hz; O.donus = S.om; E1.set(S.yu, -O.yon, -S.ya, 'YXZ'); O.q.setFromEuler(E1); const e = O.e; if (e && e.p) { e.p.copy(p); e.q.copy(O.q); } };

  /* ==================== adım ==================== */
  function adim1(dt) {
    S.t += dt; O.hizK = clamp(S.hz / 26, 0, 1);
    if (S.film) { const x = p.x, y = p.y, z = p.z, f = S.film, d = O.e ? O.e.d : null; if (d) { d.hiz = O.hiz; d.yunus = O.yunus; d.yatis = O.yatis; d.donus = O.donus; d.tirman = O.v.y; } f(dt, O, d); // film d'yi istediği gibi ezer; dokunmadıkları son adımdan gelir
      const g = 1 / dt; O.v.set((p.x - x) * g, (p.y - y) * g, (p.z - z) * g); S.yu = O.yunus; S.ya = O.yatis; S.hz = O.hiz; S.yuV = S.yaV = 0; if (S.film) { S.vx = O.v.x; S.vy = O.v.y; S.vz = O.v.z; } O.yer = p.y - max(kara(p.x, p.z), 0); return; }
    if (O.durum === 'dusus') { dusus(dt); O.yer = p.y - max(kara(p.x, p.z), 0); return; } if (O.durum === 'tunek') { tunek(dt); su(dt); return; }
    ucus(dt); if (S.kon > 0) { S.kon = damp(S.kon, 0, 7, dt); if (S.kon < .01) S.kon = 0; } yuru(dt, takla(dt)); su(dt); sinirda(dt);
    // sınırın kesin duvarı ve tavan
    const r = sqrt(p.x * p.x + p.z * p.z); if (r > A.sinir.duvar) { const k = A.sinir.duvar / r, d = min(1, 30 * dt); p.x += (p.x * k - p.x) * d; p.z += (p.z * k - p.z) * d; }
    // son güvenli yer: yarım saniyede bir
    S.gvT -= dt; if (S.gvT <= 0) { S.gvT = .5; if (O.temas < .05 && O.yer > 6 && S.tb > .9) { S.gx = p.x; S.gy = p.y; S.gz = p.z; S.gyon = O.yon; } }
    if (U.TUNEK && KK.Girdi.fren && S.f > .15) { const t = tunekBul(); if (t) konBasla(t); }
  }
  let sonAdim = -1; U.adim = (dt, w) => { // dt gerçek, w dünyanın yavaşlatılmış adımı
    const z = KK.U && KK.U.uZaman ? KK.U.uZaman.value.y : -1; if (z >= 0 && z === sonAdim) return; sonAdim = z; w = w === undefined ? dt : w; if (!(w > 1e-5)) return; const n = Math.max(1, Math.ceil(w * 60 - .01)), d = w / n; for (let i = 0; i < n; i++) adim1(d); const k = p.x + p.y + p.z + S.vx + S.vy + S.vz + S.ix + S.iy + S.iz + S.hz + S.yu + S.yuV + S.ya + S.yaV + S.om + S.hx + S.f + S.b + S.su + S.yanV + S.yk + S.yom + S.yth + S.yfr + S.nx + S.nz + O.yon; if (!(k === k) || abs(k) > 1e6) { KK.HATA('uçuş: sayı bozuldu'); U.koy(S.gx, S.gy + 10, S.gz, S.gyon); }
    hareket(w); durus(); if (O.e && O.e.adim) O.e.adim(w); };

  /* ==================== yerleştirme ==================== */
  U.koy = (x, y, z, yon, hiz) => {
    p.set(x, max(y, max(kara(x, z), 0) + 2.6), z); O.yon = M.wrap(yon || 0); const h = hiz === undefined || hiz === null ? A.hiz.seyir : hiz; Object.assign(S, S0); S.hz = h; S.vx = sin(O.yon) * h; S.vy = 0; S.vz = -cos(O.yon) * h; S.gx = x; S.gy = y; S.gz = z; S.gyon = O.yon; S.rx = p.x; S.ry = p.y; S.rz = p.z; S.suT = S.t; O.v.set(S.vx, 0, S.vz); O.durum = 'ucus'; O.tunek = null; O.takla = 0; O.taklaDolum = 1; O.siyir = O.temas = O.fren = O.itis = O.dalis = 0; O.altSu = kara(x, z) < 0; O.yer = y - max(kara(x, z), 0);
    if (O.e && O.e.d) { const d = O.e.d; d.olum = 0; d.kon = 0; d.takla = 0; if (d.sars) d.sars.x = d.sars.y = d.sars.z = 0; } durus(); if (O.e && O.e.koy) O.e.koy(); if (KK.Kamera && KK.Kamera.kes) KK.Kamera.kes(); };
  U.it = (x, y, z) => { S.ix += x; S.iy += y; S.iz += z; const L = sqrt(S.ix * S.ix + S.iy * S.iy + S.iz * S.iz); if (L > 26) { const k = 26 / L; S.ix *= k; S.iy *= k; S.iz *= k; } };
  U.film = f => { S.film = f || null; O.durum = f ? 'film' : 'ucus'; if (!f) { S.hz = O.hiz; const c = cos(S.yu); if (S.vx * S.vx + S.vy * S.vy + S.vz * S.vz < 1) { S.vx = sin(O.yon) * c * S.hz; S.vy = sin(S.yu) * S.hz; S.vz = -cos(O.yon) * c * S.hz; } S.f = 0; S.kac = S.sik = 0; } }; U.yurut = o => { S.yurut = o || null; };
  U.guvenli = () => { TB.x = S.gx; TB.y = S.gy; TB.z = S.gz; TB.yon = S.gyon; return TB; };
  U.ic = S; U.takla = y => { if (S.taT < 0) { taklaBasla(); if (y) S.taY = S.taSon = y; } };
  KK.on('dogdu', () => { if (O.durum === 'dusus') U.koy(S.gx, max(S.gy, 25) + 12, S.gz, S.gyon); }); // kimse yer göstermediyse son güvenli yerden sürer

  // hareket modülünün olayları: ses, kameranın tekmesi, alçakta çırpan kanadın suyu ve tozu savurması
  const CR = { guc: 0 }, olay = (ad, g) => {
    if (KK.Ses.ejderOlay) KK.Ses.ejderOlay(ad, g, p.x, p.y, p.z); if (ad !== 'cirp') return; CR.guc = g; KK.yay('cirp', CR);
    if (O.durum === 'ucus' && O.yer < 20 && (S.f > .4 || O.yer < 7)) { const k = g * (1 - O.yer / 22); if (O.altSu) KK.Su.halka(p.x, p.z, .5 * k); else toz(p.x, p.y - O.yer + .4, p.z, 2 + 4 * k); } };
  // kanat uçlarının hava izini 18-efekt.js kendisi çizer (kanatIz)
  U.kur = o => {
    o = o || {}; if (KK.Ejder && KK.Ejder.olustur && (!O.e || o.renk && o.renk !== O.e.renk)) { if (O.e && O.e.sil) O.e.sil(); O.e = KK.Ejder.olustur({ renk: o.renk || (KK.Kayit && KK.Kayit.v && KK.Kayit.v.renk) || 'kizil', olcek: 1, hareket: {} }); durus(); if (O.e && O.e.koy) O.e.koy(); } durus(); if (O.e) O.e.olay = olay; if (KK.C) KK.C.golgeMerkez = p; if (U.kuruldu) return O; U.kuruldu = true;
    KK.Ana.sistem({ ad: 'girdi', sira: -50, adim: dt => KK.Girdi.adim(dt) }); KK.Ana.sistem({ ad: 'ucus', sira: -20, adim: U.adim, ciz: a => { if (O.e && O.e.ciz) O.e.ciz(a); } }); if (KK.Kamera && KK.Kamera.kur) KK.Kamera.kur(); return O; };
})(window.KK);
