/* Görüntü düzeyi ve çözünürlük ayarı. Telefona göre başlangıç düzeyi seçer, oynarken kare hızını izler: yavaşlarsa önce çözünürlüğü, yetmezse düzeyi düşürür; rahatlayınca yavaş yavaş geri açar.
   KK.Kalite (Q)
     duzey: 0 D akıcı, 1 O dengeli, 2 Y güzel (modüllerin AYAR tablolarının sırası). Değişince olay: 'kalite' (yeni düzey)
     uygula()   ekranın boyuna göre bütün hedefleri kurar; ilk çağrıda düzeyi de seçer (KK.Ayar.goruntu: -1 otomatik, 0-2 elle). Ekran dönünce yeniden çağrılır
     sec(n)     elle seçim (0-2) ya da -1 otomatik; 'ayar' olayında kendiliğinden çağrılır
     yokla()    ~1.5 sn'lik yük denemesi, sözü (Promise) biter. İlk dokunuştan sonra başlık sahnesindeyken kendiliğinden yapılır; doğrudan oyuna girilirse oyunun ilk saniyeleri aynı işi görür
     olc        true/false: ölçmeyi zorla aç/kapat. null iken yalnız KK.Oyun.kip 'bolum' ya da 'serbest' iken ölçer
     mesgul = sn  bu süre boyunca çözünürlük yukarı denenmez (büyük kavga, film)
     iz()       çökme bekçisinin izi (bellek yetmeyip ölen sayfa bir düzey aşağıdan açılır); coktu: önceki oturum ölmüştü
     bilgi(ac)  geliştirici satırı. Bir başlığa (arayüzdeki h2, ya da data-bilgi taşıyan öğe) beş hızlı dokunuş da açar kapar; besle(öğe) başka bir öğeyi bağlar
   Döngü (90-ana.js) çağırır: kareAtla(t) bu ekran tazelemesi atlansın mı; kare(dt, ms) her çizimden sonra */
