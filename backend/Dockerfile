FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# dependencies first (this layer is cached until requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# the app code is baked into the image (no source mounted at run time)
COPY app ./app

# do not run as root inside the container
RUN useradd --system --no-create-home appuser
USER appuser

EXPOSE 8000

# 1 worker: with 2 workers both try to create the tables on the very first start and one can crash.
# 0.0.0.0 is correct INSIDE the container: the port is never published to the host.
# Only containers on lab-net (the web/Nginx container) can reach it.
CMD ["gunicorn", "-k", "uvicorn.workers.UvicornWorker", "-w", "1", "--bind", "0.0.0.0:8000", "--forwarded-allow-ips=*", "app.main:app"]
