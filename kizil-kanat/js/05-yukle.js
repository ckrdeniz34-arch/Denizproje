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
  // resim: ImageBitmap döner (renk dönüşümü ve alfa çarpımı yok). Kaynakta png, yayında webp
  Y.resim = async ad => { const b = new Blob([await govde(Y.kok + ad + (Y0 ? '.webp' : '.png'))], { type: Y0 ? 'image/webp' : 'image/png' }); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
  /* doku: { srgb, tekrar, mip, aniso, nokta }. Yükleyip THREE.Texture döner. Resmin üst satırı v = 0'dır (flipY yok): Python'da satır 0 -> v 0 */
  Y.doku = async (ad, o) => { o = o || {}; const T = THREE, b = await Y.resim(ad), t = new T.Texture(b); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.tekrar ? T.RepeatWrapping : T.ClampToEdgeWrapping; if (o.yatay) t.wrapS = T.RepeatWrapping; t.generateMipmaps = o.mip !== false; t.minFilter = o.nokta ? T.NearestFilter : o.mip === false ? T.LinearFilter : T.LinearMipmapLinearFilter; t.magFilter = o.nokta ? T.NearestFilter : T.LinearFilter; t.anisotropy = o.aniso || 1; t.needsUpdate = true; if (KK.C && KK.C.r) { KK.C.r.initTexture(t); if (b.close) b.close(); } return t; };
  /* doku dizisi: aynı boyda resimler -> sampler2DArray. adlar: resim adları */
  Y.dizi = async (adlar, o) => { o = o || {}; const T = THREE, bs = []; for (const a of adlar) bs.push(await Y.resim(a)); const w = bs[0].width, h = bs[0].height, d = new Uint8Array(w * h * 4 * bs.length), c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }), x = c.getContext('2d', { willReadFrequently: true, alpha: false }); bs.forEach((b, i) => { x.drawImage(b, 0, 0); d.set(x.getImageData(0, 0, w, h).data, w * h * 4 * i); if (b.close) b.close(); }); const t = new T.DataArrayTexture(d, w, h, bs.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.colorSpace = o.srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = o.tekrar === false ? T.ClampToEdgeWrapping : T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = o.aniso || 1; t.needsUpdate = true; if (KK.C && KK.C.r) KK.C.r.initTexture(t); return t; };
})(window.KK);
