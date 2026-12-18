# Final Teknik Rapor – Belgematik v1.0.0

**Proje:** P57 · Görüntüden Yapılandırılmış Veri Çıkarma · **Ürün adı:** Belgematik
**Öğrenci:** Hasan Kamiloğlu (251161034) · Bingöl Üniversitesi, Bilgisayar Programcılığı
**Ders:** Bilgisayar Uygulamaları I · **Öğretim elemanı:** Öğr. Gör. Mustafa NARİN
**Depolar:** [belgematik-backend](https://github.com/hasankamiloglu/belgematik-backend) · [belgematik-frontend](https://github.com/hasankamiloglu/belgematik-frontend) · Final etiketi: **`v1.0.0`**

---

## 1. Problem ve çözüm (tek paragraf)

Esnaf, muhasebeci ve bireysel kullanıcılar fiş ve faturalardaki bilgileri (firma, vergi no, tarih, KDV, toplam) elle bir tabloya yazıyor. Bu iş yavaş ve hataya açık. **Belgematik**, belgenin fotoğrafını alır, OCR ile okur, alanları kural tabanlı yöntemle ya da yapay zekâ ile bulur. Bulunan değerleri vergi no algoritması ve KDV hesabı gibi kurallarla doğrular. Kullanıcı sonucu düzeltip onaylar. Onaylı kayıtlardan sistemin ne kadar doğru çalıştığını gösteren bir kalite raporu çıkar.

## 2. Sayılarla final sürüm

| Ölçü | Değer |
|---|---|
| Geliştirme süresi | 13 hafta (Hafta 3 → Hafta 15), 13 sürüm |
| Backend | Python / Flask, ~5.300 satır uygulama kodu, 12 modül, 27 API ucu |
| Frontend | React / Vite, ~2.300 satır, 8 sayfa |
| Veritabanı | PostgreSQL, 10 tablo, 9 migration |
| Testler | **253 otomatik test** (birim / entegrasyon / uçtan uca), her push'ta GitHub Actions |
| Test kapsamı | **%93** (öğrencinin bilgisayarında ölçüldü, `docs/kapsam.txt`) |
| Bulunup düzeltilen hata | 25 (H6-1 … H15-2), hepsi kayıtlı: `docs/test-raporu.md`, `docs/kurulum-kontrolu.md`, `docs/haftalik/hafta-15.md` |

## 3. Uçtan uca akış

```
 Fotoğraf ─▶ Yükleme ─▶ Ön işleme ─▶ OCR ─────────▶ Alan çıkarma ─────────▶ Doğrulama ─▶ Düzeltme ─▶ Onay ─▶ Rapor / CSV
            (H6)       (H6)         Tesseract     Kural tabanlı (H7)      biçim, VKN,    (H11)      kilit    (H12)
                                    veya          veya Gemini (H10)       KDV kuralı
                                    OCR.space(H9)                         (H7, H11, H13)
 Kimlik ve yetki (H5) her adımda · Veritabanı (H4) · Test (H13) · Belgeler ve dağıtım hazırlığı (H14) · Final (H15)
```

Ayrıntılı açıklama: [teknik-dokuman.md](teknik-dokuman.md) · API: [api.md](api.md)
Bu akışın tamamı tek bir otomatik testte çalışır: `tests/test_uctan_uca.py::test_final_tum_moduller_tek_senaryoda`.

## 4. Modüllerin durumu

| Hafta | Modül | Durum | Kanıt |
|---|---|---|---|
| 3 | Proje iskeleti, katmanlı mimari | ✅ | `app/__init__.py`, `docs/mimari-sema.png` |
| 4 | Veritabanı ve migration | ✅ | `db/migrations/`, `tests/test_veritabani.py` |
| 5 | Kimlik doğrulama ve yetki | ✅ | `tests/test_kimlik.py`, `docs/guvenlik-notu.md` |
| 6 | Yükleme ve ön işleme | ✅ (PDF yüklenir ama okunmaz, bkz. §8) | `tests/test_belgeler.py` |
| 7 | OCR, alan eşleme, doğrulama | ✅ | `tests/test_cikarim.py` |
| 8 | Ara sürüm (vize) | ✅ | etiket `v0.7.0` |
| 9 | Harici OCR API | ✅ | `tests/test_harici_api.py` |
| 10 | Yapay zekâ ile çıkarım | ✅ | `tests/test_yapay_zeka.py` |
| 11 | Düzeltme ve onay | ✅ | `tests/test_duzeltme.py` |
| 12 | Kalite raporu | ✅ | `tests/test_rapor.py` |
| 13 | Test ve hata ayıklama | ✅ | `docs/test-raporu.md` |
| 14 | Dokümantasyon, erişilebilirlik, dağıtım hazırlığı | ✅ | `docs/dagitim.md` |
| 15 | Final entegrasyon | ✅ | etiket `v1.0.0` |

## 5. Mimari kararlar: artıları ve eksileri

| Karar | Artısı | Eksisi | Bugün yine seçer miydim? |
|---|---|---|---|
| **Saf SQL** (psycopg, ORM yok) | SQL'i öğrendim. `DISTINCT ON`, `FOR UPDATE` ve transaction tam kontrolümde. Gizli sorgu yok. | Daha çok kod yazdım. Her sorguyu parametreli yazmaya dikkat etmem gerekti (SQL injection). | Ders için evet. Büyük projede ORM ile migration aracı (Alembic). |
| **3 katmanlı mimari** (api → services → data) | İş kuralları HTTP'den bağımsız, testi kolay. Hata mesajları tek biçimde. | Küçük bir özellik için bile 3 dosyaya dokunuluyor. | Evet |
| **JWT + token sürümü** | Sunucu oturum tutmuyor. Çıkışta eski token gerçekten geçersiz oluyor. | Her istekte veritabanından sürüm okunuyor, yani tamamen "durumsuz" değil. | Evet |
| **Hibrit çıkarım** (kural + yapay zekâ, OCR'da yedek motor) | İnternet ya da anahtar olmasa da çalışır, ücretsizdir. Yapay zekâ zor belgelerde yardım eder. | Kural yöntemi alışılmadık düzenlerde zayıf; "ÖDENECEK" yazan fişte toplam tutar bulunamadı. | Evet. Kuralları rapordaki verilerle iyileştirirdim. |
| **Yapay zekâ çıktısına güvenmemek** | Her değer biçim kontrolünden ve OCR metninde var mı kontrolünden geçiyor. Uydurma değer yakalanıyor. | Ek kod, bazen doğru değeri de "düşük güven" diye işaretliyor. | Kesinlikle evet |
| **PostgreSQL** | Transaction, CHECK ve UNIQUE kısıtları, tarih/saat dilimi fonksiyonları. | Windows'ta kurulumu öğrenci için zor. | Evet |
| **React, ek kütüphane yok** (router ve grafik kütüphanesi yok) | Az bağımlılık; neyin nasıl çalıştığını gördüm. | Sayfa sayısı artarsa elle yönlendirme zorlaşır. | Küçük projede evet |
| **OCR isteğin içinde, senkron** | Basit; sonuç hemen dönüyor. | Uzun belgede istek bekliyor; çok kullanıcıda sunucu tıkanır. | Hayır, kuyruk kullanırdım (bkz. §7). |

## 6. Yapay zekâ nerede ve neden kullanıldı?

| Nerede | Ne için | Nasıl kontrol edildi |
|---|---|---|
| **Ürünün içinde** (Hafta 10) | Kural yönteminin zorlandığı belgelerde Google Gemini ile alan çıkarma. Seçimli, anahtar yoksa kapalı. | JSON şeması, sıcaklık 0, sürümlü istem (`istem.py`), çıktı doğrulama, ham çıktı ekranda gösteriliyor |
| **Geliştirmede** (her hafta) | Eşli programlama: kod taslakları, test fikirleri, belge taslakları, olası jüri soruları | Haftalık günlük (`docs/ai-kullanim-gunlugu.md`). Yapay zekânın yaptığı 7 hata ve nasıl fark edildiği orada yazılı. Testler, ekran denemeleri ve öğrencinin kendi kısımları her hafta ayrı gösterildi. |

Öğrencinin kendi kısımlarından örnekler: istem kuralı 8 (Hafta 10), "1 yıldan eski fiş onaylanamaz" kuralı (Hafta 11), H13-1 hatasının ayıklanması (Hafta 13), kapsam ölçümü, klavye denemesi, final demosu ve sunumu.

## 7. Ölçeklendirme: 10 kullanıcıdan 10.000 kullanıcıya

| Darboğaz (bugün) | Çözüm |
|---|---|
| OCR ve yapay zekâ isteğin içinde, saniyeler sürüyor | **İş kuyruğu** (Redis + RQ / Celery). İstek hemen "işleniyor" der, işçi süreçler arka planda okur, ekran sonucu sorar ya da bildirim alır. |
| Dosyalar sunucu diskinde (`uploads/`) | **Nesne depolama** (S3 / Cloudflare R2). Sunucular çoğaltılabilir, disk kaybolmaz. |
| Tek sunucu süreci | gunicorn ile çok işçi, birden çok sunucu ve önlerinde **yük dengeleyici**. Kod zaten durumsuz (JWT). |
| Her istekte yeni veritabanı bağlantısı | **Bağlantı havuzu** (`psycopg_pool`). Ağır raporlar için okuma kopyası (read replica) veya önceden hesaplanmış tablo. |
| Dış API kotası | Dakika sınırı zaten var. Ek olarak sonuç önbelleği: aynı dosya (SHA-256) tekrar okunmaz. |
| İzleme yok | Günlük toplama, `/api/hazir` ile sağlık izleme, hata takibi (Sentry). |

## 8. Bilinen sınırlamalar (dürüstçe)

- Canlıya **alınmadı**. `Dockerfile` hazır ama çalıştırılarak denenmedi (`docs/dagitim.md`).
- PDF yüklenebiliyor ama **okunmuyor**; sadece fotoğraflar işleniyor.
- Belge verisini Excel veya JSON olarak dışa aktarma yok; sadece rapor CSV'si var.
- İade fişleri (negatif tutar) desteklenmiyor; bilinçli olarak reddediliyor (H13-1).
- Kural tabanlı yöntem yeni fiş düzenlerinde zayıf; örnek veride toplam tutar doğruluğu düşük.
- Bütün veriler sentetik; gerçek kullanıcı denemesi yapılmadı (KVKK).

## 9. Yeniden yapsam neyi farklı yapardım?

1. **Canlıya erken almak:** ara sürümde (Hafta 8) internete koyardım; dağıtım sorunları en sona kalmazdı.
2. **Uzun işleri baştan kuyruğa koymak:** OCR'ı ilk günden arka planda çalıştırırdım.
3. **Gerçeğe yakın test verisini erken toplamak:** zor fiş düzenlerini Hafta 7'de görseydim kuralları ona göre yazardım.
4. **API sözleşmesini önce yazmak** (OpenAPI): frontend ve backend aynı belgeden çalışırdı.
5. **Erişilebilirliği baştan düşünmek:** klavye ve ekran okuyucu desteğini Hafta 14'te sonradan ekledim.

## 10. Sürüm geçmişi

| Sürüm | Hafta | İçerik |
|---|---|---|
| v0.2.0 | 3 | Proje iskeleti |
| v0.3.0 | 4 | Veritabanı |
| v0.4.0 | 5 | Kimlik doğrulama |
| v0.5.0 | 6 | Yükleme ve ön işleme |
| v0.6.0 | 7 | OCR, alan eşleme, doğrulama |
| **v0.7.0** | 8 | Ara sürüm (vize) |
| v0.8.0 | 9 | Harici OCR API |
| v0.9.0 | 10 | Yapay zekâ ile çıkarım |
| v0.10.0 | 11 | Düzeltme ve onay |
| v0.11.0 | 12 | Kalite raporu |
| v0.12.0 | 13 | Test ve hata ayıklama |
| v0.13.0 | 14 | Dokümantasyon, erişilebilirlik, dağıtım hazırlığı |
| **v1.0.0** | 15 | **Final sürüm** |

Git etiketleri v0.7.0'dan itibaren GitHub'da; önceki haftalar CHANGELOG'da kayıtlı.

## 11. Nasıl çalıştırılır ve doğrulanır?

```powershell
python manage.py ortam-kontrol      # "HAZIR ✔"
python -m pytest -q                 # 253 passed
python -m pytest -q -m uctan_uca    # final senaryo dahil uçtan uca testler
python run.py                       # + frontend: npm run dev → http://localhost:5173
```

Demo adımları: [demo-senaryosu.md](demo-senaryosu.md)
