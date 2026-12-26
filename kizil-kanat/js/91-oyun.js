/* Oyunun durumları ve parçaların birbirine bağlandığı tek yer: yükleme, başlık, bölüm, serbest uçuş, mola, sonuç, başlığa dönüş, gizlenen sayfa, kopan çizim, yeni sürüm.
   KK.Oyun.kip: 'yukle' | 'baslik' | 'bolum' | 'serbest' | 'sonuc'; .bolum: 'gol'...; .durdu mola mı; .yavrular: ['gol', ...] bitmiş bölümlerin yavruları; .kor: bu uçuşta toplanan
   .basla() sayfa açılınca (99-basla.js)   .oyna(id, { serbest, devam })   .devam() yarım kalan uçuş ya da sıradaki görev   .dur(true/false) mola   .surdur()   .kontrole() son kontrol noktası   .basliga(ekran)   .yenile() sayfayı tazele, kaldığı yerden sür
   Görev yürütücüsünü kullanır: KK.Gorev.yukle(id, ilerle), .basla(id, { serbest, devam }), .don(); olaylar 'gorevBitti', 'kontrol', 'filmBasla', 'filmBitti'
   Başlık sahnesi: ejderha KK.Bolumler[id].yuva çıkıntısında durur (KK.Ucus.film), kamera OY.KAM'dan. Yayar: 'kip' (kip adı) */
