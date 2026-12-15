# ruff: noqa: F811  (client fixture'ı test_duzeltme.py'den alınıyor; pytest bunu böyle kullanır)
"""
test_rapor.py - Çıkarım Kalitesi Raporu testleri (Hafta 12).

"Hesaplar doğru mu?" sorusunun cevabı bu dosyadır: elle hesaplanabilecek küçük bir
veri kurulur ve raporun her sayısı tek tek kontrol edilir.

Kurulan veri (bir kullanıcı, fis şeması, 7 alan):
    Belge A: düzeltmesiz ONAYLANDI                 -> 7 alan, 0 düzeltme
             (+ iki kez daha işlendi: rapor yine 1 kez saymalı)
    Belge B: KDV düzeltildi, sonra ONAYLANDI       -> 7 alan, 1 düzeltme
    Belge C: işlendi, ONAY BEKLİYOR (KDV hatalı)   -> doğruluğa KATILMAZ
Beklenen:
    çıkarım 3, onaylanan 2, bekleyen 1
    alan doğruluğu  = 1 - 1/14 = 0.9286
    belge doğruluğu = 1 - 1/2  = 0.5
    kdv_tutari doğruluğu = 1 - 1/2 = 0.5, en çok düzeltilen alan = kdv_tutari
"""

import io
from datetime import date, timedelta

import pytest

from app.services import rapor_servisi as rs

# =================================================== 1) SAF HESAPLAR (veritabanı yok)
KULLANICI = {"id": 1, "yetki": "kullanici"}


def test_oran_payda_sifirsa_none_doner():
    assert rs.oran(0, 0) is None          # "veri yok", 0 DEĞİL
    assert rs.oran(1, 4) == 0.25


def test_metrik_az_veri_isareti_ve_tersi():
    m = rs._metrik(1, 4, tersi=True)      # 4 alandan 1'i düzeltildi
    assert m == {"oran": 0.75, "n": 4, "az_veri": True}
    assert rs._metrik(1, 10)["az_veri"] is False


def test_varsayilan_aralik_son_30_gun():
    p = rs.parametreler(KULLANICI)
    assert p["bitis"] == date.today()
    assert (p["bitis"] - p["baslangic"]).days == 29
    assert p["kullanici_id"] == 1


@pytest.mark.parametrize("istek, kod", [
    ({"baslangic": "2026-12-10", "bitis": "2026-12-01"}, 400),   # ters aralık
    ({"baslangic": "2024-01-01", "bitis": "2026-01-01"}, 400),   # 1 yıldan uzun
    ({"bitis": "31.12.2026"}, 400),                              # yanlış biçim
    ({"sema_id": "abc"}, 400),
    ({"kapsam": "tum"}, 403),                                    # normal kullanıcı
])
def test_gecersiz_parametreler(istek, kod):
    with pytest.raises(rs.RaporHatasi) as h:
        rs.parametreler(KULLANICI, **istek)
    assert h.value.durum_kodu == kod


def test_yonetici_tum_kapsami_gorebilir():
    assert rs.parametreler({"id": 9, "yetki": "yonetici"}, kapsam="tum")["kullanici_id"] is None


def _bos_rapor(**degisiklik):
    rapor = {"ozet": {"onaylanan": 3, "eski_bekleyen": 0}, "alanlar": [], "guven_araliklari": []}
    rapor.update(degisiklik)
    return rapor


def test_uyari_dusuk_dogruluklu_alan():
    alan = {"sema": "fis", "alan_adi": "kdv_tutari", "dogruluk": {"oran": 0.6, "n": 10, "az_veri": False}}
    mesajlar = [u["mesaj"] for u in rs.uyarilar(_bos_rapor(alanlar=[alan]))]
    assert any("kdv_tutari" in m and "%40" in m for m in mesajlar)


def test_az_veride_uyari_verilmez():
    """2 örnekten %50 doğruluk 'sorunlu alan' demek için yeterli değil."""
    alan = {"sema": "fis", "alan_adi": "tarih", "dogruluk": {"oran": 0.5, "n": 2, "az_veri": True}}
    assert rs.uyarilar(_bos_rapor(alanlar=[alan])) == []


