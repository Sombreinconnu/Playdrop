"""Playdrop web : la même chose que l'app, dans un navigateur (ordinateur, iPhone, Android).
Le serveur prépare chaque vidéo avec yt-dlp + ffmpeg, puis le navigateur l'enregistre.
Auteur : Ahmed Ali Mihimed

Réglages (variables d'environnement) :
  PLAYDROP_PASSWORD  mot de passe demandé aux visiteurs (sinon il est tiré au hasard et affiché)
  PORT               port d'écoute (8765 par défaut)
"""
import atexit
import base64
import hmac
import json
import os
import re
import secrets
import shutil
import signal
import socket
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import yt_dlp

HERE = Path(__file__).parent
PASSWORD = os.environ.get("PLAYDROP_PASSWORD") or secrets.token_urlsafe(6)
PORT = int(os.environ.get("PORT", 8765))
HEIGHTS = {None, 2160, 1440, 1080, 720, 480, 360}
KEEP_SECONDS = 3600  # une vidéo prête reste une heure sur le serveur
MAX_WAITING = 20

VIDEO_ID = re.compile(r"[\w-]{11}")
LIST_ID = re.compile(r"[\w-]{2,64}")

jobs = {}
lock = threading.Lock()
slots = threading.Semaphore(2)  # deux vidéos à la fois au maximum
workdir = Path(tempfile.mkdtemp(prefix="playdrop-"))
atexit.register(shutil.rmtree, workdir, ignore_errors=True)


def youtube_url(link):
    """Reconstruit une adresse YouTube propre, ou None. Le serveur ne visite jamais un autre site."""
    try:
        u = urlsplit(link.strip())
        host = u.hostname or ""
    except ValueError:
        return None
    if u.scheme not in ("http", "https"):
        return None
    q = parse_qs(u.query)
    video, playlist = q.get("v", [""])[0], q.get("list", [""])[0]
    if host == "youtu.be":
        video = u.path.strip("/")
    elif host not in ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"):
        return None
    elif m := re.fullmatch(r"/(?:shorts|live)/([\w-]{11})/?", u.path):
        video = m[1]
    video = video if VIDEO_ID.fullmatch(video) else ""
    playlist = playlist if LIST_ID.fullmatch(playlist) else ""
    if video:
        return f"https://www.youtube.com/watch?v={video}" + (f"&list={playlist}" if playlist else "")
    return f"https://www.youtube.com/playlist?list={playlist}" if playlist else None


def format_selector(height):
    return "bv*+ba/b" if height is None else f"bv*[height<={height}]+ba/b[height<={height}]/b"


def clean_error(e):
    return re.sub(r"\x1b\[[0-9;]*m", "", str(e)).removeprefix("ERROR: ")


def list_videos(url):
    with yt_dlp.YoutubeDL({"extract_flat": "in_playlist", "quiet": True, "noplaylist": False}) as ydl:
        info = ydl.extract_info(url, download=False)
    entries = info["entries"] if "entries" in info else [info]
    videos = [{"id": e["id"], "title": e["title"], "duration": e.get("duration")}
              for e in entries
              if e and e.get("title") and e["title"] not in ("[Private video]", "[Deleted video]")]
    return {"title": info.get("title") or "Vidéo", "videos": videos}


def with_retries(download):
    """YouTube coupe parfois une vidéo en route : on redemande une adresse et le fichier reprend."""
    for attempt in range(3):
        try:
            return download()
        except yt_dlp.utils.DownloadError as e:
            if attempt == 2 or "unable to download video data" not in str(e):
                raise
            time.sleep(5)


def run_job(job, video, height):
    def hook(d):
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if d["status"] == "downloading" and total:
            job["progress"] = round(100 * d.get("downloaded_bytes", 0) / total)

    folder = workdir / job["id"]
    with slots:
        job["status"] = "running"
        try:
            with yt_dlp.YoutubeDL({
                "format": format_selector(height),
                # à résolution égale, préférer H.264 + AAC (lus partout, iPhone compris)
                "format_sort": ["res", "vcodec:avc", "acodec:m4a"],
                "merge_output_format": "mp4",
                "outtmpl": str(folder / "%(title).150B.%(ext)s"),
                "noplaylist": True,
                "js_runtimes": {"deno": {}, "node": {}},  # YouTube en demande un pour donner tous les formats
                "quiet": True,
                "noprogress": True,
                "progress_hooks": [hook],
            }) as ydl:
                info = with_retries(lambda: ydl.extract_info(f"https://www.youtube.com/watch?v={video}"))
            job["file"] = Path(info["requested_downloads"][0]["filepath"])
            job["status"] = "ready"
        except Exception as e:  # l'erreur est montrée sur la ligne de la vidéo
            job["error"] = clean_error(e)
            job["status"] = "error"
        job["ended"] = time.time()


