# Hafta 13 – Test ve Hata Ayıklama

**Geliştirilen modül:** Test ve hata ayıklama · Sürüm `v0.12.0`

## Yapılan teknik çalışmalar

- [x] **Kritik iş kuralları için birim testleri:** para/tarih/VKN/KDV sınırları (`test_sinir_durumlari.py`)
- [x] **Entegrasyon / uçtan uca:** test piramidi işaretleri (`-m birim`, `-m entegrasyon`, `-m uctan_uca`), `tests/conftest.py`
- [x] **Sınır ve hata senaryoları:** artık yıl, olmayan gün, 1 günlük tolerans, kilitlenme sınırı, süresi dolmuş token, PostgreSQL INTEGER sınırı
- [x] **Hata ayıklama ve düzeltme:** 4 yeni hata bulundu (H13-1…4). H13-1 adım adım ayıklandı; her hata için regresyon testi var
- [x] Test kapsamı: `pytest-cov`, `python -m pytest --cov=app` → **%93** (`docs/kapsam.txt`)
- [x] Toplam **232 test** (birim 164 · entegrasyon 66 · uçtan uca 2)

## Teslim edilen çıktılar

| Çıktı | Konum |
|---|---|
| Test dosyaları | `tests/` (15 test dosyası), yeni: `tests/test_sinir_durumlari.py` |
| Test sonuç raporu | `docs/test-raporu.md` (piramit, senaryolar, kapsam) + GitHub Actions |
| Düzeltilen hata listesi | `docs/test-raporu.md` bölüm 6 (18 hata) ve bölüm 7 (adım adım ayıklama) |

## Kontrol kriterleri

| Kriter | Kanıt |
|---|---|
| Kritik akışlar test ediliyor | `docs/test-raporu.md` bölüm 3: her akış için mutlu yol + hata/sınır |
| Testler geçiyor | `python -m pytest -q` → 232 passed; Actions yeşil |
| Bilinen hatalar kayıtlı | Hata listesi: belirti, kök neden, çözüm, regresyon testi |

## Kavramlar

| Kavram | Bu projede |
|---|---|
| **Birim / entegrasyon testi** | `vkn_gecerli_mi` tek başına ↔ `PATCH` isteği + servis + PostgreSQL birlikte |
| **Edge case** | `29.02.2027`, `12,345`, `-5,00`, 4. hatalı deneme, `sema_id=99999999999` |
| **Regresyon** | Düzeltilen hatanın geri gelmesini yakalayan test (adında H13-x) |
| **Test kapsamı** | `--cov=app`; %100 hedeflenmez (bkz. rapor bölüm 5) |

## Sık yapılan hatalara karşı

| Hata | Bu projede |
|---|---|
| Yalnızca mutlu yolu test etmek | Her akışta hata/sınır senaryoları; H13 hataları tam da böyle bulundu |
| Testleri sona bırakmak | Testler Hafta 4'ten beri her modülle birlikte yazıldı (her hafta sayı arttı: 15 → 41 → 61 → 99 → 127 → 158 → 173 → 190 → 232) |
| Hataları belgelememek | Hata listesi + adım adım ayıklama raporu |

## Sözlü sınav soruları

1. **Birim ve entegrasyon testi farkı nedir?** Birim testi tek bir fonksiyonu yalnız başına dener, veritabanı yok, çok hızlı; örnek: VKN algoritması. Entegrasyon testi parçaları birlikte dener; örnek: düzeltme isteği API'den girip veritabanına kadar gidiyor.
2. **Hangi senaryoları test ettin, neden?** Kritik akışları: kimlik, yükleme, çıkarım, harici API, yapay zekâ, düzeltme/onay ve rapor. Her birinde hem doğru kullanımı hem hatalı ve sınır durumlarını denedim, çünkü hatalar genelde sınırlarda çıkıyor.
3. **Bir sınır durumu örnekle.** 29 Şubat: 2024'te var, 2027'de yok. Ya da kilitlenme: 4 hatalı denemeden sonra doğru parola hâlâ çalışmalı, 5.'de hesap kilitlenmeli.
4. **Bulduğun bir hatayı nasıl ayıkladın?** `-5,00` yazınca 5,00 kaydediliyordu.
   1. Tek komutla hatayı yeniden ürettim.
   2. Katmanları tek tek denedim ve eksi işaretinin `para_bul` içinde kaybolduğunu buldum.
   3. Önce hatayı gösteren testi yazdım; test kırmızı oldu.
   4. `bicim.py`'yi düzelttim; test yeşile döndü ve diğer bütün testler de geçti.
5. **Neden %100 kapsam hedeflenmez?** Kapsam, satırın çalıştığını gösterir, doğru çalıştığını değil. H13-1'in satırı zaten testlerde çalışıyordu ama eksi işaretli girdi hiç denenmemişti. Son yüzdeler çok pahalıdır; önemli olan kritik kurallar için anlamlı senaryolar yazmak.
