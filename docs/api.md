# API Belgesi – Belgematik Backend (v0.13.0)

Bütün adresler `http://127.0.0.1:5000` (yerel) altındadır. İstek ve cevaplar **JSON**'dır (dosya yükleme ve görsel/CSV indirme hariç).

## Genel kurallar

| Konu | Kural |
|---|---|
| Kimlik | 🔒 işaretli uçlar `Authorization: Bearer <token>` başlığı ister. Token `POST /api/auth/giris` ile alınır, varsayılan 60 dk geçerlidir (`TOKEN_SURESI_DAKIKA`). |
| Yetki | 👑 işaretli uçlar sadece **yönetici** içindir. Diğer kullanıcıya `403` döner. |
| Sahiplik | Kullanıcı sadece **kendi** belgelerini görür ve değiştirir. Başkasının belgesi için `404` döner (belgenin var olduğu bile söylenmez). |
| Hata biçimi | Her hata aynı biçimdedir: `{"hata": "Türkçe açıklama", "ayrintilar": [...]}`. `ayrintilar` sadece birden çok sorun varsa gelir (ör. parola kuralları). |
| CORS | Sadece `CORS_ORIGINS` içindeki frontend adresleri tarayıcıdan istek atabilir. |

### Durum kodları

| Kod | Anlamı | Örnek |
|---|---|---|
| 200 / 201 | Başarılı / oluşturuldu | Giriş, yükleme, işleme |
| 400 | İstek hatalı | Eksik alan, geçersiz tarih, yanlış biçimli tutar, bozuk görsel |
| 402 | Kredi bitti | Aylık yükleme kredisi tükendi |
| 401 | Giriş gerekli / token geçersiz ya da süresi dolmuş | Token yok |
| 403 | Yetki yok | Normal kullanıcı yönetici sayfasını isterse |
| 404 | Bulunamadı (veya başkasına ait) | Olmayan belge |
| 409 | Çakışma | Aynı e-posta, onaylı kaydı düzeltmeye çalışmak, kullanımdaki şemayı silmek |
| 413 | Dosya 10 MB'tan büyük | |
| 429 | Çok fazla deneme | 5 hatalı parola → hesap 15 dk kilitli |
| 503 | Hizmet şu an kullanılamıyor | OCR yapılamadı (OCR.space / Tesseract), dakika sınırı doldu; `/api/hazir` veritabanına ulaşamadı |

## 1. Sistem

| Yöntem | Adres | Açıklama |
|---|---|---|
| GET | `/api/` | API hakkında bilgi, sürüm, adres listesi |
| GET | `/api/saglik` | **Sağlık:** süreç ayakta mı? Veritabanına dokunmaz, çok hızlıdır. `{"durum": "calisiyor", "surum": "0.13.0"}` |
| GET | `/api/hazir` | **Hazırlık (Hafta 14):** veritabanı bağlı ve bütün migration'lar uygulanmış mı? `200` hazır, `503` değil. Şifre/adres bilgisi döndürmez. |
| GET | `/api/moduller` | Modüllerin listesi ve durumu (ana sayfadaki yol haritası) |

## 2. Kimlik doğrulama – `app/api/kimlik.py`

