/* Oyunun durumları ve parçaların birbirine bağlandığı tek yer: yükleme, başlık, bölüm, serbest uçuş, mola, sonuç, başlığa dönüş, gizlenen sayfa, kopan çizim, yeni sürüm.
   KK.Oyun.kip: 'yukle' | 'baslik' | 'bolum' | 'serbest' | 'sonuc'; .bolum: 'gol'...; .durdu mola mı; .yavrular: ['gol', ...] bitmiş bölümlerin yavruları; .kor: bu uçuşta toplanan
   .basla() sayfa açılınca (99-basla.js)   .oyna(id, { serbest, devam })   .devam() yarım kalan uçuş ya da sıradaki görev   .dur(true/false) mola   .surdur()   .kontrole() son kontrol noktası   .basliga(ekran)   .yenile() sayfayı tazele, kaldığı yerden sür
   Görev yürütücüsünü kullanır: KK.Gorev.yukle(id, ilerle), .basla(id, { serbest, devam }), .don(); olaylar 'gorevBitti', 'kontrol', 'filmBasla', 'filmBitti'
   Başlık sahnesi: ejderha KK.Bolumler[id].yuva çıkıntısında durur (KK.Ucus.film), kamera OY.KAM'dan. Yayar: 'kip' (kip adı) */
