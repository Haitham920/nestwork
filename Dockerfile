FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY db.py .
COPY schemas.py .
COPY models ./models
COPY resources ./resources

EXPOSE 5001

CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5001"]