def test_uyari_iyimser_guven_ve_eski_bekleyen():
    aralik = {"aralik": "0.90-1.00", "alan": 20, "dogruluk": {"oran": 0.7, "n": 20, "az_veri": False}}
    rapor = _bos_rapor(guven_araliklari=[aralik])
    rapor["ozet"]["eski_bekleyen"] = 2
    mesajlar = " ".join(u["mesaj"] for u in rs.uyarilar(rapor))
    assert "iyimser" in mesajlar and "7 günden" in mesajlar


def test_csv_turkce_excel_bicimi():
    rapor = {
        "filtre": {"baslangic": "2026-12-01", "bitis": "2026-12-15", "kapsam": "kendi"},
        "ozet": {"cikarim": 3, "onaylanan": 2, "bekleyen": 1,
                 "alan_dogrulugu": {"oran": 0.9286, "n": 14}, "belge_dogrulugu": {"oran": 0.5, "n": 2},
                 "onay_orani": {"oran": None, "n": 0}},
        "alanlar": [], "yontemler": [], "guven_araliklari": [], "gunluk": [],
    }
    metin = rs.csv_olustur(rapor)
    assert metin.startswith("﻿")                     # BOM: Excel Türkçe harfleri bozmasın
    assert "Alan doğruluğu (%);92,9;14" in metin           # ';' ayırıcı, ',' ondalık
    assert "Onay oranı (%);;0" in metin                    # veri yok -> boş, 0 değil


# =================================================== 2) VERİTABANI ile uçtan uca
psycopg = pytest.importorskip("psycopg")
from tests.test_duzeltme import _alan_id, _duzelt, _hesap, client  # noqa: E402, F401


def _fis_metni(no, kdv):
    return "\n".join(["ORNEK MARKET GIDA LTD. STI.", "V.D. BINGOL VKN 1234567808",
                      "TARIH: 12.10.2026", f"FIS NO: {no}", "DETERJAN %20 *150,00",
                      "SAMPUAN %20 *97,50", f"TOPKDV *{kdv}", "TOPLAM *247,50"])


def _yukle_isle(client, b, metin):
    """Farklı görsel (aynı dosya ikinci kez yüklenemez) + OCR'ın döndüreceği metin."""
    from tests.ornek_belgeler import belge_gorseli
    from tests.ornek_gorsel import bayt

    client.ocr_metni["deger"] = metin
    veri = bayt(belge_gorseli(metin.splitlines()))
    belge = client.post("/api/belgeler", headers=b, content_type="multipart/form-data",
                        data={"dosya": (io.BytesIO(veri), "fis.jpg")}).get_json()["belge"]
    sema_id = next(s["id"] for s in client.get("/api/semalar", headers=b).get_json()["semalar"]
                   if s["ad"] == "fis")
    sonuc = client.post(f"/api/belgeler/{belge['id']}/isle", headers=b, json={"sema_id": sema_id}).get_json()
    return belge["id"], sema_id, sonuc


def _veri_kur(client, ad):
    b = _hesap(client, ad)
    # A: doğru fiş, iki kez daha işlenir, sonra onaylanır
    a_id, sema_id, _ = _yukle_isle(client, b, _fis_metni("0001", "41,25"))
    for _ in range(2):
        client.post(f"/api/belgeler/{a_id}/isle", headers=b, json={"sema_id": sema_id})
    assert client.post(f"/api/belgeler/{a_id}/cikarim/onayla", headers=b).status_code == 200
    # B: KDV yanlış okunmuş -> düzelt -> onayla
    b_id, _, sonuc = _yukle_isle(client, b, _fis_metni("0002", "45,25"))
    assert _duzelt(client, b, b_id, _alan_id(sonuc, "kdv_tutari"), "41,25").status_code == 200
    assert client.post(f"/api/belgeler/{b_id}/cikarim/onayla", headers=b).status_code == 200
    # C: KDV yanlış, düzeltilmedi -> bekliyor
    _yukle_isle(client, b, _fis_metni("0003", "45,25"))
    return b, sema_id


