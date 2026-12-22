#!/usr/bin/env bash
# Foley + musiqi (foley altında yumşaq enir) + video → son mp4, təxminən −14 LUFS, true peak < −1 dBFS.
#   yukaz/tools/mux.sh out/sims/silent.mp4 public/foley.wav out/reel.mp4      (out/music.mp3 və out/music.json pick_music.py-dən)
set -euo pipefail
V=$1; F=$2; O=$3
S=$(python3 -c "import json;print(json.load(open('out/music.json'))['start'])")
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
FO=$(python3 -c "print(max(0,$D-1.4))")
ffmpeg -loglevel error -y -ss "$S" -t "$D" -i out/music.mp3 -i "$F" -filter_complex "[0:a]aresample=48000,loudnorm=I=-22:TP=-3,aresample=48000,afade=t=in:d=0.3,afade=t=out:st=$FO:d=1.4[m];[1:a]volume=8dB,asplit[f][k];[m][k]sidechaincompress=threshold=0.05:ratio=3:attack=6:release=200[md];[md][f]amix=inputs=2:normalize=0,alimiter=limit=0.5:attack=2:release=60:level=false,loudnorm=I=-13.5:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.72:attack=1:release=50:level=false,aresample=48000[o]" -map "[o]" -t "$D" out/mix.wav
ffmpeg -loglevel error -y -i "$V" -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart -t "$D" "$O"
ffmpeg -hide_banner -nostats -i "$O" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +(I|Peak):"
ffprobe -v error -show_entries stream=codec_type,width,height,r_frame_rate:format=duration -of csv=p=0 "$O"
