# Test ve Hata Ayıklama Raporu (Hafta 13)

## 1. Testler nasıl çalıştırılır?

```
python -m pytest -q                      # hepsi
python -m pytest -m birim                # sadece birim testleri (veritabanı gerekmez, ~5 sn)
python -m pytest -m entegrasyon          # API + veritabanı
python -m pytest -m uctan_uca            # bütün akış
python -m pytest --cov=app --cov-report=term-missing   # test kapsamı (coverage)
```

Veritabanı yoksa veritabanı gerektiren testler **hata vermez, atlanır** (skip). GitHub Actions her push'ta bütün testleri PostgreSQL ile çalıştırır.

## 2. Test piramidi

Testler `tests/conftest.py` içinde otomatik olarak üç seviyeye ayrılır:
- `client` veya `conn` fixture'ı kullanan test → **entegrasyon**
- `test_uctan_uca.py` içindeki testler → **uçtan uca**
- geri kalanlar → **birim**

| Seviye | Ne test eder? | Sayı | Süre |
|---|---|---|---|
| **Birim** | Tek fonksiyon: VKN algoritması, para/tarih biçimi, eşleyici, istem, çıktı doğrulama, onay kuralları, rapor hesapları | 160 | ~6 sn |
| **Entegrasyon** | API + PostgreSQL birlikte: kayıt/giriş, yükleme, işleme, düzeltme, onay, rapor, CSV | 66 | ~16 sn |
| **Uçtan uca** | Kayıt → giriş → yükle → işle → sonuç: bütün modüller birlikte | 2 | ~2 sn |
| **Toplam** | | **228** (H13-1 testleri eklenince 232) | ~24 sn |

Piramit şekli bilerek seçildi: birim testleri **çok, hızlı ve ucuz**; hata olduğunda yeri hemen belli olur. Entegrasyon testleri parçaların birlikte çalıştığını gösterir. Uçtan uca testler en yavaş ve kırılgan olanlardır; bu yüzden az ama kritik akışı kapsar.

**Birim ve entegrasyon testi farkı – örnek:**
- Birim: `vkn_gecerli_mi("1234567808")` → `True`. Sadece algoritma; veritabanı ve HTTP yok.
- Entegrasyon: `PATCH /api/belgeler/5/cikarim/alanlar/2 {"deger": "1234567809"}` → 400 dönmeli ve veritabanındaki değer **değişmemiş** olmalı. Burada API, servis, doğrulayıcı ve PostgreSQL birlikte çalışır.

## 3. Kritik akışlar ve test edilen senaryolar

