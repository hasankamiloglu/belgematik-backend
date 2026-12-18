"""
rapor_servisi.py - Çıkarım Kalitesi Raporu (İŞ katmanı, Hafta 12).

METRİKLER (hepsi "her belgenin son çıkarımı" üzerinden, seçilen tarih aralığında):

    Alan doğruluğu   = onaylı kayıtlarda DÜZELTİLMEDEN kabul edilen alan / onaylı kayıtlardaki alan
                       -> "Sistem (OCR veya yapay zekâ) alanların ne kadarını doğru buldu?"
    Belge doğruluğu  = HİÇ düzeltme gerekmeden onaylanan belge / onaylanan belge
                       -> "Kullanıcının hiç dokunmadan onayladığı belge oranı" (iş yükü göstergesi)
    Bulunamama oranı = ilk çıkarımda BOŞ gelen alan / o alanın çıkarım sayısı
                       -> Hiç bulunamayan alan "yanlış" değil, "eksik"tir; ayrı sayılır.
    Onay oranı       = onaylanan / toplam çıkarım
    Güven kalibrasyonu = ilk güven aralığına göre gerçek doğruluk

NEDEN BU METRİKLER?
    - Doğruluk, kullanıcının düzeltmesine dayanır: insan kontrolü = gerçek cevap.
    - Alan bazında doğruluk, HANGİ alanın sorunlu olduğunu gösterir (şemadaki anahtar
      kelimeler o alan için iyileştirilir).
    - Kalibrasyon, güven skorunun anlamlı olup olmadığını gösterir: "%90 güven"
      gerçekte %60 doğruysa kullanıcı güven skoruna güvenmemeli.

EKSİK/AZ VERİ:
    - Oran hesaplanamıyorsa (payda 0) None döner; ekranda "—" görünür. 0 YAZILMAZ
      (0, "hepsi yanlış" demektir; "veri yok" ile karıştırılmamalı).
    - Payda MIN_ORNEK'ten küçükse sonuç "az_veri" olarak işaretlenir: 2 belgeden
      %100 doğruluk çıkması anlamlı değildir.
"""

import csv
import io
from datetime import date, timedelta

from app.data.db import baglanti
from app.data.repositories import rapor_repo

MIN_ORNEK = 5          # bundan az örnekle hesaplanan oran "az veri" sayılır
UYARI_DOGRULUK = 0.80  # alan doğruluğu bunun altındaysa uyarı
EN_UZUN_ARALIK = 366   # gün


class RaporHatasi(Exception):
    def __init__(self, mesaj, durum_kodu=400):
        super().__init__(mesaj)
        self.mesaj = mesaj
        self.durum_kodu = durum_kodu


def oran(pay, payda):
    """pay / payda; payda 0 ise None (veri yok)."""
    return round(pay / payda, 4) if payda else None


def _metrik(pay, payda, tersi=False):
    """Oran + örnek sayısı + az veri işareti. tersi=True -> 1 - oran (düzeltilen -> doğru)."""
    deger = oran(pay, payda)
    if deger is not None and tersi:
        deger = round(1 - deger, 4)
    return {"oran": deger, "n": payda, "az_veri": payda < MIN_ORNEK}


def _tarih(metin, varsayilan):
    if not metin:
        return varsayilan
    try:
        return date.fromisoformat(metin)
    except ValueError:
        raise RaporHatasi(f"Tarih YYYY-AA-GG biçiminde olmalı: '{metin}'")


def parametreler(kullanici, baslangic=None, bitis=None, sema_id=None, kapsam="kendi"):
    """İstek parametrelerini doğrular. Döndürür: sorgularda kullanılacak sözlük."""
    bitis_t = _tarih(bitis, date.today())
    baslangic_t = _tarih(baslangic, bitis_t - timedelta(days=29))  # varsayılan: son 30 gün
    if baslangic_t > bitis_t:
        raise RaporHatasi("Başlangıç tarihi bitişten sonra olamaz.")
    if (bitis_t - baslangic_t).days >= EN_UZUN_ARALIK:
        raise RaporHatasi("Tarih aralığı en fazla 1 yıl olabilir.")
    if kapsam not in ("kendi", "tum"):
        raise RaporHatasi("kapsam 'kendi' veya 'tum' olmalı.")
    if kapsam == "tum" and kullanici["yetki"] != "yonetici":
        raise RaporHatasi("Tüm kullanıcıların raporunu sadece yönetici görebilir.", 403)
    try:
        sema = int(sema_id) if sema_id not in (None, "") else None
    except ValueError:
        raise RaporHatasi("sema_id sayı olmalı.")
    # Hafta 13 düzeltmesi (H13-4): PostgreSQL INTEGER en fazla 2.147.483.647 tutar.
    # Daha büyük bir sayı veritabanında "integer out of range" hatasıyla 500 veriyordu.
    if sema is not None and not 1 <= sema <= 2_147_483_647:
        raise RaporHatasi("sema_id geçersiz.")
    return {"kullanici_id": None if kapsam == "tum" else kullanici["id"], "sema_id": sema,
            "baslangic": baslangic_t, "bitis": bitis_t, "kapsam": kapsam}


