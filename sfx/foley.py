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


def tape_rip(dur=0.45):
    """Packing tape pulled off the roll: stick-slip crackle over a gritty band of noise."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 2600 + 900 * math.sin(k / SR * 9), q=0.5)
    out = []
    crack = 0.0
    for k in range(n):
        if random.random() < 0.012:
            crack = random.uniform(0.6, 1.4)
        crack *= 0.985
        env = math.sin(math.pi * k / n) ** 0.6
        out.append(nz[k] * env * (0.5 + crack) * 1.3)
    return out


def van_thud(weight=1.0):
    """Load landing on a van's cargo floor: cardboard thump plus a hollow sheet-metal boom."""
    n = int(0.6 * SR)
    box = cardboard(weight)
    f = random.uniform(62, 74)
    pan_ring = bandnoise(n, lambda k: 420, q=0.18)
    out = []
    for k in range(n):
        tt = k / SR
        s = box[k] * 0.8 if k < len(box) else 0.0
        s += math.sin(2 * math.pi * f * tt + 0.3 * math.sin(2 * math.pi * 3 * tt)) * math.exp(-tt / 0.16) * 0.7 * weight
        s += pan_ring[k] * math.exp(-tt / 0.09) * 0.5
        out.append(math.tanh(1.2 * s))
    return out


def latch():
    """Front door closing: soft wooden thump, then a metal latch tongue snapping home."""
    n = int(0.4 * SR)
    wood = wood_tap(170)
    clk = bandnoise(n, lambda k: 5200, q=0.35)
    out = []
    for k in range(n):
        tt = k / SR
        s = (wood[k] if k < len(wood) else 0.0) * 0.9
        t2 = tt - 0.07
        if t2 > 0:
            s += clk[k] * math.exp(-t2 / 0.0018) * 1.5
            s += math.sin(2 * math.pi * 2350 * t2) * math.exp(-t2 / 0.03) * 0.12
        t3 = tt - 0.095
        if t3 > 0:
            s += clk[k] * math.exp(-t3 / 0.0012) * 0.8
        out.append(s)
    return out


def switch_click():
    """Wall light switch: a two-stage rocker clack, dry and close."""
    n = int(0.06 * SR)
    nz = bandnoise(n, lambda k: 3000, q=0.45)
    out = []
    for k in range(n):
        tt = k / SR
        s = nz[k] * math.exp(-tt / 0.0015) * 1.6
        if tt > 0.012:
            s += nz[k] * math.exp(-(tt - 0.012) / 0.002) * 1.1
        out.append(s)
    return out


