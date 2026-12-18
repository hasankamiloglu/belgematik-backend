"""
wsgi.py - CANLI sunucu için giriş noktası (Hafta 14: dağıtım hazırlığı).

Geliştirmede:  python run.py           (Flask'ın kendi sunucusu: tek kullanıcı, hata sayfası açık)
Canlıda:       gunicorn wsgi:app        (gerçek sunucu: aynı anda birden çok istek, güvenli)

Flask'ın kendi sunucusu canlı için uygun DEĞİLDİR; kendisi de bunu uyarır.
gunicorn sadece Linux/macOS'ta çalışır (Render, Railway vb. Linux'tur).
Windows'ta canlı benzeri deneme için: pip install waitress  ->  waitress-serve --port=5000 wsgi:app

FLASK_ENV=production ise app/__init__.py ayarları kontrol eder; SECRET_KEY zayıfsa veya
DATABASE_URL yoksa uygulama hiç başlamaz (bkz. config.py -> canli_ayar_sorunlari).
"""

from app import create_app

app = create_app()
