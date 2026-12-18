# ruff: noqa: F811  (client fixture'ı test_kimlik.py'den alınıyor; pytest bunu böyle kullanır)
"""
test_sinir_durumlari.py - SINIR DURUMLARI (edge case) ve REGRESYON testleri (Hafta 13).

"Mutlu yol" (her şeyin doğru girildiği durum) testleri önceki haftalarda yazıldı.
Bu dosya sınırları zorlar:
    - Biçim sınırları: kuruşsuz tutar, tek haneli kuruş, binlik ayırıcı, belirsiz "12,345"
    - Tarih sınırları: artık yıl (29 Şubat), olmayan gün (31 Nisan), iki haneli yıl
    - Kimlik numarası sınırları: hepsi sıfır, 11 hane, harf karışık
    - Sayı sınırları: KDV %0 ve %100, PostgreSQL INTEGER sınırı
    - Zaman sınırları: süresi dolmuş token, kilitlenmeden hemen önceki deneme

REGRESYON testi: bulunan bir hata düzeltildikten sonra GERİ GELMESİN diye yazılan test.
Adında hata numarası var (H13-2 gibi). Liste: docs/test-raporu.md
"""

import time

import pytest

from app.services.validation.bicim import degeri_bicimle
from app.services.validation.dogrulayici import alan_dogrula


def _alan(ad, tip, zorunlu=True):
    return {"alan_adi": ad, "veri_tipi": tip, "zorunlu_mu": zorunlu, "dogrulama_kurali": None}


PARA = _alan("toplam_tutar", "para")
TARIH = _alan("tarih", "tarih")
KDV_ORANI = _alan("kdv_orani", "sayi", zorunlu=False)
VKN = _alan("vergi_no", "metin")


# ============================================================ PARA BİÇİMİ
@pytest.mark.parametrize("girdi, beklenen", [
    ("247,50", "247.50"),
    ("247.50", "247.50"),          # yapay zekâ biçimi
    ("1.234,56", "1234.56"),       # binlik ayırıcı
    ("1.000.000,00", "1000000.00"),
    ("1 234,50", "1234.50"),       # boşlukla binlik
    ("₺247,50", "247.50"),
    ("250", "250.00"),             # kuruşsuz
    ("250 TL", "250.00"),          # REGRESYON H13-3: eskiden reddediliyordu
    ("15,5", "15.50"),             # REGRESYON H13-2: eskiden reddediliyordu
    ("15.5", "15.50"),
])
def test_gecerli_para_bicimleri(girdi, beklenen):
    assert degeri_bicimle(PARA, girdi) == (beklenen, None)


@pytest.mark.parametrize("girdi", [
    "12,345",   # belirsiz: 12 TL 345 kuruş mu, 12.345 TL mi? -> tahmin etme, reddet
    "0,001",    # 3 haneli kuruş olmaz
    "1e3",      # bilimsel gösterim
    "on beş",   # yazıyla
    "15.",
])
def test_belirsiz_veya_gecersiz_para_reddedilir(girdi):
    deger, neden = degeri_bicimle(PARA, girdi)
    assert deger is None and neden


def test_sifir_tutar_bicimi_gecer_ama_is_kurali_reddeder():
    deger, _ = degeri_bicimle(PARA, "0,00")
    assert alan_dogrula(PARA, deger) == (False, "Tutar sıfırdan büyük olmalı.")


# ============================================================ TARİH
@pytest.mark.parametrize("girdi, beklenen", [
    ("29.02.2024", "2024-02-29"),  # artık yıl: geçerli
    ("1.1.2026", "2026-01-01"),    # tek haneli gün/ay
    ("12.10.26", "2026-10-12"),    # iki haneli yıl
    ("12/10/2026", "2026-10-12"),
])
def test_tarih_sinirlari_gecerli(girdi, beklenen):
    assert degeri_bicimle(TARIH, girdi)[0] == beklenen


