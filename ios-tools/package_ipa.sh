#!/usr/bin/env bash
# macOS only. Creates an unsigned device IPA. Local AltStore signature is still required.
set -euo pipefail
APP="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
OUT="$2"
MODE="${3:-unity}"
SCRIPT="$(cd "$(dirname "$0")" && pwd)"
[[ "$APP" == *.app && -f "$APP/Info.plist" ]]
[[ "$MODE" == unity || "$MODE" == smoke ]]
EXE="$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$APP/Info.plist")"
[[ "$EXE" != */* && -f "$APP/$EXE" ]]
xcrun lipo -archs "$APP/$EXE" | grep -qw arm64
xcrun vtool -show-build "$APP/$EXE" | grep -Ei 'platform[[:space:]]+IOS([[:space:]]|$)'
if [[ "$MODE" == unity ]]; then
  FW="$APP/Frameworks/UnityFramework.framework/UnityFramework"
  [[ -f "$FW" ]]
  xcrun lipo -archs "$FW" | grep -qw arm64
  xcrun vtool -show-build "$FW" | grep -Ei 'platform[[:space:]]+IOS([[:space:]]|$)'
fi
mkdir -p "$(dirname "$OUT")"
OUT="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"
[[ ! -e "$OUT" ]]
TEMP="$(mktemp -d)"
trap 'rm -rf "$TEMP"' EXIT
mkdir "$TEMP/Payload"
ditto "$APP" "$TEMP/Payload/$(basename "$APP")"
# Any development signature from the source is not trusted. No signing keys or profiles are used.
find "$TEMP/Payload" -name _CodeSignature -type d -prune -exec rm -rf {} +
find "$TEMP/Payload" -name embedded.mobileprovision -type f -delete
ditto -c -k --keepParent "$TEMP/Payload" "$OUT"
if [[ "$MODE" == unity ]]; then
  python3 "$SCRIPT/ipa_tools.py" inspect "$OUT" --unity
else
  python3 "$SCRIPT/ipa_tools.py" inspect "$OUT"
fi
echo "UNSIGNED_DEVICE_IPA_OK: $OUT"
