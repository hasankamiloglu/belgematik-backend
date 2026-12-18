-- =====================================================================
-- MIGRATION 010: Sistem şemaları (canlıya alma, v1.1.0)
-- =====================================================================
-- SORUN: fis / fatura / kartvizit şemaları sadece ÖRNEK VERİ (seed) ile geliyordu.
-- Canlı sunucuda seed ÇALIŞTIRILMAZ: seed bilinen parolalı örnek hesaplar
-- (yonetici@ornek.test / Deneme123) oluşturur, bu canlıda güvenlik açığı olur.
-- Seed'siz kurulumda şema olmadığı için kimse belge işleyemiyordu.
--
-- ÇÖZÜM: Sistem şemaları artık bir migration. Böylece her kurulumda (canlı dahil)
-- otomatik gelir. TEKRAR çalıştırılabilir: şema/alan zaten varsa hiçbir şey eklemez
-- (yerelde seed'le kurulmuş veritabanları etkilenmez).
-- Seed hâlâ aynı şemaları kendisi yeniden oluşturur (önce TRUNCATE eder).
-- =====================================================================

INSERT INTO semalar (kullanici_id, ad, aciklama, sistem_semasi_mi)
SELECT NULL, y.ad, y.aciklama, true
FROM (VALUES
    ('fis',       'Market / akaryakıt fişleri'),
    ('fatura',    'e-Fatura ve kağıt faturalar'),
    ('kartvizit', 'İş kartları')
) AS y(ad, aciklama)
WHERE NOT EXISTS (SELECT 1 FROM semalar s WHERE s.ad = y.ad AND s.sistem_semasi_mi);

-- Alanlar: db/seed/ornek_veri.sql ile AYNI liste (anahtar kelimeler Hafta 7'den)
INSERT INTO sema_alanlari (sema_id, alan_adi, veri_tipi, zorunlu_mu, dogrulama_kurali, anahtar_kelimeler, sira)
SELECT s.id, a.alan_adi, a.veri_tipi, a.zorunlu_mu, a.kural, a.kelimeler, a.sira
FROM semalar s
JOIN (VALUES
    ( 1, 'fis', 'firma_adi',     'metin', true,  NULL,              NULL),
    ( 2, 'fis', 'vergi_no',      'metin', true,  '^[0-9]{10,11}$',  'VKN,V.K.N,VERGI NO,VERGI NUMARASI,V.D,VD,TCKN'),
    ( 3, 'fis', 'tarih',         'tarih', true,  NULL,              'TARIH,TARİH,TAR'),
    ( 4, 'fis', 'fis_no',        'metin', false, NULL,              'FIS NO,FİŞ NO,FIS,FİŞ,BELGE NO'),
    ( 5, 'fis', 'kdv_orani',     'sayi',  false, NULL,              'KDV %,KDV,%'),
    ( 6, 'fis', 'kdv_tutari',    'para',  true,  NULL,              'TOPKDV,TOPLAM KDV,KDV TUTARI,HESAPLANAN KDV,KDV,-MATRAH,-HARIC'),
    ( 7, 'fis', 'toplam_tutar',  'para',  true,  NULL,              'GENEL TOPLAM,ODENECEK TUTAR,TOPLAM,TUTAR,-ARA,-KDV,-MATRAH'),
    ( 8, 'fatura', 'firma_adi',    'metin', true,  NULL,             NULL),
    ( 9, 'fatura', 'vergi_no',     'metin', true,  '^[0-9]{10,11}$', 'VKN,V.K.N,VERGI NO,VERGI NUMARASI,V.D,VD,TCKN'),
    (10, 'fatura', 'fatura_no',    'metin', true,  NULL,             'FATURA NO,FATURA NUMARASI,FATURA'),
    (11, 'fatura', 'tarih',        'tarih', true,  NULL,             'FATURA TARIHI,TARIH,TARİH'),
    (12, 'fatura', 'matrah',       'para',  true,  NULL,             'MATRAH,KDV HARIC,ARA TOPLAM'),
    (13, 'fatura', 'kdv_tutari',   'para',  true,  NULL,             'HESAPLANAN KDV,TOPLAM KDV,KDV TUTARI,KDV,-MATRAH,-HARIC'),
    (14, 'fatura', 'toplam_tutar', 'para',  true,  NULL,             'GENEL TOPLAM,ODENECEK TUTAR,TOPLAM,TUTAR,-ARA,-KDV,-MATRAH'),
    (15, 'kartvizit', 'ad_soyad', 'metin', true,  NULL, NULL),
    (16, 'kartvizit', 'firma',    'metin', false, NULL, NULL),
    (17, 'kartvizit', 'telefon',  'metin', false, NULL, 'TEL,TELEFON,GSM,CEP,MOBIL'),
    (18, 'kartvizit', 'email',    'metin', false, NULL, 'E-POSTA,EPOSTA,E-MAIL,EMAIL,MAIL')
) AS a(sira, sema_adi, alan_adi, veri_tipi, zorunlu_mu, kural, kelimeler)
    ON s.ad = a.sema_adi AND s.sistem_semasi_mi
WHERE NOT EXISTS (SELECT 1 FROM sema_alanlari x WHERE x.sema_id = s.id)
ORDER BY a.sira;
