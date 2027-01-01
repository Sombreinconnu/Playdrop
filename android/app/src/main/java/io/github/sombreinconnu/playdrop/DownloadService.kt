package io.github.sombreinconnu.playdrop

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLException
import com.yausername.youtubedl_android.YoutubeDLRequest
import java.io.File
import kotlin.concurrent.thread

fun formatSelector(height: Int) =
    if (height == 0) "bv*+ba/b" else "bv*[height<=$height]+ba/b[height<=$height]/b"

/** Télécharge la playlist en arrière-plan : ça continue écran éteint ou dans une autre app. */
class DownloadService : Service() {

    /** Ce que l'écran affiche. Modifié et lu uniquement sur le thread principal. */
    companion object State {
        const val URL = "url"
        const val HEIGHT = "height"
        private const val PROCESS = "playdrop"
        private const val NOTIFICATION = 1

        var running = false; private set
        var item = ""; private set
        var progress = 0; private set
        var log = ""; private set
        var onChange: (() -> Unit)? = null

        @Volatile private var stopping = false

        fun stop() {
            stopping = true
            thread { YoutubeDL.destroyProcessById(PROCESS) }
        }
    }

    private val main = Handler(Looper.getMainLooper())
    private val notifications get() = getSystemService(NotificationManager::class.java)

    override fun onBind(intent: Intent?) = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (Build.VERSION.SDK_INT >= 26) notifications.createNotificationChannel(
            NotificationChannel(PROCESS, "Téléchargements", NotificationManager.IMPORTANCE_LOW))
        if (Build.VERSION.SDK_INT >= 29)
            startForeground(NOTIFICATION, notification(), ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC)
        else startForeground(NOTIFICATION, notification())

        val url = intent?.getStringExtra(URL)
        if (url == null || running) return START_NOT_STICKY
        val height = intent.getIntExtra(HEIGHT, 1080)
        stopping = false
        running = true; item = ""; progress = 0; log = "▶ Préparation…\n"
        onChange?.invoke()

        thread {
            val lock = getSystemService(PowerManager::class.java)
                .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "playdrop:download")
            lock.acquire(6 * 60 * 60 * 1000L)
            val end = try {
                download(url, height)
            } catch (e: YoutubeDL.CanceledException) {
                "⏹ Arrêté."
            } catch (e: Exception) { // montrer l'erreur au lieu de fermer l'app
                "❌ ${e.message}"
            } finally {
                lock.release()
            }
            main.post {
                running = false
                log += "\n$end\n"
                onChange?.invoke()
                stopForeground(true)
                stopSelf()
            }
        }
        return START_NOT_STICKY
    }

    private fun download(url: String, height: Int): String {
        YoutubeDL.init(this)
        FFmpeg.init(this)
        // YouTube change souvent : un yt-dlp à jour est nécessaire
        try {
            YoutubeDL.updateYoutubeDL(this)
        } catch (e: YoutubeDLException) {
            line("⚠️ yt-dlp n'a pas pu être mis à jour, on continue avec la version installée.")
        }
        if (stopping) return "⏹ Arrêté."

        @Suppress("DEPRECATION")
        val folder = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), "Playdrop")
        folder.mkdirs()
        val request = YoutubeDLRequest(url)
            .addOption("--yes-playlist").addOption("--ignore-errors").addOption("--newline")
            .addOption("--no-overwrites").addOption("--windows-filenames").addOption("--no-mtime")
            .addOption("-f", formatSelector(height))
            // à résolution égale, préférer H.264 + AAC (lus partout)
            .addOption("-S", "res,vcodec:avc,acodec:m4a")
            .addOption("--merge-output-format", "mp4")
            // mémoire des vidéos déjà prises : une playlist qui grandit ne télécharge que les nouvelles
            .addOption("--download-archive", File(filesDir, "videos-deja-telechargees.txt").path)
            .addOption("-P", folder.path)
            .addOption("-o", "%(playlist_title,title).100B/%(playlist_index&{:03d} - |)s%(title).150B.%(ext)s")
        for (attempt in 1..3) {
            var cut = false // YouTube a coupé au moins une vidéo pendant cet essai
            try {
                YoutubeDL.execute(request, PROCESS, true) { _, _, text ->
                    if (stopping) YoutubeDL.destroyProcessById(PROCESS)
                    if ("unable to download video data" in text) cut = true
                    line(text)
                }
                return "✅ Terminé. Tes vidéos sont dans Téléchargements › Playdrop."
            } catch (e: YoutubeDLException) {
                if (stopping) return "⏹ Arrêté."
                if (!cut) break
            }
            if (attempt == 1) request.addOption("--sleep-interval", 5)
            if (attempt < 3) line("↻ YouTube a coupé une ou plusieurs vidéos. Playdrop les reprend…")
        }
        return "⚠️ Terminé, mais une ou plusieurs vidéos ont échoué (lignes ERROR ci-dessus). Relance pour réessayer."
    }

    private fun line(text: String) = main.post {
        val percent = Regex("""^\[download]\s+(\d+)(\.\d+)?%""").find(text)
        val video = Regex("""Downloading item (\d+) of (\d+)""").find(text)
        when {
            percent != null -> { // pas de spam des lignes de progression dans le journal
                val value = percent.groupValues[1].toInt()
                if (value == progress) return@post
                progress = value
            }
            video != null -> {
                item = "Vidéo ${video.groupValues[1]} sur ${video.groupValues[2]}"
                progress = 0
            }
            text.isNotBlank() -> log = (log + text.trim() + "\n").takeLast(20_000)
        }
        if (running) notifications.notify(NOTIFICATION, notification())
        onChange?.invoke()
    }

    private fun notification(): Notification =
        NotificationCompat.Builder(this, PROCESS)
            .setSmallIcon(android.R.drawable.stat_sys_download)
            .setContentTitle("Playdrop")
            .setContentText(item.ifEmpty { "Préparation…" })
            .setProgress(100, progress, progress == 0)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setContentIntent(PendingIntent.getActivity(this, 0,
                Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE))
            .build()
}
