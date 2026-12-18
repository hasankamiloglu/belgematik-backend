# Yapay Zekâ Kullanım Günlüğü

**Öğrenci:** Hasan Kamiloğlu · **Proje:** P57 Görüntüden Yapılandırılmış Veri Çıkarma (Belgematik)
**Kullanılan araç:** Claude (Anthropic), sohbet tabanlı yapay zekâ asistanı
**Güncelleme:** Hafta 8 – Ara sürüm v0.7.0

## Nasıl kullanıldı? (genel)

Yapay zekâ projede **eşli programlama (pair programming) ortağı** olarak kullanıldı:

| Yapay zekânın yaptığı | Öğrencinin yaptığı |
|---|---|
| Haftalık gereksinimlere göre mimari, kod, test ve doküman taslaklarını yazdı | Her haftanın gereksinimlerini verdi, yönü belirledi (ör. React seçimi, ayrı depolar) |
| Kodun her satırına Türkçe açıklama ekledi | Geliştirme ortamını kendisi kurdu: Python, VS Code, Git/GitHub, PostgreSQL, Node.js, Tesseract |
| Kavramları adım adım anlattı | Tüm komutları kendi bilgisayarında çalıştırdı, testleri koşturdu, ekranları denedi |
| Öğrencinin bildirdiği hataları analiz edip düzeltti | Hataları bulup bildirdi (aşağıdaki tabloda), düzeltmeleri doğruladı |
| | Kodu GitHub'a yükledi, demo yaptı, sözlü sorulara hazırlandı |

> **Not:** Kodun büyük bölümü yapay zekâ tarafından üretildi. Bu nedenle öğrencinin asıl sorumluluğu
> kodu **çalıştırmak, doğrulamak ve açıklayabilmek** oldu. Açıklanamayan kod taşımamak için her
> hafta sözlü sorular üzerinden kod satır satır çalışıldı.

## Haftalık kayıt

