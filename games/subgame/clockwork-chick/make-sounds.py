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
random.seed(23)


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
    save('jump', mix(0.18, (sweep(420, 880, 0.16, 3), 0, 1), (bell(1760, 0.1), 0, 0.15)), 0.5)
    save('land', mix(0.09, (sweep(260, 130, 0.08, 4), 0, 1), (noise(0.05, 5, 3), 0, 0.5)), 0.45)
    save('wings', mix(0.6, *[(noise(0.05, 3, 3), i * 0.055, 0.9 - i * 0.05) for i in range(10)]), 0.45)
    save('spin', mix(0.2, (sweep(300, 900, 0.18, 1.5, saw), 0, 0.5), (noise(0.18, 2, 2), 0, 0.5)), 0.45)
    save('pound', mix(0.42, (sweep(190, 45, 0.38, 4), 0, 1.2), (noise(0.3, 6, 8), 0, 1.2), (bell(520, 0.2), 0, 0.2)), 0.85)
    save('stomp', mix(0.26, (sweep(700, 200, 0.14, 3, square), 0, 0.5), (bell(note(10), 0.22), 0.03, 0.6)), 0.6)
    save('flip', mix(0.24, (sweep(300, 760, 0.2, 2), 0, 1), (noise(0.04, 4, 2), 0, 0.4)), 0.5)
    save('crate', mix(0.34, (noise(0.3, 7, 3), 0, 1), (sweep(320, 110, 0.14, 4, square), 0, 0.5), (noise(0.12, 5, 5), 0.07, 0.8)), 0.7)
    boing = []
    phase = 0.0
    for i in range(int(RATE * 0.6)):
        u = i / (RATE * 0.6)
        phase += 2 * math.pi * (230 + 420 * u + 90 * math.sin(2 * math.pi * 15 * u) * (1 - u)) / RATE
        boing.append(square(phase) * math.exp(-3 * u) * (1 - u))
    save('boing', boing, 0.6)
    save('paper', mix(0.18, (noise(0.16, 3, 1.3), 0, 0.8), (sweep(500, 820, 0.12, 3), 0, 0.6)), 0.5)
    save('roll', mix(0.4, *[(bell(900 + 60 * (i % 2), 0.06), i * 0.06, 0.6) for i in range(6)]), 0.4)
    save('gear', mix(0.3, (bell(note(15), 0.28), 0, 1)), 0.5)
    save('key', mix(0.9, *[(bell(note(s), 0.5), i * 0.08, 0.6) for i, s in enumerate((3, 7, 10, 15, 19))]), 0.75)
    save('heart', mix(0.6, (bell(note(7), 0.4), 0, 0.7), (bell(note(14), 0.45), 0.11, 0.7)), 0.7)
    save('clock', mix(0.9, *[(bell(note(19 if i % 2 else 15), 0.12), i * 0.07, 0.7) for i in range(10)]), 0.6)
    save('hurt', mix(0.36, (sweep(620, 190, 0.3, 2.2, square), 0, 0.8), (bell(300, 0.3), 0, 0.5)), 0.65)
    save('sweeper', mix(0.42, (tone(62, 0.4, saw, 0.5), 0, 1), (noise(0.4, 1, 3), 0, 0.5)), 0.7)
    winding = [(noise(0.03, 5, 1.4), 0.06 * i, 0.7) for i in range(9)]
    save('win', mix(2.6, *winding, *[(bell(note(s), 0.9), 0.6 + i * 0.13, 0.5) for i, s in enumerate((3, 7, 10, 15, 12, 15, 19))], *[(bell(note(s), 1.0), 1.55, 0.4) for s in (3, 10, 15, 22)]), 0.8)
    save('fail', mix(1.5, *[(bell(note(s), 0.5), sum(0.16 + 0.05 * j for j in range(i)), 0.6) for i, s in enumerate((15, 12, 10, 7, 3))]), 0.65)
    save('select', mix(0.16, (bell(note(12), 0.14), 0, 1)), 0.6)


HAT = noise(0.04, 5, 1.05)
TICK = mix(0.05, (bell(2100, 0.045), 0, 0.8))
THUD = mix(0.16, (sweep(130, 55, 0.15, 4), 0, 1))
CLAP = mix(0.12, (noise(0.11, 6, 1.7), 0, 1))
HITS = {'h': HAT, 't': TICK, 'k': THUD, 's': CLAP}


def tune(name, tempo, meter, chords, lines, bass, chord_beats, drums, length=1.0):
    """A looping music box tune. chords: one list of notes per bar; lines: (bar, beat, semitone); bass and chord_beats: beats in a bar."""
    beat = 60 / tempo
    track = silence(beat * meter * len(chords))
    for bar, chord in enumerate(chords):
        for at in bass:
            add(track, tone(note(chord[0] - 24), beat * 0.6, math.sin, 3), (bar * meter + at) * beat, 0.5, True)
        for at in chord_beats:
            for s in chord:
                add(track, bell(note(s - 12), beat * 0.9), (bar * meter + at) * beat, 0.13, True)
        for at, kind, gain in drums:
            add(track, HITS[kind], (bar * meter + at) * beat, gain, True)
    for bar, at, semi in lines:
        add(track, bell(note(semi + 12), beat * 2.2 * length), (bar * meter + at) * beat, 0.34, True)
        add(track, tone(note(semi), beat * 0.8 * length, math.sin, 2.5), (bar * meter + at) * beat, 0.16, True)
    save(name, track, 0.72)


