#!/bin/bash
# Package an ad-hoc signed Frameisle.app into an unsigned DMG and ZIP for
# GitHub Releases. This is the public beta path: no Developer ID, no notarization,
# and no Sparkle feed. The app must already be built by Apps/Mac/Scripts/build.sh.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd -P)"
cd "$ROOT"

usage() {
  cat <<'EOF'
Usage: Scripts/package_unsigned_release.sh [--app PATH] [--output-dir PATH]

Default app: ./Frameisle.app (the Release build deployed by build.sh).
Default output: .build/Unsigned/<version>-<build>/

Produces Frameisle-<version>.dmg, Frameisle-<version>.zip, their SHA-256
files, and release-info.json for the website catalog.
EOF
}

die() {
  echo "error: $*" >&2
  exit 2
}

require_argument() {
  [ "$#" -ge 2 ] || die "missing value for $1"
  [ -n "$2" ] || die "empty value for $1"
}

APP="./Frameisle.app"
OUTPUT_DIR=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --app)
      require_argument "$@"
      APP="$2"
      shift 2
      ;;
    --output-dir)
      require_argument "$@"
      OUTPUT_DIR="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "unknown argument: $1"
      ;;
  esac
done

[ -d "$APP" ] || die "app is missing: $APP"
APP="$(cd "$APP" && pwd -P)"
PLIST="$APP/Contents/Info.plist"
[ -f "$PLIST" ] || die "app has no Info.plist: $PLIST"

BUNDLE_ID="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleIdentifier' "$PLIST")"
VERSION="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$PLIST")"
BUILD="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' "$PLIST")"
[ "$BUNDLE_ID" = "io.github.xlongdev.frameisle" ] || \
  die "unexpected bundle identifier: $BUNDLE_ID"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || \
  die "invalid marketing version: $VERSION"
[[ "$BUILD" =~ ^[0-9]+$ ]] || die "invalid build number: $BUILD"

if [ -z "$OUTPUT_DIR" ]; then
  OUTPUT_DIR="$ROOT/.build/Unsigned/$VERSION-$BUILD"
fi
mkdir -p "$OUTPUT_DIR"
OUTPUT_DIR="$(cd "$OUTPUT_DIR" && pwd -P)"
[ ! -e "$OUTPUT_DIR/Frameisle-$VERSION.dmg" ] || \
  die "release already exists: $OUTPUT_DIR/Frameisle-$VERSION.dmg"
[ ! -e "$OUTPUT_DIR/Frameisle-$VERSION.zip" ] || \
  die "release already exists: $OUTPUT_DIR/Frameisle-$VERSION.zip"

DMG_BACKGROUND="$ROOT/Design/Dmg/dmg-background.png"
DMG_DS_STORE="$ROOT/Design/Dmg/.DS_Store"
VOLUME_ICON_ICNS="$ROOT/Design/Dmg/Frameisle-VolumeIcon.icns"
[ -f "$DMG_BACKGROUND" ] || die "DMG background is missing: $DMG_BACKGROUND"
[ -f "$DMG_DS_STORE" ] || die "DMG Finder layout is missing: $DMG_DS_STORE"
[ -f "$VOLUME_ICON_ICNS" ] || die "DMG volume icon is missing: $VOLUME_ICON_ICNS"
SETFILE="$(xcrun -f SetFile 2>/dev/null || true)"
[ -n "$SETFILE" ] && [ -x "$SETFILE" ] || die "SetFile is required to mark the DMG volume icon"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/frameisle-unsigned.XXXXXX")"
STAGE="$WORK/stage"
mkdir -p "$STAGE"
cleanup() { rm -rf "$WORK"; }
trap cleanup EXIT

echo "==> Staging app, Applications shortcut, and DMG artwork"
ditto --norsrc --noextattr --noqtn "$APP" "$STAGE/Frameisle.app"
ln -s /Applications "$STAGE/Applications"

# The committed DS_Store alias expects this exact hidden filename at the
# volume root. Keeping it unique also avoids Finder's stale background cache
# when the volume name is reused.
cp "$DMG_BACKGROUND" "$STAGE/.frameisle-background.png"
cp "$VOLUME_ICON_ICNS" "$STAGE/.VolumeIcon.icns"
cp "$DMG_DS_STORE" "$STAGE/.DS_Store"

echo "==> Creating styled unsigned disk image"
RW_DMG="$WORK/frameisle-rw.dmg"
MOUNT="$WORK/mount"
mkdir -p "$MOUNT"
hdiutil create \
  -quiet \
  -fs HFS+ \
  -format UDRW \
  -volname "Frameisle" \
  -srcfolder "$STAGE" \
  "$RW_DMG"
hdiutil attach -quiet -nobrowse -noautoopen -mountpoint "$MOUNT" "$RW_DMG"
"$SETFILE" -a C "$MOUNT"

hdiutil detach -quiet "$MOUNT"
hdiutil convert -quiet "$RW_DMG" \
  -format UDZO \
  -imagekey zlib-level=9 \
  -o "$OUTPUT_DIR/Frameisle-$VERSION.dmg"

echo "==> Creating unsigned ZIP"
ditto -c -k --sequesterRsrc --keepParent "$APP" "$OUTPUT_DIR/Frameisle-$VERSION.zip"

echo "==> Computing checksums"
(cd "$OUTPUT_DIR" && shasum -a 256 "Frameisle-$VERSION.dmg" > "Frameisle-$VERSION.dmg.sha256")
(cd "$OUTPUT_DIR" && shasum -a 256 -c "Frameisle-$VERSION.dmg.sha256") >/dev/null
(cd "$OUTPUT_DIR" && shasum -a 256 "Frameisle-$VERSION.zip" > "Frameisle-$VERSION.zip.sha256")
(cd "$OUTPUT_DIR" && shasum -a 256 -c "Frameisle-$VERSION.zip.sha256") >/dev/null

DMG_SHA="$(awk '{print $1}' "$OUTPUT_DIR/Frameisle-$VERSION.dmg.sha256")"
DMG_SIZE="$(wc -c < "$OUTPUT_DIR/Frameisle-$VERSION.dmg" | tr -d ' ')"
cat > "$OUTPUT_DIR/release-info.json" <<JSON
{
  "version": "$VERSION",
  "build": $BUILD,
  "bundleId": "$BUNDLE_ID",
  "dmg": "Frameisle-$VERSION.dmg",
  "zip": "Frameisle-$VERSION.zip",
  "sha256": "$DMG_SHA",
  "sizeBytes": $DMG_SIZE,
  "signed": false,
  "automaticUpdates": false
}
JSON

echo "==> Complete: $OUTPUT_DIR"
cat "$OUTPUT_DIR/release-info.json"
