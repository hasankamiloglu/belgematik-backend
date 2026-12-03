"""
test_duzeltme.py - Düzeltme arayüzü modülü testleri (Hafta 11).

Senaryo: KDV'si hatalı fiş (fis_kdv_hatali: TOPKDV 25,00 ama 90,00'ın KDV'si 15,00)
    işle -> "bekliyor" -> onaylanamaz -> KDV'yi düzelt -> "duzeltildi" -> onayla -> kilitli
    -> onayı kaldır -> tekrar düzeltilebilir.

OCR gerekmez: OCR adımı sahte metin döndürür (fişin satırları). Gerçek PostgreSQL gerekir;
ulaşılamazsa testler ATLANIR.
"""

import io

import pytest

from app.services.validation.onay_kurallari import durum_hesapla, onay_engelleri

# ====================================================== 1) SAF KURALLAR (veritabanı yok)
def _alan(ad, gecerli=True, dusuk=False, kontrol=False, duzeltildi=False):
    return {"alan_adi": ad, "gecerli_mi": gecerli, "hata_mesaji": None if gecerli else "hata",
            "dusuk_guven": dusuk, "kontrol_edildi": kontrol, "duzeltildi_mi": duzeltildi}


def test_sorunsuz_kayit_onaylanabilir():
    assert onay_engelleri([_alan("toplam_tutar")], [{"kural": "K", "gecerli": True, "mesaj": ""}]) == []
    assert durum_hesapla([_alan("toplam_tutar")], []) == "dogrulandi"


def test_gecersiz_alan_ve_tutmayan_kural_onayi_engeller():
    engeller = onay_engelleri([_alan("vergi_no", gecerli=False)],
                              [{"kural": "KDV", "gecerli": False, "mesaj": "uyumsuz"}])
    assert len(engeller) == 2
    assert durum_hesapla([_alan("vergi_no", gecerli=False)], []) == "bekliyor"


def test_kontrol_edilmemis_dusuk_guvenli_alan_onayi_engeller():
    assert onay_engelleri([_alan("firma_adi", dusuk=True)], []) == \
        ["firma_adi: güveni düşük, kontrol edilmedi"]
    assert onay_engelleri([_alan("firma_adi", dusuk=True, kontrol=True)], []) == []


def test_duzeltilmis_sorunsuz_kayit_duzeltildi_durumundadir():
    assert durum_hesapla([_alan("kdv_tutari", duzeltildi=True, kontrol=True)], []) == "duzeltildi"


# ====================================================== 2) API (veritabanı)
psycopg = pytest.importorskip("psycopg")


@pytest.fixture
def client(tmp_path, monkeypatch):
    from app import create_app
    from app.data.db import baglanti
    from app.services.ocr import motor_secici
    from tests.ornek_belgeler import BELGELER

    try:
        with baglanti() as c:
            c.execute("SELECT 1 FROM duzeltme_gecmisi LIMIT 1")  # migration 008 uygulanmış mı?
            if not c.execute("SELECT 1 FROM semalar WHERE ad = 'fis' AND sistem_semasi_mi").fetchone():
                pytest.skip("Sistem şemaları yok (python manage.py seed)")
    except Exception as hata:  # noqa: BLE001
        pytest.skip(f"Veritabanı hazır değil (python manage.py migrate): {hata}")

    # OCR yerine fişin metnini döndür (Tesseract kurulu olmasa da test çalışsın)
    metin = {"deger": "\n".join(BELGELER["fis_kdv_hatali"])}
    monkeypatch.setattr(motor_secici, "metin_oku", lambda yol, **k: {
        "metin": metin["deger"], "guven": 1.0, "motor": "tesseract", "not": None})

    uygulama = create_app("testing")
    uygulama.config["UPLOAD_FOLDER"] = str(tmp_path)
    istemci = uygulama.test_client()
    istemci.ocr_metni = metin  # bazı testler farklı fiş metni kullanır
    yield istemci

    with baglanti() as c:
        c.execute("DELETE FROM kullanicilar WHERE email LIKE 'test\\_%%@ornek.test'")
        c.execute("DELETE FROM giris_denemeleri WHERE email LIKE 'test\\_%%@ornek.test'")


