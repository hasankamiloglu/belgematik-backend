"""
manage.py - Veritabanı yönetim komutları.

Kullanım (sanal ortam aktifken, backend klasöründe):
    python manage.py migrate   -> Tabloları ve indeksleri oluşturur (migration'ları uygular)
    python manage.py seed      -> Sentetik örnek veriyi yükler (önce tabloları boşaltır!)
    python manage.py demo      -> CRUD işlemlerini adım adım çalıştırıp ekrana yazar
    python manage.py sorgular  -> db/sorgular/ornek_sorgular.sql içindeki sorguları çalıştırır
    python manage.py yonetici EMAIL -> Bu e-postadaki hesabı YÖNETİCİ yapar (Hafta 5)
    python manage.py ocr-kontrol    -> Tesseract OCR kurulu mu, hangi diller var? (Hafta 7)
    python manage.py ocr-api-kontrol -> Harici OCR API (OCR.space) anahtarı çalışıyor mu? (Hafta 9)
    python manage.py ai-kontrol      -> Yapay zekâ (Gemini) örnek fişten alan çıkarabiliyor mu? (Hafta 10)
    python manage.py ornek-rapor     -> Rapor için SENTETİK fişler üretir, işler, düzeltir, onaylar (Hafta 12)
    python manage.py ortam-kontrol   -> Kurulum hazır mı? .env, veritabanı, şema, Tesseract, anahtarlar (Hafta 14)

Yönetici yetkisi web sitesinden VERİLEMEZ; sadece sunucuya erişimi olan kişi
bu komutla verebilir. Böylece kimse kendini yönetici yapamaz.
"""

import os
import sys
from pathlib import Path

from app.data import migrate as migrasyon
from app.data.db import baglanti

KOK = Path(__file__).resolve().parent


def _okunakli(satir):
    """
    Sorgu sonucundaki satırı ekrana okunaklı yazmak için sadeleştirir.
    Veritabanından gelen tarih (datetime) ve ondalık sayı (Decimal) değerleri
    Python'da  datetime.datetime(2026, 10, 16, ...)  gibi uzun görünür;
    str() ile  2026-10-16 08:34:25  gibi kısa metne çeviriyoruz.
    """
    sade = {}
    for anahtar, deger in dict(satir).items():
        if deger is None or isinstance(deger, (bool, int, str)):
            sade[anahtar] = deger
        elif hasattr(deger, "strftime"):  # tarih / saat
            sade[anahtar] = deger.strftime("%Y-%m-%d %H:%M:%S")
        else:  # Decimal gibi diğer tipler
            sade[anahtar] = str(deger)
    return sade


def komut_migrate():
    with baglanti() as conn:
        yeni = migrasyon.migrate(conn)
        if yeni:
            for ad in yeni:
                print(f"  ✔ uygulandı: {ad}")
        else:
            print("  Uygulanacak yeni migration yok, şema güncel.")
        print("Toplam uygulanmış migration:", len(migrasyon.uygulananlar(conn)))


def _yuklenen_dosyalari_temizle():
    """
    Hafta 8 hata düzeltmesi: seed tüm kullanıcıları ve belgeleri sildiği halde
    uploads/<kullanici_id>/ klasörlerindeki dosyalar diskte kalıyordu ("yetim" dosyalar).
    Artık seed ile birlikte bu klasörler de silinir. uploads/.gitkeep korunur.
    """
    import shutil

    klasor = KOK / "uploads"
    silinen = 0
    for alt in klasor.iterdir() if klasor.exists() else []:
        if alt.is_dir() and alt.name.isdigit():  # sadece kullanıcı klasörleri: uploads/12/
            shutil.rmtree(alt, ignore_errors=True)
            silinen += 1
    return silinen


