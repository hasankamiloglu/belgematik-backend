# Yük Kapasitesi: Site Kaç Kişiyi Kaldırır? (v1.1.0)

## 1. Ölçüm (2 çekirdekli test makinesi, canlı ayarlarla)

| İşlem | Süre | Not |
|---|---|---|
| Belge listesi, rapor gibi hafif istekler | ~30 ms | Veritabanı sorgusu + JSON |
| Giriş | ~0,18 sn | Bilerek yavaş: parola 600.000 kez özetleniyor (kaba kuvvete karşı) |
| Fotoğraf yükleme + ön işleme | ~0,07 sn | Sentetik fiş; gerçek telefon fotoğrafı 3–5 kat sürer |
| **OCR + alan çıkarma (bir fiş)** | **~0,85 sn** | **Asıl yük bu**: Tesseract işlemciyi tam kullanır |

Darboğaz **OCR**. Diğer her şey onun yanında önemsiz.

## 2. Render planlarına göre tahmin

Render'da işlemci payı plana göre değişir. Ücretsiz plan **0,1 CPU**, Starter **0,5 CPU**, Standard **1 CPU**. Süreler bu oranla uzar. Aşağıdakiler bu hesapla yapılmış **tahminlerdir**; canlıya alındıktan sonra gerçek ölçümle güncellenmelidir.

| | Free ($0) | Starter ($7/ay) | Standard ($25/ay) |
|---|---|---|---|
| İşlemci / bellek | 0,1 CPU / 512 MB | 0,5 CPU / 512 MB | 1 CPU / 2 GB |
| Bir fişin OCR süresi | ~8–10 sn | ~2 sn | ~1 sn |
| En fazla OCR | ~6 fiş/dk (~350/saat) | ~30 fiş/dk | ~60 fiş/dk (2 işçiyle daha fazla) |
| Hafif istek | ~3–5 istek/sn | ~15–25 istek/sn | ~30–50 istek/sn |
| **Aynı anda rahat çalışan kullanıcı** | **~10** | **~50** | **~100** |
| Uyuma | 15 dk boşta kalınca uyur, ilk açılış ~1 dk | Uyumaz | Uyumaz |

"Aynı anda kullanıcı" varsayımı: aktif bir kullanıcı ortalama dakikada 1 fiş işletir ve birkaç saniyede bir sayfa açar.

**Sınırın ötesinde ne olur?** OCR istekleri sıraya girer. 120 saniyeden uzun bekleyen istek zaman aşımına düşer ve kullanıcı "tekrar deneyin" görür. Hız sınırı (kullanıcı başına dakikada 15 işleme) tek bir kullanıcının herkesi bekletmesini engeller.

## 3. Uzun vadede: kaç kişi sürekli kullanabilir?

Uzun vadede sınırı işlemci değil **depolama** ve **veritabanı süresi** koyar.

| Kaynak | Sınır | Hesap |
|---|---|---|
| Kredi | Kullanıcı başına ayda 20 belge | 500 aktif kullanıcı ≈ ayda 10.000 belge ≈ saatte ~15 fiş. Ücretsiz plan bile işlemci olarak yeter. |
| **Ücretsiz veritabanı** | **1 GB, 30 gün sonra sona erer** (14 gün ek süre, sonra silinir) | Bir belge ≈ 5–8 KB (çıkarım, alanlar, geçmiş, indeksler) → 1 GB ≈ 130.000–200.000 belge. Ama **30 günlük süre** her şeyden önce dolar. |
| Görseller | Ücretsiz planda disk kalıcı değil | Gerçek telefon fotoğrafı (orijinal + işlenmiş + küçük) ≈ 2–4 MB. 1.000 belge ≈ 3 GB. Kalıcı disk veya nesne depolama (S3/R2) gerekir. |

**Özet:**
- **Ücretsiz plan:** sınıf demosu ve deneme için. Aynı anda ~10 kişi, 30 gün.
- **Starter web + Basic veritabanı (~$13/ay):** **~300–500 kayıtlı, düzenli kullanıcı** (ayda 20 belge), aynı anda ~50 kişi. Görseller için kalıcı disk eklenmeli.
- **Daha fazlası** (binlerce kullanıcı): `final-rapor.md` §7'deki plan uygulanır:
  - OCR için iş kuyruğu ve ayrı işçi sunucular
  - S3 depolama
  - veritabanı bağlantı havuzu
  - hız sınırı sayaçlarının Redis'e taşınması (şu an tek süreçte bellekte tutuluyor)

## 4. Canlıda gerçek ölçüm nasıl yapılır?

Canlıya alındıktan sonra Render'ın **Metrics** ekranı CPU, bellek ve istek sürelerini gösterir. 5–10 kişi aynı anda fiş işletirken bu ekrana bakılıp yukarıdaki tahmin tablosu gerçek değerlerle güncellenmelidir.
