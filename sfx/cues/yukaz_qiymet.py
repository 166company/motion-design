"""Sound for YukazQiymet (Yük.az Reels, price up front). Every time comes from yukaz/timeline-qiymet.json.

    python3 -m sfx sfx/cues/yukaz_qiymet.py
"""

from sfx.synth import blip, chime, click, envelope, impact, pad, pop, riser, scratch, whoosh

TIMELINE = "yukaz/timeline-qiymet.json"
OUT = "public/yukaz-qiymet.wav"
TARGET_LUFS = -14.0

# A major: Amaj9 bed, A6/9 after the stamp.
BED_A = [110.0, 220.0, 329.63, 415.30, 493.88]
BED_B = [110.0, 220.0, 329.63, 440.0, 554.37, 739.99]
SCALE = [440.0, 493.88, 554.37, 659.25, 739.99, 880.0, 987.77, 1108.73]


def score(mix, tl):
    s1, s2, s3, s4 = tl["s1"], tl["s2"], tl["s3"], tl["s4"]
    dur = tl["duration"]
    put = mix.put

    stamp = s2["stamp"]
    volume = envelope([(0, 0.4), (1.0, 1), (stamp - 0.5, 1), (stamp - 0.05, 0.3), (stamp + 0.6, 1.1), (dur - 1.0, 1.1), (dur, 0)])
    mix.put_stereo(0, *pad(dur, [(0, BED_A), (stamp, BED_B)], volume=volume), gain=0.03)

    for i, w in enumerate([s1["line1"], s1["line2"]]):
        put(w, whoosh(0.32, 500, 2600, peak=0.45), 0.13, -0.3 + i * 0.3)
        put(w + 0.14, blip(SCALE[i * 2] / 2, dur=0.35, tau=0.09), 0.24)
    put(s1["sub"], blip(SCALE[4], dur=0.4, tau=0.12), 0.08, -0.2)
    put(s1["exit"], whoosh(0.45, 700, 3400, peak=0.4), 0.15)

    # receipt card: slides in, each row ticks, the total counts up
    put(s2["card"], whoosh(0.7, 300, 1600, peak=0.4), 0.15)
    put(s2["card"] + 0.2, scratch(0.5), 0.06)
    for i, r in enumerate(s2["rows"]):
        put(r + 0.25, click(2200 + i * 200), 0.14, 0.35)
        put(r + 0.3, blip(SCALE[i + 1], dur=0.35, tau=0.1), 0.15, 0.35)
    put(s2["total"], pop(600, 320), 0.18)
    steps = 20
    span = s2["countEnd"] - s2["count"]
    for k in range(steps):
        x = (k + 1) / steps
        put(s2["count"] + span * (1 - (1 - x) ** 3) * 0.98, click(3000 + k * 40, 0.025), 0.05, 0.3)
    put(s2["countEnd"], chime([SCALE[3], SCALE[5], SCALE[7]], dur=1.4, tau=0.5), 0.12, 0.3)

    # hero: the stamp
    put(stamp - 1.0, riser(1.0), 0.13)
    put(stamp, impact(), 0.34)
    put(stamp, chime([SCALE[0], SCALE[2], SCALE[3]], dur=2.0, tau=0.7), 0.14)

    put(s2["exit"], whoosh(0.45, 3200, 600, peak=0.5), 0.15)
    for i in range(3):
        put(s3["cube"] + i * 0.12, pop(700 + i * 160, 260 + i * 60), 0.24, [-0.1, -0.3, 0.3][i])
    put(s3["cube"] + 0.55, whoosh(s4["land"] - s3["cube"] - 0.5, 500, 3000, peak=0.7), 0.17, -0.3)
    put(s4["land"], pop(420, 180, dur=0.2), 0.3)
    put(s4["land"], blip(SCALE[0] / 2, dur=0.6, tau=0.2), 0.2)

    for i, w in enumerate([s4["line1"], s4["line2"], s4["line3"]]):
        put(w, whoosh(0.28, 500, 2400, peak=0.45), 0.09, -0.3 + i * 0.3)
        put(w + 0.13, blip(SCALE[i * 2], dur=0.4, tau=0.1), 0.15)
    put(s4["pill"], pop(520, 300, dur=0.2), 0.28)
    put(s4["pill"] + 0.4, whoosh(0.8, 2000, 6000, peak=0.5, q=0.5), 0.05, 0.4)
    put(s4["wa"], blip(SCALE[5], dur=0.4, tau=0.12), 0.08)
    put(s4["footer"], blip(SCALE[7], dur=0.6, tau=0.2), 0.08, 0.2)
