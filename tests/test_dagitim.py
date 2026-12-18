"""
test_dagitim.py - Hafta 14: dağıtım hazırlığı testleri.

- Canlı (production) ortamda eksik/zayıf ayarla uygulama BAŞLAMAMALI
- /api/hazir: veritabanı bağlı ve şema güncel mi?
- Ortam raporu şifre/anahtar değerini ekrana yazmamalı
"""

import pytest

import config
from app import create_app
from app.data import migrate as migrasyon
from app.data.db import baglanti
from app.services import sistem_servisi

GUCLU_ANAHTAR = "a" * 64

DOGRU_AYAR = {
    "SECRET_KEY": GUCLU_ANAHTAR,
    "DATABASE_URL": "postgresql://kullanici:sifre@sunucu:5432/belgematik",
    "DEBUG": False,
    "CORS_ORIGINS": ["https://belgematik.vercel.app"],
}


# ---------------------------------------------------------------- canli_ayar_sorunlari (birim)

def test_dogru_canli_ayarda_hata_ve_uyari_yok():
    assert config.canli_ayar_sorunlari(DOGRU_AYAR) == ([], [])


@pytest.mark.parametrize("degisiklik, beklenen", [
    ({"SECRET_KEY": config.VARSAYILAN_GIZLI_ANAHTAR}, "varsayılan"),
    ({"SECRET_KEY": config.ORNEK_GIZLI_ANAHTAR}, "örnek"),  # H14-1
    ({"SECRET_KEY": "kisa-anahtar"}, "en az 32"),
    ({"SECRET_KEY": ""}, "en az 32"),
    ({"DATABASE_URL": ""}, "DATABASE_URL"),
    ({"DEBUG": True}, "DEBUG"),
])
def test_eksik_canli_ayar_hata_verir(degisiklik, beklenen):
    hatalar, _ = config.canli_ayar_sorunlari({**DOGRU_AYAR, **degisiklik})
    assert len(hatalar) == 1
    assert beklenen in hatalar[0]


def test_sadece_yerel_cors_adresi_uyari_verir():
    _, uyarilar = config.canli_ayar_sorunlari({**DOGRU_AYAR, "CORS_ORIGINS": ["http://localhost:5173"]})
    assert any("yerel" in u for u in uyarilar)


def test_https_olmayan_cors_adresi_uyari_verir():
    _, uyarilar = config.canli_ayar_sorunlari({**DOGRU_AYAR, "CORS_ORIGINS": ["http://belgematik.com"]})
    assert any("https" in u for u in uyarilar)


# ---------------------------------------------------------------- create_app (birim)

def test_canli_ortam_varsayilan_anahtarla_baslamaz(monkeypatch):
    monkeypatch.setattr(config.ProductionConfig, "SECRET_KEY", config.VARSAYILAN_GIZLI_ANAHTAR)
    monkeypatch.setattr(config.ProductionConfig, "DATABASE_URL", DOGRU_AYAR["DATABASE_URL"])
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        create_app("production")


def test_canli_ortam_veritabani_adresi_yoksa_baslamaz(monkeypatch):
    monkeypatch.setattr(config.ProductionConfig, "SECRET_KEY", GUCLU_ANAHTAR)
    monkeypatch.setattr(config.ProductionConfig, "DATABASE_URL", "")
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        create_app("production")


def test_canli_ortam_dogru_ayarla_baslar(monkeypatch):
    monkeypatch.setattr(config.ProductionConfig, "SECRET_KEY", GUCLU_ANAHTAR)
    monkeypatch.setattr(config.ProductionConfig, "DATABASE_URL", DOGRU_AYAR["DATABASE_URL"])
    uygulama = create_app("production")
    assert uygulama.config["DEBUG"] is False
    assert uygulama.test_client().get("/api/saglik").status_code == 200


def test_yanlis_yazilmis_ortam_adi_reddedilir():
    """FLASK_ENV=prod gibi bir yazım hatası sessizce geliştirme moduna düşmemeli."""
    with pytest.raises(RuntimeError, match="FLASK_ENV"):
        create_app("prod")


# ---------------------------------------------------------------- /api/hazir (entegrasyon)

@pytest.fixture
def client():
    return create_app("testing").test_client()


@pytest.fixture
def conn():
    with baglanti() as c:
        yield c


def test_hazir_veritabani_bagli_ve_sema_guncel(client):
    cevap = client.get("/api/hazir")
    veri = cevap.get_json()
    assert cevap.status_code == 200
    assert veri["hazir"] is True
    assert [k["ad"] for k in veri["kontroller"]] == ["Veritabanı", "Şema (migration)"]


def test_hazir_migration_eksikse_503(client, monkeypatch):
    monkeypatch.setattr(migrasyon, "bekleyenler", lambda conn: ["999_unutulan.sql"])
    cevap = client.get("/api/hazir")
    assert cevap.status_code == 503
    assert "999_unutulan.sql" in cevap.get_data(as_text=True)


def test_hazir_veritabani_yoksa_503_ve_adres_sizmaz(client, monkeypatch):
    sahte = "postgresql://gizlikullanici:GizliSifre42@olmayan-sunucu.invalid:5432/x"
    monkeypatch.setenv("DATABASE_URL", sahte)
    cevap = client.get("/api/hazir")
    metin = cevap.get_data(as_text=True)
    assert cevap.status_code == 503
    assert "GizliSifre42" not in metin and "gizlikullanici" not in metin


