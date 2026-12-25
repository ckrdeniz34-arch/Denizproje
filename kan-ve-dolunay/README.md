# Kan ve Dolunay

Telefonda oynanan üç boyutlu, açık dünya bir savaş oyunu. Sonsuz bir gecede vampir (Zifir) ya da kurt adam (Ayaz) olursun, dokuz taşlı vadiyi bölge bölge kendi rengine çevirirsin. Alınan toprakta çimen, ağaçlar, sis ve ay renk değiştirir.

## Nasıl oynanır

- **Telefonu yan tut**, tepesi solda kalsın. Uygulama ekranı dikeyde kilitlese bile oyun kendini yan çevirir (Ayarlar, Ekran: Yan, Ters yan, Dik).
- **Sol başparmak** yürütür. Sonuna kadar itince koşu kendiliğinden depara döner (Ayaz dört ayağa iner).
- **Sağ başparmak**: boş yerde sürükleyince bakış döner. SALDIR basılı tutulunca seri sürer. Yerdeki ışık beyazlayınca KAÇ.
- **Zifir havanın efendisi**: ZIPLA iki kez, basılı tutunca süzülür, üçüncü basışta yarasa sürüsü olur. Sersemleyeni ısırır, kanla iyileşir.
- **Ayaz toprağın efendisi**: ZIPLA'ya basılı tutup halkayı bırakınca 22 metre sıçrar, duvara koşunca tırmanır, vurdukça iyileşir.
- Bölge almak: üç nöbet ateşini düşür, taşa dokun, dalgaları ve komutanı yen, taşı uyandır.
- Oyun kendi kaydeder. Vampir ve kurt adam için ayrı kayıt tutulur; mola ekranındaki **Başlığa dön** ile taraf değiştirilir.
- Dört saniye durunca yol kendini gösterir. Duraklatma ekranının başlığına beş kez hızlı dokunmak kare hızını gösteren satırı açar.
- Bilgisayarda: WASD, fare, J saldır, K kaç, boşluk zıpla, U ve I güçler, O büyük güç.

## Klasörler

| Yer | İçinde |
|---|---|
| `index.html`, `js/`, `css/`, `ses/`, `lib/` | Oyun. Derleme yok, her dosya olduğu gibi okunur. `lib/three.js` hazır kütüphanedir (three.js r188, MIT). |
| `veri/` | Modeller, dokular, hareketler, vadinin yüksekliği: `atolye/` betiklerinin ürettiği ham dosyalar. |
| `atolye/` | Modelleri, dokuları, sesleri ve araziyi üreten Python betikleri; oyunu paketleyen `yayinla.py`; deneme araçları. |
| `yayin/` | `python3 atolye/yayinla.py` çıktısı: telefona inen sıkıştırılmış oyun (yaklaşık 20 MB). Depoya konmaz, 75 saniyede yeniden kurulur. |

Dosyaların sırası adlarındaki sayıdır: 00-10 temel ve yükleme, 20-29 çizim, 30-34 bölge, girdi, çarpışma, canlandırma, kamera, 35-39 kahraman, dövüş, birimler, savaş, liderler, 41-44 efekt, ses, arayüz, başlık, 45 yerleşim, 46 öykü, 47-50 kayıt, kalite, köyün küçük hayat belirtileri, akış, döngü. `03-ortak.js` başlıkla arayüzün ortak parçalarıdır ve ekranın yönünü bilir: ölçü her yerde `KD.Ekran.w / h`'den, parmağın yeri `KD.Ekran.nokta(olay)`'dan, css'te yüzdeler `--vw / --vh`'den, çentik payı `--gu / --gs / --ga / --gl`'den okunur; bunlardan biri değişince `ekran` olayı yayılır (`dondu`: yön de değişti); `innerWidth`, `clientX`, `vw`, `env()` ve yön sorgusu başka yerde kullanılmaz.

Yayında betikler iki dosyada toplanır: `acilis.js` (temel, ortak, başlık) en önce iner ve tutulan ayı hemen gösterir, `oyun.js` geri kalan her şeydir. İkisi ve biçim dosyası aynı sürüm damgasını taşır; telefon birini önbellekten eski verirse dosyalar tazelenir, sayfa bir kez yeniden açılır. Yükleme iki aşamalıdır: seçim ekranına yetecek kadarı, sonra kalanı arkada.

## Deneme araçları

Depo kökünde `python3 -m http.server 8123` açıkken, `kan-ve-dolunay/` içinden:

| Komut | Ne yapar |
|---|---|
| `node atolye/kampanya.cjs index.html 1 2700 0.6 600` | Botla baştan sona vampir seferi, 600 saniyede bir sayfayı yenileyip kaydı sınar (2: kurt adam) |
| `node atolye/iki_kayit.cjs index.html cikti` | Başlıktan dokunarak taraf değiştirir, iki kaydın da kaldığını sınar; sonra her filmi yarıda keser (dokunma, yön, gizleme, yeniden açma, başlığa dönme), "hepsi tamam" ile biter. Sona `kesinti` eklenirse yalnız filmler |
| `node atolye/kayit_birim.js` | Kayıt birleştirme mantığının birim denemesi; geç, bozuk ya da hiç gelmeyen hesap, kapalı bellek |
| `node atolye/yan.cjs index.html 1 393 745` | Ekranı dikeyde kilitli telefonda gerçek dokunuş: çubuk, bakış, düğmeler, iki parmak, yön değiştirme; sayfa yavaş açılırken, dönerken, bir an gizlenirken her durumda düzen; tam ekran kilidi, saklanan yön |
| `node atolye/ekran.cjs index.html cikti kilit 1` | Bir telefonda bütün ekranların görüntüsü (`kilit`, `kkilit`, `pkilit`: yan oynanan telefon; `ip15`: dik) |
| `node atolye/foto.cjs index.html cikti.png 1 maden '["taskopru"]' 6,5,9` | Bir bölgeden oyun içi kareler |
| `node atolye/acilis.cjs index.html cikti.png 2 1,3,5,9` | Açılış sahnesi kare kare |
| `node atolye/fetih.cjs index.html cikti.png 1 2,3,4,5,6 260 520 .2 2 sislikoy` | Bir taşın uyanışı ve renk dalgası kare kare |
| `node atolye/yavas.cjs yayin/index.html cikti 1.5 70 1,2,3,5,8,12` | Yavaş internette açılış (saniyede 1,5 MB, 70 ms gecikme) |
| `node atolye/yuk.cjs 2` | Her bölgede dik ve yan ekranın çizim yükü (0-2: kalite düzeyi) ve yan / dik oranı |
| `python3 atolye/yayinla.py` | `yayin/` klasörünü kurar (yalnız betik değiştiyse `betik` ekle, bir saniye sürer) |

## Kaynaklar

- İnsan gövdeleri MakeHuman (CC0), hareketler Mesh2Motion (CC0) kitaplıklarından işlendi. Geri kalan her şey (giysiler, kurtlar, yapılar, ağaçlar, dokular, arazi, müzik, sesler) bu depodaki betiklerle üretildi.
- Yazı tipleri: Grenze Gotisch, Amarante, Ysabeau Office (SIL Open Font Licence).
