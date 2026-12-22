// Dessine le logo Playdrop (1024×1024) : squircle dégradé corail → violet,
// triangle « play » blanc qui se termine en goutte/flèche vers le bas.
import AppKit

let size: CGFloat = 1024
let img = NSImage(size: NSSize(width: size, height: size))
img.lockFocus()
let ctx = NSGraphicsContext.current!.cgContext

// Fond : marge Apple (~10 %), coins arrondis, dégradé diagonal
let inset: CGFloat = 100
let rect = CGRect(x: inset, y: inset, width: size - 2 * inset, height: size - 2 * inset)
let bg = NSBezierPath(roundedRect: rect, xRadius: 185, yRadius: 185)
NSShadow().apply { s in s.shadowBlurRadius = 30; s.shadowOffset = NSSize(width: 0, height: -12)
    s.shadowColor = NSColor.black.withAlphaComponent(0.35) }
NSColor.black.setFill(); bg.fill()
NSShadow().set()
NSGradient(colors: [NSColor(red: 1.00, green: 0.33, blue: 0.33, alpha: 1),
                    NSColor(red: 0.93, green: 0.20, blue: 0.55, alpha: 1),
                    NSColor(red: 0.45, green: 0.22, blue: 0.95, alpha: 1)])!
    .draw(in: bg, angle: -55)

// Reflet doux en haut
ctx.saveGState(); bg.addClip()
NSGradient(colors: [NSColor.white.withAlphaComponent(0.22), NSColor.white.withAlphaComponent(0)])!
    .draw(in: CGRect(x: inset, y: size / 2, width: rect.width, height: rect.height / 2), angle: -90)
ctx.restoreGState()

// Bouton play (triangle arrondi), légèrement décalé vers le haut
NSColor.white.setFill()
let tri = NSBezierPath()
let cx: CGFloat = 530, cy: CGFloat = 590
tri.move(to: NSPoint(x: cx - 150, y: cy + 175))
tri.line(to: NSPoint(x: cx + 175, y: cy))
tri.line(to: NSPoint(x: cx - 150, y: cy - 175))
tri.close()
tri.lineJoinStyle = .round; tri.lineWidth = 60
NSColor.white.setStroke(); tri.stroke(); tri.fill()

// Flèche de téléchargement sous le play
let bar = NSBezierPath(roundedRect: CGRect(x: 322, y: 250, width: 380, height: 52), xRadius: 26, yRadius: 26)
NSColor.white.withAlphaComponent(0.92).setFill(); bar.fill()

img.unlockFocus()
let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))

extension NSShadow { func apply(_ f: (NSShadow) -> Void) { f(self); set() } }
