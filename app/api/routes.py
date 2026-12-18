"""
routes.py - API uçları (endpoints).

Her fonksiyon bir adrese bağlıdır ve JSON döndürür.
Tüm adreslerin başında /api vardır (bkz. app/__init__.py -> url_prefix).

    GET /api/          -> API hakkında kısa bilgi
    GET /api/saglik    -> Sağlık kontrolü (sunucu ayakta mı?)
    GET /api/moduller  -> Modüllerin geliştirme durumu (frontend ana sayfası kullanır)

Kimlik doğrulama uçları ayrı dosyadadır: app/api/kimlik.py (Hafta 5)
Belge yükleme uçları ayrı dosyadadır:     app/api/belgeler.py (Hafta 6)
Şema ve belge işleme uçları:              app/api/cikarim.py  (Hafta 7)

"""

from flask import Blueprint, jsonify

# Blueprint("api", __name__) -> "api" adında bir URL grubu oluşturur.
api_bp = Blueprint("api", __name__)

# Uygulamanın sürüm numarası. Sağlık kontrolünde döndürülür.
SURUM = "0.12.0"  # Hafta 13: test ve hata ayıklama. Git etiketi: v0.12.0

# Ana modüller listesi: frontend bunu ana sayfada yol haritası olarak gösterir.
# durum -> "hazir" (tamamlandı) veya "planli" (ileriki haftalarda)
MODULLER = [
    {"ad": "Proje iskeleti ve mimari", "hafta": 3, "durum": "hazir"},
    {"ad": "Veritabanı ve veri erişim katmanı", "hafta": 4, "durum": "hazir"},
    {"ad": "Kullanıcı yönetimi ve kimlik doğrulama", "hafta": 5, "durum": "hazir"},
    {"ad": "Fotoğraf yükleme ve ön işleme", "hafta": 6, "durum": "hazir"},
    {"ad": "OCR, alan eşleme ve doğrulama", "hafta": 7, "durum": "hazir"},
    {"ad": "Ara sürüm v0.7.0 (vize) ve uçtan uca entegrasyon", "hafta": 8, "durum": "hazir"},
    {"ad": "Harici OCR API entegrasyonu (OCR.space)", "hafta": 9, "durum": "hazir"},
    {"ad": "Yapay zekâ ile yapılandırılmış veri çıkarımı (Gemini)", "hafta": 10, "durum": "hazir"},
    {"ad": "Düzeltme arayüzü ve onay akışı", "hafta": 11, "durum": "hazir"},
    {"ad": "Çıkarım kalitesi raporu ve CSV dışa aktarma", "hafta": 12, "durum": "hazir"},
    {"ad": "Test piramidi, sınır durumları, hata ayıklama", "hafta": 13, "durum": "hazir"},
]


@api_bp.route("/")
def bilgi():
    """API'nin kendini tanıttığı adres. Tarayıcıdan açınca neyin çalıştığı görülür."""
    return jsonify({
        "uygulama": "Belgematik API",
        "surum": SURUM,
        "adresler": ["/api/saglik", "/api/moduller", "/api/auth/kayit", "/api/auth/giris",
                     "/api/auth/ben", "/api/auth/cikis", "/api/yonetici/kullanicilar",
                     "/api/yonetici/api-cagrilari",
                     "/api/belgeler/<id>/cikarim/alanlar/<alan_id>", "/api/belgeler/<id>/cikarim/onayla",
                     "/api/belgeler/<id>/cikarim/onayi-kaldir", "/api/belgeler/<id>/cikarim/gecmis",
                     "/api/rapor/kalite", "/api/rapor/kalite.csv",
                     "/api/belgeler", "/api/semalar"],
    })


@api_bp.route("/saglik")
def saglik():
    """
    Sağlık kontrolü (health check).
    Canlı sunucu (Render vb.) ve frontend bu adrese istek atarak
    backend'in ayakta olup olmadığını kontrol eder.
    200 = her şey yolunda.
    """
    return jsonify({"durum": "calisiyor", "uygulama": "Belgematik", "surum": SURUM}), 200


@api_bp.route("/moduller")
def moduller():
    """
    Modül listesini döndürür.
    jsonify() -> Python listesini/sözlüğünü JSON formatına çevirir ve
                 "Content-Type: application/json" başlığıyla gönderir.
    """
    return jsonify(MODULLER)
