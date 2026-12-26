/* Görev yürütücüsü: haritayı kurar, aşamaları yürütür, kontrol noktası, madalya, sonuç, serbest uçuş. Savaş, düşman ve patronun adımını da buradan çağırır.
   await KK.Gorev.yukle(id, ilerle(0-1))   dünyayı yükler ve yerleştirir (başlık ekranında da yaşar: kayıklar gezer, kimse atmaz)
   KK.Gorev.basla(id, { serbest, devam: kontrol noktası verisi | null, filmsiz })   görevi ya da serbest uçuşu başlatır
   KK.Gorev.adim(dt, w)   aynı adımda ikinci çağrı yok sayılır (basla kendi sistemini de ekler)      KK.Gorev.birak()   görev durur, harita kalır (başlığa dönüş)      KK.Gorev.temizle()   her şeyi geri bırakır
   KK.Gorev.don() ölünce son kontrol noktasına   .yenile() serbest uçuşta her şeyi yeniden kurar   .dusmanlar(açık) serbest uçuşta düşman ateşi
   HUD OKUR
     .durum { asama (ad), no, yazi, etiket, hedef {x,y,z} | null, uzaklik, patron { ad, can 0-1 } | null, kalan, toplam, ilerleme 0-1, sure, serbest, film }
     .isaret null | { p:{x,y,z}, ad, m, sayi } (m: uzaklık yerine yazılacak sayı, sayi: dünyada işaret çizme)      .patron null | { ad, can, azami }
   OLAYLAR  'asama' {no, ad, yazi, etiket}  'kontrol' {bolum, veri}  'madalya' {ad, yazi, alt}  'isaretAtesi' {x,y,z}  'filmBasla' / 'filmBitti' {ad}
            'gorevKazanildi' son filmden önce (o an kaydedilir), 'bitti' ve 'gorevBitti' filmden sonra; üçünde de aynı nesne { bolum, sure (sn), yildiz 1-3, madalya: { ad: 1 }, kor, dusme } */