def passby(dur=0.5):
    """Car passing a roadside tree: short doppler-ish rush of air through leaves."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 1800 - 1100 * k / n, q=0.7)
    leaf = bandnoise(n, lambda k: 6000, q=0.6)
    return [(nz[k] + 0.25 * leaf[k]) * math.sin(math.pi * k / n) ** 2 for k in range(n)]


# ---------- claw machine (yukaz-pence) ----------

def _metal_ring(n, freqs, decay, amp=1.0):
    """Inharmonic struck-metal partials excited by a noise burst (sounds like a small steel part)."""
    exc = bandnoise(n, lambda k: 6000, q=0.4)
    out = []
    for k in range(n):
        tt = k / SR
        s = exc[k] * math.exp(-tt / 0.0015) * 1.2
        for i, f in enumerate(freqs):
            s += math.sin(2 * math.pi * f * tt + i) * math.exp(-tt / (decay / (1 + 0.6 * i))) * (0.25 / (1 + i * 0.5))
        out.append(s * amp)
    return out


def joystick_ratchet():
    """Arcade joystick thrown to the side: microswitch snap plus a rubbery boot rub."""
    n = int(0.12 * SR)
    snap = bandnoise(n, lambda k: 3600, q=0.35)
    rub = bandnoise(n, lambda k: 700, q=0.8)
    out = []
    for k in range(n):
        tt = k / SR
        s = snap[k] * math.exp(-tt / 0.0014) * 1.8
        if tt > 0.004:
            s += snap[k] * math.exp(-(tt - 0.004) / 0.001) * 0.9
        s += rub[k] * math.sin(math.pi * k / n) * 0.35
        out.append(s)
    return out


def gear_motor(dur, speed_at):
    """Small geared DC motor driving a gantry: brushy noise, gear-tooth flutter, belt rumble. speed_at(t) 0..1."""
    n = int(dur * SR)
    brush = bandnoise(n, lambda k: 1500 + 1600 * speed_at(k / SR), q=0.55)
    rum = _lp([random.uniform(-1, 1) for _ in range(n)], 220)
    ph = 0.0
    out = []
    for k in range(n):
        v = speed_at(k / SR)
        ph += 2 * math.pi * (38 + 70 * v) / SR
        teeth = 0.6 + 0.4 * max(0.0, math.sin(ph)) ** 3
        out.append((brush[k] * teeth * 0.9 + rum[k] * 3.0) * v)
    return out


def winch(dur, speed_at):
    """Cable reel paying out / winding in: motor whine plus the faint tick of the spool."""
    n = int(dur * SR)
    base = gear_motor(dur, speed_at)
    tick = bandnoise(n, lambda k: 4200, q=0.4)
    out = []
    period = int(0.045 * SR)
    for k in range(n):
        v = speed_at(k / SR)
        p = k % period
        s = base[k] * 0.9 + tick[k] * math.exp(-p / (0.002 * SR)) * 0.5 * v
        out.append(s)
    return out


def claw_close():
    """Steel prongs snapping shut: four slightly staggered metal clinks over a pneumatic hiss."""
    n = int(0.45 * SR)
    out = [0.0] * n
    hiss = bandnoise(n, lambda k: 5000 - 2000 * k / n, q=0.7)
    for k in range(int(0.12 * SR)):
        out[k] += hiss[k] * math.sin(math.pi * k / (0.12 * SR)) * 0.3
    for j in range(4):
        off = int((0.07 + j * 0.011 + random.uniform(0, 0.004)) * SR)
        ring = _metal_ring(n - off, [random.uniform(2100, 2600) * (1 + j * 0.07), 3870 + j * 90, 5420], 0.05, 0.9)
        for k, s in enumerate(ring):
            out[off + k] += s
    return out


def metal_rattle(dur):
    """Claw shaking on its cable: irregular small steel knocks and a chain jingle."""
    n = int(dur * SR)
    out = [0.0] * n
    t = 0.0
    while t < dur - 0.08:
        off = int(t * SR)
        ring = _metal_ring(int(0.08 * SR), [random.uniform(2800, 3600), random.uniform(4600, 5400)], 0.018, random.uniform(0.4, 0.9))
        for k, s in enumerate(ring):
            if off + k < n:
                out[off + k] += s
        t += random.uniform(0.025, 0.06)
    return out


def lock_clunk():
    """Hero lock: heavy solenoid clunk, a steel latch and a short metallic ring-out."""
    n = int(0.6 * SR)
    body = _lp([random.uniform(-1, 1) for _ in range(n)], 300)
    ring = _metal_ring(n, [1180, 2730, 4410], 0.16, 0.8)
    out = []
    for k in range(n):
        tt = k / SR
        s = body[k] * math.exp(-tt / 0.03) * 6.0
        s += math.sin(2 * math.pi * 92 * tt) * math.exp(-tt / 0.06) * 0.8
        if k > int(0.012 * SR):
            s += ring[k - int(0.012 * SR)]
        out.append(math.tanh(1.3 * s))
    return out


def ball_rustle(dur, density=90):
    """Plastic pit balls shifting: many tiny hollow plastic knocks."""
    n = int(dur * SR)
    out = [0.0] * n
    for _ in range(int(density * dur)):
        off = random.randrange(0, max(1, n - int(0.03 * SR)))
        f = random.uniform(900, 1800)
        nz = bandnoise(int(0.03 * SR), lambda k: f * 2, q=0.3)
        env_pos = math.sin(math.pi * off / n)
        a = random.uniform(0.2, 0.6) * env_pos
        for k in range(len(nz)):
            tt = k / SR
            out[off + k] += (math.sin(2 * math.pi * f * tt) * math.exp(-tt / 0.006) * 0.6 + nz[k] * math.exp(-tt / 0.002)) * a
    return out


def arcade_button():
    """Big arcade push button: plastic plunger thock, microswitch click, spring return."""
    n = int(0.25 * SR)
    sw = bandnoise(n, lambda k: 4600, q=0.35)
    body = bandnoise(n, lambda k: 900, q=0.5)
    out = []
    for k in range(n):
        tt = k / SR
        s = body[k] * math.exp(-tt / 0.012) * 2.4 + math.sin(2 * math.pi * 210 * tt) * math.exp(-tt / 0.025) * 0.6
        if tt > 0.008:
            s += sw[k] * math.exp(-(tt - 0.008) / 0.0012) * 1.6
        if tt > 0.13:
            s += sw[k] * math.exp(-(tt - 0.13) / 0.001) * 0.7 + body[k] * math.exp(-(tt - 0.13) / 0.008) * 0.8
        out.append(s)
    return out


def sofa_settle():
    """Upholstered piece set down: padded low thump, fabric puff, legs tapping the floor."""
    n = int(0.5 * SR)
    low = _lp([random.uniform(-1, 1) for _ in range(n)], 180)
    puff = bandnoise(n, lambda k: 900, q=0.9)
    tap = wood_tap(360)
    out = []
    for k in range(n):
        tt = k / SR
        s = low[k] * math.exp(-tt / 0.05) * 6.0 + math.sin(2 * math.pi * 74 * tt) * math.exp(-tt / 0.08) * 0.7
        s += puff[k] * math.sin(math.pi * min(1, tt / 0.18)) * math.exp(-tt / 0.12) * 0.5
        if k < len(tap):
            s += tap[k] * 0.25
        out.append(math.tanh(1.2 * s))
    return out


def box_knock(weight=1.0):
    """Packed cardboard box tipping into the next one: corner knock, hollow box resonance, paper scuff.
    weight 0.2 (shoe box) … 2 (wardrobe box): bigger is lower, longer and boomier."""
    n = int((0.22 + 0.18 * weight) * SR)
    f0 = random.uniform(150, 175) / (0.55 + 0.45 * weight)
    corner = bandnoise(n, lambda k: 2600 / (0.7 + 0.3 * weight), q=0.5)
    scuff = bandnoise(n, lambda k: 1100 + 500 * math.sin(k / SR * 40), q=0.6)
    low = _lp([random.uniform(-1, 1) for _ in range(n)], 180 + 120 / weight)
    out = []
    for k in range(n):
        tt = k / SR
        s = corner[k] * math.exp(-tt / 0.004) * 1.2
        s += math.sin(2 * math.pi * f0 * tt + 0.6 * math.sin(2 * math.pi * f0 * 1.51 * tt)) * math.exp(-tt / (0.03 + 0.03 * weight)) * 0.8 * min(1.4, weight + 0.3)
        s += low[k] * math.exp(-tt / (0.015 + 0.02 * weight)) * 3.0 * weight
        t2 = tt - 0.012
        if t2 > 0:
            s += scuff[k] * math.exp(-t2 / 0.05) * 0.35
        out.append(math.tanh(1.3 * s))
    return out


def box_slam(weight=2.0):
    """A big box falling flat on a floor: air push, broad cardboard slap, floor boom, a small bounce."""
    n = int(0.9 * SR)
    puff = bandnoise(n, lambda k: 500 + 1500 * k / n, q=0.8)
    slap = bandnoise(n, lambda k: 1700, q=0.4)
    boom = _lp([random.uniform(-1, 1) for _ in range(n)], 120)
    out = []
    for k in range(n):
        tt = k / SR
        s = 0.0
        if tt < 0.12:  # air squeezed out from under it
            s += puff[k] * (tt / 0.12) ** 2 * 0.5
        t1 = tt - 0.12
        if t1 > 0:
            s += slap[k] * math.exp(-t1 / 0.012) * 1.4
            s += boom[k] * math.exp(-t1 / 0.09) * 6.0 * weight
            s += math.sin(2 * math.pi * 62 * t1) * math.exp(-t1 / 0.12) * 0.9
        t2 = tt - 0.27
        if t2 > 0:
            s += slap[k] * math.exp(-t2 / 0.008) * 0.35 + boom[k] * math.exp(-t2 / 0.04) * 1.5
        out.append(math.tanh(1.2 * s))
    return out


def door_creak(dur=0.7, f0=180):
    """Hinge creak while a door swings: stick-slip pulses whose rate glides, through a wooden body."""
    n = int(dur * SR)
    out, ph = [], 0.0
    grit = bandnoise(n, lambda k: 2400, q=0.5)
    for k in range(n):
        x = k / n
        rate = f0 * (1.0 + 0.6 * math.sin(math.pi * x) + 0.1 * math.sin(k / SR * 37))
        ph += rate / SR
        frac = ph % 1.0
        pulse = math.exp(-frac * 9) * (0.6 + 0.4 * random.random())
        env = math.sin(math.pi * x) ** 0.7
        out.append((pulse * 0.9 + grit[k] * 0.25) * env)
    return _hp(_lp(out, 3800), 220)


# ---------- balance scale (yukaz-terezi) ----------

def heavy_on_pan(weight=1.0):
    """Wooden wardrobe dropped onto a brass pan: wood-body thump, pan bowl ring, post clank in its sleeve."""
    n = int(1.1 * SR)
    low = _lp([random.uniform(-1, 1) for _ in range(n)], 180)
    wood = bandnoise(n, lambda k: 380, q=0.5)
    bowl = _metal_ring(n, [612, 1468, 2391, 3570], 0.35, 0.55)
    clank = _metal_ring(n, [1840, 3010, 4720], 0.06, 0.7)
    out = []
    for k in range(n):
        tt = k / SR
        s = low[k] * math.exp(-tt / 0.06) * 7.0 * weight
        s += math.sin(2 * math.pi * 58 * tt) * math.exp(-tt / 0.14) * 0.9 * weight
        s += wood[k] * math.exp(-tt / 0.03) * 1.2
        s += bowl[k] * 0.7
        k2 = k - int(0.018 * SR)
        if k2 > 0:
            s += clank[k2] * 0.6
        out.append(math.tanh(1.1 * s))
    return out


def beam_creak(dur=0.6, f0=140):
    """Brass pivot under load: stick-slip friction squeak with a woody body."""
    n = int(dur * SR)
    out = []
    ph = 0.0
    nz = bandnoise(n, lambda k: 900, q=0.6)
    for k in range(n):
        x = k / n
        f = f0 * (1 + 0.5 * math.sin(math.pi * x)) + 12 * math.sin(k / SR * 2 * math.pi * 7)
        ph += 2 * math.pi * f / SR
        pulse = max(0.0, math.sin(ph)) ** 8  # stick-slip bursts
        env = math.sin(math.pi * x) ** 0.7
        out.append((pulse * nz[k] * 3.0 + pulse * 0.15) * env)
    return out


def blanket_wrap(dur=1.0):
    """Quilted moving blanket pulled up around furniture: heavy padded fabric drag with soft flaps."""
    n = int(dur * SR)
    drag = bandnoise(n, lambda k: 500 + 500 * k / n, q=0.9)
    hiss = bandnoise(n, lambda k: 3000, q=0.6)
    out = []
    for k in range(n):
        x = k / n
        env = math.sin(math.pi * x) ** 1.2
        flap = 0.7 + 0.3 * math.sin(k / SR * 2 * math.pi * (6 + 4 * x))
        out.append((drag[k] * 1.4 + hiss[k] * 0.15) * env * flap)
    return out


def strap_cinch(clicks=5):
    """Ratchet strap tightened: webbing zip then a few steel pawl clicks, each a bit tighter."""
    n = int((0.25 + clicks * 0.075 + 0.15) * SR)
    out = [0.0] * n
    zip_n = int(0.22 * SR)
    web = bandnoise(zip_n, lambda k: 2200 + 1500 * k / zip_n, q=0.5)
    for k in range(zip_n):
        out[k] += web[k] * math.sin(math.pi * k / zip_n) * 0.9
    for j in range(clicks):
        off = int((0.24 + j * 0.075 + random.uniform(-0.006, 0.006)) * SR)
        ring = _metal_ring(int(0.07 * SR), [random.uniform(2400, 2700) * (1 + j * 0.03), 4100 + j * 60], 0.012, 1.0)
        for k, s in enumerate(ring):
            if off + k < n:
                out[off + k] += s
    return out


def feather_whisper(dur=1.8):
    """A feather drifting: very soft, slow air puffs as it rocks side to side."""
    n = int(dur * SR)
    nz = bandnoise(n, lambda k: 1400 + 700 * math.sin(k / SR * 2 * math.pi * 0.8), q=0.8)
    out = []
    for k in range(n):
        tt = k / SR
        rock = abs(math.sin(tt * math.pi * 1.6)) ** 2
        env = min(1.0, tt / 0.3) * min(1.0, (dur - tt) / 0.4)
        out.append(nz[k] * rock * env * 0.6)
    return out


def brass_settle():
    """Balance coming level: a light brass touch, the needle's spring tick and a long, clean ring-out."""
    n = int(1.6 * SR)
    ring = _metal_ring(n, [1046, 2627, 4410, 6120], 0.9, 0.45)
    tick = _metal_ring(n, [5200, 7300], 0.01, 0.4)
    out = []
    for k in range(n):
        s = ring[k]
        k2 = k - int(0.09 * SR)
        if k2 > 0:
            s += tick[k2] * 0.6
        out.append(s)
    return out


