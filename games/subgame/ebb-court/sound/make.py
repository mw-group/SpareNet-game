#!/opt/homebrew/bin/python3
"""Ebb Court. Run with an optional destination directory. All sources are synthesized here."""
import json
import math
import re
import subprocess
import sys
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
TAU = math.tau
FF = '/opt/homebrew/bin/ffmpeg'
SEED = 761239
rng = np.random.default_rng(SEED)


def frames(s):
    return round(s * SR)


def clock(s):
    return np.arange(frames(s)) / SR


def sine(x):
    return np.sin(TAU * x)


def freq(m):
    return 440 * 2 ** ((m - 69) / 12)


def rise(t, seconds):
    return np.minimum(1, t / seconds)


def fall(t, seconds):
    return np.exp(-t / seconds)


def sweep(t, start, end, tau):
    """Integral in cycles of an exponential pitch trajectory."""
    return end * t + (start - end) * tau * (1 - fall(t, tau))


def color(n, low, high, slope=2, peaks=()):
    # A periodic Gaussian process with smooth shoulders and optional resonances.
    f = np.fft.rfftfreq(n, 1 / SR)
    h = 1 / np.sqrt((1 + (low / np.maximum(f, .01)) ** 4) *
                    (1 + (f / high) ** (2 * slope)))
    for center, width, gain in peaks:
        h *= 1 + gain * np.exp(-.5 * ((f - center) / width) ** 2)
    h[0] = 0
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * h, n)
    return x / x.std()


def put(bus, x, sec, gain=1, pan=0, loop=False):
    start = frames(sec)
    if x.ndim == 1:
        x = x[:, None]
    gains = gain * np.sqrt([1 - pan, 1 + pan])
    if loop:
        start %= len(bus)
        size = min(len(x), len(bus) - start)
        bus[start:start + size] += x[:size] * gains
        if size < len(x):
            bus[:len(x) - size] += x[size:] * gains
    else:
        size = min(len(x), len(bus) - start)
        if size > 0:
            bus[start:start + size] += x[:size] * gains


def space(bus, seconds, amount, loop=False):
    # Synthetic early reflections and a diffuse, darkening late field.
    mono = bus.mean(axis=1)
    t = clock(seconds)
    for c in range(2):
        ir = (color(len(t), 340, 5800) * fall(t, seconds * .092) +
              color(len(t), 210, 2450) * fall(t, seconds * .19))
        ir *= rise(np.maximum(0, t - .016), .026)
        ir /= np.linalg.norm(ir)
        for d, a in zip([.009, .021, .038], [.25, -.21, .19]):
            ir[frames(d + rng.uniform(0, .005))] += a
        n = len(bus) if loop else 1 << (len(ir) + len(bus) - 1).bit_length()
        wet = np.fft.irfft(np.fft.rfft(mono, n) * np.fft.rfft(ir, n), n)
        bus[:, c] += amount * wet[:len(bus)]