(function (KK) {
  'use strict';
  const M = KK.M, S = KK.Savas, D = KK.Dusman, P = KK.Patron, O = KK.Oyuncu, uz3 = (x, y, z) => Math.sqrt(x * x + y * y + z * z);
  const DU = { asama: null, no: -1, yazi: '', etiket: '', hedef: null, uzaklik: 0, patron: null, kalan: 0, toplam: 0, ilerleme: 0, sure: 0, serbest: false, film: null };
  const G = KK.Gorev = { durum: DU, isaret: null, patron: null, hazir: false, aktif: false, serbest: false, id: null, B: null, Y: null, K: null, liste: null, no: -1, sure: 0, mad: {}, dusmeAsama: 0, dogum: null, yumurta: null, kafes: -1, kirli: false };
  const HE = { x: 0, y: 0, z: 0 }, IS = { p: HE, ad: '', m: undefined, sayi: false }, PA = { ad: '', can: 0, azami: 1 }, PB = { ad: '', can: 0 }, AS = { no: 0, ad: '', yazi: '', etiket: '' }; let as = null, sayac = 0, asT = 0, anB = 0, anI = false, isaretG = 0, bitB = 0, bosT = 0, bosS = false, film = null, filmT = 0, sistemVar = false, damga = -1, kalanT = 0, balikT = 0, isaretT = 0;

  /* ==================== yükleme ve yerleşim ==================== */
  const dene = async (f, ad) => { try { return await f(); } catch (e) { KK.HATA('görev yüklemesi: ' + ad, e); return null; } };
  // yayında yerleşim dosyaları da ötekiler gibi şarttır: inmezse yükleme ekranı söyler. Geliştirirken eksik dosyanın yerine bölümün yedeği geçer
  const jsonAl = async ad => { try { return await KK.Y.json(ad); } catch (e) { if (KK.Y0) throw e; return null; } };
  G.yukle = async (id, ilerle) => {
    const b = KK.Bolumler[id]; if (!b || !b.hazir) throw new Error('bölüm hazır değil: ' + id); if (G.hazir) G.temizle(); const t = b.tur || {}, H = await jsonAl('harita_' + id + '.json'); G.id = id; G.B = b; G.K = await jsonAl('kale_' + id + '.json');
    // [iş, ağırlık, ad]: ilerleme çubuğu ağırlıkla dolar
    const I = [[() => KK.Arazi.yukle(id), 24, 'arazi'], [() => b.gok && KK.Gok && KK.Gok.yukle(b.gok[0], b.gok[1]), 8, 'gök'], [() => KK.Su.yukle(b.su || {}), 6, 'su'], [() => KK.Bitki.yukle(id), 14, 'bitki'], [() => KK.Yapi.yukle(t.yapi || [], G.K), 18, 'yapı'], [() => KK.Sis && (b.sisDenizi ? KK.Sis.yukle && KK.Sis.yukle(b.sisDenizi) : KK.Sis.birak && KK.Sis.birak()), 4, 'sis'], [() => KK.Arac.yukle(t.arac), 8, 'araç'], [() => KK.Kal.yukle(t.kal), 8, 'kalabalık'], [() => KK.Efekt.yukle(), 6, 'efekt'], [() => b.kanatli && KK.Kanatli && KK.Kanatli.yukle(), 5, 'kanatlı'], [() => { const p = b.patron && KK.Patron.TUR[b.patron]; return p && p.yukle && p.yukle(); }, 6, 'patron'], [() => KK.Yangin.kur(), 2, 'yangın'], [() => KK.SavasCiz.kur(), 1, 'çizgiler']];
    let top = 0, k = 0; for (const i of I) top += i[1]; for (const i of I) { await dene(i[0], i[2]); k += i[1]; if (ilerle) ilerle(k / top * .97); }
    G.Y = yerler(H, b); if (b.yuva && G.Y.yuva) Object.assign(b.yuva, G.Y.yuva); G.hazir = true; kurDunya(); G.temiz = true; sistem(); if (ilerle) ilerle(1);
  };
  // harita dosyasındaki yerler; dosya yoksa bölümün kendi yedeği. y yoksa araziden
  const yerler = (H, b) => { const Y = {}, q = H && H.yer || {}; for (const a in b.yerler || {}) Y[a] = Object.assign({}, b.yerler[a]); for (const a in q) Y[a] = Object.assign(Y[a] || {}, q[a]); if (!Y.yuva) Y.yuva = Object.assign({}, b.yuva); if (!Y.basla) Y.basla = Object.assign({}, b.basla); for (const a in Y) if (Y[a].y === undefined) Y[a].y = Math.max(0, KK.Arazi.yuk(Y[a].x, Y[a].z)); return Y; };
  const kurDunya = () => {
    bosalt(); if (G.kirli) { KK.Yapi.temizle(); KK.Arac.temizle(); KK.Kal.temizle(); KK.Yangin.temizle(); KK.Efekt.temizle(); if (KK.Bitki.yenile) KK.Bitki.yenile(); } G.kirli = true; const L = G.liste = G.B.yerlesim(G.Y, G.K), kim = D.kur(L);
    if (L.patron) { P.kur(Object.assign({}, L.patron, { ust: kim[L.patron.ust] || null })); if (L.patron.destek) D.uyut(L.patron.destek); } // destek makineleri ikinci evreye kadar susar
    if (L.kafes) { const k = L.kafes, q = KK.Arac.koy('kafes', k.x, k.y, k.z, k.yon, { renk: 0 }); G.kafes = q >= 0 ? q : -1; } atesleriKur(L, kim); // yumurta baştan beri kafesinde, iç kalenin damında
    if (KK.C) KK.C.golgeKirli = true; D.baris = true;
  };
  const bosalt = () => { sesKes(.3); yoldasSil(); for (const m of YA.L) if (m.id >= 0) KK.Efekt.alevSil(m.id); YA.L.length = 0; YA.yak = false; P.temizle(); if (G.kafes >= 0) KK.Arac.sil(G.kafes); G.kafes = -1; G.yumurta = null; S.temizle(); D.temizle(); };
  const sistem = () => { if (sistemVar || !KK.Ana) return; sistemVar = true; KK.Ana.sistem({ ad: 'gorev', sira: 30, adim: G.adim, ciz: () => KK.SavasCiz.ciz() }); };

  /* ==================== başlatma ==================== */
  G.basla = (id, o) => {
    o = o || {}; if (!G.hazir || G.id !== id) throw new Error('önce KK.Gorev.yukle(' + id + ')'); if (!G.temiz) kurDunya(); G.temiz = false; sistem(); const b = G.B, v = o.devam || null; G.aktif = true; G.serbest = DU.serbest = !!o.serbest; G.filmsiz = !!o.filmsiz; G.sonuc = null; G.kul = !!(v && v.kul); G.sure = v && v.sn || 0; G.mad = {}; G.dusme = v && v.dusme || 0; G.no = -1; G.dusmeAsama = 0; as = null; film = null; DU.film = null; isaretT = isaretG = bitB = 0; bosT = 6; bosS = false;
    S.basla({ kukre: b.kukre || KK.yavru && KK.yavru('gol') || o.kukre }); D.baris = false; if (KK.Kamera.takip) KK.Kamera.takip(0);
    if (G.serbest) { const y = b.serbest || ilkYer(); G.dogum = y; S.yerlestir(y.x, y.y, y.z, y.yon, y.hiz || 30); temizDurum(); KK.Muzik.durum('sakin', 2); D.baris = true; G.uyku = true; /* serbest uçuşta ilk ateşi oyuncu açar: yalnız uçmak isteyene kimse atmaz */ return; } G.uyku = false;
    let i = 0; if (v && v.a > 0 && v.a < b.asamalar.length) { // yarım kalan görev: geçilmiş aşamaların yıktıkları yıkık başlar
      i = v.a | 0; S.kor = v.kor || 0; if (KK.Oyun) KK.Oyun.kor = Math.round(S.kor); for (const a of v.mad || []) G.mad[a] = 1; S.sayma = false; try { for (let j = 0; j < i; j++) atla(b.asamalar[j]); for (const g of v.yok || []) D.grupOldur(g); } finally { S.sayma = true; } S.sustur(); if (b.surdur) b.surdur(v); }
    if (v) { D.say.ev = Math.max(0, v.ev | 0); D.say.sivil = Math.max(0, v.sivil | 0); } // köye yapılanlar kontrol noktasından sonra da sayılır (Merhamet madalyası)
    const d = dogumYeri(b.asamalar[i], i); G.dogum = d; S.yerlestir(d.x, d.y, d.z, d.yon, d.hiz || 30); asamaGec(i, !!v);
  };
  // görevin ilk doğuş yeri: açılış filminin ejderhayı bıraktığı nokta (bölümün 'ilk'i), yoksa haritanın başlangıcı
  const ilkYer = () => G.B.ilk || G.Y.basla;
  const temizDurum = () => { DU.asama = null; DU.no = -1; DU.yazi = DU.etiket = ''; DU.hedef = null; DU.patron = null; DU.kalan = DU.toplam = 0; DU.ilerleme = 0; G.isaret = G.patron = null; };
  // geçilmiş aşama: grubu sessizce yıkılmış sayılır (yarım kalan göreve dönüş)
  const atla = a => { const q = a.bitis || {}; if (a.isaret) alarm(); if (q.yok) D.grupOldur(q.yok); if (a.atla) a.atla(G); if (q.patron) { const b = P.b; if (b && b.T.atla) b.T.atla(b); else if (b) { b.durum = 7; S.hedefSil(b); if (b.id >= 0) KK.Arac.kir(b.id, b.x, b.y, b.z, 1); P.damYik(b); } yumurtaKoy(); } if (q.tut === 'yumurta') { yumurtaKoy(); S.ver(G.yumurta); } };
  // uçulacak yol: kanat açıklığı kadar geniş koridor (arkada kamera payı) dağa, kemere, yapıya değiyor mu; 0 bomboş
  const YN = { x: 0, y: 0, z: 0 }, YI = { x: 0, y: 0, z: 0 }, koridor = (x, y, z, h) => { const dx = h.x - x, dy = h.y + 12 - y, dz = h.z - z, L = uz3(dx, dy, dz) || 1, son = Math.min(180, L - 34); let n = 0, k = 0; for (let u = -28; u <= son; u += 16) { k++; YN.x = x + dx / L * u; YN.y = y + dy / L * Math.max(u, 0); YN.z = z + dz / L * u; YI.x = YI.y = YI.z = 0; if (KK.Arazi.carp && KK.Arazi.carp(YN, 14, YI) || KK.Yapi.carp && KK.Yapi.carp(YN, 14, YI)) n += u < 70 ? 2 : 1; } return n / (k || 1); };
  // doğuş yeri: aşamanın hedefine bakan, açık, yüksek ve hiçbir balistanın dibinde olmayan bir yer. İlk aşamada bölümün başlangıcı
  const dogumYeri = (a, i) => {
    if (!i || !a) return ilkYer(); const h = hedefBul(a) ? HE : null; if (typeof a.dogum === 'function') { const y = a.dogum(G, h); if (y) return y; } const sb = a.dogum && G.Y[a.dogum.yer || a.dogum]; if (sb) return { x: sb.x, y: Math.max(sb.y, 0) + (a.dogum.y || 0), z: sb.z, yon: h ? Math.atan2(h.x - sb.x, -(h.z - sb.z)) : sb.yon || 0 }; const o = G.dogum || ilkYer(); if (!h) return o; const e = G.Y.basla; let en = null, ep = -1e9;
    for (let k = 0; k < 16; k++) { const c = k / 16 * 6.2832; for (const r of [190, 250, 320]) { const x = h.x + Math.sin(c) * r, z = h.z + Math.cos(c) * r, ye = KK.Arazi.yuk(x, z); if (Math.sqrt(x * x + z * z) > 1780) continue; const y = Math.max(ye, 0) + 34, acik = S.gorur(x, y, z, h.x, h.y + 12, h.z, -1); let p = (acik ? 60 : 0) - Math.max(0, ye) * .5 - uz3(x - e.x, 0, z - e.z) * .02 - (ye > h.y + 60 ? 80 : 0); p -= 90 * koridor(x, Math.max(y, h.y + 10), z, h); for (const k of D.makineler) { const q = k.sag && !k.uyku ? uz3(k.x - x, 0, k.z - z) : 999; if (q < 230) p -= (230 - q) * (k.tas ? .3 : .6); } if (a.on && G.Y[a.on]) p += 70 * Math.cos(Math.atan2(x - h.x, -(z - h.z)) - G.Y[a.on].yon); // kapı gibi yüzü olan hedefin önünden başla
        if (p > ep) { ep = p; en = en || { x: 0, y: 0, z: 0, yon: 0 }; en.x = x; en.y = Math.max(y, h.y + 10); en.z = z; en.yon = Math.atan2(h.x - x, -(h.z - z)); } } }
    return en || o;
  };

  /* ==================== aşamalar ==================== */
  const barisMi = () => !!(as && (as.baris || as.sakin)); // sakin: ilk ateşi oyuncu açar, askerler yerinde durur
  const muzik = (ad, sn) => { if (KK.Muzik && KK.Muzik.durum) KK.Muzik.durum(ad, sn); };
  const asamaGec = (i, devam) => {
    const L = G.B.asamalar, on = as; if (on && on.cikis) on.cikis(G); if (on && on.isaret && isaretT >= 0) { isaretT = -1; alarm(); } /* haber filminden önce iki kule de düştüyse kalenin ateşleri yine yanar */ if (on && on.ipucu) { ipucuAdim(); if (!on._ip && KK.Hud.ipucuSil) KK.Hud.ipucuSil(); } /* biten aşamanın ipucu ekranda kalmaz */ while (!devam && i < L.length - 1 && L[i].bitis.yok && D.toplam(L[i].bitis.yok) && !D.sag(L[i].bitis.yok)) i++; // işi önceden bitmiş aşama (yan patlamayla düşen kapı) hiç gösterilmez
    if (i >= L.length) { bitir(); return; } G.no = i; as = L[i]; sayac = 0; asT = bitB = 0; anB = 0; anI = false; S.sabirK = 1; kalanT = 0; G.dusmeAsama = 0; S.kolay = 1; D.yavas = 1; DU.asama = as.ad; DU.no = i; DU.yazi = as.yazi; DU.etiket = as.etiket; DU.ilerleme = 0; const q = as.bitis || {}; S.onemGrup = q.yok || (q.patron ? 'patron' : as.hedef && as.hedef.grup) || null; DU.toplam = q.yok ? D.sag(q.yok) : 0; DU.kalan = DU.toplam;
    D.baris = barisMi(); if (as.baris) { S.sustur(); D.bozgun(); } if (as.kontrol) kontrol(i, devam); if (q.patron) P.basla(); if (as.giris) as.giris(G); sesAc(as.sesler); as._ip = false; topB = S.say.top; AS.no = i; AS.ad = as.ad; AS.yazi = as.yazi; AS.etiket = as.etiket; KK.yay('asama', AS); if (as.muzik) muzik(as.muzik, 2.5);
    const goster = () => { if (as.baslik && KK.Hud.baslik) KK.Hud.baslik(as.baslik[0], as.baslik[1], 3.2); if (KK.Hud.amac) KK.Hud.amac(as.yazi, as.etiket); if (as.ipucu && KK.Hud.ipucu) KK.Hud.ipucu(as.ipucu[0], as.ipucu[1], as.ipucu[2]); }; if (as.film && !devam) filmOynat(as.film, goster); else goster();
  };
  // aşamanın sürekli sesleri: kalenin çanı, yumurtanın kalbi. yer 'ejder' ya da 'yumurta' ise onunla gider
  const SL = [], SP = { x: 0, y: 0, z: 0, guc: 1, perde: 1 }; const sesKes = sn => { while (SL.length) KK.Ses.donguSil(SL.pop().id, sn); };
  const sesAc = L => { sesKes(1.6); for (const q of L || []) { const o = { yer: q.yer, guc: q.guc || 1, id: -1 }; sesYer(o); o.id = S.dongu(q.ad, SP.x, SP.y, SP.z, o.guc); if (o.id !== -1) SL.push(o); } };
  const sesYer = o => { const e = o.yer === 'yumurta' && G.yumurta && G.yumurta.yer ? G.yumurta : null, y = e || G.Y[o.yer]; if (y) { SP.x = y.x; SP.y = y.y + (e ? 0 : 20); SP.z = y.z; } else { SP.x = O.p.x; SP.y = O.p.y; SP.z = O.p.z; } SP.guc = o.guc; };
  const sesAdim = () => { for (let i = 0; i < SL.length; i++) { const o = SL[i]; if (G.Y[o.yer]) continue; sesYer(o); KK.Ses.donguAyar(o.id, SP); } };
  // yolun küçük anları (aşama.anlar): hedefe 'uz' metre kala ya da aşamanın 'sn'inci saniyesinde bir kez; yazi altyazı, ses, kus: [tür, adet, kaç metre önünde (210)] önünden kalkan sürü
  const anAdim = w => {
    const L = as.anlar; if (!anI && DU.uzaklik > 1) { anI = true; for (let i = 0; i < L.length; i++) if (L[i].uz && DU.uzaklik < L[i].uz - 30) anB |= 1 << i; } /* yoldan sürdürende geçilmiş yerlerin sözü söylenmez */ for (let i = 0; i < L.length; i++) { const q = L[i]; if (anB >> i & 1 || !(q.uz ? DU.uzaklik > 1 && DU.uzaklik < q.uz && asT > 2 : asT >= q.sn) || q.kosul && !q.kosul(G)) continue; anB |= 1 << i; if (q.yazi && KK.Hud.altyazi) KK.Hud.altyazi(q.yazi, q.kal || 3.4); if (q.ses) S.ses(q.ses, O.p.x, O.p.y - 3, O.p.z, q.guc || 1);
      if (q.kus && KK.Kal.suru) { const s = Math.sin(O.yon), c = Math.cos(O.yon), u = q.kus[2] || 210, x = O.p.x + s * u, z = O.p.z - c * u; KK.Kal.suru(q.kus[0], x, Math.max(O.p.y - 6, KK.Arazi.yuk(x, z) + 14, 14), z, 26, q.kus[1]); } if (q.f) q.f(G); return; } };
  // yoldaş martılar: eve dönüşte aşağıdan kalkar, bir süre ejderhanın iki yanında kanat kanada uçar, HIZ'a yetişemez ya da süre dolunca açılıp giderler
  const YO = { L: [], t: 0, sure: 0 }, YK = { x: 0, y: 0, z: 0, q: [0, 0, 0, 1] }, yoldasSil = () => { for (const b of YO.L) KK.Kal.sil(b.id); YO.L.length = 0; };
  G.yoldas = (n, sn) => { yoldasSil(); YO.t = 0; YO.sure = sn; const c = Math.cos(O.yon), s = Math.sin(O.yon), R = S.rast; for (let i = 0; i < n; i++) { const yan = i % 2 ? 1 : -1, k = (i >> 1) + 1, a = yan * (17 + k * 4), u = 62 + k * 5, x = O.p.x + c * a + s * u, z = O.p.z + s * a - c * u, y = Math.max(O.p.y - 17 + R() * 5, KK.Arazi.yuk(x, z) + 5, 4), id = KK.Kal.koy('marti', x, y, z, O.yon, { klip: 'uc', olcek: 1.75 + R() * .45 }); if (!(id >= 0)) break; YO.L.push({ id, sx: yan * (6.5 + k * 2.1 + R() * 1.6), sy: 3.4 + (k % 2) * 1.5 + R() * 1.4, sz: 13 - k * 3.6 + R() * 2.4, f: R() * 6.28, x, y, z, vx: O.v.x * .6, vy: 3, vz: O.v.z * .6, yon: O.yon, b: 0 }); } S.ses('marti', O.p.x + s * 40, O.p.y - 6, O.p.z - c * 40, 1); };
  const yoldasAdim = w => {
    const t = YO.t += w, c = Math.cos(O.yon), s = Math.sin(O.yon), g = Math.max(0, t - YO.sure), L = YO.L; for (let i = L.length - 1; i >= 0; i--) { const b = L[i], sx = b.sx * (1 + g * .9) + Math.sin(t * .7 + b.f) * 1.3, sz = b.sz + Math.sin(t * .43 + b.f * 2) * 1.6 - g * 9, sy = b.sy + Math.sin(t * 1.1 + b.f) * .8 + g * g * 1.3; let ax = O.v.x + (O.p.x + c * sx + s * sz - b.x) * 1.1, ay = O.v.y + (O.p.y + sy - b.y) * 1.1, az = O.v.z + (O.p.z + s * sx - c * sz - b.z) * 1.1; const h = uz3(ax, ay, az), k = h > 47 ? 47 / h : 1, q = 1 - Math.exp(-2.4 * w); b.vx += (ax * k - b.vx) * q; b.vy += (ay * k - b.vy) * q; b.vz += (az * k - b.vz) * q; b.x += b.vx * w; b.y += b.vy * w; b.z += b.vz * w;
      if (uz3(b.x - O.p.x, b.y - O.p.y, b.z - O.p.z) > 120 || g > 7) { KK.Kal.sil(b.id); L[i] = L[L.length - 1]; L.pop(); continue; } const y0 = b.yon; b.yon = M.dampAng(b.yon, Math.atan2(b.vx, -b.vz), 5, w); b.b = M.damp(b.b, M.clamp(M.angDiff(y0, b.yon) / w * 1.3, -.9, .9), 4, w);
      const yy = -b.yon * .5, px = Math.atan2(b.vy, uz3(b.vx, 0, b.vz)) * .3, zz = -b.b * .5, cy = Math.cos(yy), sy2 = Math.sin(yy), cx = Math.cos(px), sx2 = Math.sin(px), cz = Math.cos(zz), sz2 = Math.sin(zz); YK.q[0] = cy * sx2 * cz + sy2 * cx * sz2; YK.q[1] = sy2 * cx * cz - cy * sx2 * sz2; YK.q[2] = cy * cx * sz2 - sy2 * sx2 * cz; YK.q[3] = cy * cx * cz + sy2 * sx2 * sz2; YK.x = b.x; YK.y = b.y; YK.z = b.z; KK.Kal.ayar(b.id, YK); } };
  // yumurtanın sıcaklığı: pençedeyken kalp gibi atan ışık, yuvaya yaklaştıkça güçlenir
  const YUI = [3.4, .95, .17], yumurtaIsik = () => { const e = G.yumurta; if (O.tut !== 'yumurta' || !e || !KK.Isik) return; const t = D.t * 2.1, n = Math.pow(.5 + .5 * Math.sin(t), 5) + .55 * Math.pow(.5 + .5 * Math.sin(t - 1.1), 7), y = as && as.ad === 'yuva' ? M.clamp(1 - DU.uzaklik / 2100, 0, 1) : 0; KK.Isik.ekle(e.x, e.y + .6, e.z, 15, G.B.yumurtaIsik || YUI, (.35 + .65 * n) * (.5 + 1.1 * y)); };
  // ipucu işi yapılınca silinir
  const YAPILDI = { cubuk: () => sayac > .4, alev: () => S.nefes.acik, top: () => S.say.top > topB, hiz: () => !!O.takla, pence: () => !!O.tut }; let topB = 0; const ipucuAdim = () => { const q = as.ipucu; if (!q || as._ip || !YAPILDI[q[0]] || !YAPILDI[q[0]]()) return; as._ip = true; if (KK.Hud.ipucuBitti) KK.Hud.ipucuBitti(q[0]); };
  const kontrol = (i, sessiz) => { G.dogum = i && !sessiz ? dogumYeri(as, i) : G.dogum || ilkYer(); if (sessiz || !i) return; const mad = []; for (const a in G.mad) mad.push(a); if (KK.Hud.kontrol) KK.Hud.kontrol(); KK.yay('kontrol', { bolum: G.id, veri: { a: i, sn: Math.round(G.sure), dusme: G.dusme, kor: Math.round(S.kor), mad, yok: D.sag('liman') ? [] : ['liman'], ev: D.say.ev, sivil: D.say.sivil, kul: G.kul || kulMu() ? 1 : 0 } }); };
  G.asamaya = i => asamaGec(i, true); // deneme: doğrudan aşamaya geç

  // hedefin yeri HE'ye yazılır; yoksa false
  const hedefBul = a => {
    const h = a.hedef; if (!h) return false; DU.etiket = a.etiket;
    if (h.yer) { const y = G.Y[h.yer]; if (h.grup) { const e = D.yakin(h.grup, O.p.x, O.p.y, O.p.z); if (e && uz3(y.x - O.p.x, 0, y.z - O.p.z) < h.yakin) { HE.x = e.p.x; HE.y = e.p.y; HE.z = e.p.z; if (h.etiket) DU.etiket = h.etiket; return true; } } HE.x = y.x; HE.y = y.y + (h.ust === undefined ? 14 : h.ust); HE.z = y.z; return true; }
    if (h.grup) { const e = D.yakin(h.grup, O.p.x, O.p.y, O.p.z); if (!e) return false; HE.x = e.p.x; HE.y = e.p.y; HE.z = e.p.z; return true; }
    if (h.patron) { const b = P.b; if (!b) return false; const o = b.odak; HE.x = o ? o.x : b.x; HE.y = o ? o.y : b.y + 3; HE.z = o ? o.z : b.z; return true; }
    if (h.yumurta) { const e = G.yumurta; if (!e || !e.yer) return false; HE.x = e.x; HE.y = e.y + 1; HE.z = e.z; return true; }
    if (h.ileri) { const s = Math.sin(O.yon), c = Math.cos(O.yon); let u = h.ileri, x, z; do { x = O.p.x + s * u; z = O.p.z - c * u; u *= .7; } while (u > 40 && KK.Arazi.yuk(x, z) > -1); HE.x = x; HE.y = 1; HE.z = z; return true; }
    return false;
  };
  const bittiMi = (a, dt) => {
    const q = a.bitis; if (typeof q === 'function') return q(G); if (q.yok) { kalanT -= dt; if (kalanT <= 0) { kalanT = .2; DU.kalan = D.sag(q.yok); } DU.ilerleme = DU.toplam ? 1 - DU.kalan / DU.toplam : 1; return DU.kalan === 0; }
    if (q.siyir) { if (O.siyir > .4 || O.altSu && O.yer < (asT > 45 ? 40 : asT > 22 ? 13 : 0)) sayac += dt; /* zorlanana giderek hoşgörülü: suyun yakınında uçmak da yeter */ DU.ilerleme = Math.min(1, sayac / q.siyir); return sayac >= q.siyir; } if (q.patron) return P.oldu(); if (q.tut) return O.tut === q.tut; if (q.sure) { sayac += dt; return sayac >= q.sure; }
    if (q.varis) { const y = G.Y[q.varis[0]]; return uz3(y.x - O.p.x, y.y + 6 - O.p.y, y.z - O.p.z) < q.varis[1]; } return false;
  };

  /* ==================== film ==================== */
  // KK.Film.oynat(ad, bilgi) söz döndürür; .oynuyor alanı varsa ona bakılır (eşzamanlı hızlı denemede sözler işlemez). En çok 26 sn beklenir
  const filmOynat = (ad, sonra) => {
    if (G.filmsiz || !KK.Film || !KK.Film.oynat) { if (sonra) sonra(); return; } film = { ad, sonra, bitti: false }; filmT = 0; DU.film = ad; S.acik = false; S.sustur(); S.nefesKes(); D.baris = true; KK.yay('filmBasla', film); const f = film, tamam = () => { f.bitti = true; }; try { const s = KK.Film.oynat(G.id + '_' + ad, { G, yer: G.Y }); if (s && s.then) s.then(tamam, tamam); else tamam(); } catch (e) { KK.HATA('film ' + ad, e); tamam(); } if (KK.Film.oynuyor === undefined || KK.Film.oynuyor === false) f.bitti = true;
  };
  const filmAdim = dt => { filmT += dt; const f = film; if (!f.bitti && KK.Film.oynuyor !== false && filmT < 26) return; if (!f.bitti && KK.Film.oynuyor && KK.Film.dur) { /* film takıldı: oyuncu ejderhasız kalmasın */ try { KK.Film.dur(); } catch (e) { KK.HATA('film bırakma', e); } if (O.durum === 'film') { KK.Ucus.film(null); KK.Kamera.takip(0); } } film = null; DU.film = null; S.acik = !O.olu; D.baris = barisMi(); KK.yay('filmBitti', f); if (f.sonra) f.sonra(); };

  /* ==================== olaylar ==================== */
  const madalya = G.madalyaVer = ad => { if (G.serbest || !G.aktif || G.mad[ad] || !G.B.madalya[ad]) return; G.mad[ad] = 1; madalyaGoster(ad); };
  const madalyaGoster = ad => { const m = G.B.madalya[ad]; if (KK.Hud.madalya) KK.Hud.madalya(ad, m[0]); S.ses('yildiz', O.p.x, O.p.y, O.p.z, 1); KK.yay('madalya', { ad, yazi: m[0], alt: m[1] }); };
  // taş kemerden geçiş: kapının düzlemini genişliği ve boyu içinde kesmek
  let kemerY = 0; const kemerAdim = () => { const k = G.Y.kemer; if (!k || G.mad.kemer) return; const s = Math.sin(k.yon), c = Math.cos(k.yon), dx = O.p.x - k.x, dz = O.p.z - k.z, il = dx * s - dz * c, ya = dx * c + dz * s, y = O.p.y - (k.y || 0); if (Math.abs(il) < 30 && kemerY && Math.sign(il) !== kemerY && Math.abs(ya) < (k.en || 48) * .5 && y < (k.boy || 34) + 2 && y > -1) { if (!G.serbest) madalya('kemer'); else if (KK.Hud.altyazi && !G.kemerS) { G.kemerS = true; KK.Hud.altyazi('Kemerden geçtin!', 2); } } kemerY = Math.abs(il) < 30 ? Math.sign(il) || kemerY : 0; };
  // işaret ateşi: ilk kule yıkılınca (yıkılışı görüldükten sonra), uzun süre yaralı kalınca ya da yanında oyalanılınca öteki kule ateşi yakar, kale borularla karşılık verir
  const isaretAdim = dt => { const q = as.isaret; if (!q || isaretT < 0) return; let a = null, v = false, y = false; for (const h of D.yapilar) if (h.grup === q.grup) { if (!h.sag) y = true; else if (h.can < h.azami * .97) v = true; else a = h; } if (y || v) { isaretG += dt * (y ? 1 : .3); if (isaretG < 2.6 || S.nefes.acik) return; } else { isaretG = 0; const e = D.yakin(q.grup, O.p.x, O.p.y, O.p.z); isaretT = e && uz3(e.p.x - O.p.x, 0, e.p.z - O.p.z) < 150 ? isaretT + dt : 0; if (isaretT < 9) return; } isaretT = -1; const h = a || D.yakin(q.grup, O.p.x, O.p.y, O.p.z); if (h) { D.isaretYeri(h, HA); h.atesler = [KK.Efekt.alev(HA.x, HA.y, HA.z, 1.7, 1)]; KK.yay('isaretAtesi', HA); } const k = G.Y[q.yer]; alarm(); S.ses('boru', k.x, k.y + 20, k.z, 1.4); if (q.film) filmOynat(q.film, () => { if (KK.Hud.altyazi) KK.Hud.altyazi(q.yazi, 3.5); }); }, HA = { x: 0, y: 0, z: 0 };
  // mangallar: kamptakiler ve köydeki hep yanar; kaleninkiler haber gelince birer birer tutuşur. Alev havuzu 40 kişiliktir: yalnız kameraya yakın olanlar yer tutar
  const YA = { L: [], t: 0, bak: 0, yak: false }, atesleriKur = (L, kim) => { YA.L = (L.mangallar || []).map(m => ({ x: m.x, y: m.y, z: m.z, r: m.r || .6, acik: !m.alarm, id: -1, ust: m.ust && kim[m.ust] || null })); YA.yak = false; YA.bak = 0; }, alarm = () => { YA.yak = true; YA.t = .6; };
  const atesAdim = w => {
    const L = YA.L; if (YA.yak && (YA.t -= w) <= 0) { YA.t = .42; let i = 0; while (i < L.length && L[i].acik) i++; if (i < L.length) { L[i].acik = true; YA.bak = 0; } else YA.yak = false; }
    if ((YA.bak -= w) > 0) return; YA.bak = .25; const g = KK.U && KK.U.uGoz ? KK.U.uGoz.value : O.p; for (let i = 0; i < L.length; i++) { const m = L[i]; if (m.ust && !m.ust.sag) { /* üstünde durduğu kule yıkıldı */ if (m.id >= 0) KK.Efekt.alevSil(m.id); m.id = -1; m.acik = false; m.ust = null; continue; } const d = (m.x - g.x) * (m.x - g.x) + (m.z - g.z) * (m.z - g.z); if (m.id < 0) { if (m.acik && d < 230400) m.id = sayiAl(KK.Efekt.alev(m.x, m.y, m.z, m.r, 1)); } else if (d > 313600) { KK.Efekt.alevSil(m.id); m.id = -1; } }
  }, sayiAl = v => typeof v === 'number' ? v : -1;
  // patron ölünce kafesin kapağı açılır, içindeki yumurta pençeye hazırdır
  const YR = { x: 0, y: 0, z: 0, yon: 0, yx: 0, yy: 0, yz: 0, yyon: 0 }, KP = { ac: 0 }; const yumurtaKoy = () => {
    if (G.yumurta) return; if (G.B.yumurtaKoy) { G.yumurta = G.B.yumurtaKoy(G); return; } const b = P.b, y = G.liste && G.liste.kafes || (b ? { x: b.x, y: b.y, z: b.z, yon: b.yon } : G.Y.kale); if (G.kafes >= 0) KK.Arac.sil(G.kafes); const q = KK.Arac.koy('kafes', y.x, y.y, y.z, y.yon || 0, { renk: -1 }); G.kafes = q >= 0 ? q : -1; KP.ac = 0; let ey = y.y + .5; if (G.kafes >= 0 && KK.Arac.yer(G.kafes, 'yuk', 0, YR)) ey = YR.y; G.yumurta = S.esyaKoy('yumurta', y.x, ey, y.z, { renk: 0, yon: y.yon || 0 }); };
  const kafesAdim = w => { if (G.kafes < 0 || !G.yumurta || KP.ac >= 1) return; KP.ac = Math.min(1, KP.ac + w / 1.2); KK.Arac.ayar(G.kafes, KP); };
  KK.on('patronOldu', () => { if (G.aktif && !G.serbest) yumurtaKoy(); });
  KK.on('oldu', () => { if (!G.aktif) return; G.dusme++; G.dusmeAsama++; });
  // ölünce: son kontrol noktası. Aynı aşamada çok düşene düşman yumuşar (sessizce)
  G.don = () => { const n = G.dusmeAsama, d = G.serbest ? KK.Ucus.guvenli ? KK.Ucus.guvenli() : G.dogum : as && (!as.kontrol || as.gezer) ? dogumYeri(as, G.no) : G.dogum || ilkYer(); S.kolay = [1, .8, .65, .5][Math.min(n, 3)]; D.yavas = [1, 1.15, 1.35, 1.6][Math.min(n, 3)]; /* aynı yerde her düşüşten sonra düşman gizlice yumuşar */ D.jetonlar.bal[0] = D.jetonlar.bal[1] = D.jetonlar.man[0] = D.jetonlar.man[1] = D.t + 2.5; S.dogur(d.x, Math.max(d.y, 20), d.z, d.yon); };

  /* ==================== bitiş ==================== */
  // Sonuç son filmden ÖNCE hesaplanır ve haber verilir (js/91-oyun.js o an kaydeder): film sürerken bırakılan uçuş ya da ölen sayfa bitmiş görevi kaybettirmez. Madalyaların gösterilmesi ve 'gorevBitti' filmden sonra, aynı nesneyle
  const bitir = () => { const f = G.B.asamalar[G.B.asamalar.length - 1]; as = null; const s = G.sonuc = hesap(), son = () => sonuc(s); KK.yay('gorevKazanildi', s); if (f.sonFilm) filmOynat(f.sonFilm, son); else son(); };
  const hesap = () => { const b = G.B, sonda = [], al = ad => { if (G.mad[ad] || !b.madalya[ad]) return; G.mad[ad] = 1; sonda.push(ad); }; if (G.sure < b.hizli) al('hizli'); if (!G.dusme) al('dusmeden'); if (D.toplam('devriye') + D.toplam('liman') > 0 && D.sag('devriye') + D.sag('liman') === 0) al('filo'); if (D.say.sivil + D.say.ev === 0 || G.kul || kulMu()) al('koy'); let n = 0; for (const a in G.mad) n++; return { bolum: G.id, sure: Math.round(G.sure), yildiz: n >= 4 ? 3 : n >= 2 ? 2 : 1, madalya: Object.assign({}, G.mad), kor: Math.round(S.kor), dusme: G.dusme, sonda }; };
  const sonuc = s => { sesKes(2); for (const ad of s.sonda) madalyaGoster(ad); G.aktif = false; S.acik = false; S.birak(); D.baris = true; temizDurum(); muzik('zafer', 1); KK.yay('bitti', s); KK.yay('gorevBitti', s); };
  // taş üstünde taş kalmadı mı: köy ve kampın bütün yapıları
  const kulMu = () => { let n = 0, k = 0; for (const h of D.yapilar) if (h.say === 'ev' || h.tur === 'cadir') { n++; if (!h.sag) k++; } return n > 0 && k === n; };

  /* ==================== serbest uçuş ==================== */
  // yıkıntının üstündeyken yeniden kurulan yapının içinde kalınmasın: boş yer bulunana kadar yükselir
  const bosY = (x, y, z) => { for (let i = 0; i < 24; i++, y += 4) { YN.x = x; YN.y = y; YN.z = z; YI.x = YI.y = YI.z = 0; if (!(KK.Yapi.carp && KK.Yapi.carp(YN, 5, YI)) && !(KK.Arazi.carp && KK.Arazi.carp(YN, 5, YI))) break; } return y; };
  G.yenile = () => { if (!G.hazir) return; const p = { x: O.p.x, y: O.p.y, z: O.p.z, yon: O.yon, hiz: O.hiz }, a = !D.baris; kurDunya(); S.basla({ kukre: O.kukreVar }); D.baris = !a; S.yerlestir(p.x, bosY(p.x, p.y + 6, p.z), p.z, p.yon, p.hiz); bosS = false; bosT = 6; };
  G.dusmanlar = ac => { D.baris = !ac; G.uyku = false; };

  /* ==================== adım ==================== */
  // serbest uçuşta patronun adı ve canı yalnız kavga oradayken durur: uzaklaşınca ve düşman ateşi kapalıyken çekilir (vurulunca birkaç saniye yine görünür)
  let ptB = null, ptC = 0, ptT = -99, ptY = false; const patronGor = () => { const b = P.b; if (!G.serbest || !b) return true; if (b !== ptB) { ptB = b; ptC = b.can; ptT = -99; ptY = false; } if (b.can !== ptC) { ptC = b.can; ptT = D.t; } ptY = uz3(b.x - O.p.x, 0, b.z - O.p.z) < (ptY ? 560 : 480); return ptY && (!D.baris || D.t - ptT < 8); };
  const isaretYaz = () => { if (as && !film && hedefBul(as)) { DU.hedef = HE; DU.uzaklik = uz3(HE.x - O.p.x, HE.y - O.p.y, HE.z - O.p.z); IS.ad = DU.etiket; if (as.olcu === 'su') { IS.m = Math.max(0, Math.round(O.p.y - KK.Su.yuk(O.p.x, O.p.z) - 2)); IS.sayi = true; } else { IS.m = undefined; IS.sayi = false; } G.isaret = IS; } else { DU.hedef = null; DU.uzaklik = 0; G.isaret = null; } const d = patronGor() ? P.durum : null; if (d) { PA.ad = PB.ad = d.ad; PA.can = d.can; PA.azami = d.azami; PB.can = d.can / d.azami; G.patron = PA; DU.patron = PB; } else { G.patron = null; DU.patron = null; } };
  // suyu sıyırırken yanı başında balıklar sıçrar
  const balik = w => { if (O.siyir < .5) return; balikT -= w; if (balikT > 0) return; balikT = .35 + S.rast() * .5; const s = Math.sin(O.yon), c = Math.cos(O.yon), u = 18 + S.rast() * 22, v = (S.rast() < .5 ? -1 : 1) * (5 + S.rast() * 9), x = O.p.x + s * u + c * v, z = O.p.z - c * u + s * v; if (KK.Arazi.yuk(x, z) < -1) KK.Efekt.sicrat(x, z, .7, s * 3, -c * 3); };
  G.adim = (dt, w) => {
    if (!G.hazir) return; if (w === undefined) w = dt; const z = KK.U ? KK.U.uZaman.value.y : NaN; if (z === damga) return; damga = z; // aynı adımda ikinci çağrı
    S.adim(dt, w); D.adim(dt, w); P.adim(dt, w); balik(w); atesAdim(w); kafesAdim(w); if (YO.L.length) yoldasAdim(w); yumurtaIsik(); if (!G.aktif) { if (SL.length) sesKes(.6); return; } if (SL.length) sesAdim(); // görev dışarıdan bırakıldı (mola menüsü, başlığa dönüş): çan ve kalp susar
    if (film) { filmAdim(dt); isaretYaz(); return; } if (!O.olu) { G.sure += w; DU.sure = G.sure; kemerAdim(); }
    if (G.serbest && G.uyku && (S.say.isabet > 2 || D.say.ev + D.say.kayik + D.say.asker > 0)) { G.uyku = false; D.baris = false; S.ses('boru', G.Y.kale.x, G.Y.kale.y + 20, G.Y.kale.z, 1.2); }
    // serbest uçuşta yıkılacak bir şey kalmadıysa bir kez söylenir
    if (G.serbest && !bosS && (bosT -= w) <= 0) { bosT = 3; let n = 0; for (const h of D.yapilar) if (h.sag && !h.nisansiz && h.can < 1e8) n++; for (const h of D.makineler) if (h.sag) n++; for (const h of D.kayiklar) if (h.sag) n++; if (n < 6) { bosS = true; if (KK.Hud.altyazi) KK.Hud.altyazi('Her yer kül oldu. Dünyayı moladan yeniden kurabilirsin.', 6); } }
    if (G.serbest && P.b && P.b.durum === 0 && !D.baris && uz3(P.b.x - O.p.x, 0, P.b.z - O.p.z) < 330) P.basla(); // serbest uçuşta patron yaklaşınca uyanır
    if (as && as.sakin && D.baris && (S.say.isabet > 2 || D.say.kayik > 0)) D.baris = false;
    if (as && !O.olu) { if (bitB > 0 || bittiMi(as, w)) { /* son yıkılan şey görülsün, sonra yeni amaç (ardından film geliyorsa daha uzun) */ const s = G.B.asamalar[G.no + 1]; bitB += w; if (bitB > (as.bitis.yok ? s && s.film && !G.filmsiz ? 2.1 : .9 : 0)) asamaGec(G.no + 1); } else { if (as.isaret) isaretAdim(w); ipucuAdim(); asT += w; S.sabirK = 1 + M.clamp((asT - 75) / 80, 0, 1.5); if (as.anlar) anAdim(w); } } isaretYaz();
  };
  // görevi bırak, harita dursun (mola menüsünden başlığa dönüş): kimse atmaz, sesler susar, zincir çözülür; sonraki basla dünyayı baştan kurar
  G.birak = () => { G.aktif = false; as = null; film = null; DU.film = null; sesKes(.6); yoldasSil(); S.sustur(); S.birak(); S.acik = false; D.baris = true; O.olu = false; O.olum = 0; if (P.birak) P.birak(); temizDurum(); };
  G.temizle = () => { G.aktif = G.hazir = G.temiz = false; as = null; film = null; DU.film = null; bosalt(); temizDurum(); if (G.kirli) { KK.Yapi.temizle(); KK.Arac.temizle(); KK.Kal.temizle(); KK.Yangin.temizle(); KK.Efekt.temizle(); } G.kirli = false; for (const a of ['Sis', 'Arazi', 'Su', 'Bitki']) if (KK[a] && KK[a].birak) KK[a].birak(); };
})(window.KK);