@pytest.mark.parametrize("girdi", ["29.02.2027", "31.04.2026", "2026-13-01", "00.00.0000"])
def test_olmayan_tarih_reddedilir(girdi):
    assert degeri_bicimle(TARIH, girdi)[0] is None


def test_tarih_sinirlari_gelecek_ve_cok_eski():
    """
    Kural: tarih gelecekte olamaz, ama saat farkı (sunucu UTC, fiş Türkiye saati) için
    1 gün tolerans var. Sınırın iki tarafı ayrı ayrı denenir. Ayrıca 2000 öncesi reddedilir.
    """
    from datetime import date

    bugun = date(2026, 12, 16)
    assert alan_dogrula(TARIH, "2026-12-16", bugun=bugun)[0] is True    # bugün
    assert alan_dogrula(TARIH, "2026-12-17", bugun=bugun)[0] is True    # yarın: tolerans içinde
    assert alan_dogrula(TARIH, "2026-12-18", bugun=bugun)[0] is False   # öbür gün: gelecekte
    assert alan_dogrula(TARIH, "2000-01-01", bugun=bugun)[0] is True
    assert alan_dogrula(TARIH, "1999-12-31", bugun=bugun)[0] is False


# ============================================================ VKN / KDV
@pytest.mark.parametrize("girdi", ["0000000000", "12345678080", "123456780A", "1234567809"])
def test_gecersiz_vergi_numaralari(girdi):
    deger, neden = degeri_bicimle(VKN, girdi)
    assert neden is not None or alan_dogrula(VKN, deger)[0] is False


def test_vergi_numarasindaki_bosluklar_temizlenir():
    deger, _ = degeri_bicimle(VKN, "  123 456 7808 ")
    assert deger == "1234567808" and alan_dogrula(VKN, deger)[0] is True


@pytest.mark.parametrize("girdi, beklenen", [("%0", "0"), ("%1", "1"), ("20.0", "20"), ("%100", None), ("-20", None)])
def test_kdv_orani_sinirlari(girdi, beklenen):
    assert degeri_bicimle(KDV_ORANI, girdi)[0] == beklenen


# ============================================================ API SINIRLARI (veritabanı)
psycopg = pytest.importorskip("psycopg")
from tests.test_kimlik import _baslik, _giris, _kayit, client  # noqa: E402, F401


def test_regresyon_H13_4_cok_buyuk_sema_id_500_vermez(client):
    """Eskiden PostgreSQL 'integer out of range' hatası -> 500 Sunucu hatası."""
    _kayit(client)
    token = _giris(client).get_json()["token"]
    cevap = client.get("/api/rapor/kalite?sema_id=99999999999", headers=_baslik(token))
    assert cevap.status_code == 400
    assert client.get("/api/rapor/kalite?sema_id=0", headers=_baslik(token)).status_code == 400


def test_kilitlenmeden_once_dogru_parola_kabul_edilir(client):
    """Sınır: 4 hatalı deneme (kilit 5'te) -> 5. denemede DOĞRU parola hâlâ çalışmalı."""
    _kayit(client)
    for _ in range(4):
        assert _giris(client, parola="Yanlis999").status_code == 401
    assert _giris(client).status_code == 200


def test_suresi_dolmus_token_reddedilir(client):
    from app.services.auth.token import token_olustur

    _kayit(client)
    kullanici = client.post("/api/auth/giris", json={"email": "test_a@ornek.test",
                                                     "parola": "Deneme123"}).get_json()["kullanici"]
    gizli = client.application.config["SECRET_KEY"]
    eski = token_olustur({**kullanici, "token_surumu": 0}, gizli, sure_dakika=-1)  # 1 dk önce doldu
    time.sleep(0.01)
    assert client.get("/api/auth/ben", headers=_baslik(eski)).status_code == 401





@pytest.mark.parametrize("girdi", ["-5,00", "- 5,00", "5,00-", "(5,00)"])
def test_regresyon_H13_1_negatif_tutar_reddedilir(girdi):
    deger, neden = degeri_bicimle(PARA, girdi)
    assert deger is None
    assert "negatif" in neden