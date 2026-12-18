# Dağıtım Hazırlığı (Hafta 14)

Bu belge uygulamanın **başka bir bilgisayarda veya canlı sunucuda** çalıştırılması için gerekenleri anlatır.
Bu hafta canlıya **alınmadı**; amaç, alındığında sürpriz yaşanmamasıdır.

## 1. Ortam değişkenleri (environment variables)

Ayarlar koda yazılmaz, ortamdan okunur. Yerelde `.env` dosyasından, canlıda sunucunun **Environment** ekranından verilir.
**Neden?** 1) Şifre ve anahtarlar GitHub'a gitmez. 2) Aynı kod hiç değişmeden yerelde, testte ve canlıda farklı ayarla çalışır.

### Backend

| Değişken | Zorunlu mu? | Örnek / varsayılan | Açıklama |
|---|---|---|---|
| `FLASK_ENV` | Hayır | `development` | `development` / `testing` / `production`. Yanlış yazılırsa (ör. `prod`) uygulama başlamaz. |
| `SECRET_KEY` | **Evet** (canlıda) | 64 karakterlik rastgele metin | JWT imzası. Canlıda varsayılan/örnek değer veya 32 karakterden kısa ise **başlamaz**. |
| `DATABASE_URL` | **Evet** | `postgresql://KULLANICI:SIFRE@SUNUCU:5432/belgematik` | PostgreSQL bağlantısı |
| `CORS_ORIGINS` | Canlıda evet | `https://belgematik.vercel.app` | Virgülle ayrılmış frontend adresleri. Sondaki `/` önemli değil. |
| `TOKEN_SURESI_DAKIKA` | Hayır | `60` | Oturum süresi |
| `YUKLEME_KLASORU` | Hayır | `uploads/` | Yüklenen belgelerin klasörü (canlıda kalıcı disk) |
| `TESSERACT_CMD` | Hayır | otomatik bulunur | Tesseract başka yere kurulduysa tam yolu |
| `OCR_MOTORU` | Hayır | `otomatik` | `otomatik` / `api` / `tesseract` |
| `OCR_API_ANAHTARI` | Hayır | – | OCR.space anahtarı (yoksa sadece Tesseract) |
| `OCR_API_DIL`, `OCR_API_MOTOR`, `OCR_API_DAKIKA_SINIRI` | Hayır | `tur`, `1`, `10` | OCR.space ayarları |
| `AI_API_ANAHTARI` | Hayır | – | Gemini anahtarı (yoksa yapay zekâ seçeneği çalışmaz) |
| `AI_MODEL`, `AI_DAKIKA_SINIRI` | Hayır | `gemini-3-flash-preview`, `8` | Yapay zekâ ayarları |
| `PAROLA_ITERASYON` | Hayır | `600000` | PBKDF2 tekrar sayısı (sadece testlerde düşürülür) |

### Frontend

| Değişken | Örnek | Açıklama |
|---|---|---|
| `VITE_API_URL` | `https://belgematik-api.onrender.com/api` | Backend adresi. **Derleme (build) anında** koda gömülür; değişirse frontend yeniden derlenmeli. |

## 2. Canlı ortam kontrolleri (kodda)

| Kontrol | Nerede | Ne olur? |
|---|---|---|
| Zayıf / varsayılan / örnek `SECRET_KEY` | `config.canli_ayar_sorunlari` | Uygulama başlamaz, eksikler tek tek yazılır |
| `DATABASE_URL` yok | aynı | Başlamaz |
| `DEBUG` açık | aynı | Başlamaz (hata sayfası kodu gösterir) |
| CORS sadece localhost / https olmayan adres | aynı | Başlar, günlüğe uyarı yazar |
| Veritabanı + migration | `GET /api/hazir` | `503` + hangi migration eksik |
| Kurulum listesi | `python manage.py ortam-kontrol` | ✔ / ⚠ / ✘ listesi, sorun varsa çıkış kodu 1 |

## 3. Canlıya alma planı