def write(folder, name, bus, level):
    # Use BS.1770 for the long beds, sample peaks for brief transients.
    if name in SCORES or name == 'sea':
        bus = bus.astype('<f4')
        result = subprocess.run([FF, '-hide_banner', '-nostats', '-f', 'f32le', '-ar',
                                 str(SR), '-ac', '2', '-i', 'pipe:0', '-af',
                                 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'],
                                input=bus.tobytes(), stderr=subprocess.PIPE, check=True)
        report = result.stderr.decode()
        loud = float(re.findall(r'I:\s+([-\d.]+) LUFS', report)[-1])
        peak = float(re.findall(r'Peak:\s+([-\d.]+) dBFS', report)[-1])
        bus *= 10 ** (min(level - loud, -1.95 - peak) / 20)
    else:
        bus *= 10 ** (level / 20) / np.max(np.abs(bus))
    with wave.open(str(folder / (name + '.wav')), 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', ''))
        for i in range(0, len(bus), SR * 4):
            block = bus[i:i + SR * 4]
            dither = rng.random(block.shape) - rng.random(block.shape)
            w.writeframesraw(np.rint(block * 32767 + dither).astype('<i2').tobytes())


# Instrument workshop. The bar, string and tine models use independent partial
# damping. Cache the ringing bodies, then articulate and pan each note separately.
@lru_cache(maxsize=320)
def instrument(kind, m):
    f = freq(m)
    length = dict(bass=1.9, nylon=2.1, mute=.65, keys=2.7, wood=1.45, pan=1.65,
                  air=2.6, horn=3.1, silk=3.4, glow=2.3, glass=1.3)[kind]
    t = clock(length)
    n = len(t)
    p = f * t
    x = np.zeros(n)
    if kind in ('nylon', 'mute', 'bass'):
        bass = kind == 'bass'
        mute = kind == 'mute'
        pick = rng.uniform(.135, .225)
        p += .00013 * f * (1 - fall(t, .018))
        for j in range(1, 12):
            a = math.sin(math.pi * j * pick) / (j ** 1.26 * math.sin(math.pi * pick))
            if bass and j == 2:
                a *= .87
            decay = (.15 if mute else .86 if bass else .65) / (1 + .19 * (j - 1))
            x += a * fall(t, decay) * sine(p * j * (1 + .000047 * j * j) + .03 * j)
        x += .074 * color(n, 530, 2900) * fall(t, .011)
        x += .13 * sine(188 * t) * fall(t, .036)
        x *= rise(t, .0025) * (.74 if bass else .8)
    elif kind == 'keys':
        # Tine attack, beating pickup and soft even harmonics.
        mod = (.67 * fall(t, .16) + .18 * fall(t, .7)) * sine(2 * p)
        x = (.79 * np.sin(TAU * p + mod) + .23 * sine(p * 1.0032) +
             .19 * sine(2 * p + .08) * fall(t, .46) + .14 * sine(6.82 * p) * fall(t, .079))
        x *= rise(t, .005) * fall(t, 1.02)
    elif kind in ('wood', 'pan', 'glass'):
        modes = {
            'wood': [(1, 1, .265), (3.98, .27, .071), (9.42, .08, .027)],
            'pan': [(1, .94, .36), (1.005, .21, .32), (2.01, .43, .21),
                    (3.018, .23, .136), (4.39, .086, .051), (5.12, .07, .09)],
            'glass': [(1, .81, .24), (2.003, .31, .21), (2.72, .11, .068), (4.05, .14, .082)]
        }
        for ratio, a, decay in modes[kind]:
            x += a * sine(ratio * p + .068 * fall(t, .023)) * fall(t, decay)
        x += color(n, 780, 4400) * .113 * fall(t, .007)
        x *= rise(t, .0018)
    elif kind in ('air', 'horn', 'glow'):
        # Delayed vibrato, lip scoop and breath grow into a held note.
        horn = kind == 'horn'
        air = kind == 'air'
        p = sweep(t, f * (.948 if horn else .966), f, .032)
        p += .00015 * f * sine(5.24 * t) * (1 - fall(t, .21))
        coeffs = ([1, .21, .1, .042] if air else
                  [.89, .54, .33, .23, .12, .072, .034] if horn else [1, .33, .16, .1, .08])
        for j, a in enumerate(coeffs, 1):
            x += a * sine(p * j + .034 * j) * (.55 + .45 * fall(t, 1.1 / j))
        if air:
            x += .082 * color(n, 920, 4200, peaks=[(f * 2, 170, 2)]) * (.54 + fall(t, .079))
        if kind == 'glow':
            x += .3 * sine(p * .995)
        x *= rise(t, .048 if horn else .028) * (.8 + .2 * fall(t, .38)) * (1 + .026 * sine(t * 4.9))
    elif kind == 'silk':
        for offset in [-.004, .003, .007]:
            phase = p * (1 + offset) + .037 * sine(t * rng.uniform(3, 5)) + rng.random()
            for j in range(1, 8):
                x += .37 * sine(j * phase) / j ** 1.42
        x *= rise(t, .33) * (1 + .15 * sine(.64 * t - .22))
    x[-frames(.05):] *= np.linspace(1, 0, frames(.05))
    return x.astype('f')


def voice(kind, m, duration):
    x = instrument(kind, m)
    release = {'silk': .47, 'horn': .145, 'air': .12, 'keys': .22,
               'wood': .18, 'glass': .25, 'pan': .14, 'glow': .14}.get(kind, .064)
    i = frames(duration)
    y = x[:i + frames(release)].copy()
    if len(y) > i:
        y[i:] *= np.linspace(1, 0, len(y) - i) ** 1.6
    return y


def clap():
    t = clock(.19)
    x = color(len(t), 620, 6800, 3, [(1300, 420, 1.6)])
    env = .37 * fall(t, .043)
    for d in [0, .006, .013, .019]:
        u = np.maximum(0, t - d * rng.uniform(.82, 1.18))
        env += rise(u, .00046) * fall(u, .0043) * rng.uniform(.7, 1.13)
    return x * env * rise(t, .0005)


@lru_cache(None)
def drum(kind, v):
    t = clock(.48)
    n = len(t)
    if kind in ('kick', 'deep'):
        base = 54 if kind == 'kick' else 49
        x = sine(sweep(t, 154, base, .028)) * fall(t, .115)
        x += .08 * color(n, 410, 2620) * fall(t, .012)
        x = np.tanh(1.4 * x)
    elif kind in ('low', 'hi', 'rim'):
        f = {'low': 147, 'hi': 221, 'rim': 476}[kind] * (1 + .009 * v)
        x = (sine(sweep(t, f * 1.2, f, .009)) + .45 * sine(t * f * 1.56)) * fall(t, .077)
        x += .28 * color(n, 1100, 4700) * fall(t, .018)
        if kind == 'rim':
            x *= fall(t, .046)
    elif kind == 'brush':
        x = color(n, 620, 5500, 3) * fall(t, .066) * .53
        x += .46 * sine(sweep(t, 260, 185, .022)) * fall(t, .062)
    elif kind == 'clap':
        return clap()
    else:
        x = color(n, 5400, 10800, 4) * .49
        if kind == 'sh':
            x *= rise(t, .014) * fall(t, .049)
        else:
            x *= fall(t, .105 if kind == 'open' else .025)
    return (x * rise(t, .001) * rise(t[::-1], .028)).astype('f')

# Voicings above the moving bass. Lower-case f and c in the tune mean F# and C#.
CHORD = {
    'D': (38, [57, 62, 66, 69]), 'D9': (38, [57, 61, 64, 66]),
    'Df': (42, [57, 62, 64, 69]), 'Da': (33, [54, 57, 62, 64]),
    'G': (31, [55, 59, 62, 69]), 'G7': (31, [55, 59, 62, 66]),
    'Gb': (35, [55, 59, 62, 67]), 'A': (33, [57, 61, 64, 69]),
    'As': (33, [55, 59, 62, 64]), 'Ac': (37, [57, 61, 64, 69]),
    'B': (35, [54, 57, 62, 66]), 'B9': (35, [57, 61, 62, 66]),
    'E': (40, [55, 59, 62, 66]), 'F': (42, [57, 61, 64, 69]),
    'C': (36, [55, 59, 62, 64]), 'Em': (40, [55, 59, 64, 67]),
}
# Each token is onset : pitch octave length. One grid unit is a sixteenth.
# The pickup A B jumps to F#, then folds back through E D B.
TUNE = {
    'shore': [
        '0:f53 4:e52 6:d54 12:b42', '0:a45 8:f42 11:a43',
        '1:b43 5:d52 8:e54 13:d52', '0:c54 6:b42 8:a42 12:a42 14:b42',
        '0:f53 4:e52 6:d54 11:a42 14:f42', '0:b44 6:d52 9:f53 13:e52',
        '0:d54 6:b42 8:a44', '2:e52 5:c53 10:a42 12:a42 14:b42'],
    'sail': [
        '0:b44 6:c52 8:d54 14:a42', '0:c56 9:a42 12:f43',
        '0:g42 3:a42 6:b43 10:d54', '1:a45 10:f42 13:a42',
        '0:e55 6:d52 8:b43 12:g42', '0:a43 4:c52 7:e55',
        '0:d52 3:e52 6:f53 10:a54', '0:e55 8:c53 12:a42 14:b42'],
    'skip': [
        '0:f52 3:e51 4:d53 9:b42 12:d52', '0:a43 5:f42 8:a42 11:f42 14:a41',
        '0:b42 3:d52 6:e53 10:d52 13:b42', '0:c53 7:a41 10:e52 13:a42 15:b41',
        '0:f53 4:e51 6:d52 10:b42 13:a42', '1:f42 4:a42 7:b42 10:d53',
        '0:d52 3:e51 5:f53 10:e52 12:d52', '0:c54 8:e52 12:a42 14:b42'],
    'jump': [
        '0:d52 3:f52 6:a55 13:f52', '1:e53 6:c52 10:a43',
        '0:b42 3:d52 6:e51 7:f52 11:d53', '0:a45 12:a42 14:b42',
        '0:g53 4:f52 7:e53 13:b42', '0:f53 4:e52 6:c53 12:a42',
        '0:b42 3:d52 6:f52 9:a53', '0:e54 7:d52 10:c52 13:b42'],
    'water': [
        '2:d52 5:b43 11:g42', '4:a43 10:f42', '2:g42 5:b43 10:d52', '6:e53 12:c52',
        '2:f53 7:d52 11:b42', '4:a44 11:d52', '0:b43 6:d53 12:g52', '2:e54 12:a42 14:b42'],
    'lamp': [
        '1:f53 5:e51 6:d54 12:b42', '2:a43 7:f42 10:a43',
        '0:b42 3:d52 6:e55 13:b42', '2:c54 10:a42 13:b42',
        '0:f53 4:e52 7:d53 12:b42', '1:a42 4:b41 6:d54 11:f52',
        '2:g53 6:f52 9:e53 13:b41', '1:c54 7:a42 12:a42 14:b41'],
    'neon': [
        '0:b43 6:d52 9:e53 14:g52', '2:f53 6:e52 10:c53',
        '1:d53 5:e51 7:f54 13:a52', '1:e56 11:c52',
        '2:g52 5:f51 6:e53 12:d52', '0:c54 6:a42 11:e52',
        '1:f54 7:d52 10:b44', '2:a43 7:c52 12:a42 14:b42'],
    # Compound metre at the wreck. Two groups of six sixteenths.
    'horizon': [
        '0:f54 4:e52 6:d54 10:b42', '0:a48 9:f41 10:a42',
        '0:b44 4:d52 6:e54', '0:c56 8:a42 10:b42',
        '0:f54 4:e52 6:d54 10:a42', '0:b46 6:d53 10:f52',
        '0:e54 4:d52 6:b44', '0:a46 8:a42 10:b42'],
    'rigging': [
        '0:b44 4:d52 6:g54', '0:f58', '2:e52 4:f52 6:g53 10:b42', '0:c56',
        '0:d54 4:f52 6:b54', '0:a52 2:g52 4:f52 6:d54', '0:b44 6:g44', '4:a43 8:a42 10:b42'],
    'home': [
        '0:f54 4:e52 6:d54 10:b42', '0:a46 8:f42 10:a42',
        '0:b44 4:d52 6:e54', '0:c56 8:a42 10:b42',
        '0:f54 4:e52 6:d54 10:f52', '0:g54 4:f52 6:d55',
        '0:e54 6:b44', '0:a46'],
    'mast': [
        '0:d56 8:e52 10:f52', '0:a56 6:f54',
        '0:g54 4:f52 6:e54 10:d52', '0:c58 10:a42',
        '0:b43 4:d52 6:g55', '0:f56 8:e52 10:d52',
        '0:e53 4:f52 6:a54', '0:e56 8:a42 10:b42'],
    'wake': [
        '0:g44 6:b44', '2:a43 6:f44', '0:g43 4:a42 6:b44', '0:e57',
        '0:d54 4:b42 6:g44', '0:a46 8:d52', '0:e54 6:d53', '0:c54 8:a42 10:b42'],
    'call': ['', '6:f42 10:a42', '0:b44 6:d54', '6:e52 8:a42 10:b42',
             '', '2:a42 6:b44', '0:d54 6:e54', '4:c52 8:a42 10:b42'],
    'in': ['', '10:f42 13:a42', '2:b43 8:d53', '4:e53 12:a42 14:b42'],
}
SHORE = 'G Df E A D B G As'
SAIL = 'B F G D E F G A'
LAMP = 'B9 F G7 As B9 D9 E A'
# Each section specifies harmony, tune, lead instrument and arrangement intensity.
SCORES = {
    'beach': (96, 4, [
        (SHORE, 'shore', 'nylon', 1), (SAIL, 'sail', 'air', 2),
        (SHORE, 'shore', 'wood', 3)]),
    'day': (120, 4, [
        ('D Df G As', 'in', 'mute', 1), (SHORE, 'skip', 'pan', 3),
        ('G D E A Df B G A', 'shore', 'wood', 2), (SAIL, 'jump', 'pan', 4),
        ('C Da Em A B D G As', 'water', 'keys', 1), (SHORE, 'skip', 'pan', 4)]),
    'dusk': (192, 6, [
        ('B D G A B D G As', 'call', 'nylon', 1),
        ('B D G A Df B E As', 'horizon', 'horn', 2),
        ('G D E A B G E A', 'rigging', 'air', 3),
        ('C Da Em A C Da G As', 'wake', 'nylon', 1),
        ('B D G A E F G A', 'mast', 'horn', 4),
        ('G Df E A B G E A', 'home', 'horn', 3)]),
    'night': (112, 4, [
        ('B9 F G7 As', 'in', 'glass', 1), (LAMP, 'lamp', 'glow', 2),
        ('E F B9 D9 E F B9 A', 'neon', 'keys', 3),
        ('G7 F E As B9 D9 G7 A', 'water', 'wood', 1),
        (LAMP, 'lamp', 'pan', 4),
        ('E F B9 D9 E F G7 As', 'neon', 'glow', 3)])
}


def music(name):
    global rng
    rng = np.random.default_rng(SEED + list(SCORES).index(name))
    instrument.cache_clear()
    drum.cache_clear()
    tempo, meter, sections = SCORES[name]
    dusk, night, day = (name == k for k in ('dusk', 'night', 'day'))
    bars = sum(len(ch.split()) for ch, *_ in sections)
    seconds = bars * meter * 60 / tempo
    steps = 12 if dusk else 16
    unit = seconds / (bars * steps)
    swing = .16 if night else .062 if not dusk else 0
    mix = np.zeros((frames(seconds), 2), dtype='f')
    front = np.zeros_like(mix)
    chords = [ch for seq, *_ in sections for ch in seq.split()]
    bar = 0

    def at(k):
        return (bar * steps + k + swing * (k % 2)) * unit

    def play(k, sound, m, hold, a, pan=0, delay=0, lead=False):
        time = at(k) + rng.normal(0, .004) + delay
        amp = a * rng.uniform(.92, 1.05) * dynamic
        if sound == 'bass' and (day or night):
            amp *= .88
        x = voice(sound, m, hold * unit)
        put(front if lead else mix, x, time, amp, pan, True)

    def hit(k, sound, a, p=0):
        if breakdown and (k >= steps / 2 or sound in ('deep', 'kick', 'brush')):
            return
        put(mix, drum(sound, int(rng.integers(4))), at(k) + rng.normal(0, .003),
            dynamic * a * rng.uniform(.88, 1.08), p, True)

    def strum(k, sound, hold, a, pan):
        direction = 1 if k % 4 == 0 else -1
        for i, m in enumerate(voicing[::direction]):
            play(k, sound, m, hold, a, pan + i * .059, i * (.009 if sound == 'nylon' else .004))

    for seq, tune, solo, energy in sections:
        assert len(seq.split()) == len(TUNE[tune])
        for j, (ch, line) in enumerate(zip(seq.split(), TUNE[tune])):
            root, voicing = CHORD[ch]
            next_root = CHORD[chords[(bar + 1) % bars]][0]
            fifth = root + (5 if ch in ('Df', 'Da', 'Gb', 'Ac') else 7)
            turn = j % 4 == 3
            fill = j == len(TUNE[tune]) - 1
            full = energy >= 2
            push = energy >= 3
            odd = j % 2
            # Pull back to a smaller ensemble ahead of the next downbeat.
            breakdown = (energy == 1 and j in (0, 1, 7)) or (fill and energy == 3)
            dynamic = [.76, .94, 1.04, 1.14][energy - 1]
            if breakdown:
                dynamic *= .9
            if tune == 'in' and j == 0:
                dynamic = .87
            lift = 1 if full else .87
            if name == 'beach':
                bass = [(0, root, 5), (6, fifth, 1.6), (8, root + 12 if odd else root, 4)]
                if odd:
                    bass.append((14, next_root + 7, 1.5))
                for k in ([0, 10] if breakdown else [0, 6, 10] if not odd else [2, 6, 12]):
                    strum(k, 'nylon', 2.8 if k != 10 else 4.1, .14, -.39)
                if full:
                    strum(0, 'keys', 9, .095, .27)
                for k in range(0, 16, 2):
                    hit(k, 'sh', .088 if k % 4 else .049, .41)
                hit(0, 'low', .21)
                hit(8, 'kick', .23)
                hit(6 if odd else 4, 'rim', .123, -.17)
                hit(12, 'hi', .105, -.24)
                if turn:
                    hit(14, 'low', .16)
            elif day:
                bass = [(0, root, 2.8), (3, root + 12, 1.3), (6, fifth, 1.6),
                        (8, root, 2.8), (11 if odd else 12, fifth, 1.35)]
                if turn or push:
                    bass.append((14, next_root - 1 if turn else root + 12, 1.7))
                if full or bar < 4:
                    for k in ([2, 5, 10, 14] if not odd else [2, 7, 10, 13]):
                        strum(k, 'mute', 1.23, .175 if k % 2 == 0 else .096, -.43)
                strum(0 if not odd else 1, 'keys', 6.5, .122, .18)
                if push:
                    strum(11, 'keys', 2.3, .102, .23)
                for k in ([0, 6, 8, 11] if odd and full else [0, 6, 10] if full else [0, 8]):
                    hit(k, 'kick', .395 if k % 8 == 0 else .31)
                for k in [4, 12]:
                    hit(k, 'brush' if full else 'rim', .247)
                    if push:
                        hit(k, 'clap', .078, .32)
                hit(7, 'hi', .102, -.27)
                if turn:
                    for k, sound in [(10, 'hi'), (13, 'hi'), (14, 'low')]:
                        hit(k, sound, .165, -.27)
                for k in range(16):
                    if k % 2 and (not push or k in (3, 9)):
                        continue
                    hit(k, 'sh', [.068, .038, .133, .046][k % 4], .46)
            elif dusk:
                bass = [(0, root, 5.2), (6, fifth if odd else root, 3.6)]
                if push or odd:
                    bass.append((10, root + 12 if not turn else next_root + 7, 1.65))
                for k, i in enumerate([0, 1, 2, 3, 2, 1, 0, 2, 1, 3, 2, 1]):
                    if k % 2 and not push:
                        continue
                    play(k, 'nylon', voicing[i], 3.8, .206 if k % 2 == 0 else .105, -.42 + i * .062)
                for i, m in enumerate(voicing):
                    play(0, 'silk', m - (12 if i == 0 else 0), 10.7,
                         .213 if full else .119, [-.25, .57, -.62, .29][i])
                if full:
                    strum(6, 'keys', 4.3, .112, .34)
                for k in [0, 6]:
                    hit(k, 'low', .27 if not k else .17, -.1)
                    if full or not k:
                        hit(k, 'deep', .36 if not k else .26)
                if full:
                    hit(6, 'brush', .176, .16)
                    hit(4, 'hi', .139, -.28)
                    for k in range(0, 12, 2):
                        hit(k, 'sh', .106 if k % 6 else .068, .48)
                if turn:
                    for k in (8, 10, 11):
                        hit(k, 'hi' if k != 10 else 'low', .14, .32)
            else:
                bass = [(0, root, 3.2), (6, fifth, 1.7), (9, root + 12, 1.9),
                        (12, root, 1.4), (14, fifth if not odd else next_root + 12, 1.6)]
                for k in ([2, 7, 10] if odd else [0, 6, 11]):
                    strum(k, 'keys', 3.4 if k % 2 == 0 else 1.9, .189, -.31)
                if push or not full:
                    for i, m in enumerate(voicing):
                        play(0, 'silk', m, 14, .14, (-1) ** i * .57)
                if push:
                    for k in (3, 10, 15):
                        play(k, 'mute', voicing[k % 3] + 12, 1, .135, .53)
                for k in ([0, 4, 8, 12] if full else [0, 7, 10]):
                    hit(k, 'deep', .417)
                for k in [4, 12]:
                    hit(k, 'clap' if full else 'rim', .208, -.12)
                    if full:
                        hit(k, 'brush', .152, .13)
                for k in range(16):
                    if k % 2 and not push:
                        continue
                    hit(k, 'open' if k % 4 == 2 and full else 'hat',
                        [.058, .037, .112, .055][k % 4], .33)
                if turn:
                    hit(13, 'rim', .09, -.45)
                    hit(15, 'hi', .13, -.42)

            if breakdown:
                bass = [(0, root, steps * .46)]
            elif night and push and turn:
                bass = [(0, root, 2.2), (3, root+12, 1.4), (6, fifth, 1.6),
                        (8, root, 2), (11, root+12, 1.2), (14, next_root-1, 1.5)]
            for k, m, hold in bass:
                play(k, 'bass', m, hold, lift * (.413 if not k else .36))
            if tune == 'water' and j in (1, 3):
                line = ''
            if day and bar >= 36 and j >= 4:
                line = ['0:f52 3:e51 4:d53 10:a42 13:d52', '0:b43 5:d52 8:f52 11:a53',
                        '0:g52 3:f52 6:d53 11:b42', '0:e54 7:d52 10:c52 12:a42 14:b42'][j-4]
            if night and bar >= 36:
                line = ['0:b44 6:d53 11:e52', '', '2:f54 8:d52 11:b42', '0:a45',
                        '1:g53 5:f51 6:e54', '2:c54 9:a43', '0:b44 6:d53 11:e52', '2:a45'][j]
            gain = dict(pan=.428, wood=.51, air=.391, horn=.38, nylon=.521,
                        mute=.47, keys=.474, glow=.378, glass=.363)[solo]
            for token in line.split():
                start, note = token.split(':')
                k = int(start)
                m = 12 * (1 + int(note[1])) + dict(c=1, d=2, e=4, f=6, g=7, a=9, b=11)[note[0]]
                hold = int(note[2]) * (.91 if solo in ('air', 'glow', 'horn') else .88)
                strength = gain * (.83 if hold < 1.8 else 1) * (1 if k < 10 else .93)
                play(k, solo, m, hold, strength, .04, lead=True)
                if energy == 4 and (not odd or k < 7):
                    play(k, 'nylon' if dusk else 'wood', m - 12, hold, .193, -.2, .013, True)
                if energy == 3 and name == 'beach' and not odd:
                    play(k, 'air', m, hold, .174, .26, .021, True)
            # A short answer on the opposite side of the stage.
            if odd and not turn and full:
                reply = 'wood' if dusk or night else 'mute' if day else 'keys'
                for offset, i in [(4, 1), (2, 2), (1, 3)]:
                    play(steps - offset, reply, voicing[i] + 12, 1.3, .148, .47)
            if tune == 'home' and j in (1, 3, 7):
                for k, m in [(6, 69), (8, 74 if j == 1 else 73), (10, 76)]:
                    play(k, 'nylon', m, 2.2, .263, .46)
            if night and tune == 'water':
                # Let the metallic replies hang in the delay during the break.
                for k, i in ([(6, 2), (12, 1)] if odd else [(10, 3)]):
                    play(k, 'glass', voicing[i]+12, 2.7, .182, -.33, lead=True)
            if fill or (energy == 4 and turn):
                t = clock(.62)
                wash = color(len(t), 3200, 9600) * fall(t, .19) * rise(t[::-1], .09) * rise(t, .018)
                put(mix, wash[::-1], at(steps) - .62, .062, -.47, True)
            bar += 1

    # Delays, reverb, and gain control are all circular across bar one.
    for delay, a, p in [(3, .154 if night else .091, -.65), (6, .103 if night else .054, .62)]:
        put(mix, front, delay * unit, a, p, True)
    mix += front
    space(mix, 1.55 if dusk else .86, .108 if dusk else .077, True)
    # Open up the upper register while keeping kicks and bass centred.
    # These frequency responses are periodic, including at the loop splice.
    f = np.fft.rfftfreq(len(mix), 1/SR)
    shelf = 1 + (.32 if day or night else .11) * f**2 / (f**2 + 1180**2)
    side_gain = 1 + (1.05 if dusk else .72) * f**2 / (f**2 + 320**2)
    mid = np.fft.irfft(np.fft.rfft(mix.mean(axis=1)) * shelf, len(mix))
    side = np.fft.irfft(np.fft.rfft((mix[:,0]-mix[:,1])*.5) * shelf * side_gain, len(mix))
    mix[:,0] = np.tanh((mid+side) * .84)
    mix[:,1] = np.tanh((mid-side) * .84)
    return mix, dict(tempo=tempo, beats_per_bar=meter, bars=bars, seconds=seconds)

# Foley. Amplitudes here describe layers within an event. The table below
# sets the playback hierarchy after the layers and their reflections are mixed.
FX = {
    'tap': (1, .12, -14), 'sea': (1, 6, -34),
    'pass': (3, .25, -10.6), 'set': (3, .22, -11.2), 'spike': (3, .4, -7.3),
    'serve': (1, .35, -7.7), 'toss': (1, .4, -13),
    'block': (2, .4, -6.8), 'net': (1, .45, -8),
    'sand': (3, .5, -8.5), 'jump': (2, .25, -12.4), 'dive': (2, .7, -9.6),
    'perfect': (1, .4, -15.2), 'point': (1, 1, -7.4), 'lost': (1, .8, -8),
    'match': (1, 1.4, -5), 'win': (1, 3, -2.6), 'lose': (1, 2, -4.5),
    'join': (1, .6, -8.6),
}


def shoreline(t):
    # Every component, including the slow modulation, lives on the same circle.
    n = len(t)
    water = np.zeros((n, 2))
    def foam(offset):
        env = np.zeros(n)
        for c, width, a in [(.63, .77, 1), (3.77, .65, .84), (4.52, .42, .37)]:
            u = (t - c - offset + 3) % 6 - 3
            env += a * np.exp(-.5 * (u / np.where(u < 0, width * .49, width)) ** 2)
        return env
    water += (color(n, 66, 246, 3) * (.31 + .17 * foam(-.3)))[:, None]
    water += (color(n, 210, 930) * (.15 + .28 * foam(0)))[:, None]
    for ch in (0, 1):
        wash = foam(.16 * ch)
        spray = foam(.26 + .12 * ch)
        ripple = 1 + .084 * color(n, 2, 8) + .037 * color(n, 13, 44)
        water[:, ch] += ripple * ((.17 + .26 * wash) * color(n, 110, 830) +
                                 (.052 + .132 * spray) * color(n, 820, 3950, 3) +
                                 (.026 + .079 * spray) * color(n, 2700, 8800, 3))
    return water


def ball(t, f, decay, squeeze, hand, edge):
    # Air cavity, shell modes and the short burst where skin meets leather.
    phase = sweep(t, f * squeeze, f, .017)
    x = np.zeros_like(t)
    for r, a, d in [(1, 1, 1), (1.69, .54, .74), (2.41, .37, .63),
                    (3.81, .24, .46), (5.28, .13, .31), (7.32, .075, .25)]:
        x += a * sine(phase * r * rng.uniform(.987, 1.013) + rng.uniform(0, .14)) * fall(t, decay * d)
    x += .31 * color(len(t), 164, 665, 3) * fall(t, decay * .64)
    x += hand * color(len(t), 520, edge, 3, [(1140, 390, .8)]) * fall(t, .014)
    return x * rise(t, .00135)


def grit(t, fine):
    # Scattered grain collisions with randomly distributed short ringing tails.
    n = len(t)
    x = color(n, 370, 3700 if fine else 1870, 3) * .49
    for _ in range(6):
        dust = np.zeros(n)
        i = rng.integers(0, n, int(n * rng.uniform(.002, .008)))
        dust[i] = rng.normal(0, 1, len(i))
        u = clock(.003)
        ring = sine(u * rng.uniform(1700, 8100 if fine else 4750)) * fall(u, rng.uniform(.00032, .00085))
        x += .54 * np.convolve(dust, ring)[:n]
    return x


def whoop(duration, pitch, contour):
    # Voiced crowd layer. Slide the glottal pulse train through vowel formants.
    t = clock(duration)
    u = t / duration
    f = pitch * np.interp(u, [0, .2, .48, .82, 1], contour)
    f *= 1 + .016 * sine(t * rng.uniform(4, 7)) + .007 * color(len(t), 9, 49)
    p = np.cumsum(f) / SR
    mouth = np.sin(np.pi * u) ** .7
    x = np.zeros_like(t)
    for j in range(1, 17):
        h = j * f
        a = .29 / j
        for form, width, level in [(390 + 330 * mouth, 138, 1), (970 + 490 * mouth, 198, .61),
                                   (2870, 260, .23)]:
            a += level * np.exp(-.5 * ((h - form) / width) ** 2)
        x += a * sine(j * p) / math.sqrt(j)
    x += .12 * color(len(t), 590, 3450)
    return x * mouth * rise(t, .07) * rise(t[::-1], .095)


def effect(kind, variant, duration):
    global rng
    rng = np.random.default_rng(SEED + 101 * (list(FX).index(kind) + 1) + variant)
    instrument.cache_clear()
    drum.cache_clear()
    t = clock(duration)
    n = len(t)
    b = np.zeros((n, 2))
    r = rng.uniform
    v = [1, .951, 1.049][variant]

    def add(sound, amp=1, pan=0, at=0):
        put(b, sound, at, amp, pan)

    def gust(start, crest, end, low, high, amp, pan=0):
        env = np.interp(t, [start, crest, end], [0, 1, 0], left=0, right=0)
        add(color(n, low, high, 3) * env ** 1.42, amp, pan)

    def notes(sound, chart, volume=1):
        for when, m, hold, a, pan in chart:
            add(voice(sound, m, hold), a * volume, pan, when)

    if kind == 'sea':
        return shoreline(t)
    if kind == 'tap':
        add(ball(t, 506, .019, 1.12, .22, 4400))
        add(sine(1450 * t) * fall(t, .014), .19, .12, .007)
    if kind == 'pass':
        add(ball(t, 192 * v, .058 / v, 1.22, .23, 2030))
        add(sine(sweep(t, 498 * v, 426 * v, .019)) * rise(t, .004) * fall(t, .041), .52)
        add(ball(t, 221 * v, .035, 1.08, .17, 1540), .31, -.14, r(.006, .01))
        gust(0, .014, .13, 310, 1220, .136, .24)
        # A short, rounded upper shell mode keeps the receive audible in mono.
        add(sine(sweep(t, 841 * v, 686 * v, .014)) * rise(t, .006) * fall(t, .039), .39)
    if kind == 'set':
        add(ball(t, 378 * v, .037, .87, .18, 3640), .77)
        for i in range(9):
            a = r(.15, .27)
            add(color(n, 1200, 5480, 3) * fall(t, r(.003, .007)) * rise(t, .00046),
                a, r(-.36, .36), r(.001, .023))
        add(sine(sweep(t, 488 * v, 754 * v, .043)) * fall(t, .046) * rise(t, .009), .26)
        gust(.012, .034, .168, 1300, 4800, .038)
    if kind == 'spike':
        add(ball(t, 134 * v, .079, 2.06, .74, 6500), 1.05)
        add(sine(sweep(t, 196 * v, 84, .025)) * fall(t, .078) * rise(t, .003), .74)
        add(clap(), .51, .085, r(.002, .006))
        add(ball(t, 198 * v, .044, 1.58, .43, 3200), .44, -.09, .013)
        gust(.011, .062, .349, 223, 1360, .222, -.21)
        gust(.028, .079, .291, 1450, 6400, .084, .36)
    if kind == 'serve':
        add(ball(t, 193, .064, 1.57, .48, 3840))
        add(clap(), .28, -.11, .008)
        gust(.007, .052, .207, 440, 2640, .206, -.43)
        gust(.069, .141, .341, 680, 2400, .129, .5)
        add(sine(sweep(t, 582, 226, .104)) * fall(t, .15) * rise(t, .07), .124)
    if kind == 'toss':
        add(ball(t, 234, .032, 1.13, .24, 2100), .31)
        gust(0, .106, .32, 225, 1070, .16, -.19)
        gust(.051, .16, .393, 1150, 4750, .089, .27)
        add(sine(sweep(t, 240, 572, .23)) * np.sin(np.pi * t / duration) ** 2, .064)
    if kind == 'block':
        add(ball(t, 169 * v, .032, 1.77, .69, 3630), 1, -.34)
        add(ball(t, 134 * v, .038, 1.94, .52, 2560), 1.19, .34, .052 * v)
        add(clap(), .45, .12, .029)
        add(color(n, 161, 880, 4) * fall(t, .038) * rise(t, .004), .46, 0, .054)
    if kind == 'net':
        add(ball(t, 146, .029, 1.34, .16, 1040), .65)
        for i in range(11):
            f = r(117, 308)
            p = sweep(t, f * 1.88, f, .076) + .43 * sine(6.5 * t)
            add((sine(p) + .49 * sine(p * 2.04) + .22 * sine(p * 3.07)) * fall(t, .127) * rise(t, .004),
                .16, r(-.59, .59), r(.001, .034))
        for i in range(3):
            gust(i * .124, i * .124 + .044, i * .124 + .173, 460, 3140, .15 / (i + 1), (-1)**i * .31)
    if kind in ('sand', 'jump', 'dive'):
        sand = kind == 'sand'
        dive = kind == 'dive'
        f = 137 if sand else 87 if dive else 151
        add(ball(t, f * v, .041, 1.46, .11, 1240), 1 if sand else .54 if dive else .32)
        if not sand:
            add(ball(t, 115 / v, .033, 1.38, .15, 1170), .52, .26, .047 if dive else .029)
        if dive:
            gust(0, .061, .355, 76, 485, .42)
            gust(.083, .189, .657, 270, 2450, .197, -.24)
        for pan in [-.48, .48]:
            u = t / duration
            if sand:
                env = rise(u, .058) * np.exp(-3.88 * u)
            elif dive:
                env = np.interp(u, [0, .11, .22, .41, .8, 1], [0, 1, .58, .76, .2, 0])
            else:
                env = np.interp(u, [0, .17, .43, .78, 1], [0, .54, 1, .23, 0])
            env *= 1 + .087 * color(n, 4, 24)
            add(grit(t, not dive) * env, .39 if sand else .19 if dive else .31, pan)
        if sand:
            gust(.003, .023, .161, 321, 1060, .31)
            for i in range(36):
                add(color(n, 1350, 5300, 3) * rise(t, .0003) * fall(t, .002),
                    r(.024, .086), r(-.68, .68), r(.075, .373))
    if kind == 'perfect':
        notes('glass', [(0, 88, .09, .8, -.16), (.046, 93, .14, .61, .24),
                        (.091, 98, .11, .31, -.25)])
        gust(0, .021, .192, 4800, 10300, .067)
    if kind == 'join':
        notes('wood', [(0, 66, .12, 1, -.31), (.097, 69, .15, .82, -.08),
                       (.189, 74, .26, .94, .2)])
        notes('keys', [(.19, 71, .21, .43, -.12), (.19, 78, .22, .29, .25)])
    if kind == 'point':
        notes('pan', [(0, 74, .112, .82, -.12), (.105, 78, .12, .89, .13),
                      (.222, 81, .38, 1, .05)])
        notes('wood', [(.223, 62, .38, .84, -.1), (.23, 69, .31, .43, .21)])
        add(clap(), .71, -.27, .292)
        add(clap(), .65, .29, .462)
    if kind == 'lost':
        notes('wood', [(0, 71, .118, .94, .14), (.147, 66, .102, .8, -.18),
                       (.316, 64, .22, .73, 0)])
        notes('keys', [(.316, 55, .23, .42, -.18), (.32, 59, .23, .38, .18)])
        gust(.106, .18, .52, 410, 1930, .075)
    if kind == 'match':
        for s, a in [(0, .8), (.149, .55), (.55, .95), (.699, .63)]:
            add(drum('low', 1), a, 0, s)
            add(drum('kick', 0), a * .66, 0, s)
            add(drum('rim', 2), a * .46, -.09, s + .008)
        notes('pan', [(0, 69, .24, .68, -.15), (.55, 76, .25, .73, .15),
                      (.92, 81, .26, .66, 0)])
        notes('glass', [(.149, 81, .09, .35, .14), (.699, 88, .09, .33, -.14)])
        gust(.094, .917, 1.331, 560, 3900, .102)
    if kind in ('win', 'lose'):
        win = kind == 'win'
        seq = ([(0, 69), (.136, 71), (.268, 78), (.541, 76), (.686, 74),
                (.952, 71), (1.13, 74), (1.284, 78), (1.45, 81), (1.83, 86)]
               if win else [(0, 78), (.261, 76), (.416, 74), (.71, 71), (.949, 69), (1.19, 74)])
        notes('pan' if win else 'nylon', [(s, m, .35 if i == len(seq)-1 else .18,
                                          .87, .1) for i, (s, m) in enumerate(seq)])
        for s, ch in ([(0, 'G'), (.686, 'As'), (1.13, 'A'), (1.83, 'D')]
                      if win else [(0, 'B'), (.71, 'G'), (1.19, 'D9')]):
            root, tones = CHORD[ch]
            add(voice('bass', root, .48), .51, 0, s)
            for j, m in enumerate(tones):
                add(voice('keys', m, .52), .29, -.31 + .18 * j, s + .012 * j)
        if win:
            for s in [0, .27, .69, 1.13, 1.45, 1.83]:
                add(drum('kick', 0), .65, 0, s)
            for _ in range(19):
                contour = [1, r(1.34, 1.68), r(1.41, 1.97), r(1.08, 1.54), .95]
                add(whoop(r(.54, 1.43), r(136, 326), contour), r(.086, .18),
                    r(-.85, .85), r(.116, 1.46))
            for i in range(37):
                add(clap(), r(.062, .219), r(-.83, .83), r(.37, 2.68))
            gust(.08, .76, 2.89, 530, 2630, .121)
        else:
            add(drum('sh', 1), .27, .29, .71)
            notes('glass', [(1.21, 78, .35, .22, .29), (1.39, 81, .22, .2, -.18)])
    space(b, min(.63, duration * .72), .096 if kind in ('win', 'lose', 'join', 'point', 'match') else .049)
    drive = {'spike': .83, 'serve': .83, 'block': .83, 'sand': 1.1,
             'pass': 1.08, 'set': 1.09, 'jump': 1.36, 'match': .81}
    b = np.tanh(b * drive.get(kind, .68))
    b *= (rise(t, .00042) * rise(t[::-1], duration * .108) ** 1.5)[:, None]
    return b


def phone_level(x):
    # Match takes by the loudest short interval on a small mono speaker.
    n = 2204
    windows = np.lib.stride_tricks.sliding_window_view(x.mean(axis=1), n)[::n//2]
    spec = np.fft.rfft(windows * np.hanning(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    energy = np.sum(abs(spec[:, (f >= 300) & (f <= 6600)])**2, axis=1)
    return 10 * np.log10(energy.max()) - 20 * np.log10(np.max(abs(x)))


def render(folder):
    folder.mkdir(exist_ok=True, parents=True)
    info = {}
    for name in SCORES:
        bus, info[name] = music(name)
        write(folder, name, bus, -18)
        del bus
    (folder / 'music.json').write_text(json.dumps(info, indent=2) + '\n')
    for kind, (count, seconds, level) in FX.items():
        takes = [effect(kind, i, seconds) for i in range(count)]
        offsets = np.zeros(count)
        if count > 1:
            levels = np.array([phone_level(take) for take in takes])
            offsets = np.clip(.85 * (np.mean(levels) - levels), -1.65, 1.65)
        for i, take in enumerate(takes):
            name = kind if count == 1 else kind + str(i + 1)
            write(folder, name, take, level + offsets[i])


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv) > 1 else 'out'))
