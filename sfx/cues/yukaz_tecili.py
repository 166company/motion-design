"""Sound for YukazTecili (Yük.az Reels, 7/24). Every time comes from yukaz/timeline-tecili.json.

    python3 -m sfx sfx/cues/yukaz_tecili.py
"""

from sfx.synth import blip, chime, click, envelope, impact, pad, pop, riser, scratch, whoosh

TIMELINE = "yukaz/timeline-tecili.json"
OUT = "public/yukaz-tecili.wav"
TARGET_LUFS = -14.0

# E major throughout: Emaj9 bed, resolves to E6/9 on the landing.
BED_A = [82.41, 164.81, 246.94, 311.13, 369.99]
BED_B = [82.41, 164.81, 246.94, 329.63, 415.30, 554.37]
SCALE = [329.63, 369.99, 415.30, 493.88, 554.37, 659.25, 739.99, 830.61]


def score(mix, tl):
    s1, s2, s3, s4 = tl["s1"], tl["s2"], tl["s3"], tl["s4"]
    dur = tl["duration"]
    put = mix.put

    land = s4["land"]
    volume = envelope([(0, 0.4), (1.0, 1), (land - 0.6, 1), (land - 0.1, 0.35), (land + 0.5, 1.15), (dur - 1.0, 1.15), (dur, 0)])
    mix.put_stereo(0, *pad(dur, [(0, BED_A), (land, BED_B)], volume=volume), gain=0.03)

    # scene 1: hook words land
    for i, w in enumerate([s1["line1"], s1["line2"]]):
        put(w, whoosh(0.32, 500, 2600, peak=0.45), 0.13, -0.3 + i * 0.3)
        put(w + 0.14, blip(SCALE[i * 2] / 2, dur=0.35, tau=0.09), 0.24)
    put(s1["sub"], blip(SCALE[4], dur=0.4, tau=0.12), 0.08, -0.2)
    put(s1["exit"], whoosh(0.45, 700, 3400, peak=0.4), 0.15)

    # scene 2: the 24-hour ring sweeps, ticks on each 6-hour mark
    put(s2["ring"], pop(380, 200), 0.24)
    span = s2["sweepEnd"] - s2["sweepStart"]
    for k in range(24):
        tk = s2["sweepStart"] + span * k / 24
        major = k % 6 == 0
        put(tk, click(2600 if major else 3400, 0.03), 0.16 if major else 0.06, -0.5 + k / 24)
    for i, w in enumerate([s2["line1"], s2["line2"]]):
        put(w, whoosh(0.3, 600, 2400, peak=0.45), 0.1, -0.2 + i * 0.4)
        put(w + 0.12, blip(SCALE[3 + i], dur=0.35, tau=0.1), 0.16)
    put(s2["roll"], chime([SCALE[5], SCALE[7], 987.77], dur=1.6, tau=0.55), 0.15, 0.1)
    put(s2["exit"], whoosh(0.45, 3200, 500, peak=0.5), 0.17)

    # scene 3: faces snap together, tape, steps
    for i, f in enumerate(s3["faces"]):
        put(f, pop(700 + i * 160, 260 + i * 60), 0.3, [-0.1, -0.4, 0.4][i])
    put(s3["tape"], scratch(0.7), 0.16, 0.2)
    put(s3["tape"], whoosh(0.7, 1800, 5200, peak=0.6, q=0.5), 0.06, 0.3)
    for i, c in enumerate(s3["chips"]):
        put(c, blip(SCALE[2 + i * 2], dur=0.4, tau=0.11), 0.18, -0.4 + i * 0.1)
        put(c, click(2000 + i * 300), 0.1, -0.4)

    # hero: riser into the cube landing on the logo
    put(s3["exit"] - 0.05, whoosh(land - s3["exit"] + 0.1, 400, 3000, peak=0.7), 0.2, -0.3)
    rise = 1.4
    put(land - rise, riser(rise), 0.14)
    put(land, impact(), 0.34)
    put(land, chime([SCALE[0] * 2, SCALE[2] * 2, SCALE[3] * 2], dur=2.0, tau=0.7), 0.13)

    # finale
    for i, w in enumerate([s4["line1"], s4["line2"], s4["line3"]]):
        put(w, whoosh(0.28, 500, 2400, peak=0.45), 0.09, -0.3 + i * 0.3)
        put(w + 0.13, blip(SCALE[i * 2] , dur=0.4, tau=0.1), 0.15)
    put(s4["pill"], pop(520, 300, dur=0.2), 0.28)
    put(s4["pill"] + 0.4, whoosh(0.8, 2000, 6000, peak=0.5, q=0.5), 0.05, 0.4)
    put(s4["wa"], blip(SCALE[5], dur=0.4, tau=0.12), 0.08)
    put(s4["footer"], blip(SCALE[7], dur=0.6, tau=0.2), 0.08, 0.2)
