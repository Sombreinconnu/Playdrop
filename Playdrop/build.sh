#!/bin/zsh
# Compile Playdrop.app (icône + binaire + Info.plist). Usage : ./build.sh
set -e
cd "$(dirname "$0")"
APP=Playdrop.app
rm -rf $APP Playdrop.iconset
mkdir -p $APP/Contents/{MacOS,Resources} Playdrop.iconset
[ -f logo.png ] || swift icon.swift logo.png
for s in 16 32 128 256 512; do
  sips -z $s $s logo.png --out Playdrop.iconset/icon_${s}x${s}.png >/dev/null
  sips -z $((s*2)) $((s*2)) logo.png --out Playdrop.iconset/icon_${s}x${s}@2x.png >/dev/null
done
iconutil -c icns Playdrop.iconset -o $APP/Contents/Resources/AppIcon.icns
rm -rf Playdrop.iconset
swiftc -O -parse-as-library main.swift -o $APP/Contents/MacOS/Playdrop
cat > $APP/Contents/Info.plist <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>Playdrop</string>
  <key>CFBundleDisplayName</key><string>Playdrop</string>
  <key>CFBundleIdentifier</key><string>local.playdrop.app</string>
  <key>CFBundleExecutable</key><string>Playdrop</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.1.0</string>
  <key>CFBundleVersion</key><string>2</string>
  <key>LSMinimumSystemVersion</key><string>14.0</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>CFBundleDevelopmentRegion</key><string>fr</string>
  <key>NSHumanReadableCopyright</key><string>© 2026 Ahmed Ali Mihimed</string>
</dict></plist>
PLIST
codesign --force --deep -s - $APP
echo "OK → $(pwd)/$APP"
