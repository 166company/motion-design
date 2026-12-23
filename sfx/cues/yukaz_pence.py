"""Foley for yukaz-pence (Seç. Tut. Çatdır.): a claw machine that never drops the prize.

    python3 -m sfx sfx/cues/yukaz_pence.py
"""

from sfx.foley import (air, arcade_button, ball_rustle, claw_close, gear_motor, joystick_ratchet, lock_clunk,
                       metal_rattle, sofa_settle, switch_click, wood_tap, winch, cloth)

TIMELINE = "sims/yukaz-pence/timeline.json"
OUT = "public/yukaz-pence-foley.wav"
TARGET_LUFS = -17.0


def bell(t, t0, t1, ramp=0.15):
    if t < t0 or t > t1:
        return 0.0
    return min(1.0, (t - t0) / ramp, (t1 - t) / ramp)


def score(mix, tl):
    put = mix.put
    # hook: the machine hums, the balls shuffle a little
    put(0.1, ball_rustle(1.2, 40), 0.25, -0.3)

    # Seç: joystick thrown, gantry motor glides
    put(tl["stick"], joystick_ratchet(), 0.5, -0.35)
    g0, g1 = tl["glide"], tl["glideEnd"]
    put(g0, gear_motor(g1 - g0 + 0.1, lambda t: bell(t, 0, g1 - g0)), 0.06, 0.0)
    put(g1 - 0.1, joystick_ratchet(), 0.35, -0.35)

    # Tut: button, drop on the cable, prongs bite, balls shift, winch up
    put(tl["drop"] - 0.2, arcade_button(), 0.5, 0.2)
    d0, d1 = tl["drop"], tl["dropEnd"]
    put(d0, winch(d1 - d0 + 0.1, lambda t: bell(t, 0, d1 - d0)), 0.06, 0.0)
    put(d1 - 0.1, ball_rustle(0.6, 120), 0.35, -0.2)
    put(tl["close"] - 0.05, claw_close(), 0.45, -0.1)
    l0, l1 = tl["lift"], tl["liftEnd"]
    put(l0, winch(l1 - l0 + 0.1, lambda t: bell(t, 0, l1 - l0)), 0.06, 0.0)
    # the slip… and the lock
    put(tl["jiggle"], metal_rattle(tl["hero"] - tl["jiggle"]), 0.4, -0.1)
    put(tl["hero"] - 0.01, lock_clunk(), 0.62, 0.0)

    # Çatdır: carry across, lower, set down, release, lamp, rise
    put(tl["carry"], joystick_ratchet(), 0.35, -0.35)
    c0, c1 = tl["carry"], tl["carryEnd"]
    put(c0, gear_motor(c1 - c0 + 0.1, lambda t: bell(t, 0, c1 - c0)), 0.06, 0.2)
    w0, w1 = tl["lower"], tl["lowerEnd"]
    put(w0, winch(w1 - w0 + 0.1, lambda t: bell(t, 0, w1 - w0)), 0.06, 0.25)
    put(tl["lowerEnd"] - 0.02, sofa_settle(), 0.6, 0.25)
    put(tl["open"], claw_close(), 0.25, 0.25)
    put(tl["lamp"], switch_click(), 0.35, 0.4)
    r0, r1 = tl["rise"], tl["riseEnd"]
    put(r0, winch(r1 - r0 + 0.1, lambda t: bell(t, 0, r1 - r0)), 0.06, 0.25)

    # start button pressed, dive into it
    put(tl["press"], arcade_button(), 0.6, 0.1)
    put(tl["zoom"], air(0.8, 450, 2400, peak=0.85), 0.22, 0.0)
    # finale words: fabric flaps; the phone pill a soft knock
    for i, k in enumerate(("l1", "l2", "l3")):
        put(tl[k], cloth(0.28), 0.18, -0.3 + 0.3 * i)
    put(tl["pill"], wood_tap(392), 0.14, 0.0)
