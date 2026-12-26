# yama_40-ses.md: js/40-ses.js için bir küçük düzeltme (rol MISSION). ÖNEMLİ: bu olmadan ses açılmamışken limandan her dönüş "Bir şey ters gitti" ekranıyla biter.

Neden: ses kanalları (K, 16 tane) ancak ses sistemi açılınca kurulur (`ac`). Harita değişince `S.sahne` eski haritanın şeridini bırakır (`S.birak`), o da sormadan 16 kanalı dolaşır: ses açılmadıysa ya da telefonda hiç açılamadıysa `K[0]` yoktur, "Cannot read properties of undefined (reading 'r')" atar, 91-oyun.js akışı hata ekranına düşer. Harita 1 tek başınayken harita hiç değişmediği için görülmedi.
Kanıt: gorev/log/donus.log (başlık -> liman -> başlık, oyunun kendi döngüsü).

## 1. yalnız var olan kanalları dolaş
ESKİ:
```js
  S.birak = f => { const q = pk[f]; if (!q || !q.b) return; for (let i = 0; i < KN; i++) if (K[i].r && K[i].r.f === f) kanalKes(K[i]);
```
YENİ:
```js
  S.birak = f => { const q = pk[f]; if (!q || !q.b) return; for (let i = 0; i < K.length; i++) /* ses açılmadıysa kanal da yoktur */ if (K[i].r && K[i].r.f === f) kanalKes(K[i]);
```