| Yöntem | Adres | Gövde / parametre | Başarılı cevap | Olası hatalar |
|---|---|---|---|---|
| POST | `/api/auth/kayit` | `{"ad_soyad", "email", "parola", "rol"}` · rol: `bireysel`, `kobi`, `muhasebeci` | `201` + kullanıcı | 400 (parola kuralları `ayrintilar`'da), 409 (e-posta var) |
| POST | `/api/auth/giris` | `{"email", "parola"}` | `200` + `token`, `sure_dakika`, `kullanici` | 401, 429 (kilit) |
| GET | `/api/auth/ben` 🔒 | – | Giriş yapan kullanıcı | 401 |
| POST | `/api/auth/cikis` 🔒 | – | Token sunucuda geçersiz olur (eski token bir daha çalışmaz) | 401 |
| GET | `/api/yonetici/kullanicilar` 🔒👑 | – | Bütün kullanıcılar + son giriş denemeleri | 401, 403 |
| GET | `/api/yonetici/api-cagrilari` 🔒👑 | – | Harici OCR / yapay zekâ çağrı günlüğü, seçili motor, **maskeli** anahtar | 401, 403 |

## 3. Belgeler – `app/api/belgeler.py`

| Yöntem | Adres | Gövde / parametre | Başarılı cevap | Olası hatalar |
|---|---|---|---|---|
| POST | `/api/belgeler` 🔒 | `multipart/form-data`, alan adı **`dosya`** (PNG, JPG, PDF; en fazla 10 MB) | `201` + belge (kalite puanı, boyut), kalan kredi | 400 (dosya yok / tür yanlış / bozuk), 402 (kredi bitti), 409 (aynı dosya), 413 |
| GET | `/api/belgeler` 🔒 | – | Kendi belgelerim + kalan kredi | 401 |
| GET | `/api/belgeler/<id>` 🔒 | – | Tek belge | 404 |
| GET | `/api/belgeler/<id>/gorsel` 🔒 | `?tur=islenmis` (varsayılan) \| `orijinal` \| `kucuk` | Görsel dosyası (resim) | 404 |
| DELETE | `/api/belgeler/<id>` 🔒 | – | Belge ve dosyaları silinir | 404, 409 (onaylı kayıt) |

## 4. Şemalar ve veri çıkarma – `app/api/cikarim.py`

| Yöntem | Adres | Gövde / parametre | Başarılı cevap | Olası hatalar |
|---|---|---|---|---|
| GET | `/api/semalar` 🔒 | – | Sistem şemaları (fiş, fatura, kartvizit) + kendi şemalarım | 401 |
| POST | `/api/semalar` 🔒 | `{"ad", "belge_turu", "alanlar": [{"alan_adi", "veri_tipi", "zorunlu_mu", "anahtar_kelimeler"}]}` | `201` + şema | 400 (`ayrintilar`'da her sorun) |
| DELETE | `/api/semalar/<id>` 🔒 | – | Kendi şemam silinir | 404 (yok veya sistem şeması), 409 (kullanımda) |
| POST | `/api/belgeler/<id>/isle` 🔒 | `{"sema_id": 1, "yontem": "kural" \| "yapay_zeka"}` | `201` + alanlar (değer, güven, doğrulama), iş kuralları, OCR motoru | 400, 404, 409 (onaylı), 503 (OCR yapılamadı) |
| GET | `/api/belgeler/<id>/cikarim` 🔒 | – | Son çıkarım sonucu | 404 |
| PATCH | `/api/belgeler/<id>/cikarim/alanlar/<alan_id>` 🔒 | `{"deger": "1.234,50"}` | Düzeltilmiş sonuç (bütün kurallar yeniden çalışır) | 400 (biçim hatası, ör. negatif tutar), 409 (onaylı) |
| POST | `/api/belgeler/<id>/cikarim/onayla` 🔒 | – | `durum: "onaylandi"`; kayıt kilitlenir | 409 (zorunlu alan boş, kural hatası, 1 yıldan eski fiş) |
| POST | `/api/belgeler/<id>/cikarim/onayi-kaldir` 🔒 | – | Kilit açılır | 409 |
| GET | `/api/belgeler/<id>/cikarim/gecmis` 🔒 | – | Düzeltme geçmişi: zaman, alan, eski/yeni değer, kullanıcı | 404 |

## 5. Kalite raporu – `app/api/rapor.py`

| Yöntem | Adres | Parametre | Cevap | Olası hatalar |
|---|---|---|---|---|
| GET | `/api/rapor/kalite` 🔒 | `baslangic`, `bitis` (YYYY-AA-GG; varsayılan son 30 gün, en fazla 366 gün), `sema_id`, `kapsam=kendi\|tum` (`tum` sadece yönetici) | Özet, alan/yöntem bazında doğruluk, güven aralıkları, günlük seri, uyarılar | 400, 403 |
| GET | `/api/rapor/kalite.csv` 🔒 | Aynı parametreler | Excel uyumlu CSV (`;` ayırıcı, ondalık virgül, UTF-8 BOM) | 400, 403 |

## Örnek: komut satırından uçtan uca (PowerShell)

```powershell
$giris = Invoke-RestMethod -Method Post http://127.0.0.1:5000/api/auth/giris `
  -ContentType "application/json" -Body '{"email":"bireysel@ornek.test","parola":"Deneme123"}'
$baslik = @{ Authorization = "Bearer " + $giris.token }
Invoke-RestMethod http://127.0.0.1:5000/api/belgeler -Headers $baslik
Invoke-RestMethod http://127.0.0.1:5000/api/hazir
```

> Bu tablo koddaki adreslerle karşılaştırılarak yazıldı (`app.url_map`). Yeni bir uç eklenince buraya da eklenmeli.
