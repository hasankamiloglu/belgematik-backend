# Dockerfile - Backend'i canlı sunucuda çalıştırmak için kutu (container) tarifi (Hafta 14).
#
# Neden Docker? Belgematik, Python kütüphanelerinin yanında bilgisayarda kurulu bir PROGRAM
# (Tesseract OCR + Türkçe dil paketi) ister. Render gibi servislerin hazır Python ortamında
# Tesseract yoktur; Docker ile ikisini birlikte kurarız. Her yerde AYNI ortam oluşur.
#
# Yerelde denemek (Docker kuruluysa):
#   docker build -t belgematik-backend .
#   docker run --env-file .env -p 5000:5000 -e PORT=5000 belgematik-backend
#
# Gizli bilgiler (SECRET_KEY, DATABASE_URL, API anahtarları) bu dosyaya YAZILMAZ;
# sunucunun "Environment" ayarlarından verilir. .env dosyası kutuya KOPYALANMAZ (.dockerignore).

FROM python:3.12-slim

# Tesseract OCR + Türkçe ve İngilizce dil paketleri
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-tur tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /uygulama

# Önce sadece requirements.txt: kod değişse bile kütüphane katmanı yeniden kurulmaz (hızlı build)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_ENV=production \
    PYTHONUNBUFFERED=1

# Başlarken: 1) eksik migration'ları uygula  2) gunicorn ile sunucuyu aç.
# gunicorn, sunucunun verdiği PORT değişkenini kendisi okur. OCR uzun sürebildiği için timeout 120 sn.
CMD ["sh", "-c", "python manage.py migrate && gunicorn wsgi:app --workers 2 --timeout 120 --bind 0.0.0.0:${PORT:-5000}"]
