"""Playdrop pour Windows (marche aussi sous Linux/macOS).
Télécharge une playlist YouTube entière à la résolution choisie, via yt-dlp + ffmpeg.
Auteur : Ahmed Ali Mihimed
"""
import os
import queue
import shutil
import sys
import threading
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog

import yt_dlp

AUTHOR = "Ahmed Ali Mihimed"
REPO = "https://github.com/Sombreinconnu/Playdrop"
RESOLUTIONS = [("Meilleure disponible", None), ("4K (2160p)", 2160), ("1440p", 1440),
               ("1080p", 1080), ("720p", 720), ("480p", 480), ("360p", 360)]


def format_selector(height):
    """Meilleure vidéo ≤ hauteur + meilleur audio, sinon meilleur fichier combiné ≤ hauteur."""
    if height is None:
        return "bv*+ba/b"
    return f"bv*[height<={height}]+ba/b[height<={height}]/b"


def resource(name):
    """Fichier embarqué par PyInstaller (sys._MEIPASS) ou à côté du script."""
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / name


def find_ffmpeg():
    exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    bundled = resource(exe)
    return str(bundled) if bundled.exists() else shutil.which("ffmpeg")


def default_folder():
    home = Path.home()
    for sub in ("Videos", "Vidéos", "Movies"):
        if (home / sub).is_dir():
            return home / sub / "Playdrop"
    return home / "Playdrop"


class Stopped(yt_dlp.utils.DownloadCancelled):
    """yt-dlp relance cette exception même avec ignoreerrors : l'arrêt stoppe toute la playlist."""
    msg = "Arrêté"