def _hesap(client, ad):
    email = f"test_{ad}@ornek.test"
    client.post("/api/auth/kayit", json={"ad_soyad": "Test Kisi", "email": email, "parola": "Deneme123"})
    token = client.post("/api/auth/giris", json={"email": email, "parola": "Deneme123"}).get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def _islenmis_belge(client, b):
    """Belge yükle + fis şemasıyla işle. Döndürür: (belge_id, sonuç)."""
    from tests.ornek_gorsel import bayt, fis

    belge = client.post("/api/belgeler", headers=b, content_type="multipart/form-data",
                        data={"dosya": (io.BytesIO(bayt(fis())), "fis.jpg")}).get_json()["belge"]
    sema_id = next(s["id"] for s in client.get("/api/semalar", headers=b).get_json()["semalar"]
                   if s["ad"] == "fis")
    cevap = client.post(f"/api/belgeler/{belge['id']}/isle", headers=b, json={"sema_id": sema_id})
    assert cevap.status_code == 201, cevap.get_json()
    return belge["id"], cevap.get_json()


def _alan_id(sonuc, ad):
    return next(a["alan_id"] for a in sonuc["alanlar"] if a["alan_adi"] == ad)


def _deger(sonuc, ad):
    return next(a for a in sonuc["alanlar"] if a["alan_adi"] == ad)


def _duzelt(client, b, belge_id, alan_id, deger):
    return client.patch(f"/api/belgeler/{belge_id}/cikarim/alanlar/{alan_id}", headers=b,
                        json={"deger": deger})


def test_tam_akis_duzelt_onayla_kilitle_onayi_kaldir(client):
    b = _hesap(client, "dz1")
    belge_id, sonuc = _islenmis_belge(client, b)

    # 1) KDV kuralı tutmuyor -> bekliyor, onaylanamaz
    assert sonuc["durum"] == "bekliyor"
    assert sonuc["onaylanabilir"] is False
    assert any("KDV" in e for e in sonuc["onay_engelleri"])
    cevap = client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=b)
    assert cevap.status_code == 409
    assert cevap.get_json()["ayrintilar"]  # engellerin listesi döner

    # 2) KDV'yi düzelt: kullanıcı Türkçe biçimde yazar -> sistem biçimine çevrilir
    kdv_id = _alan_id(sonuc, "kdv_tutari")
    cevap = _duzelt(client, b, belge_id, kdv_id, "15,00 TL")
    assert cevap.status_code == 200, cevap.get_json()
    sonuc = cevap.get_json()
    kdv = _deger(sonuc, "kdv_tutari")
    assert kdv["deger"] == "15.00" and kdv["duzeltildi_mi"] and kdv["guven_skoru"] == 1
    assert all(k["gecerli"] for k in sonuc["kural_sonuclari"])  # iş kuralları yeniden çalıştı
    assert sonuc["durum"] == "duzeltildi" and sonuc["onaylanabilir"] is True

    # 3) Geçmiş: eski ve yeni değer
    gecmis = client.get(f"/api/belgeler/{belge_id}/cikarim/gecmis", headers=b).get_json()["gecmis"]
    assert gecmis[0]["islem"] == "duzeltme"
    assert (gecmis[0]["eski_deger"], gecmis[0]["yeni_deger"]) == ("25.00", "15.00")
    assert gecmis[0]["email"] == "test_dz1@ornek.test"

    # 4) Onayla -> kilitli
    sonuc = client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=b).get_json()
    assert sonuc["durum"] == "onaylandi" and sonuc["onay_tarihi"]
    assert _duzelt(client, b, belge_id, kdv_id, "16,00").status_code == 409        # düzeltilemez
    sema_id = sonuc["sema"]["id"]
    assert client.post(f"/api/belgeler/{belge_id}/isle", headers=b,
                       json={"sema_id": sema_id}).status_code == 409             # yeniden işlenemez
    assert client.delete(f"/api/belgeler/{belge_id}", headers=b).status_code == 409  # silinemez
    assert client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=b).status_code == 409

    # 5) Onayı kaldır -> tekrar düzeltilebilir
    sonuc = client.post(f"/api/belgeler/{belge_id}/cikarim/onayi-kaldir", headers=b).get_json()
    assert sonuc["durum"] == "duzeltildi" and sonuc["onay_tarihi"] is None
    assert _duzelt(client, b, belge_id, kdv_id, "15.00").status_code == 200


