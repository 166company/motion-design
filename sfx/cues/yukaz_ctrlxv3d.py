"""Foley for the 3D sim sims/yukaz-ctrlxv (Kəs. Daşı. Yapışdır.). Music (Mixkit) is mixed in afterwards.

    python3 -m sfx sfx/cues/yukaz_ctrlxv3d.py
"""

import math
import random

from sfx.foley import air, brake, cardboard, cloth, engine, key_up, mech_key, mouse_click, tires, wood_tap

TIMELINE = "sims/yukaz-ctrlxv/timeline.json"
OUT = "public/yukaz-ctrlxv3d-foley.wav"
TARGET_LUFS = -17.0

WEIGHT = [0.4, 0.6, 1.2, 0.7, 1.0]   # frame, lamp, sofa, plant, boxes


def score(mix, tl):
    put = mix.put
    dur = tl["duration"]

    # Ctrl + X, Ctrl + V on a mechanical keyboard
    for c, k, r in ((tl["ctrlA"], tl["xA"], tl["releaseA"]), (tl["ctrlB"], tl["vB"], tl["releaseB"])):
        put(c, mech_key(heavy=True), 0.5, -0.15)
        put(k, mech_key(), 0.55, 0.15)
        put(r, key_up(), 0.22, 0.15)
        put(r + 0.05, key_up(), 0.2, -0.15)

    # van: arrives, idles, drives to the new home, idles
    def rpm(t):
        if t < tl["vanIn"]: return 0
        if t < tl["vanStop"]: return 2000 - 1100 * (t - tl["vanIn"]) / (tl["vanStop"] - tl["vanIn"])
        if t < tl["drive"]: return 820
        if t < tl["driveEnd"]:
            k = (t - tl["drive"]) / (tl["driveEnd"] - tl["drive"])
            return 820 + 1500 * math.sin(math.pi * k)
        return 820
    def vol(t):
        if t < tl["vanIn"]: return 0
        if t < tl["vanIn"] + 0.5: return (t - tl["vanIn"]) / 0.5
        if t < tl["zoom"]: return 0.8
        return max(0.0, 0.8 - (t - tl["zoom"]) / 0.6)
    load = lambda t: 0.9 if tl["drive"] < t < tl["driveEnd"] - 0.5 or tl["vanIn"] < t < tl["vanStop"] - 0.4 else 0.3
    eng = engine(dur, rpm, load)
    put(0, [e * vol(k / 48000) for k, e in enumerate(eng)], 0.045, 0.1)
    def speed(t):
        if tl["vanIn"] < t < tl["vanStop"]: return 1 - (t - tl["vanIn"]) / (tl["vanStop"] - tl["vanIn"])
        if tl["drive"] < t < tl["driveEnd"]: return math.sin(math.pi * (t - tl["drive"]) / (tl["driveEnd"] - tl["drive"]))
        return 0
    put(0, tires(dur, speed), 0.04, 0.1)
    put(tl["vanStop"] - 0.4, brake(), 0.09, 0.2)
    put(tl["driveEnd"] - 0.4, brake(), 0.08, 0.2)

    # items lift off, fly into the van, thud in the cargo box
    for i in range(5):
        c0 = tl["cut"] + i * 0.15
        put(c0, air(0.6, 700, 2300, peak=0.4), 0.08, -0.3 + i * 0.15)
        put(c0 + 0.58, cardboard(WEIGHT[i]), 0.3, -0.25)
    # ... and land in the new home
    for i in range(5):
        p0 = tl["paste"] + i * 0.15
        put(p0, air(0.55, 2100, 800, peak=0.5), 0.08, 0.2 - i * 0.1)
        put(p0 + 0.55, wood_tap(random.choice([330, 392, 440, 494, 587])), 0.15, -0.4 + i * 0.2)
        put(p0 + 0.56, cardboard(WEIGHT[i] * 0.6), 0.15, -0.4 + i * 0.2)
    # lamp switch
    put(tl["lamp"], mouse_click(True), 0.25, -0.3)

    # dive into the V key, orange opens
    put(tl["zoom"], air(tl["iris"] - tl["zoom"] + 0.4, 300, 2600, peak=0.85), 0.1)
    put(tl["iris"] + 0.05, cloth(0.7), 0.15)
    put(tl["iris"] + 0.05, mech_key(heavy=True), 0.4)
    for t in (tl["l1"], tl["l2"], tl["l3"]):
        put(t + 0.1, mech_key(heavy=True), 0.32)
    put(tl["pill"], mouse_click(True), 0.3)
