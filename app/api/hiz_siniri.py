"""
hiz_siniri.py - İstek hızı sınırı (rate limiting) (v1.1.0 güvenlik denetimi).

SORUN: Bir saldırgan saniyede yüzlerce istek atarsa:
    - binlerce sahte hesap açabilir (kayıt),
    - farklı e-postalarla parola deneyebilir (her hesabın 5 deneme kilidi bunu durdurmaz),
    - OCR'ı (en pahalı iş) durmadan çalıştırıp sunucuyu kilitleyebilir.

ÇÖZÜM: "Kayan pencere" sayacı. Her anahtar (IP adresi veya kullanıcı) için son N saniyedeki
istek zamanları tutulur; sınır aşılırsa 429 Too Many Requests + Retry-After döner.

Kullanım:
    @kimlik_bp.route("/kayit", methods=["POST"])
    @hiz_siniri("kayit", 5, 3600)            -> aynı IP'den saatte en fazla 5 kayıt

    @cikarim_bp.route(".../isle", methods=["POST"])
    @giris_gerekli
    @hiz_siniri("isle", 15, 60, kullaniciya_gore=True)   -> kullanıcı başına dakikada 15 işleme

SINIR: Sayaçlar sunucu sürecinin belleğindedir. Canlıda tek süreç çalıştığı için (gunicorn
1 işçi) doğrudur. Birden çok sunucuya geçilirse sayaçlar Redis'e taşınmalıdır.
Testlerde kapalıdır (TestingConfig.HIZ_SINIRI = False); kendi testleri açıp dener.
"""

import threading
import time
from collections import defaultdict, deque
from functools import wraps

from flask import current_app, g, jsonify, request

_kayitlar = defaultdict(deque)  # (ad, anahtar) -> istek zamanları
_kilit = threading.Lock()        # gunicorn 4 iş parçacığı: aynı anda yazmasınlar


def sifirla():
    """Bütün sayaçları siler (testler için)."""
    with _kilit:
        _kayitlar.clear()


def _izin_var_mi(anahtar, sinir, pencere):
    """Döndürür: (izin_var_mi, kac_saniye_sonra_tekrar_denenebilir)"""
    simdi = time.monotonic()
    with _kilit:
        zamanlar = _kayitlar[anahtar]
        while zamanlar and zamanlar[0] <= simdi - pencere:
            zamanlar.popleft()  # pencerenin dışına çıkan eski istekleri at
        if len(zamanlar) >= sinir:
            return False, int(zamanlar[0] + pencere - simdi) + 1
        zamanlar.append(simdi)
        # Bellek şişmesin: çok fazla farklı anahtar birikirse boş olanları temizle
        if len(_kayitlar) > 50_000:
            for k in [k for k, v in _kayitlar.items() if not v]:
                del _kayitlar[k]
        return True, 0


def hiz_siniri(ad, sinir, pencere_saniye, kullaniciya_gore=False):
    """
    ad               -> sayaç adı ("kayit", "giris", "isle" ...)
    sinir            -> pencerede izin verilen en çok istek
    pencere_saniye   -> pencere uzunluğu (sn)
    kullaniciya_gore -> True: giriş yapmış kullanıcıya göre say (@giris_gerekli'den SONRA yazılır)
                        False: IP adresine göre say
    """
    def dekorator(fonksiyon):
        @wraps(fonksiyon)
        def sarmalayici(*args, **kwargs):
            if not current_app.config.get("HIZ_SINIRI", True):
                return fonksiyon(*args, **kwargs)
            if kullaniciya_gore and getattr(g, "kullanici", None):
                kim = f"k{g.kullanici['id']}"
            else:
                kim = request.remote_addr or "?"
            izin, bekle = _izin_var_mi((ad, kim), sinir, pencere_saniye)
            if not izin:
                cevap = jsonify({"hata": f"Çok fazla istek. {bekle} saniye sonra tekrar deneyin."})
                cevap.headers["Retry-After"] = str(bekle)
                return cevap, 429
            return fonksiyon(*args, **kwargs)
        return sarmalayici
    return dekorator
