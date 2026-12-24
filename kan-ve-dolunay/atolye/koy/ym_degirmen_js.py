"""45-yer-degirmentepe.js dosyasını ym_teras.json'dan üretir"""
import json, math
T = json.load(open('ym_teras.json')); f = lambda L: '[' + ','.join(('%g' % v) if v else '0' for q in L for v in q) + ']'
from ym_koy_js import ARAC
js = r'''/* Değirmentepe: dönen kanatlarıyla beyaz değirmen, samanlık, savaş davulu, eş yükselti boyunca kuru duvarlı buğday sekileri, korkuluklar.
   Kanatlar kendi gölgelendiricisinde döner (dakikada 5 tur); korkuluklardan biri, bakmadığın anda sana döner. */
(function (KD) {
  'use strict';
''' + ARAC + r'''  // Savaşın noktaları (taşa düz, engelsiz; seki duvarları bu şeritlerde kesiktir). Bölge dosyası kazanır (KARAR 4.6): genel veriye de yazılır
  const YER = { nobet: [[-229, 274], [-262, 293], [-279.5, 246]], dogus: [[-248, 284], [-236, 258.6], [-288, 262], [-249.6, 239]], ani: [-267, 248, 17] }; if (KD.VERI && KD.VERI.bolge) Object.assign(KD.VERI.bolge[8], YER);
  const S = [-262, 262], YON = 0.315, HIZ = Math.PI * 2 / 12; // değirmenin önü ayın tam tersine bakar: taştan ve yoldan bakınca ay kanatların ardında durur
  // x, z, yön üçlüleri (atölyedeki ym_teras.py yükselti haritasından çıkardı)
  const DUVAR = ''' + f(T['duvar']) + r''';
  const BASAK = ''' + f(T['basak']) + r''';
  const KORKULUK = [[-248.3, 297.6, 0.35], [-243, 282, 0.9], [-271, 305, -0.3], [-225.5, 260, 1.5], [-215, 285, 1.1], [-232, 243, 2.2]], YIGIN = [[-279, 277, 1], [-297, 273, 1.15], [-300, 291, 0.9], [-303, 281, 1.05], [-243, 247, 1], [-239.5, 251, 0.8], [-273, 283.5, 0.85], [-252, 232, 1.05], [-226, 299, 0.95]];
  // kanat modelinin gölgelendiricisine dönme ekle: yerel z ekseni çevresinde, dünya zamanıyla
  const donsun = m => { for (const L of m.lod) for (const q of L) { const t = q.me.material; t.vertexShader = t.vertexShader.replace('vec3 p = l * iP.w;', `float da = uZaman * ${HIZ.toFixed(5)}; mat2 dn = mat2(cos(da), sin(da), -sin(da), cos(da)); l.xy = dn * l.xy; vec3 nk = vec3(dn * aN.xy, aN.z); vec3 p = l * iP.w;`).replace('n = vec3(aN.x * iY.y + aN.z * iY.x, aN.y, aN.z * iY.y - aN.x * iY.x);', 'n = vec3(nk.x * iY.y + nk.z * iY.x, nk.y, nk.z * iY.y - nk.x * iY.x);'); } };
  KD.Yer.push({ ad: 'degirmentepe', modeller: [['degirmen', { adet: 1, lod: 70, uzak: 900 }], ['kanat', { adet: 1, lod: 80, uzak: 900, golge: false }], ['samanlik', { adet: 1, lod: 60, uzak: 420 }], ['kuru_duvar', { adet: 90, lod: 999, uzak: 170 }], ['basak', { adet: 160, lod: 13, uzak: 95, golge: false }], ['korkuluk', { adet: 6, lod: 999, uzak: 150 }], ['davul', { adet: 1, lod: 30, uzak: 170 }], ['ot_yigini', { adet: 10, lod: 999, uzak: 220 }]].concat(YA.ESYA),
    koy() {
      const V = KD.Varlik, R = KD.M.RNG(808), yer = KD.Bolge.id.degirmentepe.yer = KD.Bolge.id.degirmentepe.yer || {}, s = Math.sin(YON), c = Math.cos(YON); YA.sicak(['degirmen', 'samanlik']); donsun(V.yap.kanat); for (const L of V.yap.basak.lod) for (const q of L) q.me.material.side = THREE.DoubleSide; // başak tek yüz çizildi
      YA.zemin([['d', 0, -267, 248, 6.2, 9], ['s', 0, -262, 254, -262, 270, 2.4], ['s', 0, -262, 270, -258, 282, 2.4], ['s', 0, -264, 266, -276, 272, 1.7], ['s', 0, -276, 272, -286, 278, 1.7], ['s', 0, -270, 246, -278.4, 242.6, 1.9], ['d', 0, -278.8, 242.6, 1.6, 3.4]]);
      const m = V.koy('degirmen', -267, 248, YON, 1, 1, 0); YA.fenerler(m, V.yap.degirmen); const g = V.yap.degirmen.ek.gobek, hub = YA.dunya(m, g); KD.Yapi.koy('kanat', hub[0], hub[1], hub[2], YON, 1, 1);
      KD.Isiklar.push({ x: -267 + s * 6.5, y: m.y + 3.2, z: 248 + c * 6.5, r: 10, alev: 0, renk: 'amber' });
      const b = V.koy('samanlik', -290, 284, 2.635, 1, 1, 0.75); YA.fenerler(b, V.yap.samanlik, { renk: 'amber', r: 10 });
      YA.kedi(m, [-5.0, 0.42, 1.9], S); YA.lamba(-251.4, 281.5, -256, 283); YA.lamba(-283.5, 270.5, -278, 271); for (const e of [['fici', -283, 282.6, 1], ['sandik', -296.8, 281.6, 0.4], ['fici', -298.4, 283.2, 0], ['kup', -272.6, 250.4, 1], ['sira', -262.2, 246.4, 0.315]]) V.koy(e[0], e[1], e[2], e[3], 1, 1, -0.03);
      for (let i = 0; i < DUVAR.length; i += 3) V.koy('kuru_duvar', DUVAR[i], DUVAR[i + 1], DUVAR[i + 2] + (R() < 0.5 ? Math.PI : 0), 1, 0.88 + R() * 0.24, -0.02);
      for (let i = 0; i < BASAK.length; i += 3) V.koy('basak', BASAK[i], BASAK[i + 1], BASAK[i + 2], 0.95 + R() * 0.15, 0.86 + R() * 0.3, 0);
      for (const y of YIGIN) V.koy('ot_yigini', y[0], y[1], R() * 6.28, y[2], 0.9 + R() * 0.2, 0);
      const KR = KORKULUK.map(k => V.koy('korkuluk', k[0], k[1], k[2], 1, 1, 0)), dv = V.koy('davul', -279.6, 241.2, 0.95, 1, 1, 0);
      // kanat ucu: i 0..3, r göbekten uzaklık; o: [x, y, z]. Döner: ucun açısı (0 = tepede)
      const uc = (i, r, o) => { const a = KD.U.uZaman.value * HIZ + i * Math.PI / 2, x = -Math.sin(a) * r, y = Math.cos(a) * r; o[0] = hub[0] + x * c; o[1] = hub[1] + y; o[2] = hub[2] - x * s; return a; };
      Object.assign(yer, YER, { tas: S, firlat: [-262.5, 281], tepe: [[-267, m.y + 17.5, 248], [-290, b.y + 6.8, 284]], kare: [-247, 309], duvar: [-279, 291], kanat: { hub, r: 10, hiz: HIZ, uc }, davul: { x: -279.6, z: 241.2, y: dv.y, yon: 0.95, davulcu: [-279.6 + Math.sin(0.95) * 1.5, 241.2 + Math.cos(0.95) * 1.5] }, bugday: 1.6, korkuluk: KR });
      // davulcu seçilince davulun başına geçer, yüzü deriye döner
      KD.on('davul', d => { const u = d.u, q = yer.davul; if (!d.ac || !u || d.b !== KD.Bolge.id.degirmentepe) return; u.x = u.ox = q.davulcu[0]; u.z = u.oz = q.davulcu[1]; u.yon = q.yon + Math.PI; });
      // buğdayın içinde misin (savaş kodu görüşü kısaltır): yer.bugdayda(x, z)
      const iz = new Set(), an = (x, z) => Math.round(x / 2) * 4096 + Math.round(z / 2); for (let i = 0; i < BASAK.length; i += 3) for (let a = -1; a <= 1; a++) for (let e = -1; e <= 1; e++) iz.add(an(BASAK[i] + a * 1.4, BASAK[i + 1] + e * 1.4)); yer.bugdayda = (x, z) => iz.has(an(x, z));
      // her zaman sana bakan korkuluk: yalnız kameranın görmediği anda döner
      let t = 0; const bakan = KR[0]; if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ ciz(a, dt) { t += dt; if (t < 0.25) return; t = 0; const k = KD.C.kam.position, dx = k.x - bakan.x, dz = k.z - bakan.z, m2 = dx * dx + dz * dz; if (m2 > 14400 || m2 < 1) return; const e = KD.C.kam.matrixWorldInverse.elements, on = -(e[2] * bakan.x + e[6] * (bakan.y + 1.6) + e[10] * bakan.z + e[14]), yan = Math.abs(e[0] * bakan.x + e[4] * (bakan.y + 1.6) + e[8] * bakan.z + e[12]); if (on > 0 && yan < on * 0.75 + 1.5) return; const y = Math.atan2(dx, dz); bakan.yon = y; bakan.s = Math.sin(y); bakan.c = Math.cos(y); } });
    } });
})(window.KD);
'''
open('/home/user/Denizproje/kan-ve-dolunay/js/45-yer-degirmentepe.js', 'w').write(js); print(len(js), 'bayt')
