"""
duzeltme_servisi.py - Düzeltme arayüzü modülü (İŞ katmanı, Hafta 11).

    DÜZELT   -> kullanıcı bir alanın değerini değiştirir (veya "doğru" der)
    ONAYLA   -> kayıt kontrol edildi, muhasebeye gidebilir; kayıt KİLİTLENİR
    ONAYI KALDIR -> kilit açılır, tekrar düzeltilebilir
    GEÇMİŞ   -> kim, ne zaman, neyi neye değiştirdi

DÜZELTMENİN ADIMLARI (hepsi TEK transaction, kayıt kilitli):
    1) Sahiplik: belge kullanıcının değilse 404 (başkasının kaydı düzeltilemez)
    2) Kilit:    kayıt onaylıysa 409 (onaylı veri değişmez)
    3) Biçim:    "247,50 TL" -> "247.50"; çevrilemezse 400
    4) DOĞRULAMA: alan kuralları (zorunlu, tip, VKN kontrol hanesi, regex). Geçmezse 400,
                 hiçbir şey kaydedilmez. -> Kullanıcı girişi de OCR/yapay zekâ çıktısı gibi
                 kontrol edilir; "insan girdi, doğrudur" denmez.
    5) Kaydet + geçmişe yaz
    6) TÜM alanlar ve iş kuralları yeniden doğrulanır (bir alanın değişmesi KDV kuralını
       etkileyebilir) ve kaydın durumu yeniden hesaplanır.

Önceki modüllerle bağlantı:
    Hafta 5 kimlik (kullanıcı id'si token'dan) · Hafta 6 belge sahipliği · Hafta 7 doğrulayıcı
    · Hafta 10 biçimlendirme ve düşük güven işareti
"""

from app.data.db import baglanti
from app.data.repositories import duzeltme_repo
from app.services import belge_servisi
from app.services.cikarim_servisi import CikarimHatasi, sonuc
from app.services.validation.bicim import degeri_bicimle
from app.services.validation.dogrulayici import alan_dogrula, dogrula
from app.services.validation.onay_kurallari import durum_hesapla, onay_engelleri


def _kilitli_kayit(conn, kullanici_id, belge_id):
    kayit = duzeltme_repo.son_cikarimi_kilitle(conn, belge_id, kullanici_id)
    if kayit is None:
        raise CikarimHatasi("Bu belge henüz işlenmedi.", 404)
    return kayit


def _yeniden_dogrula(conn, kayit_id, degerler):
    """
    Bütün alanları ve iş kurallarını yeniden doğrular, sonucu yazar.
    Döndürür: (yeni_durum, engeller)
    """
    bulunanlar = {d["alan_adi"]: {"deger": d["deger"]} for d in degerler}
    alan_sonuclari, kural_sonuclari, _ = dogrula(degerler, bulunanlar)

    alanlar = [{**d, "gecerli_mi": alan_sonuclari[d["alan_adi"]]["gecerli"],
                "hata_mesaji": alan_sonuclari[d["alan_adi"]]["hata_mesaji"]} for d in degerler]
    durum = durum_hesapla(alanlar, kural_sonuclari)
    duzeltme_repo.dogrulama_yaz(
        conn, kayit_id,
        {a["deger_id"]: (a["gecerli_mi"], a["hata_mesaji"]) for a in alanlar},
        kural_sonuclari, durum,
    )
    return durum, onay_engelleri(alanlar, kural_sonuclari)


