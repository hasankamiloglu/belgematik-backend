"""
duzeltme_repo.py - Düzeltme, onay ve düzeltme geçmişi sorguları (VERİ katmanı, Hafta 11).

Tablolar: cikarim_kayitlari, cikarim_degerleri, duzeltme_gecmisi (migration 008)

KİLİTLEME (SELECT ... FOR UPDATE):
    Aynı kayıt iki sekmeden aynı anda düzeltilirse veya biri düzeltirken diğeri onaylarsa
    veri karışabilir. son_cikarimi_kilitle() kaydı transaction bitene kadar kilitler;
    ikinci istek birincinin bitmesini bekler.
"""

import json


def son_cikarimi_kilitle(conn, belge_id, kullanici_id):
    """Belgenin en son çıkarımını getirir ve KİLİTLER (sadece sahibi için)."""
    return conn.execute(
        """
        SELECT ck.id, ck.sema_id, ck.durum
        FROM cikarim_kayitlari ck
        JOIN belgeler b ON b.id = ck.belge_id
        WHERE ck.belge_id = %s AND b.kullanici_id = %s
        ORDER BY ck.id DESC
        LIMIT 1
        FOR UPDATE OF ck
        """,
        (belge_id, kullanici_id),
    ).fetchone()


def son_durum(conn, belge_id):
    """Belgenin en son çıkarımının durumu (çıkarım yoksa None). Yeniden işleme/silme kuralı için."""
    satir = conn.execute(
        "SELECT durum FROM cikarim_kayitlari WHERE belge_id = %s ORDER BY id DESC LIMIT 1",
        (belge_id,),
    ).fetchone()
    return satir["durum"] if satir else None


def degerler(conn, cikarim_id):
    """Çıkarımın değerleri + alan tanımı (doğrulama için gereken her şey)."""
    return conn.execute(
        """
        SELECT cd.id AS deger_id, cd.alan_id, cd.deger, cd.dusuk_guven, cd.kontrol_edildi,
               cd.duzeltildi_mi, sa.alan_adi, sa.veri_tipi, sa.zorunlu_mu, sa.dogrulama_kurali
        FROM cikarim_degerleri cd
        JOIN sema_alanlari sa ON sa.id = cd.alan_id
        WHERE cd.cikarim_id = %s
        ORDER BY sa.sira, sa.id
        """,
        (cikarim_id,),
    ).fetchall()


def deger_guncelle(conn, deger_id, yeni_deger, degisti):
    """
    Kullanıcının girdiği değeri yazar.
    degisti=True  -> düzeltme: değer değişir, güven 1 olur (kaynağı artık insan)
    degisti=False -> kontrol: değer aynı kalır, sadece "kontrol edildi" işaretlenir
    """
    conn.execute(
        """
        UPDATE cikarim_degerleri
        SET deger           = %s,
            kontrol_edildi  = true,
            duzeltildi_mi   = duzeltildi_mi OR %s,
            guven_skoru     = CASE WHEN %s THEN 1 ELSE guven_skoru END,
            kaynak_notu     = CASE WHEN %s THEN 'Kullanıcı düzeltti.'
                                   ELSE 'Kullanıcı kontrol etti.' END,
            duzeltme_tarihi = now()
        WHERE id = %s
        """,
        (yeni_deger, degisti, degisti, degisti, deger_id),
    )


def gecmis_ekle(conn, deger_id, kullanici_id, islem, eski, yeni):
    conn.execute(
        """
        INSERT INTO duzeltme_gecmisi (cikarim_deger_id, kullanici_id, islem, eski_deger, yeni_deger)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (deger_id, kullanici_id, islem, eski, yeni),
    )


def dogrulama_yaz(conn, cikarim_id, alan_sonuclari, kural_sonuclari, durum):
    """
    Yeniden doğrulamanın sonucunu yazar: her alanın geçerliliği + iş kuralları + durum.
    alan_sonuclari -> {deger_id: (gecerli_mi, hata_mesaji)}
    """
    for deger_id, (gecerli, mesaj) in alan_sonuclari.items():
        conn.execute(
            "UPDATE cikarim_degerleri SET gecerli_mi = %s, hata_mesaji = %s WHERE id = %s",
            (gecerli, mesaj, deger_id),
        )
    conn.execute(
        "UPDATE cikarim_kayitlari SET kural_sonuclari = %s::jsonb, durum = %s WHERE id = %s",
        (json.dumps(kural_sonuclari, ensure_ascii=False), durum, cikarim_id),
    )


def onay_yaz(conn, cikarim_id, kullanici_id):
    conn.execute(
        """
        UPDATE cikarim_kayitlari
        SET durum = 'onaylandi', onaylayan_id = %s, onay_tarihi = now()
        WHERE id = %s
        """,
        (kullanici_id, cikarim_id),
    )


def onay_kaldir(conn, cikarim_id, yeni_durum):
    conn.execute(
        """
        UPDATE cikarim_kayitlari
        SET durum = %s, onaylayan_id = NULL, onay_tarihi = NULL
        WHERE id = %s
        """,
        (yeni_durum, cikarim_id),
    )


def gecmis(conn, cikarim_id):
    """Bir çıkarımdaki tüm düzeltme/kontrol işlemleri (en yeni üstte)."""
    return conn.execute(
        """
        SELECT dg.id, dg.islem, dg.eski_deger, dg.yeni_deger, dg.tarih,
               sa.alan_adi, k.email
        FROM duzeltme_gecmisi dg
        JOIN cikarim_degerleri cd ON cd.id = dg.cikarim_deger_id
        JOIN sema_alanlari     sa ON sa.id = cd.alan_id
        LEFT JOIN kullanicilar k  ON k.id  = dg.kullanici_id
        WHERE cd.cikarim_id = %s
        ORDER BY dg.id DESC
        """,
        (cikarim_id,),
    ).fetchall()
