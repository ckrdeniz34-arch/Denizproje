# js/05-yukle.js: devin dokuları düşük düzeylerde küçük insin
Neden: 2048'lik üç doku O ve D düzeyinde bellek bütçesini aşar (BUTCE.md 5).
ESKİ:
```
[/^(su_doku|su_lav|birlik_renk|arac_yumurta)$/, 512, 512, 1024]];
```
YENİ:
```
[/^(su_doku|su_lav|birlik_renk|arac_yumurta)$/, 512, 512, 1024], [/^akdev_ek$/, 512, 512, 1024], [/^akdev_/, 1024, 1024, 2048]];
```