def kalite_raporu(kullanici, **istek):
    p = parametreler(kullanici, **istek)
    with baglanti() as conn:
        o = rapor_repo.ozet(conn, p)
        alanlar = rapor_repo.alan_bazinda(conn, p)
        yontemler = rapor_repo.yontem_bazinda(conn, p)
        araliklar = rapor_repo.guven_araliklari(conn, p)
        gunler = rapor_repo.gunluk(conn, p)

    alan_listesi = [{
        "sema": a["sema"], "alan_adi": a["alan_adi"],
        "toplam": a["toplam"], "onayli": a["onayli"], "duzeltilen": a["duzeltilen"],
        "bulunamadi": a["bulunamadi"],
        "dogruluk": _metrik(a["duzeltilen"], a["onayli"], tersi=True),
        "bulunamama": _metrik(a["bulunamadi"], a["toplam"]),
        "ort_ilk_guven": float(a["ort_ilk_guven"]) if a["ort_ilk_guven"] is not None else None,
    } for a in alanlar]

    # En çok düzeltilen alan: önce düzeltme SAYISI, eşitse ORAN (az veride oran yanıltır)
    en_cok = max((a for a in alan_listesi if a["duzeltilen"]),
                 key=lambda a: (a["duzeltilen"], 1 - (a["dogruluk"]["oran"] or 0)), default=None)

    rapor = {
        "filtre": {"baslangic": p["baslangic"].isoformat(), "bitis": p["bitis"].isoformat(),
                   "sema_id": p["sema_id"], "kapsam": p["kapsam"]},
        "ozet": {
            "cikarim": o["cikarim"], "onaylanan": o["onaylanan"], "bekleyen": o["bekleyen"],
            "dogrulanan": o["dogrulanan"], "duzeltilen": o["duzeltilen"],
            "eski_bekleyen": o["eski_bekleyen"],
            "alan_dogrulugu": _metrik(o["onayli_duzeltilen_alan"], o["onayli_alan"], tersi=True),
            "belge_dogrulugu": _metrik(o["duzeltme_gereken_belge"], o["onaylanan"], tersi=True),
            "onay_orani": _metrik(o["onaylanan"], o["cikarim"]),
        },
        "en_cok_duzeltilen": en_cok and {"sema": en_cok["sema"], "alan_adi": en_cok["alan_adi"],
                                         "duzeltilen": en_cok["duzeltilen"],
                                         "dogruluk": en_cok["dogruluk"]},
        "alanlar": alan_listesi,
        "yontemler": [{
            "yontem": y["yontem"], "cikarim": y["cikarim"], "onaylanan": y["onaylanan"],
            "dogruluk": _metrik(y["duzeltilen"], y["onayli_alan"], tersi=True),
            "ort_ilk_guven": float(y["ort_ilk_guven"]) if y["ort_ilk_guven"] is not None else None,
        } for y in yontemler],
        "guven_araliklari": [{
            "aralik": g["aralik"], "alan": g["alan"],
            "dogruluk": _metrik(g["duzeltilen"], g["alan"], tersi=True),
        } for g in araliklar],
        "gunluk": [{"gun": g["gun"].isoformat(), "islenen": g["islenen"],
                    "onaylanan": g["onaylanan"]} for g in gunler],
    }
    rapor["uyarilar"] = uyarilar(rapor)
    return rapor


