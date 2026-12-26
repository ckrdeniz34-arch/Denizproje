# yama_36-liman.md: js/36-liman.js içine batış filminin çağrısı (role FİLM). Film yoksa (js/53-film-liman.js yüklenmediyse) hiçbir şey değişmez.

## 1. 'yumurta' aşaması kısa batış filmiyle başlar (3,2 sn): gemi kıçı havada iner, önde yumurtanın sandığı görünür
Neden: oyuncu geminin batışını ve sandığın yerini kaçırmasın.
ESKİ:
```js
kontrol: true, baris: true, gezer: true, muzik: 'huzun', dogum: L.dogum,
```
YENİ:
```js
kontrol: true, baris: true, gezer: true, muzik: 'huzun', film: 'batis', dogum: L.dogum,
```
