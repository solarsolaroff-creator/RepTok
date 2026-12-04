#!/usr/bin/env bash
set -euo pipefail
APK="${1:-tiktokmodcloud-46.4.3.apk}"
OUT="${2:-build/decoded}"
mkdir -p build
echo "[*] Decoding $APK -> $OUT (resources kept raw to avoid aapt2 breakage)"
apktool d -f -r "$APK" -o "$OUT"
echo "[+] Done"
