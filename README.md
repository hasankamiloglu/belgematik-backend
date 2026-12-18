# Belgematik – Backend (API)

**Fiş, fatura ve kartvizit fotoğraflarından yapılandırılmış veri (JSON / tablo) çıkaran uygulamanın backend'i.**

KOBİ'ler ve muhasebeciler her ay yüzlerce belgeyi elle sisteme giriyor. Bu hem yorucu hem de hataya açık.
Belgematik belgenin fotoğrafını alır, OCR ve yapay zekâ ile alanları (firma, vergi no, tarih, KDV, toplam…)
çıkarır, kurallarla doğrular ve sonucu Excel / CSV / JSON olarak verir.

> Proje iki ayrı depodan oluşur:
> - **belgematik-backend** (bu depo): Python + Flask API, iş kuralları, veritabanı
> - **[belgematik-frontend](https://github.com/hasankamiloglu/belgematik-frontend)**: React arayüzü
>
> Durum: **v0.12.0 – Test ve hata ayıklama (Hafta 13)** 🏷️ Git etiketi `v0.12.0` · Sürüm notları: [CHANGELOG.md](CHANGELOG.md)
> Her `git push`ta 99 otomatik test GitHub Actions'ta çalışır (**Actions** sekmesi).

## API uçları

| Yöntem | Adres | Açıklama |
|---|---|---|
| GET | `/api/` | API hakkında bilgi |
| GET | `/api/saglik` | Sağlık kontrolü (sunucu ayakta mı?) |
| GET | `/api/moduller` | Modüllerin geliştirme durumu |
| POST | `/api/auth/kayit` | Yeni hesap (ad_soyad, email, parola, rol) |
| POST | `/api/auth/giris` | Giriş → JWT token |
| GET | `/api/auth/ben` | Giriş yapan kullanıcı 🔒 |
| POST | `/api/auth/cikis` | Çıkış (token geçersiz olur) 🔒 |
| GET | `/api/yonetici/kullanicilar` | Kullanıcılar + giriş denemeleri 🔒 **sadece yönetici** |
| POST | `/api/belgeler` | Fotoğraf/PDF yükle + ön işle (multipart, alan: `dosya`) 🔒 |
| GET | `/api/belgeler` | Kendi belgelerim + kalan kredi 🔒 |
| GET | `/api/belgeler/<id>` | Tek belge (sadece sahibi) 🔒 |
| GET | `/api/belgeler/<id>/gorsel?tur=orijinal\|islenmis\|kucuk` | Görsel dosyası 🔒 |
| DELETE | `/api/belgeler/<id>` | Belgeyi ve dosyalarını sil 🔒 |
| POST | `/api/belgeler/<id>/isle` | OCR + alan eşleme + doğrulama (gövde: `{"sema_id": 1}`) 🔒 |
| GET | `/api/belgeler/<id>/cikarim` | Son çıkarım sonucu: alanlar, güven, kurallar 🔒 |
| GET | `/api/semalar` | Kullanabileceğim şemalar (sistem + kendi) 🔒 |
| POST | `/api/semalar` | Kendi şemamı tanımla 🔒 |
| DELETE | `/api/semalar/<id>` | Kendi şemamı sil (kullanımdaysa 409) 🔒 |

🔒 = `Authorization: Bearer <token>` başlığı gerekir. Güvenlik ayrıntıları: [docs/guvenlik-notu.md](docs/guvenlik-notu.md) · Yükleme/ön işleme: [docs/on-isleme.md](docs/on-isleme.md) · Alan eşleme/doğrulama: [docs/alan-esleme.md](docs/alan-esleme.md)

## Ara sürüm belgeleri (vize)

| Belge | İçerik |
|---|---|
| [docs/ilerleme-raporu-vize.md](docs/ilerleme-raporu-vize.md) | Mimari özeti, modül durumu, entegrasyon tablosu, giderilen hatalar, demo senaryosu, sonraki plan |
| [docs/ai-kullanim-gunlugu.md](docs/ai-kullanim-gunlugu.md) | Yapay zekâ kullanım günlüğü |
| [CHANGELOG.md](CHANGELOG.md) | Sürüm notları (anlamsal sürümleme) |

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
| Düzeltme | Hatalı alanları düzeltme API'si | ⏳ |
| Dışa aktarma | Excel, CSV, JSON | ⏳ |

## Teknolojiler

Python · Flask · PostgreSQL (psycopg, saf SQL + migration) · PyJWT · Pillow · Tesseract OCR (pytesseract) · Görsel destekli LLM API · Pydantic · pytest · Git/GitHub

## Mimari

![Mimari şema](docs/mimari-sema.png)

Backend **3 katmanlı mimari** ile geliştirilmektedir:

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
│   └── export/
└── data/           # 3) VERİ katmanı  : Veritabanı modelleri ve veri erişimi
    ├── db.py           # bağlantı
    ├── migrate.py      # migration aracı
    └── repositories/   # CRUD (saf SQL)
```

## Veri modeli (ER diyagramı)

![ER diyagramı](docs/er-diyagrami.png)

Tabloların ve ilişkilerin açıklaması: [docs/veri-modeli.md](docs/veri-modeli.md) · Veritabanı ayrıntıları: [docs/veritabani.md](docs/veritabani.md)

## Kurulum (Windows)

```powershell
git clone https://github.com/hasankamiloglu/belgematik-backend.git
cd belgematik-backend
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # sonra .env içindeki DATABASE_URL şifresini düzenleyin
python manage.py migrate        # tabloları oluşturur
python manage.py seed           # sentetik örnek veriyi yükler
python run.py
```

Önce PostgreSQL kurulu olmalı ve pgAdmin'de `belgematik` adında boş bir veritabanı oluşturulmalı.
Belgeden veri çıkarmak için **Tesseract OCR** kurulu olmalı: [docs/kurulum-windows.md](docs/kurulum-windows.md) (kontrol: `python manage.py ocr-kontrol`).
Harici OCR API (OCR.space) isteğe bağlıdır: [docs/harici-api.md](docs/harici-api.md) (kontrol: `python manage.py ocr-api-kontrol`).
Yapay zekâ (Gemini) isteğe bağlıdır: [docs/yapay-zeka.md](docs/yapay-zeka.md) (kontrol: `python manage.py ai-kontrol`).

Kontrol: http://127.0.0.1:5000/api/saglik

Örnek hesaplar (sadece geliştirme, parola `Deneme123`): `yonetici@ornek.test` (yönetici), `bireysel@ornek.test`, `kobi@ornek.test`, `muhasebeci@ornek.test`.
Bir hesabı yönetici yapmak için: `python manage.py yonetici EMAIL`

Testleri çalıştırmak için: `pytest` (uçtan uca senaryo: `pytest tests/test_uctan_uca.py -v`)  ·  CRUD demosu: `python manage.py demo`

Ekranları görmek için frontend'i de çalıştırın: [belgematik-frontend](https://github.com/hasankamiloglu/belgematik-frontend)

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
├── run.py             # API'yi başlatan dosya
├── manage.py          # Komutlar: migrate, seed, sorgular, demo, yonetici, ocr-kontrol, ocr-api-kontrol, ai-kontrol
├── requirements.txt   # Python kütüphaneleri
├── CHANGELOG.md       # Sürüm notları
├── .env.example       # Örnek gizli ayar dosyası
└── .gitignore         # Git'e gönderilmeyecek dosyalar
```

## Lisans

Bu proje Bilgisayar Uygulamaları I dersi kapsamında geliştirilmektedir.
