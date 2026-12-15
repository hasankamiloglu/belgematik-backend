"""
rapor_repo.py - Çıkarım kalitesi raporunun TOPLULAŞTIRMA sorguları (VERİ katmanı, Hafta 12).

ÖNEMLİ KURAL - "her belgenin SON çıkarımı":
    Bir belge birkaç kez işlenebilir ("Tekrar çıkar"). Hepsini saysaydık aynı belge
    raporda 3 kez görünürdü ve doğruluk oranı şişerdi/düşerdi (YANLIŞ TOPLULAŞTIRMA).
    Bu yüzden önce her belgenin en son çıkarımı seçilir (DISTINCT ON), sonra sayılır.

ÖNEMLİ KURAL - "doğruluk SADECE onaylanmış kayıtlarda ölçülür":
    Bir alanın doğru olup olmadığını ancak insan kontrol ettikten sonra biliriz.
    Onaylanmış kayıtta düzeltilmemiş alan = sistem doğru bulmuş;
    düzeltilmiş alan = sistem yanılmış. Onaylanmamış kayıtlar doğruluğa KATILMAZ
    (henüz kimse bakmadı; "doğru" saymak yanıltıcı olurdu).

Bütün sorgular aynı süzgeci kullanır (_SECILI): kullanıcı, şema, tarih aralığı.
Tarihler Türkiye saatine göre gün olarak karşılaştırılır.
"""

_SECILI = """
WITH son AS (
    SELECT DISTINCT ON (ck.belge_id) ck.*
    FROM cikarim_kayitlari ck
    WHERE (%(kullanici_id)s::int IS NULL OR ck.kullanici_id = %(kullanici_id)s::int)
      AND (%(sema_id)s::int IS NULL OR ck.sema_id = %(sema_id)s::int)
    ORDER BY ck.belge_id, ck.id DESC
),
secili AS (
    SELECT * FROM son
    WHERE (olusturma_tarihi AT TIME ZONE 'Europe/Istanbul')::date
          BETWEEN %(baslangic)s::date AND %(bitis)s::date
)
"""


def ozet(conn, p):
    """Kaç çıkarım var, durumlara dağılımı, onaylı kayıtlarda kaç alan düzeltildi."""
    return conn.execute(_SECILI + """
        SELECT
            (SELECT count(*) FROM secili)                                    AS cikarim,
            (SELECT count(*) FROM secili WHERE durum = 'onaylandi')          AS onaylanan,
            (SELECT count(*) FROM secili WHERE durum = 'bekliyor')           AS bekleyen,
            (SELECT count(*) FROM secili WHERE durum = 'dogrulandi')         AS dogrulanan,
            (SELECT count(*) FROM secili WHERE durum = 'duzeltildi')         AS duzeltilen,
            (SELECT count(*) FROM secili WHERE durum = 'bekliyor'
                AND olusturma_tarihi < now() - INTERVAL '7 days')            AS eski_bekleyen,
            count(cd.id)                                                     AS onayli_alan,
            count(cd.id) FILTER (WHERE cd.duzeltildi_mi)                     AS onayli_duzeltilen_alan,
            count(DISTINCT s.id) FILTER (WHERE cd.duzeltildi_mi)             AS duzeltme_gereken_belge
        FROM secili s
        LEFT JOIN cikarim_degerleri cd ON cd.cikarim_id = s.id
        WHERE s.durum = 'onaylandi'
    """, p).fetchone()


