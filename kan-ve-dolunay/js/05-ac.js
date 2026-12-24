/* gzip açıcı: tarayıcıda DecompressionStream yoksa (eski Safari) paketleri bununla açarız. RFC 1951, RFC 1952. */
(function (KD) {
  'use strict';
  const UB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], UE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
  const MB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], ME = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
  const SIRA = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
  // Huffman ağacı: her uzunlukta kaç kod var ve simgeler kod sırasıyla
  const agac = (uz, n) => { const s = new Uint16Array(16), y = new Uint16Array(16), k = new Uint16Array(n); for (let i = 0; i < n; i++) s[uz[i]]++; s[0] = 0; for (let i = 1; i < 16; i++) y[i] = y[i - 1] + s[i - 1]; for (let i = 0; i < n; i++) if (uz[i]) k[y[uz[i]]++] = i; return { s, k }; };
  KD.gzipAc = b => {
    let i = 10; const bay = b[3]; if (bay & 4) i += 2 + b[i] + (b[i + 1] << 8); if (bay & 8) while (b[i++]) { } if (bay & 16) while (b[i++]) { } if (bay & 2) i += 2;
    const n = b.length, boy = (b[n - 4] | b[n - 3] << 8 | b[n - 2] << 16) + b[n - 1] * 16777216, o = new Uint8Array(boy); let q = 0, bit = 0, say = 0, son = 0, sabitU = null, sabitM = null;
    const al = k => { while (say < k) { bit |= b[i++] << say; say += 8; } const v = bit & (1 << k) - 1; bit >>>= k; say -= k; return v; };
    const coz = a => { let kod = 0, ilk = 0, yer = 0; for (let u = 1; u < 16; u++) { kod |= al(1); const c = a.s[u]; if (kod - c < ilk) return a.k[yer + (kod - ilk)]; yer += c; ilk = ilk + c << 1; kod <<= 1; } throw new Error('gzip bozuk'); };
    while (!son) {
      son = al(1); const tur = al(2); if (tur === 0) { bit = say = 0; const u = b[i] | b[i + 1] << 8; i += 4; o.set(b.subarray(i, i + u), q); i += u; q += u; continue; } if (tur === 3) throw new Error('gzip bozuk'); let U, M;
      if (tur === 1) { if (!sabitU) { const l = new Uint8Array(288); l.fill(8, 0, 144); l.fill(9, 144, 256); l.fill(7, 256, 280); l.fill(8, 280, 288); sabitU = agac(l, 288); sabitM = agac(new Uint8Array(30).fill(5), 30); } U = sabitU; M = sabitM; }
      else { const nu = al(5) + 257, nm = al(5) + 1, nk = al(4) + 4, l = new Uint8Array(320); for (let k = 0; k < nk; k++) l[SIRA[k]] = al(3); const K = agac(l, 19); l.fill(0); for (let k = 0; k < nu + nm;) { const s = coz(K); if (s < 16) l[k++] = s; else { let d = 0, t; if (s === 16) { d = l[k - 1]; t = 3 + al(2); } else t = s === 17 ? 3 + al(3) : 11 + al(7); while (t--) l[k++] = d; } } U = agac(l.subarray(0, nu), nu); M = agac(l.subarray(nu, nu + nm), nm); }
      for (;;) { const s = coz(U); if (s < 256) o[q++] = s; else if (s === 256) break; else { const e = s - 257, u = UB[e] + al(UE[e]), d = coz(M), g = MB[d] + al(ME[d]); for (let k = 0; k < u; k++, q++) o[q] = o[q - g]; } }
    }
    return o.buffer; };
})(window.KD = window.KD || {});
