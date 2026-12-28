FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    HOME=/home/namecard \
    PORT=8080 \
    NAMECARD_MAX_CONCURRENCY=2

WORKDIR /app

COPY server.py /app/server.py
COPY static /app/static
COPY tools /app/tools
COPY master /app/master
COPY vendor/vectorcraft-cli /app/vendor/vectorcraft-cli
COPY fonts /tmp/fonts

RUN useradd --create-home --home-dir /home/namecard --shell /usr/sbin/nologin namecard \
 && chmod 700 /app/vendor/vectorcraft-cli \
 && mkdir -p /home/namecard/.config/vectorcraft/Fonts \
 && cp /tmp/fonts/*.ttf /home/namecard/.config/vectorcraft/Fonts/ \
 && rm -rf /tmp/fonts \
 && chown -R namecard:namecard /app /home/namecard

USER namecard
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 CMD ["python3","-c","import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/api/health',timeout=3).status==200 else 1)"]
CMD ["python3", "/app/server.py"]
