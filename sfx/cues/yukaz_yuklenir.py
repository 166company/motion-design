"""Foley for yukaz-yuklenir (Yüklənir… Yolda… Yükləndi!). Music is mixed afterwards (yukaz/tools/mux.sh).

    python3 -m sfx sfx/cues/yukaz_yuklenir.py
"""

import math
import random

from sfx.foley import air, brake, cardboard, engine, latch, passby, switch_click, tape_rip, tires, van_thud, wood_tap

TIMELINE = "sims/yukaz-yuklenir/timeline.json"
OUT = "public/yukaz-yuklenir-foley.wav"
TARGET_LUFS = -17.0

N = 5
WEIGHT = [1.0, 0.5, 1.3, 0.7, 0.4]   # boxes, lamp, sofa, plant, frame
VX0, VX1 = 1.2, 45.6
TREES = [3.5, 8, 12.5, 17, 21.5, 26, 30.5]


def ease_io(x):
    x = min(1, max(0, x))
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def score(mix, tl):
    put = mix.put
    dur = tl["duration"]
    d0, d1 = tl["drive"], tl["driveEnd"]

    # packing: a strip of tape seals the pile as the hook lands
    put(0.35, tape_rip(0.5), 0.22, -0.3)
    put(1.1, tape_rip(0.35), 0.16, -0.2)

    # loading: each item hops (air) and lands in the cargo (cardboard + metal floor)
    for i in range(N):
        t0 = tl["load"] + i * tl["loadStep"]
        put(t0, air(0.6, 600, 2000, peak=0.45), 0.09, -0.5 + i * 0.15)
        put(t0 + 0.58, van_thud(WEIGHT[i]), 0.34, 0.1)

    # engine: idle, pull away, cruise, brake, idle
    def rpm(t):
        if t < d0 - 0.4: return 780
        if t < d0 + 0.6: return 780 + 1700 * (t - d0 + 0.4)
        if t < d1 - 0.8: return 2400
        if t < d1: return 2400 - 1500 * (t - d1 + 0.8) / 0.8
        return 800
    def load(t):
        return 0.95 if d0 - 0.1 < t < d0 + 1.2 else (0.6 if t < d1 - 0.8 and t > d0 else 0.25)
    def vol(t):
        if t < tl["zoom"]: return 0.32 if t < d0 - 0.4 or t > d1 else 1.0
        return max(0.0, 0.32 - (t - tl["zoom"]) / 0.6)
    eng = engine(dur, rpm, load)
    eng = [e * vol(k / 48000) for k, e in enumerate(eng)]
    put(0, eng, 0.05)

    def speed(t):
        h = 0.01
        return min(1, (ease_io((t + h - d0) / (d1 - d0)) - ease_io((t - h - d0) / (d1 - d0))) / (2 * h) * (d1 - d0) / 1.6)
    put(0, tires(dur, speed), 0.05)
    # roadside trees whoosh past
    for x in TREES:
        k = (x + 1.6 - VX0) / (VX1 - VX0)
        lo, hi = 0.0, 1.0
        for _ in range(30):
            m = (lo + hi) / 2
            if ease_io(m) < k: lo = m
            else: hi = m
        t = d0 + lo * (d1 - d0)
        if d0 + 0.3 < t < d1 - 0.3:
            put(t - 0.2, passby(0.45), 0.13, random.uniform(-0.4, 0.4))
    put(d1 - 0.55, brake(), 0.12, 0.1)

    # unloading into the house: air, then a soft wooden settle per item
    for i in range(N):
        u0 = tl["unload"] + i * tl["unloadStep"]
        put(u0, air(0.6, 2100, 900, peak=0.5), 0.08, 0.3 - i * 0.12)
        put(u0 + 0.55, wood_tap(random.choice([294, 330, 392, 440])), 0.1, -0.2)
        put(u0 + 0.56, cardboard(WEIGHT[i] * 0.4), 0.1, -0.2)

    # hero: door latches, lights switch on, badge pops with a cardboard-free knock
    put(tl["hero"] - 0.08, latch(), 0.42, -0.1)
    put(tl["hero"] + 0.02, switch_click(), 0.32, 0.25)
    put(tl["badge"] + 0.05, wood_tap(523), 0.14, 0.0)

    # dive into the door: rising rush
    put(tl["zoom"] + 0.05, air(0.75, 500, 2600, peak=0.85), 0.2, 0.0)
    # finale words: three tape strips, the phone pill a switch click
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k] + 0.05, tape_rip(0.22), 0.14, -0.3 + 0.3 * i)
    put(tl["pill"], switch_click(), 0.28)
