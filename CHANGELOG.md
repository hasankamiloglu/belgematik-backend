# Değişiklik Günlüğü (CHANGELOG) – belgematik-backend

Sürüm numaraları **Anlamsal Sürümleme (Semantic Versioning)** kuralına uyar: `MAJOR.MINOR.PATCH`

| Parça | Ne zaman artar? | Örnek |
|---|---|---|
| MAJOR | Eski kullanımı bozan büyük değişiklik (API değişti) | 1.0.0 → 2.0.0 |
| MINOR | Geriye uyumlu **yeni özellik** | 0.6.0 → 0.7.0 |
| PATCH | Sadece **hata düzeltmesi** | 0.7.0 → 0.7.1 |

`0.x` sürümleri "geliştirme aşamasında" demektir. İlk kararlı (canlıya hazır) sürüm `1.0.0` olacak.
Her sürüm GitHub'da bir **etiketle (tag)** işaretlenir: `git tag -a v0.7.0`.

---

## [1.1.0] – Canlıya alma 🏷️ `v1.1.0`
### Eklendi
- **Tek adres:** canlıda backend, derlenmiş React ekranlarını da kendisi sunar (`FRONTEND_KLASORU`). Site `/`, API `/api`: CORS ve adres ayarı gerekmez
- `Dockerfile` iki aşamalı: frontend GitHub'dan indirilip derlenir + Python, Tesseract (Türkçe), gunicorn (1 işçi, 4 iş parçacığı)
- `render.yaml` (Render Blueprint): PostgreSQL + web servisi tek tıkla; `SECRET_KEY` Render'da üretilir, anahtarlar kurulumda girilir
- Migration 010: sistem şemaları (fis, fatura, kartvizit) artık migration ile geliyor; canlıda seed (bilinen parolalı örnek hesaplar) gerekmez
- 6 yeni test (tek adresten sunma, klasör dışına çıkma engeli, JSON 404, migration 010'un tekrar çalıştırılabilmesi)
### Güvenlik denetimi (20 madde, `docs/guvenlik-denetimi.md`)
- **Hız sınırı** (`app/api/hiz_siniri.py`): kayıt 5/saat/IP, giriş 20/dk/IP, yükleme 20/dk, işleme 15/dk, düzeltme 120/dk, rapor 30/dk → 429 + Retry-After; Render arkasında doğru IP için ProxyFix
- **Güvenlik başlıkları:** Content-Security-Policy, nosniff, X-Frame-Options, Referrer-Policy, Permissions-Policy, HSTS (canlıda)
- Beklenmeyen hatada ayrıntısız JSON 500 (stack trace sadece sunucu günlüğünde)
- **Zayıf parola:** yaygın parolalar listesi, en az 4 farklı karakter, parola e-postadaki adı içeremez
- CSV'de Excel formül enjeksiyonu koruması
- Bağımlılık alt sınırları güvenlik düzeltmeli sürümlere çekildi (Flask ≥3.1.1, Pillow ≥11.3, requests ≥2.32.4, PyJWT ≥2.10.1); GitHub Dependabot uyarıları açılacak (depo ayarı)
- `docs/kapasite.md`: ölçülen süreler ve Render planlarına göre kaç kullanıcı kaldırır
- 13 yeni güvenlik testi. Toplam **272 test**
### Değişti
- `docs/dagitim.md`: plan yerine gerçek canlıya alma adımları ve ücretsiz planın sınırları
- Frontend aynı adresten sunuluyorsa CORS uyarısı verilmez

## [1.0.0] – Hafta 15 · FİNAL SÜRÜM 🏷️ `v1.0.0`
Final entegrasyon ve savunma hazırlığı. Bilinçli olarak **yeni özellik eklenmedi**; sadece doğrulama, belgeler ve provada bulunan küçük düzeltmeler.
### Eklendi
- `test_final_tum_moduller_tek_senaryoda`: bütün modüller tek uçtan uca senaryoda (hazırlık → kayıt → yükleme → çıkarım → negatif tutar reddi → düzeltme → yetki → onay/kilit → rapor → CSV → çıkış). Toplam **253 test**
- `docs/final-rapor.md`: sayılar, modül durumu, mimari kararların artı/eksileri, yapay zekâ kullanımı, ölçeklendirme, bilinen sınırlamalar, "yeniden yapsam", sürüm geçmişi
- `docs/demo-senaryosu.md` (süreli demo + prova listesi + yedek plan), `docs/demo/` sentetik demo fişleri, `docs/haftalik/hafta-15.md`
### Değişti
- Sürüm 1.0.0; README durum satırı ve belge listesi; teknik doküman ve API belgesi v1.0.0
- README'deki "Excel / CSV / JSON olarak verir" ifadesi gerçeğe göre düzeltildi (H15-2)

## [0.13.0] – Hafta 14 · Dokümantasyon, arayüz iyileştirme ve dağıtım hazırlığı 🏷️ `v0.13.0`
### Eklendi
- **Belgeler:** `docs/teknik-dokuman.md` (mimari, modüller, belgenin yolculuğu), `docs/api.md` (bütün uçlar, hata kodları), `docs/dagitim.md` (ortam değişkenleri, Render + Vercel planı, olası sorunlar), `docs/kurulum-kontrolu.md` (temiz ortam denemesi)
- `python manage.py ortam-kontrol`: .env, veritabanı, migration, Tesseract, anahtarlar, yükleme klasörü → ✔ / ⚠ / ✘
- `GET /api/hazir`: veritabanı bağlı ve şema güncel mi? (200 / 503; şifre bilgisi döndürmez)
- Canlı ortam kontrolleri (`config.canli_ayar_sorunlari`): zayıf/örnek `SECRET_KEY`, eksik `DATABASE_URL`, açık `DEBUG` → uygulama başlamaz; CORS uyarıları
- `wsgi.py` + `gunicorn` (canlı sunucu), `Dockerfile` (Python + Tesseract + Türkçe dil paketi), `.dockerignore`
- `YUKLEME_KLASORU` ortam değişkeni; `tests/test_dagitim.py` (20 test). Toplam **252 test**
### Değişti
- README yeniden yazıldı: belge listesi, API özeti, `SECRET_KEY` üretme adımı, komutlar, sık sorunlar
- Yanlış yazılmış `FLASK_ENV` (ör. `prod`) artık hata verir; `CORS_ORIGINS` sondaki `/` ve boşlukları yok sayar
### Düzeltildi
- **H14-1** `.env.example`'daki örnek `SECRET_KEY` değiştirilmeden kullanılabiliyordu (temiz kurulum denemesinde bulundu)
- **H14-2…4** README'ler eskimişti (test sayısı, eksik uçlar, sürüm)

## [0.12.0] – Hafta 13 · Test ve hata ayıklama 🏷️ `v0.12.0`
### Eklendi
- `tests/test_sinir_durumlari.py`: para/tarih/VKN/KDV sınırları, kilitlenme sınırı, süresi dolmuş token, büyük id
- Test piramidi işaretleri: `python -m pytest -m birim | entegrasyon | uctan_uca` (`tests/conftest.py`)
- `pytest-cov` (test kapsamı), `docs/test-raporu.md` (piramit, senaryolar, kapsam, hata listesi, adım adım ayıklama)
### Düzeltildi
- **H13-1** `-5,00` girilince 5,00 olarak kaydediliyordu → "Tutar negatif olamaz" (öğrenci tarafından ayıklandı)
- **H13-2** `15,5` (virgüllü tek haneli kuruş) reddediliyordu
- **H13-3** `250 TL` (kuruşsuz + para birimi) reddediliyordu
- **H13-4** Rapor `sema_id` çok büyükse 500 hatası veriyordu → 400

## [0.11.0] – Hafta 12 · Çıkarım kalitesi raporu 🏷️ `v0.11.0`
### Eklendi
- **Rapor:** `GET /api/rapor/kalite` — alan/belge doğruluğu, onay oranı, alan bazında doğruluk ve bulunamama, güven kalibrasyonu, yöntem karşılaştırması, günlük işlenen/onaylanan; her oranda örnek sayısı (n) ve "az veri" işareti
- **Dışa aktarma:** `GET /api/rapor/kalite.csv` (`;` ayırıcı, `,` ondalık, BOM → Türkçe Excel)
- **Bildirimler:** düşük doğruluklu alan, 7 günden eski bekleyen kayıt, iyimser güven skoru, onaylı kayıt yok
- Süzgeçler: tarih aralığı (varsayılan son 30 gün, en fazla 1 yıl), şema, `kapsam=tum` (sadece yönetici)
- Migration 009: `cikarim_degerleri.ilk_guven` (düzeltmeyle değişmeyen ilk güven)
- `python manage.py ornek-rapor`: gerçek akıştan geçen sentetik fişler (düzeltme + onay dahil)
- `rapor_repo.py`, `rapor_servisi.py`, `api/rapor.py`, `docs/rapor.md`, 17 yeni test

## [0.10.0] – Hafta 11 · Düzeltme arayüzü ve onay 🏷️ `v0.10.0`
### Eklendi
- **Düzeltme:** `PATCH /api/belgeler/<id>/cikarim/alanlar/<alan_id>`. Değer biçimlendirilir (`15,00 TL` → `15.00`), alan kurallarıyla doğrulanır (geçersizse 400, kaydedilmez), geçmişe yazılır, sonra bütün alanlar ve iş kuralları yeniden doğrulanır
- **Onay:** `POST .../cikarim/onayla` (engel varsa 409 + liste), `POST .../cikarim/onayi-kaldir`
- **Düzeltme geçmişi:** `GET .../cikarim/gecmis`; `duzeltme_gecmisi` tablosu (eski/yeni değer, kim, ne zaman)
- Migration 008: `onaylandi` durumu, `onaylayan_id`, `onay_tarihi`, `kontrol_edildi`, `duzeltme_tarihi`, tutarlılık kısıtları
- `duzeltme_servisi.py`, `duzeltme_repo.py` (`FOR UPDATE` kilidi), `validation/onay_kurallari.py`, `docs/duzeltme.md`, 15 yeni test
### Değişti
- Onaylı belge yeniden işlenemez ve silinemez (409)
- Değer biçimlendirme ortak modüle taşındı: `validation/bicim.py` (yapay zekâ çıktısı ve kullanıcı girdisi aynı kodla)
- Hafta 4'teki `deger_duzelt` örneği artık değeri körü körüne "geçerli" işaretlemiyor

## [0.9.0] – Hafta 10 · Yapay zekâ ile yapılandırılmış veri çıkarımı 🏷️ `v0.9.0`
### Eklendi
- **Yapay zekâ yöntemi** (`app/services/ai/`): belge görseli + istem Google Gemini'ye gönderiliyor, alanlar JSON alınıyor
  - `istem.py`: istem ve JSON şeması şemadan üretiliyor; istem sürümü (`v1`) her kayıtta saklanıyor
  - `gemini.py`: REST istemcisi; anahtar `.env` → `AI_API_ANAHTARI` (HTTP başlığında); zaman aşımı, 3 deneme, hız sınırı; güvenlik engeli / boş / yarım cevap yönetimi
  - `cikti_dogrulama.py`: JSON, yapı, tip, biçim kontrolü; değerin OCR metninde olup olmadığı (uydurma kontrolü); düşük güven işareti
  - Bozuk/boş çıktıda veya serviste hata olursa **kural tabanlı eşleyiciye** otomatik dönüş
- `POST /api/belgeler/<id>/isle` gövdesinde `"yontem": "kural" | "yapay_zeka"` (varsayılan kural)
- Migration 007: `cikarim_yontemi`, `ai_model`, `istem_surumu`, `ai_ham_cikti`, `ai_notu`; alanlarda `dusuk_guven`, `kaynak_notu`
- `python manage.py ai-kontrol`, `docs/yapay-zeka.md`, 31 yeni test (sahte cevaplarla)
### Değişti
- Düşük güvenli (0.40 altı) alan varsa belge `dogrulandi` değil `bekliyor` kalıyor (iki yöntem için de)
- Testlerden sonra sahte API çağrıları günlükten temizleniyor

## [0.8.0] – Hafta 9 · Harici OCR API entegrasyonu 🏷️ `v0.8.0`
### Eklendi
- **Harici OCR servisi (OCR.space REST API):** `app/services/ocr/harici_api.py`
  - API anahtarı yalnızca `.env` → `OCR_API_ANAHTARI` (koda, depoya, loglara ve veritabanına yazılmaz; ekranda maskeli)
  - Zaman aşımı (bağlanma 5 sn, cevap 30 sn), geçici hatalarda 3 deneme + üstel geri çekilme (1 sn, 2 sn)
  - Hata türleri: anahtar yok, kimlik (401/403), hız sınırı (429), zaman aşımı, bağlantı, sunucu (5xx), bozuk cevap, dosya
  - Kendi hız sınırımız: dakikada en fazla 10 çağrı (kayan pencere); görsel 1 MB altına sıkıştırılıyor
- **Motor seçici** (`motor_secici.py`): `OCR_MOTORU=otomatik | api | tesseract`; API hata verirse Tesseract yedek olarak devreye girer
- **API çağrı günlüğü:** `api_cagrilari` tablosu, `GET /api/yonetici/api-cagrilari` (sadece yönetici)
- `python manage.py ocr-api-kontrol`: anahtarı örnek fişle dener
- Migration 006, 28 yeni test (sahte HTTP cevaplarıyla, internete çıkmadan) · `requests` kütüphanesi
### Değişti
- Çıkarım sonucunda `ocr_notu` (yedek motora geçildiyse nedeni); `ocr_motoru` artık `ocr_space` olabilir
- Sürüm testi sabit sayı yerine `CHANGELOG.md`'deki son sürümle karşılaştırıyor

## [0.7.0] – Hafta 8 · Ara sürüm (vize) 🏷️ `v0.7.0`
### Eklendi
- Uçtan uca entegrasyon testi: kayıt → giriş → yükleme → OCR → eşleme → doğrulama → yönetici → çıkış (`tests/test_uctan_uca.py`)
- GitHub Actions: her `git push`ta PostgreSQL + Tesseract kurup tüm testleri çalıştırır (`.github/workflows/testler.yml`)
- Yapay zekâ kullanım günlüğü, ara sürüm ilerleme raporu, demo senaryosu (`docs/`)
### Düzeltildi
- `manage.py seed` belgeleri silerken `uploads/` altındaki dosyalar diskte kalıyordu → artık temizleniyor
- (Hafta 7 sonrası) Kullanımdaki şema silinmek istenince 409 yerine 500 hatası → `RestrictViolation` yakalanıyor
- (Hafta 7 sonrası) Türkçe OCR modeli `%20` yazısını `420` okuyordu → dil sırası `eng+tur`, eşleyici `420`'yi tolere ediyor
- (Hafta 6 sonrası) Windows'ta görsel gösterilirken belge silinince "dosya kullanımda" hatası → dosya belleğe okunup kapatılıyor

## [0.6.0] – Hafta 7 · OCR, alan eşleme ve doğrulama
- Tesseract OCR, şema tanımı (`/api/semalar`), anahtar kelime/kalıp/konum ile alan eşleme
- Alan kuralları (zorunlu, tip, regex, VKN/TCKN kontrol hanesi) + iş kuralları (KDV hesabı, matrah + KDV = toplam)
- Migration 005

## [0.5.0] – Hafta 6 · Fotoğraf yükleme ve ön işleme
- Yükleme API'si, kalite ölçümü (bulanıklık, karanlık, kontrast), ön işleme (EXIF yön, gri, küçültme, kontrast, keskinleştirme)
- Kredi, tekrar yükleme yasağı (SHA-256), sahiplik kuralları · Migration 004

## [0.4.0] – Hafta 5 · Kimlik doğrulama
- Kayıt/giriş, PBKDF2 parola hash + tuz, JWT (60 dk), rol tabanlı erişim, hesap kilitleme · Migration 003

## [0.3.0] – Hafta 4 · Veritabanı
- PostgreSQL, 7 tablo, kısıtlar, indeksler, migration aracı, CRUD repository'leri, örnek veri

## [0.2.0] – Hafta 3 · Proje iskeleti
- Flask uygulama fabrikası, 3 katmanlı mimari, API + CORS, frontend/backend ayrı depolar
