/* Göstergeleri gerçek oyun olmadan denemek için sahte haller (yalnız dene.html). sahte.kur() ardından sahte.hal({...}): yalnız verilen alanlar değişir */
window.sahte = {
  async kur(o) { o = o || {}; await Dene.kur({ gok: o.gok || 'altin' }); if (o.zemin) { KK.C.r.domElement.style.visibility = 'hidden'; document.getElementById('sahne').style.background = `#6b4a2c url(${o.zemin}) center/cover`; } KK.Hud.kur(document.getElementById('arayuz')); KK.Hud.goster(true); if (KK.Girdi.ac) KK.Girdi.ac(true); Dene.kam(0, 24, 0, 18, 0, 50); Object.assign(KK.Oyuncu.p, { x: 0, y: 20, z: -17 }); this.isle(1); },
  hal(h) { const O = KK.Oyuncu; if (h.o) Object.assign(O, h.o); if (h.isaret !== undefined) KK.Gorev.isaret = h.isaret; if (h.patron !== undefined) KK.Gorev.patron = h.patron; if (h.nisan !== undefined) KK.Savas.nisan = h.nisan; if (h.tehdit) KK.Savas.tehditler = h.tehdit; if (h.yavru) KK.Oyun.yavrular = h.yavru; if (h.kor !== undefined) KK.Oyun.kor = h.kor; if (h.zincir) KK.Savas.zincir = h.zincir; },
  isle(n, dt) { for (let i = 0; i < (n || 1); i++) KK.Hud.ciz(1, dt || 1 / 60); },
};
