FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -m appuser && \
    mkdir -p /data && \
    chown -R appuser:appgroup /data /app

COPY --chown=appuser:appgroup app.py .

USER appuser

ENV DATA_DIR=/data

EXPOSE 5000

CMD ["python", "app.py"]