def komut_seed():
    sql = (KOK / "db" / "seed" / "ornek_veri.sql").read_text(encoding="utf-8")
    with baglanti() as conn:
        with conn.transaction():  # ya hepsi yüklenir ya hiçbiri
            conn.execute(sql)
    temizlenen = _yuklenen_dosyalari_temizle()
    with baglanti() as conn:
        sayilar = conn.execute(
            """
            SELECT (SELECT count(*) FROM kullanicilar)      AS kullanicilar,
                   (SELECT count(*) FROM abonelikler)       AS abonelikler,
                   (SELECT count(*) FROM semalar)           AS semalar,
                   (SELECT count(*) FROM sema_alanlari)     AS sema_alanlari,
                   (SELECT count(*) FROM belgeler)          AS belgeler,
                   (SELECT count(*) FROM cikarim_kayitlari) AS cikarim_kayitlari,
                   (SELECT count(*) FROM cikarim_degerleri) AS cikarim_degerleri
            """
        ).fetchone()
    print("Örnek veri yüklendi:")
    for tablo, sayi in sayilar.items():
        print(f"  {tablo:<20} {sayi} satır")
    print(f"  (uploads/ altındaki {temizlenen} eski kullanıcı klasörü temizlendi)")


def komut_sorgular():
    metin = (KOK / "db" / "sorgular" / "ornek_sorgular.sql").read_text(encoding="utf-8")
    # Dosyayı ";" işaretlerinden bölüp her sorguyu ayrı çalıştırıyoruz
    sorgular = [s.strip() for s in metin.split(";") if "SELECT" in s.upper()]
    with baglanti() as conn:
        for sorgu in sorgular:
            satirlar = [l for l in sorgu.splitlines() if not l.strip().startswith("--")]
            # Başlık: "-- 1) ..." biçimindeki açıklama satırı
            baslik = next(l for l in sorgu.splitlines() if l.strip()[3:4].isdigit())
            print("\n" + baslik.strip("- ").strip())
            for satir in conn.execute("\n".join(satirlar)).fetchall():
                print("   ", _okunakli(satir))


def komut_demo():
    # Demo, gerçek CRUD fonksiyonlarını kullanır (app/data/repositories/)
    from app.data.repositories import belge_repo, cikarim_repo, kullanici_repo

    with baglanti() as conn:
        print("\n[CREATE] Yeni kullanıcı + ücretsiz abonelik (tek transaction):")
        k = kullanici_repo.abonelikli_ekle(conn, "Demo Kisi", "demo@ornek.test", "sahte-hash", "kobi")
        print("   ", _okunakli(k))

        print("\n[READ] E-posta ile kullanıcı getir:")
        print("   ", _okunakli(kullanici_repo.email_ile_getir(conn, "demo@ornek.test")))

        print("\n[UPDATE] Rolü 'muhasebeci' yap:")
        print("   ", _okunakli(kullanici_repo.guncelle(conn, k["id"], rol="muhasebeci")))

        print("\n[CREATE] Kullanıcıya belge ekle:")
        b = belge_repo.ekle(conn, k["id"], "demo_fis.jpg", "uploads/demo_fis.jpg", "jpg", 300)
        print("   ", _okunakli(b))

        print("\n[READ] Kullanıcının belgeleri (idx_belgeler_kullanici_tarih indeksi):")
        for satir in belge_repo.kullaniciya_gore_listele(conn, k["id"]):
            print("   ", _okunakli(satir))

        print("\n[CREATE] Çıkarım kaydı + değerleri (tek transaction):")
        c = cikarim_repo.kaydet(
            conn, b["id"], "fis", "tesseract", "DEMO MARKET TOPLAM 100,00", 0.85,
            {"firma_adi": "Demo Market (Örnek)", "toplam_tutar": "100.00", "kdv_tutari": "9.09"},
        )
        for satir in cikarim_repo.degerleri_getir(conn, c["id"]):
            print("   ", _okunakli(satir))

        print("\n[UPDATE] Kullanıcı bir değeri düzeltti:")
        print("   ", _okunakli(cikarim_repo.deger_duzelt(conn, c["id"], "kdv_tutari", "9.10")))

        print("\n[DELETE] Demo kullanıcıyı sil (belgesi ve çıkarımları CASCADE ile silinir):")
        print("    silindi mi?", kullanici_repo.sil(conn, k["id"]))
        print("    belge hâlâ var mı?", belge_repo.getir(conn, b["id"]) is not None)


def komut_yonetici(email):
    from app.services.auth.kimlik_servisi import yetki_ver

    sonuc = yetki_ver(email, "yonetici")
    if sonuc is None:
        print(f"  ✘ '{email}' adresiyle kayıtlı kullanıcı bulunamadı.")
    else:
        print(f"  ✔ {sonuc['email']} artık yönetici. (Eski oturumları kapatıldı, tekrar giriş yapmalı.)")


