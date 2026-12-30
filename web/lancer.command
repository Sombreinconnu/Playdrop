#!/bin/zsh
# Double-clique sur ce fichier pour ouvrir Playdrop web sur ce Mac et sur tes téléphones.
cd "${0:A:h}" || exit 1
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
[ -d .venv ] || python3 -m venv .venv || exit 1
echo "Mise à jour de yt-dlp…"
.venv/bin/pip install -q --disable-pip-version-check -U -r requirements.txt || echo "Mise à jour impossible, on continue avec la version installée."
# caffeinate : le Mac ne s'endort pas pendant les téléchargements
exec caffeinate -i .venv/bin/python playdrop_web.py
