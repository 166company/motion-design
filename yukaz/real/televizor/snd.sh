python3 audio.py || exit 1
I=$(ffmpeg -hide_banner -nostats -i out/mix_raw.wav -af ebur128=framelog=quiet -f null - 2>&1 | awk '/^ +I:/{print $2}'); G=$(python3 -c "print(round(-14.6-($I),2))")
ffmpeg -v error -y -i out/mix_raw.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=0,aresample=48000" -ar 48000 out/mix.wav; echo gain $G; ffmpeg -hide_banner -nostats -i out/mix.wav -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E "^ +(I|Peak|LRA):"
ffmpeg -v error -y -i out/mix.wav -filter_complex "[0:a]asplit[x][y];[x]showwavespic=s=1600x260:split_channels=0:colors=white[a];[y]showspectrumpic=s=1600x420:legend=0:scale=log[b];[a][b]vstack" -frames:v 1 out/wave.png
