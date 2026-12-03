-- =====================================================================
-- MIGRATION 008: Düzeltme arayüzü, onay akışı ve düzeltme geçmişi (Hafta 11)
-- =====================================================================
-- Kullanıcı, OCR'ın / yapay zekânın çıkardığı alanları ekranda düzeltir ve
-- sonucu ONAYLAR. Onaylanan kayıt kilitlenir (muhasebeye gidecek veri değişmesin).
--
-- DURUMLAR (cikarim_kayitlari.durum):
--     bekliyor    -> sorun var: geçersiz alan, tutmayan iş kuralı veya
--                    kontrol edilmemiş düşük güvenli alan
--     dogrulandi  -> sorun yok (otomatik çıkarım doğrudan geçti)
--     duzeltildi  -> sorun yok ve en az bir alan kullanıcı tarafından düzeltildi
--     onaylandi   -> kullanıcı onayladı; KİLİTLİ (düzeltilemez, yeniden işlenemez, silinemez)
-- =====================================================================


-- 1) ÇIKARIM KAYDI: 'onaylandi' durumu + kim / ne zaman onayladı
ALTER TABLE cikarim_kayitlari DROP CONSTRAINT IF EXISTS cikarim_kayitlari_durum_check;
ALTER TABLE cikarim_kayitlari
    ADD CONSTRAINT chk_cikarim_durum
        CHECK (durum IN ('bekliyor', 'dogrulandi', 'duzeltildi', 'onaylandi')),
    ADD COLUMN onaylayan_id INTEGER REFERENCES kullanicilar(id) ON DELETE SET NULL,
    ADD COLUMN onay_tarihi  TIMESTAMPTZ;

-- Tutarlılık: onay tarihi SADECE onaylanmış kayıtta dolu olabilir (ve dolu olmalı)
ALTER TABLE cikarim_kayitlari
    ADD CONSTRAINT chk_onay_tutarli CHECK ((durum = 'onaylandi') = (onay_tarihi IS NOT NULL));


-- 2) ALAN DEĞERLERİ: kontrol bilgisi
--    kontrol_edildi -> kullanıcı bu alana baktı (düzeltti VEYA "doğru" dedi)
--    duzeltildi_mi  -> (Hafta 4'ten beri var) kullanıcı değeri DEĞİŞTİRDİ
--    Düşük güvenli bir alan kontrol edilmeden kayıt onaylanamaz.
ALTER TABLE cikarim_degerleri
    ADD COLUMN kontrol_edildi  BOOLEAN NOT NULL DEFAULT false,
    ADD COLUMN duzeltme_tarihi TIMESTAMPTZ;


-- 3) DÜZELTME GEÇMİŞİ: her değişikliğin eski ve yeni hali (denetim izi / audit log)
--    Neden? "Bu tutarı kim, ne zaman, neyden neye değiştirdi?" sorusu cevaplanabilsin.
--    Değer silinirse (çıkarım/belge silinirse) geçmişi de silinir: CASCADE.
CREATE TABLE duzeltme_gecmisi (
    id               INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    cikarim_deger_id INTEGER NOT NULL REFERENCES cikarim_degerleri(id) ON DELETE CASCADE,
    kullanici_id     INTEGER REFERENCES kullanicilar(id) ON DELETE SET NULL,
    islem            VARCHAR(10) NOT NULL CHECK (islem IN ('duzeltme', 'kontrol')),
    eski_deger       TEXT,
    yeni_deger       TEXT,
    tarih            TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- 'kontrol' = kullanıcı değeri değiştirmeden "doğru" dedi -> eski ve yeni aynıdır
    CONSTRAINT chk_kontrol_degismez CHECK (islem <> 'kontrol' OR eski_deger IS NOT DISTINCT FROM yeni_deger)
);

CREATE INDEX idx_duzeltme_gecmisi_deger ON duzeltme_gecmisi (cikarim_deger_id);