def komut_ocr_kontrol():
    """Tesseract'ın kurulu olup olmadığını ve dil paketlerini gösterir."""
    import pytesseract

    from app.services.ocr import tesseract

    yol = tesseract._programi_bul()
    if yol is None:
        print("  ✘ Tesseract bulunamadı. Kurulum: docs/kurulum-windows.md (4. bölüm)")
        return
    pytesseract.pytesseract.tesseract_cmd = yol
    diller = pytesseract.get_languages()
    print(f"  ✔ Tesseract hazır: {yol}")
    print(f"    Sürüm: {pytesseract.get_tesseract_version()}")
    print(f"    Diller: {', '.join(diller)}")
    if "tur" not in diller:
        print("  ⚠ Türkçe dil paketi (tur) yok; İngilizce ile okunacak. Kurulumda 'Turkish' seçin.")


def komut_ocr_api_kontrol():
    """
    Hafta 9: Harici OCR API'yi örnek bir fişle dener ve sonucu ekrana yazar.
    Anahtarın kendisi ekrana YAZILMAZ, sadece maskeli hali gösterilir.
    """
    import tempfile

    from PIL import Image, ImageDraw, ImageFont

    from app.services.ocr import harici_api, motor_secici

    bilgi = motor_secici.durum_bilgisi()
    print(f"  Seçili motor : {bilgi['secili_motor']}  (.env -> OCR_MOTORU)")
    print(f"  API anahtarı : {bilgi['anahtar'] or 'YOK'}")
    print(f"  Dakika sınırı: {bilgi['dakika_siniri']} çağrı")
    if not harici_api.anahtar_var_mi():
        print("  ✘ .env dosyasına OCR_API_ANAHTARI=... satırını ekleyin (docs/harici-api.md).")
        return

    # Örnek fiş görseli üret (gerçek kişisel veri yok)
    gorsel = Image.new("L", (600, 260), 255)
    cizim = ImageDraw.Draw(gorsel)
    try:
        yazi = ImageFont.truetype("arial.ttf", 30)
    except OSError:
        yazi = ImageFont.load_default(size=30)
    for i, satir in enumerate(["ORNEK MARKET A.S.", "TARIH: 26.11.2026", "TOPLAM: 120,00 TL"]):
        cizim.text((30, 30 + i * 70), satir, fill=0, font=yazi)
    with tempfile.TemporaryDirectory() as klasor:
        yol = f"{klasor}/ornek.png"
        gorsel.save(yol)
        try:
            sonuc = harici_api.metin_oku(yol)
        except harici_api.ApiHatasi as h:
            print(f"  ✘ API hatası [{h.tur}] (HTTP {h.http_kodu}, {h.deneme}. deneme): {h.mesaj}")
            return
    print(f"  ✔ API çalışıyor: {sonuc['sure_ms']} ms, {sonuc['deneme']}. denemede")
    print("  Okunan metin:")
    for satir in sonuc["metin"].splitlines():
        print("    |", satir)