| Akış | Mutlu yol | Hata / sınır senaryoları |
|---|---|---|
| Kimlik | kayıt, giriş, token, çıkış | aynı e-posta, zayıf parola, kendini yönetici yapma, yanlış parola ile olmayan e-postaya aynı mesaj, **4 hatalı denemeden sonra doğru parola çalışır / 5'te kilit**, bozuk token, **süresi dolmuş token**, çıkıştan sonra eski token |
| Yükleme | yükle, ön işle, kredi düş | boş dosya, sahte JPG, yasak tür, 10 MB üstü, bulanık görsel (kredi düşmez), aynı dosya iki kez, kredi 0, başkasının belgesi |
| Çıkarım | OCR → eşleme → doğrulama | KDV hatalı fiş, VKN hatalı fiş, kullanımdaki şemayı silme (409), OCR yok (503) |
| Harici API | başarılı cevap | anahtar yok, 401/403, 429, zaman aşımı (2 kez sonra başarı / hep), bağlantı yok, 5xx, bozuk JSON, boş sonuç, 1 MB üstü görsel |
| Yapay zekâ | doğru JSON | güvenlik engeli, boş/yarım cevap, ```json işaretli cevap, şemada olmayan alan, eksik alan, yanlış tip, **uydurma değer**, anahtar yokken kural tabanlıya dönüş |
| Düzeltme / onay | düzelt → onayla → kilit | geçersiz VKN/tarih/tutar kaydedilmez, zorunlu alan boşaltılamaz, başkasının kaydı, başka şemanın alanı, onaylıyı düzeltme/yeniden işleme/silme (409), düşük güven kontrol edilmeden onay |
| Rapor | elle hesaplanmış küçük veriyle sayılar | tekrar işlenen belge bir kez sayılır, başkasının verisi görünmez, ters tarih aralığı, 1 yıldan uzun aralık, **çok büyük sema_id** |

## 4. Sınır durumları (edge case) – `tests/test_sinir_durumlari.py`

| Konu | Sınır | Beklenen |
|---|---|---|
| Para | `250` (kuruşsuz), `250 TL`, `15,5` (tek haneli kuruş), `1.000.000,00` | kabul, sistem biçimine çevrilir |
| Para | `12,345` (12 TL mi, 12.345 TL mi?) | **reddedilir**; sistem tahmin etmez |
| Para | `0,00` | biçim geçer, iş kuralı reddeder ("sıfırdan büyük olmalı") |
| Para | `-5,00`, `(5,00)` | **reddedilmeli** (H13-1) |
| Tarih | `29.02.2024` | kabul (artık yıl) |
| Tarih | `29.02.2027`, `31.04.2026` | reddedilir (böyle gün yok) |
| Tarih | yarın / öbür gün | yarın kabul (saat farkı için 1 gün tolerans), öbür gün red |
| Tarih | `1999-12-31` | red (2000 öncesi) |
| VKN | `0000000000`, 11 hane, harfli | red |
| KDV oranı | `%0` kabul, `%100` ve `-20` red | |
| Kimlik | 4. hatalı deneme | 5. denemede doğru parola **çalışır** |
| Token | süresi 1 dk önce dolmuş | 401 |
| Rapor | `sema_id=99999999999` (PostgreSQL INTEGER sınırının üstü) | 400 (H13-4) |

## 5. Test kapsamı (coverage)

Kapsam, testler çalışırken kodun yüzde kaçının **en az bir kez çalıştığını** ölçer.

```
pip install -r requirements.txt          # pytest-cov eklendi
python -m pytest --cov=app --cov-report=term-missing
```

| Ölçüm (öğrencinin bilgisayarında, Windows, Python 3.14) | Sonuç |
|---|---|
| Tarih | 18.12.2026 · 232 test, hepsi geçti |
| TOTAL satırı | **%93** (1907 satırın 128'i çalışmadı) |
| En düşük 3 dosya | `data/migrate.py` %0 · `ocr/tesseract.py` %85 · `belge_servisi.py` %86 |
| Tam çıktı | [`docs/kapsam.txt`](kapsam.txt) |

**En düşük dosyalar neden düşük?**
- `migrate.py` %0: Testler zaten kurulmuş veritabanında çalışır; migration'lar testten önce `python manage.py migrate` ile uygulanır, test sırasında çalışmaz. Doğru çalıştığını her push'ta GitHub Actions gösteriyor (boş veritabanında migrate adımı).
- `tesseract.py` %85: Kalan satırlar "Tesseract bulunamadı" ve Windows klasör arama satırları; bilgisayarda Tesseract kurulu olduğu için çalışmıyorlar.
- `belge_servisi.py` %86: Kalan satırlar diskin dolması, dosyanın yazılamaması gibi zor üretilen hatalar.

**Neden %100 kapsam hedeflenmez?**
1. **Kapsam doğruluk değildir.** Bir satır testte çalıştı diye doğru sonuç verdiği kanıtlanmaz. Örneğin H13-1 hatasındaki satır testlerde çalışıyordu (kapsamdaydı), ama eksi işaretli girdi hiç denenmemişti.
2. **Son %10–15'in maliyeti çok yüksektir.** Windows'ta Tesseract'ın bulunamaması, ağın tam o anda kopması, `manage.py` komutları ve sadece hata mesajı yazan satırlar için sahte ortam kurmak gerekir. Kazanç küçüktür.
3. **Yanlış hedef yanlış test yazdırır.** %100 hedefi, bir şey kontrol etmeyen "sadece satırı çalıştır" testlerine yol açar.

Hedefimiz: **kritik iş kuralları** (para/tarih/VKN, KDV kuralı, onay, sahiplik, rapor hesapları) için hem mutlu yol hem sınır hem hata senaryosu olması.

## 6. Hata listesi (bulunan ve düzeltilen hatalar)

Her hatanın düzeltmesinden sonra aynı hatanın geri gelmesini yakalayan bir test (**regresyon testi**) vardır.

| No | Hata (belirti) | Kök neden | Çözüm | Regresyon testi |
|---|---|---|---|---|
| H6-1 | Windows'ta görsel gösterildikten sonra belge silinemiyordu (PermissionError) | `send_file` dosyayı açık bırakıyordu | Dosya belleğe okunup hemen kapatılıyor | `test_gorsel_indirilir_ve_silinince_dosyalar_gider` |
| H6-2 | Beyaz zeminli temiz fişler "çok parlak/soluk" diye reddediliyordu | Ortalama parlaklık kullanılıyordu | Histogram yüzdelikleri; Laplace ölçümünde kenarlar kırpıldı | `test_on_isleme.py` |
| H7-1 | Kullanımdaki şema silinince 500 hatası | PostgreSQL `RestrictViolation` yakalanmıyordu | 409 + açıklama | `test_cikarim.py` |
| H7-2 | Türkçe OCR modeli "%20"yi "420" okuyordu | Dil sırası `tur+eng` | Sıra `eng+tur`; eşleyici `420`'yi tolere ediyor | `test_eslesme_dogrulama.py` |
| H7-3 | `seed` sonrası `uploads/` içinde sahipsiz dosyalar kalıyordu | Veritabanı silinip dosyalar kalıyordu | `seed` kullanıcı klasörlerini temizliyor | – (komut) |
| H8-1 | Panelim'de kredi bilgisi eski kalıyordu | Giriş anındaki bilgi gösteriliyordu | Sayfa açılınca güncel bilgi alınıyor | – (arayüz) |
| H8-2 | "Çıkış yapıldı" mesajı sonradan ilgisiz yerde görünüyordu | Mesaj hafızada kalıyordu (ilk çözüm StrictMode'da bozuldu) | Ana sayfaya/kayda geçince siliniyor | – (arayüz) |
| H9-1 | OCR.space ile KDV ve toplam bulunamıyordu | Servis sol ve sağ sütunu ayrı bloklar halinde döndürüyordu | `isTable=true` | `test_basarili_cevap_ayristirilir` |
| H9-2 | Testlerin sahte API çağrıları yönetici günlüğünde kalıyordu | Test sonunda temizlenmiyordu | Teardown'da siliniyor | `test_api_entegrasyonu.py` |
| H10-1 | Yapay zekâ isteği 3 dakika cevapsız kalıyordu | `gemini-flash-latest` bu anahtarla çalışmıyordu | Modeller tek tek denendi, `gemini-3-flash-preview`; hata mesajı "bağlanılamadı" / "cevap gelmedi" diye ayrıldı | – (dış servis) |
| H11-1 | Hafta 4'teki `deger_duzelt` her değeri "geçerli" işaretliyordu | Doğrulama atlanıyordu | Kaldırıldı; düzeltme `duzeltme_servisi` üzerinden doğrulanıyor | `test_gecersiz_duzeltme_kaydedilmez` |
| H11-2 | Onay engellenmişken üstte "Tüm alanlar doğrulandı" yazıyordu | Başlık onay engellerine bakmıyordu | Başlık engelleri de dikkate alıyor | – (arayüz) |
| H11-3 | Düzeltmede "İptal" sonrası eski hata mesajı satırda kalıyordu | Hata durumu temizlenmiyordu | İptal'de siliniyor | – (arayüz) |
| H12-1 | Rapor varsayılan tarihi gece 00:00–03:00 arası bir gün geri kalıyordu | Tarayıcıda UTC tarih kullanılıyordu | Yerel tarih | – (arayüz) |
| **H13-1** | Toplam tutara `-5,00` yazınca **5,00 TL** olarak kaydediliyordu | Bkz. bölüm 7 | Bkz. bölüm 7 | `test_regresyon_H13_1_negatif_tutar_reddedilir` |
| **H13-2** | Kullanıcı `15,5` yazınca "Para biçimi anlaşılamadı" | Tek haneli kuruş sadece noktalı (`15.5`) kabul ediliyordu | Virgül de kabul ediliyor | `test_gecerli_para_bicimleri[15,5]` |
| **H13-3** | `250 TL` reddediliyordu (`250` kabul) | Kuruşsuz tutar kontrolü "TL" silinmemiş metne bakıyordu | Temizlenmiş metin kullanılıyor | `test_gecerli_para_bicimleri[250 TL]` |
| **H13-4** | Rapor `?sema_id=99999999999` → **500 Sunucu hatası** | PostgreSQL INTEGER sınırı (2.147.483.647) aşılıyordu | Aralık kontrolü → 400 | `test_regresyon_H13_4_...` |

H13-1–4 hataları bu hafta **sınır durumu testleri yazılırken** bulundu. Bulmak için kasıtlı olarak tuhaf girdiler denendi: eksi, boşluk, para birimi, çok büyük sayı.

## 7. Adım adım hata ayıklama: H13-1 (negatif tutar)

**Ayıklayan:** Hasan Kamiloğlu

**1) Belirti.** Düzeltme ekranında toplam tutar alanına `-5,00` yazıldı. Sistem hata vermedi ve değeri **5,00 TL** olarak kaydetti. Kullanıcının yazdığı değer sessizce değişti. Bu, sessiz veri bozulmasıdır: en tehlikeli hata türü.

**2) Yeniden üretme** (hatayı ekrandan bağımsız, tek komutla tekrar oluşturma):
```
python -c "from app.services.validation.bicim import degeri_bicimle as b; print(b({'alan_adi':'toplam_tutar','veri_tipi':'para'}, '-5,00'))"
('5.00', None)        ← hata yok, değer 5.00
```

**3) Daraltma** (sorunlu katmanı bulma):
```
python -c "from app.services.extraction.metin_araclari import para_coz; print(para_coz('-5,00'))"
5.00
```
- `degeri_bicimle`, işi `para_coz`'a veriyor. `para_coz` da `para_bul`'a.
- `para_bul`'daki düzenli ifade (`PARA_KALIBI`) sadece rakamları yakalıyor; `-` işaretini hiç görmüyor.

**4) Kök neden.**
- Para kalıbı fişteki tutarları bulmak için yazılmıştı. Fişlerde `-----` gibi süs satırları olduğu için işaret bilerek göz ardı ediliyordu.
- Kullanıcı ve yapay zekâ girdisi de aynı fonksiyondan geçince işaret bilgisi kayboldu. `bicim.py` bunu kontrol etmiyordu.

**5) Önce test (kırmızı).** Düzeltmeden önce hatayı gösteren test yazıldı: `test_regresyon_H13_1_negatif_tutar_reddedilir`. Sonuç: **4 failed**.

**6) Düzeltme.**
- **Nerede:** `bicim.py` içindeki para dalı. Girdi `-` veya `(` ile başlıyor ya da `-` veya `)` ile bitiyorsa reddediliyor: "Tutar negatif olamaz".
- **Neden `para_bul` değiştirilmedi?** OCR metnindeki süs çizgileri yüzünden yanlış eksi algılanabilirdi.
- **Neden `bicim.py`?** Kullanıcı girdisi ve yapay zekâ çıktısı tek yerden geçiyor; kontrol oraya konunca ikisi birden korunuyor.

**7) Doğrulama (yeşil).** Yeni testler geçti. Bütün test takımı yeniden çalıştırıldı: **232 passed**. Başka bir şey bozulmadı.

**8) Ders.** Hata, "mutlu yol" testlerinde görünmüyordu: satır testlerde çalışıyordu ama tuhaf girdi hiç denenmemişti. Sınır durumu testleri bu yüzden gerekli.
