# Dişsiz Drakula

Drakula 600 yaşında ve dişleri döküldü. Elinde tek bir şey kaldı: sivri uçlu takma dişi.

Yaşadığı gezegen o kadar küçük ki fırlattığın her şey etrafını dolanıp geri geliyor. Takma dişini fırlatıyorsun, önüne gelen boynu ısırıyor, sonra ensenden sana dönüyor. Tam zamanında bastonla vurursan daha hızlı bir tur daha atıyor.

Bir de güneş var. Düşman değil, seni çok seviyor. Tek istediği sarılmak. Sorun da tam olarak bu.

Telefonda dikey oynanır, internet gerekmez, reklam yok.

## Nasıl oynanır

| Hareket | Ne olur |
| --- | --- |
| Parmağını sağa sola sürükle | Drakula yürür |
| Ekrana dokun | Takma dişi fırlatır |
| Halka daralınca dokun | Vole: diş hızlanır, çarpan artar |
| Dokunma | Dişi yakalarsın, biriken kan senin olur |
| Parmağını hızla yukarı kaydır | Zıplar, parmağını çekmezsen pelerinle süzülür |
| Delikanlı düğmesi | Bar dolunca 7 saniye gençleşir |

Klavyede: ok tuşları ya da A/D yürür, yukarı ok zıplar, boşluk fırlatır, E gençleştirir, Esc duraklatır.

Birkaç ipucu:

- Diş 4 boyun ısırınca doyar. Boşaltmak için yakala ya da vole vur. O yüzden hangi yöne attığın önemli.
- Dişçi, önünden gelen dişi kapar, bakar, takma olduğunu anlayınca geri fırlatır. Sırtını döndüğü an gönder.
- Sarımsakçının kolyesi ilk dişi geri sektirir ama kopar. İkinci diş boynunu bulur.
- Gündüz yanarsın ama binaların gölgesi seni korur.
- Horoz ötmeden ısırırsan güneş heyecanlanmaz.
- Avcının kazığı tam önüne gelince dokun: baston onu sahibine geri yollar.

## Bilgisayarda çalıştırmak

Kurulum yok. Klasörde küçük bir sunucu açıp adrese gitmek yeterli:

```
python3 -m http.server 8123
```

Sonra tarayıcıda `http://localhost:8123`.

## Dosyalar

| Dosya | İçinde ne var |
| --- | --- |
| `js/data.js` | Gezegenler, karakterler, kartlar, bütün metinler. Denge ayarı için ilk bakılacak yer |
| `js/sim.js` | Kurallar ve fizik. Ekrandan habersiz, Node'da da çalışır |
| `js/view.js` | Sahne, kamera, efektler |
| `js/gl.js`, `js/rig.js` | WebGL çizici ve iskelet sistemi |
| `js/art*.js` | Kodla çizilen bütün görseller |
| `js/audio.js` | Kodla üretilen müzik ve sesler |
| `js/input.js` | Dokunmatik kontrol |
| `js/ui.js`, `js/main.js` | Menüler ve oyun akışı |
| `js/save.js` | Kayıt |
| `css/yazi.css` | Yazı tipleri, `tools/yazi.py` ile `fonts/` klasöründen üretilir |
| `tests/` | Denge botları, baştan sona deneme, kayıt sağlamlığı, kazanç ve rekor |

Oyunda hazır resim ya da ses dosyası yok, hepsi açılışta kodla üretiliyor.

## Testler

```
node tests/denge.js 40          # botlar 160 tam oyun oynar, zorluk eğrisini yazar
node tests/bastan-sona.cjs      # gerçek sayfayı menüleriyle oynar (önce sunucuyu aç)
node tests/kayit.cjs            # bozuk, eksik, geç gelen kayıtlarla açılışı dener
node tests/kazanc.cjs           # alışveriş, rekor, yarım oyun, silinen kayıt ve baston
```

## Yazı tipleri

Shrikhand (Jonny Pinhorn) ve Grandstander (Etcetera Type Co), ikisi de SIL Open Font License 1.1 ile.