def komut_ai_kontrol():
    """
    Hafta 10: Örnek bir fiş görselini yapay zekâya gönderir; istemi, ham JSON çıktısını
    ve doğrulama sonucunu ekrana yazar. Anahtar ekrana YAZILMAZ (maskeli).
    """
    import json
    import tempfile

    from PIL import Image, ImageDraw, ImageFont

    from app.data.repositories import sema_repo
    from app.services.ai import gemini, yapay_zeka_cikarici
    from app.services.ai.istem import istem_olustur

    print(f"  Model        : {gemini.model_adi()}  (.env -> AI_MODEL)")
    print(f"  API anahtarı : {gemini.maskeli_anahtar() or 'YOK'}")
    if not gemini.anahtar_var_mi():
        print("  ✘ .env dosyasına AI_API_ANAHTARI=... satırını ekleyin (docs/yapay-zeka.md).")
        return

    with baglanti() as conn:
        sema = conn.execute("SELECT id, ad FROM semalar WHERE ad = 'fis' AND sistem_semasi_mi").fetchone()
        if sema is None:
            print("  ✘ 'fis' şeması yok. Önce: python manage.py seed")
            return
        alanlar = sema_repo.alanlari_getir(conn, sema["id"])

    satirlar = ["ORNEK MARKET GIDA LTD. STI.", "V.D. BINGOL  VKN 1234567808",
                "TARIH: 12.10.2026  SAAT: 14:32", "FIS NO: 0042",
                "DETERJAN 3 KG   %20  *150,00", "SAMPUAN         %20  *97,50",
                "TOPKDV               *41,25", "TOPLAM              *247,50"]
    gorsel = Image.new("L", (760, 60 + 50 * len(satirlar)), 255)
    cizim = ImageDraw.Draw(gorsel)
    try:
        yazi = ImageFont.truetype("consola.ttf", 28)
    except OSError:
        yazi = ImageFont.load_default(size=28)
    for i, satir in enumerate(satirlar):
        cizim.text((30, 30 + i * 50), satir, fill=0, font=yazi)

    print("\n  --- İSTEM (prompt) ---")
    print("  " + istem_olustur(sema["ad"], alanlar).replace("\n", "\n  "))
    with tempfile.TemporaryDirectory() as klasor:
        yol = f"{klasor}/ornek_fis.png"
        gorsel.save(yol)
        try:
            sonuc = yapay_zeka_cikarici.cikar(yol, sema["ad"], alanlar, "\n".join(satirlar))
        except gemini.YapayZekaHatasi as h:
            print(f"  ✘ Yapay zekâ hatası [{h.tur}] (HTTP {h.http_kodu}): {h.mesaj}")
            if h.http_kodu == 404:
                try:
                    print("    Kullanılabilir modeller:", ", ".join(gemini.modelleri_listele()[:15]))
                except Exception as e:  # noqa: BLE001
                    print("    Model listesi alınamadı:", e)
            return

    print("  --- HAM JSON ÇIKTI ---")
    print("  " + json.dumps(sonuc["ham_cikti"], ensure_ascii=False, indent=2).replace("\n", "\n  "))
    print("  --- DOĞRULANMIŞ SONUÇ ---")
    for ad, b in sonuc["bulunanlar"].items():
        isaret = "⚠" if b["dusuk_guven"] else ("✔" if b["deger"] else "✘")
        print(f"  {isaret} {ad:<14} {str(b['deger']):<30} güven {b['guven']:.2f}  {b['not'] or ''}")


def _vkn_uret(rastgele):
    """Geçerli (kontrol hanesi tutan) uydurma bir VKN üretir. Algoritma: kimlik_no.py"""
    ilk9 = [rastgele.randint(0, 9) for _ in range(9)]
    toplam = 0
    for i, rakam in enumerate(ilk9):
        a = (rakam + 9 - i) % 10
        b = (a * 2 ** (9 - i)) % 9
        if a != 0 and b == 0:
            b = 9
        toplam += b
    return "".join(map(str, ilk9)) + str((10 - toplam % 10) % 10)


