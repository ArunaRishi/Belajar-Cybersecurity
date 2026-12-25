# [FIXED - MODUL 3] Dockerfile diperkeras: user non-root (DS-0002) & HEALTHCHECK (DS-0026)
FROM python:3.12-slim

WORKDIR /app

# Buat grup dan user non-root agar container tidak berjalan sebagai root
RUN groupadd --system appgroup && useradd --system --gid appgroup --create-home appuser

COPY --chown=appuser:appgroup backend ./backend

# Beralih ke user non-root sebelum menjalankan aplikasi
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=2)" || exit 1

CMD ["python", "backend/server.py"]
