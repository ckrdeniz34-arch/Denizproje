/* Başlık ile arayüzün ortak iki parçası: öğüt satırları ve dokunma yardımcısı. Yayında bu dosya, temel ve başlık en önce iner; açılış resmi oyunun kalanını beklemez. */
(function (KD) {
  'use strict';
  // ikinci sayı: yalnız o tarafa söylenir (1 vampir, 2 kurt adam)
  KD.OGUT = [['Yerdeki ışık beyazlayınca KAÇ. Gece yavaşlar.'], ['Yüksekten düşmek can yakmaz. Atla.'], ['Ayın rengi savaşın durumudur. Başını kaldır, bak.'], ['Kendi toprağın seni taşır.'], ['Komşusu çok olan bölge kendini korur.'], ['Öncüyü devir, akın dağılır.'], ['Sersemleyen düşmana yaklaş, SALDIR değişir.'], ['Dört saniye dur, yol kendini gösterir.'], ['Kulaklık tak. Bu gece kulakla da görülür.'], ['Ses gelmiyorsa telefonun sessizde olabilir.'], ['Telefonu yan çevir, vadi genişler.'], ['Oyun kendi kaydeder. İstediğin an bırak.'], ['Zifir gölün üstünde yürür.', 1], ['Bir kanat dolusu uçuş bir bölgeye yeter.', 1], ['Kayasırt’ı ağaca koştur.', 1], ['Duvara koş, tırmanırsın.', 2], ['Vurdukça iyileşirsin. Durma.', 2]];
  // dokunuş: parmak 12 pikselden az kaydıysa basılmış sayılır; klavye de çalışır
  KD.bas = (e, f) => { let n = null; e.addEventListener('pointerdown', o => { n = { x: o.clientX, y: o.clientY }; }); e.addEventListener('pointercancel', () => { n = null; }); e.addEventListener('pointerup', o => { const p = n; n = null; if (p && Math.hypot(o.clientX - p.x, o.clientY - p.y) < 12) f(o); }); e.addEventListener('click', o => { if (o.detail === 0) f(o); }); return e; };
})(window.KD);
