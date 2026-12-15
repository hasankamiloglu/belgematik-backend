# Hafta 12 – Raporlama/Bildirim: Çıkarım Kalitesi Raporu

**Geliştirilen modül:** Çıkarım Kalitesi Raporu · Sürüm `v0.11.0`

## Yapılan teknik çalışmalar

- [x] **Doğruluk toplulaştırma:** `rapor_repo.py` (5 SQL sorgusu: özet, alan bazında, yöntem, güven aralığı, günlük), `rapor_servisi.py` (metrikler, az veri, uyarılar)
- [x] **Grafikler:** React **Rapor** sayfası. Alan bazında doğruluk, güven kalibrasyonu, yöntem karşılaştırması ve günlük grafik var; her grafiğin tablo görünümü de var.
- [x] **Dışa aktarma:** `GET /api/rapor/kalite.csv` (Türkçe Excel uyumlu)
- [x] **Bildirim:** rapor üstünde uyarılar (düşük doğruluklu alan, 7 günden eski bekleyen kayıt, iyimser güven)
- [x] Migration 009 (`ilk_guven`), `python manage.py ornek-rapor` (sentetik örnek veri)
- [x] Toplam **190 test** (17 yeni)

## Teslim edilen çıktılar

| Çıktı | Konum |
|---|---|
| Çalışan rapor/pano | Menü → **Rapor** · `src/pages/RaporSayfasi.jsx`, `src/components/Grafikler.jsx` |
| Bildirimler | Rapor sayfasının üstü · `rapor_servisi.uyarilar()` |
| Açıklama | `docs/rapor.md` |

## Kontrol kriterleri

| Kriter | Kanıt |
|---|---|
| Hesaplar doğru | `test_rapor_sayilari_elle_hesaplananla_ayni`: elle hesaplanan küçük veride her sayı tek tek kontrol ediliyor |
| Görseller okunaklı | 0–100 sabit ölçek, değer + n etiketi, lejant, tablo görünümü, telefon genişliğinde de çalışıyor |
| Dışa aktarma çalışıyor | `test_kapsam_tum_yetki_ve_csv`, `test_csv_turkce_excel_bicimi` |

## Kavramlar

| Kavram | Bu projede |
|---|---|
| **Toplulaştırma** | `count(*) FILTER (WHERE ...)`, `GROUP BY`, `DISTINCT ON` ile her belgenin son çıkarımı, `generate_series` ile boş günler |
| **Görselleştirme** | Tek eksen, sabit ölçek, renk körlüğüne uygun renkler, tablo görünümü |
| **Raporlama** | Ekran ve CSV aynı fonksiyondan üretiliyor |

## Sık yapılan hatalara karşı

| Hata | Bu projede |
|---|---|
| Yanıltıcı görsel | Yüzde ölçeği 0'dan başlıyor; n yazıyor; az veri etiketleniyor |
| Yanlış toplulaştırma | Tekrar işlenen belge bir kez sayılıyor (test var); onaylanmamış kayıt doğruluğa katılmıyor |
| Eksik veriyi göz ardı etmek | Veri yoksa "—"; bulunamayan alan ayrı sayılıyor; bilinmeyen ilk güven kalibrasyona katılmıyor |

## Sözlü sınav soruları

1. **Doğruluğu nasıl ölçtün?** Onaylanmış kayıtlara bakıyorum. Kullanıcının düzeltmediği alan "doğru", düzelttiği "yanlış". Alan doğruluğu = düzeltilmeyen alan ÷ toplam alan. Onaylanmamış kayıtları saymıyorum, çünkü henüz kimse kontrol etmedi.
2. **Hangi alan en çok düzeltildi?** Raporda "En çok düzeltilen alan" kartı gösteriyor. Örnek veride **toplam tutar**: "ODENECEK" etiketli fişlerde kural tabanlı yöntem toplamı bulamadı.
3. **Hangi metrikleri neden seçtin?**
   - Alan doğruluğu: genel başarı.
   - Belge doğruluğu: kullanıcının iş yükü.
   - Alan bazında doğruluk: neyi düzelteceğimizi gösterir.
   - Güven kalibrasyonu: güven skoru güvenilir mi?
   - Yöntem karşılaştırması: kural ile yapay zekâ.
4. **Görseli hangi veriden ürettin?** `cikarim_kayitlari`, `cikarim_degerleri` ve `duzeltme_gecmisi` tablolarından. Her belgenin son çıkarımı alınıyor. Grafik ve CSV aynı backend fonksiyonundan geliyor.
5. **Yanlış/eksik veri sonucu nasıl etkiler?**
   - Az örnek varsa oran oynak olur; bu yüzden n gösteriyorum ve n < 5 ise "az veri" yazıyorum.
   - Veri yoksa 0 değil "—" yazıyorum.
   - Boş gelen alanı "bulunamadı" olarak ayrıca sayıyorum.
