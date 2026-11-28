FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && install -d -m 0700 -o 10001 -g 10001 /data
COPY app.py edit_art.py sympla.py wordpress_draft.py sympla_monitor.py integrations.py account_email.py google_business.py editorial.py homologation.py .
COPY legal/ ./legal/
USER 10001:10001
CMD ["sh", "-ec", "python -c 'from app import init_database; init_database()'; exec gunicorn --bind 0.0.0.0:3001 --workers 2 --worker-tmp-dir /tmp app:app"]
