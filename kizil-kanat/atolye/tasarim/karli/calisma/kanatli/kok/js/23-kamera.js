/* Kamera: ejderhanın arkasından izleyen, duvara dağa suya girmeyen, hızla açılan kamera; sarsıntı; film kamerası.
   KK.Kamera (K)
     kip: 'takip' oyun | 'film' | 'serbest' (Dene ve başlık sahnesi KK.C.kam'ı kendisi yürütür; biz dokunmayız)
     kur() sistemleri ekler, takibe geçer (KK.Ucus.kur çağırır)      takip(sn) serbestten ya da filmden takibe dön: sn 0 kesme, yoksa yumuşak geçiş      kes() takip yerine anında otur (doğuş)
     salla(g 0-1, x, y, z) sarsıntı; uzaklıkla azalır, yer verilmezse tam      it(dx, dy, dz) kısa itme (metre, dünya eksenleri)      cirp(g) kanat vuruşunun küçük tekmesi      tekme(derece, sn) görüş açısı bir an açılır
     hedef: null | { x, y, z }  bakış ona azıcık eğilir (yoksa KK.Savas.nisan)      sarsma: 0-1 sarsıntı ayarı      bakY bakP: sağ parmakla çevrilen bakış
     goster(x, y, z, sn) bakış o yere sn saniye eğilir (yıkılan kule)      ekranda(x, y, z, o) -> o[0] o[1] css px, o[2] uzaklık; önde ve ekranda mı döner
   FİLM   f = K.egri([{ sn, p: [x,y,z], b: [x,y,z], fov, yuv, kes, gec }...])   ya da kendi işlevin f(k, t, dt): k.p, k.b (Vector3), k.fov, k.yuv (derece) yazar; true dönerse film biter
       p, b: dünya noktası ya da { e: [sağ, yukarı, geri] } ejderhaya göre (yönüyle döner). sn: anın süresi içindeki yeri; kes: true ise o kareye kesmeyle geçilir; gec: 'duz' hızlanıp yavaşlamadan
     K.film(f, { gir: 0, don: 1.2, bitince }) gir/don: takipten filme ve filmden takibe geçiş süresi (0: kesme). Geçiş ejderhayla birlikte yol alır: uçarken de yumuşaktır.   K.filmDur(don) erken bitir */
