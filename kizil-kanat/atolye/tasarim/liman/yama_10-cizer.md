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
