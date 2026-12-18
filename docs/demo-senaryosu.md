# Final Savunma – Demo Senaryosu (8–10 dakika)

Bu senaryo **canlı** gösterilir ve aynı adımlar otomatik bir testte de var:
`tests/test_uctan_uca.py::test_final_tum_moduller_tek_senaryoda`. Demodan önce bu test yeşilse demo da çalışır.

Demo belgeleri (sentetik, kişisel veri yok): `docs/demo/demo_fis_kdv_hatali.png` (KDV'si bilerek yanlış), `docs/demo/demo_fis_dogru.png`

## 0. Demodan 10 dakika önce (prova listesi)

| ✔ | Yap | Beklenen |
|---|---|---|
| ☐ | Backend: `venv\Scripts\activate` → `python manage.py ortam-kontrol` | **HAZIR ✔** |
| ☐ | `python -m pytest -q -m uctan_uca` | 3 passed |
| ☐ | `python run.py` · frontend terminali: `npm run dev` | `localhost:5173` açılıyor |
| ☐ | Tarayıcıda **muhasebeci@ornek.test** ile giriş yap (raporda örnek veri var) | Sağ üstte **API bağlı · v1.0.0** |
| ☐ | Demo fişi daha önce yüklendiyse sil, yoksa "aynı dosya" uyarısı çıkar | Belgelerim'de demo fişi yok |
| ☐ | Tarayıcı yakınlaştırma %125 (sınıfta arkadan okunsun), bildirimleri kapat | |
| ☐ | GitHub'da iki depo ve `docs/final-rapor.md` ayrı sekmelerde açık | |

## 1. Akış (süreli)

| Dk | Ekranda | Söylenecek (🗣) |
|---|---|---|
| 0:00 | **Ana sayfa** | "Belgematik, fiş fotoğrafından firma, vergi no, tarih, KDV ve toplamı çıkarıp doğrulayan bir uygulama. 13 haftada 13 sürüm çıktı; bugün final sürüm v1.0.0." |
| 0:45 | **Belgelerim** → `demo_fis_kdv_hatali.png` dosyasını sürükle | "Yüklerken dosya türüne ve boyutuna bakıyor, kalite puanı veriyor, görseli okunur hale getiriyor. 1 kredi düştü." |
| 1:30 | **Verileri çıkar** → şema: fis, yöntem: Kural tabanlı → **Verileri çıkar** | "Tesseract ile okudu, anahtar kelimelerle alanları buldu. Her alanın bir güven puanı var." |
| 2:15 | Sarı kutu ve kırmızı **iş kuralı** satırını göster | "Sistem bir hata yakaladı: toplam 90 TL ise %20 KDV 15 TL olmalı ama fişte 25 yazıyor. Vergi numarasını da algoritmayla kontrol ediyor." |
| 3:00 | KDV satırında **Düzelt** → `15,00` → Enter | "Kullanıcı düzeltiyor; düzeltme de aynı kurallardan geçiyor, kurallar yeniden çalışıyor." |
| 3:30 | **Sonucu onayla** → "Kayıt kilitli" yazısı, **Düzeltme geçmişi (1)** | "Onaylanan kayıt kilitlenir: düzeltilemez, silinemez. Kim neyi değiştirdi, geçmişte duruyor." |
| 4:15 | (İsteğe bağlı) aynı fişte yöntem: **Yapay zekâ (Gemini)** → Tekrar çıkar | "Zor belgelerde yapay zekâ kullanılabiliyor ama çıktısına güvenmiyorum: her değer OCR metninde var mı diye kontrol ediliyor." *(İnternet yoksa bu adımı atla.)* |
| 5:00 | **Rapor** sayfası | "Onaylı kayıtlardan doğruluk ölçülüyor. En çok toplam tutar düzeltilmiş; sistem kendisi uyarı veriyor. CSV olarak Excel'e alınabiliyor." |
| 6:00 | Terminal: `python -m pytest -q` (önceden çalıştırılmış çıktıyı göster) | "253 otomatik test var, kapsam %93. Her push'ta GitHub'da da çalışıyor." |
| 6:45 | Terminal: `python manage.py ortam-kontrol` | "Başka bir bilgisayarda kurulumu bu komut kontrol ediyor; şifre yazmıyor." |
| 7:15 | GitHub → **Tags** (v0.7.0 … v1.0.0) ve `docs/final-rapor.md` | "Her hafta ayrı commit ve etiket. Final raporunda mimari kararlarımın artı ve eksilerini, sınırlamaları yazdım." |
| 8:00 | Sorular | |

## 2. Bir şey ters giderse (yedek plan)

| Sorun | Ne yap |
|---|---|
| "Bu dosya zaten yüklenmiş" | Eski demo fişini **Sil** (onaylıysa önce "Onayı kaldır") veya `demo_fis_dogru.png`'yi kullan |
| İnternet yok | Kural tabanlı yöntem ve Tesseract internetsiz çalışır; yapay zekâ adımını atla |
| Gemini cevap vermiyor | "Dış servis; sistem bu durumda kural yöntemine düşüyor" de, devam et |
| Backend açılmıyor | `ortam-kontrol` neyin eksik olduğunu söyler (çoğunlukla PostgreSQL servisi kapalıdır) |
| Tarayıcıda hiçbir şey çalışmıyor | `python -m pytest -q -m uctan_uca -v` çalıştır: aynı senaryo terminalde adım adım geçer |

## 3. Sunum

13 slayt, yaklaşık 6 dakika. Demodan **önce** gösterilir:
problem → çözüm → mimari → demo (3 slayt) → sayılar → kararlar → yapay zekâ → ölçeklendirme → sınırlamalar ve "yeniden yapsam" → sorular.

- **Demo slaytları (5–7):** canlı demoya geçilen yerdir. Canlı demo çalışmazsa bu slaytlardaki ekran görüntüleri yedek olarak kullanılır.
- **Konuşmacı notları:** her slaytın altında ne söyleneceği kısaca yazılı.
- **Teslim:** sunum Claude'daki "Belgematik – Final Savunma Sunumu" dosyasıdır; PowerPoint veya PDF olarak indirilebilir. İstenirse PDF hali `docs/sunum.pdf` olarak eklenir.

Toplam süre: sunum 6 dk + demo 8 dk + sorular.