def clean_old_jobs():
    while True:
        time.sleep(300)
        with lock:
            old = [j for j in jobs.values() if j["ended"] and time.time() - j["ended"] > KEEP_SECONDS]
            for j in old:
                del jobs[j["id"]]
        for j in old:
            shutil.rmtree(workdir / j["id"], ignore_errors=True)


class Handler(BaseHTTPRequestHandler):
    timeout = 60

    def reply(self, code, body, ctype="application/json", **headers):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        for k, v in headers.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        header = self.headers.get("Authorization", "")
        try:
            given = base64.b64decode(header.removeprefix("Basic ")).split(b":", 1)[1]
        except (ValueError, IndexError):
            given = b""
        if hmac.compare_digest(given, PASSWORD.encode()):
            return True
        if given:
            time.sleep(1)  # freine les essais en série
        self.reply(401, "Mot de passe requis.".encode(), "text/plain; charset=utf-8",
                   WWW_Authenticate='Basic realm="Playdrop", charset="UTF-8"')
        return False

    def do_GET(self):
        u = urlsplit(self.path)
        if u.path == "/icon.png":  # sans mot de passe : le téléphone la charge pour l'écran d'accueil
            return self.reply(200, (HERE / "icon.png").read_bytes(), "image/png",
                              Cache_Control="max-age=86400")
        if not self.allowed():
            return
        if u.path == "/":
            return self.reply(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path == "/api/playlist":
            url = youtube_url(parse_qs(u.query).get("url", [""])[0])
            if not url:
                return self.reply(400, {"error": "Colle un lien YouTube valide (playlist ou vidéo)."})
            try:
                return self.reply(200, list_videos(url))
            except yt_dlp.utils.DownloadError as e:
                return self.reply(502, {"error": clean_error(e)})
        kind, _, job_id = u.path.lstrip("/").rpartition("/")
        job = jobs.get(job_id)
        if kind == "api/jobs" and job:
            return self.reply(200, {k: job[k] for k in ("status", "progress", "error")})
        if kind == "file" and job and job["status"] == "ready":
            return self.send_video(job["file"])
        self.reply(404, {"error": "Cette vidéo n'est plus sur le serveur. Relance-la."})

    def send_video(self, path):
        with path.open("rb") as f:
            self.send_response(200)
            self.send_header("Content-Type", "video/mp4" if path.suffix == ".mp4" else "application/octet-stream")
            self.send_header("Content-Length", str(path.stat().st_size))
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(path.name, safe='')}")
            self.end_headers()
            # shortcut: pas de reprise (Range), à ajouter si des téléchargements sont souvent coupés
            shutil.copyfileobj(f, self.wfile, 1 << 20)

    def do_POST(self):
        if not self.allowed():
            return
        # exiger du JSON empêche un autre site de lancer des téléchargements à la place du visiteur
        size = int(self.headers.get("Content-Length") or 0)
        if self.path != "/api/jobs" or self.headers.get_content_type() != "application/json" or size > 1000:
            return self.reply(400, {"error": "Demande invalide."})
        try:
            data = json.loads(self.rfile.read(size))
            video, height = data["id"], data["height"]
            valid = VIDEO_ID.fullmatch(video) and height in HEIGHTS
        except (ValueError, KeyError, TypeError):
            valid = False
        if not valid:
            return self.reply(400, {"error": "Demande invalide."})
        job = {"id": secrets.token_urlsafe(16), "status": "waiting", "progress": 0,
               "error": None, "file": None, "ended": None}
        with lock:
            if sum(not j["ended"] for j in jobs.values()) >= MAX_WAITING:
                return self.reply(429, {"error": "Trop de vidéos en attente. Réessaie dans un moment."})
            jobs[job["id"]] = job
        threading.Thread(target=run_job, args=(job, video, height), daemon=True).start()
        self.reply(202, {"job": job["id"]})

    def log_message(self, fmt, *args):
        pass  # ne pas garder la liste de ce que chacun télécharge


def local_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))  # n'envoie rien : demande juste quelle carte réseau serait utilisée
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg est introuvable. Sur Mac : brew install ffmpeg")
    threading.Thread(target=clean_old_jobs, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"\nPlaydrop web est prêt.\n\n  Sur cet ordinateur       : http://localhost:{PORT}"
          f"\n  Téléphone, même Wi-Fi    : http://{local_ip()}:{PORT}"
          f"\n  Nom d'utilisateur        : playdrop", flush=True)
    if not os.environ.get("PLAYDROP_PASSWORD"):
        print(f"  Mot de passe             : {PASSWORD}", flush=True)
    print("\nLaisse cette fenêtre ouverte. Ctrl+C pour arrêter.\n", flush=True)
    # fenêtre fermée, Ctrl+C ou arrêt du serveur : on sort proprement pour effacer les vidéos temporaires
    for name in ("SIGINT", "SIGTERM", "SIGHUP"):
        if hasattr(signal, name):  # SIGHUP n'existe pas sous Windows
            signal.signal(getattr(signal, name), lambda *_: sys.exit(0))
    server.serve_forever()