@pytest.mark.parametrize("alan, deger, beklenen", [
    ("vergi_no", "1234567809", "kontrol hanesi"),   # VKN algoritması
    ("tarih", "31.02.2026", "tarih"),               # olmayan tarih
    ("tarih", "01.01.2099", "gelecekte"),           # iş kuralı: gelecek tarih
    ("toplam_tutar", "abc", "Para"),                # biçim
    ("toplam_tutar", "0,00", "sıfırdan büyük"),     # iş kuralı: tutar > 0
    ("toplam_tutar", "", "Zorunlu"),                # zorunlu alan silinemez
])
def test_gecersiz_duzeltme_kaydedilmez(client, alan, deger, beklenen):
    b = _hesap(client, "dz2")
    belge_id, sonuc = _islenmis_belge(client, b)
    eski = _deger(sonuc, alan)["deger"]

    cevap = _duzelt(client, b, belge_id, _alan_id(sonuc, alan), deger)
    assert cevap.status_code == 400
    assert beklenen.lower() in cevap.get_json()["hata"].lower()

    sonra = client.get(f"/api/belgeler/{belge_id}/cikarim", headers=b).get_json()
    assert _deger(sonra, alan)["deger"] == eski  # veritabanında DEĞİŞMEDİ
    assert client.get(f"/api/belgeler/{belge_id}/cikarim/gecmis", headers=b).get_json()["gecmis"] == []


def test_baskasinin_kaydi_duzeltilemez_onaylanamaz(client):
    sahip = _hesap(client, "dz3")
    belge_id, sonuc = _islenmis_belge(client, sahip)
    yabanci = _hesap(client, "dz4")

    assert _duzelt(client, yabanci, belge_id, _alan_id(sonuc, "kdv_tutari"), "15,00").status_code == 404
    assert client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=yabanci).status_code == 404
    assert client.get(f"/api/belgeler/{belge_id}/cikarim/gecmis", headers=yabanci).status_code == 404
    assert client.patch(f"/api/belgeler/{belge_id}/cikarim/alanlar/1", json={"deger": "1"}).status_code == 401


def test_baska_semanin_alani_duzeltilemez(client):
    from app.data.db import baglanti

    b = _hesap(client, "dz5")
    belge_id, _ = _islenmis_belge(client, b)
    with baglanti() as c:
        yabanci_alan = c.execute("""SELECT sa.id FROM sema_alanlari sa JOIN semalar s ON s.id = sa.sema_id
                                    WHERE s.ad = 'kartvizit' LIMIT 1""").fetchone()["id"]
    assert _duzelt(client, b, belge_id, yabanci_alan, "x").status_code == 404


def test_dusuk_guvenli_alan_kontrol_edilmeden_onaylanamaz(client):
    from app.data.db import baglanti
    from tests.ornek_belgeler import BELGELER

    client.ocr_metni["deger"] = "\n".join(BELGELER["fis_dogru"])  # kuralları geçen fiş
    b = _hesap(client, "dz6")
    belge_id, sonuc = _islenmis_belge(client, b)
    firma_id = _alan_id(sonuc, "firma_adi")
    with baglanti() as c:  # firma adını "düşük güvenli" yap (yapay zekâ/OCR emin olamamış gibi)
        c.execute("""UPDATE cikarim_degerleri SET dusuk_guven = true
                     WHERE alan_id = %s AND cikarim_id = %s""", (firma_id, sonuc["cikarim_id"]))

    cevap = client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=b)
    assert cevap.status_code == 409
    assert "firma_adi: güveni düşük, kontrol edilmedi" in cevap.get_json()["ayrintilar"]

    # Kullanıcı değeri DEĞİŞTİRMEDEN "doğru" der -> kontrol edildi
    firma = _deger(sonuc, "firma_adi")["deger"]
    sonuc = _duzelt(client, b, belge_id, firma_id, firma).get_json()
    assert _deger(sonuc, "firma_adi")["kontrol_edildi"] is True
    assert _deger(sonuc, "firma_adi")["duzeltildi_mi"] is False
    assert sonuc["durum"] == "dogrulandi"  # hiçbir değer değişmedi
    gecmis = client.get(f"/api/belgeler/{belge_id}/cikarim/gecmis", headers=b).get_json()["gecmis"]
    assert gecmis[0]["islem"] == "kontrol"
    assert client.post(f"/api/belgeler/{belge_id}/cikarim/onayla", headers=b).status_code == 200


def test_islenmemis_belgede_duzeltme_404(client):
    from tests.ornek_gorsel import bayt, fis

    b = _hesap(client, "dz7")
    belge = client.post("/api/belgeler", headers=b, content_type="multipart/form-data",
                        data={"dosya": (io.BytesIO(bayt(fis())), "f.jpg")}).get_json()["belge"]
    assert client.post(f"/api/belgeler/{belge['id']}/cikarim/onayla", headers=b).status_code == 404
    assert _duzelt(client, b, belge["id"], 1, "x").status_code == 404
