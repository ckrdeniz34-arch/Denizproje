/* Başlık ile arayüzün ortak parçaları: öğüt satırları, dokunma yardımcısı, yazı boyu ölçümü. Yayında bu dosya, temel ve başlık en önce iner; açılış resmi oyunun kalanını beklemez. */
(function (KD) {
  'use strict';
  // ikinci sayı: yalnız o tarafa söylenir (1 vampir, 2 kurt adam)
  KD.OGUT = [['Yerdeki ışık beyazlayınca KAÇ. Gece yavaşlar.'], ['Yüksekten düşmek can yakmaz. Atla.'], ['Ayın rengi savaşın durumudur. Başını kaldır, bak.'], ['Kendi toprağın seni taşır.'], ['Komşusu çok olan bölge kendini korur.'], ['Öncüyü devir, akın dağılır.'], ['Sersemleyen düşmana yaklaş, SALDIR değişir.'], ['Dört saniye dur, yol kendini gösterir.'], ['Kulaklık tak. Bu gece kulakla da görülür.'], ['Ses gelmiyorsa telefonun sessizde olabilir.'], ['Telefonu yan çevir, vadi genişler.'], ['Oyun kendiliğinden kaydeder. İstediğin an bırak.'], ['Zifir gölün üstünde yürür.', 1], ['Bir kanat dolusu uçuş bir bölgeye yeter.', 1], ['İri kurdu ağaca koştur, sersemler.', 1], ['Duvara koş, tırmanırsın.', 2], ['Vurdukça iyileşirsin. Durma.', 2]];
  // dokunuş: parmak 12 pikselden az kaydıysa basılmış sayılır; klavye de çalışır
  KD.bas = (e, f) => { let n = null; e.addEventListener('pointerdown', o => { n = { x: o.clientX, y: o.clientY }; }); e.addEventListener('pointercancel', () => { n = null; }); e.addEventListener('pointerup', o => { const p = n; n = null; if (p && Math.hypot(o.clientX - p.x, o.clientY - p.y) < 12) f(o); }); e.addEventListener('click', o => { if (o.detail === 0) f(o); }); return e; };
  // Android'de telefonun büyük yazı ayarı uygulama içi sayfada bütün yazıları büyütür, dar yerlere sığmaz: ölç, fazlasını geri al
  KD.yaziK = 0; KD.yaziOlc = () => {
    if (KD.yaziK) return; KD.yaziK = 1;
    const e = document.createElement('div'); e.style.cssText = 'position:absolute;visibility:hidden;font:100px/1 monospace'; e.textContent = 'M'; document.body.appendChild(e); const z = e.offsetHeight / 100; e.remove(); if (!(z > 1.08)) return;
    const k = KD.yaziK = 1.08 / z, kc = (s, a) => { const v = s.getPropertyValue(a); if (/\d(px|vw|vh)/.test(v)) s.setProperty(a, `calc(${v} * ${k.toFixed(3)})`, s.getPropertyPriority(a)); }, gez = L => { for (const r of L) { if (r.type === 5) continue; if (r.style) { kc(r.style, 'font-size'); if (/\dpx/.test(r.style.lineHeight)) kc(r.style, 'line-height'); } if (r.cssRules) gez(r.cssRules); } };
    for (const s of document.styleSheets) try { gez(s.cssRules); } catch (_) { /* okunamayan sayfa */ } };
})(window.KD);
