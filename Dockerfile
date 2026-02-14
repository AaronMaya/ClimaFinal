FROM python:3.9-slim

WORKDIR /app

# Instalamos dependencias del sistema y FUENTES para Wand
RUN apt-get update && apt-get install -y \
    curl \
    libmagickwand-dev \
    fonts-dejavu-core \
    --no-install-recommends && \
    rm -rf /var/lib/apt/lists/*

# Configuración de seguridad para ImageMagick
RUN sed -i 's/domain="coder" rights="none" pattern="PDF"/domain="coder" rights="read|write" pattern="PDF"/' /etc/ImageMagick-6/policy.xml || true

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]