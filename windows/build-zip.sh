#!/bin/zsh
# Fabrique Playdrop-Windows.zip depuis un Mac ou Linux, sans Windows ni GitHub Actions.
# Contenu : Playdrop.exe (petit lanceur), Python, yt-dlp, ffmpeg et Deno. Rien à installer.
# Usage : ./build-zip.sh [dossier de travail]
set -e
here="${0:A:h}"
work="${1:-$(mktemp -d)}"; mkdir -p "$work"; cd "$work"
py_tag=20261215 py=cpython-3.13.18+$py_tag-x86_64-pc-windows-msvc-install_only_stripped.tar.gz
ff=ffmpeg-master-latest-win64-gpl.zip
deno=deno-x86_64-pc-windows-msvc.zip
gh=https://github.com
get() { [ -s "$2" ] || curl -fsSL --retry 3 -o "$2" "$1"; }
get "$gh/astral-sh/python-build-standalone/releases/download/$py_tag/${py/+/%2B}" "$py"
get "$gh/astral-sh/python-build-standalone/releases/download/$py_tag/SHA256SUMS" py.sums
get "$gh/BtbN/FFmpeg-Builds/releases/download/latest/$ff" "$ff"
get "$gh/BtbN/FFmpeg-Builds/releases/download/latest/checksums.sha256" ff.sums
get "$gh/denoland/deno/releases/download/v2.9.10/$deno" "$deno"
get "$gh/denoland/deno/releases/download/v2.9.10/$deno.sha256sum" deno.sums
for pair in "$py py.sums" "$ff ff.sums" "$deno deno.sums"; do
  f="${pair% *}"; sum="$(shasum -a 256 "$f" | cut -d' ' -f1)"
  grep -qi "$sum" "${pair#* }" || { echo "Empreinte incorrecte : $f"; exit 1; }
done

out="$work/Playdrop"; rm -rf "$out" Playdrop-Windows.zip; mkdir -p "$out/app"
tar -xzf "$py" -C "$out"   # crée Playdrop/python
unzip -q -j "$ff" "*/bin/ffmpeg.exe" -d "$out/app"
unzip -q -j "$ff" "*/LICENSE.txt" -d "$out/app" && mv "$out/app/LICENSE.txt" "$out/app/LICENSE-ffmpeg.txt"
unzip -q -j "$deno" deno.exe -d "$out/app"
cp "$here/playdrop.py" "$here/playdrop.ico" "$out/app/"
python3 -m venv tools
tools/bin/pip install -q --disable-pip-version-check --target "$out/python/Lib/site-packages" --upgrade \
  --platform win_amd64 --python-version 3.13 --only-binary=:all: "yt-dlp[default]"
# Playdrop.exe = lanceur fourni avec pip (distlib) + chemin de Python + petit programme de démarrage
tools/bin/python - "$out/Playdrop.exe" <<'PY'
import io, sys, zipfile
from pathlib import Path
import pip._vendor.distlib as distlib
main = """import os, runpy, sys
app = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "app", "playdrop.py")
runpy.run_path(app, run_name="__main__")
"""
z = io.BytesIO()
with zipfile.ZipFile(z, "w") as f:
    f.writestr("__main__.py", main)
launcher = Path(distlib.__file__).with_name("w64.exe").read_bytes()
Path(sys.argv[1]).write_bytes(launcher + b"#!<launcher_dir>\\python\\pythonw.exe\r\n" + z.getvalue())
PY
printf 'Double-clique sur Playdrop.exe.\r\nGarde tous les fichiers de ce dossier ensemble.\r\n\r\nPlaydrop, par Ahmed Ali Mihimed\r\nhttps://github.com/Sombreinconnu/Playdrop\r\n' > "$out/LISEZ-MOI.txt"
zip -q -r -X Playdrop-Windows.zip Playdrop
echo "OK → $work/Playdrop-Windows.zip ($(du -h Playdrop-Windows.zip | cut -f1))"
