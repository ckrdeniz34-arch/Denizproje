# Kan ve Dolunay

Telefonda oynanan üç boyutlu, açık dünya bir savaş oyunu. Sonsuz bir gecede vampir (Zifir) ya da kurt adam (Ayaz) olursun, dokuz taşlı vadiyi bölge bölge kendi rengine çevirirsin. Alınan toprakta çimen, ağaçlar, sis ve ay renk değiştirir.

## Nasıl oynanır

- **Sol başparmak** yürütür. Sonuna kadar itince koşu kendiliğinden depara döner (Ayaz dört ayağa iner).
- **Sağ başparmak**: boş yerde sürükleyince bakış döner. SALDIR basılı tutulunca seri sürer. Yerdeki ışık beyazlayınca KAÇ.
- **Zifir havanın efendisi**: ZIPLA iki kez, basılı tutunca süzülür, üçüncü basışta yarasa sürüsü olur. Sersemleyeni ısırır, kanla iyileşir.
- **Ayaz toprağın efendisi**: ZIPLA'ya basılı tutup halkayı bırakınca 22 metre sıçrar, duvara koşunca tırmanır, vurdukça iyileşir.
- Bölge almak: üç nöbet ateşini düşür, taşa dokun, dalgaları ve komutanı yen, taşı uyandır.
- Bilgisayarda: WASD, fare, J saldır, K kaç, boşluk zıpla, U ve I güçler, O büyük güç.

## Klasörler

| Yer | İçinde |
|---|---|
| `index.html`, `js/`, `css/`, `ses/`, `lib/` | Oyun. Derleme yok, her dosya olduğu gibi okunur. `lib/three.js` hazır kütüphanedir (three.js r188, MIT). |
| `veri/` | Modeller, dokular, hareketler, vadinin yüksekliği. Ham dosyalar depoya konmaz, `atolye/` üretir. |
| `atolye/` | Modelleri, dokuları, sesleri ve araziyi üreten Python betikleri; oyunu paketleyen `yayinla.py`; deneme araçları. |
| `yayin/` | `python3 atolye/yayinla.py` çıktısı: telefona inen sıkıştırılmış oyun. |

Dosyaların sırası adlarındaki sayıdır: 00-10 temel ve yükleme, 20-29 çizim, 30-34 bölge, girdi, çarpışma, canlandırma, kamera, 35-39 kahraman, dövüş, birimler, savaş, liderler, 41-44 efekt, ses, arayüz, başlık, 45 yerleşim, 46 öykü, 47-50 kayıt, kalite, akış, döngü.

## Kaynaklar

- İnsan gövdeleri MakeHuman (CC0), hareketler Mesh2Motion (CC0) kitaplıklarından işlendi. Geri kalan her şey (giysiler, kurtlar, yapılar, ağaçlar, dokular, arazi, müzik, sesler) bu depodaki betiklerle üretildi.
- Yazı tipleri: Grenze Gotisch, Amarante, Ysabeau Office (SIL Open Font Licence).
