"""Foley generators: physical, slightly imperfect sounds (keys, mouse, cardboard, engine, cloth).

Same contract as synth.py: mono floats at SR, reproducible through the module-level random.
They're built to sound recorded rather than synthesized: noise-driven, resonant, never a pure sine.
"""

import math
import random

from .synth import SR, bandnoise


def _lp(x, fc):
    a = 1 - math.exp(-2 * math.pi * fc / SR)
    y, out = 0.0, []
    for s in x:
        y += a * (s - y)
        out.append(y)
    return out


def _hp(x, fc):
    lo = _lp(x, fc)
    return [a - b for a, b in zip(x, lo)]


def mech_key(heavy=False):
    """Mechanical keyboard switch: tactile click, plastic bottom-out thock, faint spring ping."""
    n = int(0.11 * SR)
    click = bandnoise(n, lambda k: 5200, q=0.35)
    thock_f = random.uniform(140, 170) if heavy else random.uniform(190, 240)
    body = bandnoise(n, lambda k: thock_f * 6, q=0.6)
    ping_f = random.uniform(3100, 3600)
    out = []
    for k in range(n):
        tt = k / SR
        s = click[k] * math.exp(-tt / 0.0016) * 1.6
        t2 = tt - 0.006
        if t2 > 0:
            s += body[k] * math.exp(-t2 / 0.012) * (2.2 if heavy else 1.6)
            s += math.sin(2 * math.pi * thock_f * t2) * math.exp(-t2 / 0.02) * 0.55
            s += math.sin(2 * math.pi * ping_f * t2) * math.exp(-t2 / 0.05) * 0.03
        out.append(s)
    return out


def key_up():
    """Key release: a lighter plastic tick."""
    n = int(0.04 * SR)
    nz = bandnoise(n, lambda k: 3800, q=0.5)
    return [nz[k] * math.exp(-k / (0.003 * SR)) * 0.9 for k in range(n)]


def mouse_click(down=True):
    """Mouse button: tiny, dry, two-layer micro-switch click."""
    n = int(0.03 * SR)
    f = 4200 if down else 5200
    nz = bandnoise(n, lambda k: f, q=0.3)
    return [(nz[k] * math.exp(-k / (0.0012 * SR)) * 2.0 + (nz[k - 90] * math.exp(-(k - 90) / (0.001 * SR)) if k > 90 else 0)) for k in range(n)]


def mouse_drag(dur):
    """Mouse sliding across a pad: soft, low-level friction."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 1800 + 600 * math.sin(k / SR * 7), q=0.4)
    return [nz[k] * math.sin(math.pi * k / n) * 0.35 for k in range(n)]


def cardboard(weight=1.0):
    """Cardboard box set down: dull low thump plus papery flap."""
    n = int(0.35 * SR)
    f0 = random.uniform(85, 105) / (0.7 + 0.3 * weight)
    paper = bandnoise(n, lambda k: 1400, q=0.45)
    low = _lp([random.uniform(-1, 1) for _ in range(n)], 260)
    out = []
    for k in range(n):
        tt = k / SR
        s = math.sin(2 * math.pi * f0 * tt) * math.exp(-tt / 0.07) * 0.9 * weight
        s += low[k] * math.exp(-tt / 0.03) * 4.5 * weight
        s += paper[k] * math.exp(-tt / 0.025) * 0.9
        out.append(math.tanh(1.4 * s))
    return out


def wood_tap(freq=520):
    """Hollow wooden knock (an object settling into place). Musical but organic."""
    n = int(0.3 * SR)
    nz = bandnoise(n, lambda k: freq * 2.2, q=0.25)
    out = []
    for k in range(n):
        tt = k / SR
        s = math.sin(2 * math.pi * freq * tt) * math.exp(-tt / 0.045)
        s += 0.35 * math.sin(2 * math.pi * freq * 2.76 * tt) * math.exp(-tt / 0.015)
        s += nz[k] * math.exp(-tt / 0.004) * 0.8
        out.append(s)
    return out


def air(dur, f0=900, f1=2600, peak=0.5):
    """Object flying past: breathy, band-limited air with a little flutter."""
    n = int(dur * SR)
    p = math.log(0.5) / math.log(peak)
    nz = bandnoise(n, lambda k: f0 * (f1 / f0) ** (k / n), q=1.2)
    return [nz[k] * math.sin(math.pi * (k / n) ** p) ** 2 * (0.85 + 0.15 * math.sin(k / SR * 2 * math.pi * 23)) * 1.4 for k in range(n)]


def engine(dur, rpm_at, load_at=lambda t: 0.5):
    """Small diesel van engine. rpm_at(t) and load_at(t) shape it over time (idle ~800 rpm)."""
    n = int(dur * SR)
    ph = 0.0
    raw = []
    rumble = _lp([random.uniform(-1, 1) for _ in range(n)], 180)
    for k in range(n):
        t = k / SR
        rpm = rpm_at(t)
        fire = rpm / 60 * 2  # 4-cylinder four-stroke
        ph += 2 * math.pi * fire / SR
        ld = load_at(t)
        jitter = 1 + 0.04 * math.sin(t * 13.7) + 0.02 * random.uniform(-1, 1)
        pulse = max(0.0, math.sin(ph)) ** (6 - 3 * ld) * jitter
        s = pulse * 1.2 + 0.4 * math.sin(ph * 0.5) + rumble[k] * (2.5 + 3 * ld)
        raw.append(s)
    raw = _lp(raw, 900)
    raw = _hp(raw, 30)
    return [math.tanh(1.3 * s) for s in raw]


def tires(dur, speed_at):
    """Tyre roll on asphalt; speed_at(t) 0..1."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 380 + 500 * speed_at(k / SR), q=0.5)
    return [nz[k] * speed_at(k / SR) * 1.2 for k in range(n)]


def brake():
    """Light brake hiss as a van stops."""
    n = int(0.45 * SR)
    nz = bandnoise(n, lambda k: 3500 - 1200 * k / n, q=0.6)
    return [nz[k] * math.sin(math.pi * k / n) * 0.6 for k in range(n)]


def cloth(dur):
    """Large fabric sheet sweeping across: low flutter whoosh."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 700 + 900 * math.sin(math.pi * k / n), q=0.9)
    return [nz[k] * math.sin(math.pi * k / n) ** 1.5 * (0.7 + 0.3 * math.sin(k / SR * 2 * math.pi * 14)) * 1.5 for k in range(n)]
