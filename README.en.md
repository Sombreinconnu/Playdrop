# Playdrop

<img src="Playdrop/logo.png" width="128" alt="Playdrop logo">

**By Ahmed Ali Mihimed** · [Français](README.md)

Playdrop downloads every video of a YouTube playlist at the resolution you choose (360p to 4K), using [yt-dlp](https://github.com/yt-dlp/yt-dlp) and ffmpeg. When the playlist grows, it only fetches the new videos.

<img src="docs/mac.png" width="560" alt="Playdrop on a Mac, downloading a playlist"> <img src="docs/telephone.png" width="190" alt="The Playdrop web app at phone size">

*Demo playlist: the Blender Foundation's open movies. The apps are in French for now.*

## Download

Go to [Releases](https://github.com/Sombreinconnu/Playdrop/releases/latest):

- **Windows 10 and 11 (64-bit)**: `Playdrop-Windows.zip`. Extract it, then open `Playdrop.exe`. Everything is included. If Windows shows a warning, click *More info*, then *Run anyway*: the app is not signed.
- **macOS 14 or later**: `Playdrop-macOS.zip`. First run `brew install yt-dlp ffmpeg deno`. On first launch, go to *System Settings > Privacy & Security > Open Anyway*.
- **Android 7 or later**: `Playdrop-Android.apk`, installed by hand.
- **iPhone and iPad**: the web app in the `web` folder. It runs on your computer and you open it in Safari.

The Windows and Android versions are new and have not been tried on real devices yet. Please report problems in [Issues](https://github.com/Sombreinconnu/Playdrop/issues).

## Use

1. Paste the playlist link.
2. Choose the maximum resolution (*Résolution max*).
3. Click **Télécharger la playlist** (download the playlist).

Paste the same link again later to get only the new videos. If a download stops halfway, do the same: it resumes.

## Licences

The code in `android` is under [GPL-3.0](android/LICENSE), because it uses [youtubedl-android](https://github.com/yausername/youtubedl-android). The Windows package includes [ffmpeg](https://github.com/BtbN/FFmpeg-Builds) (GPL), Python and Deno, unmodified.

---

© 2026 Ahmed Ali Mihimed. For personal use only: respect YouTube's terms of service and creators' rights.
