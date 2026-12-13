FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY pyproject.toml ./
RUN mkdir -p app \
    && touch app/__init__.py \
    && pip install --no-cache-dir "setuptools>=75" . \
    && rm -rf app

COPY . .
RUN pip install --no-cache-dir --no-build-isolation --no-deps -e .

EXPOSE 8000

CMD ["sh", "-c", "set -e; if [ -f alembic.ini ]; then alembic upgrade head; fi; if [ -f app/seed.py ]; then python -m app.seed; fi; exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
