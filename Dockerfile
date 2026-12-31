# SPDX-License-Identifier: CC-BY-NC-SA-4.0
FROM python:3.11-slim-bookworm
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir brother-ql-inventree==1.3 Pillow==11.3.0 fastapi==0.116.1 uvicorn==0.35.0
COPY --chown=10001:10001 app.py label.py usb_sink.py index.html datelabel.svg manifest.webmanifest icon-180.png icon-192.png icon-512.png NOTICES.md ./
COPY LICENSE ./LICENSE
RUN mkdir data && chown 10001:10001 data
USER 10001
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/api/v1/settings', timeout=3).close()"]
