# Hafta 15 – Final Entegrasyon ve Savunma Hazırlığı

**Geliştirilen modül:** Final sürüm · Sürüm **`v1.0.0`** (iki depo)

## Yapılan teknik çalışmalar

- [x] **Son entegrasyon:** bütün modüller tek senaryoda birlikte çalışıyor. Yeni test `test_final_tum_moduller_tek_senaryoda` şunları sırayla yapıyor: hazırlık kontrolü, kayıt ve giriş, yükleme, OCR ve çıkarım, negatif tutarın reddi (H13-1), düzeltme ve geçmiş, başka kullanıcının belgeyi görememesi, onay ve kilit, rapor (6/7 doğruluk), CSV, çıkış.
- [x] **Uçtan uca doğrulama:** aynı akış tarayıcıda da baştan sona denendi (yükle → çıkar → KDV hatası → düzelt → onayla → rapor). Provada 2 küçük sorun bulundu ve düzeltildi (aşağıda).
- [x] **Son sürüm etiketleme:** `v1.0.0`; backend, frontend ve CHANGELOG aynı sürümde.
- [x] **Savunma hazırlığı:** final raporu (`docs/final-rapor.md`), demo senaryosu (`docs/demo-senaryosu.md`), sunum (10 slayt), demo belgeleri (`docs/demo/`).

**Bilinçli karar:** "Son gün büyük değişiklik yapmamak" için bu hafta yeni özellik **eklenmedi**. Kod değişikliği sadece provada bulunan 2 küçük düzeltme ve sürüm numarası.

| No | Sorun | Nasıl bulundu | Düzeltme |
|---|---|---|---|
| H15-1 | Düzelt'e basınca eski değer kutuda kalıyor, imleç sona geliyordu. "25,00" yazan kutuya "15,00" yazılınca "25,0015,00" oluyordu. | Demo provası | Kutu açılınca eski değer seçili geliyor; yazılan yeni değer onun yerine geçiyor. |
| H15-2 | Ana sayfa "Excel/JSON olarak verir" diyordu; belge verisini indirme yok, sadece rapor CSV'si var. | Final kontrolü: ekrandaki her iddia gerçek mi? | Metin ve adımlar gerçeğe göre düzeltildi (Onayla → Rapor). |

## Öğrencinin kendi bölümü

- [ ] Demoyu kendi bilgisayarında **en az 2 kez prova et** ve süre tut (hedef 8 dk). `docs/demo-senaryosu.md` §0'daki listeyi kullan.
- [ ] Slaytları **kendi cümlelerinle** anlat; slayt notlarını ezberleme, sadece hatırlatıcı olarak kullan.
- [ ] Aşağıdaki 5 soruyu sesli cevapla. Takıldığın yerde ilgili belgeye bak: final raporu §5–§9.

## Sözlü sınav soruları

**1. Sistemin tamamını uçtan uca anlat.**
1. Kullanıcı kayıt olur ve giriş yapar; parola şifrelenmiş saklanır, giriş JWT token ile yapılır.
2. Fişin fotoğrafını yükler. Sistem dosya türünü ve boyutunu kontrol eder, kalite puanı verir, görseli okunur hale getirir.
3. "Verileri çıkar" deyince OCR metni okur (Tesseract veya OCR.space). Alanlar anahtar kelimelerle ya da Gemini ile bulunur.
4. Her değer biçime çevrilir ve kurallardan geçer: vergi no algoritması, KDV = toplam × oran.
5. Kullanıcı yanlışları düzeltir ve onaylar; onaylanan kayıt kilitlenir.
6. Onaylı kayıtlardan doğruluk raporu çıkar ve CSV olarak Excel'e alınır.

Altta PostgreSQL var. Mimari üç katmanlı: API, servis, veri. 253 test bunu her push'ta kontrol ediyor.

