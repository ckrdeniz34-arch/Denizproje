# yama_10-cizer.md: js/10-cizer.js için küçük ekler (role SIS). 'gol' haritasında resim piksel piksel aynı kalır (ölçüldü: en büyük fark 0).

Neden: sis denizi ana resmin derinliğini okuyup kendi hedefine çizilir ve kendi geçmişinde birikir (gürültüsüz, az adımla). Bunun için ana resim bittikten sonra, hacim geçişinden önce bir çağrı yeri gerekir. `C.once` ana resimden önce çalışır, derinlik o sırada geçen karenindir. `C.tepki`: dumanın zamansal yumuşatmaya "geçmişe güvenme" payı; bütün ekranı kaplayan durgun siste bu pay kayaların kenarında ince ışıklı çizgi bırakıyordu, sis açıkken küçülür.

## 1. çağrı listesi ve pay
ESKİ:
```js
koptu: false, once: [], sayac: {} }
```
YENİ:
```js
koptu: false, once: [], sonra: [], tepki: .35, sayac: {} }
```

## 2. ana resimden sonra, hacimden önce (uDerin bağlı, matrisler o karenin kaymasıyla)
ESKİ:
```js
    if (hv) { katCiz(S.hiz, C.hizT, 0); G.invalidateFramebuffer(G.FRAMEBUFFER, DERINLIK); }
```
YENİ:
```js
    if (hv) { katCiz(S.hiz, C.hizT, 0); G.invalidateFramebuffer(G.FRAMEBUFFER, DERINLIK); }
    for (let i = 0; i < C.sonra.length; i++) C.sonra[i](); // ana resmin derinliğini okuyup kendi hedefine çizenler (27-sis.js)
```

## 3. dumanın payı değişken (KK.C.tepki, varsayılan .35)
ESKİ:
```js
q.uVar.value.set(hc ? 1 : 0, hz ? 1 : 0, 1, dp ? A.dip : 0); C.ekran(P.birles, C.anaR, true); }
```
YENİ:
```js
q.uVar.value.set(hc ? 1 : 0, hz ? 1 : 0, 1, dp ? A.dip : 0); P.birles.blendAlpha = C.tepki; C.ekran(P.birles, C.anaR, true); }
```

## 4. aynı payın yumuşatmadaki tabanı
ESKİ:
```js
return hc || hz || dp ? 1 - DUMAN_TEPKI : 1; };
```
YENİ:
```js
return hc || hz || dp ? 1 - C.tepki : 1; };
```

## 5. ısınma çizimi son karenin hedefine yapılsın (limandan 'gol' haritasına dönüşte 0x502)
Neden: js/52-film.js'in mercek geçişi bir önceki kareyi, `C.gec[1 - C.gecNo]`, okur. Isınma her zaman `C.gec[0]`'a çiziyordu; ikinci haritanın yüklenmesinde `gecNo` 1 olabiliyor ve mercek çizildiği dokuyu okuyordu (GL hatası, o çizim atlanır). Oyundaki gibi `C.gec[C.gecNo]`'ya çizilince döngü olmaz; ilk yüklemede `gecNo` 0'dır, hiçbir şey değişmez.
ESKİ:
```js
g.setDrawRange(d0, Math.min(d1, 96)); C.kam.layers.mask = o.layers.mask; r.setRenderTarget(s === 'ana' && o.renderOrder >= 75 ? C.gec[0] : H[s]());
```
YENİ:
```js
g.setDrawRange(d0, Math.min(d1, 96)); C.kam.layers.mask = o.layers.mask; r.setRenderTarget(s === 'ana' && o.renderOrder >= 75 ? C.gec[C.gecNo] : H[s]());
```

## 6. ... boş çizimde de
ESKİ:
```js
g.setDrawRange(d0, 0); C.kam.layers.mask = o.layers.mask; r.setRenderTarget(s === 'ana' && o.renderOrder >= 75 ? C.gec[0] : H[s]());
```
YENİ:
```js
g.setDrawRange(d0, 0); C.kam.layers.mask = o.layers.mask; r.setRenderTarget(s === 'ana' && o.renderOrder >= 75 ? C.gec[C.gecNo] : H[s]());
```
