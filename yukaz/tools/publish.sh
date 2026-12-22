#!/usr/bin/env bash
# Hazır paketi reels-drop branch-inə qoyur; Apps Script onu hər saat Drive-a ("Yük.az Reels/<tarix>/") köçürür.
#   yukaz/tools/publish.sh 2026-12-23 video.mp4 cover.jpg caption.txt
set -euo pipefail
D=$1; V=$(realpath "$2"); C=$(realpath "$3"); T=$(realpath "$4")
[[ $D =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "tarix səhvdir"; exit 1; }
# yalnız tam fayl: 1080x1920 video + səs, cover, caption
[ "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$V")" = "1080,1920" ] || { echo "video 1080x1920 deyil"; exit 1; }
[ -n "$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$V")" ] || { echo "səs yoxdur"; exit 1; }
[ -s "$C" ] && grep -q "050 209 62 99" "$T" || { echo "cover və ya caption natamamdır"; exit 1; }
URL=https://github.com/166company/motion-design
TMP=$(mktemp -d); cd "$TMP"; git init -q -b reels-drop; git remote add origin "$URL"
mkdir "$D"; cp "$V" "$D/yukaz_reel_$D.mp4"; cp "$C" "$D/yukaz_cover_$D.jpg"; cp "$T" "$D/yukaz_caption_$D.txt"
printf '# Yük.az gündəlik Reels çıxışı\nHər gün yenidən yazılır. Drive-a Apps Script köçürür.\n' > README.md
git add .; git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "Reels $D"
git push -q -f origin reels-drop
git fetch -q origin reels-drop; git ls-tree -r -l FETCH_HEAD
