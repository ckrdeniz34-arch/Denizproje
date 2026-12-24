/* Varlıklar: araziyi, dokuları, karakterleri ve yapıları yükleyip motora tanıtır. Geliştirirken tek tek dosyalardan, yayında paketlerden (KD.PAKET) okur. */
(function (KD) {
  'use strict';
  const T = THREE, Y = KD.Y, V = KD.Varlik = { kar: {}, yap: {} }, R = 'veri/';
  const px = async u => { const i = await Y.resim(u), c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(i, 0, 0); const d = g.getImageData(0, 0, i.width, i.height).data; c.width = 1; if (i.close) i.close(); return d; };
  const dizi = (d, n, k) => { const t = new T.DataArrayTexture(new Uint8Array(d.buffer), n, n, k); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; t.onUpdate = () => { t.onUpdate = null; t.image = { data: null, width: n, height: n, depth: k }; }; return t; };
  // 16 bitlik yükseklik resmi (kırmızı: üst bayt, yeşil: alt bayt) -> metre
  const kotlar = async (ad, n) => { if (!Y.webp) return new Float32Array(await Y.ikili(R + ad + '.bin')); const d = await px(R + ad + '.png'), o = new Float32Array(n * n), [a, b] = Y.kot[ad]; for (let i = 0; i < o.length; i++) o[i] = a + (d[i * 4] * 256 + d[i * 4 + 1]) / 65535 * (b - a); return o; };
  V.dunya = async () => {
    const D = KD.C, U = KD.U, [H, a1, a2, zr, zy, zn, sb, dl, yr, yn, yp] = await Promise.all([kotlar('yuk', 1024), Y.resim(R + 'arazi1.png'), Y.resim(R + 'arazi2.png'), px(R + 'zemin_renk.png'), px(R + 'zemin_yuk.png'), px(R + 'zemin_normal.png'), kotlar('su', 256), Y.resim(R + 'dalga.png'), px(R + 'yapi_renk.png'), px(R + 'yapi_normal.png'), Y.resim(R + 'yaprak.png')]);
    for (let i = 0; i < zr.length; i += 4) zr[i + 3] = zy[i]; U.uArazi.value = D.doku(a1); U.uArazi2.value = D.doku(a2); KD.Bolge.kur(); KD.Gok.kur(); KD.Arazi.kur(H, dizi(zr, 512, 6), dizi(zn, 512, 6)); KD.Su.kur(sb, 256, D.doku(dl, { wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping })); KD.Ot.kur(); KD.Yapi.kur(dizi(yr, 512, 16), dizi(yn, 512, 16), D.doku(yp, { anisotropy: 2 })); };
  V.klipler = async () => { KD.Klip = {}; for (const a of ['insan', 'kurtadam', 'kurt']) { const [j, b] = await Promise.all([Y.json(`${R}k_${a}.json`), Y.ikili(`${R}k_${a}.bin`)]); KD.Klip[a] = new KD.Har.Klipler(j, b); } };
  // tür: { ad, dosya, klip, adet, kenar }
  // bir karakterin dosyası inmezse oyun durmasın: aynı iskeletten başka bir karakter onun yerini tutar
  V.karakter = async o => { try { return await karakter(o); } catch (e) { const y = Object.keys(V.kar).find(k => V.kar[k].klipAd === o.klip); if (KD.HATA) KD.HATA(`karakter yok: ${o.ad} (${y || 'yedek de yok'})`); if (!y) throw e; return V.kar[o.ad] = KD.Kal.turler[o.ad] = V.kar[y]; } };
  const karakter = async o => { const f = o.dosya || o.ad, [j, b, r, n, e] = await Promise.all([Y.json(`${R}${f}.json`), Y.ikili(`${R}${f}.bin`), Y.resim(`${R}${f}_renk.png`), Y.resim(`${R}${f}_normal.png`), Y.resim(`${R}${f}_ek.png`)]), d = KD.C.doku, kk = KD.Kalite && KD.Kalite.duz === 0 ? Y.yarila : q => q, D = { renk: d(await kk(r)), normal: d(await kk(n)), ek: d(await kk(e)) }; for (const q in D) { KD.C.r.initTexture(D[q]); if (o.sakin) await new Promise(ok => requestAnimationFrame(ok)); } const t = V.kar[o.ad] = KD.Kal.tur(o.ad, j, b, D, KD.Klip[o.klip], { adet: o.adet || 24, kenar: o.kenar }); t.klipAd = o.klip; return t; };
  V.yapi = async (ad, o) => { const [j, b] = await Promise.all([Y.json(`${R}${ad}.json`), Y.ikili(`${R}${ad}.bin`)]); const m = KD.Yapi.model(ad, j, b, o); m.carp = j.carp || (j.ek && j.ek.carp) || []; return V.yap[ad] = m; };
  // yerleşim dosyaları (45-yer-*.js) KD.Yer listesine kendini ekler: { ad, modeller, koy }
  KD.Yer = KD.Yer || []; V.yerlestir = async (adlar, haric) => { const L = KD.Yer.filter(y => (!adlar || adlar.includes(y.ad)) && !(haric && haric.includes(y.ad))); for (const y of L) for (const [ad, o] of y.modeller || []) if (!V.yap[ad]) try { await V.yapi(ad, o); } catch (e) { if (KD.HATA) KD.HATA('model yok: ' + ad); } for (const y of L) try { y.koy(); } catch (e) { if (KD.HATA) KD.HATA('yerleşim ' + y.ad + ': ' + e.message); } };
  // kopyayı gizle/göster ya da tümden kaldır: çarpışma şekilleri de uyar
  V.gor = (o, a) => { if (!o) return; o.gizli = !a; if (o.carp) for (const c of o.carp) c.yok = !a; if (o.isik) o.isik.sondu = !a; };
  V.sil = o => { if (!o) return; V.gor(o, false); KD.Yapi.sil(o); };
  // yapıyı koy ve çarpışma şekillerini ekle
  V.koy = (ad, x, z, yon, olcek, ton, dy) => { if (!V.yap[ad]) return { gizli: true }; const y = KD.Arazi.y(x, z) + (dy || 0), o = KD.Yapi.koy(ad, x, y, z, yon || 0, olcek || 1, ton || 1), m = V.yap[ad]; if (m.carp.length) o.carp = KD.Carp.model(m.carp, x, y, z, yon || 0, olcek || 1); return o; };
})(window.KD);