(function (KK) {
  'use strict';
  const M = KK.M, T = THREE, D2 = Math.PI / 180, { sin, cos, abs, min, max, sqrt, exp, atan2, atan, tan } = Math, { clamp, lerp, smooth, damp } = M;
  /* ==================== AYAR TABLOSU (metre, derece, sn) ==================== */
  const A = {
    uzak: { seyir: 18, hizli: 22, dalis: 18.5, asili: 20, viraj: 4.6, siyir: -2.8, tunek: 16, dusus: 22, sure: .42, esne: .06 },
    ust: { seyir: 5, hizli: 5.4, asili: 9, siyir: 2.7, tunek: 5.2, dusus: 7, sure: .45 },
    bak: { ileri: 22, ust: 1.0, siyir: 1.9, asili: .6, viraj: 2.4 },         // bakılan nokta: ejderhanın önü ve az üstü
    aci: { seyir: 48, hizli: 62, asili: 51, h0: 25, h1: 55, sure: .32 },
    gec: { yon: .18, bak: .10, yunus: .2, yatis: .22, asiliYon: .24 }, yatis: .35, yunus: { yukari: .74, asagi: .88, asili: 19 },
    kay: { pay: .27, sure: .40 },                     // takla ve savrulma: kamera bu payını hemen alır, kalanını sonra
    alev: { yan: 5.4, ust: 3.3, asiliUst: .4, yakin: -1.4, ileri: 48, bak: -2.4, payan: 0, hedef: .3, ac: 10.5, kapa: 4, tut: .45 },
    savas: { yan: 3.6, ust: 2.4, ileri: 40, bak: -1.1, uzak: 250, ac: 1.9, kapa: .7, don: 1.5 }, // ateş topu menzilinde hedef varken: ejderha az aşağıda ve yanda durur, başı ve boynu hedefi örtmez. don: yan değiştirme hızı (1/sn)
    // alev: püskürürken omuz üstünden: yana, yukarı, az yakına (m), bakılan noktanın uzaklığı; açılma ve kapanma hızı (1/sn), alev bitince bekleme (sn)
    yumurta: { yan: 4.2, ust: -1.6, yakin: -2.2, bak: -1.7, hz: 1.6 }, // pençede yumurta varken az yandan ve alçaktan: yumurta görünsün
    parmak: { yaw: 2.85, yuk: .75, alt: -.95, bekle: .35, don: 3.4 },
    engel: { pay: 1.0, enAz: .2, hizli: 20, yavas: 2.0, su: .8, enHiz: 90, enDon: 6.3 },
    hedef: { pay: .17, sinir: .55, hz: 2 },
    sars: { sonme: 1.15, donus: 2.3, yuv: 2.6, yer: .32, ruzgar: .13, el: .28 }, bulanik: .8, takla: 4.2,
  };
  const V = () => new T.Vector3(), K = KK.Kamera = { AYAR: A, kip: 'serbest', hedef: null, sarsma: 1, sars: 0, bakY: 0, bakP: 0, kuruldu: false, oran: 1 };
  // takip durumu
  const S = { yc: 0, tc: 0, rc: 0, tr: 0, trV: 0, D: 17, H: 4.2, F: 48, ox: 0, oy: 0, oz: 0, px: 0, py: 0, pz: 0, u: 1, uB: 0, w: 1, kal: 0, kalk: 0, bek: 9, ly: 0, lp: 0, t: 0, ix: 0, iy: 0, iz: 0, vx: 0, vy: 0, vz: 0, tk: 0, tkS: 0, cp: 0, cv: 0, bh: 0, bv: 0, kx: 0, ky: 0, kz: 0, lyo: 0, lto: 0, us: 1, fk: 0, tkH: 0, nf: 0, nfD: 0, nfV: 0, nfT: 0, nfY: 1, nfS: 1, sv: 0, gT: 0, yu: 0, yan: 0, ilk: true, oldu: false };
  const S0 = Object.assign({}, S);
  // P, Q, F: bu adımın; eski: önceki adımın kamerası. Çizim ikisinin arasındadır
  const P = V(), Q = new T.Quaternion(), P0 = V(), Q0 = new T.Quaternion(), C = V(), L = V(), E1 = new T.Euler(0, 0, 0, 'YXZ'), Qt = new T.Quaternion(), it = { x: 0, y: 0, z: 0 }; let F = 48, F0 = 48;
  const kara = (x, z) => KK.Arazi.yuk(x, z), enAlt = (x, z) => max(kara(x, z) + 1, A.engel.su + (KK.Ucus.ic ? max(KK.Ucus.ic.su, 0) * .8 : 0)); // kameranın inebileceği en alçak yer: karadan 1 m, sudan .8 m yukarı
  const isin = (ox, oy, oz, dx, dy, dz, u) => KK.Ucus.isin(ox, oy, oz, dx, dy, dz, u);
  // C noktasını r yarıçapıyla katı şeylerin dışına it (en: bir itişin en büyüğü); değdiyse true
  const cikar = (C, r, en) => { let b = false; for (let k = 0; k < 3; k++) { const m = k === 0 ? KK.Arazi : k === 1 ? KK.Yapi : KK.Arac; if (!m || !m.carp) continue; it.x = it.y = it.z = 0; if (!m.carp(C, r, it)) continue; const l = sqrt(it.x * it.x + it.y * it.y + it.z * it.z), q = l > en ? en / l : 1; if (l < 1e-5) continue; C.x += it.x * q; C.y += it.y * q; C.z += it.z * q; b = true; } return b; };
  // yerin ve suyun üstünde tut (pay: bu kadar alçağa izin var): az gömülen yükselir, dik yamacın içinde kalan kol boyunca ejderhaya doğru çekilir (orası hep boştur). Dönen: kolun kalan payı
  const cekil = (C, pay) => { const zm = enAlt(C.x, C.z) - pay; if (C.y >= zm) return 1; if (zm - C.y < 3) { C.y = zm; return 1; } let v = 1, x = C.x, y = C.y, z = C.z; for (let i = 0; i < 9; i++) { v -= .11; x = lerp(bx, C.x, v); y = lerp(by1, C.y, v); z = lerp(bz, C.z, v); if (y > enAlt(x, z) - pay) break; } C.set(x, y, z); return v; };
  // düzgün gürültü -1..1
  const GT = new Float32Array(257); { const r = M.RNG(77); for (let i = 0; i < 256; i++) GT[i] = r() * 2 - 1; GT[256] = GT[0]; } const gur = x => { const f = Math.floor(x), u = x - f, i = f & 255; return GT[i] + (GT[i + 1] - GT[i]) * u * u * (3 - 2 * u); };

  /* ==================== takip ==================== */
  // kolun açık payı (0-1): ejderhanın sırtından (bx, by1, bz) kameraya giden yolda dağ, kaya, yapı var mı
  let bx = 0, by1 = 0, bz = 0; const B = V(), X = V(); const kol = (x, y, z) => { let dx = x - bx, dy = y - by1, dz = z - bz; const u = sqrt(dx * dx + dy * dy + dz * dz); if (u < .5) return 1; dx /= u; dy /= u; dz /= u; const e = isin(bx, by1, bz, dx, dy, dz, u + A.engel.pay); return e < 0 ? 1 : clamp((e - A.engel.pay) / u, 0, 1); };
  const acikMi = (x, y, z) => { if (y < enAlt(x, z)) return false; X.set(x, y, z); if (cikar(X, 1.1, 1)) return false; return kol(x, y, z) > .999; };
  // ejderhanın izi: son geçtiği yerler (en az 30 cm arayla)
  const IN = 256, IZ = new Float32Array(IN * 3); let is = 0, iN = 0;
  const izEkle = (p, ilk) => { if (ilk) { const O = KK.Oyuncu, sa = sin(O.yon), ca = cos(O.yon); is = iN = 0; for (let i = 45; i >= 0; i--) { IZ[is * 3] = p.x - sa * i; IZ[is * 3 + 1] = p.y; IZ[is * 3 + 2] = p.z + ca * i; is++; iN++; } return; } const o = (is + IN - 1) % IN * 3, dx = p.x - IZ[o], dy = p.y - IZ[o + 1], dz = p.z - IZ[o + 2]; if (dx * dx + dy * dy + dz * dz < .09) return; IZ[is * 3] = p.x; IZ[is * 3 + 1] = p.y; IZ[is * 3 + 2] = p.z; is = (is + 1) % IN; if (iN < IN) iN++; };
  const izBul = (u, o) => { let x = S.px, y = S.py, z = S.pz; for (let i = 1; i <= iN; i++) { const q = (is + IN - i) % IN * 3, dx = IZ[q] - x, dy = IZ[q + 1] - y, dz = IZ[q + 2] - z, l = sqrt(dx * dx + dy * dy + dz * dz); if (l >= u) { const k = u / l; return o.set(x + dx * k, y + dy * k, z + dz * k); } u -= l; x += dx; y += dy; z += dz; } return o.set(x, y, z); };
  // adım başına bellek ayırmayan küçük yardımcılar: k1 yaklaşma payı (ilk karede hemen), kolYer kolun ucunu C'ye yazar, yayV sönümlü yay
  let ilkB = false, ax = 0, ay = 0, az = 0, cev = 0; const k1 = (s, d) => ilkB ? 1 : 1 - exp(-d / s), kolYer = (yy, tt) => { const c = cos(tt), s = sin(tt), sy = sin(yy), cy = cos(yy), h = S.H * (1 - .35 * cev); C.x = ax - sy * c * S.D - sy * s * h; C.y = ay - s * S.D + c * h; C.z = az + cy * c * S.D + cy * s * h; }, yayV = (c, v, k, dt) => { const q = (S[v] + k * S[c]) * dt, e = exp(-k * dt); S[c] = (S[c] + q) * e; S[v] = (S[v] - k * q) * e; };
  function takip(dt, w, ilk) {
    ilkB = ilk; const O = KK.Oyuncu, U = KK.Ucus.ic, G = KK.Girdi, p = O.p, f = S.fk = ilk ? O.fren : S.fk + (O.fren - S.fk) * (1 - exp(-w / .13)), tun = O.durum === 'tunek' ? U.kon : 0, dus = O.durum === 'dusus', hz = O.hiz, hb = smooth(28, 52, hz), si = O.siyir * (1 - f); S.t += dt;
    // taklanın ve savrulmanın yana attığı yolu kamera geriden alır
    if (ilk) { S.ox = S.oy = S.oz = 0; } else { const q = 1 - A.kay.pay, ex = p.x - S.px - U.vx * w, ey = p.y - S.py - U.vy * w, ez = p.z - S.pz - U.vz * w, e = exp(-w / A.kay.sure); if (ex * ex + ey * ey + ez * ez < 25 && O.durum !== 'film') { S.ox -= ex * q; S.oy -= ey * q; S.oz -= ez * q; } S.ox *= e; S.oy *= e; S.oz *= e; } S.px = p.x; S.py = p.y; S.pz = p.z; ax = p.x + S.ox; ay = p.y + S.oy; az = p.z + S.oz;

    // uzaklık, yükseklik, görüş açısı
    let D = lerp(A.uzak.seyir, A.uzak.hizli, hb); D = lerp(D, A.uzak.dalis, O.dalis); D += A.uzak.siyir * si * (1 - .35 * hb) + A.uzak.viraj * sin(O.yatis) * sin(O.yatis) * (1 - f); D = lerp(D, A.uzak.asili, f); D += clamp(U.hizV * A.uzak.esne, -1.5, 1.9) * (1 - f); let H = lerp(A.ust.seyir, A.ust.hizli, hb); H = lerp(H, A.ust.siyir, si); H = lerp(H, A.ust.asili, f); let Fh = lerp(A.aci.seyir, A.aci.hizli, smooth(A.aci.h0, A.aci.h1, hz)); Fh = lerp(Fh, A.aci.asili, f);
    if (tun > 0) { D = lerp(D, A.uzak.tunek, tun); H = lerp(H, A.ust.tunek, tun); Fh = lerp(Fh, 50, tun); } if (dus) { D = A.uzak.dusus; H = A.ust.dusus; Fh = 52; }
    // alev püskürürken omuz üstünden bakılır: ağızdan çıkan hortum başın ardında kalmasın, hedefe kadar görünsün. Yan, alev başlarken seçilir: hedef (yoksa dönüş) hangi yandaysa kamera o yana açılır, iki alev arasında değişir
    const nh = KK.Savas && KK.Savas.nisan, nv = !!(nh && nh.var) && !dus && tun <= 0 && O.durum === 'ucus', nb = nv ? M.angDiff(S.yc, atan2(nh.x - p.x, p.z - nh.z)) : 0; const nfA = !!(KK.Savas && KK.Savas.nefes && KK.Savas.nefes.acik) && !dus && tun <= 0; if (nfA) { if (S.nf < .12) { const b = nb + O.donus * .4; if (abs(b) > .07) S.nfY = b > 0 ? 1 : -1; } S.nfT = A.alev.tut; } else { S.nfT = max(0, S.nfT - w); if (S.nf < .12) { const b = nb + O.donus * .5; if (nv && abs(b) > .3) S.nfY = b > 0 ? 1 : -1; } }
    S.nfS = ilk ? S.nfY : M.yaklas(S.nfS, S.nfY, w * (S.nf > .05 ? 4 : A.savas.don)); { const h = nv && nh.uz < A.savas.uzak && nh.uz > 12 && O.tut !== 'yumurta' ? 1 : 0; S.sv = ilk ? h : S.sv + (h - S.sv) * (1 - exp(-(h ? A.savas.ac : A.savas.kapa) * w)); if (S.sv < .002) S.sv = 0; }
    { const h = nfA || S.nfT > 0 ? 1 : 0; if (ilk) { S.nf = S.nfV = 0; } else { S.nfD = S.nf - h; yayV('nfD', 'nfV', h ? A.alev.ac : A.alev.kapa, w); S.nf = clamp(S.nfD + h, 0, 1); } S.yu = ilk ? (O.tut === 'yumurta' ? 1 : 0) : S.yu + ((O.tut === 'yumurta' && !dus && O.durum === 'ucus' ? 1 : 0) - S.yu) * (1 - exp(-A.yumurta.hz * w)); if (S.yu < .002) S.yu = 0; } const nf = S.nf, sv = S.sv * (1 - nf) * (1 - si * .6), yu = S.yu * (1 - nf) * (1 - f * .6) * (1 - .7 * sin(O.yatis) * sin(O.yatis));
    D += A.alev.yakin * nf + A.yumurta.yakin * yu; H += lerp(A.alev.ust, A.alev.asiliUst, f) * nf + A.savas.ust * sv * (1 - f * .8) + A.yumurta.ust * yu * (1 - si); S.yan = (A.alev.yan * nf * (1 - f * .15) + A.savas.yan * sv) * S.nfS + A.yumurta.yan * yu;
    const en = KK.C.w / max(KK.C.h, 1); K.oran = en; if (en < 1.5) { const q = 1.5 / en; D *= Math.pow(q, .32); H *= Math.pow(q, .3); Fh = 2 * atan(tan(Fh * D2 / 2) * Math.pow(q, .55)) / D2; } // dik ekranda kanatlar sığsın
    S.D += (D - S.D) * k1(A.uzak.sure, w); S.H += (H - S.H) * k1(A.ust.sure, w); S.F += (Fh - S.F) * k1(A.aci.sure, w);

    // yön, yunus, yatış: ejderhayı az geriden izler
    S.yc = ilk ? O.yon : dus ? S.yc + .2 * w : S.yc + M.angDiff(S.yc, O.yon) * k1(lerp(A.gec.yon, A.gec.asiliYon, f), w); const th = dus ? -.16 : O.yunus * (O.yunus > 0 ? A.yunus.yukari : A.yunus.asagi) * (1 - f * .8) - f * A.yunus.asili * D2 * smooth(8, 40, O.yer); /* asılı kalınca aşağıdaki avluya da bakılır */ S.tc += (th - S.tc) * k1(A.gec.yunus, w); if (ilk) S.tr = S.trV = 0; else { const h = O.takla ? (O.takla > 0 ? 1 : -1) * A.takla * D2 : 0; S.tr -= h; yayV('tr', 'trV', O.takla ? 12 : 7, w); S.tr += h; } /* taklada resim o yana az yatar */ S.rc += (O.yatis * A.yatis * (1 - f * .5) * (dus ? .3 : 1) - S.rc) * k1(A.gec.yatis, w);

    // sağ parmakla bakış: bırakınca geri gelir
    if (G.bakX || G.bakY) { S.bh = clamp(S.bh + G.bakX, -A.parmak.yaw, A.parmak.yaw); S.bv = clamp(S.bv + G.bakY, A.parmak.alt, A.parmak.yuk); } if (G.bakiyor) S.bek = 0; else S.bek += dt; if (S.bek > (tun > .5 ? 1.6 : A.parmak.bekle)) { const k = exp(-(tun > .5 ? 1.4 : A.parmak.don) * dt); S.bh *= k; S.bv *= k; if (abs(S.bh) + abs(S.bv) < .002) S.bh = S.bv = 0; } if (ilk) S.bh = S.bv = K.bakY = K.bakP = 0; K.bakY = damp(K.bakY, S.bh, 24, dt); K.bakP = damp(K.bakP, S.bv, 24, dt); if (abs(K.bakY) + abs(K.bakP) < 1e-4) K.bakY = K.bakP = 0; const by = K.bakY, bp = K.bakP; cev = smooth(.25, 1.2, sqrt(by * by + bp * bp));

    // kolun ucu (C): arkada, az yukarıda. Yer yükseliyorsa kamera da önceden yükselir
    const yw = S.yc + by, tb = clamp(S.tc + bp, -1.25, 1.1);
    S.kalk = ilk ? 0 : damp(S.kalk, S.u < .6 || S.u < .82 && S.kalk > .3 ? 1 : 0, 2.6, w); bx = ax; by1 = ay + 1.6; bz = az; kolYer(yw, tb - S.kalk * .42); if (S.yan) { const q = S.yan * (1 - cev); C.x += cos(yw) * q; C.z += sin(yw) * q; }
    let gk = 0; for (let i = 0; i < 5; i++) { const u = i < 4 ? 1 - i * .22 : 1, e = i === 4 ? .3 : 0, x = lerp(bx, C.x, u) + U.vx * e, z = lerp(bz, C.z, u) + U.vz * e, y = lerp(by1, C.y, u) + U.vy * e, g = (enAlt(x, z) + (u < 1 ? 0 : .5) + (u > .7 && KK.Ucus.tac && !dus ? KK.Ucus.tac(x, z) * .8 : 0) - y) / u; if (g > gk) gk = g; } if (gk > 9) gk = 0; S.kal = ilk ? gk : damp(S.kal, gk, gk > S.kal ? 10 : 1.7, w); C.y += S.kal;
    // önü kapalıysa ejderhanın az önce geçtiği yola çekil: orası hep boştur, kamera sıçramadan köşeyi onunla döner. Yavaşken (asılı) kol kısalır
    izEkle(p, ilk); let wh = 1; if (hz > 9 && cev < .95 && !dus && tun <= 0) { if (!acikMi(C.x, C.y, C.z)) { izBul(S.D * .96, B); wh = 0; for (let q = .75; q > 0; q -= .25) if (acikMi(lerp(B.x, C.x, q), lerp(B.y, C.y, q), lerp(B.z, C.z, q))) { wh = q; break; } } else if (!acikMi(C.x + U.vx * .2, C.y + U.vy * .2, C.z + U.vz * .2)) wh = .55; else if (!acikMi(C.x + U.vx * .4, C.y + U.vy * .4, C.z + U.vz * .4)) wh = .8; }
    S.w = ilk ? wh : damp(S.w, wh, wh < S.w ? 15 : 1.9, w); if (S.w < .999) { izBul(S.D * .96, B); B.y = max(B.y, enAlt(B.x, B.z)); C.x = lerp(B.x, C.x, S.w); C.y = lerp(B.y, C.y, S.w); C.z = lerp(B.z, C.z, S.w); }
    // kolun açıklığı: kameranın iki yanıyla birlikte
    const sx = cos(yw), sz = sin(yw); let u = min(kol(C.x, C.y, C.z), kol(C.x + sx, C.y, C.z + sz), kol(C.x - sx, C.y, C.z - sz)); u = max(u, A.engel.enAz); if (ilk) S.u = u; else if (u < S.u) { S.u = damp(S.u, u, A.engel.hizli, w); S.uB = .25; } else if ((S.uB -= w) < 0) S.u = min(u, damp(S.u, u, A.engel.yavas, w) + .1 * w);
    C.x = bx + (C.x - bx) * S.u; C.y = by1 + (C.y - by1) * S.u; C.z = bz + (C.z - bz) * S.u;
    // son güvence: kamera bir şeyin içindeyse dışarı, sudan ve yerden yukarı
    for (let i = 0; i < 3; i++) if (!cikar(C, .9, 99)) break;
    S.u *= cekil(C, 0); if (C.y < 5.5 && kara(C.x, C.z) < 0) { const q = KK.Su.yuk(C.x, C.z) + A.engel.su; if (C.y < q) C.y = q; } // dalga

    // bakılan nokta: ejderhanın önü; parmakla çevrilince ejderhanın kendisi. Sonra hedefe azıcık eğil
    const yt2 = sin(O.yatis) * sin(O.yatis), yn = O.yunus * (1 - f); S.lyo = ilk ? O.yon : S.lyo + M.angDiff(S.lyo, O.yon + O.donus * .06) * k1(A.gec.bak, w); S.lto += (yn - S.lto) * k1(A.gec.bak * .8, w); S.us += (lerp(A.bak.ust, A.bak.siyir, si) - A.bak.viraj * yt2 * (1 - f) + f * A.bak.asili - S.us) * k1(.16, w); const ly = S.lyo, lt = lerp(S.tc, S.lto, lerp(.5, .2, smooth(-.12, .3, S.lto))), cl = cos(lt), il = lerp(lerp(A.bak.ileri, A.savas.ileri, sv), A.alev.ileri, nf) * (1 - f * .35), us = S.us + A.savas.bak * sv, yy = A.yumurta.yan * yu * .45; L.x = ax + sin(ly) * cl * il + cos(ly) * yy; L.y = ay + sin(lt) * il + us + A.alev.bak * nf * (1 + f * 1.5) + A.yumurta.bak * yu; L.z = az - cos(ly) * cl * il + sin(ly) * yy; if (dus) { L.set(ax, ay + 1, az); } else if (cev > 0) { L.x = lerp(L.x, ax, cev); L.y = lerp(L.y, ay + 1.4, cev); L.z = lerp(L.z, az, cev); }
    let dx = L.x - C.x, dy = L.y - C.y, dz = L.z - C.z, ya = atan2(dx, -dz), pi = atan2(dy, sqrt(dx * dx + dz * dz)); const n = KK.Savas && KK.Savas.nisan, gs = S.gT > 0; if (gs) S.gT -= w; const h = gs ? GO : K.hedef || (n && n.var ? n : null); let hy = 0, hp = 0; if (h && !dus && cev < .5) { dx = h.x - C.x; dy = h.y - C.y; dz = h.z - C.z; const a = M.angDiff(ya, atan2(dx, -dz)), b = atan2(dy, sqrt(dx * dx + dz * dz)) - pi, e = gs ? .95 : A.hedef.sinir, g = 1 - smooth(e * .7, e * 1.3, abs(a)); const pay = gs ? .45 : lerp(A.hedef.pay, A.alev.hedef, nf); hy = clamp(a, -e, e) * pay * g; hp = clamp(b, -.35, .3) * pay * .8 * g; } S.ly = ilk ? 0 : damp(S.ly, hy, A.hedef.hz, w); S.lp = ilk ? 0 : damp(S.lp, hp, A.hedef.hz, w);
    E1.set(clamp(pi + S.lp, -1.45, 1.4), -(ya + S.ly), -(S.rc + S.tr) * (1 - cev * .7), 'YXZ'); Qt.setFromEuler(E1); // kamera ejderhaya göre bir adımda en çok bu kadar yer değiştirir ve döner: engel birden çıksa da resim sıçramaz
    if (!ilk) { const ex = C.x - p.x - S.kx, ey = C.y - p.y - S.ky, ez = C.z - p.z - S.kz, d = sqrt(ex * ex + ey * ey + ez * ez), m = A.engel.enHiz * w; if (d > m) { const k = m / d; C.x = p.x + S.kx + ex * k; C.y = p.y + S.ky + ey * k; C.z = p.z + S.kz + ez * k; for (let i = 0; i < 2; i++) if (!cikar(C, .6, 1)) break; cekil(C, .4); } const dn = Math.acos(min(1, abs(Q2.dot(Qt)))) * 2, g = A.engel.enDon * w; if (dn > g) Qt.copy(Q3.copy(Q2).slerp(Qt, g / dn)); } S.kx = C.x - p.x; S.ky = C.y - p.y; S.kz = C.z - p.z;
    C2.copy(C); Q2.copy(Qt); F2 = min(S.F + (1 - S.u) * 6, 78);
  }
  const GO = { x: 0, y: 0, z: 0 }; K.goster = (x, y, z, sn) => { GO.x = x; GO.y = y; GO.z = z; S.gT = sn || 1.5; };
  const C2 = V(), Q2 = new T.Quaternion(), Q3 = new T.Quaternion(); let F2 = 48; // takibin bu adımdaki sonucu (film sırasında da hesaplanır: dönüşte hazırdır)

  /* ==================== film ==================== */
  const fk = { p: V(), b: V(), fov: 45, yuv: 0, kes: false }, FL = { f: null, t: 0, don: 1.2, bit: null, gir: 0, girT: 0, gec: 0, gecS: 0, dp: V(), q: new T.Quaternion(), fov: 48 }, mt = new T.Matrix4(), yk = new T.Vector3(0, 1, 0), Qr = new T.Quaternion(), zE = new T.Vector3(0, 0, 1), qf = new T.Quaternion(), pf = V();
  const gecisBasla = sn => { FL.gec = FL.gecS = sn; FL.dp.copy(P).sub(KK.Oyuncu.p); FL.q.copy(Q); FL.fov = F; };
  K.film = (f, o) => { o = o || {}; FL.f = f; FL.t = 0; FL.don = o.don === undefined ? 1.2 : o.don; FL.bit = o.bitince || null; FL.gir = FL.girT = K.kip === 'serbest' ? 0 : o.gir || 0; if (FL.gir > 0) { FL.dp.copy(P).sub(KK.Oyuncu.p); FL.q.copy(Q); FL.fov = F; } else kesildi = true; K.kip = 'film'; return new Promise(r => { FL.soz = r; }); };
  K.filmDur = don => { if (K.kip !== 'film') return; if (don !== undefined) FL.don = don; filmBit(); };
  const filmBit = () => { const b = FL.bit, s = FL.soz; FL.f = null; FL.bit = FL.soz = null; K.kip = 'takip'; if (FL.don > 0) gecisBasla(FL.don); else { FL.gec = 0; kesildi = true; } if (b) b(); if (s) s(); };
  K.takip = sn => { if (K.kip === 'film') { FL.don = sn || 0; filmBit(); return; } if (K.kip === 'serbest' && sn > 0) { P.copy(KK.C.kam.position); Q.copy(KK.C.kam.quaternion); F = KK.C.kam.fov; gecisBasla(sn); } else { FL.gec = 0; kesildi = true; } K.kip = 'takip'; };
  function film(dt) {
    const k = fk; k.kes = false; FL.t += dt; const bit = FL.f(k, FL.t, dt) === true; mt.lookAt(k.p, k.b, yk); qf.setFromRotationMatrix(mt); if (k.yuv) qf.multiply(Qr.setFromAxisAngle(zE, -k.yuv * D2)); pf.copy(k.p); let fv = k.fov;
    if (FL.girT > 0) { FL.girT = max(0, FL.girT - dt); const u = 1 - FL.girT / FL.gir, e = u * u * u * (u * (u * 6 - 15) + 10); C.copy(FL.dp).add(KK.Oyuncu.p); pf.lerpVectors(C, pf, e); Qt.copy(FL.q).slerp(qf, e); qf.copy(Qt); fv = lerp(FL.fov, fv, e); } if (k.kes) kesildi = true; P.copy(pf); Q.copy(qf); F = fv; if (bit) filmBit(); }
  // anahtar karelerden film: konum ve bakış noktası yumuşak eğri (Catmull-Rom), kesmeler arasında parçalar ayrı
  K.egri = kr => {
    const n = kr.length, no = (q, o) => { if (Array.isArray(q)) return o.set(q[0], q[1], q[2]); if (typeof q === 'function') { q(o); return o; } const e = q.e, O = KK.Oyuncu, ca = cos(O.yon), sa = sin(O.yon); return o.set(O.p.x + ca * e[0] - sa * e[2], O.p.y + e[1], O.p.z + sa * e[0] + ca * e[2]); }, a = [V(), V(), V(), V()], cr = (al, i, i0, i1, u, o) => { no(kr[max(i0, i - 1)][al], a[0]); no(kr[i][al], a[1]); no(kr[min(i1, i + 1)][al], a[2]); no(kr[min(i1, i + 2)][al], a[3]); const u2 = u * u, u3 = u2 * u, w0 = -.5 * u3 + u2 - .5 * u, w1 = 1.5 * u3 - 2.5 * u2 + 1, w2 = -1.5 * u3 + 2 * u2 + .5 * u, w3 = .5 * u3 - .5 * u2; o.set(a[0].x * w0 + a[1].x * w1 + a[2].x * w2 + a[3].x * w3, a[0].y * w0 + a[1].y * w1 + a[2].y * w2 + a[3].y * w3, a[0].z * w0 + a[1].z * w1 + a[2].z * w2 + a[3].z * w3); }; let son = -1;
    return (k, t) => { let i = 0; while (i < n - 1 && t >= kr[i + 1].sn) i++; const bit = i >= n - 1; if (bit) i = n - 1; let i0 = i, i1 = i; while (i0 > 0 && !kr[i0].kes) i0--; while (i1 < n - 1 && !kr[i1 + 1].kes) i1++; const j = min(i + 1, i1), sr = i < n - 1 ? kr[i + 1].sn - kr[i].sn : 1; let u = clamp((t - kr[i].sn) / max(sr, 1e-3), 0, 1); if (kr[i].gec !== 'duz') { const bas = i === i0, uc = j === i1; if (bas && uc) u = u * u * (3 - 2 * u); else if (bas) u = u * u * (2 - u); else if (uc) { const q = 1 - u; u = 1 - q * q * (2 - q); } } cr('p', i, i0, i1, j === i ? 0 : u, k.p); cr('b', i, i0, i1, j === i ? 0 : u, k.b); const q = kr[i], r = kr[j]; k.fov = lerp(q.fov || 45, r.fov || q.fov || 45, u); k.yuv = lerp(q.yuv || 0, r.yuv || 0, u); if (i0 !== son) { if (son >= 0) k.kes = true; son = i0; } return bit; }; };

  /* ==================== adım ==================== */
  let kesildi = true; K.kes = () => { kesildi = true; S.ilk = true; FL.gec = 0; };
  K.adim = (dt, w) => {
    if (w === undefined) w = dt; P0.copy(P); Q0.copy(Q); F0 = F; const ilk = S.ilk || !S.oldu; S.ilk = false; S.oldu = true; takip(dt, max(w, 1e-4), ilk); { const k = C2.x + C2.y + C2.z + Q2.x + Q2.w + F2 + S.ix + S.iy + S.iz + S.cp + S.tk + K.sars; if (!(k === k)) { KK.HATA('kamera: sayı bozuldu'); Object.assign(S, S0); K.sars = K.bakY = K.bakP = 0; S.oldu = true; S.ilk = false; Q2.identity(); C2.set(0, 0, 0); takip(dt, 1e-3, true); kesildi = true; } }
    if (K.kip === 'film') film(dt); else if (FL.gec > 0) { FL.gec = max(0, FL.gec - dt); const u = 1 - FL.gec / FL.gecS, e = u * u * u * (u * (u * 6 - 15) + 10); C.copy(FL.dp).add(KK.Oyuncu.p); P.lerpVectors(C, C2, e); const z = enAlt(P.x, P.z); if (P.y < z) P.y = z; Q.copy(FL.q).slerp(Q2, e); F = lerp(FL.fov, F2, e); } else { P.copy(C2); Q.copy(Q2); F = F2; }
    // itme yayı, görüş açısı tekmesi, kanat vuruşu
    yayV('ix', 'vx', 13, dt); yayV('iy', 'vy', 13, dt); yayV('iz', 'vz', 13, dt); yayV('cp', 'cv', 11, dt); if (S.tkS > 0) S.tkS -= dt; S.tk = damp(S.tk, S.tkS > 0 ? S.tkH : 0, S.tkS > 0 ? 16 : 6, dt);
    K.sars = max(0, K.sars - dt * (A.sars.sonme * (.55 + .45 * K.sars))); if (K.kip !== 'takip' && KK.C.efekt) KK.C.efekt.hizBulanik = 0; if (kesildi) { P0.copy(P); Q0.copy(Q); F0 = F; kesildi = false; if (KK.C.kesme) KK.C.kesme(); } };
  // her karede: iki adımın arası + sarsıntı. Sıra: kameraya bakarak ayıklama yapan bütün modüllerden önce
  let zt = 0; K.ciz = (a, dt) => {
    if (K.kip === 'serbest') return; if (!S.oldu || S.ilk) K.adim(1e-3, 1e-3); /* ilk resimden önce hiç adım atılmadıysa */ const c = KK.C.kam; zt += dt || 0; c.position.lerpVectors(P0, P, a); c.quaternion.copy(Q0).slerp(Q, a); let f = lerp(F0, F, a) + S.tk; const s = min(1, K.sars) * K.sarsma, g = s * s, O = KK.Oyuncu, tk = K.kip === 'takip', r = tk ? smooth(44, 78, O.hiz) * A.sars.ruzgar * K.sarsma : 0, el = tk ? A.sars.el * K.sarsma : 0, t = zt; if (KK.C.efekt) KK.C.efekt.hizBulanik = tk ? smooth(38, 74, O.hiz) * A.bulanik : 0;
    if (g > 1e-4 || el > 0 || abs(S.cp) > 1e-4) { const n1 = gur(t * 17), n2 = gur(t * 19 + 50), n3 = gur(t * 13 + 90), m1 = gur(t * 9.5 + 20), m2 = gur(t * 11 + 130); E1.set((n1 * A.sars.donus * g + m1 * r + S.cp * .9 + el * gur(t * .31 + 9)) * D2, (n2 * A.sars.donus * g + m2 * r + el * gur(t * .27 + 71)) * D2, (n3 * A.sars.yuv * g + el * .8 * gur(t * .22 + 40)) * D2, 'YXZ'); c.quaternion.multiply(Qt.setFromEuler(E1)); c.position.x += gur(t * 15 + 7) * A.sars.yer * g; c.position.y += gur(t * 16 + 33) * A.sars.yer * g - S.cp * .05; c.position.z += gur(t * 14 + 61) * A.sars.yer * g; }
    c.position.x += S.ix; c.position.y += S.iy; c.position.z += S.iz; if (K.kip === 'takip') { const z = enAlt(c.position.x, c.position.z) - .3; if (c.position.y < z && c.position.y > z - 1.2) c.position.y = z; } if (abs(c.fov - f) > .002) { c.fov = f; c.updateProjectionMatrix(); } c.updateMatrixWorld(true); };

  /* ==================== dışarıdan ==================== */
  K.salla = (g, x, y, z) => { let w = 1; if (x !== undefined && x === x) { const d = sqrt((x - P.x) ** 2 + (y - P.y) ** 2 + (z - P.z) ** 2); w = 1 / (1 + Math.pow(max(0, d - 14) / 52, 2)); } g *= w; if (g > .004) K.sars = min(1, K.sars + g * (1 - .6 * K.sars)); };
  K.it = (x, y, z) => { S.vx += x * 20; S.vy += y * 20; S.vz += z * 20; }; K.cirp = g => { S.cv -= g * 7; }; K.tekme = (d, sn) => { S.tkH = d; S.tkS = sn || .12; };
  const iz = V(); K.ekranda = (x, y, z, o) => { const c = KK.C.kam; iz.set(x, y, z).applyMatrix4(c.matrixWorldInverse); const d = -iz.z; iz.applyMatrix4(c.projectionMatrix); o[0] = (iz.x * .5 + .5) * KK.C.w; o[1] = (.5 - iz.y * .5) * KK.C.h; o[2] = d; return d > 0 && abs(iz.x) < 1 && abs(iz.y) < 1; };
  K.durum = S; K.simdi = { p: P, q: Q };
  K.kur = () => { K.kip = 'takip'; K.kes(); if (K.kuruldu) return; K.kuruldu = true; KK.Ana.sistem({ ad: 'kamera', sira: 90, adim: K.adim }); KK.Ana.sistem({ ad: 'kameraCiz', sira: -90, ciz: K.ciz }); KK.on('cirp', o => { if (o && o.guc > .55) K.cirp(o.guc); }); KK.on('hizlandi', () => K.tekme(2.6, .17)); };
})(window.KK);