| Parça | Önerilen servis | Neden |
|---|---|---|
| Frontend | **Vercel** veya Netlify (ücretsiz) | Statik dosya; `npm run build` → `dist/`. Hash tabanlı rota (`#/rapor`) kullandığımız için sunucuda yönlendirme kuralı **gerekmez**. |
| Backend | **Render** Web Service (Docker) | Tesseract gibi bir **program** gerekiyor; hazır Python ortamında yok. `Dockerfile` ile birlikte kurulur. |
| Veritabanı | Render PostgreSQL veya Neon (ücretsiz) | `DATABASE_URL` verir |

### Adımlar

1. Veritabanını oluştur → bağlantı adresini kopyala.
2. Render'da **New → Web Service → belgematik-backend** deposu → Runtime: **Docker**.
3. Environment: `SECRET_KEY` (yeni üret), `DATABASE_URL`, `CORS_ORIGINS` (frontend adresi), isteğe bağlı API anahtarları. `FLASK_ENV=production` Dockerfile'da hazır.
4. Health Check Path: `/api/saglik`. Açılınca tarayıcıdan `/api/hazir` → `"hazir": true` görülmeli.
5. Vercel'de **belgematik-frontend** → Build: `npm run build`, Output: `dist`, Environment: `VITE_API_URL=https://<backend-adresi>/api`.
6. Backend'in `CORS_ORIGINS` değerine Vercel adresini yaz → yeniden başlat.
7. İlk yönetici: sunucunun Shell ekranında `python manage.py yonetici EMAIL`.

Başlatma komutu (Dockerfile'da): `python manage.py migrate && gunicorn wsgi:app --workers 2 --timeout 120`
Migration her açılışta çalışır; uygulanmış olanları atladığı için zararsızdır.

## 4. Karşılaşılabilecek sorunlar

| Sorun | Belirti | Çözüm / önlem |
|---|---|---|
| CORS adresi eksik | Tarayıcı konsolunda "CORS policy" hatası, ekranda "Sunucuya ulaşılamadı" | `CORS_ORIGINS`'e frontend adresini tam yaz (https ile) |
| `VITE_API_URL` değişti ama yeniden derlenmedi | Frontend eski adrese istek atar | Frontend'i yeniden deploy et |
| Karışık içerik (mixed content) | https sayfa http backend'e istek atamaz | Backend adresi de https olmalı |
| Tesseract yok | İşleme 503 "OCR yapılamadı" | Docker ile kur (`tesseract-ocr-tur`), `ortam-kontrol` ile kontrol et |
| Migration unutuldu | 500 hatası, "column does not exist" | Başlatma komutunda `migrate` var; `/api/hazir` 503 ile gösterir |
| Ücretsiz sunucu uyuyor | İlk istek 30–60 sn sürer, rozet "bağlı değil" | Normal; ilk istekten sonra düzelir |
| Ücretsiz sunucuda disk geçici | Yeniden başlayınca yüklenen görseller kaybolur | Kalıcı disk (`YUKLEME_KLASORU`) veya nesne depolama; veriler veritabanında kalır |
| Flask geliştirme sunucusu | "Do not use in production" uyarısı | Canlıda `gunicorn wsgi:app` |
| Gizli bilgi sızması | `.env` GitHub'a gitti | `.gitignore` + `.dockerignore`; giderse anahtarı hemen **iptal edip** yenisini üret |
| Saat dilimi | Rapor günleri bir gün kayar | Rapor sorguları `Europe/Istanbul` kullanır (Hafta 12) |

## 5. Yayından önce kontrol listesi

- [ ] `python -m pytest -q` yeşil, GitHub Actions yeşil
- [ ] `FLASK_ENV=production` ile `python manage.py ortam-kontrol` → **HAZIR ✔**
- [ ] `SECRET_KEY` yerelden farklı, yeni üretildi
- [ ] `CORS_ORIGINS` = sadece gerçek frontend adresi
- [ ] `/api/hazir` → 200
- [ ] Gerçek kişisel veri yok (sadece sentetik örnekler)

> `Dockerfile` hazırlandı ama Docker bu hafta çalıştırılarak **denenmedi** (bilgisayarda Docker kurulu değil). Canlıya alma sırasında ilk iş `docker build` ile denenmeli.
