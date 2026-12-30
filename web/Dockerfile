FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
# yt-dlp a besoin d'un moteur JavaScript pour lire tous les formats de YouTube
COPY --from=denoland/deno:bin /deno /usr/local/bin/deno
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY playdrop_web.py index.html icon.png ./
RUN useradd -m playdrop
USER playdrop
CMD ["python", "playdrop_web.py"]
