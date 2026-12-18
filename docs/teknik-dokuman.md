# Teknik Doküman – Belgematik (v0.13.0)

Bu belge projeyi hiç görmemiş bir geliştiricinin **"nerede ne var, bir istek nasıl işleniyor?"** sorularına cevap vermesi için yazıldı.
Kurulum için: [README.md](../README.md) · Bütün API uçları: [api.md](api.md) · Canlıya alma: [dagitim.md](dagitim.md)

## 1. Genel bakış

Belgematik, fiş / fatura / kartvizit **fotoğrafından** alanları (firma, vergi no, tarih, KDV, toplam…) okuyup **yapılandırılmış veri** (JSON / CSV) üretir. Kullanıcı sonucu düzeltir ve onaylar; onaylı kayıtlardan doğruluk raporu çıkar.

```
 Tarayıcı (React)  ──HTTP/JSON──▶  Flask API  ──▶  İş katmanı  ──▶  Veri katmanı ──▶ PostgreSQL
  belgematik-frontend              app/api/        app/services/     app/data/
                                                     │
                                                     ├─▶ Tesseract OCR (bilgisayarda kurulu program)
                                                     ├─▶ OCR.space (harici REST API, isteğe bağlı)
                                                     └─▶ Google Gemini (yapay zekâ, isteğe bağlı)
```

| Depo | Teknoloji | Görev |
|---|---|---|
| `belgematik-backend` | Python 3.12, Flask 3, psycopg 3 (saf SQL), PyJWT, Pillow, pytesseract, requests | API, iş kuralları, veritabanı |
| `belgematik-frontend` | React 19, Vite 6, saf CSS, `fetch` | Ekranlar; bütün kontroller backend'de tekrar yapılır |

## 2. Katmanlı mimari ve kurallar

| Katman | Klasör | Ne yapar? | Ne YAPMAZ? |
|---|---|---|---|
| Sunum | `app/api/` | Adres (URL) tanımı, isteği okumak, yetki kontrolü (`@giris_gerekli`), servis hatasını HTTP koduna çevirmek | İş kuralı, SQL |
| İş | `app/services/` | Bütün kurallar: doğrulama, OCR seçimi, onay şartları, rapor hesabı | `request` / HTTP bilmez → testte doğrudan çağrılabilir |
| Veri | `app/data/` | Bağlantı, migration, saf SQL sorguları (`repositories/`) | Kural |

**Kural:** her katman sadece bir altındakiyle konuşur (API → İş → Veri). Servis bir sorun bulursa kendi hata sınıfını fırlatır (`BelgeHatasi("...", 404)`), API katmanındaki `errorhandler` bunu `{"hata": ...}` JSON'una çevirir. Böylece hata mesajları tek biçimdedir.

## 3. Modüller

| Modül | Dosyalar | Sorumluluk | Hafta |
|---|---|---|---|
| Uygulama kurulumu | `app/__init__.py`, `config.py`, `run.py`, `wsgi.py` | Application factory, ortam ayarları, CORS, canlı ortam kontrolleri | 3, 14 |
| Veritabanı | `app/data/db.py`, `migrate.py`, `db/migrations/001…009` | Bağlantı (`dict_row`, autocommit), numaralı şema değişiklikleri | 4 |
| Kimlik | `services/auth/` (`parola.py` PBKDF2, `token.py` JWT, `kimlik_servisi.py`), `api/kimlik.py`, `api/yetki.py` | Kayıt, giriş, 5 hatada 15 dk kilit, token sürümü ile çıkış, rol kontrolü | 5 |
| Yükleme ve ön işleme | `services/belge_servisi.py`, `services/preprocessing/goruntu.py`, `api/belgeler.py` | Tür/boyut kontrolü, aynı dosyayı tekrar yüklemeyi engelleme (SHA-256), aylık kredi, kalite puanı, gri ton/kontrast/döndürme | 6 |
| OCR | `services/ocr/tesseract.py`, `harici_api.py`, `motor_secici.py` | Tesseract veya OCR.space; hata olursa yedek motor; dakika sınırı; çağrı günlüğü (`api_cagrilari`) | 7, 9 |
| Alan eşleme | `services/extraction/eslestirici.py`, `metin_araclari.py` | OCR metninden anahtar kelimeyle alan bulma; para/tarih çözümleme | 7 |
| Yapay zekâ | `services/ai/istem.py`, `gemini.py`, `cikti_dogrulama.py`, `yapay_zeka_cikarici.py` | Sürümlü istem, JSON şemalı cevap, çıktıyı OCR metnine karşı doğrulama, düşük güven işareti | 10 |
| Doğrulama | `services/validation/bicim.py`, `dogrulayici.py`, `kimlik_no.py`, `onay_kurallari.py` | Biçim (para, tarih, KDV), VKN/TCKN algoritması, iş kuralları (KDV = toplam × oran …), onay şartları | 7, 11, 13 |
| Çıkarım akışı | `services/cikarim_servisi.py`, `api/cikarim.py` | OCR → eşleme/yapay zekâ → doğrulama → kayıt | 7, 10 |
| Düzeltme ve onay | `services/duzeltme_servisi.py`, `duzeltme_repo.py` | Alan düzeltme (doğrulamalı), onay kilidi, düzeltme geçmişi | 11 |
| Rapor | `services/rapor_servisi.py`, `rapor_repo.py`, `api/rapor.py` | Doğruluk metrikleri, güven kalibrasyonu, günlük seri, uyarılar, CSV | 12 |
| Sistem | `services/sistem_servisi.py`, `manage.py ortam-kontrol`, `/api/hazir` | Kurulum/hazırlık kontrolü | 14 |

