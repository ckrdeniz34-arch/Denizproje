/* Kayıt ve ayarlar. Önce telefonun belleği, varsa claude.ai hesabındaki özel alan. İkisi de yoksa oyun yine çalışır.
   İki kopya karşılaşınca hiçbir şey kaybolmaz: her alan ayrı birleşir (madalyalar toplanır, yıldızın ve geliştirmenin yükseği, sürenin iyisi kalır; toplanan kor cihaz cihaz sayılır). Bilerek silinen kayıt geri gelmez.
   KK.Ayar { goruntu -1 oto | 0 akıcı | 1 dengeli | 2 güzel, ses 0-1, muzik 0-1, hassas 0.5-2 (1), ters (dikey ters), solak, yardim (uçuş yardımı), ekran 0 yan | 1 ters yan | 2 dik }; değişince KK.yay('ayar', KK.Ayar). Çalışırken okuyun, saklamayın
     KK.Kayit.ayarla(ad, değer)   değiştirir, saklar, haber verir
   KK.Kayit.v { bolum: { gol: { bitti (kaç kez), yildiz, sure (en iyi, sn), madalya: { ad: 1 } } }, guc: { alev, kor, top, pul, kanat, kukre } (0-3), renk, surec: { gol: { no, asama, sn, veri } }, gordu: {} }
     .yaz()  .kor() harcanabilir kor  .korEkle(n)  .al(ad) geliştirme satın al -> bool  .bitir(id, sonuç) bölüm bitti -> { yeni madalyalar, ilk mi }  .surec(id) yarım kalan uçuş ya da null  .surecYaz(id, o)  .surecSil(id)  .sil() her şeyi sil (ayarlar kalır)
     .hazir söz: hesaptaki kopya okundu (ya da yok)   olaylar: 'kayitGeldi' hesaptan yeni bilgi geldi, 'kaydedildi'
   KK.guc('alev'|'kor'|'top'|'pul'|'kanat'|'kukre') -> geliştirmenin çarpanı (1 = geliştirilmemiş, yavrunun hediyesi içinde), KK.gucDuzey(ad) -> 0-3, KK.GUC tablo; KK.yavru('gol') -> yumurtası yuvada mı; KK.RENK renkler */