def major(root):
    return (root, root + 4, root + 7)


def minor(root):
    return (root, root + 3, root + 7)


def spread(*parts):
    """Lay parts of four bars each one after the other."""
    return [(bar + 4 * i, at, s) for i, part in enumerate(parts) for bar, at, s in part]


def music():
    # A bouncy walk in F major for the toy shelves.
    f = [major(-4), minor(-7), major(1), major(3)]
    a = [(0, 0, -4), (0, .5, 0), (0, 1, 3), (0, 2, 8), (0, 3, 3), (1, 0, 5), (1, 1, 0), (1, 1.5, 0), (1, 2, 5), (1, 3, 3),
         (2, 0, 1), (2, .5, 5), (2, 1, 8), (2, 2, 10), (2, 3, 8), (3, 0, 7), (3, 1, 3), (3, 2, 10), (3, 2.5, 8), (3, 3, 7)]
    b = [(0, 0, 8), (0, 1.5, 12), (0, 2, 10), (0, 3, 8), (1, 0, 5), (1, 1.5, 8), (1, 2, 12), (2, 0, 13), (2, 1, 12), (2, 2, 8), (2, 3, 5), (3, 0, 7), (3, .5, 8), (3, 1, 10), (3, 2, 3), (3, 3, 7)]
    walk = [(0, 'k', 0.5), (2, 'k', 0.45), (1, 's', 0.12), (3, 's', 0.14)] + [(i / 2, 't', 0.05) for i in range(8)]
    tune('shelf', 126, 4, f * 4, spread(a, b, a, b), (0, 2), (1, 1.5, 3), walk)
    # Ticking machinery in A minor for the conveyor road.
    m = [minor(0), major(-4), major(-9), major(-5)]
    c = [(0, 0, 0), (0, .5, 0), (0, 1, 7), (0, 1.5, 3), (0, 2.5, 0), (0, 3, 3), (1, 0, 3), (1, .5, 3), (1, 1, 8), (1, 1.5, 3), (1, 2.5, 0), (1, 3, 2),
         (2, 0, 3), (2, 1, 7), (2, 1.5, 10), (2, 2.5, 7), (2, 3, 3), (3, 0, 2), (3, 1, 7), (3, 1.5, 11), (3, 2.5, 7), (3, 3, 2)]
    d = [(0, 0, 12), (0, 1, 10), (0, 1.5, 7), (0, 2.5, 3), (1, 0, 8), (1, 1, 7), (1, 1.5, 3), (1, 2.5, 0), (2, 0, 10), (2, 1, 7), (2, 2, 3), (2, 3, 7), (3, 0, 11), (3, 1, 7), (3, 2, 2), (3, 3, 5)]
    work = [(i, 'k', 0.5) for i in range(4)] + [(1, 's', 0.2), (3, 's', 0.2)] + [(i / 4, 't', 0.05 if i % 4 else 0.12) for i in range(16)]
    tune('belt', 122, 4, m * 4, spread(c, d, c, d), (0, 1.5, 2.5), (.5, 2), work)
    # A slow waltz in E flat for the tower.
    w = [major(6), minor(3), major(-1), major(1)]
    e = [(0, 0, 10), (0, 1, 13), (0, 2, 18), (1, 0, 15), (1, 2, 13), (2, 0, 11), (2, 1, 13), (2, 2, 15), (3, 0, 13), (3, 1, 8), (3, 2, 5)]
    g = [(0, 0, 18), (0, 2, 17), (1, 0, 15), (1, 1, 10), (1, 2, 15), (2, 0, 18), (2, 1, 15), (2, 2, 11), (3, 0, 13), (3, 2, 12)]
    tune('tower', 148, 3, w * 4, spread(e, g, e, g), (0,), (1, 2), [(0, 'k', 0.35), (1, 't', 0.08), (2, 't', 0.08)], 1.4)
    # Running from the sweeper.
    n = [minor(-7), minor(-7), major(-11), major(-9)]
    h = [(0, 0, 5), (0, .5, 8), (0, 1, 12), (0, 1.5, 8), (0, 2, 5), (0, 2.5, 8), (0, 3, 12), (0, 3.5, 14), (1, 0, 15), (1, 1, 12), (1, 2, 8), (1, 2.5, 7), (1, 3, 5),
         (2, 0, 1), (2, .5, 5), (2, 1, 8), (2, 1.5, 5), (2, 2, 13), (2, 3, 12), (3, 0, 10), (3, .5, 7), (3, 1, 3), (3, 1.5, 7), (3, 2, 10), (3, 3, 12)]
    rush = [(i, 'k', 0.6) for i in range(4)] + [(i + 0.5, 'h', 0.3) for i in range(4)] + [(1, 's', 0.3), (3, 's', 0.3), (3.5, 's', 0.2)]
    tune('chase', 168, 4, n * 3, spread(h, h, h), (0, .5, 1.5, 2, 2.5, 3.5), (.5, 1.5, 2.5, 3.5), rush, 0.8)


os.makedirs(OUT, exist_ok=True)
effects()
music()
