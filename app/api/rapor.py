"""
rapor.py - Çıkarım Kalitesi Raporu uçları (SUNUM katmanı, Hafta 12).

    GET /api/rapor/kalite      -> rapor (JSON)
    GET /api/rapor/kalite.csv  -> aynı rapor, Excel'de açılabilen CSV (dışa aktarma)

Sorgu parametreleri (hepsi isteğe bağlı):
    baslangic=2026-11-01  bitis=2026-11-30   (varsayılan: son 30 gün)
    sema_id=1                                 (varsayılan: bütün şemalar)
    kapsam=kendi | tum                        (tum -> sadece yönetici; diğerine 403)
"""

from datetime import date

from flask import Blueprint, Response, g, jsonify, request

from app.api.yetki import giris_gerekli
from app.api.hiz_siniri import hiz_siniri
from app.services import rapor_servisi
from app.services.rapor_servisi import RaporHatasi

rapor_bp = Blueprint("rapor", __name__)


@rapor_bp.errorhandler(RaporHatasi)
def rapor_hatasi(h):
    return jsonify({"hata": h.mesaj}), h.durum_kodu


def _istek():
    a = request.args
    return {"baslangic": a.get("baslangic"), "bitis": a.get("bitis"),
            "sema_id": a.get("sema_id"), "kapsam": a.get("kapsam", "kendi")}


@rapor_bp.route("/kalite", methods=["GET"])
@giris_gerekli
@hiz_siniri("rapor", 30, 60, kullaniciya_gore=True)
def kalite():
    return jsonify(rapor_servisi.kalite_raporu(g.kullanici, **_istek()))


@rapor_bp.route("/kalite.csv", methods=["GET"])
@giris_gerekli
@hiz_siniri("rapor", 30, 60, kullaniciya_gore=True)
def kalite_csv():
    rapor = rapor_servisi.kalite_raporu(g.kullanici, **_istek())
    ad = f"belgematik-kalite-raporu-{date.today().isoformat()}.csv"
    return Response(rapor_servisi.csv_olustur(rapor), mimetype="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="{ad}"'})
