FROM python:3.12-slim
WORKDIR /app
RUN groupadd --system appgroup && useradd --system --gid appgroup appuser
COPY --chown=appuser:appgroup app ./app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000')" || exit 1
CMD ["python", "-m", "http.server", "8000"]
