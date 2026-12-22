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
random.seed(41)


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


def pop(f0, f1, seconds):
    """A soft, wet pop: the sound of mochi."""
    return mix(seconds + 0.04, (sweep(f0, f1, seconds, 3), 0, 1), (noise(0.03, 4, 4), 0, 0.5))


def effects():
    save('throw', mix(0.34, (noise(0.3, 2, 2.5), 0, 0.9), (sweep(260, 620, 0.26, 2), 0, 0.5), (noise(0.03, 5, 3), 0, 0.8)), 0.5)
    save('stick', mix(0.24, (pop(520, 170, 0.13), 0, 1), (pop(300, 460, 0.07), 0.11, 0.45)), 0.65)
    save('glue', mix(0.75, (pop(520, 170, 0.13), 0, 1), (bell(note(10), 0.5), 0.08, 0.5), (bell(note(17), 0.5), 0.17, 0.5)), 0.7)
    save('undo', mix(0.2, (pop(200, 560, 0.15), 0, 1)), 0.5)
    save('go', mix(0.6, (bell(note(5), 0.4), 0, 0.7), (bell(note(12), 0.45), 0.12, 0.7), (noise(0.05, 4, 3), 0, 0.6)), 0.6)
    save('bump', mix(0.13, (sweep(210, 95, 0.11, 4), 0, 1), (noise(0.03, 5, 4), 0, 0.6)), 0.6)
    save('creak', mix(0.42, *[(sweep(170 + 14 * (i % 3), 210 + 9 * i, 0.05, 3, saw), i * 0.042 + 0.004 * (i % 2), 0.6 - i * 0.04) for i in range(9)]), 0.3)
    save('win', mix(2.3, *[(bell(note(s), 0.9), i * 0.12, 0.5) for i, s in enumerate((5, 7, 9, 12, 14, 17))], *[(bell(note(s), 1.4), 0.86, 0.4) for s in (5, 9, 12, 21)], (THUD, 0, 1), (THUD, 0.86, 1.2)), 0.8)
    save('fail', mix(1.1, (sweep(520, 180, 0.4, 1.5), 0, 0.6), (pop(300, 90, 0.18), 0.4, 1), (bell(note(0), 0.5), 0.55, 0.4), (bell(note(-4), 0.5), 0.72, 0.4)), 0.6)
    save('select', mix(0.2, (bell(note(12), 0.18), 0, 1), (pop(420, 620, 0.06), 0, 0.4)), 0.6)
    save('move', mix(0.09, (bell(note(7), 0.08), 0, 1)), 0.45)
    save('hint', mix(0.9, *[(bell(note(s), 0.5), i * 0.1, 0.6) for i, s in enumerate((9, 14, 21))]), 0.6)


def music():
    # An unhurried evening walk on a five-note scale (F G A C D).
    f = [major(-4), minor(5), major(1), major(3)]
    a = [(0, 0, 0), (0, 1, 3), (0, 1.5, 5), (0, 2.5, 3), (0, 3, 0), (1, 0, -2), (1, 1.5, 0), (1, 2, 5), (2, 0, 8), (2, 1, 5), (2, 1.5, 3), (2, 3, 5), (3, 0, 3), (3, 2, -2), (3, 3, 0)]
    b = [(0, 0, 8), (0, .5, 10), (0, 1, 8), (0, 2, 5), (0, 3, 3), (1, 0, 5), (1, 1, 8), (1, 2, 12), (1, 3, 10), (2, 0, 8), (2, 1.5, 5), (2, 2.5, 3), (3, 0, 0), (3, 1, 3), (3, 2, 10), (3, 3, 8)]
    stroll = [(0, 'k', 0.45), (2.5, 'k', 0.35), (1, 't', 0.12), (3, 't', 0.12), (2, 'h', 0.1)]
    tune('dusk', 96, 4, f * 4, spread(a, b, a, b), (0, 2), (.5, 1.5, 3), stroll, 1.2)
    # Moonlight in D minor, slower and wider.
    m = [minor(5), major(1), major(-4), major(3)]
    c = [(0, 0, 5), (0, 2, 8), (0, 3, 12), (1, 0, 10), (1, 1.5, 8), (1, 2, 5), (2, 0, 3), (2, 1, 5), (2, 2, 8), (3, 0, 10), (3, 2, 7), (3, 3, 3)]
    d = [(0, 0, 12), (0, 1.5, 15), (0, 2, 17), (1, 0, 13), (1, 2, 12), (1, 3, 8), (2, 0, 12), (2, 1, 8), (2, 2, 3), (2, 3, 5), (3, 0, 7), (3, 1.5, 10), (3, 2, 3)]
    tune('moon', 80, 4, m * 4, spread(c, d, c, d), (0, 2.5), (1, 2, 3.5), [(0, 'k', 0.4), (3, 't', 0.1), (1.5, 't', 0.06)], 1.5)


os.makedirs(OUT, exist_ok=True)
effects()
music()
