FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY quiz.py spiel.py duell.py fragenbank.py rangliste.py server.py ./
COPY fragen ./fragen
COPY static ./static
EXPOSE 8000
# Hosting-Dienste setzen die Variable PORT, lokal gilt 8000
CMD ["sh", "-c", "python -m uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000}"]
