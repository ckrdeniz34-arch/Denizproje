/* Kanatlılar (Ak Geçit): sırtında süvari taşıyan yırtıcılar. Yarasa kanadı, akbaba boynu, gaga, kırbaç kuyruk; 9 m boy, 13 m açıklık. Modeli atolye/kanatli/ üretir (hepsi.sh): veri/kanatli.kkv, kanatli_renk/_normal/_ek.png
   await KK.Kanatli.yukle()                      ağ, dokular, sistemler (haritası 'kanatli' isteyen bölüm yüklenirken). Çizim yoksa (node) yalnız akıl ve hareket yürür
   KK.Kanatli.kur([{ grup, n, x, z, y?, yon, tunek: true | [[x,y,z,yon]...], uyku }])     sürüyü yerine koyar. tunek: sırtta konmuş bekler (yeri verilmezse çevredeki en sivri tepeler bulunur), yoksa havada döner; uyku: görev uyandırana kadar saldırmaz
   .cagir(grup, x, y, z, n)                      o yerden n süvari havalanır (çanın çağırdığı çiftler)      .uyandir(grup) .uyut(grup) .sag(grup) .toplam(grup) .yakin(grup, x,y,z) .grupOldur(grup) .temizle()
   .adim(dt, w)   aynı adımda ikinci çağrı sayılmaz (kendi sistemini de ekler)      .liste  sağ, düşen, yatan bütün kanatlılar      .say { oldu, ram, pence, vurdu, atis, sert }
   Her kanatlı KK.Savas hedefidir: { tur: 'kanatli', madde: 'kanatli', p, v, r, can, canli(), vur(...) }; pençeyle kapılır (.tutulur(x,y,z,r,v)): elde çırpınır, fırlatılınca çarptığını da yıkar. HIZ basılıyken içinden geçilen parçalanır; kükreme sersemletir
   UÇUŞ AKLI  üçlü kollar güneşe doğru yükselir, güneşin içinde döner. En çok ikisi saldırır: önce çığlık ve mızrağın inmesi, sonra M gibi kırık kanatla dalış, tatar yayı yaylımı ya da mızrak hamlesi; altından çıkıp önünde uzaklaşır (en iyi atış anı).
     Nişan alınan kırılır, kayaların arasına kaçar; kovalanmazsa yine güneşe tırmanır. Araziye çarpmaz: her adımda ileriye bakar, gerekirse yön değiştirir
   FİLM   k = KK.Kanatli.liste[i]; k.surucu = (k, dt) => { k.p.x..., k.yon, k.yun, k.yat, k.hiz, k.h.m.dalis ... }  yolu sen verirsin; null bırakınca akıl sürer
   Olaylar: 'kanatliDaldi' { x, y, z, tur }   'kanatliDustu' { x, y, z, neden }   'kanatliYere' { x, y, z }   'suvariDustu' { x, y, z } */
(function (KK) {
  'use strict';
  const M = KK.M, W = KK.Kanatli = { liste: [], suru: {}, hazir: false, say: { oldu: 0, ram: 0, pence: 0, vurdu: 0, atis: 0, dalis: 0, sert: 0 }, t: 0 };
