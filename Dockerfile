FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN pip install -e .
ENV HOST=0.0.0.0
ENV PORT=8000
ENV DATABASE_URL=sqlite:///data/alerts.db
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
CMD ["sh", "-c", "python -m uvicorn fraudaml.api.main:app --host $HOST --port $PORT"]
