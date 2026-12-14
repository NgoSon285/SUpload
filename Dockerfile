# SUpload chạy như trang web trên máy chủ. Xem mục "Đưa lên máy chủ (VPS)" trong README.
# Bước 1: build giao diện React
FROM node:20-alpine AS web
WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# Bước 2: ứng dụng Python (gunicorn, 1 process)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    SUPLOAD_MODE=server SUPLOAD_HOME=/data SUPLOAD_TRUST_PROXY=1 PORT=8000
WORKDIR /app
COPY requirements-server.txt ./
RUN pip install -r requirements-server.txt
COPY supload/ ./supload/
COPY --from=web /src/web ./web
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN useradd --create-home --uid 10001 supload && mkdir -p /data && chown supload:supload /data
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=4).status == 200 else 1)"
# -w 1: chỉ một process (data.json + bộ lập lịch); nhiều luồng để phục vụ nhiều người cùng lúc.
# timeout dài: tải video lên tới 1 GB.
ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["gunicorn", "-w", "1", "--threads", "16", "-b", "0.0.0.0:8000", "--timeout", "900", \
     "--forwarded-allow-ips", "*", "--access-logfile", "-", "supload.wsgi:app"]