# ---------- light switch / day-night (yukaz-gece) ----------

def big_rocker(weight=1.0):
    """A giant wall rocker snapping over: plastic pre-click, hard clack into the bezel, hollow plate thump
    and a short room tail. weight scales the low body."""
    n = int(0.7 * SR)
    pre = bandnoise(n, lambda k: 3800, q=0.4)
    clk = bandnoise(n, lambda k: 2200, q=0.35)
    body = _lp([random.uniform(-1, 1) for _ in range(n)], 260)
    tail = bandnoise(n, lambda k: 900 - 400 * k / n, q=0.6)
    out = []
    for k in range(n):
        tt = k / SR
        s = pre[k] * math.exp(-tt / 0.002) * 0.6
        t1 = tt - 0.028
        if t1 > 0:
            s += clk[k] * math.exp(-t1 / 0.0035) * 1.8
            s += body[k] * math.exp(-t1 / 0.05) * 5.0 * weight
            s += math.sin(2 * math.pi * 118 * t1 + 0.4 * math.sin(2 * math.pi * 190 * t1)) * math.exp(-t1 / 0.06) * 0.7 * weight
            s += tail[k] * math.exp(-t1 / 0.16) * 0.22
        t2 = tt - 0.05
        if t2 > 0:
            s += clk[k] * math.exp(-t2 / 0.002) * 0.5
        out.append(math.tanh(1.3 * s))
    return out


