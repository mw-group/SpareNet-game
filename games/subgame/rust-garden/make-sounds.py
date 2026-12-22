#!/usr/bin/env python3
"""Synthesise every sound of the game into assets/ (standard library only).

    python3 make-sounds.py [out folder]

All sounds and tunes are original and computed here; nothing is sampled or downloaded.
"""
import math
import os
import random
import struct
import sys
import wave

RATE = 22050
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
random.seed(11)


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def add(track, sound, at=0.0, gain=1.0, wrap=False):
    """Mix a sound into a track. With wrap, a tail past the end continues at the start (for loops)."""
    start = int(at * RATE)
    for i, v in enumerate(sound):
        j = start + i
        if wrap:
            j %= len(track)
        elif j >= len(track):
            break
        track[j] += v * gain


def square(p):
    """A square wave with softened corners."""
    return math.tanh(3 * math.sin(p))


def saw(p):
    return sum(math.sin(p * k) / k for k in (1, 2, 3, 4, 5)) * 0.6


def sweep(f0, f1, seconds, decay=4.0, shape=math.sin):
    """A tone gliding from f0 to f1 with an exponential fade."""
    out, phase, n = [], 0.0, int(RATE * seconds)
    for i in range(n):
        u = i / n
        phase += 2 * math.pi * (f0 * (f1 / f0) ** u) / RATE
        out.append(shape(phase) * math.exp(-decay * u) * min(1.0, i / (RATE * 0.003)) * (1 - u))
    return out


def noise(seconds, decay, smooth):
    """Filtered noise burst; a larger smooth value sounds duller."""
    out, last, n = [], 0.0, int(RATE * seconds)
    for i in range(n):
        last += (random.uniform(-1, 1) - last) / smooth
        out.append(last * math.exp(-decay * i / n) * (1 - i / n))
    return out


def bell(freq, seconds):
    out, n = [], int(RATE * seconds)
    for i in range(n):
        t = i / RATE
        v = sum(a * math.sin(2 * math.pi * freq * k * t) * math.exp(-t * (3 + 2 * k) / seconds) for k, a in ((1, 1), (2.76, 0.35), (5.4, 0.12)))
        out.append(v * min(1.0, i / 50) * (1 - i / n))
    return out


def tone(freq, seconds, shape=square, fade=2.2):
    """A held note for the tunes."""
    out, phase, n = [], 0.0, int(RATE * seconds)
    for i in range(n):
        t = i / RATE
        phase += 2 * math.pi * freq * (1 + 0.004 * math.sin(2 * math.pi * 5.5 * t) * min(1, t * 4)) / RATE
        out.append(shape(phase) * min(1.0, i / 90) * math.exp(-fade * i / n) * min(1.0, (n - i) / 300))
    return out


def save(name, track, peak=0.8):
    top = max(1e-6, max(abs(v) for v in track))
    data = b''.join(struct.pack('<h', int(v / top * peak * 32767)) for v in track)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data)
    print(f'{name}.wav  {len(track) / RATE:.2f} s  {len(data) // 1024} KB')


def mix(seconds, *layers):
    t = silence(seconds)
    for sound, at, gain in layers:
        add(t, sound, at, gain)
    return t


def note(semitones):
    """Frequency of a note counted in semitones from A4."""
    return 440.0 * 2 ** (semitones / 12)


