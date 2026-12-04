#!/usr/bin/env bash
set -euo pipefail
APK="${1:-tiktokmodcloud-46.4.3.apk}"
OUT="${2:-build/decoded}"
mkdir -p build
echo "[*] Decoding $APK -> $OUT"
apktool d -f "$APK" -o "$OUT"
echo "[+] Done"
