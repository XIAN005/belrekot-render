# BèlRekòt — image LÉGÈRE (CPU, ~200 Mo) : app + fiches + météo + Toma via Gemini + diagnostic tomate (si le modèle est présent).
# Sans voix locale (Oswald/Fatiman) : la dictée du navigateur et la lecture vocale du téléphone restent disponibles.
#   Option : -e GPU_SERVER_URL=https://….trycloudflare.com (diagnostic sur GPU Colab ; repli auto sur Gemini)
#   docker build -t belrekot .   &&   docker run -p 8000:8000 -e GEMINI_API_KEY=... belrekot
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 BELREKOT_NO_TTS=1 BELREKOT_TRUST_PROXY=1
WORKDIR /srv
COPY server/requirements-lite.txt server/requirements-lite.txt
RUN pip install -r server/requirements-lite.txt
COPY app app
COPY data data
COPY server server
# la clé GEMINI_API_KEY vient des variables d'environnement de l'hébergeur, jamais de l'image
EXPOSE 8000
CMD ["sh", "-c", "cd server && uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000}"]
