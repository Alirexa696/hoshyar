#!/usr/bin/env bash
# Builds the re-themed, UNSIGNED APK: work/build/unsigned.apk
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
export WORK="$ROOT/work"
export VERSION_NAME="${VERSION_NAME:-$(tr -d '[:space:]' < "$ROOT/VERSION")}"
export VERSION_CODE="${VERSION_CODE:-1}"
rm -rf "$WORK"; mkdir -p "$WORK/apk2" "$WORK/ex" "$WORK/build"
cp "$ROOT/input/original.apk" "$WORK/apk2/app.apk"
unzip -q -o "$WORK/apk2/app.apk" 'assets/*' 'res/drawable/icon.png' -d "$WORK/ex"
python3 -I "$ROOT/scripts/logo_prep.py"
python3 -I "$ROOT/scripts/theme.py" > /dev/null
python3 -I "$ROOT/scripts/theme2.py"
python3 -I "$ROOT/scripts/pack.py"
echo "OK -> $WORK/build/unsigned.apk (version $VERSION_NAME, code $VERSION_CODE)"
