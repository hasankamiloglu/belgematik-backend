# Çıkarım Kalitesi Raporu (Hafta 12)

Soru: **Sistem belgeleri ne kadar doğru okuyor, hangi alanda zorlanıyor?**
Menüde **Rapor** sayfası. Aynı rapor CSV olarak da indirilebilir (Excel'de açılır).

## 1. Doğruluk nasıl ölçülüyor?

Bir alanın doğru olup olmadığını ancak **insan kontrol ettikten sonra** biliriz. Hafta 11'deki onay akışı bunu sağlıyor:

| Onaylanmış kayıtta alan… | Anlamı |
|---|---|
| düzeltilmeden kabul edildi | Sistem **doğru** okumuş |
| kullanıcı tarafından düzeltildi | Sistem **yanılmış** veya bulamamış |

Onaylanmamış kayıtlar doğruluğa **katılmaz**, çünkü henüz kimse bakmadı. Onlar raporda sadece "bekleyen" olarak görünür.

## 2. Metrikler ve neden seçildikleri

| Metrik | Formül | Neden? |
|---|---|---|
| **Alan doğruluğu** | düzeltilmeyen alan ÷ onaylı kayıtlardaki alan | Sistemin genel başarısı |
| **Belge doğruluğu** | hiç düzeltme gerekmeden onaylanan belge ÷ onaylanan belge | Kullanıcının iş yükü: kaç belgeye hiç dokunmadı? |
| **Onay oranı** | onaylanan ÷ toplam çıkarım | Ne kadar iş bitti? |
| **Alan bazında doğruluk** | her alan için ayrı | Hangi alan sorunlu? Şemadaki anahtar kelimeleri o alan için iyileştiririz |
| **Bulunamama oranı** | ilk çıkarımda boş gelen ÷ çıkarım | "Yanlış okuma" ile "hiç bulamama" farklı sorunlardır |
| **Güven kalibrasyonu** | ilk güven aralığına göre gerçek doğruluk | "%90 eminim" dediğinde gerçekten %90 doğru mu? Değilse güven skoru yanıltıcıdır |
| **Yöntem karşılaştırması** | kural tabanlı ve yapay zekâ için ayrı doğruluk | Hafta 7 ile Hafta 10'u karşılaştırır |
| **En çok düzeltilen alan** | düzeltme sayısı en yüksek alan (eşitse doğruluğu düşük olan) | Önce neyi iyileştireceğimizi gösterir |

**İlk güven (`ilk_guven`, migration 009):** Kullanıcı bir alanı düzeltince güven 1 olur (Hafta 11). Kalibrasyon için çıkarım anındaki güven ayrıca saklanıyor ve düzeltmeyle değişmiyor.

## 3. Doğru toplulaştırma: dikkat edilen tuzaklar

| Tuzak | Çözüm |
|---|---|
| Aynı belge 3 kez işlendiyse 3 kez sayılır | Her belgenin **son** çıkarımı alınır (`DISTINCT ON (belge_id)`) |
| Onaylanmamış kayıt "doğru" sayılır | Doğruluk **sadece onaylı kayıtlarda** hesaplanır |
| Veri yokken %0 gösterilir ("hepsi yanlış" gibi görünür) | Payda 0 ise **"—"** gösterilir, 0 yazılmaz |
| 2 belgeden %100 çıkar, anlamlı sanılır | Her oranın yanında **n** (örnek sayısı) yazar; n < 5 ise **"az veri"** etiketi çıkar ve bu durumda uyarı verilmez |
| İşlem olmayan günler grafikten kaybolur | `generate_series` ile her gün listelenir; boş gün 0 olarak görünür |
| Yüzde çubuğu en düşük değerden başlar, fark büyük görünür | Yüzde çubukları **her zaman 0–100** ölçeğinde |
| Gün sınırı yanlış (UTC) | Günler Türkiye saatine göre hesaplanır |

## 4. Eksik veri sonucu nasıl etkiler?

- **Boş gelen alan** "bulunamadı" olarak ayrıca sayılır. Kullanıcı onu doldurduysa doğruluğu da düşürür, çünkü sistem o alanı bulamamıştır.
- **Az onaylı kayıt** varsa oranlar oynak olur: tek bir düzeltme %50'yi %100 yapabilir. Bu yüzden ekranda n gösteriliyor.
- **Hiç onaylı kayıt yoksa** doğruluk ölçülemez. Rapor bunu bir bilgi mesajıyla söyler ve sayı uydurmaz.
- Hafta 11'den önce düzeltilmiş alanların ilk güveni bilinmiyor (NULL). Bu alanlar kalibrasyona **katılmaz**; bilinmeyen değer 1.0 sayılmaz.

## 5. Bildirimler (uyarılar)

Rapor açılınca, kullanıcının dikkat etmesi gereken durumlar sayfanın üstünde gösterilir:

| Uyarı | Koşul |
|---|---|
| "… alanı onaylı kayıtların %X'inde düzeltildi" | Alan doğruluğu < %80 ve n ≥ 5 |
| "N kayıt 7 günden uzun süredir onay bekliyor" | Bekleyen kayıt 7 günden eski |
| "Güven skoru fazla iyimser" | Güveni %90+ olan alanların doğruluğu < %90 |
| "Onaylanmış kayıt yok; doğruluk ölçülemez" | Aralıkta onaylı kayıt yok |

## 6. Dışa aktarma (CSV)

`GET /api/rapor/kalite.csv`: ekrandaki raporun aynısı (aynı fonksiyon üretiyor, sayılar farklı olamaz).

Türkçe Excel'de doğru açılması için:
- ayırıcı `;` kullanılıyor,
- ondalık ayırıcı `,` (örnek: `92,9`),
- dosyanın başında **BOM** var; yoksa Ş, İ, ğ harfleri bozuk görünür.

## 7. API

| Uç | Parametreler |
|---|---|
| `GET /api/rapor/kalite` | `baslangic`, `bitis` (YYYY-AA-GG, varsayılan son 30 gün, en fazla 1 yıl), `sema_id`, `kapsam=kendi|tum` |
| `GET /api/rapor/kalite.csv` | aynı |

`kapsam=tum` (bütün kullanıcılar) sadece **yönetici** içindir; normal kullanıcı isterse 403 döner. Normal kullanıcı sadece kendi belgelerinin raporunu görür.

## 8. Örnek veri

```
python manage.py ornek-rapor        # 14 sentetik fiş (sayı verilebilir: ornek-rapor 20)
```
Fişler gerçek akıştan geçer: çizilir → yüklenir → Tesseract ile okunur → doğrulanır. Ardından komut bir kullanıcı gibi davranır: yanlış okunan alanları düzeltir, fişlerin çoğunu onaylar.

Fişlerin yaklaşık üçte biri bilerek zor düzende çizilir. Bunlarda tarih "12 EKIM 2026" şeklinde yazılır, firma adının üstünde "HOSGELDINIZ" satırı bulunur veya toplam "ODENECEK" etiketiyle verilir. Böylece rapor gerçekçi hatalar gösterir. Kişisel veri yok; her şey uydurma.

## 9. Grafikler

Grafik kütüphanesi kullanılmadı; çubuklar HTML, günlük grafik SVG (`src/components/Grafikler.jsx`). Tasarım kuralları:
- Tek eksen kullanılıyor (iki farklı ölçek aynı grafikte yok).
- Renkler renk körlüğünde de ayırt edilebiliyor (mavi / turuncu).
- Renk tek başına anlam taşımıyor: lejant ve ⚠ işaretiyle "düşük" yazısı var.
- Fareyle üstüne gelince değer gösteriliyor.
- Her grafiğin altında "Tablo olarak göster" bölümü var.