def test_bekleyen_migration_bulunur(conn, tmp_path):
    (tmp_path / "001_tablolari_olustur.sql").write_text("-- zaten uygulanmış", encoding="utf-8")
    (tmp_path / "999_yeni.sql").write_text("-- henüz uygulanmamış", encoding="utf-8")
    assert migrasyon.bekleyenler(conn, tmp_path) == ["999_yeni.sql"]
    assert migrasyon.bekleyenler(conn) == []  # gerçek klasör: hepsi uygulanmış


def test_ortam_raporu_anahtar_degerini_yazmaz(monkeypatch):
    uygulama = create_app("testing")
    monkeypatch.setenv("AI_API_ANAHTARI", "AIzaGERCEKANAHTAR123")
    rapor = sistem_servisi.ortam_raporu({**uygulama.config, "SECRET_KEY": GUCLU_ANAHTAR})
    metin = str(rapor)
    assert GUCLU_ANAHTAR not in metin
    assert "AIzaGERCEKANAHTAR123" not in metin
    assert {k["ad"] for k in rapor} >= {"Python", "SECRET_KEY", "Veritabanı", "Tesseract OCR"}


def test_regresyon_H14_1_env_example_anahtari_hata_sayilir():
    """H14-1: .env.example'daki yer tutucu SECRET_KEY 36 karakter olduğu için 'tamam' görünüyordu."""
    uygulama = create_app("testing")
    rapor = sistem_servisi.ortam_raporu({**uygulama.config, "SECRET_KEY": config.ORNEK_GIZLI_ANAHTAR})
    anahtar = next(k for k in rapor if k["ad"] == "SECRET_KEY")
    assert anahtar["durum"] == "hata"


def test_env_example_ornek_anahtari_config_ile_ayni():
    """.env.example'daki metin değişirse config.py'deki sabit de güncellenmeli (yoksa H14-1 geri gelir)."""
    from pathlib import Path

    metin = (Path(config.BASE_DIR) / ".env.example").read_text(encoding="utf-8")
    assert f"SECRET_KEY={config.ORNEK_GIZLI_ANAHTAR}" in metin


# ---------------------------------------------------------------- v1.1.0: canlıya alma

@pytest.fixture
def tek_adres(tmp_path, monkeypatch):
    """Derlenmiş frontend'i taklit eden klasör: backend ekranları da kendisi sunar."""
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<!doctype html><title>Belgematik</title>", encoding="utf-8")
    (tmp_path / "assets" / "index-abc.js").write_text("console.log(1)", encoding="utf-8")
    (tmp_path.parent / "gizli.txt").write_text("SIR", encoding="utf-8")
    monkeypatch.setattr(config.TestingConfig, "FRONTEND_KLASORU", str(tmp_path))
    return create_app("testing").test_client()


def test_frontend_ayni_adresten_sunulur(tek_adres):
    ana = tek_adres.get("/")
    assert ana.status_code == 200 and b"Belgematik" in ana.data
    assert ana.headers["Cache-Control"] == "no-cache"
    js = tek_adres.get("/assets/index-abc.js")
    assert js.status_code == 200 and "max-age=31536000" in js.headers["Cache-Control"]
    assert tek_adres.get("/api/saglik").get_json()["durum"] == "calisiyor"  # API etkilenmez


def test_olmayan_api_adresi_json_404_doner(tek_adres):
    cevap = tek_adres.get("/api/boyle-bir-sey-yok")
    assert cevap.status_code == 404 and cevap.is_json


def test_frontend_klasoru_disina_cikilamaz(tek_adres):
    assert tek_adres.get("/../gizli.txt").status_code == 404
    assert tek_adres.get("/assets/../../gizli.txt").status_code == 404
    assert b"SIR" not in tek_adres.get("/%2e%2e/gizli.txt").data


def test_frontend_yoksa_ana_adres_bilgi_doner(client):
    assert client.get("/").is_json


def test_ayni_adreste_cors_uyarisi_verilmez():
    _, uyarilar = config.canli_ayar_sorunlari({**DOGRU_AYAR, "CORS_ORIGINS": ["http://localhost:5173"],
                                               "FRONTEND_KLASORU": "/uygulama/frontend"})
    assert uyarilar == []


def test_sistem_semalari_migration_ile_gelir(conn):
    """Canlıda seed çalışmaz; fis/fatura/kartvizit şemaları migration 010 ile gelmeli."""
    from pathlib import Path

    satirlar = conn.execute(
        "SELECT s.ad, count(a.id) AS alan FROM semalar s JOIN sema_alanlari a ON a.sema_id = s.id "
        "WHERE s.sistem_semasi_mi GROUP BY s.ad ORDER BY s.ad").fetchall()
    assert [(r["ad"], r["alan"]) for r in satirlar] == [("fatura", 7), ("fis", 7), ("kartvizit", 4)]
    # Tekrar çalıştırılırsa hiçbir şey eklemez (yerel veritabanlarını bozmaz)
    with conn.transaction():
        conn.execute((Path(config.BASE_DIR) / "db/migrations/010_sistem_semalari.sql").read_text(encoding="utf-8"))
    tekrar = conn.execute("SELECT count(*) AS n FROM sema_alanlari a JOIN semalar s ON s.id = a.sema_id "
                          "WHERE s.sistem_semasi_mi").fetchone()["n"]
    assert tekrar == 18
