await dunya({}); const A = KK.AkDev; KK.C.foto = 2; A.koy(120, -690, 20 * Math.PI / 180); const d = Dv(), h = d.h; d.goz = d.gozH = 1; d.kar = d.karH = .22; d.uyku = 0; h.sifirla();
const p = [h.x + Math.sin(h.yon) * 30, h.y + 24, h.z - Math.cos(h.yon) * 30]; for (let i = 0; i < 150; i++) h.adim(1 / 60, ...p); d.ilkA = true; d.adim(0);
const bak = (ad, i, fov) => { const X = h.X, k = A.NO[ad] * 3; Dene.bak(...p, X[k], X[k + 1] - 3, X[k + 2], fov); }; const m = A.G.tas.material, f0 = m.fragmentShader;
bak('onkol_l', 0, 16); KK.Ana.ciz(1, 1 / 60); await kare('olduğu gibi', 852);
for (const [ad, s] of [['yön', 'oRenk = vec4(N0 * .5 + .5, 1.);'], ['renk dokusu', 'oRenk = vec4(texture(uRenkD, vUv).rgb * 3., 1.);'], ['ao', 'oRenk = vec4(vec3(texture(uEkD, vUv).g), 1.);']]) { m.fragmentShader = f0.replace(/oRenk = cik\(sis\(l, vP\)\); }$/, s + ' }'); m.needsUpdate = true; KK.Ana.ciz(1, 1 / 60); await kare(ad, 852); }
await kagit('a', 2); return KK.hatalar ? KK.hatalar.join('\n').slice(0, 1500) : 'ok';
