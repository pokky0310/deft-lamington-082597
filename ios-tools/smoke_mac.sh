#!/usr/bin/env bash
# INTERNAL build-system proof, not a WORLD159 trial or user-installable deliverable.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
OUT="$1"; mkdir -p "$OUT"
TEMP="$(mktemp -d)"; trap 'rm -rf "$TEMP"' EXIT
APP="$TEMP/NativeBuildCheck.app"; mkdir "$APP"
cat > "$TEMP/main.m" <<'OBJC'
#import <UIKit/UIKit.h>
int main(int argc, char *argv[]) { @autoreleasepool { return UIApplicationMain(argc, argv, nil, nil); } }
OBJC
SDK="$(xcrun --sdk iphoneos --show-sdk-path)"
xcodebuild -version
xcrun --sdk iphoneos clang -arch arm64 -miphoneos-version-min=15.0 -isysroot "$SDK" -framework UIKit -framework Foundation "$TEMP/main.m" -o "$APP/NativeBuildCheck"
python3 - "$APP/Info.plist" <<'PY'
import plistlib,sys
with open(sys.argv[1],"wb") as out: plistlib.dump({
"CFBundleIdentifier":"org.transformingworld.internal.buildcheck",
"CFBundleExecutable":"NativeBuildCheck","CFBundleName":"InternalCheck",
"CFBundlePackageType":"APPL","CFBundleVersion":"1","CFBundleShortVersionString":"1.0",
"CFBundleSupportedPlatforms":["iPhoneOS"],"MinimumOSVersion":"15.0"
},out)
PY
bash "$S/package_ipa.sh" "$APP" "$TEMP/internal-check.ipa" smoke
echo 'MACOS_ARM64_IPA_PIPELINE_PASS (internal fixture only; not Unity or iPhone execution)'
