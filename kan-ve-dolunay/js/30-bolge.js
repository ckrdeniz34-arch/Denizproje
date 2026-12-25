/* Bölgeler: on bir yer, sahipleri ve toprağın rengini tutan harita. Bölge el değiştirince renk, taştan dışarı doğru bir dalgayla yayılır. */
(function (KD) {
  'use strict';
  const T = THREE, D = KD.DUNYA, N = 256, H = D.boy / N, B = KD.Bolge = { V: 1, K: 2 }; // sahip: 0 sahipsiz, 1 vampir, 2 kurt
  // no, ad, taşın yeri; ek: Türkçe çekimler (koddan ek üretilmez)
  B.liste = [
    { no: 1, id: 'kizilkale', ad: 'Kızılkale', x: 0, z: -390, r: 105, yuva: 1 }, { no: 2, id: 'uluorman', ad: 'Uluorman', x: 0, z: 385, r: 105, yuva: 2 }, { no: 3, id: 'gulbahcesi', ad: 'Gül Bahçesi', x: -250, z: -260 }, { no: 4, id: 'mezarlik', ad: 'Eski Mezarlık', x: 260, z: -250 }, { no: 5, id: 'sislikoy', ad: 'Sisliköy', x: -330, z: 0 }, { no: 6, id: 'gumusgol', ad: 'Gümüşgöl', x: 0, z: 16 },
    { no: 7, id: 'kervansaray', ad: 'Kervansaray', x: 330, z: -10 }, { no: 8, id: 'degirmentepe', ad: 'Değirmentepe', x: -262, z: 262 }, { no: 9, id: 'maden', ad: 'Eski Maden', x: 270, z: 260 }, { no: 10, id: 'taskopru', ad: 'Taşköprü', x: 0, z: -190 }, { no: 11, id: 'karacam', ad: 'Karaçam', x: -15, z: 235 }];
  B.id = {}; B.no = []; B.liste.forEach((b, i) => { B.id[b.id] = b; B.no[b.no] = b; b.i = i; b.sahip = 0; });
  B.komsu = { 10: [1, 3, 4, 6], 3: [1, 10, 5], 4: [1, 10, 7], 5: [3, 6, 8], 6: [5, 7, 10, 11], 7: [4, 6, 9], 8: [5, 11, 2], 9: [7, 11, 2], 11: [6, 8, 9, 2], 1: [3, 4, 10], 2: [8, 9, 11] };
  let A, W, I, D0; // harita, ağırlıklar (hücre başına 3 bölge), taşa uzaklık için geçici
  B.kur = () => {
    A = new Uint8Array(N * N * 4); W = new Float32Array(N * N * 3); I = new Uint8Array(N * N * 3); const n = B.liste.length, w = new Float32Array(n), s = (x, y) => { const f = (a, b) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); }, i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v); return (f(i, j) * (1 - a) + f(i + 1, j) * a) * (1 - b) + (f(i, j + 1) * (1 - a) + f(i + 1, j + 1) * a) * b - 0.5; };
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { // sınırlar gürültüyle kıvrılır
        const x0 = (i + 0.5) * H - D.yari, z0 = (j + 0.5) * H - D.yari, x = x0 + s(x0 / 46, z0 / 46) * 46 + s(x0 / 17 + 9, z0 / 17) * 12, z = z0 + s(x0 / 46 + 5, z0 / 46 + 7) * 46 + s(x0 / 17, z0 / 17 + 3) * 12; let top = 0; for (let k = 0; k < n; k++) { const b = B.liste[k], d = Math.hypot(x - b.x, z - b.z) - (b.yuva ? 34 : 0); top += w[k] = Math.exp(-d / 13); }
        const q = (j * N + i) * 3; let kal = 0; for (let e = 0; e < 3; e++) { let m = 0; for (let k = 1; k < n; k++) if (w[k] > w[m]) m = k; I[q + e] = m; W[q + e] = w[m] / top; kal += W[q + e]; w[m] = 0; } const dis = KD.M.smooth(560, 470, Math.hypot(x0, z0)); for (let e = 0; e < 3; e++) W[q + e] *= dis / kal; }
    B.doku = KD.C.veriDoku(A, N, N, T.RGBAFormat, T.UnsignedByteType); KD.U.uBolge.value = B.doku; B.boya();
  };
  // bütün haritayı şimdiki sahiplere göre boya
  B.boya = () => { for (let q = 0; q < N * N; q++) { let v = 0, k = 0; for (let e = 0; e < 3; e++) { const o = B.liste[I[q * 3 + e]].sahip, w = W[q * 3 + e]; if (o === 1) v += w; else if (o === 2) k += w; } A[q * 4] = v * 255; A[q * 4 + 1] = k * 255; A[q * 4 + 2] = 0; } B.doku.needsUpdate = true; };
  B.yerde = (x, z) => { const i = Math.floor((x + D.yari) / H), j = Math.floor((z + D.yari) / H); return i < 0 || j < 0 || i >= N || j >= N ? null : B.liste[I[(j * N + i) * 3]]; };
  // noktadaki renk payları: o[0] vampir, o[1] kurt (0..1)
  B.pay = (x, z, o) => { const i = KD.M.clamp(Math.floor((x + D.yari) / H), 0, N - 1), j = KD.M.clamp(Math.floor((z + D.yari) / H), 0, N - 1), q = (j * N + i) * 4; o[0] = A[q] / 255; o[1] = A[q + 1] / 255; return o; };
  B.sahipSay = o => { let n = 0; for (const b of B.liste) if (!b.yuva && b.sahip === o) n++; return n; };
  // fetih dalgası: b bölgesi yeni sahibine geçer. Halka taştan çıkar: önce 38 m/sn, 120 m'den sonra 95 m/sn
  B.dalga = null;
  B.dalgaSoluk = true; B.al = (b, sahip, hemen) => { if (B.dalga) { B.dalga = null; B.boya(); } const eski = b.sahip; b.sahip = sahip; if (sahip === 1) KD.U.uDalgaR.value.set(.52, .05, .07); else KD.U.uDalgaR.value.set(.13, .48, .52); if (hemen) { B.boya(); return; } B.dalga = { b, eski, yeni: sahip, x: b.tx === undefined ? b.x : b.tx, z: b.tz === undefined ? b.z : b.tz, t: 0, r: 0 }; };
  B.guncelle = dt => {
    const d = B.dalga; if (!d) return; d.t += dt; d.r = d.t < 3.16 ? d.t * 38 : 120 + (d.t - 3.16) * 95; const en = 15, son = d.r > 420, bi = d.b.i;
    // bölgenin hücreleri taşa uzaklığına göre 8 metrelik kuşaklarda durur: her karede yalnız dalganın üstünden geçtiği kuşaklar yazılır, film boyunca bütün harita taranmaz
    if (!d.K) { d.K = []; d.rz = 0; for (let q = 0; q < N * N; q++) { if (I[q * 3] !== bi && I[q * 3 + 1] !== bi && I[q * 3 + 2] !== bi) continue; const x = (q % N + 0.5) * H - D.yari - d.x, z = ((q / N | 0) + 0.5) * H - D.yari - d.z, n = Math.sqrt(x * x + z * z) >> 3; (d.K[n] || (d.K[n] = [])).push(q); } }
    const n1 = son ? d.K.length - 1 : Math.min(d.K.length - 1, d.r + 8 >> 3); let n = Math.max(0, d.rz - 20 >> 3); d.rz = d.r;
    for (; n <= n1; n++) for (let t = 0, L = d.K[n] || []; t < L.length; t++) { const q = L[t], q3 = q * 3, x = (q % N + 0.5) * H - D.yari - d.x, z = ((q / N | 0) + 0.5) * H - D.yari - d.z, m = Math.sqrt(x * x + z * z), g = son ? 1 : KD.M.clamp((d.r - m) / en, 0, 1); let v = 0, k = 0, p = 0;
        for (let e = 0; e < 3; e++) { const c = I[q3 + e], w = W[q3 + e]; if (c === bi) { p = w; if (d.yeni === 1) v += w * g; else if (d.yeni === 2) k += w * g; if (d.eski === 1) v += w * (1 - g); else if (d.eski === 2) k += w * (1 - g); } else { const o = B.liste[c].sahip; if (o === 1) v += w; else if (o === 2) k += w; } }
        A[q * 4] = v * 255; A[q * 4 + 1] = k * 255; const c = 1 - Math.abs(d.r - 6 - m) / 13; A[q * 4 + 2] = son || c <= 0 ? 0 : c * p * 255; }
    B.doku.needsUpdate = true; if (son) { B.dalga = null; KD.yay('dalgaBitti', d.b); }
  };
})(window.KD);
