"""Foley for yukaz-domino (Bir zəng. Domino. Yeni ev.): a chain of growing box dominoes opens a door.

    python3 -m sfx sfx/cues/yukaz_domino.py
"""

from sfx.foley import (air, box_knock, box_slam, brake, cloth, door_creak, engine, latch, switch_click, tires,
                       wood_tap)

TIMELINE = "sims/yukaz-domino/timeline.json"
OUT = "public/yukaz-domino-foley.wav"
TARGET_LUFS = -17.0


def score(mix, tl):
    put = mix.put
    p = tl["push"]
    # the little van rolls in, light on the throttle, and taps the first box
    put(0.0, engine(p + 0.25, lambda t: 1100 + 250 * min(1, t / 0.6) - 500 * max(0, t - p + 0.3), lambda t: 0.35 * min(1, max(0, p + 0.25 - t) / 0.4)), 0.1, -0.5)
    put(0.0, tires(p + 0.2, lambda t: min(1, t / 0.4) * (1 - max(0, t - p + 0.2) / 0.4)), 0.12, -0.5)
    put(p - 0.12, brake(), 0.1, -0.4)
    put(p, wood_tap(880), 0.22, -0.4)
    put(p + 0.01, box_knock(0.15), 0.35, -0.4)
    # each box knocks the next, louder and deeper as they grow
    n = len(tl["taps"])
    for i, t in enumerate(tl["taps"]):
        w = 0.2 + 1.6 * (i + 1) / n
        put(t, box_knock(w), 0.3 + 0.35 * (i + 1) / n, -0.4 + 0.6 * i / n)
    # the orange one hits the door: thump, latch gives, hinge creak, door bangs the inner wall
    h = tl["hero"]
    put(h - 0.01, box_knock(2.0), 0.75, 0.2)
    put(h, latch(), 0.6, 0.25)
    put(h + 0.03, door_creak(0.55, 210), 0.35, 0.3)
    put(h + 0.45, wood_tap(140), 0.5, 0.35)
    put(tl["slam"] - 0.12, box_slam(2.0), 0.8, 0.15)
    # lights on
    put(tl["lamp"] - 0.02, switch_click(), 0.45, 0.4)
    # crane up
    put(tl["crane"], air(1.6, 300, 1600, peak=0.6), 0.2, 0.0)
    # finale words: fabric flaps; the phone pill a soft knock
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k], cloth(0.28), 0.18, -0.3 + 0.3 * i)
    put(tl["pill"], wood_tap(392), 0.14, 0.0)
