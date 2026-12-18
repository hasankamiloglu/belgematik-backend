"""
bicim.py - Değerleri sistemin kullandığı biçime çevirme (Hafta 10'da yazıldı, Hafta 11'de ortak modül).

Aynı fonksiyonu iki yer kullanıyor:
    - Yapay zekâ çıktısı doğrulanırken (ai/cikti_dogrulama.py)
    - Kullanıcı düzeltme ekranında değer girerken (duzeltme_servisi.py)
Kullanıcı "247,50 TL" yazsa da yapay zekâ "247.50" yazsa da veritabanına aynı biçimde
("247.50") kaydedilir. Böylece doğrulama kuralları tek bir biçimle çalışır.
"""

import re

from app.services.extraction.metin_araclari import kdv_oranlari_bul, para_coz, tarih_coz


def degeri_bicimle(alan, deger):
    """
    Değeri alanın veri tipine göre SİSTEM BİÇİMİNE çevirir.
    Döndürür: (deger, None) veya çevrilemezse (None, "neden").

        para   "1.234,50 TL" / "247,5" / "247.50" -> "1234.50" / "247.50" / "247.50"
        tarih  "12.10.2026" / "2026-10-12"        -> "2026-10-12"
        sayi   KDV oranı "%20" / "20.0"           -> "20"
        metin  numara alanları "123 456 7808"     -> "1234567808"
    """
    if deger is None:
        return None, None
    metin = str(deger).strip()
    if metin == "" or metin.lower() in ("null", "none", "yok", "-"):
        return None, None

    tip, ad = alan["veri_tipi"], alan["alan_adi"]
    if tip == "para":
        # Hafta 13 (H13-1): eksi işareti sessizce siliniyordu ("-5,00" -> 5.00)
        if re.search(r"^[-(]|[-)]$", metin.replace("TL", "").replace("₺", "").strip()):
            return None, "Tutar negatif olamaz (iade fişleri desteklenmiyor)."
        tutar = para_coz(metin.replace(" ", ""))
        if tutar is None:
            # Model "1234.50" yazdıysa para_coz zaten çözer; "1234.5" / "1234,5" gibi tek haneli kuruş.
            # Hafta 13 düzeltmesi (H13-2): eskiden sadece noktalı hali ("15.5") kabul ediliyordu,
            # kullanıcının yazdığı "15,5" reddediliyordu.
            tek = re.fullmatch(r"(\d+)[.,](\d)", metin.replace(" ", ""))
            tutar = para_coz(f"{tek.group(1)},{tek.group(2)}0") if tek else None
        return (f"{tutar:.2f}", None) if tutar is not None else (None, "Para biçimi anlaşılamadı.")

    if tip == "tarih":
        tarih = tarih_coz(metin)
        return (tarih.isoformat(), None) if tarih else (None, "Tarih biçimi anlaşılamadı.")
    if tip == "sayi":
        if ad == "kdv_orani":
            metin = re.sub(r"[.,]0+$", "", metin.replace(" ", ""))  # "20.0" -> "20"
            oranlar = kdv_oranlari_bul(metin if "%" in metin else f"%{metin}")
            return (str(oranlar[0]), None) if oranlar else (None, "KDV oranı anlaşılamadı.")
        rakam = re.fullmatch(r"-?\d+(?:[.,]\d+)?", metin)
        return (metin.replace(",", "."), None) if rakam else (None, "Sayı biçimi anlaşılamadı.")
    # metin
    if ad in ("vergi_no", "tckn", "fis_no", "fatura_no") or ad.endswith("_no"):
        rakamlar = re.sub(r"\D", "", metin)
        if rakamlar and len(rakamlar) >= len(re.sub(r"\s", "", metin)) * 0.6:
            return rakamlar, None  # "VKN: 123 456 7808" -> "1234567808"
    return metin[:255], None
