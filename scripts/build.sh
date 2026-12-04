#!/usr/bin/env bash
set -euo pipefail
DIR="${1:-build/decoded}"
OUT="${2:-build/tiktokmodcloud-m3-unsigned.apk}"
SIGNED="${3:-build/tiktokmodcloud-m3.apk}"
mkdir -p build
echo "[*] Building..."
apktool b "$DIR" -o "$OUT"
if command -v zipalign >/dev/null 2>&1; then
  zipalign -f -p 4 "$OUT" "${OUT%.apk}-aligned.apk"
  mv "${OUT%.apk}-aligned.apk" "$OUT"
fi
if [ -f debug.keystore ]; then
  apksigner sign --ks debug.keystore --ks-pass pass:android --key-pass pass:android --out "$SIGNED" "$OUT"
  echo "[+] Signed: $SIGNED"
else
  echo "[!] No debug.keystore, unsigned: $OUT"
fi
