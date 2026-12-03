"""
onay_kurallari.py - Bir çıkarım ONAYLANABİLİR Mİ? Durumu ne olmalı? (Hafta 11)

İŞ KURALI: Bir kayıt ancak şu üç şart sağlanırsa onaylanabilir:
    1) Bütün alanlar geçerli          (zorunlu alan dolu, tip doğru, VKN kontrol hanesi tutuyor...)
    2) Bütün iş kuralları tutuyor     (KDV hesabı, Matrah + KDV = Toplam, KDV < Toplam)
    3) Düşük güvenli alanların hepsi kullanıcı tarafından KONTROL EDİLMİŞ
       (düzeltilmiş veya "doğru" denmiş)

Neden? Onaylanan veri muhasebeye gider. Hatalı veya kimsenin bakmadığı bir değer
"onaylı" görünürse yanlış vergi beyanına yol açar.

Bu modül veritabanına dokunmaz; sadece karar verir. Bu yüzden kolay test edilir
ve hem çıkarım servisi hem düzeltme servisi aynı kuralı kullanır.
"""
from datetime import date, timedelta


def onay_engelleri(alanlar, kural_sonuclari):
    """
    Onayı engelleyen sorunların listesi. Boş liste -> onaylanabilir.

    alanlar          -> [{"alan_adi", "gecerli_mi", "hata_mesaji", "dusuk_guven", "kontrol_edildi"}, ...]
    kural_sonuclari  -> [{"kural", "gecerli", "mesaj"}, ...]
    """
    engeller = []
    for a in alanlar:
        if not a["gecerli_mi"]:
            engeller.append(f"{a['alan_adi']}: {a.get('hata_mesaji') or 'geçersiz'}")
        elif a.get("dusuk_guven") and not a.get("kontrol_edildi"):
            engeller.append(f"{a['alan_adi']}: güveni düşük, kontrol edilmedi")
    for a in alanlar:
        if a["alan_adi"] == "tarih" and a.get("deger"):
            if date.fromisoformat(str(a["deger"])) < date.today() - timedelta(days=365):
                engeller.append("tarih: belge 1 yıldan eski, onaylanamaz")
    for k in kural_sonuclari or []:
        if not k["gecerli"]:
            engeller.append(f"İş kuralı ({k['kural']}): {k['mesaj']}")
    return engeller


def durum_hesapla(alanlar, kural_sonuclari):
    """
    Düzeltmeden sonra kaydın yeni durumu:
        sorun varsa                         -> 'bekliyor'
        sorun yok, kullanıcı bir şey düzelttiyse -> 'duzeltildi'
        sorun yok, hiçbir şey düzeltilmediyse    -> 'dogrulandi'
    ('onaylandi' sadece onay işlemiyle verilir.)
    """
    if onay_engelleri(alanlar, kural_sonuclari):
        return "bekliyor"
    return "duzeltildi" if any(a.get("duzeltildi_mi") for a in alanlar) else "dogrulandi"
