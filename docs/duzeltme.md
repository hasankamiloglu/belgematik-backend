# Düzeltme Arayüzü Modülü (Hafta 11)

OCR veya yapay zekâ bazen yanlış okur. Kullanıcı sonucu ekranda **düzeltir**, sonra **onaylar**.
Onaylanan veri muhasebeye gidecek veridir; bu yüzden kilitlenir.

## 1. Akış

```
Verileri çıkar ──▶ durum: bekliyor / dogrulandi
        │
        ▼
 [Düzelt] bir alan ──▶ biçim ──▶ ALAN DOĞRULAMA ──✗──▶ 400, KAYDEDİLMEZ (satırda hata mesajı)
        │                                   │
        │                                   ✓
        │                                   ▼
        │               kaydet + düzeltme geçmişine yaz
        │                                   ▼
        │           BÜTÜN alanlar + iş kuralları yeniden doğrulanır
        │                                   ▼
        │                durum: bekliyor / duzeltildi / dogrulandi
        ▼
 [Sonucu onayla] ──▶ engel var mı? ──evet──▶ 409 + engellerin listesi
                              │
                              hayır
                              ▼
                    durum: onaylandi  🔒 (düzeltilemez · yeniden işlenemez · silinemez)
                              │
                     [Onayı kaldır] ──▶ tekrar düzeltilebilir
```

## 2. API

| Uç | Gövde | Cevap |
|---|---|---|
| `PATCH /api/belgeler/<id>/cikarim/alanlar/<alan_id>` | `{"deger": "15,00"}` | Güncel sonuç. Geçersizse 400 |
| `POST /api/belgeler/<id>/cikarim/onayla` | – | Güncel sonuç. Engel varsa 409 + `ayrintilar` |
| `POST /api/belgeler/<id>/cikarim/onayi-kaldir` | – | Güncel sonuç |
| `GET /api/belgeler/<id>/cikarim/gecmis` | – | `{"gecmis": [...]}` |

Hepsi giriş ister. Başkasının belgesinde **404** döner.

Aynı değer gönderilirse değer değişmez, alan sadece **"kontrol edildi"** olarak işaretlenir. Ekrandaki "✓ Doğru" butonu bunu yapar ve düşük güvenli alanlarda kullanılır.

## 3. Veri modeli (migration 008)

```
cikarim_kayitlari 1 ──── N cikarim_degerleri 1 ──── N duzeltme_gecmisi
  + durum: ... 'onaylandi'     + kontrol_edildi          islem: duzeltme | kontrol
  + onaylayan_id → kullanicilar  + duzeltme_tarihi          eski_deger, yeni_deger
  + onay_tarihi                  (duzeltildi_mi Hafta 4'ten)  kullanici_id → kullanicilar
```

| Kısıt | Neden |
|---|---|
| `chk_onay_tutarli`: `onaylandi` ⇔ `onay_tarihi` dolu | Onaylı olup tarihi olmayan veya tarihi olup onaylı olmayan kayıt oluşamaz |
| `chk_kontrol_degismez`: `kontrol` işleminde eski = yeni | "Kontrol" kaydı değeri değiştiremez |
| `duzeltme_gecmisi` → `cikarim_degerleri` **CASCADE** | Belge silinirse geçmişi de silinir; sahipsiz satır kalmaz |
| `kullanici_id` / `onaylayan_id` → **SET NULL** | Kullanıcı silinse bile geçmiş satırı kalır |
| `SELECT ... FOR UPDATE` | Aynı kayıt iki sekmeden aynı anda düzeltilirse veya onaylanırsa karışmasın |

## 4. İş kuralları

| # | Kural | Nerede | Hatalıysa |
|---|---|---|---|
| 1 | Sadece belgenin sahibi düzeltir/onaylar | `belge_servisi.getir` | 404 |
| 2 | Kullanıcının girdiği değer de **doğrulanır** (zorunlu, tip, VKN/TCKN kontrol hanesi, tarih geleceğe ait olamaz, tutar > 0, regex) | `alan_dogrula` (Hafta 7) | 400, kaydedilmez |
| 3 | Bir alan değişince **bütün iş kuralları** yeniden çalışır (KDV hesabı, Matrah + KDV = Toplam) | `duzeltme_servisi._yeniden_dogrula` | durum `bekliyor` |
| 4 | Onay için: tüm alanlar geçerli + tüm kurallar tutuyor + düşük güvenli alanlar kontrol edilmiş | `onay_kurallari.onay_engelleri` | 409 + liste |
| 5 | Onaylı kayıt **düzeltilemez** | `duzeltme_servisi.duzelt` | 409 |
| 6 | Onaylı belge **yeniden işlenemez** (onaylı sonuç ezilmesin) | `cikarim_servisi.belge_isle` | 409 |
| 7 | Onaylı belge **silinemez** | `belge_servisi.sil` | 409 |
| 8 | Her değişiklik geçmişe yazılır (eski → yeni, kim, ne zaman) | `duzeltme_repo.gecmis_ekle` | – |
| 9 | **1 yıldan eski fiş onaylanamaz** (öğrencinin kendi eklediği kural) | `onay_kurallari.onay_engelleri` | onay engeli |

**Neden kullanıcı girdisi de doğrulanıyor?** İnsan da yazım hatası yapar. Vergi numarasında bir rakam yanlış yazılırsa kontrol hanesi algoritması bunu yakalar. Doğrulamayı atlamak bu haftanın "sık yapılan hata"larından biridir. Hafta 4'teki `deger_duzelt` örneği değeri körü körüne "geçerli" işaretliyordu; bu düzeltildi.

## 5. Önceki modüllerle entegrasyon

| Modül | Bu modülde nasıl kullanılıyor |
|---|---|
| Hafta 4 – veritabanı | `cikarim_degerleri.duzeltildi_mi` kolonu ve N-N yapı; yeni tablo aynı yapıya bağlandı |
| Hafta 5 – kimlik | Kullanıcı id'si token'dan alınır; geçmişte "kim" bilgisi |
| Hafta 6 – belgeler | Sahiplik kontrolü; onaylı belgenin silinmesi engellendi |
| Hafta 7 – doğrulama | Aynı `alan_dogrula` ve `dogrula` fonksiyonları (kod tekrarı yok) |
| Hafta 10 – yapay zekâ | Değer biçimlendirme ortak modüle (`validation/bicim.py`) taşındı; düşük güven işareti onayı engelliyor |

## 6. Ekran (React)

- `AlanSatiri.jsx`: satır içinde düzenleme (Enter = kaydet), hata mesajı satırın altında, düşük güvenli alanda "✓ Doğru", "✎ düzeltildi" rozeti.
- `OnayBolumu.jsx`: "Sonucu onayla" (engel varsa kapalı ve nedenleri listelenir), "Onaylandı" kutusu ve "Onayı kaldır" butonu, düzeltme geçmişi tablosu.