def crickets(dur, rate=14.0):
    """Night field crickets: chirp trains of narrow-band noise around 4.3 kHz, a few insects out of phase."""
    n = int(dur * SR)
    bands = [bandnoise(n, lambda k, f=f: f, q=0.04) for f in (4200, 4550, 3900)]
    out = []
    for k in range(n):
        tt = k / SR
        s = 0.0
        for j, b in enumerate(bands):
            cyc = (tt * 0.9 + j * 0.37) % 1.0  # a chirp group roughly every second
            if cyc < 0.32:
                pulse = max(0.0, math.sin(2 * math.pi * (rate + j * 1.7) * tt)) ** 3
                s += b[k] * pulse * math.sin(math.pi * cyc / 0.32) * (0.9 - 0.2 * j)
        out.append(s * 3.0 * min(1.0, tt / 0.6) * min(1.0, (dur - tt) / 0.5))
    return out


def lamp_on():
    """Street lamp relay: dry relay tick, then the faint rush of a sodium lamp striking."""
    n = int(0.35 * SR)
    tick = bandnoise(n, lambda k: 5000, q=0.4)
    rush = bandnoise(n, lambda k: 1500, q=0.9)
    out = []
    for k in range(n):
        tt = k / SR
        s = tick[k] * math.exp(-tt / 0.0012) * 1.4
        s += rush[k] * (1 - math.exp(-tt / 0.03)) * math.exp(-tt / 0.12) * 0.25
        out.append(s)
    return out