def alan_bazinda(conn, p):
    """
    Her alan için: kaç kez çıkarıldı, kaçı onaylı kayıtta, kaçı düzeltildi,
    kaçı ilk çıkarımda BULUNAMADI (boş geldi), ortalama ilk güven.

    "İlk çıkarımda boş muydu?" -> düzeltilmemişse şu anki değer; düzeltilmişse
    düzeltme geçmişindeki İLK kaydın eski değeri.
    """
    return conn.execute(_SECILI + """
        SELECT sm.ad AS sema, sa.alan_adi, min(sa.sira) AS sira,
               count(*)                                                        AS toplam,
               count(*) FILTER (WHERE s.durum = 'onaylandi')                   AS onayli,
               count(*) FILTER (WHERE s.durum = 'onaylandi' AND cd.duzeltildi_mi) AS duzeltilen,
               count(*) FILTER (WHERE ilk.bos)                                 AS bulunamadi,
               round(avg(cd.ilk_guven), 3)                                     AS ort_ilk_guven
        FROM secili s
        JOIN cikarim_degerleri cd ON cd.cikarim_id = s.id
        JOIN sema_alanlari sa     ON sa.id = cd.alan_id
        JOIN semalar sm           ON sm.id = sa.sema_id
        CROSS JOIN LATERAL (
            SELECT CASE WHEN NOT cd.duzeltildi_mi THEN cd.deger IS NULL
                        ELSE (SELECT dg.eski_deger IS NULL FROM duzeltme_gecmisi dg
                              WHERE dg.cikarim_deger_id = cd.id AND dg.islem = 'duzeltme'
                              ORDER BY dg.id LIMIT 1)
                   END AS bos
        ) ilk
        GROUP BY sm.ad, sa.alan_adi
        ORDER BY sm.ad, min(sa.sira)
    """, p).fetchall()


def yontem_bazinda(conn, p):
    """Kural tabanlı ile yapay zekâ karşılaştırması (Hafta 7 vs Hafta 10)."""
    return conn.execute(_SECILI + """
        SELECT s.cikarim_yontemi AS yontem,
               count(DISTINCT s.id)                                              AS cikarim,
               count(DISTINCT s.id) FILTER (WHERE s.durum = 'onaylandi')         AS onaylanan,
               count(cd.id) FILTER (WHERE s.durum = 'onaylandi')                 AS onayli_alan,
               count(cd.id) FILTER (WHERE s.durum = 'onaylandi' AND cd.duzeltildi_mi) AS duzeltilen,
               round(avg(cd.ilk_guven), 3)                                       AS ort_ilk_guven
        FROM secili s
        LEFT JOIN cikarim_degerleri cd ON cd.cikarim_id = s.id
        GROUP BY s.cikarim_yontemi
        ORDER BY s.cikarim_yontemi
    """, p).fetchall()


def guven_araliklari(conn, p):
    """
    GÜVEN KALİBRASYONU: Sistem "%90 eminim" dediğinde gerçekten %90 doğru mu?
    Onaylı kayıtlardaki alanlar ilk güvenlerine göre gruplanır.
    """
    return conn.execute(_SECILI + """
        SELECT CASE WHEN cd.ilk_guven < 0.40 THEN '0.00-0.39'
                    WHEN cd.ilk_guven < 0.70 THEN '0.40-0.69'
                    WHEN cd.ilk_guven < 0.90 THEN '0.70-0.89'
                    ELSE '0.90-1.00' END                 AS aralik,
               count(*)                                   AS alan,
               count(*) FILTER (WHERE cd.duzeltildi_mi)   AS duzeltilen
        FROM secili s
        JOIN cikarim_degerleri cd ON cd.cikarim_id = s.id
        WHERE s.durum = 'onaylandi' AND cd.ilk_guven IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """, p).fetchall()


def gunluk(conn, p):
    """
    Her gün için işlenen ve onaylanan belge sayısı.
    generate_series ile aralıktaki BÜTÜN günler listelenir; hiç belge işlenmeyen
    gün 0 olarak görünür (atlanırsa grafik yanıltıcı olur: boş günler kaybolur).
    """
    return conn.execute(_SECILI + """
        SELECT g::date AS gun,
               count(s.id)                                          AS islenen,
               count(s.id) FILTER (WHERE s.durum = 'onaylandi')     AS onaylanan
        FROM generate_series(%(baslangic)s::date, %(bitis)s::date, INTERVAL '1 day') g
        LEFT JOIN secili s ON (s.olusturma_tarihi AT TIME ZONE 'Europe/Istanbul')::date = g::date
        GROUP BY g
        ORDER BY g
    """, p).fetchall()
