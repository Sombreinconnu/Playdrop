# Playdrop

<img src="Playdrop/logo.png" width="128" alt="Logo Playdrop">

**Auteur : Ahmed Ali Mihimed**

Playdrop télécharge toutes les vidéos d'une playlist YouTube à la résolution choisie (de 360p à 4K), grâce à [yt-dlp](https://github.com/yt-dlp/yt-dlp) et ffmpeg.

## Télécharger

Va dans [Releases](https://github.com/Sombreinconnu/Playdrop/releases/latest) :

- **Windows** : `Playdrop.exe`. Tout est inclus, il suffit de double-cliquer. Au premier lancement, Windows peut afficher « Windows a protégé votre ordinateur » : clique sur *Informations complémentaires* puis *Exécuter quand même*.
- **macOS** : `Playdrop-macOS.zip`. Il faut d'abord installer `brew install yt-dlp ffmpeg`. Au premier lancement : clic droit sur l'app, puis *Ouvrir*.

## Utilisation

1. Colle le lien de la playlist.
2. Choisis la résolution max.
3. Clique sur **Télécharger la playlist**.

Les vidéos arrivent dans le dossier Vidéos (Windows) ou Films (macOS), sous `Playdrop/<playlist>/`, numérotées dans l'ordre, en MP4.

Ta playlist grandit ? Relance le même lien : seules les nouvelles vidéos sont téléchargées. Playdrop note celles déjà prises dans `videos-deja-telechargees.txt`, dans le dossier de destination. Pour en télécharger une à nouveau, supprime sa ligne dans ce fichier (ou le fichier entier pour repartir de zéro).

## Compiler soi-même

- macOS (SwiftUI) : `cd Playdrop && ./build.sh`
- Windows / Linux (Python) : `pip install yt-dlp`, installer ffmpeg, puis `python windows/playdrop.py`

Les versions téléchargeables sont compilées automatiquement par GitHub Actions à chaque tag `v*`.

## iPhone et Android

Il n'y a pas de version mobile : l'App Store et Google Play refusent les applications qui téléchargent des vidéos YouTube, et un iPhone ne peut pas faire tourner yt-dlp.

---

© 2026 Ahmed Ali Mihimed. Usage personnel uniquement : respecte les conditions d'utilisation de YouTube et les droits des auteurs.
