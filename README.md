# Belgematik – Backend (API)

**Fiş, fatura ve kartvizit fotoğraflarından yapılandırılmış veri (JSON / tablo) çıkaran uygulamanın backend'i.**

KOBİ'ler ve muhasebeciler her ay yüzlerce belgeyi elle sisteme giriyor. Bu hem yorucu hem de hataya açık.
Belgematik belgenin fotoğrafını alır, OCR ve yapay zekâ ile alanları (firma, vergi no, tarih, KDV, toplam…)
çıkarır, kurallarla doğrular; kullanıcı düzeltip onaylar. Sonuç API'den JSON olarak, kalite raporu Excel uyumlu CSV olarak alınır.

> Proje iki ayrı depodan oluşur:
> - **belgematik-backend** (bu depo): Python + Flask API, iş kuralları, veritabanı
> - **[belgematik-frontend](https://github.com/hasankamiloglu/belgematik-frontend)**: React arayüzü
>
> Durum: **v1.1.0 – Canlıya alma** (final sürüm v1.0.0 + Render) · Canlı adres: _kurulumdan sonra buraya yazılacak_ · Sürüm notları: [CHANGELOG.md](CHANGELOG.md)
> **Final raporu:** [docs/final-rapor.md](docs/final-rapor.md) · **Demo senaryosu:** [docs/demo-senaryosu.md](docs/demo-senaryosu.md)
> Her `git push`ta 272 otomatik test GitHub Actions'ta temiz bir makinede çalışır (**Actions** sekmesi).

## Belgeler

| Belge | İçerik |
|---|---|
| [docs/final-rapor.md](docs/final-rapor.md) | **Final raporu:** sayılar, mimari kararların artı/eksileri, yapay zekâ kullanımı, ölçeklendirme, sınırlamalar |
| [docs/demo-senaryosu.md](docs/demo-senaryosu.md) | Savunma demosu: adım adım, süreli, yedek planlı |
| [docs/teknik-dokuman.md](docs/teknik-dokuman.md) | **Mimari, modüller, bir belgenin yolculuğu**, veri modeli, kesişen konular |
| [docs/api.md](docs/api.md) | **Bütün API uçları**: gövde, parametre, cevap, hata kodları |
| [docs/dagitim.md](docs/dagitim.md) | Ortam değişkenleri, canlı ortam kontrolleri, Render + Vercel planı, olası sorunlar |
| [docs/kurulum-kontrolu.md](docs/kurulum-kontrolu.md) | Temiz ortamda kurulum denemesi ve bulunan sorunlar |
| [docs/kurulum-windows.md](docs/kurulum-windows.md) | Python, Git, Tesseract, PostgreSQL, Node.js kurulumu (adım adım) |
| [docs/test-raporu.md](docs/test-raporu.md) | Test piramidi, senaryolar, kapsam, hata listesi |
| [docs/guvenlik-notu.md](docs/guvenlik-notu.md) | Parola, token, yetki, gizli bilgiler, KVKK |
| [docs/guvenlik-denetimi.md](docs/guvenlik-denetimi.md) | **20 maddelik güvenlik denetimi**: her madde, durumu ve kanıtı |
| [docs/kapasite.md](docs/kapasite.md) | Yük kapasitesi: ölçümler, plan başına kaç kullanıcı |
| [docs/haftalik/](docs/haftalik/) | Haftalık raporlar ve sözlü sınav cevapları |
| [CHANGELOG.md](CHANGELOG.md) · [docs/ai-kullanim-gunlugu.md](docs/ai-kullanim-gunlugu.md) | Sürüm notları · Yapay zekâ kullanım günlüğü |

Modüle özel belgeler: [veritabani](docs/veritabani.md) · [veri-modeli](docs/veri-modeli.md) · [on-isleme](docs/on-isleme.md) · [alan-esleme](docs/alan-esleme.md) · [harici-api](docs/harici-api.md) · [yapay-zeka](docs/yapay-zeka.md) · [duzeltme](docs/duzeltme.md) · [rapor](docs/rapor.md)

## API özeti

| Grup | Uçlar |
|---|---|
| Sistem | `GET /api/saglik` · `GET /api/hazir` · `GET /api/moduller` |
| Kimlik | `POST /api/auth/kayit` · `POST /api/auth/giris` · `GET /api/auth/ben` 🔒 · `POST /api/auth/cikis` 🔒 |
| Yönetici 👑 | `GET /api/yonetici/kullanicilar` · `GET /api/yonetici/api-cagrilari` |
| Belgeler 🔒 | `POST/GET /api/belgeler` · `GET/DELETE /api/belgeler/<id>` · `GET /api/belgeler/<id>/gorsel` |
| Çıkarım 🔒 | `GET/POST /api/semalar` · `DELETE /api/semalar/<id>` · `POST /api/belgeler/<id>/isle` · `GET /api/belgeler/<id>/cikarim` |
| Düzeltme / onay 🔒 | `PATCH …/cikarim/alanlar/<alan_id>` · `POST …/cikarim/onayla` · `POST …/cikarim/onayi-kaldir` · `GET …/cikarim/gecmis` |
| Rapor 🔒 | `GET /api/rapor/kalite` · `GET /api/rapor/kalite.csv` |

🔒 = `Authorization: Bearer <token>` gerekir · 👑 = sadece yönetici · Ayrıntılar: **[docs/api.md](docs/api.md)**

## Özellikler (yol haritası)

| Modül | Açıklama | Durum |
|---|---|---|
| Proje iskeleti | Katmanlı mimari, API, CORS, testler | ✅ Hafta 3 |
| Veritabanı | PostgreSQL tabloları, kısıtlar, indeksler, CRUD | ✅ Hafta 4 |
| Kimlik doğrulama | Kayıt/giriş, parola hash, JWT, rol tabanlı erişim | ✅ Hafta 5 |
| Fotoğraf yükleme | PNG / JPG / PDF yükleme, kalite ölçümü, ön işleme | ✅ Hafta 6 |
| OCR | Tesseract (bilgisayarda) · OCR.space (harici REST API) | ✅ Hafta 7 (Tesseract) · ✅ Hafta 9 (API) |
| Alan eşleme ve doğrulama | Şema tanımı, anahtar kelime eşleme, VKN/KDV kuralları | ✅ Hafta 7 |
| Ara sürüm v0.7.0 | Uçtan uca entegrasyon testi, hata düzeltmeleri, GitHub Actions | ✅ Hafta 8 |
| Harici API | OCR.space, hata yönetimi, hız sınırı, yedek motor, çağrı günlüğü | ✅ Hafta 9 |
| Yapay zekâ | Gemini ile JSON çıkarım, istem tasarımı, çıktı doğrulama, düşük güven işareti | ✅ Hafta 10 |
| Düzeltme arayüzü | Alan düzeltme (doğrulamalı), onay akışı, kilit, düzeltme geçmişi | ✅ Hafta 11 |
| Kalite raporu | Doğruluk metrikleri, grafikler, CSV dışa aktarma, uyarılar | ✅ Hafta 12 |
| Test ve hata ayıklama | Test piramidi, sınır durumları, kapsam, hata listesi | ✅ Hafta 13 |
| Dokümantasyon ve dağıtım hazırlığı | Teknik doküman, API belgesi, erişilebilirlik, canlı ortam kontrolleri, Dockerfile | ✅ Hafta 14 |
| **Final sürüm** | Uçtan uca final senaryo testi, final raporu, demo ve sunum | ✅ Hafta 15 · `v1.0.0` |
| Dışa aktarma | Belge verisini Excel / JSON olarak indirme (rapor CSV'si hazır) | ⏳ |

## Teknolojiler

Python 3.12 · Flask · PostgreSQL (psycopg, saf SQL + migration) · PyJWT · Pillow · Tesseract OCR (pytesseract) · OCR.space API · Google Gemini · pytest + pytest-cov · gunicorn · Docker · GitHub Actions

## Mimari

![Mimari şema](docs/mimari-sema.png)

Backend **3 katmanlı mimari** ile geliştirilmektedir. Modüllerin ayrıntılı açıklaması ve bir belgenin baştan sona yolculuğu: **[docs/teknik-dokuman.md](docs/teknik-dokuman.md)**

```
app/
├── api/            # 1) SUNUM katmanı : API uçları, JSON cevaplar
├── services/       # 2) İŞ katmanı    : OCR, alan eşleme, doğrulama, dışa aktarma
│   ├── auth/           # parola hash, JWT, giriş akışı (Hafta 5)
│   ├── preprocessing/  # görsel doğrulama, kalite, ön işleme (Hafta 6)
│   ├── belge_servisi.py# yükleme iş kuralları: kredi, sahiplik, tekrar (Hafta 6)
│   ├── ocr/            # Tesseract (Hafta 7) + harici OCR API, motor seçici (Hafta 9)
│   ├── ai/             # yapay zekâ: istem, Gemini istemcisi, çıktı doğrulama (Hafta 10)
│   ├── extraction/     # alan eşleme (Hafta 7)
│   ├── validation/     # alan + iş kuralı doğrulama, VKN/TCKN (Hafta 7)
│   ├── cikarim_servisi.py # işleme akışı: OCR -> eşleme -> doğrulama -> kayıt
│   ├── duzeltme_servisi.py# düzeltme, onay kilidi, geçmiş (Hafta 11)
│   ├── rapor_servisi.py   # kalite raporu, metrikler, CSV (Hafta 12)
│   └── sistem_servisi.py  # ortam / hazırlık kontrolleri (Hafta 14)
└── data/           # 3) VERİ katmanı  : Veritabanı modelleri ve veri erişimi
    ├── db.py           # bağlantı
    ├── migrate.py      # migration aracı
    └── repositories/   # CRUD (saf SQL)
```

## Veri modeli (ER diyagramı)

![ER diyagramı](docs/er-diyagrami.png)

Tabloların ve ilişkilerin açıklaması: [docs/veri-modeli.md](docs/veri-modeli.md) · Veritabanı ayrıntıları: [docs/veritabani.md](docs/veritabani.md)

## Kurulum (Windows)

**Gerekenler:** Python 3.12+, Git, PostgreSQL 16, Tesseract OCR (Türkçe dil paketiyle). Kurulumları adım adım: [docs/kurulum-windows.md](docs/kurulum-windows.md)

1. pgAdmin'de `belgematik` adında **boş** bir veritabanı oluşturun.
2. Projeyi indirip kurun:

```powershell
git clone https://github.com/hasankamiloglu/belgematik-backend.git
cd belgematik-backend
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

3. `.env` dosyasını açıp iki satırı düzenleyin:
   - `DATABASE_URL` → `sifreniz` yerine PostgreSQL şifreniz
   - `SECRET_KEY` → şu komutun çıktısı: `python -c "import secrets; print(secrets.token_hex(32))"`
4. Kontrol edin, tabloları ve örnek veriyi kurun, çalıştırın:

```powershell
python manage.py ortam-kontrol   # ne eksikse ✘ ile söyler
python manage.py migrate         # tabloları oluşturur
python manage.py seed            # sentetik örnek veri
python manage.py ortam-kontrol   # "Sonuç: HAZIR ✔" görmelisiniz
python run.py
```

5. Tarayıcıda: http://127.0.0.1:5000/api/saglik ve http://127.0.0.1:5000/api/hazir (`"hazir": true`)
6. Ekranlar için frontend'i de çalıştırın: [belgematik-frontend](https://github.com/hasankamiloglu/belgematik-frontend)

**Örnek hesaplar** (sadece geliştirme, parola `Deneme123`): `yonetici@ornek.test` (yönetici), `bireysel@ornek.test`, `kobi@ornek.test`, `muhasebeci@ornek.test`. Bir hesabı yönetici yapmak için: `python manage.py yonetici EMAIL`

**İsteğe bağlı:** Harici OCR (OCR.space) → [docs/harici-api.md](docs/harici-api.md) · Yapay zekâ (Gemini) → [docs/yapay-zeka.md](docs/yapay-zeka.md). Anahtarlar sadece `.env`'ye yazılır.

### Komutlar

| Komut | Ne yapar? |
|---|---|
| `python manage.py ortam-kontrol` | Kurulum hazır mı? (.env, veritabanı, şema, Tesseract, anahtarlar) |
| `python manage.py migrate` / `seed` | Şema / örnek veri |
| `python manage.py ocr-kontrol` · `ocr-api-kontrol` · `ai-kontrol` | Tesseract · OCR.space · Gemini çalışıyor mu? |
| `python manage.py ornek-rapor` | Rapor için sentetik fişler üretip işler |
| `python -m pytest -q` | Bütün testler (`-m birim`, `-m entegrasyon`, `-m uctan_uca`) |
| `python -m pytest --cov=app` | Test kapsamı |

### Sık karşılaşılan sorunlar

| Belirti | Çözüm |
|---|---|
| `DATABASE_URL tanımlı değil` | `.env` dosyası yok: `copy .env.example .env` |
| `password authentication failed` | `.env`'deki PostgreSQL şifresi yanlış |
| `column … does not exist` | `python manage.py migrate` çalıştırılmadı |
| İşlemede "OCR yapılamadı" | Tesseract kurulu değil: `python manage.py ocr-kontrol` |
| Frontend'de "Sunucuya ulaşılamadı" | Backend çalışmıyor veya `CORS_ORIGINS` yanlış |

**Canlıya alma:** [docs/dagitim.md](docs/dagitim.md): Render, tek adres (`render.yaml` + `Dockerfile`). Yerelde yeni sürüme geçince bir kez `python manage.py migrate` (migration 010: sistem şemaları).

## Klasör yapısı

```
belgematik-backend/
├── app/               # Uygulama kodu (3 katman)
├── db/                # SQL: migrations/ (şema), seed/ (örnek veri), sorgular/
├── tests/             # Otomatik testler (birim + API + uçtan uca)
├── .github/workflows/ # GitHub Actions: her push'ta testler
├── uploads/           # Yüklenen belgeler: uploads/<kullanici_id>/ (Git'e gitmez)
├── docs/              # Diyagramlar, kurulum ve haftalık raporlar
├── config.py          # Ortam ayarları (geliştirme / test / canlı) ve CORS
├── run.py             # Geliştirme sunucusu (python run.py)
├── wsgi.py            # Canlı sunucu giriş noktası (gunicorn wsgi:app)
├── Dockerfile         # Canlı ortam: Python + Tesseract + gunicorn
├── manage.py          # Komutlar: migrate, seed, ortam-kontrol, yonetici, ocr-kontrol, ai-kontrol, ornek-rapor …
├── requirements.txt   # Python kütüphaneleri
├── CHANGELOG.md       # Sürüm notları
├── .env.example       # Örnek gizli ayar dosyası
└── .gitignore         # Git'e gönderilmeyecek dosyalar
```

## Lisans

Bu proje Bilgisayar Uygulamaları I dersi kapsamında geliştirilmektedir.