| Hafta | Yapay zekâdan istenen | Alınan çıktı | Öğrencinin doğrulaması / katkısı | Öğrenilen |
|---|---|---|---|---|
| 3 | Proje fikri, teknoloji seçimi, iskelet, ER diyagramı | Flask iskeleti, 3 katmanlı klasör yapısı, diyagramlar, README | Python/VS Code/Git kurulumu, GitHub hesabı, ilk commit; hocanın isteğiyle frontend/backend'i ayırma kararı | Katmanlı mimari, `.env`, `.gitignore`, sanal ortam |
| 4 | PostgreSQL şeması, kısıtlar, indeksler, CRUD | 7 tablo, migration aracı, repository'ler, 15 test | PostgreSQL kurulumu: Türkçe yerel ayar hatası alındı, "C" yerel ayarıyla yeniden kuruldu; migrate/seed/test çalıştırıldı, pgAdmin'de kontrol | PK/FK, CASCADE/RESTRICT, UNIQUE, CHECK, indeks, parametreli sorgu (SQL injection) |
| 5 | Kayıt/giriş, parola hash, JWT, rol | PBKDF2 + tuz, JWT, `@yetki_gerekli`, kilitleme, React sayfaları | Gizli anahtar üretimi, testler (41), tarayıcıda 401/403 denemeleri | Hash ve tuz, oturum vs token, 401 vs 403 |
| 6 | Fotoğraf yükleme ve ön işleme | Pillow ile kalite ölçümü ve ön işleme, iş kuralları | **Windows'ta testin düştüğünü buldu** (açık dosya silinemiyor) → düzeltildi; örnek fişlerle deneme | EXIF, gri ton, kontrast, SHA-256, transaction |
| 7 | OCR, alan eşleme, doğrulama | Tesseract entegrasyonu, eşleyici, VKN/KDV kuralları, şema ekranı | Tesseract'ı Türkçe dil paketiyle kurdu; **3 testin düştüğünü buldu** → iki gerçek hata düzeltildi (RESTRICT hata kodu, Türkçe modelin "%" işaretini "4" okuması) | OCR güveni, anahtar kelime eşleme, kontrol hanesi algoritması, iş kuralı |
| 8 | Entegrasyon, hata giderme, ara sürüm | Uçtan uca test, GitHub Actions, CHANGELOG, bu günlük, ilerleme raporu | Ara sürümü etiketledi (`git tag v0.7.0`), Actions sonuçlarını kontrol etti, demo senaryosunu prova etti | Anlamsal sürümleme, entegrasyon ve regresyon testi |
| 9 | Harici OCR API entegrasyonu; API dokümantasyonunu anlama | OCR.space istemcisi, hata türleri, tekrar deneme, hız sınırı, yedek motor, sahte cevaplı testler | OCR.space'ten kendi ücretsiz anahtarını aldı ve sadece `.env`'e yazdı; `ocr-api-kontrol` ile gerçek API'yi denedi; anahtarın GitHub'da olmadığını kontrol etti | REST, API anahtarı, rate limit, zaman aşımı, üstel geri çekilme |
| 10 | Yapay zekâ bileşeni: istem tasarımı, çıktı doğrulama | Gemini istemcisi, şemadan istem üretimi, çıktı doğrulama (JSON/tip/biçim/OCR kanıtı), yedek yönteme dönüş, testler | Google AI Studio'dan kendi anahtarını aldı, `ai-kontrol` ile istemi ve ham çıktıyı inceledi; aynı fişi iki yöntemle karşılaştırdı | LLM API, istem tasarımı, halüsinasyon, çıktı doğrulama, şeffaflık |
| 11 | Düzeltme arayüzü: veri modeli ve doğrulama örnekleri, refaktör önerileri | Düzeltme/onay servisi, migration 008, onay kuralları, React düzeltme satırı ve onay bölümü, testler. Refaktör: biçimlendirme ortak modüle taşındı; Hafta 4 `deger_duzelt` içindeki doğrulama atlama hatası bulundu | Akışı tarayıcıda denedi (düzelt → onayla → kilit → onayı kaldır); geçersiz VKN girerek doğrulamayı test etti | Durum makinesi, denetim izi (audit log), satır kilidi (FOR UPDATE), iş kuralları |
| 12 | Rapor: metrik önerileri, özet metni ve görselleştirme seçenekleri | Toplulaştırma sorguları, metrik/uyarı hesapları, CSV, rapor sayfası ve SVG grafikler, örnek veri komutu, testler | Metrik tanımlarını (doğruluk = onaylı kayıtta düzeltilmeyen alan oranı) inceleyip örnek veride elle hesaplayarak doğruladı; CSV'yi Excel'de açtı | Toplulaştırma, DISTINCT ON, güven kalibrasyonu, yanıltıcı grafik |
| 13 | Test senaryosu ve sınır durumu önerileri | Sınır durumu testleri, piramit işaretleri, test raporu; tuhaf girdiler denenerek 4 hata bulundu, 3'ü düzeltildi | **H13-1 hatasını kendisi ayıkladı:** yeniden üretti, katmanları daralttı, önce kırmızı testi yazdı, `bicim.py`'yi düzeltti, bütün testleri çalıştırdı; kapsamı kendi bilgisayarında ölçtü (%93) | Test piramidi, edge case, regresyon, kapsam |
| 14 | README ve teknik doküman taslağı, erişilebilirlik kontrol listesi, dağıtım için gerekli ortam değişkenleri | Teknik doküman, API belgesi, dağıtım belgesi, canlı ortam kontrolleri, `ortam-kontrol` komutu, `/api/hazir`, Dockerfile; frontend'de ortak Pencere (Esc, odak), klavyeyle yükleme, sayfa başlıkları, Türkçe bağlantı hatası | Ekranları klavyeyle (Tab, Enter, Esc) kendisi denedi | Ortam değişkeni, 12-faktör uygulama, sağlık/hazırlık kontrolü, erişilebilirlik (a11y) |
| 15 | Olası jüri soruları, sunum ve demo taslağı, final raporu taslağı | Final uçtan uca test, final raporu, demo senaryosu, 10 slaytlık sunum taslağı, sürüm 1.0.0; tarayıcıda demo provası (H15-1, H15-2 bulundu) | Final senaryoyu ve demoyu kendi bilgisayarında prova etti; sunumu ve sistemi kendi cümleleriyle anlatıyor; sözlü soruları sesli çalıştı | Sistem entegrasyonu, sürüm yönetimi, teknik savunma |

