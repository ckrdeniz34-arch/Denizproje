/* Zamansal yumuşatmayı sayıyla ölçer: aynı kareyi 32 kez kaydırılmış örneklerle çizer (doğru cevap) ve hareket sonundaki TAA görüntüsüyle karşılaştırır.
   Olc.yol = { uc: ileri uçuş, don: hızlı dönüş, gec: duran kamera önünden geçen kanat }; await Olc.kos('uc', { ad: işlev() ayarları koyar, ... }, seçenek) */
const Olc = window.Olc = {};
Olc.yol = {
  uc: (t, i) => { const y = t - 3, z = -26 * y; Motor.ejKoy(3 * Math.sin(y * 1.3), 14 + Math.sin(y * 2) * 1.2, -14 + z, .12 * Math.sin(y), Math.sin(y * 6.5) * .6, .25 * Math.sin(y * 1.1)); Dene.kam(2 * Math.sin(y * 1.3), 19, 6 + z, 2, -8, 70); },
  don: (t, i) => { const y = t - 3, a = y * 55, k = a * Math.PI / 180; Motor.ejKoy(Math.sin(k) * 19, 13, -20 - Math.cos(k) * 19, k, Math.sin(y * 6.5) * .6, .5); Dene.kam(0, 18, -20, a, -10, 74); },
  gec: (t, i) => { const y = t - 3; Motor.ejKoy(-34 + 52 * y, 15 + 4 * y, -56, 1.5, Math.sin(y * 7) * .7, .2); Dene.kam(0, 16, -16, 0, -2, 62); },
  dur: (t, i) => { Motor.ejKoy(0, 14, -46, 0, .2, .1); Dene.kam(0, 19, -20, 4, -6, 70); },
};
Olc.oku = () => { const C = KK.C, g = C.r.getContext(), w = C.tw, h = C.th, u = new Uint8Array(w * h * 4); g.bindFramebuffer(g.FRAMEBUFFER, null); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, u); return u; };
Olc.maske = () => { const C = KK.C, r = C.r, w = C.tw, h = C.th, f = new Float32Array(w * h * 4); r.setRenderTarget(C.gec[C.gecNo]); const g = r.getContext(); g.readPixels(0, 0, w, h, g.RGBA, g.FLOAT, f); r.setRenderTarget(null); const m = new Uint8Array(w * h); for (let i = 0; i < w * h; i++) m[i] = f[i * 4 + 3] < 0 ? 1 : 0; const k = new Uint8Array(w * h), R = 7; for (let y = R; y < h - R; y++) for (let x = R; x < w - R; x++) { const a = m[y * w + x]; let e = 0; for (let d = 2; d <= R && !e; d += 2) if (m[y * w + x - d] !== a || m[y * w + x + d] !== a || m[(y - d) * w + x] !== a || m[(y + d) * w + x] !== a) e = 1; k[y * w + x] = e ? 2 : a; } return k; };
Olc.hata = (a, b, m) => { const n = m.length, s = [0, 0, 0], c = [0, 0, 0]; for (let i = 0; i < n; i++) { const e = (a[i * 4] - b[i * 4]) ** 2 + (a[i * 4 + 1] - b[i * 4 + 1]) ** 2 + (a[i * 4 + 2] - b[i * 4 + 2]) ** 2; s[m[i]] += e / 3; c[m[i]]++; } const p = i => c[i] ? +(10 * Math.log10(65025 / Math.max(s[i] / c[i], 1e-6))).toFixed(2) : 0; return { dunya: p(0), ejder: p(1), kenar: p(2) }; };
Olc.kos = async (yol, ayarlar, o) => {
  o = Object.assign({ kare: 26, son: 4, ref: 32, oran: .8, tuval: 1.2 }, o); const C = KK.C, f = Olc.yol[yol], R = [], cikti = {}, W = innerWidth, H = innerHeight, kes = C.mSon.uniforms, z = KK.U.uZaman.value;
  // doğru cevap: son kareler, çıktı çözünürlüğünde, çok örnekli
  C.deklansor = 0; C.gecis.uyum.uniforms.uU.value.y = 0; // bulanıklık ve göz uyumu ölçümü bozmasın
  const ad0 = `${Olc.surum || 'a'}-${yol}-${o.kare}-${o.son}-${o.ref}-${o.tuval}-${W}x${H}-${o.sade ? 1 : 0}`, b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); }, coz = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  for (const m of [Motor.kivM, Motor.dumanM, Motor.su]) m.visible = !o.sade;
  C.boyut(W, H, o.tuval, o.tuval); C.foto = o.ref; C.fotoSure = 1e9; Motor.ilk = true; for (let i = 0; i < o.kare; i++) { Motor.t = z.x = 3 + (i + 1) / 60; f(Motor.t, i); if (i >= o.kare - o.son) { const e = await getir(ad0 + '-p' + i); if (e) R.push({ p: coz(e), m: coz(await getir(ad0 + '-m' + i)) }); else { C.ciz(0); const p = Olc.oku(), m = Olc.maske(); R.push({ p, m }); await sakla(ad0 + '-p' + i, b64(p)); await sakla(ad0 + '-m' + i, b64(m)); if (o.resim && i === o.kare - 1) await tampon(yol + '-dogru'); } } }
  C.boyut(W, H, o.oran, o.tuval);
  for (const ad in ayarlar) { ayarlar[ad](); C.kesme(); Motor.ilk = true; Motor.t = 3; let j = 0, top = null, ti = 0, once = null; const G = []; Motor.gez(f, o.kare, 1 / 60, i => { if (i >= o.kare - o.son) G.push(Olc.oku()); }); if (o.resim) await tampon(yol + '-' + ad);
    const h = { dunya: 0, ejder: 0, kenar: 0 }; for (let k = 0; k < o.son; k++) { const e = Olc.hata(G[k], R[k].p, R[k].m); for (const q in h) h[q] += e[q] / o.son; }
    let tit = 0, n = 0; for (let k = 1; k < o.son; k++) { const a = G[k], b = G[k - 1], c = R[k].p, d = R[k - 1].p; for (let i = 0; i < a.length; i += 4) { const e = (a[i + 1] - c[i + 1]) - (b[i + 1] - d[i + 1]); tit += e * e; n++; } } // titreme: hatanın kareden kareye değişimi
    cikti[ad] = `dünya ${h.dunya.toFixed(2)}  ejder ${h.ejder.toFixed(2)}  kenar ${h.kenar.toFixed(2)} dB  titreme ${Math.sqrt(tit / n).toFixed(2)}`; }
  let s = `== ${yol}\n`; for (const a in cikti) s += a.padEnd(18) + cikti[a] + '\n'; yazi(s); return cikti; };