## 4. Bir belgenin yolculuğu (ana akış)

1. **Yükleme** `POST /api/belgeler` → tür ve boyut kontrolü → SHA-256 ile tekrar kontrolü → görsel ön işlenir → belge kaydı ve kredi düşme **tek transaction**'da (ya ikisi ya hiçbiri; kredi sıfırın altına inemez: CHECK kısıtı), `uploads/<kullanici_id>/` altına kaydedilir.
2. **İşleme** `POST /api/belgeler/<id>/isle` → `motor_secici` OCR motorunu seçer → `yontem=kural` ise `eslestirici`, `yapay_zeka` ise Gemini alanları çıkarır → her alan `bicim.py` ile sistem biçimine çevrilir → `dogrulayici` iş kurallarını çalıştırır → `cikarim_kayitlari` + `cikarim_degerleri` tablolarına yazılır.
3. **Düzeltme** `PATCH …/alanlar/<alan_id>` → yeni değer aynı doğrulamadan geçer → eski/yeni değer `duzeltme_gecmisi`'ne yazılır → bütün kurallar yeniden çalışır.
4. **Onay** `POST …/onayla` → `onay_kurallari` (zorunlu alanlar dolu, kural hatası yok, fiş 1 yıldan eski değil) → kayıt kilitlenir; artık düzeltilemez, yeniden işlenemez, silinemez (409).
5. **Rapor** `GET /api/rapor/kalite` → sadece **onaylı** kayıtlar; düzeltilmemiş alan = doğru okunmuş sayılır.

## 5. Veri modeli

10 tablo: `kullanicilar`, `abonelikler`, `giris_denemeleri`, `belgeler`, `semalar`, `sema_alanlari`, `cikarim_kayitlari`, `cikarim_degerleri`, `api_cagrilari`, `duzeltme_gecmisi` (+ migration takibi `schema_migrations`).
Diyagram ve açıklamalar: [veri-modeli.md](veri-modeli.md), [veritabani.md](veritabani.md), `er-diyagrami.png`.

## 6. Kesişen konular

| Konu | Nasıl çözüldü | Ayrıntı |
|---|---|---|
| Gizli bilgiler | Sadece `.env` (Git'e gitmez); kodda ve `.env.example`'da gerçek değer yok | [guvenlik-notu.md](guvenlik-notu.md) |
| Ortamlar | `FLASK_ENV` = development / testing / production; canlıda eksik ayarla başlamaz | [dagitim.md](dagitim.md) |
| Hata yönetimi | Servis hata sınıfları + `errorhandler`; dış servis hatası 503, yedek motor | [harici-api.md](harici-api.md) |
| Kişisel veri (KVKK) | Sadece sentetik örnek veri; kullanıcı sadece kendi belgesini görür; yüklemeler Git'e gitmez | [guvenlik-notu.md](guvenlik-notu.md) |
| Testler | 252 test: birim / entegrasyon / uçtan uca; her push'ta GitHub Actions | [test-raporu.md](test-raporu.md) |
| Yapay zekâ şeffaflığı | Model, istem sürümü ve ham çıktı kaydedilir ve ekranda gösterilir | [yapay-zeka.md](yapay-zeka.md) |

## 7. Yeni bir özellik eklemek (örnek: yeni bir alan tipi)

1. `db/migrations/010_….sql` yaz → `python manage.py migrate`
2. Kuralı `app/services/validation/bicim.py`'ye ekle, birim testini `tests/test_sinir_durumlari.py`'ye yaz
3. Gerekirse API ucunu `app/api/` altına ekle, [api.md](api.md)'yi güncelle
4. `python -m pytest -q` → hepsi yeşil olmalı; CHANGELOG'a yaz
