# Playdrop

<img src="Playdrop/logo.png" width="128" alt="Logo Playdrop">

App macOS (SwiftUI) qui télécharge toutes les vidéos d'une playlist YouTube à la résolution choisie, grâce à [yt-dlp](https://github.com/yt-dlp/yt-dlp) et ffmpeg.

## Prérequis

- macOS 14 ou plus récent, avec les outils de ligne de commande Xcode (`xcode-select --install`)
- `brew install yt-dlp ffmpeg`

## Compiler

```bash
cd Playdrop && ./build.sh
```

Cela produit `Playdrop/Playdrop.app`. Glisse-la dans le dossier Applications.

## Utilisation

1. Colle le lien de la playlist.
2. Choisis la résolution max (de 360p à 4K, ou la meilleure disponible).
3. Clique sur **Télécharger la playlist**.

Les vidéos arrivent dans `Films/Playdrop/<playlist>/`, numérotées dans l'ordre, en MP4.

Usage personnel uniquement : respecte les conditions d'utilisation de YouTube et les droits des auteurs.
