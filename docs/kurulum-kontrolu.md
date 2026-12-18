# Temiz Ortamda Kurulum Kontrolü (Hafta 14)

**Amaç:** README'deki adımları hiç bilmeyen biri gibi, **boş bir klasöre** ve **boş bir veritabanına** sıfırdan uygulamak; takılınan her yeri düzeltmek.

## 1. Nasıl yapıldı?

| Adım | Komut | Sonuç |
|---|---|---|
| Depoyu yeni klasöre klonla | `git clone … temiz` | ✔ |
| Boş veritabanı | `CREATE DATABASE belgematik_temiz` | ✔ |
| Ayar dosyası | `copy .env.example .env` (henüz düzenlemeden) | ⚠ bkz. H14-1 |
| Kontrol | `python manage.py ortam-kontrol` | ✘ Veritabanı (şifre örnek değerde) → beklenen |
| `.env` düzenle | `DATABASE_URL`, `SECRET_KEY` | ✔ |
| Kontrol | `ortam-kontrol` | ✘ "9 migration uygulanmamış" → doğru uyarı |
| Şema + örnek veri | `python manage.py migrate` → `seed` | ✔ 9 migration, örnek veri |
| Kontrol | `ortam-kontrol` | ✔ **HAZIR** (OCR.space / Gemini anahtarı yok: ⚠ isteğe bağlı) |
| Testler | `python -m pytest -q` | ✔ 252 passed |
| Sunucu | `python run.py` → `/api/saglik`, `/api/hazir` | ✔ 200, `"hazir": true` |
| Frontend | yeni klasör, `.env.example` → `.env`, derleme | ✔ |

Ek olarak **GitHub Actions** her push'ta bunu zaten otomatik yapıyor: sıfır bir Linux makinede PostgreSQL + Tesseract kurulur, `pip install`, `migrate`, `seed`, bütün testler. Actions yeşilse "başka bir bilgisayarda da kuruluyor" demektir.

## 2. Bulunan ve düzeltilen sorunlar

| No | Sorun | Etkisi | Düzeltme |
|---|---|---|---|
| H14-1 | `.env.example` kopyalanıp `SECRET_KEY` değiştirilmezse örnek metin (36 karakter) anahtar olarak kullanılıyordu; uzunluk kontrolünden de geçiyordu | Herkes aynı anahtarla sahte token üretebilirdi | Örnek metin tanınıyor: `ortam-kontrol` ✘ gösterir, canlıda uygulama başlamaz. Regresyon testi: `test_regresyon_H14_1_…` |
| H14-2 | README kurulumunda `SECRET_KEY` üretme adımı yoktu (sadece "şifreyi düzenleyin" diyordu) | H14-1'e yol açıyordu | README'ye anahtar üretme komutu ve `ortam-kontrol` adımı eklendi |
| H14-3 | Backend README eskimişti: "99 test", API tablosunda düzeltme/onay/rapor uçları yok, yol haritasında biten "Düzeltme" ⏳ görünüyordu | Okuyan yanlış bilgi alıyordu | README yeniden yazıldı; bütün uçlar ayrı belgede: `docs/api.md` |
| H14-4 | Frontend README "v0.7.0" diyordu; Rapor sayfası, yeni bileşenler yoktu | Aynı | Frontend README güncellendi |
| H14-5 | Hata olursa `migrate` unutulduğunu anlamak zordu (sadece 500 hatası) | Dağıtımda zaman kaybı | `/api/hazir` ve `ortam-kontrol` eksik migration'ı adıyla söylüyor |

## 3. Sonuç

README'deki adımlar sırayla uygulandığında uygulama **hiçbir ek bilgi gerekmeden** kuruluyor ve `ortam-kontrol` her eksikte ne yapılacağını söylüyor.