# ================================================================ DÜZELT
def duzelt(kullanici_id, belge_id, alan_id, girilen):
    """
    Bir alanı düzeltir. Değer aynıysa "kontrol edildi" olarak işaretlenir.
    Döndürür: güncel çıkarım sonucu (sonuc() biçiminde)
    """
    belge_servisi.getir(kullanici_id, belge_id)  # 1) sahiplik (değilse 404)

    if girilen is not None and not isinstance(girilen, (str, int, float)):
        raise CikarimHatasi("deger metin veya sayı olmalı.", 400)
    if isinstance(girilen, str) and len(girilen) > 255:
        raise CikarimHatasi("Değer en fazla 255 karakter olabilir.", 400)

    with baglanti() as conn, conn.transaction():
        kayit = _kilitli_kayit(conn, kullanici_id, belge_id)
        if kayit["durum"] == "onaylandi":  # 2) kilit
            raise CikarimHatasi("Onaylanmış kayıt düzeltilemez. Önce onayı kaldırın.", 409)

        degerler = duzeltme_repo.degerler(conn, kayit["id"])
        satir = next((d for d in degerler if d["alan_id"] == alan_id), None)
        if satir is None:
            raise CikarimHatasi("Bu alan bu çıkarımda yok.", 404)

        # 3) biçim  ("247,50 TL" -> "247.50")
        yeni, neden = degeri_bicimle(satir, girilen)
        if neden:
            raise CikarimHatasi(f"{satir['alan_adi']}: {neden}", 400)

        # 4) DOĞRULAMA: geçersiz değer KAYDEDİLMEZ
        gecerli, mesaj = alan_dogrula(satir, yeni)
        if not gecerli:
            raise CikarimHatasi(f"{satir['alan_adi']}: {mesaj}", 400)

        # 5) kaydet + geçmiş
        eski = None if satir["deger"] is None else str(satir["deger"])
        degisti = eski != yeni
        duzeltme_repo.deger_guncelle(conn, satir["deger_id"], yeni, degisti)
        duzeltme_repo.gecmis_ekle(conn, satir["deger_id"], kullanici_id,
                                  "duzeltme" if degisti else "kontrol", eski, yeni)

        # 6) bütün kayıt yeniden doğrulanır
        for d in degerler:
            if d["deger_id"] == satir["deger_id"]:
                d.update(deger=yeni, kontrol_edildi=True,
                         duzeltildi_mi=d["duzeltildi_mi"] or degisti)
        _yeniden_dogrula(conn, kayit["id"], degerler)

    return sonuc(kullanici_id, belge_id)


# ================================================================ ONAY
def onayla(kullanici_id, belge_id):
    """Kaydı onaylar. Engel varsa 409 + engellerin listesi."""
    belge_servisi.getir(kullanici_id, belge_id)
    with baglanti() as conn, conn.transaction():
        kayit = _kilitli_kayit(conn, kullanici_id, belge_id)
        if kayit["durum"] == "onaylandi":
            raise CikarimHatasi("Bu kayıt zaten onaylanmış.", 409)

        # Onaydan hemen önce son kez doğrula (veritabanındaki hal ne olursa olsun)
        _, engeller = _yeniden_dogrula(conn, kayit["id"], duzeltme_repo.degerler(conn, kayit["id"]))
        if engeller:
            raise CikarimHatasi("Kayıt onaylanamaz; önce sorunları düzeltin.", 409, engeller)
        duzeltme_repo.onay_yaz(conn, kayit["id"], kullanici_id)
    return sonuc(kullanici_id, belge_id)


def onayi_kaldir(kullanici_id, belge_id):
    """Onayı geri alır; kayıt tekrar düzeltilebilir hale gelir."""
    belge_servisi.getir(kullanici_id, belge_id)
    with baglanti() as conn, conn.transaction():
        kayit = _kilitli_kayit(conn, kullanici_id, belge_id)
        if kayit["durum"] != "onaylandi":
            raise CikarimHatasi("Bu kayıt onaylı değil.", 409)
        degerler = duzeltme_repo.degerler(conn, kayit["id"])
        duzeltme_repo.onay_kaldir(conn, kayit["id"], "duzeltildi" if any(
            d["duzeltildi_mi"] for d in degerler) else "dogrulandi")
    return sonuc(kullanici_id, belge_id)


# ================================================================ GEÇMİŞ
def gecmis(kullanici_id, belge_id):
    belge_servisi.getir(kullanici_id, belge_id)
    with baglanti() as conn:
        kayit = duzeltme_repo.son_cikarimi_kilitle(conn, belge_id, kullanici_id)
        if kayit is None:
            raise CikarimHatasi("Bu belge henüz işlenmedi.", 404)
        satirlar = duzeltme_repo.gecmis(conn, kayit["id"])
    return [{**s, "tarih": s["tarih"].isoformat()} for s in satirlar]
