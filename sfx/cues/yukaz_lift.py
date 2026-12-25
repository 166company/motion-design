"""Foley for yukaz-lift (Bas. Qalx. Yerləş.): a lift platform carries the furniture up to a new flat.

    python3 -m sfx sfx/cues/yukaz_lift.py
"""

from sfx.foley import (air, arcade_button, cloth, gear_motor, lock_clunk, metal_rattle, sofa_settle, switch_click,
                       winch, wood_tap)

TIMELINE = "sims/yukaz-lift/timeline.json"
OUT = "public/yukaz-lift-foley.wav"
TARGET_LUFS = -17.0


def score(mix, tl):
    put = mix.put
    # the up button: plunger thock + microswitch
    put(tl["press"] - 0.01, arcade_button(), 0.5, 0.3)
    # camera pulls back: a soft air move
    put(tl["pull"], air(1.2, 400, 1400, peak=0.5), 0.12, 0.0)
    # lift motor spins up, carries, spins down; the guide shoes tick along the rails
    r0, r1 = tl["rise"], tl["arrive"]
    d = r1 - r0 + 0.5

    def speed(t):
        x = t / (r1 - r0)
        return max(0.0, min(1.0, x * 3.0, (1.08 - x) * 3.2))

    put(r0 - 0.15, winch(d, speed), 0.17, -0.1)
    put(r0 - 0.15, gear_motor(d, lambda t: 0.6 * speed(t)), 0.09, 0.1)
    put(r0 + 0.1, metal_rattle(0.25), 0.12, -0.2)
    # every slab the platform clears: a rush of air
    for i, p in enumerate(tl["passes"]):
        put(p - 0.25, air(0.55, 600, 2200, peak=0.5), 0.5, -0.3 + 0.6 * i)
    # arrival: safety brake clunks in, rails sink into the deck
    put(r1 - 0.02, lock_clunk(), 0.55, 0.0)
    put(tl["rails"], metal_rattle(0.3), 0.16, 0.0)
    put(tl["rails"] + 0.05, air(0.3, 1200, 500, peak=0.4), 0.12, 0.0)
    # lights on in the new flat
    put(tl["hero"] - 0.02, switch_click(), 0.7, 0.35)
    # every piece hops to its own place
    g = tl["glides"]
    put(g[0] + 0.5, sofa_settle(), 0.5, 0.0)
    put(g[1] + 0.52, wood_tap(300), 0.35, -0.4)
    put(g[2] + 0.52, wood_tap(240), 0.32, 0.4)
    put(g[3] + 0.52, wood_tap(520), 0.3, 0.3)
    for i, t in enumerate(g):
        put(t, cloth(0.25), 0.08, -0.3 + 0.2 * i)
    # rug rolls out
    put(tl["rug"], cloth(0.55), 0.3, -0.2)
    put(tl["push"], air(1.8, 300, 1100, peak=0.6), 0.14, 0.0)
    # finale words: fabric flaps; the phone pill a soft knock
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k], cloth(0.28), 0.18, -0.3 + 0.3 * i)
    put(tl["pill"], wood_tap(392), 0.14, 0.0)