def effects():
    save('pea', mix(0.1, (sweep(900, 320, 0.09, 3, square), 0, 0.7), (noise(0.04, 4, 2), 0, 0.5)), 0.5)
    save('pollen', mix(0.16, (noise(0.15, 4, 2), 0, 1), (sweep(620, 240, 0.12, 3), 0, 0.7)), 0.55)
    save('walnut', mix(0.2, (sweep(240, 90, 0.18, 3), 0, 1), (noise(0.06, 4, 4), 0, 0.6)), 0.7)
    save('vine', mix(0.22, (sweep(1500, 500, 0.2, 3, saw), 0, 0.6), (sweep(1510, 760, 0.2, 3), 0, 0.5)), 0.5)
    save('jump', sweep(260, 560, 0.15, 3), 0.5)
    save('land', mix(0.1, (sweep(170, 80, 0.1, 4), 0, 1), (noise(0.06, 5, 5), 0, 0.6)), 0.5)
    save('clank', mix(0.16, (bell(1330, 0.15), 0, 0.8), (noise(0.03, 5, 1.5), 0, 0.6)), 0.6)
    save('boom', mix(0.5, (noise(0.48, 5, 7), 0, 1.4), (sweep(170, 42, 0.4, 4), 0, 1)), 0.85)
    save('bigboom', mix(1.1, (noise(1.05, 4, 10), 0, 1.8), (sweep(130, 30, 0.9, 3), 0, 1), (noise(0.5, 4, 5), 0.16, 0.7)), 0.95)
    save('hurt', mix(0.34, (sweep(460, 120, 0.32, 2.5, square), 0, 1), (noise(0.14, 4, 3), 0, 0.5)), 0.7)
    save('pickup', mix(0.55, *[(bell(note(s), 0.35), i * 0.06, 0.6) for i, s in enumerate((0, 4, 7, 12))]), 0.7)
    save('heart', mix(0.6, (bell(note(7), 0.4), 0, 0.7), (bell(note(14), 0.45), 0.11, 0.7)), 0.7)
    save('flag', mix(0.8, (noise(0.12, 4, 3), 0, 0.3), *[(bell(note(s), 0.5), i * 0.09, 0.6) for i, s in enumerate((2, 7, 11, 14))]), 0.75)
    save('enemyshot', mix(0.18, (sweep(420, 760, 0.16, 3, square), 0, 1)), 0.45)
    save('steam', mix(0.75, (noise(0.74, 2, 1.6), 0, 1)), 0.5)
    save('alarm', mix(1.3, *[(tone(note(s), 0.2, square, 0.6), i * 0.21, 0.6) for i, s in enumerate((3, -3, 3, -3, 3, -3))]), 0.6)
    save('saw', mix(0.7, (sweep(300, 720, 0.68, 1.2, saw), 0, 0.8), (noise(0.6, 2, 2), 0, 0.4)), 0.6)
    save('win', mix(2.2, *[(tone(note(s), 0.5, square, 2.4), i * 0.13, 0.4) for i, s in enumerate((-5, 0, 4, 7, 4, 7, 12))], *[(bell(note(s), 1.1), 0.95, 0.4) for s in (0, 4, 7, 12)]), 0.8)
    save('fail', mix(1.3, *[(tone(note(s), 0.36, square, 2), i * 0.24, 0.5) for i, s in enumerate((3, 0, -4, -9))]), 0.6)
    save('select', mix(0.16, (bell(note(12), 0.14), 0, 1)), 0.6)


def kick():
    return mix(0.2, (sweep(150, 45, 0.19, 4), 0, 1), (noise(0.02, 4, 2), 0, 0.3))


def snare():
    return mix(0.16, (noise(0.15, 5, 1.6), 0, 0.9), (sweep(230, 160, 0.1, 4), 0, 0.5))


def hat():
    return noise(0.04, 5, 1.05)


def tune(name, tempo, bars, chords, lines, bass, lead_shape, drums):
    """Loop of `bars` bars. chords: root per bar; lines: (bar, beat, semitone, length); bass: pattern of (beat, step)."""
    beat = 60 / tempo
    track = silence(beat * 4 * bars)
    for bar in range(bars):
        root, minor = chords[bar % len(chords)]
        for at, up in bass:
            add(track, tone(note(root - 24 + up), beat * 0.45, saw, 3), (bar * 4 + at) * beat, 0.4, True)
        for at in (0.5, 1.5, 2.5, 3.5):
            for up in (0, 3 if minor else 4, 7):
                add(track, tone(note(root + up), beat * 0.22, math.sin, 3), (bar * 4 + at) * beat, 0.09, True)
        for at, kind, gain in drums:
            add(track, {'k': K, 's': S, 'h': HAT}[kind], (bar * 4 + at) * beat, gain, True)
    for bar, at, semi, length in lines:
        add(track, tone(note(semi), length * beat, lead_shape, 1.8), (bar * 4 + at) * beat, 0.24, True)
    save(name, track, 0.72)


K, S, HAT = kick(), snare(), hat()
BASIC = [(0, 'k', 0.8), (1, 's', 0.4), (2, 'k', 0.7), (2.5, 'k', 0.45), (3, 's', 0.45)] + [(i / 2, 'h', 0.16) for i in range(8)]
FAST = [(i, 'k', 0.8) for i in range(4)] + [(1, 's', 0.4), (3, 's', 0.45), (3.5, 's', 0.25)] + [(i / 2 + 0.5, 'h', 0.2) for i in range(8) if i < 7]


