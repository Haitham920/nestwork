FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
# Apply database migrations, then serve with gunicorn (Render sets $PORT)
CMD ["sh", "-c", "flask --app app db upgrade && gunicorn app:app --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 60"]
