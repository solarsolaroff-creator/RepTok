#!/usr/bin/env bash
set -euo pipefail
DIR="${1:-build/decoded}"
echo "[*] Applying TikTok Soon / M3 mod settings patch to $DIR"
python3 scripts/patch_mod.py "$DIR"
echo "[+] Patch applied"
