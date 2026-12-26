/* Dosya yükleme. Tek ikili kap biçimi: .kkv ("KKV1" + başlık boyu + JSON başlık + diziler). Yazan: atolye/kkv.py
   KK.Y.kkv(ad) -> { bilgi, <dizi adı>: TypedArray, ... }   ad: 'veri/' altındaki dosya, uzantısız */
(function (KK) {
  'use strict';
  const Y = KK.Y = { inen: 0, toplam: 0, ilerle: null, kok: 'veri/' };
  const say = n => { Y.inen += n; if (Y.ilerle) Y.ilerle(Y.inen, Y.toplam); }, bekle = ms => new Promise(r => setTimeout(r, ms));
  // Bir dosyayı indir. Ağ koparsa, sunucu tökezlerse ya da on beş saniye tek bayt gelmezse yeniden denenir (beş kez, araları açılarak); gizlenen sayfada iPhone indirmeyi keser: dönülünce sürer. Yarım kalan denemenin baytları sayaçtan düşülür
  // Yayında her dosyanın boyu bellidir (KK.Y0.bayt): telefon önbellekten eski sürümün dosyasını verirse boyu tutmaz, o dosya sunucudan tazelenir. Sunucu dosyaları kendisi değiştiriyorsa (üç dosyanın tazesi de tutmuyorsa) denetim bırakılır
  let boyHata = 0; async function indir(url, taze) {
    for (let i = 0; ; i++) {
      const k = typeof AbortController !== 'undefined' ? new AbortController() : null; let z = 0, n = 0; const kur = () => { clearTimeout(z); if (k) z = setTimeout(() => k.abort(), 15000); };
      try {
        kur(); const r = await fetch(url, Object.assign(k ? { signal: k.signal } : {}, taze ? { cache: 'reload' } : null)); if (!r.ok) { const e = new Error(url + ' ' + r.status); e.kesin = r.status >= 400 && r.status < 500 && r.status !== 408 && r.status !== 429; throw e; }
        if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); clearTimeout(z); say(b.byteLength); return b; }
        const rd = r.body.getReader(), par = []; for (;;) { const { done, value } = await rd.read(); if (done) break; par.push(value); n += value.length; say(value.length); kur(); }
        clearTimeout(z); const u = new Uint8Array(n); let o = 0; for (const p of par) { u.set(p, o); o += p.length; }
        const bk = boyHata < 3 && KK.Y0 && KK.Y0.bayt ? KK.Y0.bayt[url.replace(/^veri\//, '')] : 0; if (bk && bk !== n) { if (taze) boyHata++; else { say(-n); return indir(url, true); } }
        return u.buffer;
      } catch (e) { clearTimeout(z); say(-n); if (e.kesin || i >= 4) throw e.name === 'AbortError' ? new Error('network error: ' + url) : e; await bekle(500 << i); for (let q = 0; document.hidden ? q < 7200 : navigator.onLine === false && q < 24; q++) await bekle(500); }
    }
  }
  // İnen ama okunamayan dosya (bozuk gelmiş, yerine Wi-Fi giriş sayfası konmuş, açılmayan resim) bir kez sunucudan tazelenir. Yine okunmazsa ağ hatası sayılır: oyun yarım dünyayla açılmaz, 'Dosyalar inmedi' der (91-oyun.js dunya). Geliştirirken hata olduğu gibi çıkar
  const okut = async (url, b, oku) => { try { return await oku(b); } catch (e) { if (!KK.Y0) throw e; await bekle(250); const t = await indir(url, true); try { return await oku(t); } catch (h) { throw new Error('failed to fetch: okunamadı ' + url + ' ' + (h && h.message || '')); } } };
  /* Önden indirme: modüller dünyayı sırayla kurar (bellek), dosyalar ise hep birlikte iner. Liste yayın betiğinden gelir (KK.Y0.ilk: başlığa kadar istenen dosyalar, istek sırasıyla). Aynı anda altı istek; bir modül sırası gelmemiş dosyayı isterse o öne geçer */
  const hazirda = {}, sirada = []; let ucan = 0; const itele = () => { while (ucan < 6 && sirada.length) { const u = sirada.shift(); ucan++; const s = hazirda[u] = indir(u), bit = () => { ucan--; itele(); }; s.then(bit, bit); } };
  Y.onden = L => { for (const u of L) if (!hazirda[u] && sirada.indexOf(u) < 0) sirada.push(u); itele(); }; Y.istek = [];
  const govde = url => { if (Y.istek && Y.istek.length < 400) Y.istek.push(url); const s = hazirda[url]; if (s) { delete hazirda[url]; return s.catch(() => indir(url)); } const i = sirada.indexOf(url); if (i >= 0) sirada.splice(i, 1); return indir(url); };
  // Yayında ikili dosyalar paketlerdedir: veri/paket-N.json içinde { ad: gzip + base64 }. KK.Y0.liste: { ad: paket no }; geliştirirken yoktur
  const Y0 = KK.Y0, pak = {}; Y.liste = Y0 ? Y0.liste : null; const paket = n => { const u = `${Y.kok}paket-${n}.json`; return pak[n] || (pak[n] = govde(u).then(b => okut(u, b, b => JSON.parse(new TextDecoder().decode(b)))).catch(e => { delete pak[n]; throw e; })); };
  // gzip açıcı: iOS 16.4'ten eski telefonda DecompressionStream yoktur. Çıkan boy dosyanın sonunda yazar; kod tabloları tek bakışlık
  const gzipAc = u => {
    const L = u.length, n = (u[L - 4] | u[L - 3] << 8 | u[L - 2] << 16 | u[L - 1] << 24) >>> 0, o = new Uint8Array(n); let p = 10, z = 0, b = 0, k = 0, son = 0, sA = null, sD = null; // b: bit havuzu, k: içindeki bit sayısı
    if (u[3] & 4) p += 2 + (u[p] | u[p + 1] << 8); if (u[3] & 8) while (u[p++]); if (u[3] & 16) while (u[p++]); if (u[3] & 2) p += 2;
    const al = c => { while (k < c) { b |= u[p++] << k; k += 8; } const v = b & (1 << c) - 1; b >>>= c; k -= c; return v; };
    const agac = l => { const s = new Uint16Array(16), y = new Uint16Array(16); let en = 0, c = 0; for (const q of l) { s[q]++; if (q > en) en = q; } s[0] = 0; for (let i = 1; i < 16; i++) y[i] = c = c + s[i - 1] << 1; const t = new Uint16Array(1 << en); for (let i = 0; i < l.length; i++) { const q = l[i]; if (!q) continue; let v = y[q]++, r = 0; for (let j = 0; j < q; j++) { r = r << 1 | v & 1; v >>= 1; } for (; r < 1 << en; r += 1 << q) t[r] = i << 4 | q; } return { t, en, m: (1 << en) - 1 }; };
    const oku = a => { while (k < a.en) { b |= u[p++] << k; k += 8; } const e = a.t[b & a.m], q = e & 15; b >>>= q; k -= q; return e >> 4; };
    const LB = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258], LE = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0], DB = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577], SI = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
    while (!son) { son = al(1); const tur = al(2); let A, D;
      if (tur === 0) { p -= k >> 3; b = k = 0; const q = u[p] | u[p + 1] << 8; p += 4; o.set(u.subarray(p, p + q), z); p += q; z += q; continue; }
      if (tur === 1) { if (!sA) { sA = agac(new Uint8Array(288).fill(8).fill(9, 144, 256).fill(7, 256, 280)); sD = agac(new Uint8Array(30).fill(5)); } A = sA; D = sD; }
      else { const nl = al(5) + 257, nd = al(5) + 1, nc = al(4) + 4, c = new Uint8Array(19), l = new Uint8Array(nl + nd); for (let i = 0; i < nc; i++) c[SI[i]] = al(3); const C = agac(c); for (let i = 0; i < nl + nd;) { const s = oku(C); if (s < 16) l[i++] = s; else { const q = s === 16 ? l[i - 1] : 0; let r = s === 16 ? al(2) + 3 : s === 17 ? al(3) + 3 : al(7) + 11; while (r--) l[i++] = q; } } A = agac(l.subarray(0, nl)); D = agac(l.subarray(nl)); }
      for (;;) { const s = oku(A); if (s < 256) o[z++] = s; else if (s === 256) break; else { const i = s - 257; let q = LB[i] + al(LE[i]); const d = oku(D); let y = z - DB[d] - al(d > 3 ? (d >> 1) - 1 : 0); while (q--) o[z++] = o[y++]; } }
      if (z > n || p > L) throw new Error('gzip bozuk'); }
    return o.buffer; };
  const ac = async t => { let u; if (Uint8Array.fromBase64) u = Uint8Array.fromBase64(t); else { const s = atob(t); u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); } if (u[0] !== 31 || u[1] !== 139) return u.buffer; if (typeof DecompressionStream === 'undefined') return gzipAc(u); return await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
  // kullanılan parçanın yazısı bırakılır (hepsi 16 MB tutar); aynı parça sonra yeniden istenirse paket baştan iner (önbellekten)
  Y.ikili = async ad => { if (Y.liste && ad in Y.liste) { const n = Y.liste[ad]; let p = await paket(n); if (p[ad] === null) { delete pak[n]; p = await paket(n); } const t = p[ad]; if (t.length > 2e5) p[ad] = null; return ac(t); } return govde(Y.kok + ad); };
  Y.json = async ad => JSON.parse(new TextDecoder().decode(await Y.ikili(ad)));
  const TIP = { f4: Float32Array, i2: Int16Array, u2: Uint16Array, i1: Int8Array, u1: Uint8Array, u4: Uint32Array, i4: Int32Array };
  Y.kkvAc = b => {
    const u = new Uint32Array(b, 0, 2); if (u[0] !== 0x31564b4b) throw new Error('kkv değil'); const h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, u[1]))), bas = 8 + u[1], o = { bilgi: h.bilgi, sekil: {} };
    for (const d of h.diziler) { const T = TIP[d.t]; let a; if (d.fark) { // komşu farkı ve bayt düzlemleri: iyi sıkışır, açarken toplanır
        const n = d.n, k = d.adim, g = T.BYTES_PER_ELEMENT, h8 = new Uint8Array(b, bas + d.o, n * g); a = new T(n); const s = new Int32Array(k); for (let i = 0; i < n; i++) { let v = h8[i]; if (g > 1) v |= h8[n + i] << 8; if (g > 2) v |= h8[2 * n + i] << 16 | h8[3 * n + i] << 24; v = v >>> 1 ^ -(v & 1); const c = i % k; s[c] = s[c] + v | 0; a[i] = s[c]; }
      } else a = new T(b, bas + d.o, d.n); o[d.ad] = a; o.sekil[d.ad] = d.s; }
    return o; };
  // yayında büyük bayt dizileri (saydamlık, yön haritaları) webp düzlemleri olarak ayrı iner: KK.Y0.kkvR = { 'bitki_ek': { a: { d, w, h } } }. Çağıran fark etmez, dizi yerine konur
  Y.kkv = async ad => { const R = Y0 && Y0.kkvR && Y0.kkvR[ad], [o] = await Promise.all([Y.ikili(ad + '.kkv').then(Y.kkvAc)].concat(R ? Object.keys(R).map(a => blob(ad + '.' + a)) : [])); if (R) for (const a in R) { const D = R[a], p = await birlestir(ad + '.' + a, D), n = D.w * D.h, u = new Uint8Array(n * D.d); if (D.d === 4) u.set(p); else for (let i = 0; i < n; i++) for (let k = 0; k < D.d; k++) u[i * D.d + k] = p[i * 4 + k]; o[a] = u; o.sekil[a] = [D.h, D.w, D.d]; } return o; };
  /* resim: ImageBitmap döner (renk dönüşümü ve alfa çarpımı yok). Kaynakta png, yayında webp.
     Yayında iki tür vardır (KK.Y0.resim[ad]): yoksa düz renk resmi; { d: düzlem sayısı, w, h } ise veri dokusu: kanallar gri düzlemler halinde alt alta durur (webp renk kanallarını yarı boyda sakladığı için normaller ve ölçüler ayrı tutulur) */
  const BIT = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, resimYol = ad => Y.kok + ad + (Y0 ? '.webp' : '.png'), blobla = b => b instanceof Blob ? b : new Blob([b], { type: Y0 ? 'image/webp' : 'image/png' }), blob0 = async ad => blobla(await govde(resimYol(ad)));
  // aynı resmi iki modül isterse (ejderha ile yavrusu) bir kez iner: sıkıştırılmış hali kısa süre tutulur
  const elde = {}, blob = ad => { if (elde[ad]) return elde[ad]; const s = elde[ad] = blob0(ad), sil = () => { if (elde[ad] === s) delete elde[ad]; }; s.then(() => setTimeout(sil, 15000), sil); return s; };
  const coz = async (b, ...kes) => { try { return await createImageBitmap(b, ...kes, BIT); } catch (e) { if (kes.length) throw e; return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
  const cozAd = (ad, b) => okut(resimYol(ad), b, b => coz(blobla(b)));
  // resim çözmek yer: 2048'lik üç düzlemli bir doku açılırken 50 MB tutar. İndirme koşut gider, çözüp karta yükleme aynı anda en çok üç resimle
  let acikS = 0; const bekS = [], gir = () => acikS < 3 ? (acikS++, null) : new Promise(r => bekS.push(r)), cik = () => { const r = bekS.shift(); if (r) r(); else acikS--; };
  Y.resim = async ad => cozAd(ad, await blob(ad)); const duz = ad => Y0 && Y0.resim ? Y0.resim[ad] : null;
  const tuval = (w, h) => (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h })).getContext('2d', { willReadFrequently: true, alpha: false });
  // düzlemleri işlemcide birleştir -> Uint8Array rgba
  const birlestir = async (ad, D, bl) => { const b = bl || await blob(ad), o = new Uint8Array(D.w * D.h * 4).fill(255), x = tuval(D.w, D.h), r = await cozAd(ad, b); for (let k = 0; k < D.d; k++) { x.drawImage(r, 0, k * D.h, D.w, D.h, 0, 0, D.w, D.h); const g = x.getImageData(0, 0, D.w, D.h).data; for (let i = 0, n = D.w * D.h; i < n; i++) o[i * 4 + k] = g[i * 4]; } if (r.close) r.close(); x.canvas.width = x.canvas.height = 1; return o; };
  const ayarla = (t, o, T) => { t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.tekrar ? T.RepeatWrapping : T.ClampToEdgeWrapping; if (o.yatay) t.wrapS = T.RepeatWrapping; t.generateMipmaps = o.mip !== false; t.minFilter = o.nokta ? T.NearestFilter : o.mip === false ? T.LinearFilter : T.LinearMipmapLinearFilter; t.magFilter = o.nokta ? T.NearestFilter : T.LinearFilter; t.anisotropy = o.aniso || 1; return t; };
  /* düzeye göre küçük iner (bellek: Y 420, O 260, D 150 MB'ı geçmesin). KUCUK: ad deseni -> en büyük en, piksel [D, O, Y]; ilk uyan. Düzey yüklerken okunur: çökme bekçisi (61-kalite.js) düzeyi düşürdüyse dokular da küçük iner */
  Y.KUCUK = [[/^su_buz$/, 512, 512, 1024], [/^ejder_kanat_normal/, 512, 1024, 1024], [/^ejder_.*_(renk|normal)$/, 1024, 1024, 2048], [/^ejder_.*_ek$/, 512, 512, 1024], [/^arazi_.*_renk$/, 1024, 1024, 2048], [/^arazi_.*_katman$/, 512, 1024, 1024], [/^arazi_.*_iz$/, 512, 512, 1024], [/^kanatli_/, 512, 1024, 1024], [/^gok_(?!.*_k$)/, 2048, 4096, 4096], [/^(su_doku|su_lav|birlik_renk|arac_yumurta)$/, 512, 512, 1024], [/^akdev_ek$/, 512, 512, 1024], [/^akdev_/, 1024, 1024, 2048]];
  // kaçta bir küçülecek: 1, 2 ya da 4
  const pay = (ad, w) => { const q = KK.Kalite && KK.Kalite.duzey; if (q === undefined) return 1; for (const k of Y.KUCUK) if (k[0].test(ad)) { const n = w / k[1 + q]; return n > 2.1 ? 4 : n > 1.05 ? 2 : 1; } return 1; };
  // işlemciden yüklenen dokular (dizi katmanları, elle kurulmuş mip'ler): çizerin initTexture'ı yüklemeden önce buraya sorar. D ve O'da 512 ve üstü renk ve yüzey katmanları ile film kareleri yarı boy iner
  Y.hafiflet = t => {
    const q = KK.Kalite && KK.Kalite.duzey, I = t.image; if (!(q < 2) || !I || !I.data || t.type !== THREE.UnsignedByteType || t._hafif) return; const w = I.width, h = I.height;
    if (t.mipmaps && t.mipmaps.length > 1 && t.mipmaps[0].data && w >= 1024) { t.mipmaps.shift(); t.image = { data: t.mipmaps[0].data, width: w >> 1, height: h >> 1 }; t._hafif = true; return; } // kapsaması korunmuş mip'ler: en üsttekini bırak
    const n = I.depth || 1, k = I.data.length / (w * h * n); const dizi = t.isDataArrayTexture; if (!(dizi || t.isDataTexture) || !t.generateMipmaps || w & 1 || h & 1 || !(dizi ? k === 4 && n <= 6 && (w >= 1024 || w >= 512 && (n > 3 || q === 0)) || q === 0 && w >= 128 && n > 6 && w <= 512 : q === 0 && k === 4 && w >= 1024)) return;
    const W = w >> 1, H = h >> 1, d = I.data, o = new Uint8Array(W * H * n * k), ss = w * k; let z = 0; for (let c = 0; c < n; c++) for (let y = 0; y < H; y++) { let i = (c * h + y * 2) * ss; for (let x = 0; x < W; x++, i += 2 * k) for (let e = 0; e < k; e++) { const a = i + e; o[z++] = d[a] + d[a + k] + d[a + ss] + d[a + ss + k] + 2 >> 2; } }
    t.image = { data: o, width: W, height: H, depth: n }; t._hafif = true; };
  /* doku(ad, { srgb, tekrar, yatay, mip, aniso, nokta }) -> THREE.Texture. Resmin üst satırı v = 0'dır (flipY yok): Python'da satır 0 -> v 0. Renk dokularında srgb: true, veri dokularında (normal, pürüz, yükseklik) verme */
  Y.doku = async (ad, o) => { const bl = await blob(ad); await gir(); try { return await dokuYap(ad, o || {}, bl); } finally { cik(); } };
  const dokuYap = async (ad, o, bl) => { const T = THREE, D = duz(ad), r = KK.C && KK.C.r;
    if (D) { const g = r && r.getContext(); if (r && D.h * D.d <= g.getParameter(g.MAX_TEXTURE_SIZE)) { // ekran kartında birleştir
        const b = await cozAd(ad, bl), K = pay(ad, D.w), s = new T.Texture(b); s.flipY = false; s.premultiplyAlpha = false; s.colorSpace = T.NoColorSpace; s.generateMipmaps = false; s.minFilter = s.magFilter = T.NearestFilter; s.needsUpdate = true; const h = new T.WebGLRenderTarget(D.w / K, D.h / K, { depthBuffer: false, stencilBuffer: false, format: D.d === 1 ? T.RedFormat : D.d === 2 ? T.RGFormat : T.RGBAFormat }); ayarla(h.texture, o, T); /* tek ve iki kanallı veri R8, RG8 durur: okuyan aynı değeri görür, yer dörtte bir ya da yarı */
        if (!Y.mBir) Y.mBir = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'in vec3 position; void main(){ gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; precision highp int; uniform highp sampler2D t; uniform int uD, uH, uK; out vec4 o; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * uK; vec4 c = vec4(0.); for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { if (i >= uK || j >= uK) continue; ivec2 q = p + ivec2(i, j); c += vec4(texelFetch(t, q, 0).r, uD > 1 ? texelFetch(t, q + ivec2(0, uH), 0).r : 0., uD > 2 ? texelFetch(t, q + ivec2(0, uH * 2), 0).r : 0., uD > 3 ? texelFetch(t, q + ivec2(0, uH * 3), 0).r : 1.); } o = c / float(uK * uK); }', uniforms: { t: { value: null }, uD: { value: 0 }, uH: { value: 0 }, uK: { value: 1 } }, depthTest: false, depthWrite: false });
        const u = Y.mBir.uniforms; u.t.value = s; u.uD.value = D.d; u.uH.value = D.h; u.uK.value = K; KK.C.ekran(Y.mBir, h); r.setRenderTarget(null); u.t.value = null; s.dispose(); if (b.close) b.close(); h.texture.addEventListener('dispose', () => h.dispose()); return h.texture; }
      const t = ayarla(new T.DataTexture(await birlestir(ad, D, bl), D.w, D.h), o, T); t.needsUpdate = true; if (r) r.initTexture(t); return t; }
    const b = await cozAd(ad, bl), K = r ? pay(ad, b.width) : 1; if (K > 1) { // renk resmi: geçici dokudan yarı (ya da çeyrek) boy hedefe süzerek çiz; srgb olan srgb kalır, ortalama doğrusal ışıkta alınır
      const s = new T.Texture(b); s.flipY = false; s.premultiplyAlpha = false; s.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; s.generateMipmaps = false; s.minFilter = s.magFilter = T.NearestFilter; s.needsUpdate = true; const h = new T.WebGLRenderTarget(Math.max(1, Math.round(b.width / K)), Math.max(1, Math.round(b.height / K)), { depthBuffer: false, stencilBuffer: false }); ayarla(h.texture, o, T);
      if (!Y.mKuc) Y.mKuc = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'in vec3 position; void main(){ gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; precision highp int; uniform highp sampler2D t; uniform int uK; out vec4 o; void main(){ ivec2 p = ivec2(gl_FragCoord.xy) * uK; vec4 c = vec4(0.); for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) { if (i >= uK || j >= uK) continue; c += texelFetch(t, p + ivec2(i, j), 0); } o = c / float(uK * uK); }', uniforms: { t: { value: null }, uK: { value: 2 } }, depthTest: false, depthWrite: false });
      Y.mKuc.uniforms.t.value = s; Y.mKuc.uniforms.uK.value = K; KK.C.ekran(Y.mKuc, h); r.setRenderTarget(null); Y.mKuc.uniforms.t.value = null; s.dispose(); if (b.close) b.close(); h.texture.addEventListener('dispose', () => h.dispose()); return h.texture; }
    const t = ayarla(new T.Texture(b), o, T); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; if (r) { r.initTexture(t); if (b.close) b.close(); } return t; };
  /* dizi([adlar], ayar) -> sampler2DArray: aynı boyda resimler, adların sırası katman sırası (varsayılan: tekrar eden) */
  Y.dizi = async (adlar, o) => { o = o || {}; const T = THREE; let d = null, w = 0, h = 0, x = null; for (let i = 0; i < adlar.length; i++) { const D = duz(adlar[i]); let p; if (D) { p = await birlestir(adlar[i], D); w = D.w; h = D.h; } else { const b = await Y.resim(adlar[i]); w = b.width; h = b.height; x = x || tuval(w, h); x.drawImage(b, 0, 0); p = x.getImageData(0, 0, w, h).data; if (b.close) b.close(); } d = d || new Uint8Array(w * h * 4 * adlar.length); d.set(p, w * h * 4 * i); }
    const t = new T.DataArrayTexture(d, w, h, adlar.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; ayarla(t, Object.assign({ tekrar: true }, o), T); t.needsUpdate = true; if (KK.C && KK.C.r) { KK.C.r.initTexture(t); t.image.data = null; } return t; };
  if (Y0 && Y0.ilk) Y.onden(Y0.ilk);
})(window.KK);
