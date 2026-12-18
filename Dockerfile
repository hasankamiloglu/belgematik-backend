# Dockerfile - Belgematik'in canlı sunucuda çalışan TEK kutusu (Hafta 14, v1.1.0'da tamamlandı).
#
# İki aşama (multi-stage build):
#   1) "frontend" aşaması: belgematik-frontend deposunu GitHub'dan indirir ve derler (npm run build).
#      VITE_API_URL=/api -> ekranlar API'yi AYNI adreste arar (CORS gerekmez).
#   2) Asıl kutu: Python + Tesseract OCR (Türkçe) + backend kodu + 1. aşamanın derlediği ekranlar.
#      Flask, FRONTEND_KLASORU'ndaki dosyaları "/" adresinden sunar; API "/api" altındadır.
#
# Neden Docker? Belgematik bilgisayarda kurulu bir PROGRAM (Tesseract) ister. Render gibi
# servislerin hazır Python ortamında yoktur; Docker ile ikisini birlikte kurarız.
#
# Gizli bilgiler (SECRET_KEY, DATABASE_URL, API anahtarları) bu dosyaya YAZILMAZ;
# sunucunun "Environment" ayarlarından verilir. .env kutuya KOPYALANMAZ (.dockerignore).

# ---------------------------------------------------------------- 1) Frontend'i derle
FROM node:20-alpine AS frontend
ARG FRONTEND_REPO=https://github.com/hasankamiloglu/belgematik-frontend.git
ARG FRONTEND_REF=main
RUN apk add --no-cache git
RUN git clone --depth 1 --branch "$FRONTEND_REF" "$FRONTEND_REPO" /fe
WORKDIR /fe
RUN npm install --no-audit --no-fund
RUN VITE_API_URL=/api npm run build

# ---------------------------------------------------------------- 2) Backend + Tesseract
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
COPY --from=frontend /fe/dist /uygulama/frontend

ENV FLASK_ENV=production \
    FRONTEND_KLASORU=/uygulama/frontend \
    PYTHONUNBUFFERED=1

# Başlarken: 1) eksik migration'ları uygula (sistem şemaları dahil)  2) gunicorn ile sunucuyu aç.
# Ücretsiz sunucuda bellek 512 MB: 1 işçi süreç + 4 iş parçacığı (OCR bellek yer).
# OCR uzun sürebildiği için zaman aşımı 120 sn. PORT'u sunucu verir (Render: 10000).
CMD ["sh", "-c", "python manage.py migrate && exec gunicorn wsgi:app --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:${PORT:-5000}"]