def music():
    # Bright march in G major for the glasshouse.
    g = [(-2, False), (2, True), (-9, True), (-7, False)]
    a = [(0, 0, 10, 1), (0, 1, 12, .5), (0, 1.5, 14, 1), (0, 2.5, 10, .5), (0, 3, 5, 1), (1, 0, 14, 1), (1, 1, 12, .5), (1, 1.5, 9, 1.5), (1, 3, 7, 1),
         (2, 0, 10, 1), (2, 1, 9, .5), (2, 1.5, 7, 1), (2, 2.5, 3, .5), (2, 3, 7, 1), (3, 0, 8, .5), (3, .5, 7, .5), (3, 1, 5, 1), (3, 2, 9, 1), (3, 3, 12, 1)]
    b = [(0, 0, 14, 1.5), (0, 1.5, 17, .5), (0, 2, 14, 1), (0, 3, 10, 1), (1, 0, 12, 1.5), (1, 1.5, 14, .5), (1, 2, 9, 2),
         (2, 0, 7, .5), (2, .5, 10, .5), (2, 1, 14, 1), (2, 2, 15, 1), (2, 3, 14, 1), (3, 0, 12, 1), (3, 1, 9, 1), (3, 2, 5, 1.5)]
    lines = [(bar + 4 * k, at, s, n) for k, part in enumerate((a, b, a, b)) for bar, at, s, n in part]
    tune('garden', 138, 16, g, lines, [(0, 0), (1, 7), (1.5, 0), (2, 0), (3, 7), (3.5, 12)], square, BASIC)
    # Heavier, in D minor, for the boiler house.
    d = [(-7, True), (-7, True), (-11, False), (-9, False)]
    c = [(0, 0, 5, .5), (0, .5, 5, .5), (0, 1.5, 8, .5), (0, 2, 5, 1), (0, 3, 3, 1), (1, 0, 5, .5), (1, .5, 5, .5), (1, 1.5, 10, .5), (1, 2, 8, 1), (1, 3, 5, 1),
         (2, 0, 1, 1), (2, 1, 5, 1), (2, 2, 8, 1.5), (2, 3.5, 10, .5), (3, 0, 7, 1), (3, 1, 3, 1), (3, 2, 10, 1), (3, 3, 7, 1)]
    e = [(0, 0, 12, 1.5), (0, 1.5, 10, .5), (0, 2, 8, 1), (0, 3, 10, 1), (1, 0, 5, 3), (2, 0, 8, 1.5), (2, 1.5, 10, .5), (2, 2, 13, 2), (3, 0, 12, 1), (3, 1, 10, 1), (3, 2, 7, 1.5)]
    lines = [(bar + 4 * k, at, s, n) for k, part in enumerate((c, e, c, e)) for bar, at, s, n in part]
    tune('boiler', 126, 16, d, lines, [(0, 0), (.5, 0), (1.5, 0), (2, 0), (2.5, 12), (3.5, 10)], saw, BASIC)
    # Short, hurried loop for the big machines.
    f = [(-12, True), (-11, False), (-12, True), (-5, False)]
    h = [(0, 0, 0, .5), (0, .5, 3, .5), (0, 1, 0, .5), (0, 1.5, 6, .5), (0, 2, 5, 1), (0, 3, 3, 1), (1, 0, 1, .5), (1, .5, 5, .5), (1, 1, 8, 1), (1, 2, 5, 1), (1, 3, 1, 1),
         (2, 0, 0, .5), (2, .5, 3, .5), (2, 1, 0, .5), (2, 1.5, 6, .5), (2, 2, 7, 1), (2, 3, 12, 1), (3, 0, 11, 1.5), (3, 1.5, 8, .5), (3, 2, 7, 1), (3, 3, -1, 1)]
    lines = [(bar + 4 * k, at, s, n) for k in range(3) for bar, at, s, n in h]
    tune('boss', 160, 12, f, lines, [(i / 2, 0 if i % 4 < 3 else 12) for i in range(8)], square, FAST)


os.makedirs(OUT, exist_ok=True)
effects()
music()
