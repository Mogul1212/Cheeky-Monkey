#!/bin/bash
# Builds "build/Mission Control Labels.app". Run on a Mac: bash build.sh
set -euo pipefail
cd "$(dirname "$0")"

if ! xcrun --find swiftc >/dev/null 2>&1; then
    echo "Apple's command line tools are missing. Install them with: xcode-select --install" >&2
    exit 1
fi

mkdir -p build
xcrun swiftc -swift-version 5 Sources/Matching.swift Tests/main.swift -o build/tests
build/tests

app="build/Mission Control Labels.app"
rm -rf "$app"
mkdir -p "$app/Contents/MacOS"
cp Info.plist "$app/Contents/Info.plist"
xcrun swiftc -O -swift-version 5 -target "$(uname -m)-apple-macos13.0" Sources/*.swift \
    -o "$app/Contents/MacOS/MissionControlLabels"
codesign --force --sign - "$app"
echo "Built: $PWD/$app"
