#!/usr/bin/env python3
"""Synthesise every sound of the game into assets/ (standard library only).

    python3 make-sounds.py

All sounds are original and computed here; nothing is sampled or downloaded.
"""
import math
import os
import random
import struct
import wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
random.seed(7)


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


def sweep(f0, f1, seconds, decay=4.0, shape=math.sin):
    """A tone gliding from f0 to f1 with an exponential fade."""
    out, phase = [], 0.0
    n = int(RATE * seconds)
    for i in range(n):
        u = i / n
        phase += 2 * math.pi * (f0 * (f1 / f0) ** u) / RATE
        attack = min(1.0, i / (RATE * 0.004))
        out.append(shape(phase) * math.exp(-decay * u) * attack * (1 - u))
    return out


def bell(freq, seconds, partials=((1, 1.0), (2.01, 0.4), (3.02, 0.18), (5.4, 0.07))):
    out = []
    n = int(RATE * seconds)
    for i in range(n):
        t = i / RATE
        v = sum(a * math.sin(2 * math.pi * freq * k * t) * math.exp(-t * (3 + 2.2 * k) / seconds) for k, a in partials)
        out.append(v * min(1.0, i / 60) * (1 - i / n))
    return out


def pluck(freq, seconds, soft=0.5):
    """Plucked string (Karplus-Strong), close to a koto."""
    size = max(2, int(RATE / freq))
    buf = [random.uniform(-1, 1) for _ in range(size)]
    for _ in range(2):
        buf = [(buf[i] * soft + buf[i - 1] * (1 - soft)) for i in range(size)]
    out = []
    n = int(RATE * seconds)
    for i in range(n):
        v = buf[i % size]
        buf[i % size] = 0.4985 * (v + buf[(i + 1) % size])
        out.append(v * min(1.0, i / 30) * min(1.0, (n - i) / 400))
    return out


def noise(seconds, decay, smooth):
    """Filtered noise burst; a larger smooth value sounds duller."""
    out, last = [], 0.0
    n = int(RATE * seconds)
    for i in range(n):
        last += (random.uniform(-1, 1) - last) / smooth
        out.append(last * math.exp(-decay * i / n) * (1 - i / n))
    return out


def taiko(freq=78, seconds=0.5):
    t = silence(seconds)
    add(t, sweep(freq * 1.9, freq, seconds, 5), 0, 1.0)
    add(t, noise(0.05, 5, 4), 0, 0.5)
    return t


def flute(freq, seconds):
    """Soft bamboo flute: a tone with slow vibrato and a little breath."""
    out, phase = [], 0.0
    n = int(RATE * seconds)
    for i in range(n):
        t = i / RATE
        phase += 2 * math.pi * freq * (1 + 0.006 * math.sin(2 * math.pi * 5.2 * t) * min(1, t * 3)) / RATE
        env = min(1.0, t / 0.05) * min(1.0, (n - i) / (RATE * 0.12))
        out.append((math.sin(phase) + 0.22 * math.sin(2 * phase) + 0.05 * random.uniform(-1, 1)) * env)
    return out


