#!/usr/bin/env bash
# Realistik üsul üçün mühit: iş qovluğu /home/claude/real (repo /home/claude/ym-də olmalıdır).
set -e
W=${1:-/home/claude/real}; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p $W/{hdri,tex,out,mus,sfx/p}; cp -n $HERE/*.py $HERE/*.sh $W/; cd $W
pip install --break-system-packages -q bpy==5.3.1 scipy pillow 2>/dev/null
[ -d package/hdri ] || { npm pack @pmndrs/assets@1.7.0 >/dev/null 2>&1; tar xzf pmndrs-assets*.tgz; rm pmndrs-assets*.tgz; }
for h in apartment lobby sunset dawn sky park city; do node -e "const f=require('fs');const m=f.readFileSync('package/hdri/$h.exr.js','utf8').match(/base64,([A-Za-z0-9+\/=]+)/);f.writeFileSync('hdri/$h.exr',Buffer.from(m[1],'base64'))"; done
for p in game-sound-effects sfx-brain-kit @fastmotion/sfx media-cut-workbench-sounds-sfx; do n=$(echo $p | tr '/@' '__'); [ -d sfx/p/$n ] || { mkdir -p sfx/p/$n; (cd sfx/p/$n; npm pack $p >/dev/null 2>&1; tar xzf *.tgz; rm *.tgz); }; done
python3 -c "import bpy;print('blender',bpy.app.version_string)"; ls hdri; find sfx/p -name '*.wav' -o -name '*.mp3' | wc -l
