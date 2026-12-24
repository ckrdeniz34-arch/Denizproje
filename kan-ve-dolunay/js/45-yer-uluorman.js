/* Uluorman, kurtların yuvası: gözünden ay görünen Ulu Ağaç, köklerin kurduğu kapı ve avlu, Aytaşı halkası, uçurumun kayaları, iki çağlayan.
   Ay karesi: halkanın ortasından (0, 372) bakınca ay ağacın gözündedir. Modeller: ulu_agac, dikit1, dikit2, aytasi (Blender). */
(function (KD) {
  'use strict';
  const T = THREE, V = KD.Varlik, AY = Math.atan2(.30, .905), PI = Math.PI, HX = 0, HZ = 372, AX = -15, AZ = 327, b = KD.Bolge.id.uluorman;
  // ağacın yerel uzayından dünyaya (yerel: x sağ, z halkaya doğru, halkadan bakınca)
  const dun = (x, z) => [AX + x * Math.cos(AY) + z * Math.sin(AY), AZ + z * Math.cos(AY) - x * Math.sin(AY)], K = dun(19.6, 9.6), G = dun(16.6, -3.4), GOZ = dun(0, 0);
  const Y = b.yer = Object.assign(b.yer || {}, {
    tas: [HX, HZ], nobet: [], dogus: [[34, 302], [20, 322], [44, 366]], kare: [HX, HZ],
    kapi: [+K[0].toFixed(1), +K[1].toFixed(1)], // yolun üstünden atlayan kök kemeri
    gecit: [+G[0].toFixed(1), +G[1].toFixed(1)], // gövdenin doğusunda, uçuruma giden geçidin kemeri
    ucurum: [-15, 303], avlu: [0, 338], tepe: [] });
  // dikili taşlar: ayın yönüne göre açılar. Öndeki ikisi kök kapısının iki yanında durur; avludan ortaya giden düz yol açıktır
  const ACI = [10.5, 58, 103, 150, -150, -103, -58, -10.5], sutun = Y.dikit = [];
  // ---- çağlayanlar: iki perde tek ağ. Su aşağı akar, ayın rengini alır; vampir toprağında kızıla döner ----
  const suVS = `in vec3 position, aU; uniform mat4 projectionMatrix, viewMatrix; out vec3 vP, vU; void main(){ vec3 p = position; float t = uZaman; p += vec3(sin(t * 3.1 + p.y * .7), 0., cos(t * 2.7 + p.y * .9)) * .05 * aU.z; vP = p; vU = aU; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`;
  const suFS = `in vec3 vP, vU; void main(){ vec4 b = bolge(vP.xz); float x = vU.x, y = vU.y, h = y - uZaman * (4.6 + y * .16), k = abs(fract(x * .5 + .5) * 2. - 1.); float n = gur(vec2(x * 7., h * .55)) * .45 + gur(vec2(x * 19., h * 1.25 + 7.)) * .35 + gur(vec2(x * 41. + 3., h * 2.6)) * .25; float kn = smoothstep(.0, .22, 1. - abs(x * 2. - 1.) - .16 * gur(vec2(y * .5 - uZaman * 2., 3.))), dip = smoothstep(.80, 1., vU.z), a = clamp(smoothstep(.30, .74, n + dip * .35) * .85 + .16, 0., 1.) * kn * smoothstep(0., .05, vU.z);
  vec3 kr = kar3(vec3[3](vec3(.34, .40, .60), vec3(.62, .10, .13), vec3(.30, .62, .80)), b), c = kr * (kar3(uGok3, b) * .9 + uAyRenk * (.25 + .95 * n * n + dip * .35)); vec3 q = sisle(c, vP, b); cikti = vec4(ton(q) + tit(), 1.); cikti.a = a * (1. - dip * .25); }`;
  const perde = (L, S) => { const P = [], U = [], I = []; for (const [yol, en] of L) { const b0 = P.length / 3, n = 9; let u = 0; const top = yol.reduce((s, p, i) => i ? s + Math.hypot(p[0] - yol[i - 1][0], p[1] - yol[i - 1][1], p[2] - yol[i - 1][2]) : 0, 0); yol.forEach((p, i) => { if (i) u += Math.hypot(p[0] - yol[i - 1][0], p[1] - yol[i - 1][1], p[2] - yol[i - 1][2]); const w = en[0] + (en[1] - en[0]) * i / (yol.length - 1), dx = p[3], dz = p[4]; for (let k = 0; k < n; k++) { const q = k / (n - 1), e = (q - .5) * w, kb = Math.sin(q * PI) * .45 + Math.sin(q * 9 + 1) * .14; P.push(p[0] + dz * e + dx * kb, p[1] - Math.abs(q - .5) * .5, p[2] - dx * e + dz * kb); U.push(q, u, u / top); if (i && k) { const a = b0 + (i - 1) * n + k - 1; I.push(a, a + n, a + n + 1, a, a + n + 1, a + 1); } } }); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('aU', new T.BufferAttribute(new Float32Array(U), 3)); g.setIndex(I); const m = KD.C.malzeme(suVS, suFS, { ayar: { transparent: true, depthWrite: false, side: T.DoubleSide } }); m.blending = T.CustomBlending; m.blendSrc = T.SrcAlphaFactor; m.blendDst = T.OneMinusSrcAlphaFactor; m.blendSrcAlpha = T.ZeroFactor; m.blendDstAlpha = T.OneMinusSrcAlphaFactor; const me = new T.Mesh(g, m); g.computeBoundingSphere(); me.frustumCulled = true; me.updateMatrixWorld(); me.renderOrder = 61; KD.C.sahne.add(me); return me; };
  KD.Yer.push({ ad: 'uluorman', modeller: [['ulu_agac', { adet: 1, uzak: 1200, lod: 62 }], ['dikit1', { adet: 4, uzak: 230, lod: 40 }], ['dikit2', { adet: 4, uzak: 230, lod: 40 }], ['aytasi', { adet: 1, uzak: 160, lod: 40 }], ['kayalik1', { adet: 20, uzak: 420, lod: 60 }], ['kayalik2', { adet: 16, uzak: 420, lod: 60 }], ['kaya1', { adet: 60, uzak: 170, lod: 34 }], ['kaya2', { adet: 40, uzak: 190, lod: 34 }], ['kaya4', { adet: 60, uzak: 80, lod: 26, golge: false }], ['egrelti', { adet: 150, uzak: 34, golge: false }], ['devrik', { adet: 12, uzak: 90, lod: 40 }]],
    koy() {
      const A = KD.Arazi.y, r = KD.M.RNG(372), I = KD.Isiklar; Y.agacO = V.koy('ulu_agac', AX, AZ, AY); Y.aytasiO = V.koy('aytasi', HX, HZ, AY, 1, 1, -.02); Y.tepe.push([AX, Y.agacO.y + 8.0, AZ], [AX, Y.agacO.y + 37.2, AZ]);
      ACI.forEach((a, i) => { const q = AY + PI + a * PI / 180, x = HX + Math.sin(q) * 18, z = HZ + Math.cos(q) * 18, o = V.koy(i % 2 ? 'dikit2' : 'dikit1', x, z, q + PI, [1.16, .98, .92, 1.08, .86, 1.2, 1.0, 1.10][i], .94 + r() * .12, -.10); const l = { x: x - Math.sin(q) * 1.1, y: o.y + 2.3 * o.k, z: z - Math.cos(q) * 1.1, r: 6, alev: 0, g: .55 }; I.push(l); sutun.push({ x, z, o, l, yok: false }); });
      // lider dövüşü: taş koşusuna çarpan dikit yıkılır, yerinde moloz kalır; dövüş yeniden başlarsa hepsi ayağa kalkar
      if (KD.Oyku) { KD.Oyku.sutun = KD.Oyku.sutun || {}; KD.Oyku.sutun[2] = sutun; }
      for (const s of sutun) { s.moloz = [V.koy('kaya4', s.x, s.z, r() * 6, 1.15), V.koy('kaya4', s.x + .7, s.z - .5, r() * 6, .8)]; s.moloz.forEach(m => V.gor(m, false)); }
      KD.on('sutunYikildi', c => { if (!c.moloz) return; V.gor(c.o, false); c.l.sondu = true; c.moloz.forEach(m => V.gor(m, true)); }); KD.on('liderBasla', () => { for (const s of sutun) { s.yok = false; V.gor(s.o, true); s.l.sondu = false; s.moloz.forEach(m => V.gor(m, false)); } });
      I.push({ x: HX, y: A(HX, HZ) + 1.1, z: HZ, r: 7, alev: 0, g: .5 });
      // uçurumun yüzü: arkada boydan boya dilimler (tepeleri uçurumla bir), önlerinde alçak payandalar
      const cizgi = x => { let z = 297; const y0 = Math.min(A(x, 292), A(x - 3, 293), A(x + 3, 293)); while (z < 316 && A(x, z) < (y0 + 37.6) / 2) z += .5; return [z, y0]; };
      for (let x = -90, i = 0; x < 31; x += 6.9 + r() * 1.7, i++) { const [z, y0] = cizgi(x), h = 36.9 - y0; if (h < 5 || Math.abs(x - 5) < 3.2) continue; const iki = h > 10.5; V.koy(iki ? 'kayalik2' : 'kayalik1', x, z + .4, PI + (r() - .5) * .4, iki ? h / 13.1 : h / 9.8, .86 + r() * .24, y0 - A(x, z + .4) - .3); }
      { const [z, y0] = cizgi(5); V.koy('kayalik2', 5.4, z + 2.9, PI - .08, (36.4 - y0) / 13.1, .72, y0 - A(5.4, z + 2.9) - .3); } // çağlayanın arkası
      for (const [x, k, dz] of [[-72, .8, -2.6], [-54.5, .95, -3.0], [-39.5, .8, -2.8], [-25, .62, -2.6], [-7.6, .74, -3.0], [-1.6, .5, -2.4], [11.4, .55, -2.2], [17.5, .82, -2.6]]) { const [z, y0] = cizgi(x); V.koy('kayalik1', x, z + dz, PI + (r() - .5) * .5, k, .9 + r() * .2, y0 - A(x, z + dz) - .3); }
      for (const [z, x, k, ad] of [[352, 61, 1.25, 'kayalik1'], [361, 71, 1.4, 'kayalik2'], [384.5, 76, 1.45, 'kayalik2'], [394, 78, 1.3, 'kayalik1']]) { const alt = Math.max(3, A(x + 9, z)); V.koy(ad, x + 4, z, PI / 2 + (r() - .5) * .3, k * 1.25, .95, alt - A(x + 4, z) + 2); }
      // çağlayanların dibinde yosunlu taşlar
      for (const [x, z, k, ad] of [[2.4, 298.4, 1.0, 'kaya1'], [7.6, 298.2, .85, 'kaya1'], [5.2, 296.6, .8, 'kaya4'], [9.6, 300.2, 1.1, 'kaya2'], [.6, 300.6, 1.0, 'kaya2'], [1.8, 304.8, .7, 'kaya1'], [8.4, 304.9, .75, 'kaya1'], [3.6, 296.0, .9, 'kaya4'], [71.5, 367.0, 1.0, 'kaya1'], [71.0, 377.4, 1.1, 'kaya1'], [90.5, 367.6, 1.2, 'kaya1'], [90.8, 376.2, 1.0, 'kaya1']]) V.koy(ad, x, z, r() * 6, k, 1, -.2);
      Y.su = perde([[[[5, 35.7, 304.4, 0, -1], [5, 35.3, 303.2, 0, -1], [5, 33.6, 302.3, 0, -1], [5, 30.4, 301.6, 0, -1], [5, 26.6, 301.0, 0, -1], [5, 22.8, 300.4, 0, -1], [5, 19.3, 299.8, 0, -1]], [2.6, 4.4]], [[[70.6, 38.0, 372, 1, 0], [73.2, 37.3, 372, 1, 0], [76.0, 32.4, 372, 1, 0], [79.2, 23.8, 372, 1, 0], [82.6, 14.6, 372, 1, 0], [86.4, 7.4, 372, 1, 0], [90.6, 2.3, 372, 1, 0]], [6, 9]]]);
      // halkanın çevresinde eğreltiler, avlunun kıyısında bir devrik gövde (ilk koşuda üstünden atlanır)
      for (let i = 0; i < 46; i++) { const a = r() * 6.283, d = 24.5 + r() * 9, x = HX + Math.sin(a) * d, z = HZ + Math.cos(a) * d; if (Math.abs(KD.M.angDiff(a, AY + PI)) < .5) continue; V.koy('egrelti', x, z, r() * 6, .8 + r() * .6, .9 + r() * .2); }
      for (const [x, z, a, k] of [[-31, 351, .5, 1.0]]) V.koy('devrik', x, z, a, k, 1, -.1);
    } });
})(window.KD);