def uyarilar(rapor):
    """
    BİLDİRİMLER: Rapordan kullanıcının dikkat etmesi gereken durumlar.
    Her uyarı: {"seviye": "uyari" | "bilgi", "mesaj": "..."}
    """
    liste = []
    o = rapor["ozet"]
    if o["onaylanan"] == 0:
        liste.append({"seviye": "bilgi", "mesaj": "Bu aralıkta onaylanmış kayıt yok; doğruluk ölçülemez. "
                      "Doğruluk, kullanıcının kontrol edip onayladığı kayıtlardan hesaplanır."})
    if o["eski_bekleyen"]:
        liste.append({"seviye": "uyari", "mesaj": f"{o['eski_bekleyen']} kayıt 7 günden uzun süredir onay bekliyor."})
    for a in rapor["alanlar"]:
        d = a["dogruluk"]
        if d["oran"] is not None and not d["az_veri"] and d["oran"] < UYARI_DOGRULUK:
            liste.append({"seviye": "uyari", "mesaj": (
                f"{a['sema']} / {a['alan_adi']}: onaylı kayıtların %{round((1 - d['oran']) * 100)}'inde "
                "düzeltildi. Şemadaki anahtar kelimeleri gözden geçirin.")})
    for g in rapor["guven_araliklari"]:
        d = g["dogruluk"]
        if g["aralik"] == "0.90-1.00" and d["oran"] is not None and not d["az_veri"] and d["oran"] < 0.90:
            liste.append({"seviye": "uyari", "mesaj": (
                f"Güveni %90'ın üstündeki alanların sadece %{round(d['oran'] * 100)}'i doğru çıktı: "
                "güven skoru fazla iyimser, yüksek güvene rağmen kontrol edin.")})
    return liste


# ================================================================ CSV
def _sayi(x):
    """Türkçe Excel için: 0.8571 -> '85,7' (yüzde), None -> ''"""
    return "" if x is None else f"{x * 100:.1f}".replace(".", ",")


def _hucre(deger):
    """
    Güvenlik denetimi (v1.1.0) - CSV/Excel formül enjeksiyonu: "=", "+", "-", "@" ile başlayan
    metni Excel FORMÜL olarak çalıştırır (ör. =HYPERLINK(...)). Bu metinlerin başına ' eklenir,
    Excel onları düz yazı gösterir. Şema ve alan adları zaten sadece harf/rakam/_ kabul ediyor;
    bu ikinci bir kilit (savunma derinliği).
    """
    if isinstance(deger, str) and deger[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + deger
    return deger


def csv_olustur(rapor):
    """
    Raporu Excel'de açılabilen CSV'ye çevirir.
    Türkçe Excel için: ayırıcı ';', ondalık ',' ve dosya başında BOM (Ş, İ, ğ bozulmasın).
    """
    t = io.StringIO()
    y = csv.writer(t, delimiter=";", lineterminator="\r\n")
    f, o = rapor["filtre"], rapor["ozet"]
    y.writerow(["Belgematik - Çıkarım Kalitesi Raporu"])
    y.writerow(["Tarih aralığı", f["baslangic"], f["bitis"]])
    y.writerow(["Kapsam", "Tüm kullanıcılar" if f["kapsam"] == "tum" else "Kendi belgelerim"])
    y.writerow([])
    y.writerow(["ÖZET", "Değer", "Örnek sayısı (n)"])
    y.writerow(["Toplam çıkarım", o["cikarim"], ""])
    y.writerow(["Onaylanan", o["onaylanan"], ""])
    y.writerow(["Onay bekleyen", o["bekleyen"], ""])
    for ad, anahtar in (("Alan doğruluğu (%)", "alan_dogrulugu"),
                        ("Belge doğruluğu (%)", "belge_dogrulugu"),
                        ("Onay oranı (%)", "onay_orani")):
        y.writerow([ad, _sayi(o[anahtar]["oran"]), o[anahtar]["n"]])
    y.writerow([])
    y.writerow(["ALAN BAZINDA", "Şema", "Çıkarım", "Onaylı", "Düzeltilen", "Doğruluk (%)",
                "Bulunamadı", "Bulunamama (%)", "Ort. ilk güven (%)"])
    for a in rapor["alanlar"]:
        y.writerow([_hucre(a["alan_adi"]), _hucre(a["sema"]), a["toplam"], a["onayli"], a["duzeltilen"],
                    _sayi(a["dogruluk"]["oran"]), a["bulunamadi"], _sayi(a["bulunamama"]["oran"]),
                    _sayi(a["ort_ilk_guven"])])
    y.writerow([])
    y.writerow(["YÖNTEM", "Çıkarım", "Onaylanan", "Doğruluk (%)", "Ort. ilk güven (%)"])
    for m in rapor["yontemler"]:
        y.writerow([_hucre(m["yontem"]), m["cikarim"], m["onaylanan"], _sayi(m["dogruluk"]["oran"]),
                    _sayi(m["ort_ilk_guven"])])
    y.writerow([])
    y.writerow(["GÜVEN ARALIĞI", "Alan", "Gerçek doğruluk (%)"])
    for g in rapor["guven_araliklari"]:
        y.writerow([g["aralik"].replace(".", ","), g["alan"], _sayi(g["dogruluk"]["oran"])])
    y.writerow([])
    y.writerow(["GÜN", "İşlenen", "Onaylanan"])
    for g in rapor["gunluk"]:
        y.writerow([g["gun"], g["islenen"], g["onaylanan"]])
    return "﻿" + t.getvalue()
