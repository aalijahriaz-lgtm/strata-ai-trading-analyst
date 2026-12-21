FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd --create-home --uid 10001 strata
USER strata
ENV PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "exec gunicorn --workers 1 --threads 4 --timeout 30 --bind 0.0.0.0:${PORT:-8000} wsgi:application"]
