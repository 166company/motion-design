"""Foley for YukazCtrlXV (Kəs. Daşı. Yapışdır.). Music is mixed in afterwards (Mixkit track), see yukaz/README.md.

    python3 -m sfx sfx/cues/yukaz_ctrlxv.py
"""

import json
import random

from sfx.foley import air, brake, cardboard, cloth, engine, key_up, mech_key, mouse_click, mouse_drag, tires, wood_tap

TIMELINE = "yukaz/timeline-ctrlxv.json"
OUT = "public/yukaz-ctrlxv-foley.wav"
TARGET_LUFS = -17.0

N_ITEMS = 5
WEIGHT = [0.4, 0.6, 1.2, 0.7, 1.0]   # frame, lamp, sofa, plant, boxes


def score(mix, tl):
    s1, s2, s3, s4, s5 = tl["s1"], tl["s2"], tl["s3"], tl["s4"], tl["s5"]
    put = mix.put

    # cursor: click, drag, release
    put(s1["dragStart"], mouse_click(True), 0.35, 0.2)
    put(s1["dragStart"] + 0.02, mouse_drag(s1["dragEnd"] - s1["dragStart"]), 0.03, 0.3)
    put(s1["dragEnd"], mouse_click(False), 0.3, 0.4)

    # Ctrl + X / Ctrl + V
    for kd in (s2, s4):
        put(kd["ctrl"], mech_key(heavy=True), 0.45, -0.15)
        put(kd["key"], mech_key(), 0.5, 0.15)
        put(kd["release"], key_up(), 0.2, 0.15)
        put(kd["release"] + 0.05, key_up(), 0.18, -0.15)

    # van arrives: engine under load, brakes, then idles through the shot
    dur = tl["duration"]
    def rpm(t):
        a = s2["truckIn"]
        if t < a: return 0
        if t < s2["truckStop"]: return 1900 - 900 * (t - a) / (s2["truckStop"] - a)
        if t < s3["pan"]: return 800
        if t < s3["panEnd"]: return 800 + 1400 * min(1, (t - s3["pan"]) / 0.5) - 1100 * max(0, (t - s3["panEnd"] + 0.5) / 0.5)
        if t < s4["truckOut"]: return 800
        if t < s4["truckOut"] + 0.8: return 800 + 1800 * (t - s4["truckOut"]) / 0.8
        if t < s5["curtain"]: return 1400
        if t < s5["curtainEnd"]: return 2200
        return 1600
    def load(t):
        return 0.9 if (s3["pan"] < t < s3["panEnd"] - 0.4 or s4["truckOut"] < t < s5["curtainEnd"]) else 0.3
    def vol(t):
        if t < s2["truckIn"]: return 0
        if t < s2["truckIn"] + 0.4: return (t - s2["truckIn"]) / 0.4
        if t < s4["truckOut"]: return 0.75
        if t < s4["truckOut"] + 0.6: return 0.75 - 0.6 * (t - s4["truckOut"]) / 0.6
        if t < s5["curtain"]: return 0.15
        if t < s5["curtain"] + 0.45: return 0.15 + 0.85 * (t - s5["curtain"]) / 0.45
        if t < s5["curtainEnd"]: return 1.0
        return max(0.0, 1.0 - (t - s5["curtainEnd"]) / 0.8)
    eng = engine(dur, rpm, load)
    eng = [e * vol(k / 48000) for k, e in enumerate(eng)]
    put(0, eng, 0.045)
    def speed(t):
        if s2["truckIn"] < t < s2["truckStop"]: return 1 - (t - s2["truckIn"]) / (s2["truckStop"] - s2["truckIn"])
        if s3["pan"] < t < s3["panEnd"]: return __import__("math").sin(3.14159 * (t - s3["pan"]) / (s3["panEnd"] - s3["pan"]))
        if s4["truckOut"] < t < s4["truckOut"] + 0.7: return (t - s4["truckOut"]) / 0.7
        if s5["curtain"] < t < s5["curtainEnd"]: return 1
        return 0
    put(0, tires(dur, speed), 0.04)
    put(s2["truckStop"] - 0.35, brake(), 0.09, 0.1)
    put(s3["panEnd"] - 0.35, brake(), 0.08, 0.1)

    # items fly into the van and land with a cardboard thud
    for i in range(N_ITEMS):
        c0 = s2["cut"] + i * 0.14
        put(c0, air(0.55, 700, 2200, peak=0.4), 0.08, -0.4 + i * 0.2)
        put(c0 + 0.52, cardboard(WEIGHT[i]), 0.32, -0.15)
    # ... and out into the new home, each settling with a wooden knock
    for i in range(N_ITEMS):
        p0 = s4["paste"] + i * 0.14
        put(p0, air(0.5, 2000, 800, peak=0.5), 0.08, -0.2 + i * 0.2)
        put(p0 + 0.48, wood_tap(random.choice([330, 392, 440, 494, 587])), 0.16, -0.5 + i * 0.25)
        put(p0 + 0.5, cardboard(WEIGHT[i] * 0.6), 0.16, -0.5 + i * 0.25)

    # orange curtain sweeps across with the van
    put(s5["curtain"] + 0.1, cloth(s5["curtainEnd"] - s5["curtain"]), 0.22, 0.0)
    # finale words: dry typewriter-ish key hits on each verb
    for t in (s5["l1"], s5["l2"], s5["l3"]):
        put(t + 0.1, mech_key(heavy=True), 0.32)
    put(s5["pill"], mouse_click(True), 0.3)
