# sheet.sh s1 0,10,20 360 → out/sh_s1.png
IFS=, read -ra A <<< "$2"; I=(); for f in "${A[@]}"; do I+=(-i out/$1_$3/$(printf %04d $f).png); done
ffmpeg -v error -y "${I[@]}" -filter_complex "hstack=inputs=${#A[@]}" -frames:v 1 out/sh_$1.png
