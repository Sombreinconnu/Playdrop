# Playdrop

<img src="Playdrop/logo.png" width="128" alt="Logo Playdrop">

**Auteur : Ahmed Ali Mihimed** · [English](README.en.md)

Playdrop télécharge toutes les vidéos d'une playlist YouTube à la résolution choisie (de 360p à 4K), grâce à [yt-dlp](https://github.com/yt-dlp/yt-dlp) et ffmpeg. Quand la playlist grandit, il ne prend que les nouvelles vidéos.

<img src="docs/mac.png" width="560" alt="Playdrop sur Mac pendant le téléchargement d'une playlist"> <img src="docs/telephone.png" width="190" alt="L'app web Playdrop au format téléphone">

*Playlist de démonstration : les films libres de la Fondation Blender.*

## Télécharger

Va dans [Releases](https://github.com/Sombreinconnu/Playdrop/releases/latest) :

- **Windows** : `Playdrop-Windows.zip`. Extrais-le, puis double-clique sur `Playdrop.exe`. Tout est inclus.
- **macOS** : `Playdrop-macOS.zip`. Il faut d'abord installer `brew install yt-dlp ffmpeg deno`. Au premier lancement : *Réglages Système > Confidentialité et sécurité > Ouvrir quand même*.
- **Android** : `Playdrop-Android.apk`, à installer à la main.
- **iPhone** : l'app web du dossier `web`, dans le navigateur.

**Toutes les étapes sont dans la [fiche d'installation](INSTALLER.md).**

## Utilisation

1. Colle le lien de la playlist.
2. Choisis la résolution max.
3. Clique sur **Télécharger la playlist**.

Les vidéos arrivent dans le dossier Vidéos (Windows) ou Films (macOS), sous `Playdrop/<playlist>/`, numérotées dans l'ordre, en MP4.

Ta playlist grandit ? Relance le même lien : seules les nouvelles vidéos sont téléchargées. Playdrop note celles déjà prises dans `videos-deja-telechargees.txt`, dans le dossier de destination. Pour en télécharger une à nouveau, supprime sa ligne dans ce fichier (ou le fichier entier pour repartir de zéro).

## Compiler soi-même

- macOS (SwiftUI) : `cd Playdrop && ./build.sh`
- Web : `web/lancer.command` sur Mac, ou `docker build -t playdrop web`
- Windows / Linux (Python) : `pip install yt-dlp`, installer ffmpeg, puis `python windows/playdrop.py`

- Paquet Windows, depuis un Mac : `windows/build-zip.sh`
- Android : `cd android && gradle assembleRelease`

## iPhone

Il n'y a pas d'app iPhone à installer : l'App Store refuse les applications qui téléchargent des vidéos YouTube, et un iPhone ne peut pas faire tourner yt-dlp. L'app web remplace l'app : elle tourne sur ton ordinateur ou ton serveur, et le téléphone s'y connecte.

## Licences

L'app Android utilise [youtubedl-android](https://github.com/yausername/youtubedl-android), sous licence GPL-3.0 : le code du dossier `android` est donc sous la même [licence](android/LICENSE). Le paquet Windows contient [ffmpeg](https://github.com/BtbN/FFmpeg-Builds) (GPL), Python et Deno, sans modification.

---

© 2026 Ahmed Ali Mihimed. Usage personnel uniquement : respecte les conditions d'utilisation de YouTube et les droits des auteurs.