class App:
    def __init__(self, root):
        self.root = root
        self.events = queue.Queue()  # le thread de téléchargement ne touche jamais Tk directement
        self.stop_flag = threading.Event()
        self.worker = None
        self.folder = default_folder()

        root.title("Playdrop")
        root.minsize(640, 480)
        ico = resource("playdrop.ico")
        if sys.platform == "win32" and ico.exists():
            root.iconbitmap(default=str(ico))

        f = ttk.Frame(root, padding=16)
        f.pack(fill="both", expand=True)
        f.columnconfigure(0, weight=1)

        ttk.Label(f, text="Playdrop", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(f, text="Colle le lien d'une playlist YouTube, choisis la qualité, c'est parti.",
                  foreground="gray").grid(row=1, column=0, sticky="w", pady=(0, 12))

        row = ttk.Frame(f); row.grid(row=2, column=0, sticky="ew"); row.columnconfigure(0, weight=1)
        self.url = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.url)
        entry.grid(row=0, column=0, sticky="ew")
        entry.bind("<Return>", lambda e: self.start())
        ttk.Button(row, text="Coller", command=self.paste).grid(row=0, column=1, padx=(8, 0))

        row = ttk.Frame(f); row.grid(row=3, column=0, sticky="w", pady=10)
        ttk.Label(row, text="Résolution max :").pack(side="left")
        self.res = ttk.Combobox(row, state="readonly", width=24, values=[r[0] for r in RESOLUTIONS])
        self.res.current(3)  # 1080p
        self.res.pack(side="left", padx=8)

        row = ttk.Frame(f); row.grid(row=4, column=0, sticky="ew"); row.columnconfigure(1, weight=1)
        ttk.Label(row, text="Dossier :", foreground="gray").grid(row=0, column=0)
        self.folder_label = ttk.Label(row, text=str(self.folder))
        self.folder_label.grid(row=0, column=1, sticky="w", padx=6)
        ttk.Button(row, text="Changer…", command=self.choose_folder).grid(row=0, column=2)
        ttk.Button(row, text="Ouvrir", command=self.open_folder).grid(row=0, column=3, padx=(8, 0))

        row = ttk.Frame(f); row.grid(row=5, column=0, sticky="ew", pady=10)
        self.button = ttk.Button(row, text="⬇  Télécharger la playlist", command=self.toggle)
        self.button.pack(side="left")
        self.item = ttk.Label(row, text="", foreground="gray")
        self.item.pack(side="left", padx=12)

        self.progress = ttk.Progressbar(f, maximum=100)
        self.progress.grid(row=6, column=0, sticky="ew")

        f.rowconfigure(7, weight=1)
        self.log = tk.Text(f, height=12, font=("Consolas", 9), wrap="word", state="disabled")
        self.log.grid(row=7, column=0, sticky="nsew", pady=(10, 6))

        credit = ttk.Label(f, text=f"Auteur : {AUTHOR}  ·  {REPO}", foreground="gray", cursor="hand2")
        credit.grid(row=8, column=0, sticky="w")
        credit.bind("<Button-1>", lambda e: webbrowser.open(REPO))

        root.after(100, self.poll)

    # --- interface ---
    def write(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def paste(self):
        try:
            self.url.set(self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def choose_folder(self):
        d = filedialog.askdirectory(initialdir=self.folder)
        if d:
            self.folder = Path(d)
            self.folder_label.configure(text=d)

    def open_folder(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        webbrowser.open(self.folder.as_uri())

    def toggle(self):
        if self.worker and self.worker.is_alive():
            self.stop_flag.set()
            self.write("⏹ Arrêt demandé…")
        else:
            self.start()

    def start(self):
        if self.worker and self.worker.is_alive():
            return
        link = self.url.get().strip()
        if not link.startswith("http") or "youtu" not in link:
            self.write("⚠️ Colle un lien YouTube valide (playlist ou vidéo).")
            return
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            self.write("⚠️ ffmpeg introuvable : impossible d'assembler image et son au-delà de 360p.")
            return
        self.folder.mkdir(parents=True, exist_ok=True)
        self.stop_flag.clear()
        self.progress["value"] = 0
        self.item.configure(text="")
        self.button.configure(text="■  Arrêter")
        self.write(f"▶ Téléchargement vers {self.folder}")
        height = RESOLUTIONS[self.res.current()][1]
        self.worker = threading.Thread(target=self.download, args=(link, height, ffmpeg), daemon=True)
        self.worker.start()

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "log":
                    self.write(value)
                elif kind == "progress":
                    self.progress["value"] = value
                elif kind == "item":
                    self.item.configure(text=value)
                elif kind == "done":
                    self.button.configure(text="⬇  Télécharger la playlist")
                    self.write(value)
        except queue.Empty:
            pass
        self.root.after(100, self.poll)

    # --- téléchargement (thread) ---
    def download(self, link, height, ffmpeg):
        app = self

        class Logger:
            def debug(self, msg):
                # pas de spam des lignes de progression, mais on dit quand une vidéo est déjà là
                if not msg.startswith("[download]") or "has already been" in msg:
                    app.events.put(("log", msg))
            info = debug
            def warning(self, msg): app.events.put(("log", "⚠️ " + msg))
            def error(self, msg):
                app.cut = app.cut or "unable to download video data" in msg
                app.events.put(("log", "❌ " + msg))

        def hook(d):
            if self.stop_flag.is_set():
                raise Stopped()
            info = d.get("info_dict", {})
            i, n = info.get("playlist_index"), info.get("n_entries") or info.get("playlist_count")
            if i and n:
                self.events.put(("item", f"Vidéo {i} sur {n}"))
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate")
                if total:
                    self.events.put(("progress", 100 * d.get("downloaded_bytes", 0) / total))
            elif d["status"] == "finished":
                self.events.put(("progress", 100))

        opts = {
            "format": format_selector(height),
            # à résolution égale, préférer H.264 + AAC (lus partout)
            "format_sort": ["res", "vcodec:avc", "acodec:m4a"],
            "merge_output_format": "mp4",
            "ffmpeg_location": ffmpeg,
            # mémoire des vidéos déjà prises : une playlist qui grandit ne télécharge que les nouvelles
            "download_archive": str(self.folder / "videos-deja-telechargees.txt"),
            "paths": {"home": str(self.folder)},
            "outtmpl": "%(playlist_title,title)s/%(playlist_index&{:03d} - |)s%(title)s.%(ext)s",
            "ignoreerrors": True,
            "overwrites": False,
            "noplaylist": False,
            "logger": Logger(),
            "progress_hooks": [hook],
        }
        try:
            for attempt in range(3):
                self.cut = False  # YouTube a coupé au moins une vidéo pendant cet essai
                with yt_dlp.YoutubeDL(opts) as ydl:
                    code = ydl.download([link])
                if not self.cut or attempt == 2:
                    break
                self.events.put(("log", "↻ YouTube a coupé une ou plusieurs vidéos. Playdrop les reprend…"))
                opts["sleep_interval"] = 5
            if self.cut:
                msg = "⚠️ YouTube coupe encore des vidéos. Relance le même lien plus tard : elles reprendront."
            else:
                msg = "✅ Terminé." if code == 0 else "✅ Terminé (certaines vidéos indisponibles ont été ignorées)."
        except Stopped:
            msg = "⏹ Arrêté."
        except Exception as e:  # on affiche l'erreur au lieu de planter l'interface
            msg = f"❌ Erreur : {e}"
        self.events.put(("done", msg))


if __name__ == "__main__":
    # ffmpeg et Deno livrés avec Playdrop sont dans ce dossier ; yt-dlp les cherche dans le PATH
    os.environ["PATH"] = str(resource("")) + os.pathsep + os.environ.get("PATH", "")
    assert format_selector(720) == "bv*[height<=720]+ba/b[height<=720]/b"
    assert format_selector(None) == "bv*+ba/b"
    root = tk.Tk()
    App(root)
    root.mainloop()
