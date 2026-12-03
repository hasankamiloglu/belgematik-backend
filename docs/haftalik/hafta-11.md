# Hafta 11 – İleri Modül: Düzeltme Arayüzü

**Geliştirilen modül:** Düzeltme Arayüzü Modülü · Sürüm `v0.10.0`

## Yapılan teknik çalışmalar

- [x] **Düzeltme arayüzü:** her alanda "Düzelt" (satır içinde), düşük güvenli alanda "✓ Doğru"
- [x] **Onay:** "Sonucu onayla"; engel varsa 409 + nedenler; onaylı kayıt kilitli; "Onayı kaldır"
- [x] **Kayıt:** değer + kontrol bilgisi + düzeltme geçmişi (eski → yeni, kim, ne zaman); tek transaction, `FOR UPDATE` kilidi
- [x] Migration 008, `duzeltme_servisi.py`, `duzeltme_repo.py`, `onay_kurallari.py`, `validation/bicim.py`
- [x] Toplam **173 test** (15 yeni)
- [x] **Kendi eklediğim iş kuralı:** 1 yıldan eski fiş onaylanamaz (`onay_kurallari.py`)

## Teslim edilen çıktılar

| Çıktı | Konum |
|---|---|
| Çalışan Düzeltme Arayüzü Modülü | Belgelerim → Verileri gör → Düzelt / Sonucu onayla |
| İlgili kod | `app/services/duzeltme_servisi.py`, `app/services/validation/onay_kurallari.py`, `src/components/AlanSatiri.jsx`, `OnayBolumu.jsx` |
| Kısa açıklama | `docs/duzeltme.md` |

## Kontrol kriterleri

| Kriter | Kanıt |
|---|---|
| Modül çalışıyor | KDV'si hatalı fiş: düzelt → kurallar geçer → onayla → kilitli (`test_tam_akis_...`) |
| Doğrulama/iş kuralları uygulanıyor | Geçersiz VKN, olmayan tarih, gelecek tarih, 0 tutar, boş zorunlu alan → 400 ve kaydedilmez |
| Önceki modüllerle tutarlı | Aynı doğrulayıcı (H7), sahiplik (H6), kimlik (H5), düşük güven (H10) |

## Kavramlar

| Kavram | Bu projede |
|---|---|
| **Veri modeli** | `cikarim_kayitlari 1-N cikarim_degerleri 1-N duzeltme_gecmisi`; durum makinesi: bekliyor → duzeltildi → onaylandi |
| **İş kuralı/doğrulama** | Kullanıcı girdisi de doğrulanır; onay için 3 şart; onaylı kayıt değişmez/silinmez |
| **Modülerlik** | Onay kararı veritabanından bağımsız `onay_kurallari.py`'de; biçimlendirme ortak `bicim.py`'de |

## Sık yapılan hatalara karşı

| Hata | Bu projede |
|---|---|
| Doğrulamayı atlamak | Her düzeltme `alan_dogrula`dan geçer; sonra tüm kurallar yeniden çalışır |
| Erişim/sahiplik kontrolünü unutmak | Tüm uçlarda `belge_servisi.getir` → başkasınınsa 404 (test var) |
| İlişkili kayıtları yönetmemek | Geçmiş CASCADE ile silinir; onaylı belge silinemez; kullanıcı silinirse SET NULL |

## Sözlü sınav soruları

1. **Düzeltmeyi nasıl kaydettin?** PATCH isteğiyle. Değer önce biçimlendiriliyor ve doğrulanıyor; geçerliyse kaydediliyor ve geçmişe eski/yeni değer yazılıyor. Sonra tüm kurallar yeniden çalışıyor. Hepsi tek transaction'da ve kayıt kilitli.
2. **Onay akışını nasıl kurdun?** Onay için üç şart var: alanlar geçerli, kurallar tutuyor, düşük güvenli alanlar kontrol edilmiş. Şart sağlanmazsa 409 ve neden listesi dönüyor. Onaylı kayıt kilitleniyor; düzeltmek için önce onay kaldırılıyor.
3. **Verisini nasıl modelledin?** Çıkarım kaydı → alan değerleri → düzeltme geçmişi (1-N-N). Kayda `onaylandi` durumu ve onay tarihi, değerlere `kontrol_edildi` eklendi. CHECK kısıtları tutarsız veriyi engelliyor.
4. **Hangi iş kuralı, neden?** Onaylı kayıt değiştirilemez ve silinemez, çünkü muhasebeye giden veri sonradan değişmemeli. Kullanıcının girdisi de doğrulanıyor, çünkü insan da hata yapar.
5. **Diğer modüllerle nasıl entegre ettin?** Hafta 7'nin doğrulayıcısını, Hafta 6'nın sahiplik kontrolünü ve Hafta 5'in kimliğini kullandım. Hafta 10'un düşük güven işareti onayı engelliyor.