def test_rapor_sayilari_elle_hesaplananla_ayni(client):
    b, _ = _veri_kur(client, "rp1")
    r = client.get("/api/rapor/kalite", headers=b).get_json()
    o = r["ozet"]
    assert (o["cikarim"], o["onaylanan"], o["bekleyen"]) == (3, 2, 1)  # A 3 kez işlendi ama 1 sayıldı
    assert o["alan_dogrulugu"] == {"oran": 0.9286, "n": 14, "az_veri": False}
    assert o["belge_dogrulugu"]["oran"] == 0.5 and o["belge_dogrulugu"]["n"] == 2
    assert o["onay_orani"]["oran"] == 0.6667

    kdv = next(a for a in r["alanlar"] if a["alan_adi"] == "kdv_tutari")
    assert (kdv["toplam"], kdv["onayli"], kdv["duzeltilen"]) == (3, 2, 1)
    assert kdv["dogruluk"]["oran"] == 0.5
    assert r["en_cok_duzeltilen"]["alan_adi"] == "kdv_tutari"

    kural = next(y for y in r["yontemler"] if y["yontem"] == "kural")
    assert kural["cikarim"] == 3 and kural["onaylanan"] == 2

    # Günlük: bugün 3 işlendi, 2 onaylandı; diğer günler 0 (atlanmadı)
    assert len(r["gunluk"]) == 30
    bugun = r["gunluk"][-1]
    assert (bugun["islenen"], bugun["onaylanan"]) == (3, 2)
    assert sum(g["islenen"] for g in r["gunluk"]) == 3

    # Güven aralıkları: onaylı 14 alanın hepsi bir aralıkta
    assert sum(g["alan"] for g in r["guven_araliklari"]) == 14


def test_ilk_guven_duzeltmeyle_degismez(client):
    from app.data.db import baglanti

    b, _ = _veri_kur(client, "rp2")
    with baglanti() as c:
        satir = c.execute("""SELECT cd.guven_skoru, cd.ilk_guven FROM cikarim_degerleri cd
                             JOIN kullanicilar k ON k.id = (SELECT kullanici_id FROM cikarim_kayitlari
                                                            WHERE id = cd.cikarim_id)
                             WHERE k.email = 'test_rp2@ornek.test' AND cd.duzeltildi_mi""").fetchone()
    assert float(satir["guven_skoru"]) == 1.0      # düzeltilince güven 1
    assert float(satir["ilk_guven"]) < 1.0         # ama ilk güven korundu (rapor bunu kullanır)


def test_baskasinin_verisi_raporda_yok_tarih_suzgeci_calisir(client):
    _veri_kur(client, "rp3")
    baska = _hesap(client, "rp4")
    r = client.get("/api/rapor/kalite", headers=baska).get_json()
    assert r["ozet"]["cikarim"] == 0 and r["alanlar"] == []
    assert any("onaylanmış kayıt yok" in u["mesaj"] for u in r["uyarilar"])

    dun = (date.today() - timedelta(days=10)).isoformat()
    b = _hesap(client, "rp3")  # aynı kullanıcı tekrar giriş
    r = client.get(f"/api/rapor/kalite?baslangic={dun}&bitis={dun}", headers=b).get_json()
    assert r["ozet"]["cikarim"] == 0 and len(r["gunluk"]) == 1


def test_kapsam_tum_yetki_ve_csv(client):
    b, _ = _veri_kur(client, "rp5")
    assert client.get("/api/rapor/kalite?kapsam=tum", headers=b).status_code == 403
    assert client.get("/api/rapor/kalite?bitis=yanlis", headers=b).status_code == 400
    assert client.get("/api/rapor/kalite").status_code == 401

    cevap = client.get("/api/rapor/kalite.csv", headers=b)
    assert cevap.status_code == 200
    assert "attachment" in cevap.headers["Content-Disposition"]
    metin = cevap.get_data(as_text=True)
    assert metin.startswith("﻿") and "kdv_tutari;fis;3;2;1;50,0" in metin
