# yama_arayuz-css.md: css/arayuz.css için bir küçük ek (rol MISSION). Harita 1'de de aynı kusur var.

Neden: patron çubuğu varken amaç satırı sayının altına iner (`.patronlu .su .am{top:66px}`), "Buradan devam edersin." yazısı da tam oradadır (78 px): iki yazı üst üste biner. Hem Ejder Kıran'da hem Demir Nine'de olur (ikisinin aşaması da kontrol noktasıdır). Kanıt: gorev/resim/y19.jpg, o2-035-t252.

## 1. patronda kontrol yazısı amaç satırının altına
ESKİ:
```css
.patronlu .su .am{position:absolute;left:0;top:66px;margin:0}
```
YENİ:
```css
.patronlu .su .am{position:absolute;left:0;top:66px;margin:0}.patronlu .kn{top:calc(var(--gu) + 104px)}
```