**2. Mimari kararlarının artı ve eksileri?**
- *Saf SQL:* SQL'i öğrendim ve tam kontrolümdeydi. Eksisi daha çok kod yazmak ve injection'a dikkat etmek gerekti.
- *Üç katman:* test etmesi kolay. Eksisi küçük bir iş için bile 3 dosyaya dokunmak.
- *Hibrit çıkarım:* internet ve anahtar olmadan da çalışıyor. Eksisi kural yönteminin alışılmadık fişlerde zayıf olması.
- *Senkron OCR:* basit. Eksisi çok kullanıcıda tıkanması; bugün olsa kuyruk kullanırdım.

**3. Yapay zekâyı nerede, neden kullandın?**
- *Ürünün içinde:* kuralların zorlandığı belgelerde Gemini alanları çıkarıyor. Çıktısına güvenmiyorum: JSON şeması, biçim kontrolü ve "bu değer OCR metninde var mı" kontrolü var. Model ve istem sürümü kaydediliyor.
- *Geliştirmede:* eşli programlama olarak kullandım. Hepsi `ai-kullanim-gunlugu.md`'de yazılı; yapay zekânın yaptığı 7 hata ve nasıl fark ettiğim de orada. Kendi kısımlarım: istem kuralı 8, 1 yıllık fiş kuralı, H13-1 hata ayıklaması, testler, demo.

**4. Projeni nasıl ölçeklendirirsin?**
- OCR'ı kuyruğa alırım (Redis + işçi süreçler); kullanıcı beklemez.
- Dosyaları sunucu diski yerine nesne depolamaya koyarım (S3).
- Birden çok sunucu ve önüne yük dengeleyici; kod zaten durumsuz (JWT).
- Veritabanına bağlantı havuzu, ağır raporlar için ayrı okuma kopyası.

**5. Yeniden yapsan neyi farklı yapardın?**
- Canlıya erken alırdım, vize sürümünde.
- OCR'ı baştan arka planda çalıştırırdım.
- Zor fiş örneklerini erken toplardım; kurallar ona göre yazılırdı.
- API sözleşmesini (OpenAPI) önce yazardım.
- Erişilebilirliği baştan düşünürdüm.

## Jüriden gelebilecek ek sorular (kısa cevaplar)

| Soru | Cevap |
|---|---|
| Bu kodu sen mi yazdın? | Yapay zekâyla eşli çalıştım ve hepsini günlüğe yazdım. Her hafta kodu çalıştırdım, test ettim, kendi kısımlarımı yaptım. Her modülü açıp anlatabilirim. |
| Bir belge kaç saniyede işleniyor? | Tesseract ile 1–2 saniye; yapay zekâ ile birkaç saniye daha. |
| Doğruluk ne kadar? | Rapor sayfasındaki alan doğruluğunu söyle (örnek, sentetik veri). En zayıf alan toplam tutar, çünkü bazı fişlerde etiket "ÖDENECEK" gibi farklı yazıyor. Gerçek fişte sonuç değişir. |
| Güvenlik? | Parola PBKDF2 ile saklanıyor. 5 hatalı denemede hesap kilitleniyor. JWT token çıkışta iptal ediliyor. Herkes yalnızca kendi belgesini görüyor. Şifreler sadece `.env`'de duruyor. |
| KVKK? | Sadece sentetik veri kullandım. Gerçek fiş yüklenmedi; yüklemeler Git'e gitmiyor. |
| Neden Flask, neden React? | Flask küçük ve anlaşılır, Python'un OCR ve görsel kütüphaneleri hazır. React ekranı bileşenlere bölüyor. |
| Test kapsamı %93, neden %100 değil? | Kapsam doğruluk değildir; H13-1 hatasının satırı da kapsamdaydı. Kalan satırlar disk dolması gibi zor üretilen hatalar. |
| Canlıda mı? | Hayır. Dağıtıma hazırlık yapıldı: ortam kontrolleri, Dockerfile, plan. Dockerfile henüz çalıştırılıp denenmedi. |