def komut_ornek_rapor(adet="14"):
    """
    Hafta 12: Rapor ekranını örnek veriyle göstermek için SENTETİK fişler üretir.

    Her fiş gerçek akıştan geçer: görsel çizilir -> yüklenir (1 kredi) -> Tesseract ile
    okunur -> kural tabanlı eşleme -> doğrulama. Sonra "kullanıcı" gibi davranılır:
    gerçek değerden farklı okunan alanlar DÜZELTİLİR (geçmişe yazılır) ve fişlerin
    çoğu onaylanır, birkaçı onay bekler. Son olarak tarihler son 3 haftaya dağıtılır.

    Bazı fişler bilerek zor düzende çizilir (tarih "12 EKIM 2026", firma adının üstünde
    "HOSGELDINIZ" satırı, "ODENECEK" etiketi) -> sistem bunları yanlış/eksik okur ve rapor
    gerçekçi bir düzeltme dağılımı gösterir. Kişisel veri YOK (KVKK): her şey uydurma.
    Kullanıcı: muhasebeci@ornek.test   Çalışma süresi: fiş başına ~1-2 sn.
    """
    import os
    import random
    import tempfile
    from datetime import date, timedelta

    from PIL import Image, ImageDraw, ImageFont

    os.environ["OCR_MOTORU"] = "tesseract"  # harici API kotasını harcamasın
    from app import create_app
    from app.services import belge_servisi, cikarim_servisi, duzeltme_servisi
    from app.services.belge_servisi import BelgeHatasi
    from app.services.cikarim_servisi import CikarimHatasi
    from app.services.validation.bicim import degeri_bicimle

    uygulama = create_app("development")
    klasor = uygulama.config["UPLOAD_FOLDER"]
    with baglanti() as conn:
        kullanici = conn.execute("SELECT id FROM kullanicilar WHERE email = 'muhasebeci@ornek.test'").fetchone()
        sema = conn.execute("SELECT id FROM semalar WHERE ad = 'fis' AND sistem_semasi_mi").fetchone()
    if not kullanici or not sema:
        print("  ✘ Önce: python manage.py seed")
        return
    kid, sema_id = kullanici["id"], sema["id"]

    rastgele = random.Random()
    firmalar = ["ORNEK MARKET GIDA LTD. STI.", "DENEME KIRTASIYE TIC. LTD.", "SAHTE AKARYAKIT A.S.",
                "OKUL KAFE GIDA SAN.", "BINGOL ORNEK ECZA DEPOSU", "MAVI TEKNIK SERVIS LTD."]
    urunler = ["DEFTER", "KALEM", "SU", "EKMEK", "DETERJAN", "BENZIN", "KAHVE", "PIL", "KABLO"]
    aylar = ["OCAK", "SUBAT", "MART", "NISAN", "MAYIS", "HAZIRAN", "TEMMUZ", "AGUSTOS",
             "EYLUL", "EKIM", "KASIM", "ARALIK"]
    try:
        yazi = ImageFont.truetype("consola.ttf", 28)
    except OSError:
        yazi = ImageFont.load_default(size=28)

    sayac = {"islenen": 0, "duzeltme": 0, "onay": 0}
    for i in range(int(adet)):
        zor = rastgele.random() < 0.35  # fişlerin ~1/3'ü zor düzende
        gun = date.today() - timedelta(days=rastgele.randint(0, 20))
        kalemler = [(rastgele.choice(urunler), rastgele.randint(10, 300)) for _ in range(rastgele.randint(1, 3))]
        toplam = sum(f for _, f in kalemler)
        kdv = round(toplam * 20 / 120, 2)
        gercek = {"firma_adi": rastgele.choice(firmalar), "vergi_no": _vkn_uret(rastgele),
                  "tarih": gun.isoformat(), "fis_no": f"{rastgele.randint(1, 9999):04d}",
                  "kdv_orani": "20", "kdv_tutari": f"{kdv:.2f}", "toplam_tutar": f"{toplam:.2f}"}
        tl = lambda x: f"{x:.2f}".replace(".", ",")  # noqa: E731
        satirlar = (["*** HOSGELDINIZ ***"] if zor and rastgele.random() < 0.5 else [])
        satirlar += [gercek["firma_adi"], f"V.D. BINGOL  VKN {gercek['vergi_no']}",
                     (f"TARIH: {gun.day} {aylar[gun.month - 1]} {gun.year}" if zor and rastgele.random() < 0.5
                      else f"TARIH: {gun.strftime('%d.%m.%Y')}  SAAT: 1{rastgele.randint(0, 9)}:{rastgele.randint(10, 59)}"),
                     f"FIS NO: {gercek['fis_no']}"]
        satirlar += [f"{ad:<10} %20  *{tl(f)}" for ad, f in kalemler]
        satirlar += [f"TOPKDV          *{tl(kdv)}",
                     (f"ODENECEK        *{tl(toplam)}" if zor else f"TOPLAM          *{tl(toplam)}")]

        gorsel = Image.new("L", (760, 60 + 50 * len(satirlar)), 255)
        cizim = ImageDraw.Draw(gorsel)
        for j, satir in enumerate(satirlar):
            cizim.text((30, 30 + j * 50), satir, fill=0, font=yazi)
        with tempfile.TemporaryDirectory() as gecici:
            yol = os.path.join(gecici, "fis.jpg")
            gorsel.save(yol, quality=92)
            veri = open(yol, "rb").read()

        try:
            belge = belge_servisi.yukle(kid, f"ornek_fis_{i + 1:02d}.jpg", veri, klasor)["belge"]
            sonuc = cikarim_servisi.belge_isle(kid, belge["id"], sema_id, klasor)
        except (BelgeHatasi, CikarimHatasi) as h:
            print(f"  ✘ fiş {i + 1}: {h.mesaj}")
            continue
        sayac["islenen"] += 1

        # "Kullanıcı" gibi düzelt: sistemin okuduğu değer gerçek değerden farklıysa
        for alan in sonuc["alanlar"]:
            beklenen, _ = degeri_bicimle(alan, gercek[alan["alan_adi"]])
            if alan["deger"] != beklenen:
                sonuc = duzeltme_servisi.duzelt(kid, belge["id"], alan["alan_id"], gercek[alan["alan_adi"]])
                sayac["duzeltme"] += 1
        if sonuc["onaylanabilir"] and rastgele.random() < 0.8:  # ~%80'i onaylanır
            sonuc = duzeltme_servisi.onayla(kid, belge["id"])
            sayac["onay"] += 1

        # Tarihi geçmişe dağıt (rapordaki günlük grafik için)
        with baglanti() as conn:
            conn.execute("""UPDATE cikarim_kayitlari
                            SET olusturma_tarihi = %s::date + time '10:00',
                                onay_tarihi = CASE WHEN onay_tarihi IS NULL THEN NULL
                                                   ELSE %s::date + time '11:00' END
                            WHERE belge_id = %s""", (gun, gun, belge["id"]))
            conn.execute("UPDATE belgeler SET yuklenme_tarihi = %s::date + time '09:30' WHERE id = %s",
                         (gun, belge["id"]))
        print(f"  ✔ fiş {i + 1:02d} {'(zor) ' if zor else '      '}"
              f"{gercek['firma_adi'][:26]:<26} {gun}  -> {sonuc['durum']}")

    print(f"\n  {sayac['islenen']} fiş işlendi, {sayac['duzeltme']} alan düzeltildi, {sayac['onay']} fiş onaylandı.")
    print("  Raporu görmek için: muhasebeci@ornek.test ile girip 'Rapor' sayfasını açın.")


