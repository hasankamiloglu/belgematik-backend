# Hafta 14 – Dokümantasyon, Arayüz İyileştirme ve Dağıtım Hazırlığı

**Geliştirilen modül:** Dokümantasyon ve dağıtım hazırlığı · Sürüm `v0.13.0` (iki depo)

## Yapılan teknik çalışmalar

- [x] **README ve kurulum:** iki depoda da baştan yazıldı. Gerekenler, adım adım kurulum (`SECRET_KEY` üretme dahil), komutlar, sık sorunlar
- [x] **Teknik doküman:** `docs/teknik-dokuman.md` (mimari, 12 modül, bir belgenin yolculuğu, kesişen konular) + `docs/api.md` (bütün uçlar)
- [x] **Arayüz ve erişilebilirlik** (frontend):
  - Ortak `Pencere` bileşeni: **Esc** ile kapanır, açılınca odak pencereye gelir, kapanınca geri döner
  - Yükleme alanı **klavyeyle** kullanılabiliyor (Tab + Enter); eskiden sadece fareyle
  - Her sayfanın kendi sekme başlığı ("Kalite raporu · Belgematik"), menüde bulunulan sayfa işaretli
  - "İçeriğe geç" bağlantısı, belirgin odak çerçevesi, hata mesajları ekran okuyucuya okunuyor (`role="alert"`)
  - Backend kapalıyken İngilizce "Failed to fetch" yerine Türkçe, ne yapılacağını söyleyen mesaj
  - Boş belge listesi ne yapılacağını söylüyor
- [x] **Ortam değişkenleri ve dağıtım:** canlıda eksik/zayıf ayarla uygulama başlamaz; `wsgi.py` + gunicorn; `Dockerfile`; `/api/hazir`; `python manage.py ortam-kontrol`
- [x] **Temiz ortamda kurulum kontrolü:** boş klasör + boş veritabanı ile README izlendi, 5 sorun bulunup düzeltildi (`docs/kurulum-kontrolu.md`)

## Teslim edilen çıktılar

| Çıktı | Konum |
|---|---|
| Güncel README | `README.md` (iki depo) |
| Teknik doküman | `docs/teknik-dokuman.md`, `docs/api.md` |
| Dağıtım hazırlığı | `docs/dagitim.md`, `Dockerfile`, `wsgi.py`, `.env.example` (iki depo) |
| Kurulum denemesi | `docs/kurulum-kontrolu.md` |
| Arayüz iyileştirmeleri | frontend: `Pencere.jsx`, `App.jsx`, `Header.jsx`, `YuklemeAlani.jsx`, `client.js`, `styles.css` |

## Kontrol kriterleri

| Kriter | Kanıt |
|---|---|
| Proje başka biri tarafından kurulabiliyor | README adımları + `ortam-kontrol` → "HAZIR ✔"; GitHub Actions her push'ta temiz makinede kuruyor |
| Belgeler güncel | README'de 252 test, bütün uçlar `docs/api.md`'de, sürüm v0.13.0 |
| Gizli bilgi kodda yok | Sadece `.env`; `.gitignore` + `.dockerignore`; canlıda örnek anahtarla başlamaz |
| Arayüz klavyeyle kullanılabiliyor | Tab ile menü, yükleme alanı, düzelt; Esc ile pencere kapanır |
| Testler geçiyor | 252 passed (yeni: `tests/test_dagitim.py`) |

## Sık yapılan hatalara karşı

| Hata | Bu projede |
|---|---|
| README'nin eski kalması | Temiz kurulum denemesinde eski bilgiler bulundu ve düzeltildi (H14-2…4) |
| Gizli bilgiyi koda yazmak | Bütün ayarlar ortam değişkeninden; örnek değer bile tanınıyor (H14-1) |
| "Benim bilgisayarımda çalışıyor" | Boş klasör + boş veritabanı denemesi, `ortam-kontrol`, Actions |
| Sadece görsel iyileştirme | Klavye, ekran okuyucu ve hata mesajı gibi kullanılabilirlik iyileştirmeleri |

## Sözlü sınav soruları

1. **README'de hangi bölümler olmalı?** Proje ne yapar, gerekenler, adım adım kurulum, nasıl çalıştırılır ve test edilir, ortam değişkenleri, sık sorunlar ve diğer belgelere bağlantılar. Kısacası yabancı birinin bana sormadan projeyi çalıştırabilmesi gerekir.
2. **Neden ortam değişkeni kullanılır?** İki sebep var:
   - Şifre ve API anahtarları GitHub'a gitmez.
   - Aynı kod hiç değişmeden benim bilgisayarımda, testte ve canlı sunucuda farklı ayarla çalışır.
   Bizde hepsi `.env`'de duruyor; canlıda anahtar zayıfsa uygulama hiç başlamıyor.
3. **Başka biri projeyi nasıl çalıştırır?** README'yi izler: klonla, `pip install`, `.env.example`'ı `.env` yap, şifre ve anahtarı yaz, `migrate`, `seed`, `run.py`. Eksik bir şey varsa `python manage.py ortam-kontrol` ne yapacağını söyler. Bu adımlar boş bir klasör ve boş veritabanıyla denendi; çıkan 5 sorun düzeltildi.
4. **Hangi kullanılabilirlik iyileştirmesini yaptın?** Klavye kullanımı. Eskiden yükleme alanı sadece fareyle çalışıyordu, pencere Esc ile kapanmıyordu. Şimdi Tab ve Enter ile yüklenebiliyor, Esc pencereyi kapatıyor. Ayrıca backend kapalıyken İngilizce hata yerine Türkçe bir açıklama çıkıyor.
5. **Dağıtımda hangi sorunlar çıkabilir?** Örnekler:
   - Frontend adresi CORS listesinde yoksa istekler engellenir.
   - Sunucuda Tesseract kurulu olmaz; bu yüzden Dockerfile hazırladım.
   - Migration unutulursa uygulama hata verir; `/api/hazir` bunu gösteriyor.
   - Ücretsiz sunucuda yüklenen dosyalar yeniden başlatınca silinebilir.