(function (KK) {
  'use strict';
  const M = KK.M, Q = KK.Kalite = { duzey: 2, adim: 0, elle: false, fps: 60, sabit: 0, olc: null, mesgul: 0, adlar: ['Akıcı', 'Dengeli', 'Güzel'] };
  /* mp: çıktının piksel sayısı (milyon); oran: ana resmin çıktıya oranı (kenar), basamak basamak; gerisi çizerin ayarları (C.ayar) */
  Q.DUZEY = [
    { mp: .62, oran: [.9, .8, .7, .62], c: { taa: false, hiz: false, hizBol: 2, yakin: 512, uzak: 1024, uzakR: 340, golgeO: 1, huzme: 0, dip: 0, parlama: 4, bulanik: 0, keskin: .3, hacim: .5 } },
    { mp: 1.05, oran: [.72, .66, .6, .54, .5], c: { taa: true, hiz: true, hizBol: 2, yakin: 768, uzak: 1536, uzakR: 400, golgeO: 2, huzme: 10, dip: .7, parlama: 5, bulanik: 6, keskin: .6, hacim: .5 } },
    { mp: 1.62, oran: [.8, .72, .66, .6, .55, .5], c: { taa: true, hiz: true, hizBol: 1, yakin: 1024, uzak: 2048, uzakR: 450, golgeO: 2, huzme: 14, dip: .75, parlama: 6, bulanik: 8, keskin: .55, hacim: .75 } }];
  Q.ILK = [0, 1, 2]; // her düzeyin başlangıç basamağı: Y'de en üst basamak ancak telefon rahatsa açılır
  // tarayıcının söylediği ekran kartı adına göre ilk tahmin. iPhone'lar yalnız "Apple GPU" der: Y'den başlar, gerisini ölçüm bulur
  Q.kart = () => { if (Q._kart === undefined) { let r = ''; try { const g = KK.C.r.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); r = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER) || ''); } catch (e) { r = ''; } Q._kart = r; } return Q._kart; };
  Q.tahmin = () => { const r = Q.kart(), b = navigator.deviceMemory || 6; if (/SwiftShader|llvmpipe|Software/i.test(r)) return 1; if (/Apple/i.test(r)) return Math.min(screen.width, screen.height) >= 375 ? 2 : 1; const a = r.match(/Adreno.*?(\d{3})/i); if (a) { const n = +a[1]; return n >= 730 ? 2 : n >= 642 ? 1 : 0; } const m = r.match(/(?:Mali|Immortalis)-G(\d+)/i); if (m) { const n = +m[1]; return n >= 710 ? 2 : n >= 610 || n === 77 || n === 78 ? 1 : 0; } if (/Xclipse/i.test(r)) return 2; if (/NVIDIA|GeForce|Radeon|AMD/i.test(r)) return 2; return b <= 4 ? 0 : 1; };
  // tuval (ekrana giden resim) yalnız açılışta, ekranın boyu değişince ve elle seçimde boylanır; oyun yavaşlayıp düzey inince ya da çıkınca olduğu gibi kalır, yalnız içerideki hedefler değişir, son geçiş onları tuvale büyütür. Tuvali oyunda yeniden ayırmak takılma demektir, eski iPhone'larda çizimi koparabilir (WebKit 325943)
  // tvD: tuvalin düzeyi, bu oturumda çıkılabilecek en üst düzey (-1: yeniden seçilsin)
  let tvD = -1, tvW = 0, tvH = 0; const tuvalD = () => { const w = KK.Ekran.w, h = KK.Ekran.h; if (tvD < 0 || w !== tvW || h !== tvH) { tvW = w; tvH = h; tvD = Q.duzey; if (!Q.elle) while (tvD < ustD && ydVar(tvD + 1) < 2) tvD++; } return Math.max(tvD, Q.duzey); };
  const oranlar = () => { const d = Q.DUZEY[Q.duzey], sig = mp => Math.min(window.devicePixelRatio || 1, Math.sqrt(mp * 1e6 / (KK.Ekran.w * KK.Ekran.h))), t = sig(d.mp); return [t * d.oran[Math.min(Q.adim, d.oran.length - 1)], t, sig(Q.DUZEY[tuvalD()].mp)]; };
  let secildi = false; const elleDuz = n => { Q.duzey = M.clamp(n | 0, 0, 2); if ((iz.ust | 0) >= 2 && iz.tavan !== undefined) Q.duzey = Math.min(Q.duzey, iz.tavan); Q.adim = Q.ILK[Q.duzey]; }; // üst üste iki kez ölen telefonda elle seçilen düzey de iner
  const sec0 = () => { secildi = true; izBasla(); const n = KK.Ayar && KK.Ayar.goruntu; Q.elle = n >= 0; if (Q.elle) elleDuz(n); else Q.duzey = baslangic(); izAc(); if (!yerel && KK.Kayit && KK.Kayit.hazir) KK.Kayit.hazir.then(hesaptan, () => { }); };
  Q.uygula = () => { const C = KK.C; if (!C.hazir || !KK.Ekran.w) return; if (!secildi) { sec0(); haber = Q.duzey; KK.yay('kalite', Q.duzey); } const [o, t, e] = oranlar(); C.ayarla(Q.DUZEY[Q.duzey].c); C.boyut(KK.Ekran.w, KK.Ekran.h, o, t, e); if (Q.bekle < 1) Q.bekle = 1; };
  let haber = -1; const duyur = () => { if (haber !== Q.duzey) { haber = Q.duzey; KK.yay('kalite', Q.duzey); } };
  Q.sec = n => { secildi = true; tvD = -1; Q.elle = n >= 0; if (Q.elle) elleDuz(n); else Q.duzey = baslangic(); Q.yari = false; g9 = s9 = k9 = 0; if (Q.sabit === 2) Q.sabit = 0; if (!Q.sabit) V = 1 / 60; Q.uygula(); Q.bekle = 2; hizli = 3; duyur(); };
  KK.on('ayar', a => { if (!secildi || !a || a.goruntu === undefined) return; const n = a.goruntu >= 0 ? a.goruntu : -1; if ((Q.elle ? Q.duzey : -1) !== n) Q.sec(n); });
  let ilkKip = true; KK.on('kip', k => { if (k === 'bolum' || k === 'serbest') { Q.bekle = ilkKip ? 3.5 : 1.2; ilkKip = false; hizli = Math.max(hizli, 1.5); } }); // ilk uçuşun ilk saniyelerinde tarayıcı betikleri daha yeni ısınıyor, sesler çözülüyor: yavaşlığı telefona yazma
  KK.on('ilkDokunus', () => setTimeout(() => { if (!secildi || Q.elle || !(KK.Oyun && KK.Oyun.kip === 'baslik') || KK.Ana.dur || document.hidden) return; Q.yokla(); }, 900));

  // ---- çökme bekçisi ---- iPhone'da bellek yetmeyince sayfa haber vermeden ölür, kendiliğinden yeniden açılır ve yine ölür. O yüzden sahne kurulurken bir iz bırakılır, düzgün çıkışta (gizlenme, sayfadan ayrılma) silinir.
  // Açılışta kapanmamış iz bulunursa bir önceki oturum gözümüzün önünde ölmüştür: bir düzey aşağıdan başlanır (Y -> O -> D; dokular da küçük iner), on dakika sağlıklı oynanana kadar öyle kalır. Aynı düzey iki kez öldürdüyse tavan yedi gün durur. Elle seçilen düzeye ancak üst üste iki ölümden sonra dokunulur.
  // iz: { acik: son yaşam belirtisi (ms), duz: o anki düzey, saglam: 45 sn oynandı, tavan, tavanT, ust: üst üste kaç ölüm, olum: [D, O, Y] kaçar kez öldürdü, iyi: tavan altında sağlıklı oynanan sn, son: yerleşilen yer, yari }
  // Telefonun belleği kapalıysa (claude.ai çerçevesi) iz hesaptaki kayda yazılır (KK.Kayit.iz, oturumda en çok üç yazış); oradan okunan sonuç yükleme sürerken gelir, o ana kadar inmemiş dokular küçük iner
  // Bozuk iz (yarım kalmış, elle oynanmış, başka sürümden) oyunu kilitlemesin: telefondan da hesaptan da yalnız bilinen alanlar, yalnız geçerli değerler alınır. Zaman bir günden çok ileride olamaz: olursa tavan hiç kalkmaz
  const ayikla = z => { const o = {}, tam = v => Number.isInteger(v) && v >= 0, dz = v => tam(v) && v <= 2, zm = v => typeof v === 'number' && v > 0 && v < Date.now() + 864e5; if (!z || typeof z !== 'object') return o; if (z.saglam === true) o.saglam = true;
    for (const a of ['acik', 'tavanT', 'yari', 'sup']) if (zm(z[a])) o[a] = z[a]; for (const a of ['duz', 'tavan']) if (dz(z[a])) o[a] = z[a]; for (const a of ['ust', 'iyi']) if (z[a] > 0 && z[a] < 1e6) o[a] = +z[a]; if (Array.isArray(z.olum)) o.olum = [0, 1, 2].map(i => z.olum[i] > 0 ? z.olum[i] | 0 : 0);
    const s = z.son, y = z.yd; if (s && dz(s.d) && tam(s.a) && zm(s.t)) o.son = { d: s.d, a: s.a, t: s.t, tv: dz(s.tv) ? s.tv : undefined }; if (y && dz(y.d) && y.n > 0 && zm(y.t)) o.yd = { d: y.d, n: y.n | 0, t: y.t }; return o; };
  const IZ = 'kizil-kanat-iz', TAZE = 6e5; let yerel = true; const oku = () => { try { const v = localStorage.getItem(IZ); localStorage.setItem(IZ, v || '{}'); try { return JSON.parse(v); } catch (e) { return null; } } catch (e) { yerel = false; return null; } }, koy = () => { if (yerel) try { localStorage.setItem(IZ, JSON.stringify(iz)); } catch (e) { /* yer yok ya da kapalı */ } }; let iz = ayikla(oku()), izT = 0, oynuyor = false, oynS = 0; Q.iz = () => iz;
  // önceki oturum düzgün kapanmadı mı: 2 kesin (son yaşam belirtisinden hemen sonra yeniden açıldı: ölen sayfa kendiliğinden yenilenir; belirti ilk 45 saniyede 8, sonra 20 saniyede bir yazılır), 1 kuşku (yüklerken ya da ilk 45 saniyede kesilmiş, on dakika içinde açılmış: oyuncu paneli kapatıp dönmüş de olabilir). Kuşku tek başına görüntüyü bozmaz, bir saat içinde ikincisi gelirse çökme sayılır
  const coktuMu = (z, an) => { const g = an - z.acik; return !z.acik || g < -6e4 ? 0 : g < (z.saglam ? 35e3 : 6e4) ? 2 : !z.saglam && g < TAZE ? 1 : 0; }, bakIz = an => { const k = coktuMu(iz, an); if (k === 2 || k === 1 && iz.sup && an - iz.sup < 36e5) { cokme(an); iz.sup = 0; Q.coktu = true; } else if (k === 1) iz.sup = an; };
  const cokme = an => { const d = M.clamp(iz.duz === undefined ? 2 : iz.duz | 0, 0, 2), L = Array.isArray(iz.olum) ? iz.olum : [0, 0, 0]; L[d] = (L[d] | 0) + 1; iz.olum = L; iz.ust = (iz.ust | 0) + 1; iz.tavan = Math.max(0, Math.min(iz.tavan === undefined ? 2 : iz.tavan, d - 1)); iz.tavanT = an; iz.iyi = 0; iz.son = undefined; };
  const tavanEski = (z, an) => { if (z.tavan !== undefined && an - (z.tavanT || 0) > 6048e5) { z.tavan = undefined; z.olum = undefined; } }; // yedi gün geçti
  let ustD = 2; function baslangic() { try { const n = yerles(); if (Q.DUZEY[n] && Q.adim >= 0) return n; } catch (e) { /* aşağıda */ } iz = {}; koy(); ustD = Q.tahmin(); Q.adim = Q.ILK[ustD]; return ustD; } // iz ne derse desin oyun açılır
  function yerles() {
    let n = Q.tahmin(); const an = Date.now(); Q.adim = Q.ILK[n]; tavanEski(iz, an);
    if (iz.tavan !== undefined && iz.tavan < n) { n = iz.tavan; Q.adim = Q.ILK[n]; } if (iz.yari && an - iz.yari < 72e6) { Q.yari = true; V = 1 / 45; }
    ustD = n;
    // geçen oturumda yerleşilen yerden başla; bir gün geçtiyse bir basamak yukarısını yeniden dene (telefon o gün sıcak olabilirdi). Üst düzeyin tutmadığı denenip görülmediyse (iz.yd) aşağıda takılı kalma: bir düzey yukarıdan başla
    const s = iz.son && iz.son.tv === iz.tavan ? iz.son : null, yas = s ? an - s.t : 1e13; if (yas < 12096e5 && s.d <= n) { if (s.d < n && (!s.a && yas > 72e6 || !(iz.yd && iz.yd.d === s.d + 1 && an - iz.yd.t < 2592e5))) { n = s.d + 1; Q.adim = Q.DUZEY[n].oran.length - 2; } else { n = s.d; Q.adim = Math.max(0, (s.a | 0) - (yas > 72e6 ? 1 : 0)); } } return n; }
  // ac: sahne ekranda (yükleme dahil), 0: düzgün kapandı
  let koptu = false; Q.izBirak = ac => { const an = Date.now(); if (koptu) return; if (ac) { iz.acik = an; iz.duz = Q.duzey; } else { iz.acik = 0; iz.ust = 0; } koy(); hesabaYaz(ac); };
  // sayfa açılınca bir kez: önceki oturumun izine bak, sonra bu oturumunkini bırak
  const izBasla = () => { bakIz(Date.now()); iz.acik = 0; iz.saglam = false; koy(); };
  const izAc = () => { Q.izBirak(true); };
  // ---- hesaptaki iz ---- telefonun belleği kapalıyken. Aynı hesabı başka telefon da kullanır: iz, ekranın ve kartın adıyla ayrılır
  const imza = () => Math.min(screen.width, screen.height) + 'x' + Math.max(screen.width, screen.height) + '@' + (window.devicePixelRatio || 1); let hesS = 0, hesSon = -1, hesOku = false;
  const hesabaYaz = ac => { const K = KK.Kayit; if (yerel || !hesOku || !K || !K.izYaz || !K.hesap) return; const k = ac ? iz.saglam ? 2 : 1 : 0; if (k === hesSon || hesS >= 3 || k === 0 && iz.saglam) return; /* sağlamken kapanış yazılmaz: sağlam iz zaten çökme sayılmaz */ hesSon = k; hesS++; K.izYaz(!ac, imza(), { acik: k === 1 ? iz.acik : 0, duz: iz.duz, tavan: iz.tavan, tavanT: iz.tavanT, ust: k === 2 ? 0 : iz.ust | 0, olum: iz.olum, iyi: iz.iyi | 0, sup: iz.sup || 0 }); };
  const hesaptan = () => { const K = KK.Kayit; if (yerel || hesOku || !K || !K.hesap) return; hesOku = true; const z0 = K.v.iz && K.v.iz[imza()], an = Date.now(); if (z0 && typeof z0 === 'object') { const z = ayikla(z0); tavanEski(z, an); const acik = iz.acik, sg = iz.saglam; for (const a of ['duz', 'tavan', 'tavanT', 'ust', 'olum', 'iyi', 'sup']) if (z[a] !== undefined && z[a] !== null) iz[a] = z[a]; iz.acik = z.acik || 0; iz.saglam = false; bakIz(an); iz.acik = acik; iz.saglam = sg; if (iz.tavan !== undefined && iz.tavan < ustD) { ustD = iz.tavan; if (KK.Oyun && KK.Oyun.kip === 'yukle') tvD = -1; } if (iz.tavan !== undefined && iz.tavan < Q.duzey && (!Q.elle || iz.ust >= 2)) { Q.duzey = iz.tavan; Q.adim = Q.ILK[Q.duzey]; Q.uygula(); duyur(); } } if (iz.acik) Q.izBirak(true); };
  addEventListener('pagehide', () => { if (secildi) Q.izBirak(false); }); document.addEventListener('visibilitychange', () => { if (secildi) Q.izBirak(!document.hidden); if (!document.hidden) gorT = performance.now(); Q.bekle = 1.5; });
  // sayfa ölmedi ama ekran kartı bellekten atıldı (gizlenip dönmeden, oynarken): bu da çökme sayılır, sayfa tazelenince bir düzey aşağıdan açılır
  let gorT = 0; KK.on('cizimKoptu', () => { if (!secildi || document.hidden || performance.now() - gorT < 5000) return; cokme(Date.now()); iz.acik = 0; koptu = true; koy(); });
  // oynanan süre: 45 sn sonra oturum sağlamdır; tavan altında on dakika sağlıklı oynanınca bir sonraki oturum bir düzey yukarıdan başlar (o düzey iki kez öldürmediyse)
  const saglik = dt => { oynS += dt; if (!iz.saglam && oynS > 45) { iz.saglam = true; iz.ust = 0; Q.izBirak(true); } if (iz.tavan !== undefined && (iz.iyi = (iz.iyi || 0) + dt) > 600) { iz.iyi = 0; if (!(iz.olum && iz.olum[iz.tavan + 1] >= 2)) { iz.tavan++; if (iz.tavan >= 2) iz.tavan = undefined; koy(); } } };

  // ---- ekranın tazeleme hızı ---- 120 Hz'te iki tazelemede bir çizilir (telefon ısınmasın). 90 Hz'i tutamayan telefon 11 ve 22 ms'lik kareleri karışık dizer, göz bunu takılma sanır: düzgün 45'e geçilir.
  // Ekran, son kırk çağrının neredeyse hepsi 11,1 ms'nin katıysa 90'dır; 60 Hz'in titreyen aralıkları bu elekten geçmez. esik: son çizimden bu kadar ms geçmeden çizilmez
  const VS = new Float32Array(40); let vi = 0, vo = 0, g9 = 0, s9 = 0, k9 = 0, sonC = 0; Q.d90 = false; Q.yari = false; Q.esik = 10;
  Q.kareAtla = t => { const d = t - vo; vo = t; if (d > 4 && d < 60) { VS[vi++ % 40] = d; if (vi >= 40 && vi % 8 === 0) { let bir = 0, kat = 0; for (let i = 0; i < 40; i++) { const n = Math.round(VS[i] / 11.11); if (n && Math.abs(VS[i] - n * 11.11) < .8) { kat++; if (n === 1) bir++; } } Q.d90 = Q.d90 ? kat >= 26 : kat >= 36 && bir >= 4; /* girince kolay çıkmasın */ } } Q.esik = Q.sabit === 2 ? 28 : Q.yari && Q.d90 ? 20 : 10; if (t - sonC < Q.esik) return true; sonC = t; return false; };

  // ---- kare hızı izleme ---- V: hedef kare süresi. sabit 1: telefon 30'da tutuyor (düşük güç kipi), 2: en altta da yetişmedi, düzgün 30'a kilitlendi (süreli; sonra 60 yeniden denenir)
  // hizli: oyunun ilk saniyelerinde kısa pencere (24 kare) ve iki basamaklık adım: iPhone'lar adını söylemediği için asıl seçim burada olur
  let gec = 0, say = 0, iyi = 0, dip = 0, duz30 = 0, kilit = 0, ceza = 30, ara = 90, V = 1 / 60, hizli = 3; Q.bekle = 2; Q.yasak = 0; Q.bos = false; Q.gecP = 0;
  const sifirla = () => { gec = say = duz30 = 0; }, dus = k => { Q.adim = Math.min(Q.adim + k, Q.DUZEY[Q.duzey].oran.length - 1); Q.uygula(); Q.bekle = hizli > 0 ? .6 : 1.5; };
  /* Geçici bir yük (ilk saniyelerde ısınan betikler, arkada inen bir güncelleme) düzeyi haksız düşürmüş olabilir: indiği düzeyin en üst basamağında yarım dakika pürüzsüz giden telefon bir üst düzeyi yeniden dener. Geçiş göze batmasın diye bir film kesmesini bekler (en çok doksan saniye).
     Tutmazsa geri iner ve yazılır (iz.yd); aynı düzey üç gün içinde iki kez tutmadıysa bir daha denenmez. ustD: telefonun başlangıçta hak ettiği düzey; cikS: yeni çıkılan düzeyin deneme süresi; cikB: çıkmak için bekleyen süre (-1 yok) */
  let cikS = 0, cikB = -1; const UCGUN = 2592e5, ydVar = d => iz.yd && iz.yd.d === d && Date.now() - iz.yd.t < UCGUN ? iz.yd.n : 0;
  const duzeyDus = () => { const c = cikS > 0; if (c) { iz.yd = { d: Q.duzey, n: ydVar(Q.duzey) + 1, t: Date.now() }; koy(); } cikS = 0; cikB = -1; Q.duzey--; Q.adim = 1; Q.uygula(); Q.bekle = 1.5; Q.yasak = c ? 240 : 45; duyur(); };
  const cikabilir = () => !Q.elle && !Q.sabit && Q.duzey < ustD && Q.adim === 0 && ydVar(Q.duzey + 1) < 2;
  const duzeyCik = () => { cikB = -1; if (!cikabilir()) return; Q.duzey++; Q.adim = Q.DUZEY[Q.duzey].oran.length - 2; Q.uygula(); Q.bekle = 2; iyi = 0; cikS = 30; sifirla(); duyur(); }; KK.on('filmBasla', () => { if (cikB >= 0) duzeyCik(); });
  Q.kare = (dt, ms) => {
    if (!(dt < .25)) return; if ((izT += dt) > (iz.saglam ? 20 : 8)) { izT = 0; if (iz.acik) Q.izBirak(true); } Q.fps = M.damp(Q.fps, 1 / Math.max(dt, .004), 1.5, dt); if (kutu) satir(dt);
    const O = KK.Oyun, ac = Q.olc !== null ? Q.olc : !(O && O.kip !== undefined) || O.kip === 'bolum' || O.kip === 'serbest'; oynuyor = ac; if (ac) saglik(dt); if (yok) { yoklaKare(dt, O); return; }
    if (!ac) { Q.bekle = Math.max(Q.bekle, .8); Q.bos = false; Q.dene = 0; sifirla(); return; } // başlıkta ölçme: Safari ilk dokunuşa kadar 30 kare verir, seçim ekranında arkada dosyalar açılır
    if (Q.fps > 50 && !Q.dene) Q.denendi = 0; if (Q.mesgul > 0) Q.mesgul -= dt; const sakin = Q.mesgul <= 0; if (cikS > 0) cikS -= dt; if (cikB >= 0 && (cikB += dt) > 90 && sakin) duzeyCik();
    if (Q.sabit === 1 && Q.fps > 40 || Q.sabit === 2 && (kilit -= dt) < 0 && sakin) { Q.sabit = Q.denendi = dip = duz30 = 0; V = Q.yari ? 1 / 45 : 1 / 60; Q.bekle = 1; }
    if (Q.bekle > 0) { Q.bekle -= dt; Q.bos = false; Q.dene = 0; sifirla(); return; } if (hizli > 0) hizli -= dt;
    if (Q.d90 && !Q.yari && !Q.sabit && !Q.dene) { s9++; if (dt > .0166) g9++; if (s9 >= 180) { k9 = g9 > s9 * .1 ? k9 + 1 : 0; s9 = g9 = 0; if (k9 > 1) { Q.yari = true; V = 1 / 45; iz.yari = Date.now(); koy(); sifirla(); Q.bekle = 1; return; } } }
    say++; if (dt > V * 1.4) gec++; Q.yasak -= dt; duz30 = Math.abs(dt - 1 / 30) < .002 ? duz30 + 1 : 0; const son = Q.DUZEY[Q.duzey].oran.length - 1;
    if (Q.dene) { Q.bos = say % 2 === 1; if (say < Q.dene) return; Q.dene = 0; Q.bos = false; const yav = gec / say > .9; sifirla(); if (yav) { Q.sabit = 1; V = 1 / 30; } else dus(2); Q.bekle = 1.5; return; } // iki karede bir çizerken bile 30'da kalıyorsa sınır telefonundur, yük değil
    if (duz30 >= 24 && !Q.sabit && !Q.denendi) { Q.denendi = 1; sifirla(); if (KK.Ana.ms > 14) { Q.sabit = 1; V = 1 / 30; Q.bekle = 1.5; } else Q.dene = 16; return; } // işlemci tek başına kareyi dolduruyorsa piksel azaltmak işe yaramaz
    const pen = hizli > 0 ? 24 : 90; if (say < pen && !(say >= pen * .45 && gec > say * .5 && (Q.denendi || Q.sabit || duz30 < say - 2))) return; /* baştan beri düz 30 geliyorsa önce sınır mı diye bakılsın */ const o = gec / say; Q.gecP = o; sifirla();
    if (o >= .1) { iyi = 0; cikB = -1; // işlemci yavaşsa çözünürlük değil düzey düşer (daha az nesne, daha az bitki)
      const cpu = ms > V * 1000 * .8 && KK.Ana.ms > V * 1000 * .65; if (cpu && !Q.elle && Q.duzey > 0) { if (++dip >= 2) { dip = 0; duzeyDus(); } }
      else if (Q.adim < son) { dus(o > .45 || hizli > 0 && o > .25 ? 2 : 1); if (Q.yukari) { Q.yasak = ara; ara = Math.min(480, ara * 2); Q.yukari = 0; } } // yolda yetip kavgada yetmeyen telefon: her boşa çıkan denemeden sonra iki kat bekle
      else if (!Q.elle && Q.duzey > 0) { if (++dip >= (hizli > 0 ? 1 : 2)) { dip = 0; duzeyDus(); } }
      else if (o > .3 && !Q.sabit && ++dip >= 4) { dip = 0; Q.sabit = 2; kilit = ceza; ceza = Math.min(600, ceza * 2); V = 1 / 30; Q.adim = Math.max(0, Q.adim - 1); Q.uygula(); Q.bekle = 2; } } // düzgün 30, titreyen 40'tan iyidir
    else { dip = 0; if (o <= .012) iyi++; else iyi = 0; if (iyi === 8 && !Q.elle && !Q.sabit) { iz.son = { d: Q.duzey, a: Q.adim, t: Date.now(), tv: iz.tavan }; koy(); } if (iyi >= 10 && Q.yasak <= 0 && Q.adim > 0 && sakin) { Q.adim--; Q.uygula(); iyi = 0; Q.bekle = 1.5; Q.yukari = 1; } else if (iyi >= 20 && Q.yasak <= 0 && cikB < 0 && cikabilir()) cikB = 0; } };

  // ---- yük denemesi ---- 20 kare olduğu gibi, 20 kare ana resim iki kez çizilerek. İki katı bile zamanında yetişiyorsa en üst basamak, tek yetişiyorsa başlangıç. Yetişmiyorsa basamak basamak iner (en çok üç kez);
  // hiçbiri kare hızını değiştirmiyorsa sınır yükten değil telefondandır (düşük güç kipi 30'da tutar): baştaki yere döner
  let yok = null; Q.yokla = () => new Promise(bit => { if (Q.elle || yok || KK.Ana.elle || !KK.C.hazir) return bit(null); Q.adim = Math.max(Q.adim, Q.ILK[Q.duzey]); Q.uygula(); yok = { ev: 0, n: 0, g: 0, in: 0, d: Q.duzey, a: Q.adim, bit }; });
  const yoklaKare = (dt, O) => { const y = yok, bitir = s => { KK.C.yuk = 1; yok = null; Q.bekle = 1; y.bit(s); }; if (O && O.kip !== undefined && O.kip !== 'baslik') return bitir(null);
    if (++y.n > 10 && dt > 1 / 60 * 1.4) y.g++; if (y.n < 32 && y.g <= 9) return; const kotu = y.g > 4; y.n = y.g = 0;
    if (y.ev === 1) { if (!kotu && Q.adim > 0) { Q.adim = Math.max(0, Q.adim - 2); Q.uygula(); } return bitir(kotu ? 'tam' : 'rahat'); }
    if (!kotu) { if (y.in) return bitir('indi'); y.ev = 1; KK.C.yuk = 2; return; }
    if (y.in++ < 3) { if (Q.adim < Q.DUZEY[Q.duzey].oran.length - 1) { Q.adim = Math.min(Q.adim + 2, Q.DUZEY[Q.duzey].oran.length - 1); Q.uygula(); } else if (Q.duzey > 0) { duzeyDus(); } return; }
    if (Math.abs(Q.fps - 30) < 4) { Q.duzey = y.d; Q.adim = y.a; Q.uygula(); duyur(); Q.yasak = 0; return bitir('30'); } bitir('dip'); };

  // ---- bilgi satırı ---- telefonda yavaşlık olursa ekran görüntüsü yeter
  let kutu = null, dk = 0, dkT = 0, bt = 0, gs = 0, gn = 0, enU = 0, glE = 0; Q.bilgi = v => { if (v === undefined) v = !kutu; if (!v) { if (kutu) kutu.remove(); kutu = null; return; } if (kutu) return; kutu = document.createElement('div'); kutu.style.cssText = 'position:absolute;left:max(10px,var(--gl,0px));top:max(6px,var(--gu,0px));z-index:99;font:600 11px/1.4 ui-monospace,Menlo,monospace;color:#dfe;background:rgba(6,8,14,.74);padding:4px 8px;border-radius:6px;pointer-events:none;white-space:pre'; KK.Ekran.kok.appendChild(kutu); kutu.textContent = '...'; };
  const vur5 = () => { const n = performance.now(); dk = n - dkT < 600 ? dk + 1 : 1; dkT = n; if (dk >= 5) { dk = 0; Q.bilgi(); } }; Q.besle = e => e.addEventListener('pointerdown', vur5, true); document.addEventListener('pointerdown', e => { if (e.target && e.target.closest && e.target.closest('h2,[data-bilgi]')) vur5(); }, true);
  if (typeof location !== 'undefined' && /bilgi/.test(location.hash)) setTimeout(() => Q.bilgi(true), 0); // adresin sonunda #bilgi: satır baştan açık
  // hedeflerin ve dokuların kabaca kapladığı yer (MB)
  Q.bellek = () => { const C = KK.C, el = C.r.domElement; let b = 0; const e = (t, k) => { if (t) b += t.width * t.height * k; }; e(C.ana, 12); e(C.hizT, 12); e(C.hacimT, 12); e(C.huz, 16); if (C.gec) for (const g of C.gec) e(g, 8); for (const g of (C.par || []).concat(C.cik || [])) e(g, 4); b += 2 * C.ayar.yakin ** 2 + 4 * C.ayar.uzak ** 2 + el.width * el.height * 12; return b / 1048576; };
  const satir = dt => { gn++; if (dt > V * 1.4) gs++; enU = Math.max(enU, dt); if ((bt += dt) < .5) return; const C = KK.C, el = C.r.domElement, s = C.sayac || {}, i = C.r.info, ge = C.r.getContext().getError(); if (ge && ge !== glE) { glE = ge; KK.HATA('gl hatası 0x' + ge.toString(16) + ' (oyunda)'); } const d = Q.DUZEY[Q.duzey], m = performance.memory, bin = n => n > 999 ? (n / 1000).toFixed(0) + 'b' : String(n | 0);
    kutu.textContent = `${Q.fps.toFixed(0)} fps  geç ${(100 * gs / gn).toFixed(0)}%  en uzun ${(enU * 1000).toFixed(0)} ms  js ${KK.Ana.ms.toFixed(1)} ms  ${'DOY'[Q.duzey]}${Q.adim}${Q.elle ? 'e' : ''}${Q.sabit ? ' 30kilit' : Q.esik === 20 ? ' 45' : Q.d90 ? ' 90Hz' : ''}  ${C.pw}x${C.ph}>${C.tw}x${C.th}${el.width !== C.tw ? '>' + el.width + 'x' + el.height : ''}${C.ayar.taa ? '' : ' fxaa'}\nçağrı ${s.cagri}/${s.hepsi}  üçgen ${bin(s.ucgen)}/${bin(s.hepsiU)}  doku ${i.memory.textures} geo ${i.memory.geometries} prg ${i.programs ? i.programs.length : 0}${C.isindi && i.programs ? '+' + (i.programs.length - C.isindi.prg) : ''}  hedef ${Q.bellek().toFixed(0)} MB${m ? `  js ${(m.usedJSHeapSize / 1e6).toFixed(0)} MB` : ''}  ${Q.kart().slice(0, 34)}${KK.hatalar && KK.hatalar.length ? '\nhata ' + KK.hatalar.length + ': ' + KK.hatalar[0].slice(0, 90) : ''}`; bt = gs = gn = enU = 0; };
})(window.KK);
