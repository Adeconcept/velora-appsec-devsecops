FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
WORKDIR /app
COPY requirements-dev.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements-dev.txt
COPY velora velora
RUN mkdir instance && chown nobody instance
USER nobody
ENV FLASK_DEBUG=0 PYTHONDONTWRITEBYTECODE=1
CMD ["sh", "-ec", "flask --app velora init-db && flask --app velora seed-demo && exec flask --app velora run --no-debugger --no-reload --host 127.0.0.1 --port 5050"]
