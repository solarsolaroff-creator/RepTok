#!/usr/bin/env bash
set -euo pipefail
DIR="${1:-build/decoded}"
echo "[*] Applying M3 patch to $DIR"
# TODO: add concrete smali/resource patches after decoding.
# Planned:
# - enable Material You / dynamic color theme resources
# - inject mod settings entry into TikTok settings screen
# - restyle mod settings UI to Material 3 components
echo "[!] Patch skeleton only. Needs decoded APK and target smali/resources."
