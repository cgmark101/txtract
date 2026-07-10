FROM python:3.13-slim

RUN apt-get update -qq && apt-get install -y -qq poppler-utils && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py .

EXPOSE 9091

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "9091"]
