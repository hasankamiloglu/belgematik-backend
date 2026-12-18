"""
test_guvenlik.py - Güvenlik denetimi testleri (v1.1.0).

20 maddelik denetim listesinden kodla kontrol edilebilenler:
hız sınırı (5), güvenlik başlıkları (8, 10), hata ayrıntısı gizleme (17),
toplu atama (15), CSV formül enjeksiyonu (8), CORS (12).
"""

import pytest

from app import create_app
from app.api import hiz_siniri
from app.services import rapor_servisi


@pytest.fixture
def client():
    uygulama = create_app("testing")
    uygulama.config["HIZ_SINIRI"] = True
    hiz_siniri.sifirla()
    yield uygulama.test_client()
    hiz_siniri.sifirla()


def test_kayit_hiz_siniri_429_ve_retry_after(client):
    """Aynı IP'den saatte 5'ten fazla kayıt denemesi 429 alır (veritabanına hiç ulaşmadan)."""
    kodlar = [client.post("/api/auth/kayit", json={}).status_code for _ in range(6)]
    assert kodlar[:5] == [400] * 5   # boş gövde: doğrulama hatası, ama sayılır
    assert kodlar[5] == 429
    cevap = client.post("/api/auth/kayit", json={})
    assert int(cevap.headers["Retry-After"]) > 0 and "Çok fazla" in cevap.get_json()["hata"]


def test_giris_hiz_siniri_farkli_epostalarla_da_calisir(client):
    """Her hesabın 5 deneme kilidi var; ama saldırgan her seferinde başka e-posta dener."""
    kodlar = [client.post("/api/auth/giris", json={"email": f"test_hiz{i}@ornek.test", "parola": "Yanlis1234"})
              .status_code for i in range(21)]
    assert kodlar[-1] == 429 and 429 not in kodlar[:20]
    from app.data.db import baglanti

    with baglanti() as c:  # giriş günlüğüne yazılan deneme kayıtlarını temizle
        c.execute("DELETE FROM giris_denemeleri WHERE email LIKE 'test\\_hiz%%@ornek.test'")


def test_hiz_siniri_ip_adresine_gore_ayri_sayar(client):
    for _ in range(5):
        client.post("/api/auth/kayit", json={}, environ_base={"REMOTE_ADDR": "10.0.0.1"})
    assert client.post("/api/auth/kayit", json={}, environ_base={"REMOTE_ADDR": "10.0.0.1"}).status_code == 429
    assert client.post("/api/auth/kayit", json={}, environ_base={"REMOTE_ADDR": "10.0.0.2"}).status_code == 400


def test_guvenlik_basliklari(client):
    h = client.get("/api/saglik").headers
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["X-Frame-Options"] == "DENY"
    assert "Strict-Transport-Security" not in h  # sadece canlıda (https)


def test_html_sayfada_csp_var(tmp_path, monkeypatch):
    import config

    (tmp_path / "index.html").write_text("<!doctype html>", encoding="utf-8")
    monkeypatch.setattr(config.TestingConfig, "FRONTEND_KLASORU", str(tmp_path))
    csp = create_app("testing").test_client().get("/").headers["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "frame-ancestors 'none'" in csp


def test_beklenmeyen_hata_ayrinti_gostermez(monkeypatch):
    uygulama = create_app("testing")
    uygulama.config["PROPAGATE_EXCEPTIONS"] = False  # canlıdaki gibi davransın

    @uygulama.route("/api/patlat")
    def patlat():
        raise RuntimeError("gizli/dosya/yolu.py SELECT * FROM kullanicilar")

    cevap = uygulama.test_client().get("/api/patlat")
    assert cevap.status_code == 500
    assert "SELECT" not in cevap.get_data(as_text=True) and "gizli" not in cevap.get_data(as_text=True)
    assert cevap.get_json()["hata"].startswith("Beklenmeyen")


def test_csv_formul_enjeksiyonu_etkisiz():
    assert rapor_servisi._hucre("=HYPERLINK(\"http://kotu.site\")").startswith("'=")
    assert rapor_servisi._hucre("@SUM(A1)") == "'@SUM(A1)"
    assert rapor_servisi._hucre("toplam_tutar") == "toplam_tutar"
    assert rapor_servisi._hucre(12) == 12


def test_cors_her_adrese_acik_degil(client):
    izinli = client.get("/api/saglik", headers={"Origin": "http://localhost:5173"})
    yabanci = client.get("/api/saglik", headers={"Origin": "https://kotu-site.example"})
    assert izinli.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"
    assert "Access-Control-Allow-Origin" not in yabanci.headers
