# Installer Playdrop

Par Ahmed Ali Mihimed. Tous les fichiers sont sur la [page de téléchargement](https://github.com/Sombreinconnu/Playdrop/releases/latest).

| Appareil | Ce qu'il faut utiliser |
|---|---|
| Mac | `Playdrop-macOS.zip` |
| Windows | `Playdrop-Windows.zip`, rien d'autre à installer |
| Android | `Playdrop-Android.apk` |
| iPhone, iPad | L'app web, dans le navigateur |

## Mac (macOS 14 ou plus récent)

1. Installe [Homebrew](https://brew.sh) si tu ne l'as pas, puis lance dans le Terminal :

   ```bash
   brew install yt-dlp ffmpeg deno
   ```

2. Télécharge `Playdrop-macOS.zip`, ouvre-le et glisse **Playdrop** dans Applications.
3. Ouvre Playdrop. macOS bloque le premier lancement, car l'app n'est pas signée par Apple. Va dans **Réglages Système > Confidentialité et sécurité**, descends, puis clique sur **Ouvrir quand même**.

## Windows 10 et 11 (64 bits)

1. Télécharge `Playdrop-Windows.zip`.
2. Clic droit sur le fichier, puis **Extraire tout**. Ne lance pas Playdrop depuis l'intérieur du zip : il ne marcherait pas.
3. Ouvre le dossier `Playdrop` et double-clique sur **Playdrop.exe**.
4. Si Windows affiche « Windows a protégé votre ordinateur », clique sur **Informations complémentaires**, puis **Exécuter quand même**. L'app n'est pas signée, d'où l'avertissement.

Garde tous les fichiers du dossier ensemble. Pour un accès rapide, fais un clic droit sur `Playdrop.exe` et crée un raccourci.

## Android 7 ou plus récent

1. Sur le téléphone, télécharge `Playdrop-Android.apk` et ouvre-le.
2. Android demande d'autoriser l'installation depuis ton navigateur : accepte, puis reviens en arrière et touche **Installer**. Si Play Protect affiche un avertissement, c'est parce que l'app ne vient pas du Play Store.
3. Ouvre Playdrop, colle le lien de la playlist et touche **Télécharger la playlist**. Le premier lancement est plus long : l'app met à jour yt-dlp.

Les vidéos arrivent dans **Téléchargements > Playdrop**. Le téléchargement continue écran éteint. Pour que l'app oublie les vidéos déjà prises, va dans **Réglages > Applications > Playdrop > Stockage > Effacer les données**.

## iPhone et iPad : l'app web

Un fichier APK ne s'installe pas sur iPhone, et Apple refuse les apps qui téléchargent des vidéos YouTube. L'app web les remplace : elle tourne sur ton Mac, et ton téléphone s'y connecte. Les deux doivent être sur le même Wi-Fi.

**Sur le Mac**

1. Installe les outils : `brew install python ffmpeg deno`
2. Sur la [page GitHub](https://github.com/Sombreinconnu/Playdrop), clique sur **Code > Download ZIP** et ouvre le fichier. Dans le dossier `web`, double-clique sur `lancer.command`. Si macOS le bloque, utilise **Ouvrir quand même** comme pour l'app.
3. La fenêtre affiche une adresse pour le téléphone (du type `http://192.168.1.20:8765`), un nom d'utilisateur et un mot de passe. Laisse-la ouverte.

**Sur l'iPhone**

1. Ouvre cette adresse dans Safari, puis entre le nom et le mot de passe.
2. Colle le lien de la playlist, choisis la résolution et touche **Tout enregistrer**. Autorise les téléchargements si le navigateur le demande, et garde la page ouverte.
3. Les vidéos arrivent dans l'app **Fichiers**, dossier **Téléchargements**.

La page retient les vidéos déjà enregistrées sur cet appareil : la fois suivante, elle ne propose que les nouvelles.

Un mot de passe différent est créé à chaque lancement. Pour garder toujours le même, lance l'app web depuis le Terminal, dans le dossier du projet :

```bash
PLAYDROP_PASSWORD='ton-mot-de-passe' ./web/lancer.command
```

## Mettre l'app web en ligne

Il faut un serveur qui accepte Docker. Vercel, Netlify et GitHub Pages ne conviennent pas : ils ne peuvent pas faire tourner yt-dlp et ffmpeg de cette façon.

```bash
docker build -t playdrop web
docker run -d -p 8765:8765 -e PLAYDROP_PASSWORD='un-long-mot-de-passe' playdrop
```

Avant de te lancer :

- **YouTube bloque souvent les serveurs d'hébergeurs** (message « Sign in to confirm you're not a bot »). L'app web marche mieux depuis chez toi.
- **Garde le mot de passe et ne le donne qu'à tes proches.** Un téléchargeur YouTube ouvert à tous va contre les conditions de YouTube, et l'hébergeur peut fermer ton compte.
- **Utilise une adresse en `https://`**, sinon le mot de passe circule en clair.

## En cas de problème

- **Une vidéo s'arrête en route :** YouTube coupe parfois un téléchargement. Playdrop le reprend tout seul, jusqu'à deux fois. S'il en manque encore, relance le même lien plus tard.
- **Un téléchargement échoue alors qu'il marchait avant :** YouTube a sans doute changé quelque chose. Sur Mac, mets yt-dlp à jour avec `brew upgrade yt-dlp`. Sur Windows, télécharge la dernière version de Playdrop. L'app Android et l'app web se mettent à jour seules.
- **Le téléphone n'ouvre pas l'adresse :** vérifie qu'il est sur le même Wi-Fi que le Mac, et accepte les connexions si le Mac le demande.
- **« Playlist vide ou privée » :** passe la playlist en « Non répertoriée » ou « Publique » sur YouTube.
