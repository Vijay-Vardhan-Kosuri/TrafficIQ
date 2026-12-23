FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    default-libmysqlclient-dev \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY ai_engine /app/ai_engine
COPY backend /app/backend

WORKDIR /app/backend
EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && python manage.py seed_traffic_iq && daphne -b 0.0.0.0 -p 8000 config.asgi:application"]
