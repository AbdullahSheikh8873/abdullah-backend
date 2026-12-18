FROM python:3.12-slim
WORKDIR /app
# Pehle requirements: code badalne par dependencies dobara install nahi hongi (layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
RUN useradd --no-create-home appuser
USER appuser
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--access-logfile", "-", "app:app"]
