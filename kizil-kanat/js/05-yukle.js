/* Dosya yükleme. Tek ikili kap biçimi: .kkv ("KKV1" + başlık boyu + JSON başlık + diziler). Yazan: atolye/kkv.py
   KK.Y.kkv(ad) -> { bilgi, <dizi adı>: TypedArray, ... }   ad: 'veri/' altındaki dosya, uzantısız */
(function (KK) {
  'use strict';
  const Y = KK.Y = { inen: 0, toplam: 0, ilerle: null, kok: 'veri/' };
  const say = n => { Y.inen += n; if (Y.ilerle) Y.ilerle(Y.inen, Y.toplam); };
  async function govde(url) {
    for (let i = 0; ; i++) {
      try {
        const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
        if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); say(b.byteLength); return b; }
        const rd = r.body.getReader(), par = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; par.push(value); n += value.length; say(value.length); }
        const u = new Uint8Array(n); let o = 0; for (const p of par) { u.set(p, o); o += p.length; } return u.buffer;
      } catch (e) { if (i >= 2) throw e; await new Promise(r => setTimeout(r, 500 * (i + 1))); }
    }
  }
  // Yayında ikili dosyalar paketlerdedir: veri/paket-N.json içinde { ad: gzip + base64 }. KK.Y0.liste: { ad: paket no }; geliştirirken yoktur
  const Y0 = KK.Y0, pak = {}; Y.liste = Y0 ? Y0.liste : null; const paket = n => pak[n] || (pak[n] = govde(`${Y.kok}paket-${n}.json`).then(b => JSON.parse(new TextDecoder().decode(b))).catch(e => { delete pak[n]; throw e; }));
  Y.onden = n => { if (Y.liste) paket(n).catch(() => { }); };
  const ac = async t => { const s = atob(t), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); if (u[0] !== 31 || u[1] !== 139) return u.buffer; if (typeof DecompressionStream === 'undefined') return KK.gzipAc(u); return await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
  Y.ikili = async ad => { if (Y.liste && ad in Y.liste) { const p = await paket(Y.liste[ad]), t = p[ad]; return ac(t); } return govde(Y.kok + ad); };
  Y.json = async ad => JSON.parse(new TextDecoder().decode(await Y.ikili(ad)));
  const TIP = { f4: Float32Array, i2: Int16Array, u2: Uint16Array, i1: Int8Array, u1: Uint8Array, u4: Uint32Array, i4: Int32Array };
  Y.kkvAc = b => {
    const u = new Uint32Array(b, 0, 2); if (u[0] !== 0x31564b4b) throw new Error('kkv değil'); const h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, u[1]))), bas = 8 + u[1], o = { bilgi: h.bilgi, sekil: {} };
    for (const d of h.diziler) { const T = TIP[d.t]; let a; if (d.fark) { // komşu farkı ve bayt düzlemleri: iyi sıkışır, açarken toplanır
        const n = d.n, k = d.adim, g = T.BYTES_PER_ELEMENT, h8 = new Uint8Array(b, bas + d.o, n * g); a = new T(n); const s = new Int32Array(k); for (let i = 0; i < n; i++) { let v = h8[i]; if (g > 1) v |= h8[n + i] << 8; if (g > 2) v |= h8[2 * n + i] << 16 | h8[3 * n + i] << 24; v = v >>> 1 ^ -(v & 1); const c = i % k; s[c] = s[c] + v | 0; a[i] = s[c]; }
      } else a = new T(b, bas + d.o, d.n); o[d.ad] = a; o.sekil[d.ad] = d.s; }
    return o; };
  Y.kkv = async ad => Y.kkvAc(await Y.ikili(ad + '.kkv'));
  /* resim: ImageBitmap döner (renk dönüşümü ve alfa çarpımı yok). Kaynakta png, yayında webp.
     Yayında iki tür vardır (KK.Y0.resim[ad]): yoksa düz renk resmi; { d: düzlem sayısı, w, h } ise veri dokusu: kanallar gri düzlemler halinde alt alta durur (webp renk kanallarını yarı boyda sakladığı için normaller ve ölçüler ayrı tutulur) */
  const BIT = { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }, blob = async ad => new Blob([await govde(Y.kok + ad + (Y0 ? '.webp' : '.png'))], { type: Y0 ? 'image/webp' : 'image/png' });
  const coz = async (b, ...kes) => { try { return await createImageBitmap(b, ...kes, BIT); } catch (e) { if (kes.length) throw e; return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
  // resim çözmek yer: 2048'lik üç düzlemli bir doku açılırken 50 MB tutar. İndirme koşut gider, çözüp karta yükleme aynı anda en çok üç resimle
  let acikS = 0; const bekS = [], gir = () => acikS < 3 ? (acikS++, null) : new Promise(r => bekS.push(r)), cik = () => { const r = bekS.shift(); if (r) r(); else acikS--; };
  Y.resim = async ad => coz(await blob(ad)); const duz = ad => Y0 && Y0.resim ? Y0.resim[ad] : null;
  const tuval = (w, h) => (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h })).getContext('2d', { willReadFrequently: true, alpha: false });
  // düzlemleri işlemcide birleştir -> Uint8Array rgba
  const birlestir = async (ad, D, bl) => { const b = bl || await blob(ad), o = new Uint8Array(D.w * D.h * 4).fill(255), x = tuval(D.w, D.h); for (let k = 0; k < D.d; k++) { const r = await coz(b, 0, k * D.h, D.w, D.h); x.drawImage(r, 0, 0); if (r.close) r.close(); const g = x.getImageData(0, 0, D.w, D.h).data; for (let i = 0, n = D.w * D.h; i < n; i++) o[i * 4 + k] = g[i * 4]; } return o; };
  const ayarla = (t, o, T) => { t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.tekrar ? T.RepeatWrapping : T.ClampToEdgeWrapping; if (o.yatay) t.wrapS = T.RepeatWrapping; t.generateMipmaps = o.mip !== false; t.minFilter = o.nokta ? T.NearestFilter : o.mip === false ? T.LinearFilter : T.LinearMipmapLinearFilter; t.magFilter = o.nokta ? T.NearestFilter : T.LinearFilter; t.anisotropy = o.aniso || 1; return t; };
  /* doku(ad, { srgb, tekrar, yatay, mip, aniso, nokta }) -> THREE.Texture. Resmin üst satırı v = 0'dır (flipY yok): Python'da satır 0 -> v 0. Renk dokularında srgb: true, veri dokularında (normal, pürüz, yükseklik) verme */
  Y.doku = async (ad, o) => { const bl = await blob(ad); await gir(); try { return await dokuYap(ad, o || {}, bl); } finally { cik(); } };
  const dokuYap = async (ad, o, bl) => { const T = THREE, D = duz(ad), r = KK.C && KK.C.r;
    if (D) { const g = r && r.getContext(); if (r && D.h * D.d <= g.getParameter(g.MAX_TEXTURE_SIZE)) { // ekran kartında birleştir
        const b = await coz(bl), s = new T.Texture(b); s.flipY = false; s.premultiplyAlpha = false; s.colorSpace = T.NoColorSpace; s.generateMipmaps = false; s.minFilter = s.magFilter = T.NearestFilter; s.needsUpdate = true; const h = new T.WebGLRenderTarget(D.w, D.h, { depthBuffer: false, stencilBuffer: false }); ayarla(h.texture, o, T);
        if (!Y.mBir) Y.mBir = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'in vec3 position; void main(){ gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp float; precision highp int; uniform highp sampler2D t; uniform int uD, uH; out vec4 o; void main(){ ivec2 p = ivec2(gl_FragCoord.xy); o = vec4(texelFetch(t, p, 0).r, uD > 1 ? texelFetch(t, p + ivec2(0, uH), 0).r : 0., uD > 2 ? texelFetch(t, p + ivec2(0, uH * 2), 0).r : 0., uD > 3 ? texelFetch(t, p + ivec2(0, uH * 3), 0).r : 1.); }', uniforms: { t: { value: null }, uD: { value: 0 }, uH: { value: 0 } }, depthTest: false, depthWrite: false });
        const u = Y.mBir.uniforms; u.t.value = s; u.uD.value = D.d; u.uH.value = D.h; KK.C.ekran(Y.mBir, h); r.setRenderTarget(null); u.t.value = null; s.dispose(); if (b.close) b.close(); h.texture.addEventListener('dispose', () => h.dispose()); return h.texture; }
      const t = ayarla(new T.DataTexture(await birlestir(ad, D, bl), D.w, D.h), o, T); t.needsUpdate = true; if (r) r.initTexture(t); return t; }
    const b = await coz(bl), t = ayarla(new T.Texture(b), o, T); t.flipY = false; t.premultiplyAlpha = false; t.needsUpdate = true; if (r) { r.initTexture(t); if (b.close) b.close(); } return t; };
  /* dizi([adlar], ayar) -> sampler2DArray: aynı boyda resimler, adların sırası katman sırası (varsayılan: tekrar eden) */
  Y.dizi = async (adlar, o) => { o = o || {}; const T = THREE; let d = null, w = 0, h = 0, x = null; for (let i = 0; i < adlar.length; i++) { const D = duz(adlar[i]); let p; if (D) { p = await birlestir(adlar[i], D); w = D.w; h = D.h; } else { const b = await Y.resim(adlar[i]); w = b.width; h = b.height; x = x || tuval(w, h); x.drawImage(b, 0, 0); p = x.getImageData(0, 0, w, h).data; if (b.close) b.close(); } d = d || new Uint8Array(w * h * 4 * adlar.length); d.set(p, w * h * 4 * i); }
    const t = new T.DataArrayTexture(d, w, h, adlar.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; ayarla(t, Object.assign({ tekrar: true }, o), T); t.needsUpdate = true; if (KK.C && KK.C.r) { KK.C.r.initTexture(t); t.image.data = null; } return t; };
})(window.KK);
