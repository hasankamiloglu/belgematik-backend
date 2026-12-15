-- =====================================================================
-- MIGRATION 009: Çıkarım kalitesi raporu (Hafta 12)
-- =====================================================================
-- SORUN: Kullanıcı bir alanı düzeltince güven skoru 1 yapılıyor (Hafta 11).
-- Rapor "OCR / yapay zekâ ne kadar emindi ve haklı mıydı?" sorusunu cevaplamak
-- istediğinde ilk güven kaybolmuş oluyordu.
--
-- ÇÖZÜM: ilk_guven -> çıkarım anındaki güven. Düzeltmeyle DEĞİŞMEZ.
--        "Güven %90 iken alanlar gerçekten %90 doğru mu?" (güven kalibrasyonu)
--        bu kolonla ölçülür.
-- =====================================================================

ALTER TABLE cikarim_degerleri ADD COLUMN ilk_guven NUMERIC(4,3)
    CHECK (ilk_guven BETWEEN 0 AND 1);

-- Eski kayıtlar: düzeltilmemiş alanlarda güven hâlâ ilk güvendir.
-- Düzeltilmiş eski alanların ilk güveni bilinmiyor -> NULL kalır (rapor bunu "bilinmiyor" sayar,
-- 1.0 gibi yanlış bir değer UYDURMAZ).
UPDATE cikarim_degerleri SET ilk_guven = guven_skoru WHERE NOT duzeltildi_mi;

-- Rapor sorguları tarihe ve kullanıcıya göre süzer
CREATE INDEX IF NOT EXISTS idx_cikarim_kayitlari_tarih ON cikarim_kayitlari (olusturma_tarihi);
