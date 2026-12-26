# js/33-gorev.js: kanatlılar
Neden: Kanatlının modeli ve dokuları onu isteyen haritayla iner. Bölüm verisine `kanatli: true` yazılır.

## 1. yükleme listesine satır
ESKİ:
```
[() => KK.Efekt.yukle(), 6, 'efekt'],
```
YENİ:
```
[() => KK.Efekt.yukle(), 6, 'efekt'], [() => KK.Kanatli && (b.kanatli ? KK.Kanatli.yukle() : KK.Kanatli.bosalt()), 5, 'kanatlı'],
```
