package io.github.sombreinconnu.playdrop

import android.Manifest
import android.content.ClipboardManager
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import android.view.View
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.ProgressBar
import android.widget.ScrollView
import android.widget.Spinner
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat

private val RESOLUTIONS = listOf("Meilleure disponible" to 0, "4K (2160p)" to 2160, "1440p" to 1440,
    "1080p" to 1080, "720p" to 720, "480p" to 480, "360p" to 360)

class MainActivity : AppCompatActivity() {
    private val url by lazy { findViewById<EditText>(R.id.url) }
    private val resolution by lazy { findViewById<Spinner>(R.id.resolution) }
    private val button by lazy { findViewById<Button>(R.id.download) }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.main)
        resolution.adapter = ArrayAdapter(this, android.R.layout.simple_spinner_dropdown_item, RESOLUTIONS.map { it.first })
        if (savedInstanceState == null) resolution.setSelection(3) // 1080p
        findViewById<Button>(R.id.paste).setOnClickListener {
            getSystemService(ClipboardManager::class.java).primaryClip?.getItemAt(0)?.let { url.setText(it.coerceToText(this)) }
        }
        button.setOnClickListener { if (DownloadService.running) DownloadService.stop() else askThenStart() }
    }

    override fun onStart() { super.onStart(); DownloadService.onChange = ::show; show() }
    override fun onStop() { DownloadService.onChange = null; super.onStop() }

    private fun askThenStart() {
        val link = url.text.toString().trim()
        if (!link.startsWith("http") || "youtu" !in link) {
            url.error = "Colle un lien YouTube valide (playlist ou vidéo)."
            return
        }
        val permission = when {
            Build.VERSION.SDK_INT >= 33 -> Manifest.permission.POST_NOTIFICATIONS
            Build.VERSION.SDK_INT <= 29 -> Manifest.permission.WRITE_EXTERNAL_STORAGE
            else -> null
        }
        if (permission != null && ContextCompat.checkSelfPermission(this, permission) != PackageManager.PERMISSION_GRANTED)
            requestPermissions(arrayOf(permission), 1)
        else start()
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<String>, results: IntArray) {
        super.onRequestPermissionsResult(code, permissions, results)
        // la notification est facultative, l'accès au stockage (Android 10 et avant) ne l'est pas
        if (Build.VERSION.SDK_INT >= 33 || results.firstOrNull() == PackageManager.PERMISSION_GRANTED) start()
        else url.error = "Playdrop a besoin d'accéder au stockage pour enregistrer les vidéos."
    }

    private fun start() = ContextCompat.startForegroundService(this,
        Intent(this, DownloadService::class.java)
            .putExtra(DownloadService.URL, url.text.toString().trim())
            .putExtra(DownloadService.HEIGHT, RESOLUTIONS[resolution.selectedItemPosition].second))

    private fun show() {
        val running = DownloadService.running
        button.setText(if (running) R.string.stop else R.string.download)
        findViewById<TextView>(R.id.item).text = DownloadService.item
        findViewById<ProgressBar>(R.id.progress).apply {
            progress = DownloadService.progress
            visibility = if (running) View.VISIBLE else View.INVISIBLE
        }
        val log = findViewById<TextView>(R.id.log)
        if (log.text.toString() != DownloadService.log) {
            log.text = DownloadService.log
            findViewById<ScrollView>(R.id.scroll).let { it.post { it.fullScroll(View.FOCUS_DOWN) } }
        }
    }
}
