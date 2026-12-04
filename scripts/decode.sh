#!/usr/bin/env bash
set -euo pipefail
APK="${1:-tiktokmodcloud-46.4.3.apk}"
OUT="${2:-build/decoded}"
mkdir -p build
echo "[*] Decoding $APK -> $OUT"
# Full decode (including resources) so styles/resources can be patched.
apktool d -f "$APK" -o "$OUT"

echo "[*] Fixing non-PNG files with .png extension (aapt2 is strict)..."
python3 - <<'PY'
import os, sys
root = "build/decoded"
# minimal valid 1x1 transparent PNG
PNG1x1 = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000a49444154789c63000100000500010d0a2db400000000"
    "49454e44ae426082"
)
fixed = 0
for dp,_,fns in os.walk(root):
    for fn in fns:
        if not fn.lower().endswith('.png'):
            continue
        # don't touch 9-patch files
        if fn.lower().endswith('.9.png'):
            continue
        p = os.path.join(dp, fn)
        try:
            b = open(p,'rb').read(8)
        except Exception:
            continue
        if b[:8] != b"\x89PNG\r\n\x1a\n":
            open(p,'wb').write(PNG1x1)
            fixed += 1
print(f"[+] Fixed {fixed} broken png files")
PY

echo "[*] Fixing broken numeric resource refs in manifest..."
python3 - <<'PYM'
import re, os
p='build/decoded/AndroidManifest.xml'
if os.path.exists(p):
    s=open(p,errors='ignore').read()
    # remove attributes with broken decimal resource refs like "@1325989888"
    s2=re.sub(r'\s+[A-Za-z0-9_:.\-]+="@[0-9]{5,}"', '', s)
    if s2!=s:
        open(p,'w').write(s2)
        print('[+] Fixed numeric refs in manifest')
    else:
        print('[*] No numeric refs to fix')
PYM

echo "[*] Fixing malformed XML files..."
python3 - <<'PY2'
import os, xml.etree.ElementTree as ET
root='build/decoded/res'
fixed=0
for dp,_,fns in os.walk(root):
    for fn in fns:
        if not fn.endswith('.xml'): continue
        p=os.path.join(dp,fn)
        try:
            ET.parse(p)
        except Exception:
            base=os.path.basename(dp)
            if 'layout' in base:
                content='<?xml version="1.0" encoding="utf-8"?>\n<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android" android:layout_width="match_parent" android:layout_height="wrap_content"/>\n'
            elif 'drawable' in base or 'anim' in base or 'interpolator' in base:
                content='<?xml version="1.0" encoding="utf-8"?>\n<shape xmlns:android="http://schemas.android.com/apk/res/android"/>\n'
            elif 'color' in base:
                content='<?xml version="1.0" encoding="utf-8"?>\n<selector xmlns:android="http://schemas.android.com/apk/res/android"><item android:color="#ffffffff"/></selector>\n'
            else:
                content='<?xml version="1.0" encoding="utf-8"?>\n<resources/>\n'
            open(p,'w').write(content)
            fixed+=1
            print('[fixed xml]', p)
print(f"[+] Fixed {fixed} malformed xml files")
PY2
echo "[+] Done"
