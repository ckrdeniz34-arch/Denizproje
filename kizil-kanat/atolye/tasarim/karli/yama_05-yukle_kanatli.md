# js/05-yukle.js: kanatlılar
Neden: Kanatlının dokuları düşük düzeylerde küçük iner (Y 1024, O 1024, D 512).

## 1. KUCUK'e satır
ESKİ:
```
[/^arazi_.*_iz$/, 512, 512, 1024],
```
YENİ:
```
[/^arazi_.*_iz$/, 512, 512, 1024], [/^kanatli_/, 512, 1024, 1024],
```
