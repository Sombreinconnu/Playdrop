// Playdrop — télécharge une playlist YouTube entière à la résolution choisie.
// Auteur : Ahmed Ali Mihimed — https://github.com/Sombreinconnu/Playdrop
// Interface SwiftUI au-dessus de yt-dlp + ffmpeg.
import SwiftUI
import AppKit

let resolutions: [(label: String, height: Int?)] = [
    ("Meilleure disponible", nil), ("4K (2160p)", 2160), ("1440p", 1440),
    ("1080p", 1080), ("720p", 720), ("480p", 480), ("360p", 360),
]

/// Cherche un exécutable : une app lancée depuis le Finder n'hérite pas du PATH du terminal.
func findTool(_ name: String) -> String? {
    let home = NSHomeDirectory()
    let dirs = ["/opt/homebrew/bin", "/usr/local/bin", "\(home)/.local/bin", "/usr/bin",
                "\(home)/Library/Python/3.13/bin", "\(home)/Library/Python/3.12/bin"]
    return dirs.map { "\($0)/\(name)" }.first { FileManager.default.isExecutableFile(atPath: $0) }
}

/// Format yt-dlp : meilleure vidéo ≤ hauteur + meilleur audio, sinon meilleur fichier combiné ≤ hauteur.
func formatSelector(height: Int?) -> String {
    guard let h = height else { return "bv*+ba/b" }
    return "bv*[height<=\(h)]+ba/b[height<=\(h)]/b"
}

@MainActor
final class Downloader: ObservableObject {
    @Published var url = ""
    @Published var resolutionIndex = 3 // 1080p
    @Published var folder = FileManager.default.urls(for: .moviesDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("Playdrop")
    @Published var running = false
    @Published var itemText = ""
    @Published var progress = 0.0
    @Published var log = ""
    private var process: Process?

    func start() {
        let link = url.trimmingCharacters(in: .whitespacesAndNewlines)
        guard link.hasPrefix("http"), link.contains("youtu") else {
            log = "⚠️ Colle un lien YouTube valide (playlist ou vidéo).\n"; return
        }
        guard let ytdlp = findTool("yt-dlp") else {
            log = "⚠️ yt-dlp introuvable. Installe-le dans le Terminal :  brew install yt-dlp\n"; return
        }
        guard let ffmpeg = findTool("ffmpeg") else {
            log = "⚠️ ffmpeg introuvable. Installe-le dans le Terminal :  brew install ffmpeg\n"; return
        }
        try? FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)

        let p = Process()
        p.executableURL = URL(fileURLWithPath: ytdlp)
        p.arguments = [
            "--yes-playlist", "--ignore-errors", "--newline", "--no-overwrites",
            "-f", formatSelector(height: resolutions[resolutionIndex].height),
            // à résolution égale, préférer H.264 + AAC (lus partout, QuickTime compris)
            "-S", "res,vcodec:avc,acodec:m4a",
            "--merge-output-format", "mp4",
            "--ffmpeg-location", ffmpeg,
            // mémoire des vidéos déjà prises : une playlist qui grandit ne télécharge que les nouvelles
            "--download-archive", folder.appendingPathComponent("videos-deja-telechargees.txt").path,
            "-P", folder.path,
            "-o", "%(playlist_title,title)s/%(playlist_index&{:03d} - |)s%(title)s.%(ext)s",
            link,
        ]
        let pipe = Pipe()
        p.standardOutput = pipe
        p.standardError = pipe
        pipe.fileHandleForReading.readabilityHandler = { [weak self] h in
            let data = h.availableData
            guard !data.isEmpty, let text = String(data: data, encoding: .utf8) else { return }
            Task { @MainActor in self?.consume(text) }
        }
        p.terminationHandler = { [weak self] proc in
            Task { @MainActor in
                pipe.fileHandleForReading.readabilityHandler = nil
                self?.running = false
                self?.process = nil
                let ok = proc.terminationStatus == 0
                self?.log += ok ? "\n✅ Terminé.\n" : "\n⏹ Arrêté (code \(proc.terminationStatus)). Les vidéos indisponibles sont ignorées.\n"
                if ok { self?.progress = 1 }
            }
        }
        log = "▶︎ Téléchargement vers \(folder.path)\n"
        progress = 0; itemText = ""
        do { try p.run(); process = p; running = true }
        catch { log += "⚠️ Impossible de lancer yt-dlp : \(error.localizedDescription)\n" }
    }

