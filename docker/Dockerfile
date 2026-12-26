# ==========================================
# Stage 1: Build Nuxt 3 Frontend
# ==========================================
FROM node:20-bookworm-slim AS frontend-builder
WORKDIR /build

COPY frontend/package*.json ./
RUN npm install --legacy-peer-deps

COPY frontend/ ./
RUN npm run build

# ==========================================
# Stage 2: Production All-in-One Image
# ==========================================
FROM python:3.11-slim-bookworm

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies: Nginx, Supervisor, Node.js, LibreOffice (for 100% PDF export), Thai word-breaking, and Thai fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    nginx \
    supervisor \
    libreoffice-writer \
    fonts-thai-tlwg \
    fontconfig \
    libthai0 \
    libthai-data \
    && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
    && apt-get install -y nodejs \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1. Install Python dependencies
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# 2. Copy Backend code and templates
COPY backend /app/backend

# 3. Setup fontconfig alias and register TH Sarabun fonts in the system
COPY docker/local.conf /etc/fonts/local.conf
RUN mkdir -p /usr/share/fonts/truetype/sarabun \
    && cp /app/backend/app/templates/fonts/*.ttf /usr/share/fonts/truetype/sarabun/ \
    && fc-cache -f -v

# 4. Copy built Frontend from Stage 1
COPY --from=frontend-builder /build/.output /app/frontend/.output
COPY --from=frontend-builder /build/package*.json /app/frontend/

# 5. Setup Nginx & Supervisor
COPY docker/nginx.conf /etc/nginx/sites-available/default
RUN rm -f /etc/nginx/sites-enabled/default \
    && ln -s /etc/nginx/sites-available/default /etc/nginx/sites-enabled/default
COPY docker/supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Create necessary directories
RUN mkdir -p /var/log/supervisor /run

EXPOSE 80

CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
