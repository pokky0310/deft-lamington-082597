#!/usr/bin/env bash
# Build the exported Unity project on a real macOS runner with the iPhone device SDK.
set -euo pipefail
PROJECT="$(cd "$1" && pwd)"
OUT="$2"
SCRIPT="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
[[ -f "$PROJECT/Unity-iPhone.xcodeproj/project.pbxproj" ]]
DERIVED="$(mktemp -d)"
trap 'rm -rf "$DERIVED"' EXIT
# Windows ZIP exporters do not preserve Unix executable mode.
find "$PROJECT" -type f \( -name '*.sh' -o -name 'il2cpp' -o -name 'bee_backend' \) -exec chmod +x {} +
xcodebuild -version
xcodebuild -project "$PROJECT/Unity-iPhone.xcodeproj" -list
xcodebuild -project "$PROJECT/Unity-iPhone.xcodeproj" \
  -scheme Unity-iPhone -configuration Release -sdk iphoneos \
  -destination 'generic/platform=iOS' -derivedDataPath "$DERIVED" \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  ARCHS=arm64 ONLY_ACTIVE_ARCH=NO \
  build | tee "$OUT/xcode-build.log"
shopt -s nullglob
APPS=("$DERIVED/Build/Products/Release-iphoneos/"*.app)
[[ "${#APPS[@]}" == 1 ]] || { echo "Expected one device app; found ${#APPS[@]}"; exit 1; }
APP="${APPS[0]}"
bash "$SCRIPT/package_ipa.sh" "$APP" "$OUT/WORLD159_UNSIGNED.ipa" unity | tee "$OUT/ipa-qa.log"
shasum -a 256 "$OUT/WORLD159_UNSIGNED.ipa" > "$OUT/WORLD159_UNSIGNED.sha256"