(function (KK) {
  'use strict';
  const M = KK.M, EK = KK.Ekran, D2 = Math.PI / 180, OY = KK.Oyun = { kip: 'yukle', bolum: null, yavrular: [], kor: 0, durdu: false, acildi: false, no: 0 }, bekle = ms => new Promise(r => setTimeout(r, ms)), kipYaz = k => { OY.kip = k; KK.yay('kip', k); }; let mesgul = false, filmde = false, filmT = -1, yatan = 0;
  // başlık kamerası, ejderhaya göre: s sağ, g geri, y yukarı (m); yon ve eg derece (ejderhanın baktığı yönden); f dikey açı. dik: dik ekran
  OY.KAM = { baslik: { s: -8.2, g: 21, y: 2.6, yon: -3, eg: 2.2, f: 40 }, yuva: { s: -7.4, g: 14, y: 1.6, yon: -6, eg: 1.5, f: 42 }, dik: { s: 0, g: 34, y: 5, yon: 0, eg: 4, f: 52 } };

  // ---- ekran ve ayarlar ----
  const boyut = () => { clearTimeout(OY.bt); if (!KK.C.hazir || !EK.w) return; const o = Math.min(devicePixelRatio || 1, 2); if (KK.Kalite.uygula) KK.Kalite.uygula(); else KK.C.boyut(EK.w, EK.h, o * .75, o); };
  // yön döndüyse resim hemen kurulur ve oyun molaya geçer; yalnız boyu değiştiyse durulunca (her ara boyda tuvali yeniden ayırmak telefonu yorar)
  KK.on('ekran', e => { if (!OY.acildi) return; clearTimeout(OY.bt); if (e && e.dondu) { boyut(); if (ucusta() && !OY.durdu) OY.dur(true); } else OY.bt = setTimeout(boyut, 150); });
  KK.on('ayar', a => { EK.kipYaz(a.ekran); if (a.ekran !== EK.kip) a.ekran = EK.kip; }); KK.on('renk', r => KK.Ucus.kur({ renk: r })); KK.on('kayitGeldi', () => { KK.yay('ayar', KK.Ayar); if (KK.Oyuncu.e && KK.Oyuncu.e.renk !== KK.Kayit.v.renk) KK.Ucus.kur({ renk: KK.Kayit.v.renk }); });
  const ucusta = () => OY.kip === 'bolum' || OY.kip === 'serbest';

  // ---- yükleme ---- yayında çizgi inen baytla dolar (KK.Y0.bayt), geliştirirken adımla
  // bu haritanın ineceği toplam: öteki haritaların, öteki göklerin dosyaları ve açılış resmi sayılmaz. Bir kez inince gerçeği hatırlanır
  const YUK = 'kizil-kanat-yuk', toplam = id => { const B = KK.Y0 && KK.Y0.bayt; if (!B) return 0; try { const q = JSON.parse(localStorage.getItem(YUK) || '{}'); if (q.s === KK.SURUM && q[id]) return q[id]; } catch (e) { /* bellek kapalı */ }
    const bas = KK.BOLUM.filter(b => b !== id), gok = (KK.Bolumler[id].gok || [])[0], disi = f => /^kapak/.test(f) || bas.some(b => new RegExp('[_.]' + b + '([_.]|$)').test(f)) || /^gok_/.test(f) && gok && f.indexOf('gok_' + gok) !== 0, L = KK.Y0.liste || {}, P = new Set(); let n = 0; for (const f in L) if (!disi(f)) P.add('paket-' + L[f] + '.json'); for (const f in B) if (P.has(f) || /\.webp$/.test(f) && !disi(f)) n += B[f]; return n; };
  const dunya = async (id, ilerle) => { // haritayı kur; ağ hatası sessiz geçilmez: yarım dünyayla oyun açılmaz
    const n0 = (KK.hatalar || []).length, b0 = KK.Y.inen, T = toplam(id); let adim = 0; const yaz = () => { const b = KK.Y.inen - b0, q = T ? Math.min(1, b / T) : adim; ilerle(q, b, T); }; KK.Y.ilerle = yaz; try { await KK.Gorev.yukle(id, k => { adim = k; yaz(); }); } finally { KK.Y.ilerle = null; }
    const H = (KK.hatalar || []).slice(n0).find(h => /failed to fetch|load failed|networkerror|network error|\b[45]\d\d\b/i.test(h) && !/harita_|kale_/.test(h)); if (H) throw new Error(H.slice(0, 200)); if (T) try { const q = JSON.parse(localStorage.getItem(YUK) || '{}'), y = q.s === KK.SURUM ? q : { s: KK.SURUM }; y[id] = KK.Y.inen - b0 || y[id]; localStorage.setItem(YUK, JSON.stringify(y)); } catch (e) { /* yer yok */ } };
  // bütün gölgelendiriciler oynarken değil burada derlensin. iPhone boru hattını ancak ilk çizimde kurar: gizli ve boş ağlar da beşer onar bir kez çizilir (yükleme resmi üstte olduğu için görünmez)
  const isit = OY.isit = async ilerle => {
    const C = KK.C, r = C.r, L = []; if (C.isit) return C.isit(ilerle); const S = Object.keys(C.sahne); for (let i = 0; i < S.length; i++) { try { if (r.compileAsync) await Promise.race([r.compileAsync(C.sahne[S[i]], C.kam), bekle(4000)]); } catch (e) { /* ilk çizim derler */ } ilerle(.4 * (i + 1) / S.length); }
    for (const a of S) C.sahne[a].traverse(o => { if (o.isMesh || o.isPoints || o.isLine) L.push([o, o.visible, o.geometry.instanceCount, o.frustumCulled]); }); const geri = () => { for (const [o, v, n, f] of L) { o.visible = v; o.frustumCulled = f; if (n !== undefined) o.geometry.instanceCount = n; } }, N = 10;
    try { for (let i = 0; i < L.length; i += N) { for (let j = 0; j < L.length; j++) { const q = L[j], o = q[0], b = j >= i && j < i + N; o.visible = b; if (b) { o.frustumCulled = false; if (q[2] === 0) o.geometry.instanceCount = 1; } } C.ciz(1 / 60); ilerle(.4 + .6 * Math.min(1, (i + N) / L.length)); await bekle(0); geri(); } } catch (e) { KK.HATA('ısıtma', e); } geri(); if (C.kesme) C.kesme(); };

  // ---- başlık sahnesi ---- ejderha yuvasının ucunda, son ışıkta; kamera nefes alır gibi oynar
  const k = { s: 0, g: 0, y: 0, yon: 0, eg: 0, f: 40, ilk: true }, yv = { x: 0, y: 60, z: 0, yon: 0 }; let sahne = false, t = 0;
  const yuvaBul = id => { const b = KK.Bolumler[id] || {}, h = KK.Arazi.harita && KK.Arazi.harita.yer && KK.Arazi.harita.yer.yuva, y = h || b.yuva || yv; yv.x = y.x; yv.z = y.z; yv.yon = y.yon || 0; yv.y = y.y === undefined ? KK.Arazi.yuk(y.x, y.z) : y.y; };
  const sahneKur = id => { yuvaBul(id); sahne = true; k.ilk = true; KK.Kamera.kip = 'serbest'; KK.Ucus.koy(yv.x, yv.y + 3.1, yv.z, yv.yon, 0); KK.Kamera.kip = 'serbest'; KK.Ucus.film((dt, O, d) => { O.p.set(yv.x, yv.y + 3.1, yv.z); O.yon = yv.yon; O.yunus = O.yatis = O.hiz = O.donus = 0; if (d) { d.kon = 1; d.hiz = d.yunus = d.yatis = d.donus = d.tirman = d.itki = d.fren = d.dalis = d.alev = d.nefes = d.su = d.olum = d.takla = 0; } }); if (KK.C.kesme) KK.C.kesme(); };
  const sahneKam = dt => { const a = EK.h > EK.w ? OY.KAM.dik : KK.Menu.acik === 'yuva' ? OY.KAM.yuva : OY.KAM.baslik, q = k.ilk ? 1 : 1 - Math.exp(-2.2 * dt); k.ilk = false; for (const n of ['s', 'g', 'y', 'yon', 'eg', 'f']) k[n] += (a[n] - k[n]) * q; t += dt; const c = KK.C.kam, s = Math.sin(yv.yon), e = Math.cos(yv.yon), x = k.s + Math.sin(t * .21) * .35, z = k.g + Math.sin(t * .13 + 1) * .3, y = k.y + Math.sin(t * .27 + 2) * .18; let Y = yv.y + 3.1 + y; const X = yv.x + e * x - s * z, Z = yv.z + s * x + e * z; Y = Math.max(Y, KK.Arazi.yuk(X, Z) + 1.2); c.position.set(X, Y, Z); c.rotation.set((k.eg + Math.sin(t * .19) * .25) * D2, -(yv.yon + (k.yon + Math.sin(t * .11) * .5) * D2), 0, 'YXZ'); if (Math.abs(c.fov - k.f) > .01) { c.fov = k.f; c.updateProjectionMatrix(); } c.updateMatrixWorld(true); };
  OY.sahne = { kur: sahneKur, kam: sahneKam }; // denemeler ve açılış resmi (atolye/arayuz/kapak.cjs)
  const sahneKapat = () => { sahne = false; if (KK.Oyuncu.e && KK.Oyuncu.e.d) KK.Oyuncu.e.d.kon = 0; };

  // ---- akış ----
  const ilerlemeVar = () => { const v = KK.Kayit.v; return Object.keys(v.bolum).some(b => v.bolum[b].bitti) || Object.keys(v.surec).length > 0 || KK.Kayit.korTop() > 0; };
  const gorevBirak = () => { const G = KK.Gorev; serbestYatir(); if (G.aktif) { G.aktif = false; } if (KK.Savas.sustur) KK.Savas.sustur(); if (KK.Savas.birak) KK.Savas.birak(); KK.Savas.acik = false; if (KK.Dusman) KK.Dusman.baris = true; G.isaret = G.patron = null; KK.Oyuncu.olu = false; KK.Oyuncu.olum = 0; KK.Ana.yavaslat(1, 0); filmde = false; filmT = -1; if (KK.Film && KK.Film.dur) KK.Film.dur(); };
  // serbest uçuşta toplananın beşte biri, uçuş başına en çok 200; sayfa kapansa da kaybolmasın diye gizlenince de yatırılır
  const serbestYatir = () => { if (OY.kip !== 'serbest') return; const n = Math.min(200, Math.floor((OY.kor || 0) * .2)); if (n > yatan) { KK.Kayit.korEkle(n - yatan); yatan = n; } };
  // başlık sahnesine geç; ekran: açılacak menü
  const baslik = async (ekran, b) => { gorevBirak(); KK.Hud.goster(false); KK.Hud.temizle(); KK.Girdi.ac(false); KK.Ana.dur = OY.durdu = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); if (KK.Gorev.id !== 'gol' || !KK.Gorev.hazir) await gecisYukle('gol', 'YUVAYA'); OY.bolum = null; sahneKur('gol'); kipYaz('baslik'); if (KK.Ses.sahne) KK.Ses.sahne('baslik', 'gol'); if (ekran) KK.Menu.ac(ekran, b); };
  // başka haritaya geçiş: yükleme ekranı öne gelir, yerin adıyla
  const gecisYukle = async (id, et) => { const A = KK.Acilis; A.ac({ etiket: et || KK.YER[id].ad.toLocaleUpperCase('tr') }); await bekle(60); await dunya(id, (q, b, T) => A.ilerle(q * .86, b, T)); await isit(q => A.ilerle(.86 + .14 * q)); A.ilerle(1); A.kapat(.5); };
  // is: aynı anda tek geçiş. sonra: süren geçiş bitince başlar (bölüm sonucu kaybolmasın)
  const is = (f, sonra) => async (...a) => { while (mesgul) { if (!sonra) return; await bekle(80); } mesgul = true; try { await f(...a); } catch (e) { KK.HATA('akış', e); KK.Menu.kapat(); KK.Acilis.hata(e); } finally { mesgul = false; } if (document.hidden && ucusta() && !OY.durdu) OY.dur(true); };
  OY.oyna = is(async (id, o) => {
    o = o || {}; const K = KK.Kayit, s = o.devam ? K.surec(id) : null; KK.Menu.kapat(); KK.Acilis.kapat(.45); await KK.Hud.karart(1, .42); gorevBirak(); OY.durdu = false; KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); sahneKapat(); if (KK.Gorev.id !== id || !KK.Gorev.hazir) await gecisYukle(id);
    if (!o.serbest && !s) K.surecSil(id); OY.no = s ? s.no : Math.floor(Math.random() * 1e9) + 1; OY.bolum = id; OY.kor = 0; yatan = 0; kipYaz(o.serbest ? 'serbest' : 'bolum'); KK.Hud.temizle(); KK.Hud.goster(true); if (KK.Ses.sahne) KK.Ses.sahne('ucus', id); KK.Girdi.ac(true); KK.Gorev.basla(id, { serbest: !!o.serbest, devam: s ? s.veri : null }); if (KK.C.kesme) KK.C.kesme();
    if (o.serbest) KK.Hud.baslik('Serbest uçuş', KK.YER[id].ad.toLocaleUpperCase('tr'), 3); else if (s) KK.Hud.baslik(KK.YER[id].ad, 'KALDIĞIN YERDEN', 2.6); await KK.Hud.karart(0, .7); });
  OY.devam = () => { const v = KK.Kayit.v.surec, L = Object.keys(v).filter(b => KK.Kayit.surec(b) && !KK.Menu.kapali(b)); if (L.length) return OY.oyna(L[L.length - 1], { devam: true }); const id = KK.BOLUM.find(b => !(KK.Kayit.v.bolum[b] && KK.Kayit.v.bolum[b].bitti) && !KK.Menu.kapali(b)); if (id) OY.oyna(id, {}); else KK.Menu.ac('sefer'); };
  // mola: dünya donar, müzik kısılır, parmaklar bırakılır
  OY.dur = d => { if (!ucusta() || d === OY.durdu || KK.Menu.acik === 'kopma') return; OY.durdu = d; KK.Ana.dur = d; if (KK.Ses.duraklat) KK.Ses.duraklat(d); if (d) { KK.Girdi.ac(false); KK.Menu.ac('mola', molaBilgi()); } else { KK.Menu.kapat(); if (!filmde) KK.Girdi.ac(true); } KK.yay(d ? 'durdu' : 'surdu'); };
  const molaBilgi = () => { const G = KK.Gorev, s = OY.kip === 'serbest'; return { bolum: OY.bolum, serbest: s, amac: s ? 'Serbest uçuş' : G.durum && G.durum.yazi || KK.YER[OY.bolum].ad, kontrol: !s && !filmde && !!G.don, baris: !!(KK.Dusman && KK.Dusman.baris) }; };
  OY.surdur = () => { if (OY.durdu) OY.dur(false); };
  OY.kontrole = is(async () => { if (!OY.durdu) return; KK.Menu.kapat(); await KK.Hud.karart(1, .3); OY.durdu = KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); KK.Savas.birak && KK.Savas.birak(); KK.Gorev.don(); KK.Girdi.ac(true); await KK.Hud.karart(0, .45); });
  // serbest uçuşun iki isteği: düşman ateşi ve yeniden kurulan dünya
  OY.dusman = ac => { if (KK.Gorev.dusmanlar) KK.Gorev.dusmanlar(ac); }; OY.tazeDunya = is(async () => { KK.Menu.kapat(); await KK.Hud.karart(1, .3); OY.durdu = KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); if (KK.Gorev.yenile) KK.Gorev.yenile(); KK.Girdi.ac(true); await KK.Hud.karart(0, .5); });
  OY.basliga = is(async ekran => { KK.Menu.kapat(); await KK.Hud.karart(1, .4); await baslik(ekran || 'menu'); await KK.Hud.karart(0, .7); });
  // sayfayı tazele ve aynı yere dön (kopan çizim, yeni sürüm)
  const DON = 'kizil-kanat-don', halim = () => ucusta() ? { bolum: OY.bolum, serbest: OY.kip === 'serbest' } : null; OY.yenile = () => { serbestYatir(); try { const h = halim(); if (h) sessionStorage.setItem(DON, JSON.stringify(h)); } catch (e) { /* bellek kapalı */ } KK.Kayit.gonder(); setTimeout(() => location.reload(), 120); };
  const donus = async () => { let h = null; try { h = JSON.parse(sessionStorage.getItem(DON) || 'null'); sessionStorage.removeItem(DON); } catch (e) { h = null; } const c = window.claude && window.claude.hot; if (!h && c) try { h = c.data || (c.ready ? await Promise.race([new Promise(r => c.ready(r)), bekle(1200)]) : null); } catch (e) { h = null; } return h && h.bolum && KK.Bolumler[h.bolum] && !KK.Menu.kapali(h.bolum) ? h : null; };

  // ---- olaylar ----
  KK.on('duraklat', () => { if (mesgul || !ucusta()) return; if (OY.durdu) { if (KK.Menu.acik === 'mola') OY.dur(false); } else if (!filmde && !KK.Oyuncu.olu) { KK.Ses.cal('dokun'); OY.dur(true); } });
  KK.on('kontrol', o => { if (OY.kip === 'bolum') KK.Kayit.surecYaz(o.bolum, { no: OY.no, asama: o.veri.a, sn: o.veri.sn, veri: o.veri }); });
  KK.on('filmBasla', () => { filmT = 0; }); KK.on('filmBitti', () => { filmT = -1; if (!filmde) return; filmde = false; KK.Hud.film(false); if (ucusta() && !OY.durdu) KK.Girdi.ac(true); }); addEventListener('pointerup', () => { if (filmde && !OY.durdu && filmT > 1.2 && KK.Film && KK.Film.gec) KK.Film.gec(); });
  KK.on('gorevBitti', s => { if (OY.kip !== 'bolum') return; const once = KK.Kayit.v.bolum[s.bolum], ilk = !(once && once.bitti), kor = Math.round((s.kor || 0) * (ilk ? 1 : .5)), r = KK.Kayit.bitir(s.bolum, { yildiz: s.yildiz, sure: s.sure, madalya: s.madalya, kor }); kipYaz('sonuc'); KK.Girdi.ac(false); is(async () => { await bekle(1400); await KK.Hud.karart(1, .7); gorevBirak(); KK.Hud.goster(false); KK.Hud.temizle(); if (s.bolum === 'gol') sahneKur('gol'); if (KK.Ses.sahne) KK.Ses.sahne('yuva', s.bolum); KK.Menu.ac('sonuc', { bolum: s.bolum, yildiz: s.yildiz, sure: s.sure, kor, madalya: s.madalya, yeni: r.yeni, ilk: r.ilk, rekor: r.rekor }); await KK.Hud.karart(0, .9); }, true)(); });
  KK.on('menu', ad => { if (OY.kip === 'baslik' && KK.Ses.sahne) { const s = ad === 'yuva' ? 'yuva' : 'baslik'; if (OY.sesS !== s) { OY.sesS = s; KK.Ses.sahne(s, 'gol'); } } });
  // telefon belleği boşalttı: kayıt duruyor, sayfa tazelenince kaldığı yerden sürer
  KK.on('cizimKoptu', () => { KK.Ana.dur = true; KK.Girdi.ac(false); if (KK.Ses.duraklat) KK.Ses.duraklat(true); if (OY.kip === 'yukle') KK.Acilis.hata(new Error('çizim koptu')); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) return; serbestYatir(); if (ucusta() && !OY.durdu && !mesgul) OY.dur(true); }); addEventListener('pagehide', serbestYatir);
  // döngü üst üste hata veriyorsa donmuş resimde bırakma
  const H0 = KK.HATA; let hs = 0, hT = 0; KK.HATA = (m, e) => { H0(m, e); if (m !== 'kare' || KK.GELISTIR) return; const z = performance.now(); hs = z - hT < 400 ? hs + 1 : 1; hT = z; if (hs === 120) { KK.Ana.dur = true; KK.Menu.ac('kopma'); } };

  // ---- döngü ----
  const sistem = { ad: 'oyun', sira: 80, adim: dt => { if (filmT >= 0) { filmT += dt; if (!filmde && filmT > .1 && ucusta()) { filmde = true; KK.Girdi.ac(false); KK.Hud.film(true); } } }, ciz: (a, dt) => { if (sahne) sahneKam(dt > 0 ? Math.min(dt, .1) : 0); } };

  // ---- sayfa açılınca ----
  OY.basla = async () => {
    const A = KK.Acilis, kok = document.getElementById('arayuz'); A.kur(kok); A.ilerle(.01); KK.Kayit.yukle(); EK.kipYaz(KK.Ayar.ekran); if (!KK.C.hazir && !KK.C.kur(document.getElementById('c'))) throw new Error('webgl2 yok'); boyut(); await bekle(0);
    KK.Hud.kur(kok); KK.Menu.kur(kok); KK.Ana.sistem(sistem); await KK.Ejder.yukle(); A.ilerle(.03); KK.Ucus.kur({ renk: KK.Kayit.v.renk }); KK.Girdi.ac(false); const ses = KK.Ses.yukle ? KK.Ses.yukle(['gol']) : null; await dunya('gol', (q, b, T) => A.ilerle(.03 + q * .83, b, T)); if (ses) await Promise.race([ses, bekle(6000)]);
    OY.acildi = true; boyut(); /* sayfa yüklenirken büyümüş olabilir */ sahneKur('gol'); for (let i = 0; i < 30; i++) KK.Ana.adim(1 / 60); sahneKam(0); await isit(q => A.ilerle(.86 + .13 * q)); await Promise.race([KK.Kayit.hazir, bekle(2500)]); const h = await donus(); KK.yay('ayar', KK.Ayar); KK.Ana.ciz(1, 1 / 60); KK.Ana.basla(); kipYaz('baslik'); const c = window.claude && window.claude.hot; if (c && c.snapshot) try { c.snapshot(halim); } catch (e) { /* eski sürüm */ }
    A.hazir(() => { if (KK.Ses.ac) KK.Ses.ac(); KK.Ses.cal('dokun'); if (KK.Ses.sahne) KK.Ses.sahne('baslik', 'gol'); OY.sesS = 'baslik'; KK.yay('ilkDokunus'); if (h) OY.oyna(h.bolum, h.serbest ? { serbest: true } : { devam: !!KK.Kayit.surec(h.bolum) }); else if (ilerlemeVar()) { KK.Menu.ac('menu'); A.tasi(KK.Menu.logoYeri()); } else OY.oyna('gol', {}); }); };
})(window.KK);
