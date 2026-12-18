# Güvenlik Denetimi – 20 Madde (v1.1.0, canlıya almadan önce)

Yaygın 20 web güvenliği hatası tek tek kodda kontrol edildi.
**Sonuç:** 13 madde zaten güvenliydi. 4 madde kısmen açıktı ve kapatıldı. 1 madde bilinen risk olarak kaldı. 2 madde bu projede yok.

| # | Madde | Durum | Projede nasıl / ne yapıldı | Kanıt |
|---|---|---|---|---|
| 1 | `.env` dosyasının herkese açık olması | ✅ Güvenli | `.env` `.gitignore`'da, GitHub'da hiç olmadı (`git ls-files` ile kontrol edildi). Docker kutusuna da girmez (`.dockerignore`). Canlıda anahtarlar Render ekranından girilir. | `.gitignore`, `.dockerignore` |
| 2 | API anahtarının frontend'de olması | ✅ Güvenli | OCR.space ve Gemini anahtarları sadece backend'de. Frontend'de tek ortam değişkeni `VITE_API_URL`, o da gizli değil. Yönetici ekranı anahtarı maskeli gösterir (`AIza…`). | `src/` araması: anahtar yok |
| 3 | Satır seviyesi güvenliği (RLS) kapatmak | ➖ Yok / karşılığı var | RLS, Supabase gibi tarayıcının veritabanına doğrudan bağlandığı sistemlerin konusu. Bizde tarayıcı veritabanına hiç bağlanmaz. Her sorgu `kullanici_id` ile süzülür; başkasının belgesi 404 döner. | `test_final_tum_moduller...` (yabancı kullanıcı → 404) |
| 4 | İzin kontrolünü frontend'e bırakmak | ✅ Güvenli | Yetki sunucuda: `@giris_gerekli`, `@yetki_gerekli("yonetici")`. Frontend'deki gizleme sadece görüntü içindir. | `test_kimlik.py` (403) |
| 5 | Hız sınırı (rate limiting) olmaması | 🔧 **Kapatıldı** | Önceden: hesap başına 5 hatalı girişte kilit, aylık kredi, dış API dakika sınırı. Açıklar: sınırsız kayıt, farklı e-postalarla parola tarama, OCR'ı durmadan çalıştırma. Eklendi: kayıt 5/saat/IP, giriş 20/dk/IP, yükleme 20/dk, işleme 15/dk, düzeltme 120/dk, rapor 30/dk (kullanıcı başına) → **429 + Retry-After**. Render arkasında doğru IP için ProxyFix eklendi. | `app/api/hiz_siniri.py`, `test_guvenlik.py` |
| 6 | SQL injection | ✅ Güvenli | Bütün sorgular parametreli (`%s`, `%(ad)s`). Kullanıcı girdisi SQL metnine hiç eklenmiyor (kod tarandı; birleştirilen parçalar sadece sabit metinler). | `app/data/repositories/` |
| 7 | Sunucuda doğrulama olmaması | ✅ Güvenli | Bütün girdiler backend'de yeniden doğrulanıyor: e-posta, parola, şema adı kalıbı, para/tarih/KDV biçimi, VKN algoritması, iş kuralları. | `test_sinir_durumlari.py` (42 test) |
| 8 | Ham HTML basmak (XSS) | 🔧 **Güçlendirildi** | React metni her zaman kaçışlı basar; `dangerouslySetInnerHTML` hiç yok, OCR metni de düz yazı. Eklendi: **Content-Security-Policy** (sadece kendi adresimizden script), CSV'de Excel formül enjeksiyonu koruması (`=`, `+`, `-`, `@` ile başlayan hücre). | `test_html_sayfada_csp_var`, `test_csv_formul_enjeksiyonu_etkisiz` |
| 9 | Düz metin parola saklamak | ✅ Güvenli | PBKDF2-SHA256, 600.000 tekrar, her parolaya ayrı salt. Karşılaştırma sabit sürede (`hmac.compare_digest`). | `app/services/auth/parola.py` |
| 10 | Token'ı localStorage'da tutmak | ⚠️ **Bilinen risk (azaltıldı)** | Token localStorage'da duruyor. Risk şu: sayfaya kod sokulabilirse (XSS) token çalınabilir. Azaltmak için: CSP ile dışarıdan script çalışamaz, XSS'e yol yok (madde 8), token 60 dk geçerli, çıkışta sunucuda iptal ediliyor. httpOnly çerez daha güvenli olurdu ama CSRF koruması gerektirir; büyük bir değişiklik olduğu için sonraki sürüme bırakıldı. | `guvenlik_basliklari` |
| 11 | Yönetici panelini açık bırakmak | ✅ Güvenli | `/api/yonetici/*` sadece yönetici rolüyle açılır. Kayıtta gelen `"yetki": "yonetici"` yok sayılır (madde 15). Canlıda örnek yönetici hesabı yok (seed çalışmaz). | `test_kimlik.py` |
| 12 | CORS'u `*` yapmak | ✅ Güvenli | Sadece listedeki adresler. Canlıda site ve API aynı adreste olduğu için CORS'a hiç gerek yok. | `test_cors_her_adrese_acik_degil` |
| 13 | E-posta doğrulaması olmaması | ⚠️ **Açık (bilinen)** | E-posta doğrulaması yok; bir e-posta gönderme servisi (SMTP) gerektirir. Etkisini azaltanlar: IP başına saatte 5 kayıt, hesap başına aylık 20 kredi, kimse başkasının verisini göremez. Sonraki adım: kayıtta doğrulama bağlantısı göndermek. | – |
| 14 | Tahmin edilebilir ID'ler | ✅ Güvenli | ID'ler sıralı (1, 2, 3…) ama her istekte sahiplik kontrol ediliyor; başkasının ID'sini yazan 404 alır. Dosya adları rastgele (uuid). | `test_belgeler.py`, final senaryo |
| 15 | Gövdeyi doğrudan kaydetmek (toplu atama) | ✅ Güvenli | Servisler gövdeden sadece bilinen alanları tek tek okur. Kayıtta `yetki` alanı yok sayılır; düzeltmede sadece `deger` alınır. | `kimlik_servisi.kayit_ol` |
| 16 | İmzasız webhook | ➖ Yok | Projede dışarıdan çağrılan webhook yok. | – |
| 17 | Canlıda hata ayrıntısı (stack trace) göstermek | 🔧 **Güçlendirildi** | Canlıda DEBUG kapalı ve açıksa uygulama başlamıyor. Eklendi: beklenmeyen hatada sadece "Beklenmeyen bir hata oluştu" yazan JSON; ayrıntı sadece sunucu günlüğünde. Veritabanı hatasında bağlantı adresi de gösterilmiyor. | `test_beklenmeyen_hata_ayrinti_gostermez` |
| 18 | Eski bağımlılıklar | 🔧 **Güçlendirildi** | Alt sınırlar bilinen açıkları kapatılmış sürümlere çekildi: Flask ≥3.1.1, Pillow ≥11.3, requests ≥2.32.4, PyJWT ≥2.10.1. Her derleme en yeni uyumlu sürümü kurar. GitHub **Dependabot uyarıları** açılır (depo ayarı): açığı olan bir kütüphane çıkınca GitHub uyarır ve düzeltme önerir. | `requirements.txt`, GitHub → Settings → Code security |
| 19 | Zayıf parolalara izin vermek | 🔧 **Kapatıldı** | Önceden: en az 8 karakter, harf ve rakam. Eklendi: çok yaygın parolalar listesi (Password1, Sifre123…), en az 4 farklı karakter (aaaa1111 olmaz), parola e-postadaki adı içeremez. Ayrıca 5 hatalı girişte kilit var. | `test_zayif_parola_reddedilir` |
| 20 | Dosya yüklemede doğrulama olmaması | ✅ Güvenli | Sadece PNG/JPG/PDF; uzantı **içerikle** karşılaştırılıyor (sahte uzantı reddedilir). 10 MB sınırı Flask seviyesinde. "Sıkıştırma bombası" görseller reddediliyor (piksel sınırı). Dosya adı rastgele; dosyalar sadece sahibine, token ile veriliyor. | `test_belgeler.py` |

## Eklenen güvenlik başlıkları

| Başlık | Ne işe yarar |
|---|---|
| `Content-Security-Policy` | Sadece kendi adresimizden gelen script çalışır; site başka bir sitenin içine gömülemez |
| `X-Content-Type-Options: nosniff` | Tarayıcı dosya türünü tahmin etmez (görsel diye yüklenen dosya HTML gibi çalışamaz) |
| `X-Frame-Options: DENY` | Tıklama tuzağı (clickjacking) engellenir |
| `Strict-Transport-Security` | Canlıda tarayıcı siteye her zaman https ile bağlanır |
| `Referrer-Policy`, `Permissions-Policy` | Adres bilgisi sızmaz; kamera, mikrofon ve konum kapalı |

## Doğrulama

- 13 yeni güvenlik testi eklendi; toplam **272 test** geçiyor.
- Canlı ayarlarla (production, CSP açık, boş veritabanı) tarayıcıda baştan sona denendi: kayıt → yükleme → çıkarım → düzeltme → onay → rapor. Konsolda hata yok.
- Deneme sırasında yeni parola kuralı da çalıştı: e-postası `canli2@…` olan kullanıcının `Canli2026x` parolası reddedildi.
