# DASHER 0.11.2 — Rush

Kısa, ileri yönlü yarışlar için geliştirme/test paketi. Şimdilik **tek harita: Crystal Run**. Ana rotada **33**, yan rotalarda **14 atlayış** bulunur. Bu düzenlemede bitiş 48 stud yaklaştırıldı. Beş bölüm; mağara geçişi, kaybolan platformlar, hareketli kristal ve farklı riskte yollar içerir. Başlangıç ve bölüm sonlarında güvenli iniş alanları vardır.

**Updraft yerine Dash ve Double Jump var.** Ana rota, geliştirme satın almadan temel yeteneklerle tamamlanabilir. Parkurdan düşersen başlangıca dönersin; bölüm ilerlemesi yeniden doğma checkpoint’i değildir.

Tur limiti 90 saniye, geri sayım 3 saniyedir; en fazla 10 yarışçı alınır. Mevcut avlu, NPC konuşmaları, welcome ekranı, kozmetik mağazası, envanter, XP/seviye, görevler, seyirci modu ve liderlik sistemi korunur. Robux alışverişi kapalıdır.

## Daha sade yarış ve bitiş ekranı

Yarış ekranındaki sıra ve ilerleme göstergeleri kaldırıldı. Dash ve Double Jump, ekrana göre 52 veya 56 piksellik kare düğmelerde gösterilir. Bitiş özeti en fazla **310 × 116 piksel** kaplar; açıkken oyunun yardımcı düğmeleri ve yetenek HUD’ı gizlenir. Menü açıldığında özet kapanır. Telefon görünümünde Roblox’un kendi zıplama düğmesi ayrıca dikkate alınır.

## Kontroller

Gamepad sütununda Xbox düğme adları kullanılır. Gerçek cihaz/gamepad denemeleri ayrıca yapılmalıdır.

| İşlem | Klavye | Gamepad | Dokunmatik |
|---|---|---|---|
| Hareket | WASD | Sol çubuk | Roblox hareket çubuğu |
| Normal zıplama | Space | A | Roblox zıplama düğmesi |
| Double Jump | Space’i bırakıp havada yeniden bas | A’yı bırakıp havada yeniden bas | Zıplamaya yeniden dokun veya havada Double Jump düğmesine bas |
| Dash | Q | X | Dash düğmesi |
| Baştan başla | R’yi 1,1 sn basılı tut | Y’yi 1,1 sn basılı tut | Reset düğmesini 1,1 sn basılı tut |
| Menü | Tab veya H | View / Select | MENU |
| NPC ile konuş | Yakındayken E | Yakındayken X | Konuşma istemine dokun |

Dash hareket yönüne gider; hareketsizken kameranın yatay baktığı yönü kullanır. Double Jump uçuş başına bir kez kullanılabilir. Yeniden kullanmak için **hem yere inmek hem son onaylanan kullanımdan sonra 4 saniye beklemek** gerekir. İniş, düşüş veya R ile reset bu süreyi doldurmaz; yeni yarış yetenekleri hazır başlatır. Zıplamayı basılı tutmak ekstra zıplama vermez.

## Coin ile yetenek geliştirme

Mağazanın **Skills** sekmesinde her yeteneğin üç geliştirme seviyesi vardır: **75, 150 ve 250 coin**. Devam eden yarışın statları değişmez; satın alma sonraki yarışta uygulanır.

| Yetenek | Temel | Seviye 1 | Seviye 2 | Seviye 3 |
|---|---:|---:|---:|---:|
| Dash bekleme süresi | 3,0 sn | 2,9 sn | 2,8 sn | 2,7 sn |
| Double Jump çıkış hızı | 52 | 53 | 54 | 55 |

Double Jump değerleri dikey hızdır; metre cinsinden yükseklik değildir. Double Jump bekleme süresi her seviyede **4 saniye** kalır. Dash hızı ve süresi sabittir. Coinler, kozmetikler ve yetenek seviyeleri korunur; geometri değiştiği için önceki parkur rekorları arşivlenir. Farklı yetenek seviyelerinin yeni rekorları ayrı tutulur.

## Studio’da deneme

1. Bu klasördeki **Dasher.rbxlx** dosyasını Roblox Studio’da aç.
2. Studio’da **Play**, ardından oyunun welcome ekranında **PLAY** seç.
3. Kuyruğu ve geri sayımı bekle; yarış bitince lobiye dön.
4. Testi kapatırken Studio’da **Stop** kullan.

Dosyayı açmak oyunu Roblox’a yayımlamaz. Arkadaş daveti, yayımlanmış oyunda Roblox’un davet penceresini kullanır; ayrı bir sunucu seçici değildir.

## Bu sürümde doğrulananlar

- Güncel oyun dosyasının ana rotası Studio’da temel yeteneklerle **53,02 saniyede** tamamlandı. Normal karakter fiziği kullanıldı; konum atlatılmadı. **81 kontrol**, beş bölüm, iki yetenek ve gerçek bitiş ödülü geçti; beklenmeyen reset olmadı.
- Gerçek bitiş olayından sonra küçük özetin, sığan metinlerin ve gizlenen yardımcı/yetenek HUD’ının durumu ölçüldü. Telefon ve dar ekran önizlemelerinde aynı gerçek sonuç yeniden gösterildi; bunlar ek yarış kazanımı değildir.
- Yarış HUD’ı ve özet için kaydedilen ekran boyutlarında taşma/örtüşme bulunmadı. Özet açıkken menü açılması da kontrol edildi.
- **108 kural/kayıt, 133 harita/fizik ve 73 paket kontrolü** geçti. 11 Luau betiği derlendi ve oyun dosyasındaki kaynaklarla eşleşti.

**Test sınırları:** Bunlar tek Studio oyuncusuyla otomatik kontrollerdir. 10 gerçek oyuncuyla yarış, insan oynanış değerlendirmesi, gerçek telefon dokunmatiği, gamepad, canlı kayıt hizmeti ve yan rotaların tam oynanışı henüz doğrulanmadı. Yan atlayışlar fizik hesabıyla kontrol edildi. Bu arayüz/bitiş düzenlemesinde coin alışverişi veya cooldown için yeni canlı test iddiası yoktur; kurallar ve kayıt geçişleri kaynak testleriyle kontrol edildi. Yayınlama yapılmadı.

Ayrıntılar: `docs/native-validation.json`, `docs/server-rules-results.json`, `docs/map-validation.json`, `docs/package-validation.json`. Geçici test sürücüleri teslim edilen oyun dosyasına dahil değildir.