def komut_ortam_kontrol():
    """
    Hafta 14: Temiz bir kurulumdan sonra (veya canlı sunucuda) her şeyin hazır olup
    olmadığını tek komutla listeler. Şifre/anahtar değerleri ekrana YAZILMAZ.
    Hata varsa çıkış kodu 1 olur (otomatik kontrollerde kullanılabilir).
    """
    from app import create_app
    from app.services.sistem_servisi import ortam_raporu

    if not (KOK / ".env").exists():
        print("  ⚠ .env dosyası yok. Oluşturmak için:  copy .env.example .env")
    try:
        uygulama = create_app()
    except RuntimeError as hata:
        print(f"  ✘ Uygulama başlatılamadı:\n{hata}")
        sys.exit(1)
    print(f"Ortam: {os.getenv('FLASK_ENV', 'development')}\n")
    isaret = {"tamam": "✔", "uyari": "⚠", "hata": "✘"}
    sonuclar = ortam_raporu(uygulama.config)
    for k in sonuclar:
        print(f"  {isaret[k['durum']]} {k['ad']}: {k['mesaj']}")
    hata_sayisi = sum(k["durum"] == "hata" for k in sonuclar)
    print(f"\nSonuç: {'HAZIR ✔' if hata_sayisi == 0 else f'{hata_sayisi} sorun var ✘'}")
    if hata_sayisi:
        sys.exit(1)


KOMUTLAR = {
    "migrate": komut_migrate,
    "seed": komut_seed,
    "demo": komut_demo,
    "sorgular": komut_sorgular,
    "yonetici": komut_yonetici,  # e-posta parametresi alır
    "ocr-kontrol": komut_ocr_kontrol,
    "ocr-api-kontrol": komut_ocr_api_kontrol,
    "ai-kontrol": komut_ai_kontrol,
    "ornek-rapor": komut_ornek_rapor,  # isteğe bağlı fiş sayısı: python manage.py ornek-rapor 20
    "ortam-kontrol": komut_ortam_kontrol,
}

if __name__ == "__main__":
    # sys.argv -> komut satırında yazılanlar. "python manage.py seed" -> ["manage.py", "seed"]
    # "python manage.py yonetici ali@ornek.test" -> ["manage.py", "yonetici", "ali@ornek.test"]
    if len(sys.argv) < 2 or sys.argv[1] not in KOMUTLAR:
        print(__doc__)
        sys.exit(1)
    komut, parametreler = sys.argv[1], sys.argv[2:]
    if komut == "yonetici" and len(parametreler) != 1:
        print("Kullanım: python manage.py yonetici EMAIL")
        sys.exit(1)
    KOMUTLAR[komut](*parametreler)