def save(name, track, peak=0.8):
    top = max(1e-6, max(abs(v) for v in track))
    data = b''.join(struct.pack('<h', int(v / top * peak * 32767)) for v in track)
    path = os.path.join(OUT, name + '.wav')
    with wave.open(path, 'wb') as f:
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
    save('jump', mix(0.22, (sweep(300, 640, 0.2, 3), 0, 1), (noise(0.06, 4, 3), 0, 0.15)), 0.6)
    save('leap', mix(0.5, (sweep(420, 1250, 0.32, 2.5), 0, 0.7), (noise(0.45, 3, 2), 0, 0.5), (bell(1560, 0.4), 0.05, 0.25)), 0.7)
    save('land', mix(0.12, (sweep(170, 75, 0.12, 4), 0, 1), (noise(0.07, 5, 6), 0, 0.6)), 0.55)
    save('stomp', mix(0.28, (sweep(520, 130, 0.2, 3), 0, 1), (noise(0.08, 5, 3), 0, 0.5), (sweep(300, 700, 0.12, 2), 0.1, 0.4)), 0.75)
    save('hurt', mix(0.38, (sweep(420, 110, 0.36, 2.5, lambda p: math.sin(p) + 0.4 * math.sin(2 * p + 1)), 0, 1), (noise(0.2, 4, 3), 0, 0.5)), 0.75)
    save('drum', mix(0.65, (taiko(82, 0.6), 0, 1), (sweep(260, 620, 0.25, 3), 0.03, 0.18)), 0.9)
    save('lamp', mix(0.95, (noise(0.3, 3, 3), 0, 0.4), (bell(note(3), 0.8), 0.05, 0.6), (bell(note(10), 0.8), 0.14, 0.6)), 0.7)
    save('mask', mix(1.0, *[(bell(note(s), 0.6), i * 0.075, 0.6) for i, s in enumerate((3, 8, 10, 15, 20))]), 0.75)
    save('goal', mix(2.0, (taiko(80, 0.5), 0, 0.9), (taiko(80, 0.5), 0.22, 0.6), (taiko(80, 0.6), 0.44, 1),
                     *[(bell(note(s), 1.2), 0.44 + i * 0.09, 0.5) for i, s in enumerate((-2, 3, 5, 10, 15, 17, 22))]), 0.85)
    save('fail', mix(1.4, *[(flute(note(s), 0.42), i * 0.3, 0.6) for i, s in enumerate((3, -1, -2, -9))], (noise(0.7, 3, 5), 0, 0.4)), 0.65)
    save('select', mix(0.2, (sweep(900, 700, 0.06, 4), 0, 1), (bell(1180, 0.18), 0.02, 0.5)), 0.6)
    for i, s in enumerate((10, 12, 15, 17, 22)):
        save(f'fly{i + 1}', mix(0.4, (bell(note(s), 0.38), 0, 1)), 0.55)


def music():
    """Sixteen bars at a walking pace in a Japanese five-note scale (D Eb G A C), looped."""
    beat = 60 / 104
    track = silence(beat * 4 * 16)
    scale = [-19, -18, -14, -12, -9, -7, -6, -2, 0, 3, 5, 6, 10, 12, 15]
    # Koto line: (beat, scale step) for four bars; the second half varies the ending.
    a = [(0, 5), (0.5, 7), (1, 8), (2, 7), (2.5, 8), (3, 9), (4, 10), (5, 9), (5.5, 8), (6, 7),
         (8, 5), (8.5, 7), (9, 8), (10, 10), (11, 9), (12, 8), (13, 7), (13.5, 6), (14, 5)]
    b = [(0, 10), (0.5, 11), (1, 10), (2, 9), (3, 8), (4, 9), (4.5, 8), (5, 7), (6, 5),
         (8, 7), (9, 8), (9.5, 9), (10, 8), (11, 7), (12, 5), (13, 6), (14, 5)]
    for section, line in enumerate((a, b, a, b)):
        for at, step in line:
            add(track, pluck(note(scale[step]), 1.5), (section * 16 + at) * beat, 0.5, True)
    # Low strings on the first and third beat.
    for bar, root in enumerate((0, 0, 3, 0, 2, 2, 3, 0) * 2):
        for at, up in ((0, 0), (2, 5), (3.5, 5)):
            add(track, pluck(note(scale[root] - 12 + (7 if up else 0)), 1.8, 0.35), (bar * 4 + at) * beat, 0.5, True)
    # Festival drum and a wooden click.
    for bar in range(16):
        for at, gain in ((0, 0.5), (1.5, 0.22), (2, 0.38), (3.5, 0.2)):
            add(track, taiko(70, 0.45), (bar * 4 + at) * beat, gain, True)
        for at in (1, 3):
            add(track, sweep(1900, 1700, 0.05, 5), (bar * 4 + at) * beat, 0.1, True)
    # The flute answers in the second and fourth section.
    for section in (1, 3):
        for at, step, length in ((6.5, 12, 1.4), (14, 13, 0.9), (15, 12, 0.9)):
            add(track, flute(note(scale[step]), length * beat), (section * 16 + at) * beat, 0.13, True)
    save('festival', track, 0.75)


os.makedirs(OUT, exist_ok=True)
effects()
music()
