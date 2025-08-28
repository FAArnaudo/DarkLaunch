FROM python:3.9-slim

WORKDIR /app

COPY app.py .

COPY requirements.txt .

COPY start.sh .

RUN apt-get update && apt-get install -y \
    redis-server \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -r requirements.txt

# Exponer  el puerto 5000
EXPOSE 5000

RUN chmod +x start.sh

CMD ["./start.sh"]