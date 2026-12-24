/* Dosya yükleme: ikili veri, resim, json. İlerleme çubuğu bayt üzerinden ilerler. */
(function (KD) {
  'use strict';
  const Y = KD.Y = { toplam: 0, inen: 0, ilerle: null };
  const say = n => { Y.inen += n; if (Y.ilerle) Y.ilerle(Y.inen, Y.toplam); };
  async function govde(url, boy) {
    for (let i = 0; ; i++) {
      try {
        const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
        if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); say(boy || b.byteLength); return b; }
        const rd = r.body.getReader(), par = []; let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; par.push(value); n += value.length; if (!boy || n <= boy) say(value.length); }
        const u = new Uint8Array(n); let o = 0; for (const p of par) { u.set(p, o); o += p.length; } return u.buffer;
      } catch (e) { if (i >= 2) throw e; await new Promise(r => setTimeout(r, 500 * (i + 1))); }
    }
  }
  Y.ikili = (url, boy) => govde(url, boy);
  Y.json = async (url, boy) => JSON.parse(new TextDecoder().decode(await govde(url, boy)));
  Y.resim = async (url, boy) => { const b = new Blob([await govde(url, boy)]); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
})(window.KD);
