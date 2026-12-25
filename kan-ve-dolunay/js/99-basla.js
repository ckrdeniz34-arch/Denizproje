/* Sayfa açılınca: başlık, yükleme, oyun. */
(async () => {
  const OY = KD.Oyun, B = KD.Baslik; try {
    if (B) B.kur(document.getElementById('arayuz')); if (KD.Arayuz) { KD.Arayuz.kur(document.getElementById('arayuz')); if (B) KD.Arayuz.goster(false); }
    await OY.yukle(k => { if (B && B.ilerle) B.ilerle(k); }); await Promise.race([KD.Kayit.hazir, new Promise(r => setTimeout(r, 5000))]); await OY.basla(); KD.Ana.basla(); if (B) B.goster((taraf, devam) => OY.oyna(taraf, devam)); else OY.oyna(1, false); window.HAZIR = true;
  } catch (e) { console.error(e); if (B && B.hata) B.hata(e); window.HAZIR = String(e && e.message || e); }
})();
