"""
sistem_servisi.py - Ortam ve hazırlık kontrolleri (Hafta 14: dağıtım hazırlığı).

İki yerde kullanılır:
    python manage.py ortam-kontrol  -> kurulumdan sonra "her şey hazır mı?" listesi
    GET /api/hazir                  -> canlı sunucu "isteklere hazır mı?" (veritabanı + şema)

Her kontrol bir sözlük döndürür:
    {"ad": "Veritabanı", "durum": "tamam" | "uyari" | "hata", "mesaj": "..."}
    hata  -> uygulama bu haliyle ÇALIŞMAZ
    uyari -> çalışır ama bir özellik eksik (ör. yapay zekâ anahtarı yok)

GÜVENLİK: Mesajlarda şifre / anahtar değerinin KENDİSİ asla yazılmaz,
sadece "tanımlı mı, uzunluğu yeterli mi" bilgisi verilir.
"""

import os
import sys

from app.data import migrate as migrasyon
from app.data.db import baglanti


def _sonuc(ad, durum, mesaj):
    return {"ad": ad, "durum": durum, "mesaj": mesaj}


def veritabani_kontrolu():
    """Veritabanına bağlanılabiliyor mu ve bütün migration'lar uygulanmış mı?"""
    try:
        with baglanti() as conn:
            conn.execute("SELECT 1")
            bekleyen = migrasyon.bekleyenler(conn)
    except Exception as hata:  # noqa: BLE001 - her türlü bağlantı hatası raporlanır
        # Hata metninde bağlantı adresi (şifreli) olabilir; sadece hata türünü yazıyoruz.
        return [_sonuc("Veritabanı", "hata",
                       f"Bağlanılamadı ({type(hata).__name__}). DATABASE_URL ve PostgreSQL'i kontrol edin.")]
    sonuclar = [_sonuc("Veritabanı", "tamam", "Bağlantı başarılı.")]
    if bekleyen:
        sonuclar.append(_sonuc("Şema (migration)", "hata",
                               f"{len(bekleyen)} migration uygulanmamış: {', '.join(bekleyen)} "
                               "-> python manage.py migrate"))
    else:
        sonuclar.append(_sonuc("Şema (migration)", "tamam", "Bütün migration'lar uygulanmış."))
    return sonuclar


def ortam_raporu(ayar):
    """
    Kurulumdaki bütün önemli noktaları sırayla kontrol eder.
    Parametre: ayar -> app.config
    """
    from app.services.ocr import tesseract
    from config import ORNEK_GIZLI_ANAHTAR, VARSAYILAN_GIZLI_ANAHTAR

    s = []
    surum = sys.version_info
    s.append(_sonuc("Python", "tamam" if surum >= (3, 12) else "hata",
                    f"{surum.major}.{surum.minor} (en az 3.12 gerekir)"))

    anahtar = ayar.get("SECRET_KEY") or ""
    if anahtar == ORNEK_GIZLI_ANAHTAR:
        s.append(_sonuc("SECRET_KEY", "hata", ".env.example'daki örnek metin değiştirilmemiş. "
                        'Üretmek için: python -c "import secrets; print(secrets.token_hex(32))"'))
    elif anahtar == VARSAYILAN_GIZLI_ANAHTAR:
        s.append(_sonuc("SECRET_KEY", "uyari", "Varsayılan geliştirme anahtarı (canlıda BAŞLAMAZ)."))
    elif len(anahtar) < 32:
        s.append(_sonuc("SECRET_KEY", "uyari", f"{len(anahtar)} karakter; en az 32 önerilir."))
    else:
        s.append(_sonuc("SECRET_KEY", "tamam", f"Tanımlı ({len(anahtar)} karakter)."))

    s.extend(veritabani_kontrolu())

    yol = tesseract._programi_bul()
    s.append(_sonuc("Tesseract OCR", "tamam" if yol else "hata",
                    yol or "Bulunamadı. Kurulum: docs/kurulum-windows.md"))

    for ad, degisken, ozellik in [("OCR.space anahtarı", "OCR_API_ANAHTARI", "harici OCR"),
                                  ("Gemini anahtarı", "AI_API_ANAHTARI", "yapay zekâ ile çıkarım")]:
        if os.getenv(degisken, "").strip():
            s.append(_sonuc(ad, "tamam", "Tanımlı."))
        else:
            s.append(_sonuc(ad, "uyari", f"Tanımlı değil; {ozellik} kullanılamaz (isteğe bağlı)."))

    klasor = ayar.get("UPLOAD_FOLDER")
    try:
        os.makedirs(klasor, exist_ok=True)
        deneme = os.path.join(klasor, ".yazma-denemesi")
        with open(deneme, "w", encoding="utf-8") as f:
            f.write("ok")
        os.remove(deneme)
        s.append(_sonuc("Yükleme klasörü", "tamam", f"Yazılabilir: {klasor}"))
    except OSError as hata:
        s.append(_sonuc("Yükleme klasörü", "hata", f"Yazılamıyor: {klasor} ({hata.strerror})"))

    s.append(_sonuc("CORS (izinli frontend adresleri)", "tamam",
                    ", ".join(ayar.get("CORS_ORIGINS") or []) or "(boş)"))
    return s
