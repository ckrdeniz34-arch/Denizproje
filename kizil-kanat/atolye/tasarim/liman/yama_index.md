# yama_index.md: index.html için yeni betik satırı (Sisli Liman araçları)

Neden: js/29-arac-liman.js js/26-arac.js yamasındaki `A.paket` kapısına bağlanır; 26-arac.js'ten sonra, onu kullananlardan (30-savas.js ve sonrası) önce gelmeli. Birinci haritada yalnız işlevleri tanımlar: dosya indirmez, doku, tampon ya da program kurmaz.
Öteki rollerin betikleri bu yamada yok: 27-sis (26-arac'tan sonra), 36-liman (34-bolumler'den sonra), 37-demirnine (36-liman'dan sonra), 53-film-liman (52-film'den sonra). S/liman/gorev/ust_kur.cjs hepsini sırasına koyar; bu yama ile birlikte de çalışır.

## 1. araçların betiği
ESKİ:
```html
<script src="js/28-yavru.js"></script>
```
YENİ:
```html
<script src="js/28-yavru.js"></script>
<script src="js/29-arac-liman.js"></script>
```
