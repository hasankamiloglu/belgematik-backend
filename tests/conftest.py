"""
conftest.py - pytest'in TÜM testlerden önce otomatik okuduğu ayar dosyası.

Parola hash'leme bilerek yavaştır (600.000 tekrar). Testlerde onlarca hash
hesaplandığı için tekrar sayısını sadece testlerde 1.000'e düşürüyoruz.
Bu satır, parola.py import edilmeden ÖNCE çalışmalı; conftest bunu sağlar.
Gerçek uygulama (python run.py) bu dosyayı hiç okumaz.
"""

import os

import pytest

os.environ.setdefault("PAROLA_ITERASYON", "1000")

# Hafta 9: Testler GERÇEK OCR API'sini çağırmamalı (hem kotayı harcar hem internete bağlı olur).
# .env'de anahtar olsa bile testlerde Tesseract kullanılır. Harici API testleri
# (test_harici_api.py) internete hiç çıkmadan SAHTE cevaplarla çalışır.
os.environ["OCR_MOTORU"] = "tesseract"

# Hafta 10: Testler gerçek yapay zekâ servisini de çağırmamalı. Yapay zekâ testleri
# (test_yapay_zeka.py) sahte cevaplar kullanır ve anahtarı kendileri ayarlar.
os.environ["AI_API_ANAHTARI"] = ""


# ----------------------------------------------------------------------------- Hafta 13
# TEST PİRAMİDİ: her test otomatik olarak bir seviyeye ayrılır.
#   birim       -> tek fonksiyon; veritabanı / HTTP yok; çok hızlı, ÇOK sayıda
#   entegrasyon -> API + veritabanı birlikte (client / conn fixture'ı kullanan testler)
#   uctan_uca   -> kayıttan onaya kadar bütün akış (test_uctan_uca.py)
# Sadece bir seviyeyi çalıştırmak için:  python -m pytest -m birim
ENTEGRASYON_FIXTURELARI = {"client", "conn"}


def pytest_configure(config):
    for ad, aciklama in (("birim", "tek fonksiyon, veritabanı yok"),
                         ("entegrasyon", "API + veritabanı"),
                         ("uctan_uca", "bütün kullanıcı akışı")):
        config.addinivalue_line("markers", f"{ad}: {aciklama}")


def pytest_collection_modifyitems(items):
    for test in items:
        if "test_uctan_uca" in test.nodeid:
            test.add_marker(pytest.mark.uctan_uca)
        elif ENTEGRASYON_FIXTURELARI & set(test.fixturenames):
            test.add_marker(pytest.mark.entegrasyon)
        else:
            test.add_marker(pytest.mark.birim)