(function (KK) {
  'use strict';
  const AD = 'kizil-kanat', isO = x => !!x && typeof x === 'object' && !Array.isArray(x), say = (x, d) => typeof x === 'number' && isFinite(x) ? x : d, kopya = o => JSON.parse(JSON.stringify(o)), BOLUM = KK.BOLUM = ['gol', 'liman', 'karli', 'firtina', 'kul'];
  // geliştirmeler: carp[düzey] çarpan, bedel[düzey] sıradaki adımın koru. yazi tek satırdır (en çok 33 harf), yuvada altına başlık gelir
  KK.GUC = {
    alev: { ad: 'Alev', carp: [1, 1.3, 1.65, 2.1], bedel: [400, 650, 950], yazi: 'Alevin uzar, daha çabuk yakar.' },
    kor: { ad: 'Nefes', carp: [1, 1.3, 1.65, 2.1], bedel: [400, 650, 950], yazi: 'Nefesin daha geç tükenir.' },
    top: { ad: 'Ateş topu', carp: [1, 1.3, 1.65, 2.1], bedel: [400, 650, 950], yazi: 'Topların daha geniş patlar.' },
    pul: { ad: 'Pul', carp: [1, 1.3, 1.65, 2.1], bedel: [400, 650, 950], yazi: 'Daha çok yaraya dayanırsın.' },
    kanat: { ad: 'Kanat', carp: [1, 1.08, 1.16, 1.25], bedel: [400, 650, 950], yazi: 'Hızlanır, daha sık yuvarlanırsın.' },
    kukre: { ad: 'Kükreme', carp: [1, 1.25, 1.55, 1.9], bedel: [400, 650, 950], yazi: 'Kükremen daha uzağı titretir.' },
  };
  // ejderhanın renkleri: ac(v) açık mı, yol: nasıl açılacağı. Adlar KK.Ejder.RENK ile aynıdır (bilinmeyen ad orada sessizce kızıl olur)
  const mad = v => { let n = 0; for (const b in v.bolum) for (const m in v.bolum[b].madalya) n++; return n; }, bit = (v, b) => !!(v.bolum[b] && v.bolum[b].bitti);
  KK.RENK = {
    kizil: { ad: 'Kızıl', r: ['#C32A16', '#5A0F0A'], ac: () => true, yol: '' }, zumrut: { ad: 'Zümrüt', r: ['#2F9A63', '#0D3B2B'], ac: v => bit(v, 'liman') || mad(v) >= 4, yol: 'Sisli Liman’daki yumurtayı kurtar ya da dört madalya topla.' }, buz: { ad: 'Buz', r: ['#9CC8DE', '#3B6585'], ac: v => bit(v, 'karli'), yol: 'Ak Geçit’teki yumurtayı kurtar.' },
    altin: { ad: 'Altın', r: ['#E9B04A', '#7D4A14'], ac: v => bit(v, 'firtina'), yol: 'Fırtına Burnu’ndaki yumurtayı kurtar.' }, gece: { ad: 'Gece', r: ['#4C4668', '#14111F'], ac: v => BOLUM.every(b => bit(v, b)), yol: 'Beş yumurtayı da yuvaya getir.' }, kara: { ad: 'Yanar kor', r: ['#FF7A2E', '#1A0D0A'], ac: v => mad(v) >= 25, yol: 'Bütün madalyaları topla.' } };
  KK.Ayar = { goruntu: -1, ses: 1, muzik: .8, hassas: 1, ters: false, solak: false, yardim: true, ekran: 0 }; const VARSAYILAN = Object.assign({}, KK.Ayar);
  const ID = (() => { let s = ''; const h = 'abcdefghijklmnopqrstuvwxyz0123456789'; for (let i = 0; i < 6; i++) s += h[Math.floor(Math.random() * 36)]; return s; })();
  // seq: her yazışta artar; sil: bu sıraya kadarki kopyalar silinmiştir; kaz: { cihaz: topladığı kor }; biten: bitmiş ya da bırakılmış uçuşların numaraları (eski kopyaları geri gelmesin)
  const bos = () => ({ v: 1, seq: 0, sil: 0, cihaz: ID, kaz: {}, bolum: {}, guc: {}, renk: 'kizil', surec: {}, biten: [], gordu: {}, ayar: {}, iz: {} }); // iz: çökme bekçisinin (61-kalite.js) izi, { ekran imzası: {...} }; yalnız telefonun belleği kapalıyken kullanılır
  let doc = null, zam = 0, yaziyor = false, kirli = false, sure = 0, araniyor = false, sonAra = 0; const K = KK.Kayit = { v: bos(), hazir: null, tutuyor: true, hesap: false, bekle: 1500 };
  // ---- süzgeç ---- dışarıdan gelen her kopya buradan geçer: eksik, eski ya da bozuk alan oyunu düşürmez
  // kontrol noktasının içi: görev yürütücüsü (33-gorev.js) bunları okur; bozuk bir liste "Devam et"i her seferinde düşürmesin
  const liste = L => Array.isArray(L) ? L.filter(a => typeof a === 'string') : [], veriTamam = q => { if (!isO(q)) return null; const r = Object.assign({}, q); for (const k of ['a', 'sn', 'dusme', 'kor']) if (k in r) r[k] = Math.max(0, Math.floor(say(r[k], 0))); for (const k of ['mad', 'yok']) if (k in r) r[k] = liste(r[k]); return r; };
  const tamam = K.tamam = d => {
    const f = bos(); if (!isO(d)) return f; f.seq = Math.max(0, say(d.seq, 0)); f.sil = Math.max(0, say(d.sil, 0)); if (typeof d.cihaz === 'string' && d.cihaz) f.cihaz = d.cihaz; if (typeof d.renk === 'string' && KK.RENK[d.renk]) f.renk = d.renk;
    if (isO(d.kaz)) for (const k in d.kaz) { const n = Math.floor(say(d.kaz[k], 0)); if (n > 0) f.kaz[k] = n; } if (isO(d.guc)) for (const k in KK.GUC) { const n = Math.floor(say(d.guc[k], 0)); if (n > 0) f.guc[k] = Math.min(3, n); }
    if (isO(d.bolum)) for (const b in d.bolum) { const o = d.bolum[b]; if (!isO(o)) continue; const m = {}; if (isO(o.madalya)) for (const a in o.madalya) if (o.madalya[a]) m[a] = 1; f.bolum[b] = { bitti: Math.max(0, Math.floor(say(o.bitti === true ? 1 : o.bitti, 0))), yildiz: Math.min(3, Math.max(0, Math.floor(say(o.yildiz, 0)))), sure: Math.max(0, say(o.sure, 0)), madalya: m }; }
    if (Array.isArray(d.biten)) f.biten = d.biten.filter(n => typeof n === 'number').slice(-24); if (isO(d.surec)) for (const b in d.surec) { const o = d.surec[b]; if (isO(o) && typeof o.no === 'number' && !f.biten.includes(o.no)) f.surec[b] = { no: o.no, asama: Math.max(0, Math.floor(say(o.asama, 0))), sn: say(o.sn, 0), z: say(o.z, 0), veri: veriTamam(o.veri) }; }
    if (isO(d.iz)) for (const a of Object.keys(d.iz).slice(0, 8)) if (isO(d.iz[a])) f.iz[a] = d.iz[a]; if (isO(d.gordu)) for (const a in d.gordu) if (d.gordu[a]) f.gordu[a] = 1; if (isO(d.ayar)) for (const a in VARSAYILAN) if (typeof d.ayar[a] === typeof VARSAYILAN[a] && d.ayar[a] === d.ayar[a]) f.ayar[a] = d.ayar[a]; return f; };
  // ---- birleştirme ---- a: bu telefon, b: öteki kopya. Sıra değişse de sonuç aynı içeriktir; yalnız zevk işleri (renk, ayar) son yazılandan gelir, ekran yönü ile görüntü düzeyi bu telefonunkidir
  const birles = K.birles = (a, b) => {
    const y = a.seq >= b.seq ? a : b, e = y === a ? b : a, m = kopya(y); m.cihaz = a.cihaz; for (const k in e.ayar) if (!(k in m.ayar)) m.ayar[k] = e.ayar[k]; for (const k of ['ekran', 'goruntu']) if (k in a.ayar) m.ayar[k] = a.ayar[k]; m.iz = Object.assign({}, b.iz, a.iz); if (y.sil && e.seq <= y.sil) return m;
    for (const k in e.kaz) m.kaz[k] = Math.max(m.kaz[k] || 0, e.kaz[k]); for (const k in e.guc) m.guc[k] = Math.max(m.guc[k] || 0, e.guc[k]); for (const k in e.gordu) m.gordu[k] = 1; m.biten = [...new Set([...e.biten, ...y.biten])].slice(-24); m.sil = Math.max(a.sil, b.sil);
    for (const k in e.bolum) { const p = m.bolum[k], q = e.bolum[k]; if (!p) { m.bolum[k] = kopya(q); continue; } p.bitti = Math.max(p.bitti, q.bitti); p.yildiz = Math.max(p.yildiz, q.yildiz); p.sure = p.sure && q.sure ? Math.min(p.sure, q.sure) : p.sure || q.sure; Object.assign(p.madalya, q.madalya); }
    for (const k in m.surec) if (m.biten.includes(m.surec[k].no)) delete m.surec[k]; for (const k in e.surec) { const p = m.surec[k], q = e.surec[k]; if (m.biten.includes(q.no)) continue; if (!p || (q.asama > p.asama || q.asama === p.asama && q.sn > p.sn)) m.surec[k] = kopya(q); } m.seq = Math.max(a.seq, b.seq); return m; };
  const ozet = d => { const f = (x) => isO(x) ? Object.keys(x).sort().map(k => k + ':' + f(x[k])).join() : JSON.stringify(x), q = Object.assign({}, d); delete q.seq; delete q.cihaz; return f(q); };
  // ---- bellek ----
  const yerel = () => { try { localStorage.setItem(AD, JSON.stringify(K.v)); K.tutuyor = true; } catch (e) { K.tutuyor = K.hesap; } };
  const kur = d => { K.v = d; Object.assign(KK.Ayar, VARSAYILAN, d.ayar); if (KK.Oyun) KK.Oyun.yavrular = BOLUM.filter(b => bit(d, b)); };
  // bellek kapalıysa (kum havuzundaki çerçeve, dolu telefon) baştan bilinsin: oyun 'buradan devam edersin' demesin
  const yokla = () => { try { localStorage.setItem(AD + '-dene', '1'); if (localStorage.removeItem) localStorage.removeItem(AD + '-dene'); K.tutuyor = true; } catch (e) { K.tutuyor = K.hesap; } };
  K.yukle = () => { let m = null; try { const t = localStorage.getItem(AD); if (t) m = JSON.parse(t); } catch (e) { m = null; } yokla(); kur(tamam(m)); K.hazir = uzak(0); return K.v; };
  K.yaz = simdi => { K.v.seq++; K.v.ayar = Object.assign({}, KK.Ayar); yerel(); kirli = true; if (K.hesap) sonra(simdi ? 60 : K.bekle); else if (!araniyor && window.claude && Date.now() - sonAra > 60000) uzak(4); KK.yay('kaydedildi'); };
  const sonra = ms => { if (!zam) zam = setTimeout(K.gonder, ms); };
  // ---- hesap ---- önce oku, birleştir, sonra yaz: öteki cihazın bu arada yazdığı da kaybolmaz. Okunmadan asla yazılmaz
  const oku = async () => { const s = await doc.get(); if (!s) return undefined; const v = !!s.exists; if (!v && s.metadata && s.metadata.fromCache) return undefined; const r = v ? s.data() : null; if (r && typeof r.json === 'string') { try { return tamam(JSON.parse(r.json)); } catch (e) { return null; } } return null; };
  const katil = u => { const once = ozet(K.v), m = birles(K.v, u), yeni = ozet(m) !== once; if (yeni) { kur(m); yerel(); KK.yay('kayitGeldi'); } else K.v.seq = m.seq; return ozet(m) !== ozet(u); };
  const uzak = async n => { araniyor = true; try { await uzak_(n); } finally { araniyor = false; sonAra = Date.now(); } };
  const uzak_ = async n => { try { const c = window.claude; if (!c || !c.use) return; const [db, us] = await Promise.all([c.use('db'), c.use('user')]); if (!db || !us) return; const id = await us.id(); if (!id) return; doc = db.doc('data/users/' + id + '/oyun'); const u = await oku(); if (u === undefined) { doc = null; if (n < 5) { await new Promise(r => setTimeout(r, 4000)); return uzak_(n + 1); } return; } K.hesap = K.tutuyor = true; if (u ? katil(u) : K.v.seq > 0) { kirli = true; } if (kirli) sonra(800); } catch (e) { doc = K.hesap ? doc : null; /* hesap alanı yok: telefondaki kayıt yeter */ } };
  K.gonder = async () => { clearTimeout(zam); zam = 0; if (!doc || !K.hesap || !kirli) return; if (yaziyor) return sonra(K.bekle); yaziyor = true; kirli = false; try { const u = await oku(); if (u) katil(u); if (u !== undefined) await doc.set({ json: JSON.stringify(K.v), seq: K.v.seq }); else { kirli = true; } } catch (e) { kirli = true; } yaziyor = false; if (kirli) sonra(sure = Math.min(60000, (sure || 4000) * 2)); else sure = 0; };
  // ---- oyunun kullandıkları ----
  const kazanc = () => { let n = 0; for (const k in K.v.kaz) n += K.v.kaz[k]; return n; }, harcanan = () => { let n = 0; for (const a in K.v.guc) for (let i = 0; i < K.v.guc[a]; i++) n += KK.GUC[a].bedel[i]; return n; };
  K.kor = () => Math.max(0, kazanc() - harcanan()); K.korTop = kazanc; K.madalyaSay = () => mad(K.v);
  // iki telefon çevrimdışıyken aynı koru ayrı ayrı harcadıysa açık kalır: açık bağışlanır, yoksa yeni toplanan kor görünmeden erirdi
  const denkle = () => { const a = harcanan() - kazanc(); if (a > 0) K.v.kaz.bagis = (K.v.kaz.bagis || 0) + a; };
  K.korEkle = n => { n = Math.floor(n) || 0; if (n <= 0) return; denkle(); const c = K.v.cihaz; K.v.kaz[c] = (K.v.kaz[c] || 0) + n; K.yaz(); };
  K.bedel = a => { const n = K.v.guc[a] | 0; return n >= 3 ? 0 : KK.GUC[a].bedel[n]; };
  K.al = a => { if (!KK.GUC[a]) return false; const b = K.bedel(a); if (!b || K.kor() < b) return false; K.v.guc[a] = (K.v.guc[a] | 0) + 1; K.yaz(true); return true; };
  K.renk = r => { if (!KK.RENK[r] || !KK.RENK[r].ac(K.v)) return false; if (K.v.renk !== r) { K.v.renk = r; K.yaz(); } return true; };
  // bölüm bitti: { yildiz, sure, madalya: { ad: 1 }, kor } -> { ilk, yeni: [ilk kez alınan madalyalar], rekor }
  K.bitir = (id, o) => { o = o || {}; const p = K.v.bolum[id] || (K.v.bolum[id] = { bitti: 0, yildiz: 0, sure: 0, madalya: {} }), ilk = !p.bitti, yeni = []; p.bitti++; p.yildiz = Math.max(p.yildiz, o.yildiz | 0); const s = say(o.sure, 0), rekor = s > 0 && (!p.sure || s < p.sure); if (rekor) p.sure = Math.round(s); for (const a in o.madalya || {}) if (o.madalya[a] && !p.madalya[a]) { p.madalya[a] = 1; yeni.push(a); } K.surecSil(id, true); if (KK.Oyun) KK.Oyun.yavrular = BOLUM.filter(b => bit(K.v, b)); const n = Math.floor(o.kor) || 0; if (n > 0) { denkle(); const c = K.v.cihaz; K.v.kaz[c] = (K.v.kaz[c] || 0) + n; } K.yaz(true); return { ilk, yeni, rekor }; };
  K.surec = id => { const s = K.v.surec[id]; return s && s.veri !== null && s.veri !== undefined ? s : null; };
  K.surecYaz = (id, o) => { K.v.surec[id] = { no: o.no, asama: say(o.asama, 0), sn: Math.round(say(o.sn, 0)), z: Date.now(), veri: o.veri === undefined ? null : o.veri }; K.yaz(); };
  K.surecSil = (id, sus) => { const s = K.v.surec[id]; if (!s) return; K.v.biten = K.v.biten.concat(s.no).slice(-24); delete K.v.surec[id]; if (!sus) K.yaz(); };
  K.sil = () => { const s = K.v.seq, c = K.v.cihaz; K.v = bos(); K.v.cihaz = c; K.v.seq = s + 1; K.v.sil = s; if (KK.Oyun) KK.Oyun.yavrular = []; K.yaz(true); };
  K.izYaz = (hemen, k, o) => { K.v.iz[k] = o; K.yaz(true); if (hemen) K.gonder(); };
  K.ayarla = (ad, d) => { if (!(ad in VARSAYILAN) || KK.Ayar[ad] === d) return; KK.Ayar[ad] = d; KK.yay('ayar', KK.Ayar); K.yaz(); };
  KK.gucDuzey = a => K.v.guc[a] | 0; KK.yavru = id => bit(K.v, id); KK.guc = a => { const g = KK.GUC[a]; if (!g) return 1; return g.carp[K.v.guc[a] | 0] * (a === 'kor' && bit(K.v, 'gol') ? 1.2 : 1); };
  // sayfa gizlenince bekleyen yazış hemen gider
  if (typeof document !== 'undefined') { document.addEventListener('visibilitychange', () => { if (document.hidden) K.gonder(); }); addEventListener('pagehide', () => { K.gonder(); }); }
  K.hazir = Promise.resolve();
})(window.KK);
