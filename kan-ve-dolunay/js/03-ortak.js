/* Başlık ile arayüzün ortak parçaları: ekranın yönü, öğüt satırları, dokunma yardımcısı, yazı boyu ölçümü. Yayında bu dosya, temel ve başlık en önce iner; açılış resmi oyunun kalanını beklemez. */
(function (KD) {
  'use strict';
  // ---- ekran ---- oyun yan oynanır. Uygulamanın ekranı dikeyde kilitliyse telefon çevrilince sayfa dönmez: o zaman sahneyi kendimiz çeviririz, oyunun kalanı kendini yatay bir ekranda bilir.
  // w, h: oyunun gördüğü ekran. don: 0 düz, 1 saat yönünde çeyrek dönük (telefonun tepesi solda), -1 öteki yana. kip (Ayarlar): 0 yan, 1 ters yan, 2 telefon nasıl duruyorsa öyle
  const D = document, kok = D.getElementById('sahne') || D.body, E = KD.Ekran = { kok, w: 0, h: 0, W: 0, H: 0, don: 0, kip: 0, telefon: false };
  // önemli biçimler burada da yazılı: telefonda eski css beklemede kalmışsa bile sahne doğru yerde döner
  if (kok !== D.body) Object.assign(kok.style, { position: 'absolute', left: '0', top: '0', overflow: 'hidden', transformOrigin: '0 0' });
  const paylar = () => { const s = getComputedStyle(kok); return ['--gu', '--gs', '--ga', '--gl'].map(a => s.getPropertyValue(a).trim()).join(' '); }; let bek = 0, sanki = false, pay = '';
  // sayfanın boyuna bak, sahneyi kur. Bir şey değiştiyse 'ekran' olayı yayılır; dondu: yön de değişti. kesin: beklemeden uygula
  E.olc = kesin => {
    // sayfanın boyu html'nin kutusundan: kesirli ekranlarda innerWidth yuvarlanmış gelir, dönen sahnenin kenarında ince bir çizgi açık kalır. Telefon mu diye her seferinde bakılır: katlanan telefon açılınca tablet olur
    const r = D.documentElement.getBoundingClientRect(), kisa = Math.min(screen.width, screen.height); let W = r.width > 9 ? r.width : innerWidth, H = r.height > 9 ? r.height : innerHeight; clearTimeout(bek); E.telefon = kisa < 600 && (navigator.maxTouchPoints > 0 || matchMedia('(any-pointer:coarse)').matches);
    // uygulama sayfayı açarken ya da gizlerken boyu bir an sıfırdır, sonra yavaşça büyür. Gizlenince son boy kalır (sıfıra bölünen kamera bir daha düzelmez); ilk açılışta telefonun bütün ekranı varsayılır, sayfa durulunca gerçeği alınır
    if (Math.min(W, H) < 90) { if (E.W) return; W = H = 0; } if (!E.W && (!W || E.telefon && W <= kisa * 1.05 && H < W * 1.1)) { W = W || screen.width || 393; H = Math.max(H, screen.height * .87 || 745); sanki = true; bek = setTimeout(E.olc, 400, true); } else if (sanki && !kesin) { bek = setTimeout(E.olc, 220, true); return; } else sanki = false;
    const d = E.telefon && kok !== D.body && E.kip !== 2 && H > W * 1.1 ? E.kip === 1 ? -1 : 1 : 0, w = d ? H : W, h = d ? W : H, yan = w > h, dondu = E.W > 0 && (d !== E.don || yan !== E.w > E.h), st = kok.style, c = kok.classList;
    if (W === E.W && H === E.H && d === E.don) { const p = paylar(); if (p !== pay) { pay = p; KD.yay('ekran', { dondu: false }); } return; } // çentik payı da geç bildirilebilir
    if (dondu && !kesin && W === E.W) { bek = setTimeout(E.olc, 220, true); return; } // yalnız boyu uzayan ya da kısalan sayfa (açılan perde, klavye) durulana kadar yön değiştirmez, arada bir yatıp bir kalkmaz
    E.W = W; E.H = H; E.don = d; E.w = w; E.h = h; if (kok !== D.body) { st.width = w + 'px'; st.height = h + 'px'; st.transform = d === 1 ? `translate(${W}px,0) rotate(90deg)` : d ? `translate(0,${H}px) rotate(-90deg)` : 'none'; }
    st.setProperty('--vw', w / 100 + 'px'); st.setProperty('--vh', h / 100 + 'px'); c.toggle('don1', d === 1); c.toggle('don2', d === -1); c.toggle('eyan', yan); c.toggle('edik', !yan); c.toggle('edar', w < 390); c.toggle('ekisa', h <= 660); pay = paylar(); KD.yay('ekran', { dondu }); };
  // Ayarlar'daki seçim: 0 yan, 1 ters yan, 2 dik. Bozuk ya da eksik değer yan demektir
  E.kipYaz = n => { n = +n; n = n === 1 || n === 2 ? n : 0; if (n !== E.kip) { E.kip = n; E.olc(true); } };
  // parmağın sayfadaki yeri -> oyundaki yeri, ve tersi (denemeler gerçek dokunuşu buradan bulur)
  E.nokta = e => E.don === 1 ? [e.clientY, E.W - e.clientX] : E.don ? [E.H - e.clientY, e.clientX] : [e.clientX, e.clientY];
  E.disa = (x, y) => E.don === 1 ? [E.W - y, x] : E.don ? [y, E.H - x] : [x, y];
  // bir öğenin oyundaki kutusu
  E.kutu = el => { const r = el.getBoundingClientRect(), a = E.nokta({ clientX: r.left, clientY: r.top }), b = E.nokta({ clientX: r.right, clientY: r.bottom }), x = Math.min(a[0], b[0]), y = Math.min(a[1], b[1]); return { left: x, top: y, width: Math.abs(a[0] - b[0]), height: Math.abs(a[1] - b[1]) }; };
  // seçilen yön ilk resimden önce bilinmeli: kayıt dosyası daha inmeden telefonun belleğinden okunur
  try { const k = JSON.parse(localStorage.getItem('kan-ve-dolunay') || 'null'), n = k && k.ayar && k.ayar.ekran; if (n === 1 || n === 2) E.kip = n; } catch (_) { /* bellek kapalı */ } E.olc();
  // boy değişince haber üç yoldan gelir: olay, gözcü ve saniyede bir bakış (iPhone olayda eski boyu söyleyebilir, gizlenip açılan çerçevede olay hiç gelmeyebilir). Oyunda kaydırılacak yer yok, parmak sayfayı hiç sürüklemesin
  addEventListener('resize', () => E.olc()); if (window.ResizeObserver) new ResizeObserver(() => E.olc()).observe(D.documentElement); setInterval(() => E.olc(), 1000); kok.addEventListener('touchmove', e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  // ikinci sayı: yalnız o tarafa söylenir (1 vampir, 2 kurt adam)
  KD.OGUT = [['Yerdeki ışık beyazlayınca KAÇ. Gece yavaşlar.'], ['Yüksekten düşmek can yakmaz. Atla.'], ['Ayın rengi savaşın durumudur. Başını kaldır, bak.'], ['Kendi toprağın seni taşır.'], ['Komşusu çok olan bölge kendini korur.'], ['Öncüyü devir, akın dağılır.'], ['Sersemleyen düşmana yaklaş, SALDIR değişir.'], ['Dört saniye dur, yol kendini gösterir.'], ['Kulaklık tak. Bu gece kulakla da görülür.'], ['Ses gelmiyorsa telefonun sessizde olabilir.'], ['Ekranı Ayarlar’dan yan yap, vadi genişler.'], ['Oyun kendiliğinden kaydeder. İstediğin an bırak.'], ['Zifir gölün üstünde yürür.', 1], ['Bir kanat dolusu uçuş bir bölgeye yeter.', 1], ['İri kurdu ağaca koştur, sersemler.', 1], ['Duvara koş, tırmanırsın.', 2], ['Vurdukça iyileşirsin. Durma.', 2]];
  // dokunuş: parmak 12 pikselden az kaydıysa basılmış sayılır; klavye de çalışır
  KD.bas = (e, f) => { let n = null; e.addEventListener('pointerdown', o => { n = { x: o.clientX, y: o.clientY }; }); e.addEventListener('pointercancel', () => { n = null; }); e.addEventListener('pointerup', o => { const p = n; n = null; if (p && Math.hypot(o.clientX - p.x, o.clientY - p.y) < 12) f(o); }); e.addEventListener('click', o => { if (o.detail === 0) f(o); }); return e; };
  // Android'de telefonun büyük yazı ayarı uygulama içi sayfada bütün yazıları büyütür, dar yerlere sığmaz: ölç, fazlasını geri al
  let yazi = false; KD.yaziK = 1; KD.yaziOlc = () => {
    if (yazi) return;
    const e = document.createElement('div'); e.style.cssText = 'position:absolute;visibility:hidden;font:100px/1 monospace'; e.textContent = 'M'; document.body.appendChild(e); const z = e.offsetHeight / 100; e.remove(); if (!z) return; /* sayfa henüz gizli: görününce yeniden ölçülür */ yazi = true; if (!(z > 1.08)) return;
    const k = KD.yaziK = 1.08 / z, kc = (s, a) => { const v = s.getPropertyValue(a); if (/\d(px|vw|vh)/.test(v)) s.setProperty(a, `calc(${v} * ${k.toFixed(3)})`, s.getPropertyPriority(a)); }, gez = L => { for (const r of L) { if (r.type === 5) continue; if (r.style) { kc(r.style, 'font-size'); if (/\dpx/.test(r.style.lineHeight)) kc(r.style, 'line-height'); } if (r.cssRules) gez(r.cssRules); } };
    for (const s of document.styleSheets) try { gez(s.cssRules); } catch (_) { /* okunamayan sayfa */ } }; KD.on('ekran', KD.yaziOlc);
})(window.KD);
