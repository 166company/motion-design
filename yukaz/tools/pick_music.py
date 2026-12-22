#!/usr/bin/env python3
"""İşlənməmiş trek seçir, yükləyir və zərbəni videonun əsas anına salan başlanğıcı hesablayır.

  python3 yukaz/tools/pick_music.py --hit 2.75 --len 15 [--genre funk,upbeat] [--seed 2026-12-23]
--hit: videoda musiqinin zərbəsi düşməli olan an (saniyə). Çıxış: out/music.mp3 + out/music.json
Kitabxana: reels-library branch-i (Mixkit License, ticari istifadə pulsuz).
"""
import argparse, json, os, random, urllib.request
RAW = "https://raw.githubusercontent.com/166company/motion-design/reels-library/"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser()
ap.add_argument("--hit", type=float, required=True); ap.add_argument("--len", type=float, default=15, dest="length")
ap.add_argument("--genre", default=""); ap.add_argument("--seed", default="")
a = ap.parse_args()
hist = json.load(open(os.path.join(ROOT, "yukaz/history.json")))
used = {h.get("music") for h in hist}; last = [h.get("genre") for h in hist[-2:]]
lib = json.load(urllib.request.urlopen(RAW + "music.json", timeout=60))
fresh = [m for m in lib if m["file"] not in used]
if not fresh:                       # hamısı işlənibsə: ən köhnələr qayıdır, son 60 yox
    recent = {h.get("music") for h in hist[-60:]}; fresh = [m for m in lib if m["file"] not in recent]
want = [g for g in a.genre.split(",") if g]
cand = [m for m in fresh if m["genre"] in want] or [m for m in fresh if m["genre"] not in last] or fresh
rnd = random.Random(a.seed or None); rnd.shuffle(cand)
for m in cand:
    beat = m["beat"]; ok = []
    for s in m["starts"]:
        k = -(-a.hit // beat); st = s + k * beat - a.hit          # st + hit = s + k zərbə
        if st >= 0 and st + a.length + 0.5 <= m["dur"]: ok.append(st)
    if ok: break
else: raise SystemExit("uyğun trek tapılmadı")
os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
urllib.request.urlretrieve(RAW + m["file"], os.path.join(ROOT, "out/music.mp3"))
r = {"music": m["file"], "genre": m["genre"], "bpm": m["bpm"], "start": round(ok[0], 3)}
json.dump(r, open(os.path.join(ROOT, "out/music.json"), "w")); print(json.dumps(r))
