"""Foley for yukaz-terezi (Ağır yük? Lələk kimi.): a wardrobe vs a feather on a brass balance scale.

    python3 -m sfx sfx/cues/yukaz_terezi.py
"""

from sfx.foley import (air, beam_creak, blanket_wrap, brake, brass_settle, cloth, engine, feather_whisper,
                       heavy_on_pan, latch, strap_cinch, tires, van_thud, wood_tap)

TIMELINE = "sims/yukaz-terezi/timeline.json"
OUT = "public/yukaz-terezi-foley.wav"
TARGET_LUFS = -17.0


def score(mix, tl):
    put = mix.put
    # wardrobe drops in and slams the left pan down
    put(tl["drop"], air(0.5, 300, 900, peak=0.6), 0.12, -0.3)
    put(tl["land"] - 0.01, heavy_on_pan(1.0), 0.75, -0.35)
    put(tl["land"] + 0.08, beam_creak(0.7, 120), 0.3, 0.0)
    # packing: blanket up, two ratchet straps
    put(tl["wrap"] - 0.05, blanket_wrap(tl["wrapEnd"] - tl["wrap"] + 0.2), 0.5, -0.3)
    for i, s in enumerate(tl["straps"]):
        put(s - 0.2, strap_cinch(4 + i), 0.35, -0.35)
    # the feather drifts down
    put(tl["feather"], feather_whisper(tl["hero"] - tl["feather"] + 0.1), 0.35, 0.35)
    # hero: it lands, the scale swings level and rings
    put(tl["hero"] - 0.02, cloth(0.18), 0.12, 0.35)
    put(tl["hero"] + 0.04, beam_creak(0.55, 170), 0.3, 0.0)
    put(tl["hero"] + 0.02, brass_settle(), 0.65, 0.1)
    # van reverses in, brakes, doors open
    v0, v1 = tl["vanIn"], tl["vanStop"]
    put(v0, engine(v1 - v0 + 0.6, lambda t: 1300 - 450 * min(1.0, t / (v1 - v0)), lambda t: 0.4), 0.08, 0.6)
    put(v0, tires(v1 - v0, lambda t: max(0.0, 1 - t / (v1 - v0))), 0.1, 0.6)
    put(v1 - 0.06, brake(), 0.3, 0.6)
    put(tl["doors"], latch(), 0.4, 0.5)
    # the bundle floats over, feather-light, and settles in the van
    put(tl["lift"], air(1.1, 500, 1500, peak=0.5), 0.2, 0.0)
    put(tl["load"] - 0.04, van_thud(0.6), 0.5, 0.5)
    put(tl["close"] + 0.25, latch(), 0.5, 0.5)
    # drive off, push into the tick
    d = tl["drive"]
    put(d, engine(1.8, lambda t: 900 + 1700 * min(1.0, t / 1.2), lambda t: 0.8), 0.09, 0.7)
    put(d, tires(1.6, lambda t: min(1.0, t / 1.0)), 0.08, 0.7)
    put(tl["zoom"], air(0.9, 400, 1800, peak=0.8), 0.18, 0.0)
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k], cloth(0.28), 0.18, -0.3 + 0.3 * i)
    put(tl["pill"], wood_tap(392), 0.14, 0.0)
