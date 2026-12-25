/* Görev yürütücüsü: haritayı kurar, aşamaları yürütür, kontrol noktası, madalya, sonuç, serbest uçuş. Savaş, düşman ve patronun adımını da buradan çağırır.
   await KK.Gorev.yukle(id, ilerle(0-1))   dünyayı yükler ve yerleştirir (başlık ekranında da yaşar: kayıklar gezer, kimse atmaz)
   KK.Gorev.basla(id, { serbest, devam: kontrol noktası verisi | null, filmsiz })   görevi ya da serbest uçuşu başlatır
   KK.Gorev.adim(dt, w)   aynı adımda ikinci çağrı yok sayılır (basla kendi sistemini de ekler)      KK.Gorev.temizle()   her şeyi geri bırakır
   KK.Gorev.don() ölünce son kontrol noktasına   .yenile() serbest uçuşta her şeyi yeniden kurar   .dusmanlar(açık) serbest uçuşta düşman ateşi
   HUD OKUR
     .durum { asama (ad), no, yazi, etiket, hedef {x,y,z} | null, uzaklik, patron { ad, can 0-1 } | null, kalan, toplam, ilerleme 0-1, sure, serbest, film }
     .isaret null | { p:{x,y,z}, ad }      .patron null | { ad, can, azami }
   OLAYLAR  'asama' {no, ad, yazi, etiket}  'kontrol' {bolum, veri}  'madalya' {ad, yazi, alt}  'isaretAtesi' {x,y,z}  'filmBasla' / 'filmBitti' {ad}
            'bitti' ve 'gorevBitti' { bolum, sure (sn), yildiz 1-3, madalya: { ad: 1 }, kor, dusme } */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, D = KK.Dusman, P = KK.Patron, O = KK.Oyuncu, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);
  const DU = { asama: null, no: -1, yazi: '', etiket: '', hedef: null, uzaklik: 0, patron: null, kalan: 0, toplam: 0, ilerleme: 0, sure: 0, serbest: false, film: null };
  const G = KK.Gorev = { durum: DU, isaret: null, patron: null, hazir: false, aktif: false, serbest: false, id: null, B: null, Y: null, K: null, liste: null, no: -1, sure: 0, mad: {}, dusmeAsama: 0, dogum: null, yumurta: null, kafes: -1, kirli: false };
  const HE = { x: 0, y: 0, z: 0 }, IS = { p: HE, ad: '' }, PA = { ad: '', can: 0, azami: 1 }, PB = { ad: '', can: 0 }, AS = { no: 0, ad: '', yazi: '', etiket: '' }; let as = null, sayac = 0, film = null, filmT = 0, sistemVar = false, damga = -1, kalanT = 0, balikT = 0, isaretT = 0, uyari = 0;

  /* ==================== yükleme ve yerleşim ==================== */
  const dene = async (f, ad) => { try { return await f(); } catch (e) { KK.HATA('görev yüklemesi: ' + ad, e); return null; } };
  const jsonAl = async ad => { try { return await KK.Y.json(ad); } catch (e) { return null; } };
  G.yukle = async (id, ilerle) => {
    const b = KK.Bolumler[id]; if (!b || !b.hazir) throw new Error('bölüm hazır değil: ' + id); if (G.hazir) G.temizle(); const t = b.tur || {}, H = await jsonAl('harita_' + id + '.json'); G.id = id; G.B = b; G.K = await jsonAl('kale_' + id + '.json');
    // [iş, ağırlık, ad]: ilerleme çubuğu ağırlıkla dolar
    const I = [[() => KK.Arazi.yukle(id), 24, 'arazi'], [() => b.gok && KK.Gok && KK.Gok.yukle(b.gok[0], b.gok[1]), 8, 'gök'], [() => KK.Su.yukle(b.su || {}), 6, 'su'], [() => KK.Bitki.yukle(id), 14, 'bitki'], [() => KK.Yapi.yukle(t.yapi || undefined, G.K), 18, 'yapı'], [() => KK.Arac.yukle(t.arac), 8, 'araç'], [() => KK.Kal.yukle(t.kal), 8, 'kalabalık'], [() => KK.Efekt.yukle(), 6, 'efekt'], [() => KK.Yangin.kur(), 2, 'yangın'], [() => KK.SavasCiz.kur(), 1, 'çizgiler']];
    let top = 0, k = 0; for (const i of I) top += i[1]; for (const i of I) { await dene(i[0], i[2]); k += i[1]; if (ilerle) ilerle(k / top * .97); }
    G.Y = yerler(H, b); if (b.yuva && G.Y.yuva) Object.assign(b.yuva, G.Y.yuva); G.hazir = true; kurDunya(); G.temiz = true; sistem(); if (ilerle) ilerle(1);
  };
  // harita dosyasındaki yerler; dosya yoksa bölümün kendi yedeği. y yoksa araziden
  const yerler = (H, b) => { const Y = {}, q = H && H.yer || {}; for (const a in b.yerler || {}) Y[a] = Object.assign({}, b.yerler[a]); for (const a in q) Y[a] = Object.assign(Y[a] || {}, q[a]); if (!Y.yuva) Y.yuva = Object.assign({}, b.yuva); if (!Y.basla) Y.basla = Object.assign({}, b.basla); for (const a in Y) if (Y[a].y === undefined) Y[a].y = Math.max(0, KK.Arazi.yuk(Y[a].x, Y[a].z)); return Y; };
  const kurDunya = () => {
    bosalt(); if (G.kirli) { KK.Yapi.temizle(); KK.Arac.temizle(); KK.Kal.temizle(); KK.Yangin.temizle(); KK.Efekt.temizle(); if (KK.Bitki.yenile) KK.Bitki.yenile(); } G.kirli = true; const L = G.liste = G.B.yerlesim(G.Y, G.K), kim = D.kur(L); if (D.kusKur) for (const k of L.kuslar || []) D.kusKur(k);
    if (L.patron) P.kur(Object.assign({}, L.patron, { ust: kim[L.patron.ust] || null })); if (KK.C) KK.C.golgeKirli = true; D.baris = true;
  };
  const bosalt = () => { P.temizle(); if (G.kafes >= 0) KK.Arac.sil(G.kafes); G.kafes = -1; G.yumurta = null; S.temizle(); D.temizle(); };
  const sistem = () => { if (sistemVar || !KK.Ana) return; sistemVar = true; KK.Ana.sistem({ ad: 'gorev', sira: 30, adim: G.adim, ciz: () => KK.SavasCiz.ciz() }); };

  /* ==================== başlatma ==================== */
  G.basla = (id, o) => {
    o = o || {}; if (!G.hazir || G.id !== id) throw new Error('önce KK.Gorev.yukle(' + id + ')'); if (!G.temiz) kurDunya(); G.temiz = false; sistem(); const b = G.B, v = o.devam || null; G.aktif = true; G.serbest = DU.serbest = !!o.serbest; G.filmsiz = !!o.filmsiz; G.sure = v && v.sn || 0; G.mad = {}; G.dusme = v && v.dusme || 0; G.no = -1; G.dusmeAsama = 0; as = null; film = null; DU.film = null; isaretT = 0; uyari = 0;
    S.basla({ kukre: b.kukre || KK.yavru && KK.yavru('gol') || o.kukre }); D.baris = false; if (KK.Kamera.takip) KK.Kamera.takip(0);
    if (G.serbest) { const y = G.Y.basla; G.dogum = y; S.yerlestir(y.x, y.y, y.z, y.yon, 30); temizDurum(); KK.Muzik.durum('sakin', 2); return; }
    let i = 0; if (v && v.a > 0 && v.a < b.asamalar.length) { i = v.a; S.kor = v.kor || 0; if (KK.Oyun) KK.Oyun.kor = Math.round(S.kor); for (const a of v.mad || []) G.mad[a] = 1; D.say.kayik = 0; for (let j = 0; j < i; j++) atla(b.asamalar[j]); for (const g of v.yok || []) D.grupOldur(g); S.sustur(); }
    const d = dogumYeri(b.asamalar[i], i); G.dogum = d; S.yerlestir(d.x, d.y, d.z, d.yon, 30); asamaGec(i, !!v);
  };
  const temizDurum = () => { DU.asama = null; DU.no = -1; DU.yazi = DU.etiket = ''; DU.hedef = null; DU.patron = null; DU.kalan = DU.toplam = 0; DU.ilerleme = 0; G.isaret = G.patron = null; };
  // geçilmiş aşama: grubu sessizce yıkılmış sayılır (yarım kalan göreve dönüş)
  const atla = a => { const q = a.bitis || {}; if (q.yok) D.grupOldur(q.yok); if (q.patron) { const b = P.b; if (b) { b.durum = 7; S.hedefSil(b); if (b.id >= 0) KK.Arac.kir(b.id, b.x, b.y, b.z, 1); } yumurtaKoy(); } if (q.tut === 'yumurta') { yumurtaKoy(); S.ver(G.yumurta); } };
  // doğuş yeri: aşamanın hedefine bakan, açık ve yüksek bir yer. İlk aşamada bölümün başlangıcı
  const dogumYeri = (a, i) => {
    if (!i || !a) return G.Y.basla; if (a.dogum && G.Y[a.dogum]) return G.Y[a.dogum]; const h = hedefBul(a) ? HE : null, o = G.dogum || G.Y.basla; if (!h) return o; const e = G.Y.basla; let en = null, ep = -1e9;
    for (let k = 0; k < 16; k++) { const c = k / 16 * 6.2832; for (const r of [190, 270]) { const x = h.x + Math.sin(c) * r, z = h.z + Math.cos(c) * r, ye = KK.Arazi.yuk(x, z); if (Math.sqrt(x * x + z * z) > 1780) continue; const y = Math.max(ye, 0) + 34, acik = S.gorur(x, y, z, h.x, h.y + 12, h.z, -1); let p = (acik ? 60 : 0) - Math.max(0, ye) * .5 - uz3(x - e.x, 0, z - e.z) * .02 - (ye > h.y + 60 ? 80 : 0); if (p > ep) { ep = p; en = en || { x: 0, y: 0, z: 0, yon: 0 }; en.x = x; en.y = Math.max(y, h.y + 10); en.z = z; en.yon = Math.atan2(h.x - x, -(h.z - z)); } } }
    return en || o;
  };

  /* ==================== aşamalar ==================== */
  const muzik = (ad, sn) => { if (KK.Muzik && KK.Muzik.durum) KK.Muzik.durum(ad, sn); };
  const asamaGec = (i, devam) => {
    const L = G.B.asamalar, on = as; if (on && on.cikis) on.cikis(G); if (i >= L.length) { bitir(); return; } G.no = i; as = L[i]; sayac = 0; kalanT = 0; G.dusmeAsama = 0; S.kolay = 1; D.yavas = 1; DU.asama = as.ad; DU.no = i; DU.yazi = as.yazi; DU.etiket = as.etiket; DU.ilerleme = 0; const q = as.bitis || {}; S.onemGrup = q.yok || (as.hedef && as.hedef.grup) || null; DU.toplam = q.yok ? D.sag(q.yok) : 0; DU.kalan = DU.toplam;
    if (as.kontrol) kontrol(i, devam); if (q.patron) P.basla(); if (as.giris) as.giris(G); AS.no = i; AS.ad = as.ad; AS.yazi = as.yazi; AS.etiket = as.etiket; KK.yay('asama', AS); if (as.muzik) muzik(as.muzik, 2.5);
    const goster = () => { if (KK.Hud.amac) KK.Hud.amac(as.yazi, as.etiket); if (as.ipucu && KK.Hud.ipucu) KK.Hud.ipucu(as.ipucu[0], as.ipucu[1], as.ipucu[2]); }; if (as.film && !devam) filmOynat(as.film, goster); else goster();
  };
  const kontrol = (i, sessiz) => { G.dogum = i && !sessiz ? dogumYeri(as, i) : G.dogum || G.Y.basla; if (sessiz || !i) return; const mad = []; for (const a in G.mad) mad.push(a); if (KK.Hud.kontrol) KK.Hud.kontrol(); KK.yay('kontrol', { bolum: G.id, veri: { a: i, sn: Math.round(G.sure), dusme: G.dusme, kor: Math.round(S.kor), mad, yok: D.sag('liman') ? [] : ['liman'] } }); };
  G.asamaya = i => asamaGec(i, true); // deneme: doğrudan aşamaya geç

  // hedefin yeri HE'ye yazılır; yoksa false
  const hedefBul = a => {
    const h = a.hedef; if (!h) return false; DU.etiket = a.etiket;
    if (h.yer) { const y = G.Y[h.yer]; if (h.grup) { const e = D.yakin(h.grup, O.p.x, O.p.y, O.p.z); if (e && uz3(y.x - O.p.x, 0, y.z - O.p.z) < h.yakin) { HE.x = e.p.x; HE.y = e.p.y; HE.z = e.p.z; if (h.etiket) DU.etiket = h.etiket; return true; } } HE.x = y.x; HE.y = y.y + (h.ust === undefined ? 14 : h.ust); HE.z = y.z; return true; }
    if (h.grup) { const e = D.yakin(h.grup, O.p.x, O.p.y, O.p.z); if (!e) return false; HE.x = e.p.x; HE.y = e.p.y; HE.z = e.p.z; return true; }
    if (h.patron) { const b = P.b; if (!b) return false; HE.x = b.x; HE.y = b.y + 3; HE.z = b.z; return true; }
    if (h.yumurta) { const e = G.yumurta; if (!e || !e.yer) return false; HE.x = e.x; HE.y = e.y + 1; HE.z = e.z; return true; }
    if (h.ileri) { const s = Math.sin(O.yon), c = Math.cos(O.yon); let u = h.ileri, x, z; do { x = O.p.x + s * u; z = O.p.z - c * u; u *= .7; } while (u > 40 && KK.Arazi.yuk(x, z) > -1); HE.x = x; HE.y = 1; HE.z = z; return true; }
    return false;
  };
  const bittiMi = (a, dt) => {
    const q = a.bitis; if (typeof q === 'function') return q(G); if (q.yok) { kalanT -= dt; if (kalanT <= 0) { kalanT = .2; DU.kalan = D.sag(q.yok); } DU.ilerleme = DU.toplam ? 1 - DU.kalan / DU.toplam : 1; return DU.kalan === 0; }
    if (q.siyir) { if (O.siyir > .4) sayac += dt; DU.ilerleme = Math.min(1, sayac / q.siyir); return sayac >= q.siyir; } if (q.patron) return P.oldu(); if (q.tut) return O.tut === q.tut; if (q.sure) { sayac += dt; return sayac >= q.sure; }
    if (q.varis) { const y = G.Y[q.varis[0]]; return uz3(y.x - O.p.x, y.y + 6 - O.p.y, y.z - O.p.z) < q.varis[1]; } return false;
  };

  /* ==================== film ==================== */
  // KK.Film.oynat(ad, bilgi) söz döndürür; .oynuyor alanı varsa ona bakılır (eşzamanlı hızlı denemede sözler işlemez). En çok 26 sn beklenir
  const filmOynat = (ad, sonra) => {
    if (G.filmsiz || !KK.Film || !KK.Film.oynat) { if (sonra) sonra(); return; } film = { ad, sonra, bitti: false }; filmT = 0; DU.film = ad; S.acik = false; S.sustur(); D.baris = true; KK.yay('filmBasla', film); const f = film, tamam = () => { f.bitti = true; }; try { const s = KK.Film.oynat(G.id + '_' + ad, { G, yer: G.Y }); if (s && s.then) s.then(tamam, tamam); else tamam(); } catch (e) { KK.HATA('film ' + ad, e); tamam(); } if (KK.Film.oynuyor === undefined || KK.Film.oynuyor === false) f.bitti = true;
  };
  const filmAdim = dt => { filmT += dt; const f = film; if (!f.bitti && KK.Film.oynuyor !== false && filmT < 26) return; film = null; DU.film = null; S.acik = !O.olu; D.baris = false; KK.yay('filmBitti', f); if (f.sonra) f.sonra(); };

  /* ==================== olaylar ==================== */
  const madalya = G.madalyaVer = ad => { if (G.serbest || !G.aktif || G.mad[ad] || !G.B.madalya[ad]) return; G.mad[ad] = 1; const m = G.B.madalya[ad]; if (KK.Hud.madalya) KK.Hud.madalya(ad, m[0]); S.ses('yildiz', O.p.x, O.p.y, O.p.z, 1); KK.yay('madalya', { ad, yazi: m[0], alt: m[1] }); };
  // taş kemerden geçiş: kapının düzlemini genişliği ve boyu içinde kesmek
  let kemerY = 0; const kemerAdim = () => { const k = G.Y.kemer; if (!k || G.mad.kemer) return; const s = Math.sin(k.yon), c = Math.cos(k.yon), dx = O.p.x - k.x, dz = O.p.z - k.z, il = dx * s - dz * c, ya = dx * c + dz * s, y = O.p.y - (k.y || 0); if (Math.abs(il) < 30 && kemerY && Math.sign(il) !== kemerY && Math.abs(ya) < (k.en || 48) * .5 && y < (k.boy || 34) + 2 && y > -1) { if (!G.serbest) madalya('kemer'); else if (KK.Hud.altyazi && !G.kemerS) { G.kemerS = true; KK.Hud.altyazi('Kemerden geçtin!', 2); } } kemerY = Math.abs(il) < 30 ? Math.sign(il) || kemerY : 0; };
  // işaret ateşi: kulelerden biri yara alınca ya da yaklaşınca öteki kule ateşi yakar, kale borularla karşılık verir
  const isaretAdim = dt => { const q = as.isaret; if (!q || isaretT < 0) return; let a = null, v = false; for (const h of D.yapilar) if (h.grup === q.grup) { if (h.can < h.azami * .97) v = true; else if (h.sag) a = h; } if (!v) { const e = D.yakin(q.grup, O.p.x, O.p.y, O.p.z); isaretT = e && uz3(e.p.x - O.p.x, 0, e.p.z - O.p.z) < 150 ? isaretT + dt : 0; if (isaretT < 6) return; } isaretT = -1; const h = a || D.yakin(q.grup, O.p.x, O.p.y, O.p.z); if (h) { const y = h.y + h.boy; h.atesler = [KK.Efekt.alev(h.x, y + 1, h.z, 2.4, 1)]; HA.x = h.x; HA.y = y; HA.z = h.z; KK.yay('isaretAtesi', HA); } const k = G.Y[q.yer]; S.ses('boru', k.x, k.y + 20, k.z, 1.4); if (q.film) filmOynat(q.film, () => { if (KK.Hud.altyazi) KK.Hud.altyazi(q.yazi, 3.5); }); }, HA = { x: 0, y: 0, z: 0 };
  // kafes dumanın içinde asılı kalır, kapağı açık; yumurta içinde
  const yumurtaKoy = () => { if (G.yumurta) return; const b = P.b, y = b ? { x: b.x, y: b.y, z: b.z, yon: b.yon } : G.Y.kale, q = KK.Arac.koy('kafes', y.x, y.y, y.z, y.yon, { renk: -1 }); G.kafes = q >= 0 ? q : -1; if (G.kafes >= 0) KK.Arac.ayar(G.kafes, { ac: 1 }); G.yumurta = S.esyaKoy('yumurta', y.x, y.y + .5, y.z, { renk: 0, yon: y.yon }); };
  KK.on('patronOldu', () => { if (G.aktif) yumurtaKoy(); });
  KK.on('oldu', () => { if (!G.aktif) return; G.dusme++; G.dusmeAsama++; });
  // ölünce: son kontrol noktası. Aynı aşamada çok düşene düşman yumuşar (sessizce)
  G.don = () => { const n = G.dusmeAsama, d = G.serbest ? KK.Ucus.guvenli ? KK.Ucus.guvenli() : G.dogum : as && !as.kontrol ? dogumYeri(as, G.no) : G.dogum || G.Y.basla; S.kolay = n > 3 ? .5 : n > 1 ? .72 : 1; D.yavas = n > 3 ? 1.6 : n > 1 ? 1.25 : 1; D.jetonlar.bal[0] = D.jetonlar.bal[1] = D.jetonlar.man[0] = D.jetonlar.man[1] = D.t + 2.5; if (O.tut === 'yumurta') { /* yumurta pençede kalır */ } S.dogur(d.x, Math.max(d.y, 20), d.z, d.yon); };

  /* ==================== bitiş ==================== */
  const bitir = () => { const f = G.B.asamalar[G.B.asamalar.length - 1]; as = null; if (f.sonFilm) filmOynat(f.sonFilm, sonuc); else sonuc(); };
  const sonuc = () => { const b = G.B; if (G.sure < b.hizli) madalya('hizli'); if (!G.dusme) madalya('dusmeden'); if (D.toplam('devriye') + D.toplam('liman') > 0 && D.sag('devriye') + D.sag('liman') === 0) madalya('filo'); if (D.say.sivil + D.say.ev === 0 || kulMu()) madalya('koy'); let n = 0; for (const a in G.mad) n++; const s = { bolum: G.id, sure: Math.round(G.sure), yildiz: n >= 4 ? 3 : n >= 2 ? 2 : 1, madalya: Object.assign({}, G.mad), kor: Math.round(S.kor), dusme: G.dusme }; G.sonuc = s; G.aktif = false; S.acik = false; S.birak(); D.baris = true; temizDurum(); muzik('zafer', 1); KK.yay('bitti', s); KK.yay('gorevBitti', s); };
  // taş üstünde taş kalmadı mı: köy ve kampın bütün yapıları
  const kulMu = () => { let n = 0, k = 0; for (const h of D.yapilar) if (h.say === 'ev' || h.tur === 'cadir') { n++; if (!h.sag) k++; } return n > 0 && k === n; };

  /* ==================== serbest uçuş ==================== */
  G.yenile = () => { if (!G.hazir) return; const p = { x: O.p.x, y: O.p.y, z: O.p.z, yon: O.yon, hiz: O.hiz }, a = !D.baris; kurDunya(); S.basla({ kukre: O.kukreVar }); D.baris = !a; S.yerlestir(p.x, p.y + 6, p.z, p.yon, p.hiz); };
  G.dusmanlar = ac => { D.baris = !ac; };

  /* ==================== adım ==================== */
  const isaretYaz = () => { if (as && !film && hedefBul(as)) { DU.hedef = HE; DU.uzaklik = uz3(HE.x - O.p.x, HE.y - O.p.y, HE.z - O.p.z); IS.ad = DU.etiket; G.isaret = IS; } else { DU.hedef = null; DU.uzaklik = 0; G.isaret = null; } const d = P.durum; if (d) { PA.ad = PB.ad = d.ad; PA.can = d.can; PA.azami = d.azami; PB.can = d.can / d.azami; G.patron = PA; DU.patron = PB; } else { G.patron = null; DU.patron = null; } };
  // suyu sıyırırken yanı başında balıklar sıçrar
  const balik = w => { if (O.siyir < .5) return; balikT -= w; if (balikT > 0) return; balikT = .35 + S.rast() * .5; const s = Math.sin(O.yon), c = Math.cos(O.yon), u = 18 + S.rast() * 22, v = (S.rast() < .5 ? -1 : 1) * (5 + S.rast() * 9), x = O.p.x + s * u + c * v, z = O.p.z - c * u + s * v; if (KK.Arazi.yuk(x, z) < -1) KK.Efekt.sicrat(x, z, .7, s * 3, -c * 3); };
  G.adim = (dt, w) => {
    if (!G.hazir) return; if (w === undefined) w = dt; const z = KK.U ? KK.U.uZaman.value.y : NaN; if (z === damga) return; damga = z; // aynı adımda ikinci çağrı
    S.adim(dt, w); D.adim(dt, w); P.adim(dt, w); balik(w); if (!G.aktif) return; if (film) { filmAdim(dt); isaretYaz(); return; } if (!O.olu) { G.sure += w; DU.sure = G.sure; kemerAdim(); }
    if (as && !O.olu) { if (bittiMi(as, w)) asamaGec(G.no + 1); else if (as.isaret) isaretAdim(w); } isaretYaz();
  };
  G.temizle = () => { G.aktif = G.hazir = G.temiz = false; as = null; film = null; DU.film = null; bosalt(); temizDurum(); if (G.kirli) { KK.Yapi.temizle(); KK.Arac.temizle(); KK.Kal.temizle(); KK.Yangin.temizle(); KK.Efekt.temizle(); } G.kirli = false; for (const a of ['Arazi', 'Su', 'Bitki']) if (KK[a].birak) KK[a].birak(); };
})(window.KK);
