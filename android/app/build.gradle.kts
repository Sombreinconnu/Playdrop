import java.util.Properties

plugins { id("com.android.application") }

// clé de signature : hors du dépôt. Sans elle, l'APK "release" n'est pas signé.
val keys = Properties().apply {
    rootProject.file("keystore.properties").takeIf { it.exists() }?.inputStream()?.use { load(it) }
}

android {
    namespace = "io.github.sombreinconnu.playdrop"
    compileSdk = 36
    defaultConfig {
        applicationId = "io.github.sombreinconnu.playdrop"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.2.0"
        ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a") } // tous les téléphones courants
    }
    if (!keys.isEmpty) signingConfigs.create("release") {
        storeFile = rootProject.file(keys.getProperty("storeFile"))
        storePassword = keys.getProperty("password")
        keyAlias = "playdrop"
        keyPassword = keys.getProperty("password")
    }
    buildTypes.getByName("release") { signingConfig = signingConfigs.findByName("release") }
    // Python et ffmpeg sont des programmes : ils doivent être extraits à l'installation
    packaging { jniLibs { useLegacyPackaging = true } }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.7.1")
    val ytdl = "0.18.1"
    implementation("io.github.junkfood02.youtubedl-android:library:$ytdl")
    implementation("io.github.junkfood02.youtubedl-android:ffmpeg:$ytdl")
}
