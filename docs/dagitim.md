# Dağıtım: Canlıya Alma (Hafta 14 hazırlık, v1.1.0 canlı)

Bu belge uygulamanın **başka bir bilgisayarda veya canlı sunucuda** çalıştırılması için gerekenleri anlatır.
Hafta 14'te hazırlık yapıldı; **v1.1.0'da Render'a alındı** (bölüm 3).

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

## 3. Canlıya alma (v1.1.0): Render, tek adres

**Karar:** Frontend ayrı bir yere değil, backend ile **aynı kutuya** konuldu.

```
https://<servis>.onrender.com/        -> React ekranları (derlenmiş dosyalar, Flask sunar)
https://<servis>.onrender.com/api/... -> API
```

| Neden tek adres? | |
|---|---|
| CORS sorunu yok | Ekranlar ve API aynı adreste; tarayıcı engellemez |
| "Backend adresi ne?" sorunu yok | Frontend `VITE_API_URL=/api` ile derlenir; adres değişse de çalışır |
| Tek servis, tek kurulum | Ücretsiz planda yönetmesi kolay |
| Bedeli | Frontend değişince backend servisi yeniden derlenir (Render'da "Manual Deploy") |

**Nasıl çalışıyor:**
- `Dockerfile` 1. aşamada frontend deposunu GitHub'dan indirip derler; 2. aşamada Python + Tesseract + backend kurar ve derlenmiş ekranları `FRONTEND_KLASORU`'na koyar.
- Açılışta `python manage.py migrate` çalışır. Migration 010 sistem şemalarını (fis, fatura, kartvizit) ekler.
- Canlıda **seed çalıştırılmaz**, çünkü seed bilinen parolalı örnek hesaplar oluşturur. Kullanıcılar kendileri kayıt olur.
- `render.yaml` (Blueprint) veritabanını ve web servisini birlikte kurar. `SECRET_KEY`'i Render rastgele üretir, `DATABASE_URL`'i veritabanından alır.

### Adımlar (bir kez)

1. https://render.com → **GitHub ile giriş** (hesabı öğrenci kendisi açar).
2. **New → Blueprint** → `belgematik-backend` deposunu seç → Render `render.yaml`'ı okur.
3. Sorulan `OCR_API_ANAHTARI` ve `AI_API_ANAHTARI` değerlerini **kendin** yaz (`.env`'dekiler) ya da boş bırak → **Apply**.
4. İlk derleme 5–10 dk sürer (Logs ekranı). Bitince servis adresine git: `/api/hazir` → `"hazir": true`.
5. Siteyi aç, kayıt ol, demo fişini yükle, uçtan uca dene.

### Ücretsiz planın sınırları (bilerek kabul edildi)

| Sınır | Etkisi |
|---|---|
| 15 dk istek gelmezse servis uyur | İlk açılış 30–60 sn sürer; sonra normal |
| Disk kalıcı değil | Yeniden başlayınca yüklenen **görseller** silinir; çıkarılan veriler veritabanında kalır |
| Ücretsiz PostgreSQL süreli (Render: 30 gün) | Süre dolmadan yükseltilmeli veya başka bir ücretsiz veritabanına (ör. Neon) taşınmalı |
| 512 MB bellek | gunicorn 1 işçi + 4 iş parçacığı ile çalışır |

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

> Canlıya almadan önce aynı ayarlar (production, tek adres, seed'siz boş veritabanı) yerelde denendi: kayıt → yükleme → çıkarım → düzeltme → onay → rapor çalıştı. Docker derlemesinin kendisi Render'da yapılır.
