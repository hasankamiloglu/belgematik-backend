"""
config.py - Uygulama ayarları (yapılandırma).

Gizli bilgiler (şifre, API anahtarı) KODUN İÇİNE YAZILMAZ.
.env dosyasından okunur. .env dosyası .gitignore sayesinde GitHub'a gitmez.
"""

import os

from dotenv import load_dotenv

# load_dotenv() -> proje klasöründeki .env dosyasını okuyup içindeki
# değerleri ortam değişkeni (environment variable) olarak yükler.
load_dotenv()

# Projenin ana klasörünün tam yolu (dosya yollarını buna göre kuruyoruz).
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


# Geliştirme için yedek anahtar. Canlıda kullanılırsa uygulama başlamaz (app/__init__.py).
VARSAYILAN_GIZLI_ANAHTAR = "gelistirme-icin-gecici-anahtar-canlida-degistirin"
# .env.example'daki yer tutucu metin. Hafta 14'teki temiz kurulum denemesinde fark edildi:
# .env.example kopyalanıp SECRET_KEY değiştirilmeden bırakılırsa bu metin "anahtar" olarak
# kullanılıyordu (36 karakter olduğu için uzunluk kontrolünden de geçiyordu).
ORNEK_GIZLI_ANAHTAR = "buraya-uzun-rastgele-bir-metin-yazin"


class Config:
    """Tüm ortamlarda ortak olan temel ayarlar."""

    # SECRET_KEY -> Gizli anahtar. Hafta 5'ten itibaren JWT token'ları bununla İMZALANIR.
    # Bu anahtarı bilen biri istediği token'ı üretebilir; bu yüzden .env'de tutulur.
    # .env içinde yoksa sadece geliştirme için yedek değer kullanılır.
    SECRET_KEY = os.getenv("SECRET_KEY", VARSAYILAN_GIZLI_ANAHTAR)

    # ---- Kimlik doğrulama ayarları (Hafta 5) ----
    # Token (oturum) kaç dakika geçerli. Süre dolunca kullanıcı tekrar giriş yapar.
    TOKEN_SURESI_DAKIKA = int(os.getenv("TOKEN_SURESI_DAKIKA", "60"))
    # Kaç hatalı parola denemesinden sonra hesap kilitlensin.
    GIRIS_DENEME_SINIRI = 5
    # Kilit kaç dakika sürsün.
    HESAP_KILIT_DAKIKA = 15

    # DATABASE_URL -> PostgreSQL bağlantı adresi (4. haftada kullanılacak).
    # Biçim: postgresql://kullanici:sifre@sunucu:port/veritabani_adi
    DATABASE_URL = os.getenv("DATABASE_URL", "")

    # Yüklenen belge fotoğraflarının kaydedileceği klasör.
    # Hafta 14: canlı sunucuda kalıcı disk farklı bir yerde olabilir (ör. Render: /var/data),
    # bu yüzden .env içindeki YUKLEME_KLASORU ile değiştirilebilir.
    UPLOAD_FOLDER = os.getenv("YUKLEME_KLASORU") or os.path.join(BASE_DIR, "uploads")

    # MAX_CONTENT_LENGTH -> tek seferde yüklenebilecek en büyük dosya boyutu.
    # 10 * 1024 * 1024 = 10 MB. Daha büyük dosyada Flask otomatik 413 hatası verir.
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024

    # Kabul edilen dosya uzantıları (fotoğraf ve PDF).
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf"}

    # CORS_ORIGINS -> Backend'e istek atmasına izin verilen frontend adresleri.
    # React geliştirme sunucusu varsayılan olarak 5173 portunda çalışır.
    # .env içinde virgülle ayırarak değiştirilebilir (canlıda frontend'in adresi yazılır).
    # Canlıya alma (v1.1.0): frontend'in DERLENMİŞ dosyalarının klasörü (npm run build -> dist/).
    # Doluysa backend ekranları da kendisi sunar: site ve API AYNI adreste olur
    # (https://belgematik.onrender.com ve .../api). Böylece CORS ve "backend adresi ne?" sorunu
    # ortadan kalkar. Geliştirmede boştur; frontend ayrıca npm run dev ile çalışır.
    FRONTEND_KLASORU = os.getenv("FRONTEND_KLASORU", "")

    # Güvenlik denetimi (v1.1.0): istek hızı sınırı açık mı? (app/api/hiz_siniri.py)
    HIZ_SINIRI = True

    # Hafta 14: sondaki "/" silinir ("https://site.app/" yazılsa da eşleşsin), boşlar atlanır.
    CORS_ORIGINS = [
        adres.strip().rstrip("/")
        for adres in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if adres.strip()
    ]

    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    """Kendi bilgisayarımızda geliştirme yaparken kullanılan ayarlar."""

    DEBUG = True


class TestingConfig(Config):
    """Otomatik testler çalışırken kullanılan ayarlar."""

    TESTING = True
    # Testler aynı IP'den saniyede onlarca kayıt/giriş yapar; sınır kendi testlerinde açılır.
    HIZ_SINIRI = False


class ProductionConfig(Config):
    """Canlı (production) sunucuda kullanılan ayarlar."""

    DEBUG = False


def canli_ayar_sorunlari(ayar):
    """
    Hafta 14 - DAĞITIM HAZIRLIĞI: canlı (production) ortamda uygulama başlamadan önce
    ayarları kontrol eder. Yanlış ayarla açılan bir sunucu sessizce güvensiz çalışmasın,
    hemen ve anlaşılır bir hatayla dursun.

    Parametre: ayar -> sözlük gibi okunabilen ayarlar (app.config)
    Döndürür: (hatalar, uyarilar)
        hatalar  -> varsa uygulama BAŞLAMAZ
        uyarilar -> uygulama başlar ama günlüğe (log) yazılır
    """
    hatalar, uyarilar = [], []
    anahtar = ayar.get("SECRET_KEY") or ""
    if anahtar in (VARSAYILAN_GIZLI_ANAHTAR, ORNEK_GIZLI_ANAHTAR):
        hatalar.append("SECRET_KEY varsayılan/örnek değerde. .env içine güçlü bir anahtar yazın.")
    elif len(anahtar) < 32:
        hatalar.append("SECRET_KEY en az 32 karakter olmalı "
                       '(üretmek için: python -c "import secrets; print(secrets.token_hex(32))").')
    if not ayar.get("DATABASE_URL"):
        hatalar.append("DATABASE_URL tanımlı değil.")
    if ayar.get("DEBUG"):
        hatalar.append("Canlı ortamda DEBUG açık olamaz (hata sayfası kodu ve ayarları gösterir).")

    kokenler = ayar.get("CORS_ORIGINS") or []
    if ayar.get("FRONTEND_KLASORU"):
        kokenler = []  # frontend aynı adresten sunuluyor: CORS gerekmez, uyarı da gereksiz
    elif not kokenler or all("localhost" in k or "127.0.0.1" in k for k in kokenler):
        uyarilar.append("CORS_ORIGINS sadece yerel adresler içeriyor; canlı frontend adresini ekleyin.")
    if any(k.startswith("http://") and "localhost" not in k and "127.0.0.1" not in k for k in kokenler):
        uyarilar.append("CORS_ORIGINS içinde https olmayan bir adres var.")
    return hatalar, uyarilar


# Ortam adı -> ayar sınıfı eşlemesi.
# .env içindeki FLASK_ENV değeri hangi ayarın kullanılacağını belirler.
config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
