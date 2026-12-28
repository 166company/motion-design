#!/usr/bin/env bash
# Drive qoşması üçün <7 MB versiya (iki keçidli): drive_mp4.sh reel.mp4 cixis.mp4
set -euo pipefail
I=$(realpath "$1"); O=$(realpath -m "$2"); D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$I")
VB=$(python3 -c "print(int(6.55*8e6/$D/1000-168))"); T=$(mktemp -d); cd $T
F="-vf hqdn3d=1.2:1:3:3 -c:v libx264 -preset slow -b:v ${VB}k -maxrate $((VB*3))k -bufsize $((VB*4))k -aq-mode 3 -pix_fmt yuv420p"
ffmpeg -v error -y -i "$I" $F -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i "$I" $F -pass 2 -c:a aac -b:a 160k -movflags +faststart "$O"
S=$(stat -c %s "$O"); echo "$S bayt, ${VB} kbps"; [ $S -lt 6950000 ]
