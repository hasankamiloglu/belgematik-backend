"""
cikarim.py - Şema ve belge işleme API uçları (Hafta 7).

    GET    /api/semalar                 -> kullanabileceğim şemalar (sistem + kendi) ve alanları
    POST   /api/semalar                 -> kendi şemamı tanımla
    DELETE /api/semalar/<id>            -> kendi şemamı sil
    POST   /api/belgeler/<id>/isle      -> OCR + alan eşleme + doğrulama, gövde: {"sema_id": 1}
                                           Hafta 10: + "yontem": "kural" | "yapay_zeka"
    GET    /api/belgeler/<id>/cikarim   -> son işleme sonucu

    Hafta 11 - Düzeltme arayüzü:
    PATCH  /api/belgeler/<id>/cikarim/alanlar/<alan_id>  -> alanı düzelt, gövde: {"deger": "247,50"}
                                                           (değer aynıysa "kontrol edildi" işaretlenir)
    POST   /api/belgeler/<id>/cikarim/onayla             -> sonucu onayla (kilitlenir)
    POST   /api/belgeler/<id>/cikarim/onayi-kaldir       -> onayı geri al
    GET    /api/belgeler/<id>/cikarim/gecmis             -> düzeltme geçmişi

Hepsi giriş gerektirir. Kullanıcı id'si token'dan alınır (sahiplik).
"""

from flask import Blueprint, current_app, g, jsonify, request

from app.api.yetki import giris_gerekli
from app.api.hiz_siniri import hiz_siniri
from app.services import cikarim_servisi, duzeltme_servisi
from app.services.belge_servisi import BelgeHatasi
from app.services.cikarim_servisi import CikarimHatasi

cikarim_bp = Blueprint("cikarim", __name__)


@cikarim_bp.errorhandler(CikarimHatasi)
def cikarim_hatasi(h):
    govde = {"hata": h.mesaj}
    if h.ayrintilar:
        govde["ayrintilar"] = h.ayrintilar
    return jsonify(govde), h.durum_kodu


@cikarim_bp.errorhandler(BelgeHatasi)
def belge_hatasi(h):
    """Belge bulunamadı (başkasının belgesi) gibi Hafta 6 hataları."""
    return jsonify({"hata": h.mesaj}), h.durum_kodu


# ------------------------------------------------------------------ şemalar
@cikarim_bp.route("/semalar", methods=["GET"])
@giris_gerekli
def semalar():
    return jsonify({"semalar": cikarim_servisi.semalari_listele(g.kullanici["id"])})


@cikarim_bp.route("/semalar", methods=["POST"])
@giris_gerekli
def sema_olustur():
    veri = request.get_json(silent=True) or {}
    sema = cikarim_servisi.sema_olustur(g.kullanici["id"], veri)
    return jsonify({"sema": sema}), 201


@cikarim_bp.route("/semalar/<int:sema_id>", methods=["DELETE"])
@giris_gerekli
def sema_sil(sema_id):
    cikarim_servisi.sema_sil(g.kullanici["id"], sema_id)
    return jsonify({"mesaj": "Şema silindi."})


# ------------------------------------------------------------- belge işle
@cikarim_bp.route("/belgeler/<int:belge_id>/isle", methods=["POST"])
@giris_gerekli
@hiz_siniri("isle", 15, 60, kullaniciya_gore=True)  # OCR en pahalı iş: kullanıcı başına dk'da 15
def isle(belge_id):
    """
    Belgeyi seçilen şemayla işler.
    Gövde: {"sema_id": 1, "yontem": "kural" | "yapay_zeka"}   (yontem Hafta 10, varsayılan "kural")
    """
    veri = request.get_json(silent=True) or {}
    sema_id = veri.get("sema_id")
    if not isinstance(sema_id, int):
        return jsonify({"hata": "sema_id (sayı) gönderilmeli."}), 400
    sonuc = cikarim_servisi.belge_isle(
        g.kullanici["id"], belge_id, sema_id, current_app.config["UPLOAD_FOLDER"],
        yontem=veri.get("yontem") or "kural",
    )
    return jsonify(sonuc), 201


@cikarim_bp.route("/belgeler/<int:belge_id>/cikarim", methods=["GET"])
@giris_gerekli
def cikarim_sonucu(belge_id):
    return jsonify(cikarim_servisi.sonuc(g.kullanici["id"], belge_id))


# ------------------------------------------------------- düzeltme (Hafta 11)
@cikarim_bp.route("/belgeler/<int:belge_id>/cikarim/alanlar/<int:alan_id>", methods=["PATCH"])
@giris_gerekli
@hiz_siniri("duzelt", 120, 60, kullaniciya_gore=True)
def alan_duzelt(belge_id, alan_id):
    veri = request.get_json(silent=True) or {}
    if "deger" not in veri:
        return jsonify({"hata": "deger gerekli."}), 400
    return jsonify(duzeltme_servisi.duzelt(g.kullanici["id"], belge_id, alan_id, veri["deger"]))


@cikarim_bp.route("/belgeler/<int:belge_id>/cikarim/onayla", methods=["POST"])
@giris_gerekli
def onayla(belge_id):
    return jsonify(duzeltme_servisi.onayla(g.kullanici["id"], belge_id))


@cikarim_bp.route("/belgeler/<int:belge_id>/cikarim/onayi-kaldir", methods=["POST"])
@giris_gerekli
def onayi_kaldir(belge_id):
    return jsonify(duzeltme_servisi.onayi_kaldir(g.kullanici["id"], belge_id))


@cikarim_bp.route("/belgeler/<int:belge_id>/cikarim/gecmis", methods=["GET"])
@giris_gerekli
def gecmis(belge_id):
    return jsonify({"gecmis": duzeltme_servisi.gecmis(g.kullanici["id"], belge_id)})