## Yapay zekâ çıktısının doğrulanması

Yapay zekânın yazdığı kod **olduğu gibi kabul edilmedi**. Her hafta:
1. Otomatik testler öğrencinin bilgisayarında çalıştırıldı (Hafta 8: 99 test).
2. Ekranlar tarayıcıda elle denendi (doğru/hatalı örnek belgelerle).
3. Öğrencinin bilgisayarında çıkan hatalar yapay zekâya geri bildirildi ve düzeltildi.
   Yapay zekânın kendi ortamında (Linux) görünmeyen 4 hata bu sayede bulundu.

## Yapay zekânın hataları (dürüst kayıt)

| Hafta | Hata | Nasıl fark edildi |
|---|---|---|
| 3 | HTML yorumu içindeki şablon etiketi sayfayı bozdu | Sayfa açılmadı |
| 6 | Windows'ta açık dosya silinemediği için test düştü | Öğrencinin `pytest` çıktısı |
| 7 | PostgreSQL'in RESTRICT hata kodu yanlış yakalandı | Öğrencinin `pytest` çıktısı |
| 7 | Türkçe OCR modeliyle "%20" → "420" okuma hatası öngörülmedi | Öğrencinin `pytest` çıktısı |
| 13 | `bicim.py` için gösterilen kısaltılmış örnek (`re.search(...)`) kodun kendisi sanılıp yapıştırıldı | Öğrencinin ekran görüntüsü; açıklama netleştirildi |
| 14 | API belgesinin ilk taslağında 3 hata kodu yanlıştı (kredi bitince 429 yazılmıştı, gerçekte 402) | Belge koddaki hata satırlarıyla tek tek karşılaştırıldı |
| 14 | Ortak pencere bileşeninin ilk hali her çizimde odağı kendine çekecekti (yazılan kutudan odak kaçardı) | Kod incelemesi; `useRef` ile düzeltildi |

## Hafta 10: Uygulamanın İÇİNDEKİ yapay zekâ (istem ve çıktı kaydı)

Bu haftadan itibaren yapay zekâ sadece geliştirme aracı değil, **uygulamanın bir parçası**.

| | |
|---|---|
| Model | Google Gemini (`.env` → `AI_MODEL`, varsayılan `gemini-3-flash-preview`) |
| İstem | `app/services/ai/istem.py` → `istem_olustur()`; sürüm `ISTEM_SURUMU = "v1"` |
| Çıktı biçimi | `{"alanlar": {alan: {"deger", "guven", "kanit"}}}` (`responseSchema` ile zorunlu) |
| Ayarlar | `temperature = 0` (tutarlılık) |
| Doğrulama | `cikti_dogrulama.py`: JSON → yapı → tip → biçim → OCR kanıtı → düşük güven → Hafta 7 kuralları |
| Kayıt | Her çıkarımda yöntem, model, istem sürümü ve **ham çıktı** veritabanında (`cikarim_kayitlari`) |
| Veri | Sadece sentetik (uydurma) belgeler; gerçek kişisel veri gönderilmez |

Tam istem metni, tasarım nedenleri ve örnek çıktı: [docs/yapay-zeka.md](yapay-zeka.md).
İstem her değiştirildiğinde `ISTEM_SURUMU` artırılır ve bu tabloya yeni satır eklenir:

| İstem sürümü | Değişiklik | Neden |
|---|---|---|
| v1 | İlk sürüm: rol, alan listesi, biçimler, "tahmin etme", güven + kanıt, enjeksiyon kuralı | Hafta 10 |


| v2 | 8. kural: para tutarlarındaki * ve TL işaretleri değere katılmaz | Fişlerde tutarların başında * var |