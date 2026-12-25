/* TASLAK - Araçlar: hareketli parçalı, kırılan makineler (yazılıyor). ARAYÜZ KESİN, buna göre çağırın:
   Türler: 'balista' (sur balistası) 'ejderkiran' (kule damındaki dev balista) 'mancinik' 'kayik' (18 m savaş kayığı) 'gemi' (32 m) 'araba' (barut fıçılı) 'kafes' (yumurta kafesi) 'yumurta' 'fici' 'kaya'
   await KK.Arac.yukle([türler])                verilmezse hepsi
   id = KK.Arac.koy(tur, x, y, z, yon, { grup, can, tayfa: true (tayfası da konur, kendiliğinden çalışır), renk: 0-4 (yumurta; kafeste içindeki yumurta, -1 boş) })   y: tabanın bastığı yer (kayık ve gemide su çizgisi)
   KK.Arac.ayar(id, { x, y, z, yon, yatis, yunus, nisanY (tabana göre sağa +), nisanE (yukarı +), kur 0-1 (0 boş, 1 gerili ve yüklü), parla 0-1 (uçtaki parıltı), kurek 0-1 (kürek gücü), yelken 0-1, hiz (m/s, dümen suyu),
     kepenk 0-1 (ejderkiran'ın demir kepenkleri, 1 kapalı), ac 0-1 (kafes kapağı) })   yalnız verilen alanlar değişir. Kayık ve gemi y/yatis/yunus verilmezse suyun üstünde kendisi sallanır
   KK.Arac.at(id)                               ateşler: kollar çarpar, ip titrer, ok/varil gider, kur 0 olur. Mermiyi siz yürütürsünüz: başlangıç durum.uc, yön durum.ucYon
   KK.Arac.hasar(id, miktar, x, y, z, tur)      tur 'ates' ayrıca tutuşturur; can bitince kırılır (balista 60, mancinik 80, kayik 120, gemi 600, araba 30, ejderkiran 900)
   KK.Arac.yak(id, guc)   KK.Arac.sondur(id)    KK.Arac.kir(id, x, y, z, guc)  (hemen kır: patlama yeri ve gücü)
   KK.Arac.durum(id) -> { id, tur, can, azami, yikik, yanma 0-1, batik, x, y, z, yon, r, h, uc: [x,y,z], ucYon: [x,y,z], tayfa: [kal numaraları], grup } | null   (kendi nesnesi: okuyun, yazmayın)
   KK.Arac.yer(id, ad, i, out) -> bool          üstündeki yerler; ad 'tayfa' 'okcu' 'kurek' 'dumen' 'yuk'; out {x,y,z,yon} dünya yeri, ayrıca out.yx,yy,yz,yyon yerel (KK.Kal.bagla için). i sayıdan büyükse false
   KK.Arac.isin(ox,oy,oz, dx,dy,dz, uzak) -> { uz, id, x, y, z } | null      KK.Arac.carp(p, r, out) -> bool  (gemi gövdesi, direk, dev balista; Yapi.carp gibi)
   Uçan mermiler: m = KK.Arac.mermi('ok'|'civata'|'devcivata'|'varil'|'kaya'|'mizrak', x,y,z, dx,dy,dz)   KK.Arac.mermiAyar(m, x,y,z, dx,dy,dz) her adım   KK.Arac.mermiSil(m)
   Zincir (Ejder Kıran): KK.Arac.zincir(kanal 0-1, ax,ay,az, bx,by,bz, sarkma m) her adım   KK.Arac.zincirSil(kanal)
   KK.Arac.sil(id)   .temizle()   .guncelle(kam)  (döngüye kendisi bağlanır; ayrıca çağırmak zararsız)
   Olay: KK.on('arac', o => ...)  o.ad 'yandi' (tutuştu) | 'kirildi' | 'patladi' (araba, fıçı) | 'batti' ; o.id o.tur o.x o.y o.z o.grup   (tek nesne yeniden kullanılır) */
(function (KK) { 'use strict'; const A = KK.Arac = {}; A.yukle = async () => { }; A.koy = () => -1; for (const a of ['ayar', 'at', 'hasar', 'yak', 'sondur', 'kir', 'sil', 'temizle', 'guncelle', 'mermiAyar', 'mermiSil', 'zincir', 'zincirSil']) A[a] = () => { }; A.durum = () => null; A.yer = () => false; A.isin = () => null; A.carp = () => false; A.mermi = () => -1; })(window.KK);