    func stop() { process?.interrupt() }

    private func consume(_ text: String) {
        for line in text.split(whereSeparator: \.isNewline) {
            let s = String(line)
            if let r = s.range(of: #"Downloading item (\d+) of (\d+)"#, options: .regularExpression) {
                itemText = "Vidéo " + s[r].replacingOccurrences(of: "Downloading item ", with: "")
                    .replacingOccurrences(of: " of ", with: " sur ")
            }
            if s.hasPrefix("[download]"),
               let r = s.range(of: #"\d+(\.\d+)?%"#, options: .regularExpression),
               let v = Double(s[r].dropLast()) {
                progress = v / 100
                continue // pas de spam des lignes de progression dans le journal
            }
            log += s + "\n"
        }
        if log.count > 60_000 { log = String(log.suffix(40_000)) }
    }

    func chooseFolder() {
        let panel = NSOpenPanel()
        panel.canChooseDirectories = true
        panel.canChooseFiles = false
        panel.canCreateDirectories = true
        panel.prompt = "Choisir"
        if panel.runModal() == .OK, let u = panel.url { folder = u }
    }
}

struct ContentView: View {
    @StateObject private var d = Downloader()

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack(spacing: 10) {
                Image(nsImage: NSApp.applicationIconImage).resizable().frame(width: 44, height: 44)
                VStack(alignment: .leading, spacing: 2) {
                    Text("Playdrop").font(.title2.bold())
                    Text("Colle le lien d'une playlist YouTube, choisis la qualité, c'est parti.")
                        .font(.callout).foregroundStyle(.secondary)
                }
            }

            HStack {
                TextField("https://www.youtube.com/playlist?list=…", text: $d.url)
                    .textFieldStyle(.roundedBorder)
                    .onSubmit { if !d.running { d.start() } }
                Button("Coller") {
                    if let s = NSPasteboard.general.string(forType: .string) { d.url = s }
                }
            }

            HStack {
                Picker("Résolution max", selection: $d.resolutionIndex) {
                    ForEach(resolutions.indices, id: \.self) { Text(resolutions[$0].label).tag($0) }
                }
                .frame(width: 280)
                Spacer()
            }

            HStack {
                Text("Dossier :").foregroundStyle(.secondary)
                Text(d.folder.path).lineLimit(1).truncationMode(.middle)
                Spacer()
                Button("Changer…") { d.chooseFolder() }
                Button("Ouvrir") { NSWorkspace.shared.open(d.folder) }
            }

            HStack {
                if d.running {
                    Button(role: .destructive) { d.stop() } label: { Label("Arrêter", systemImage: "stop.fill") }
                } else {
                    Button { d.start() } label: { Label("Télécharger la playlist", systemImage: "arrow.down.circle.fill") }
                        .keyboardShortcut(.defaultAction)
                }
                Text(d.itemText).foregroundStyle(.secondary).monospacedDigit()
                Spacer()
            }
            .controlSize(.large)

            ProgressView(value: d.progress)

            ScrollViewReader { proxy in
                ScrollView {
                    Text(d.log).font(.system(.caption, design: .monospaced))
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .textSelection(.enabled)
                    Color.clear.frame(height: 1).id("end")
                }
                .padding(8)
                .background(.quaternary.opacity(0.4), in: RoundedRectangle(cornerRadius: 8))
                .onChange(of: d.log) { proxy.scrollTo("end") }
            }

            Link("Auteur : Ahmed Ali Mihimed  ·  github.com/Sombreinconnu/Playdrop",
                 destination: URL(string: "https://github.com/Sombreinconnu/Playdrop")!)
                .font(.caption).foregroundStyle(.secondary)
        }
        .padding(20)
        .frame(minWidth: 620, minHeight: 480)
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

@main
struct PlaydropApp: App {
    @NSApplicationDelegateAdaptor(AppDelegate.self) var delegate
    var body: some Scene {
        WindowGroup("Playdrop") { ContentView() }
            .windowResizability(.contentMinSize)
    }
}
