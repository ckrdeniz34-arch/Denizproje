/* Deneme sayfasının yardımcısı (oyuna girmez). Örnek:
   await Dene.kur({ gok: 'altin' }); Dene.kam(0, 60, 0, yön, eğim, açı); Dene.kare(30);  // 30 benzetim adımı ve bir çizim
   yön (derece): 0 kuzeye (-Z) bakar, 90 doğuya (+X); eğim: + yukarı */
window.Dene = {
  async kur(o) { o = o || {}; const KK = window.KK, c = document.getElementById('c'); if (!KK.C.hazir && !KK.C.kur(c)) throw new Error('webgl2 yok'); KK.Ana.elle = true; KK.C.boyut(innerWidth, innerHeight, o.oran || 1); if (o.gok !== null) await KK.Gok.yukle(o.gok || 'altin', o.hava); if (o.harita) await KK.Arazi.yukle(o.harita); if (o.su) await KK.Su.yukle(o.su === true ? {} : o.su); return KK; },
  kam(x, y, z, yon, egim, fov) { const k = KK.C.kam; k.position.set(x, y, z); k.rotation.order = 'YXZ'; k.rotation.set((egim || 0) * Math.PI / 180, -(yon || 0) * Math.PI / 180, 0); if (fov) { k.fov = fov; k.updateProjectionMatrix(); } k.updateMatrixWorld(true); },
  bak(x, y, z, bx, by, bz, fov) { const k = KK.C.kam; k.position.set(x, y, z); k.lookAt(bx, by, bz); if (fov) { k.fov = fov; k.updateProjectionMatrix(); } k.updateMatrixWorld(true); },
  kare(n, dt) { dt = dt || 1 / 60; for (let i = 0; i < (n === undefined ? 1 : n); i++) KK.Ana.adim(dt); KK.Ana.ciz(1, dt); },
};
window.DENE_HAZIR = true;