(function (KK) {
  'use strict';
  const M = KK.M, EK = KK.Ekran, D2 = Math.PI / 180, OY = KK.Oyun = { kip: 'yukle', bolum: null, yavrular: [], kor: 0, durdu: false, acildi: false, no: 0 }, bekle = ms => new Promise(r => setTimeout(r, ms)), kipYaz = k => { OY.kip = k; KK.yay('kip', k); }; let mesgul = false, durIste = 0, filmde = false, filmT = -1, yatan = 0;
  // başlık kamerası, ejderhaya göre: s sağ, g geri, y yukarı (m); yon ve eg derece (ejderhanın baktığı yönden); f dikey açı. dik: dik ekran
  OY.KAM = { baslik: { s: -5, g: 16, y: 3.9, yon: -2, eg: -8, f: 44 }, yuva: { s: -5.6, g: 14.5, y: 2.8, yon: -8, eg: -5, f: 45 }, dik: { s: -1, g: 23, y: 9, yon: 0, eg: -9, f: 58 } };

  // ---- ekran ve ayarlar ----
  const boyut = () => { clearTimeout(OY.bt); if (!KK.C.hazir || !EK.w) return; KK.Kalite.uygula(); KK.Ana.uyan(); };
  // yön döndüyse resim hemen kurulur ve oyun molaya geçer; yalnız boyu değiştiyse durulunca (her ara boyda tuvali yeniden ayırmak telefonu yorar)
  KK.on('ekran', e => { if (!OY.acildi) return; clearTimeout(OY.bt); if (e && e.dondu) { boyut(); if (ucusta() && !OY.durdu) OY.dur(true); } else OY.bt = setTimeout(boyut, 150); });
  KK.on('ayar', a => { EK.kipYaz(a.ekran); if (a.ekran !== EK.kip) a.ekran = EK.kip; KK.Ana.uyan(); }); KK.on('renk', r => KK.Ucus.kur({ renk: r })); KK.on('kayitGeldi', () => { KK.yay('ayar', KK.Ayar); if (KK.Oyuncu.e && KK.Oyuncu.e.renk !== KK.Kayit.v.renk) KK.Ucus.kur({ renk: KK.Kayit.v.renk }); });
  const ucusta = () => OY.kip === 'bolum' || OY.kip === 'serbest';

  // ---- yükleme ---- yayında çizgi inen baytla dolar (KK.Y0.bayt), geliştirirken adımla
  // Toplam nereden bilinir: bir kez inince gerçeği hatırlanır. İlk açılışta yayın listesinden toplanır (öteki haritaların, öteki göklerin dosyaları ve açılış resmi sayılmaz), sesler kendi tablosundan. Bilinmiyorsa MB yazılmaz, çizgi adımla dolar
  const YUK = 'kizil-kanat-yuk', animsa = () => { try { const q = JSON.parse(localStorage.getItem(YUK) || '{}'); if (q.s === KK.SURUM) return q; } catch (e) { /* bellek kapalı */ } return { s: KK.SURUM }; };
  const veriBayt = id => { const B = KK.Y0.bayt || {}, L = KK.Y0.liste || {}, Q = KK.Bolumler[id], P = new Set(), bas = KK.BOLUM.filter(b => b !== id).map(b => new RegExp('[_.]' + b + '([_.]|$)')); let n = 0;
    for (const f in L) { const g = /^gok_(.+)\.kkv$/.exec(f); if (g && g[1] !== (Q.gok || [])[0]) bas.push(new RegExp('^gok_' + g[1] + '[_.]')); } if ((Q.su || {}).hal !== 'lav') bas.push(/^su_lav/); const R = Object.keys(KK.Ejder && KK.Ejder.RENK || {}).filter(r => r !== 'kizil' && r !== KK.Kayit.v.renk); if (R.length) bas.push(new RegExp('^ejder_(govde|kanat)_(' + R.join('|') + ')_renk')); /* giyilmeyen renkler inmez */ const disi = f => /^kapak/.test(f) || bas.some(r => r.test(f)); for (const f in L) if (!disi(f)) P.add('paket-' + L[f] + '.json'); for (const f in B) if (P.has(f) || /\.webp$/.test(f) && !disi(f)) n += B[f]; return n; };
  const sesBayt = id => { const T = KK.Ses.T, H = (KK.Ses.HARITA || {})[id], m = T && T.muzik && T.muzik.baslik, p = m && m.par && m.par[m.par.length - 1]; if (!T || !T.serit) return 0; let n = p ? p[0] + p[1] : 0; for (const f of ['ejder'].concat(H && H.serit || [])) n += T.serit[f] && T.serit[f].bayt || 0; return n; };
  // haritayı kur; ağ hatası sessiz geçilmez: yarım dünyayla oyun açılmaz. acilis { once, ses }: sayfa ilk açılırken ejderha ve sesler de aynı çizgide iner
  const dunya = async (id, ilerle, acilis) => {
    const n0 = (KK.hatalar || []).length, b0 = acilis ? 0 : KK.Y.inen, ad = acilis ? id : id + '+', bil = KK.Y0 ? animsa()[ad] || 0 : 0, V = KK.Y0 && acilis && !bil ? veriBayt(id) : 0; let adim = 0;
    const yaz = () => { const b = KK.Y.inen - b0, s = V ? sesBayt(id) : 0, T = bil || V + s; ilerle(T ? Math.min(1, b / T) : adim, b, bil || s ? T : 0); };
    KK.Y.ilerle = yaz; try { if (acilis) await acilis.once(); if (id !== 'gol' && KK.Yuva) KK.Yuva.temizle(); await KK.Gorev.yukle(id, k => { adim = k; yaz(); }); if (id === 'gol' && KK.Yuva) try { await KK.Yuva.yukle(); yuvaBul(id); yuvaKur(); } catch (e) { KK.HATA('yuva', e); } if (acilis && acilis.ses) await Promise.race([acilis.ses, bekle(6000)]); } finally { KK.Y.ilerle = null; }
    const H = (KK.hatalar || []).slice(n0).find(h => /failed to fetch|load failed|networkerror|network error|\b[45]\d\d\b/i.test(h) && !/harita_|kale_/.test(h) && (KK.Y0 || !/\b404\b/.test(h))); /* geliştirirken henüz pişmemiş dosya (404) engel değil */ if (H) throw new Error(H.slice(0, 200)); if (KK.Y0) try { const q = animsa(); q[ad] = KK.Y.inen - b0 || q[ad]; localStorage.setItem(YUK, JSON.stringify(q)); } catch (e) { /* yer yok */ } };
  // bütün gölgelendiriciler oynarken değil, yükleme resminin arkasında bir kez çizilir (10-cizer.js). Isıtma bir kolaylıktır: bozulursa oyun yine açılır, döngü eski haline döner
  const isit = async q => { const e0 = KK.Ana.elle; try { await KK.C.isit(q); } catch (e) { KK.HATA('ısıtma', e); KK.Ana.elle = e0; } };

  // ---- başlık sahnesi ---- ejderha yuvasının ucunda, son ışıkta; kamera nefes alır gibi oynar
  const k = { s: 0, g: 0, y: 0, yon: 0, eg: 0, f: 40, ilk: true }, yv = { x: 0, y: 60, z: 0, yon: 0 }; let sahne = false, t = 0;
  const yuvaBul = id => { const b = KK.Bolumler[id] || {}, h = KK.Arazi.harita && KK.Arazi.harita.yer && KK.Arazi.harita.yer.yuva, y = h || b.yuva || yv; yv.x = y.x; yv.z = y.z; yv.yon = y.yon || 0; yv.y = y.y === undefined ? KK.Arazi.yuk(y.x, y.z) : y.y; };
  const yuvaKur = () => { if (KK.Yuva && KK.Yuva.kur) KK.Yuva.kur({ x: yv.x, y: yv.y, z: yv.z, yon: yv.yon, hal: OY.yavrular.length || 'bos' }); }; // çalı yuva (24-yuva.js): beş çukur, kurtarılan kadarı dolu
  const sahneKur = id => { yuvaBul(id); if (id === 'gol') yuvaKur(); sahne = true; k.ilk = true; KK.Kamera.kip = 'serbest'; KK.Ucus.koy(yv.x, yv.y + 3.1, yv.z, yv.yon, 0); KK.Kamera.kip = 'serbest'; KK.Ucus.film((dt, O, d) => { O.p.set(yv.x, yv.y + 3.1, yv.z); O.yon = yv.yon; O.yunus = O.yatis = O.hiz = O.donus = 0; if (d) { d.kon = 1; d.hiz = d.yunus = d.yatis = d.donus = d.tirman = d.itki = d.fren = d.dalis = d.alev = d.nefes = d.su = d.olum = d.takla = 0; } }); if (KK.C.kesme) KK.C.kesme(); };
  const sahneKam = dt => { const a = EK.h > EK.w ? OY.KAM.dik : KK.Menu.acik === 'yuva' ? OY.KAM.yuva : OY.KAM.baslik, q = k.ilk ? 1 : 1 - Math.exp(-2.2 * dt); k.ilk = false; for (const n of ['s', 'g', 'y', 'yon', 'eg', 'f']) k[n] += (a[n] - k[n]) * q; t += dt; const c = KK.C.kam, s = Math.sin(yv.yon), e = Math.cos(yv.yon), x = k.s + Math.sin(t * .21) * .35, z = k.g + Math.sin(t * .13 + 1) * .3, y = k.y + Math.sin(t * .27 + 2) * .18; const X = yv.x + e * x - s * z, Z = yv.z + s * x + e * z, Y0 = yv.y + 3.1 + y, Y = Math.max(Y0, KK.Arazi.yuk(X, Z) + 1.5); /* yamaç kamerayı yukarı iterse ejderha kadrajda kalsın diye o kadar aşağı bakılır */ c.position.set(X, Y, Z); c.rotation.set((k.eg + Math.sin(t * .19) * .25) * D2 - Math.atan2(Y - Y0, Math.hypot(x, z)), -(yv.yon + (k.yon + Math.sin(t * .11) * .5) * D2), 0, 'YXZ'); if (Math.abs(c.fov - k.f) > .01) { c.fov = k.f; c.updateProjectionMatrix(); } c.updateMatrixWorld(true); };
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
  const gecisYukle = async (id, et) => { const A = KK.Acilis; A.ac({ etiket: et || KK.YER[id].ad.toLocaleUpperCase('tr') }); await bekle(60); KK.Ana.elle = true; /* yarım dünya ne yürür ne çizilir; yükleme bozulursa döngü durmuş kalır, hata ekranı sayfayı yeniler */ await dunya(id, (q, b, T) => A.ilerle(q * .86, b, T)); await isit(q => A.ilerle(.86 + .14 * q)); if (KK.C.koptu) throw new Error('çizim koptu'); KK.Ana.elle = false; A.ilerle(1); A.kapat(.5); };
  // durIste: geçiş sürerken istenen mola (1 düğme, 2 sayfa gizlendi), geçiş bitince açılır
  // Geçişin sonundaki açılma (karart(0)) beklenmez: resim açılırken menü de düğmeler de çalışır, erken dokunuş kaybolmaz; yeni geçiş olduğu koyuluktan sürer
  // is: aynı anda tek geçiş. sonra: süren geçiş bitince başlar (bölüm sonucu kaybolmasın)
  const is = (f, sonra) => async (...a) => { while (mesgul) { if (!sonra) return; await bekle(80); } mesgul = true; durIste = 0; try { await f(...a); } catch (e) { KK.HATA('akış', e); KK.Menu.kapat(); KK.Acilis.hata(e); } finally { mesgul = false; } if ((document.hidden || durIste === 2 || durIste && !filmde && !KK.Oyuncu.olu) && ucusta() && !OY.durdu) OY.dur(true); };
  OY.oyna = is(async (id, o) => {
    o = o || {}; const K = KK.Kayit, s = o.devam ? K.surec(id) : null; KK.Menu.kapat(); KK.Acilis.kapat(.45); await KK.Hud.karart(1, .42); gorevBirak(); OY.durdu = false; KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); sahneKapat(); if (KK.Gorev.id !== id || !KK.Gorev.hazir) await gecisYukle(id);
    if (!o.serbest && !s) K.surecSil(id); OY.no = s ? s.no : Math.floor(Math.random() * 1e9) + 1; OY.bolum = id; OY.kor = 0; yatan = 0; kipYaz(o.serbest ? 'serbest' : 'bolum'); KK.Hud.temizle(); KK.Hud.goster(true); if (KK.Ses.sahne) KK.Ses.sahne('ucus', id); KK.Girdi.ac(true); KK.Gorev.basla(id, { serbest: !!o.serbest, devam: s ? s.veri : null }); if (KK.C.kesme) KK.C.kesme(); if (KK.Film && KK.Film.oynuyor === true) { filmAc(); await bekle(300); } /* film karanlıkta başladı: göstergeler resim açılmadan çekilsin */
    if (o.serbest) KK.Hud.baslik('Serbest uçuş', KK.YER[id].ad.toLocaleUpperCase('tr'), 3); else if (s) KK.Hud.baslik(KK.YER[id].ad, 'KALDIĞIN YERDEN', 2.6); KK.Hud.karart(0, .7); });
  // sıradaki iş: en son yarım kalan uçuş, yoksa bitmemiş ilk açık bölüm -> { id, surec } | null (ana menünün ilk düğmesi de bunu yazar)
  OY.sira = () => { const K = KK.Kayit, L = KK.BOLUM.filter(b => K.surec(b) && !KK.Menu.kapali(b)).sort((a, b) => (K.surec(b).z || 0) - (K.surec(a).z || 0)); if (L.length) return { id: L[0], surec: K.surec(L[0]) }; const id = KK.BOLUM.find(b => !KK.yavru(b) && !KK.Menu.kapali(b)); return id ? { id, surec: null } : null; };
  OY.devam = () => { const s = OY.sira(); if (s) OY.oyna(s.id, { devam: !!s.surec }); else KK.Menu.ac('sefer'); };
  // mola: dünya donar, müzik kısılır, parmaklar bırakılır
  OY.dur = d => { if (!ucusta() || d === OY.durdu || KK.Menu.acik === 'kopma') return; OY.durdu = d; KK.Ana.dur = d; if (KK.Ses.duraklat) KK.Ses.duraklat(d); if (d) { KK.Girdi.ac(false); KK.Menu.ac('mola', molaBilgi()); } else { KK.Menu.kapat(); if (!filmde) KK.Girdi.ac(true); } KK.yay(d ? 'durdu' : 'surdu'); };
  const molaBilgi = () => { const G = KK.Gorev, s = OY.kip === 'serbest'; return { bolum: OY.bolum, serbest: s, amac: s ? 'Serbest uçuş' : G.durum && G.durum.yazi || KK.YER[OY.bolum].ad, kontrol: !s && !filmde && !!G.don, baris: !!(KK.Dusman && KK.Dusman.baris) }; };
  OY.surdur = () => { if (OY.durdu) OY.dur(false); };
  OY.kontrole = is(async () => { if (!OY.durdu) return; KK.Menu.kapat(); await KK.Hud.karart(1, .3); OY.durdu = KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); KK.Gorev.don(); KK.Girdi.ac(true); KK.Hud.karart(0, .45); });
  // serbest uçuşun iki isteği: düşman ateşi ve yeniden kurulan dünya
  OY.dusman = ac => { if (KK.Gorev.dusmanlar) KK.Gorev.dusmanlar(ac); }; OY.tazeDunya = is(async () => { KK.Menu.kapat(); await KK.Hud.karart(1, .3); OY.durdu = KK.Ana.dur = false; if (KK.Ses.duraklat) KK.Ses.duraklat(false); if (KK.Gorev.yenile) KK.Gorev.yenile(); KK.Girdi.ac(true); KK.Hud.karart(0, .5); });
  OY.basliga = is(async ekran => { KK.Menu.kapat(); await KK.Hud.karart(1, .4); await baslik(ekran || 'menu'); KK.Hud.karart(0, .7); });
  // sayfayı tazele ve aynı yere dön (kopan çizim, yeni sürüm)
  const DON = 'kizil-kanat-don', halim = () => ucusta() ? { bolum: OY.bolum, serbest: OY.kip === 'serbest' } : null; OY.yenile = () => { serbestYatir(); try { const h = halim(); if (h) sessionStorage.setItem(DON, JSON.stringify(h)); } catch (e) { /* bellek kapalı */ } KK.Kayit.gonder(); setTimeout(() => location.reload(), 120); };
  const donus = async () => { let h = null; try { h = JSON.parse(sessionStorage.getItem(DON) || 'null'); sessionStorage.removeItem(DON); } catch (e) { h = null; } const c = window.claude && window.claude.hot; if (!h && c) try { h = c.data || (c.ready ? await Promise.race([new Promise(r => c.ready(r)), bekle(1200)]) : null); } catch (e) { h = null; } return h && h.bolum && KK.Bolumler[h.bolum] && !KK.Menu.kapali(h.bolum) ? h : null; };

  // ---- olaylar ----
  KK.on('duraklat', () => { if (!ucusta()) return; if (mesgul) { durIste = durIste || 1; return; } /* resim açılırken basıldı: geçiş biter bitmez mola */ if (OY.durdu) { if (KK.Menu.acik === 'mola') OY.dur(false); } else if (!filmde && !KK.Oyuncu.olu) { KK.Ses.cal('dokun'); OY.dur(true); } });
  KK.on('kontrol', o => { if (OY.kip === 'bolum') KK.Kayit.surecYaz(o.bolum, { no: OY.no, asama: o.veri.a, sn: o.veri.sn, veri: o.veri }); });
  // ne telefon ne hesap saklayabiliyorsa bir kez açıkça söylenir
  let soylendi = false; KK.on('kontrol', () => { if (KK.Kayit.tutuyor || soylendi) return; soylendi = true; KK.Hud.altyazi('Bu telefon kaydı tutamıyor. Sayfa açık kaldıkça oyun sürer.', 6); });
  const filmAc = () => { filmde = true; KK.Girdi.ac(false); KK.Hud.film(true); if (KK.Ses.sahne) KK.Ses.sahne('film', OY.bolum); };
  KK.on('filmBasla', () => { filmT = 0; }); KK.on('filmBitti', () => { filmT = -1; if (!filmde) return; filmde = false; KK.Hud.film(false); if (!ucusta()) return; if (KK.Ses.sahne) KK.Ses.sahne('ucus', OY.bolum); if (!OY.durdu) KK.Girdi.ac(true); }); addEventListener('pointerup', () => { if (filmde && !OY.durdu && filmT > 1.2 && KK.Film && KK.Film.gec) KK.Film.gec(); });
  KK.on('gorevBitti', s => { if (OY.kip !== 'bolum') return; const once = KK.Kayit.v.bolum[s.bolum], ilk = !(once && once.bitti), kor = Math.round((s.kor || 0) * (ilk ? 1 : .5)), r = KK.Kayit.bitir(s.bolum, { yildiz: s.yildiz, sure: s.sure, madalya: s.madalya, kor }); kipYaz('sonuc'); KK.Girdi.ac(false); KK.Hud.film(true, false); /* son sahnenin üstüne düğmeler dönmesin: şeritler karanlığa kadar kalır */ is(async () => { await bekle(1400); await KK.Hud.karart(1, .7); gorevBirak(); KK.Hud.goster(false); KK.Hud.temizle(); if (KK.Gorev.id !== 'gol') await gecisYukle('gol', 'YUVAYA'); sahneKur('gol'); if (KK.Ses.sahne) KK.Ses.sahne('yuva', 'gol'); KK.Menu.ac('sonuc', { bolum: s.bolum, yildiz: s.yildiz, sure: s.sure, kor, madalya: s.madalya, yeni: r.yeni, ilk: r.ilk, rekor: r.rekor }); KK.Hud.karart(0, .9); }, true)(); });
  KK.on('menu', ad => { if (OY.kip === 'baslik' && KK.Ses.sahne) { const s = ad === 'yuva' ? 'yuva' : 'baslik'; if (OY.sesS !== s) { OY.sesS = s; KK.Ses.sahne(s, 'gol'); } } });
  // telefon belleği boşalttı: kayıt duruyor, sayfa tazelenince kaldığı yerden sürer
  KK.on('cizimKoptu', () => { KK.Ana.dur = true; KK.Girdi.ac(false); if (KK.Ses.duraklat) KK.Ses.duraklat(true); if (OY.kip === 'yukle' || KK.Acilis.durum === 'yukle') KK.Acilis.hata(new Error('çizim koptu')); /* yükleme ekranı menünün üstünde durur: orada söylenir */ });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) return; serbestYatir(); if (mesgul) durIste = 2; /* geçiş sürerken gidildi: bitince mola açılır, dönen oyuncu ejderhayı kendi başına uçar bulmaz */ else if (ucusta() && !OY.durdu) OY.dur(true); }); addEventListener('pagehide', serbestYatir);
  // döngü üst üste hata veriyorsa donmuş resimde bırakma
  const H0 = KK.HATA; let hs = 0, hT = 0; KK.HATA = (m, e) => { H0(m, e); if (m !== 'kare' || KK.GELISTIR) return; const z = performance.now(); hs = z - hT < 400 ? hs + 1 : 1; hT = z; if (hs === 120) { KK.Ana.dur = true; KK.Menu.ac('kopma'); } };

  // ---- döngü ----
  const sistem = { ad: 'oyun', sira: 80, adim: dt => { if (filmT >= 0) { filmT += dt; if (!filmde && filmT > .1 && ucusta()) filmAc(); } if ((filmT >= 0 || KK.Gorev.patron) && KK.Kalite) KK.Kalite.mesgul = 1.5; /* film ve patron kavgasında çözünürlük denenmez */ }, ciz: (a, dt) => { if (sahne) sahneKam(dt > 0 ? Math.min(dt, .1) : 0); } };

  // ---- sayfa açılınca ----
  OY.basla = async () => {
    const A = KK.Acilis, kok = document.getElementById('arayuz'); A.kur(kok); A.ilerle(.01); KK.Kayit.yukle(); EK.kipYaz(KK.Ayar.ekran); if (!KK.C.hazir && !KK.C.kur(document.getElementById('c'))) throw new Error('webgl2 yok'); boyut(); await bekle(0);
    KK.Hud.kur(kok); KK.Menu.kur(kok); KK.Ana.sistem(sistem); const ses = KK.Ses.yukle ? KK.Ses.yukle(['gol']) : null; await dunya('gol', (q, b, T) => A.ilerle(.03 + q * .83, b, T), { ses, once: async () => { await KK.Ejder.yukle(); KK.Ucus.kur({ renk: KK.Kayit.v.renk }); KK.Girdi.ac(false); } });
    OY.acildi = true; boyut(); /* sayfa yüklenirken büyümüş olabilir */ sahneKur('gol'); for (let i = 0; i < 30; i++) KK.Ana.adim(1 / 60); sahneKam(0); await isit(q => A.ilerle(.86 + .13 * q)); if (KK.C.koptu) throw new Error('çizim koptu'); await Promise.race([KK.Kayit.hazir, bekle(2500)]); const h = await donus(); KK.yay('ayar', KK.Ayar); KK.Ana.ciz(1, 1 / 60); KK.Ana.basla(); kipYaz('baslik'); const c = window.claude && window.claude.hot; if (c && c.snapshot) try { c.snapshot(halim); } catch (e) { /* eski sürüm */ }
    // ilk dokunuş sesi açar. İlk kez gelen doğrudan göreve uçar; yalnız uçmak isteyen için altta ikinci yazı durur
    const uyan = () => { if (KK.Ses.ac) KK.Ses.ac(); KK.Ses.cal('dokun'); if (KK.Ses.sahne) KK.Ses.sahne('baslik', 'gol'); OY.sesS = 'baslik'; KK.yay('ilkDokunus'); };
    A.hazir(() => { uyan(); if (h) OY.oyna(h.bolum, h.serbest ? { serbest: true } : { devam: !!KK.Kayit.surec(h.bolum) }); else if (ilerlemeVar()) { KK.Menu.ac('menu'); A.tasi(KK.Menu.logoYeri()); } else OY.oyna('gol', {}); }, h || ilerlemeVar() ? null : ['Serbest uçuş', () => { uyan(); OY.oyna('gol', { serbest: true }); }], !h && ilerlemeVar() ? 'Başlamak için dokun' : ''); };
})(window.KK);
