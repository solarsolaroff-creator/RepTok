#!/usr/bin/env bash
set -euo pipefail
DIR="${1:-build/decoded}"
OUT="${2:-build/analysis}"
mkdir -p "$OUT"

echo "[*] Searching for mod-related strings/classes..."
grep -RIl "TikTok.Mod.Cloud\|ModCloud\|mod settings\|Mod Settings\|настройки мода\|plugin settings" "$DIR/smali"* 2>/dev/null | head -200 > "$OUT/mod_files.txt" || true
grep -RIl "TikTok.Mod.Cloud" "$DIR" 2>/dev/null | head -200 > "$OUT/modcloud_refs.txt" || true
grep -RIl "SettingContainerActivity\|NewSettingsFragment\|settings_entry" "$DIR/smali"* 2>/dev/null | head -200 > "$OUT/settings_files.txt" || true

# Extract class names from mod files
python3 - "$OUT" <<'PY'
import os,glob,re,sys
out=sys.argv[1]
mod_files=set()
for name in ['mod_files.txt','modcloud_refs.txt']:
    p=os.path.join(out,name)
    if os.path.exists(p):
        for line in open(p):
            line=line.strip()
            if line: mod_files.add(line)
classes=[]
for f in sorted(mod_files):
    try:
        for line in open(f, errors='ignore'):
            if line.startswith('.class'):
                m=re.search(r'L([^;]+);', line)
                if m: classes.append(m.group(1))
            if line.startswith('.source') or line.startswith('.super'):
                continue
    except: pass
open(os.path.join(out,'mod_classes.txt'),'w').write('\n'.join(sorted(set(classes))))
print(f"mod files: {len(mod_files)} classes: {len(set(classes))}")
PY

# sample strings
python3 - "$OUT" <<'PY'
import os,sys,re
out=sys.argv[1]
hits=[]
for p in open(os.path.join(out,'mod_files.txt')):
    p=p.strip()
    if not p: continue
    try:
        txt=open(p,errors='ignore').read()
    except: continue
    for s in re.findall(r'"([^"]{3,120})"', txt):
        sl=s.lower()
        if any(k in sl for k in ['mod','cloud','setting','plugin','theme','material','monet']):
            hits.append(s)
    if len(hits)>500: break
open(os.path.join(out,'mod_strings.txt'),'w').write('\n'.join(sorted(set(hits))[:500]))
print('strings:', len(set(hits)))
PY

echo "[+] Analysis written to $OUT"
ls -la "$OUT"
