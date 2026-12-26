/* Sayfa açılınca: yükleme, başlık, ilk dokunuş. Akış js/91-oyun.js'te. window.HAZIR: denemeler bunu bekler (true ya da hata yazısı) */
(async () => {
  try { await KK.Oyun.basla(); window.HAZIR = true; } catch (e) { if (KK.HATA) KK.HATA('açılış', e); if (KK.Acilis) KK.Acilis.hata(e, KK.Oyun && KK.Oyun.yenile); window.HAZIR = String(e && e.message || e); }
})();
