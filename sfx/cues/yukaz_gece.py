"""Foley for yukaz-gece (Gecə də, gündüz də.): a giant light switch turns a toy street from day to night.

    python3 -m sfx sfx/cues/yukaz_gece.py
"""

from sfx.foley import (air, big_rocker, box_knock, brake, cardboard, cloth, crickets, engine, lamp_on, latch,
                       tires, van_thud, wood_tap)

TIMELINE = "sims/yukaz-gece/timeline.json"
OUT = "public/yukaz-gece-foley.wav"
TARGET_LUFS = -17.0


def score(mix, tl):
    put = mix.put
    hd = tl["hopDur"]
    # van doors swing open, boxes hop from the old house into the van
    put(0.3, latch(), 0.3, -0.2)
    for i, h in enumerate(tl["hops"]):
        put(h - 0.05, cardboard(0.6), 0.35, -0.5)
        put(h, air(hd, 500, 1300, peak=0.5), 0.14, -0.3)
        put(h + hd - 0.03, van_thud(0.6 + 0.15 * i), 0.45, -0.1)
    put(tl["close"] + 0.22, latch(), 0.5, -0.1)
    # drive across the street
    d, s = tl["drive"], tl["vanStop"]
    put(d - 0.35, engine(s - d + 0.8, lambda t: 850 + 900 * min(1.0, t / 1.2) * (1 if t < (s - d) * 0.7 else 0.6), lambda t: 0.6), 0.04, 0.0)
    put(d, tires(s - d, lambda t: min(1.0, t / 0.8) * max(0.0, min(1.0, (s - d - t) / 0.6))), 0.05, 0.2)
    put(s - 0.08, brake(), 0.3, 0.5)
    # hero: the switch snaps to night, lamps strike one by one, crickets come in
    put(tl["hero"] - 0.03, big_rocker(1.0), 1.2, 0.0)
    put(tl["hero"] + 0.05, air(0.8, 300, 900, peak=0.2), 0.16, 0.0)
    for i, t0 in enumerate(tl["lamps"]):
        put(t0, lamp_on(), 0.28, -0.4 + 0.4 * i)
    put(tl["hero"] + 0.4, crickets(tl["dawn"] - tl["hero"] + 0.2), 0.09, 0.3)
    # unload into the new house
    put(tl["doors"], latch(), 0.35, 0.5)
    for i, u in enumerate(tl["unhops"]):
        put(u, air(hd, 600, 1400, peak=0.5), 0.12, 0.4)
        put(u + hd - 0.04, box_knock(0.5 + 0.2 * i), 0.4, 0.2)
    put(tl["lit"], lamp_on(), 0.25, 0.2)
    # dawn: the switch flips back
    put(tl["dawn"] - 0.03, big_rocker(0.8), 0.75, 0.0)
    put(tl["zoom"], air(0.9, 400, 1800, peak=0.8), 0.18, 0.0)
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k], cloth(0.28), 0.18, -0.3 + 0.3 * i)
    put(tl["pill"], wood_tap(392), 0.14, 0.0)
