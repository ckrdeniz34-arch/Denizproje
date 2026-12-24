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
  // Yayında küçük dosyalar paketlerde durur: veri/paket-N.json içinde { ad: gzip + base64 }. Y.liste: { ad: paket no }, geliştirirken yoktur
  { const p = KD.Y0; Y.liste = p ? p.liste : null; Y.webp = !!p; Y.kot = p ? p.kot : null; Y.toplam = p ? p.bayt : 0; } const pak = {}; const paket = n => pak[n] || (pak[n] = govde(`veri/paket-${n}.json`).then(b => JSON.parse(new TextDecoder().decode(b))).catch(e => { delete pak[n]; throw e; }));
  Y.onden = n => { if (Y.liste) paket(n).catch(() => { }); }; // paketi şimdiden indirmeye başla, bekleme
  const ac = async t => { const s = atob(t), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); if (u[0] !== 31 || u[1] !== 139) return u.buffer; if (typeof DecompressionStream === 'undefined') return KD.gzipAc(u); return await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
  const al = async (url, boy) => { const a = url.slice(url.lastIndexOf('/') + 1); if (Y.liste && a in Y.liste) { const p = await paket(Y.liste[a]), t = p[a]; p[a] = null; return ac(t); } return govde(url, boy); };
  Y.ikili = al; Y.json = async (url, boy) => JSON.parse(new TextDecoder().decode(await al(url, boy)));
  // zayıf telefonda karakter dokuları yarı boyda açılır (grafik belleği dörtte bire iner)
  Y.yarila = async b => { if (!b.close || b.width < 512) return b; try { const k = await createImageBitmap(b, { resizeWidth: b.width >> 1, resizeHeight: b.height >> 1, resizeQuality: 'high', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); b.close(); return k; } catch (e) { return b; } };
  Y.resim = async (url, boy) => { if (Y.webp) url = url.replace(/\.png$/, '.webp'); const b = new Blob([await govde(url, boy)], { type: Y.webp ? 'image/webp' : 'image/png' }); try { return await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); } catch (e) { return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = URL.createObjectURL(b); }); } };
})(window.KD);
