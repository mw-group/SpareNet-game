"""Ricewarden | The Upper Ditch. Run with python3 make.py [folder]."""
import json
import math
import sys
import time
import wave
from pathlib import Path

import numpy as np

SR = 44100
TAU = 2 * np.pi
rng = np.random.default_rng(725311)
rand = rng.uniform
sin = np.sin
exp = np.exp


def frames(seconds):
    return int(round(SR * seconds))


def clock(seconds):
    return np.arange(frames(seconds)) / SR


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def rise(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def edges(t, attack=.001, release=.012):
    return rise(t / attack) * rise((t[-1] - t) / release)


def phase(freq):
    return np.cumsum(freq) * (TAU / SR)


def drift(t, speed):
    grid = np.arange(0, t[-1] + 2 / speed, 1 / speed)
    return np.interp(t, grid, rng.normal(size=len(grid)))


def noise(t, *bands):
    # Sum log-frequency bands, specified by center, octave width (sigma), gain.
    size = len(t)
    n = 1 << (size - 1).bit_length()
    f = np.fft.rfftfreq(n, 1 / SR)
    lf = np.log2(f + 1)
    curve = sum(a * exp(-.5 * ((lf - math.log2(c)) / w) ** 2)
                for c, w, a in bands)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * curve)[:size]
    return y / (np.std(y) + 1e-10)


def mode(t, f, decay, bend=0, slide=.012, start=.00065):
    return (sin(TAU * f * (t + bend * slide * (1 - exp(-t / slide))))
            * exp(-t / decay) * rise(t / start))


def impact(f, duration, material='wood', bite=1):
    # Ring times and relative mode amplitudes for several different contacts.
    modes = {
        'wood': [(1, 1, .031), (1.52, .58, .021), (2.67, .52, .017),
                 (3.88, .35, .011), (6.12, .24, .009)],
        'stone': [(1, .68, .043), (1.37, .59, .032), (2.2, .51, .025),
                  (3.36, .32, .024), (4.18, .19, .014)],
        'tube': [(1, 1, .092), (2.06, .22, .041), (2.92, .42, .039),
                 (4.77, .29, .022), (6.6, .13, .018)],
        'skin': [(1, 1, .075), (1.55, .47, .047), (2.03, .38, .026),
                 (2.64, .19, .018), (4.5, .09, .012)]}
    t = clock(duration)
    y = sum(a * mode(t, r * f * rand(.989, 1.011), d, .12 if material == 'skin' else .026)
            for r, a, d in modes[material] if r * f < 15500)
    s = t[:frames(.036)]
    y[:len(s)] += bite * .54 * noise(s, (1750, .82, 1), (4600, .45, .35)) * exp(-s / .005)
    return y * edges(t, .00045, .012)


def string(f, hold, strength, bass=False):
    # A pick sets two slightly mistuned transverse polarisations in motion.
    t = clock(hold + (.16 if bass else .30))
    p = TAU * f * (t + .00034 * (1 - exp(-t * 46)) + .000052 * sin(27 * t))
    pick = rand(.135, .208) if not bass else rand(.21, .29)
    y = np.zeros_like(t)
    for i in range(1, min(15 if bass else 10, int(14500 / f)) + 1):
        body = 1 + .55 * exp(-((i*f - (235 if bass else 690)) / (105 if bass else 220))**2)
        gain = body * np.sin(np.pi * i * pick) / (i ** (1.35 if bass else 1.16))
        life = (.41 if bass else .76) * (220 / f) ** .16 / (1 + (i - 1) * .41)
        q = p * i * (1 + (.000024 if bass else .000078) * i*i)
        y += gain * exp(-t / life) * (sin(q) + .29 * sin(q * 1.00148 + .37))
    s = t[:frames(.125)]
    y[:len(s)] += .16 * impact(123 if bass else 357, len(s)/SR, 'wood', strength)
    y[:len(s)] += .073 * noise(s, (1150, .76, 1), (3400, .45, .31)) * exp(-s / .012)
    return y * edges(t, .0023 if bass else .001, .16 if bass else .30)


def bar(f, hold, strength, metal=False):
    t = clock(hold + .15)
    ratios = (1, 2.006, 2.986, 4.18, 5.43, 7.8) if metal else (1, 2.02, 3.94, 5.72, 8.7)
    weights = (1, .38, .22, .11, .13, .055) if metal else (1, .14, .31, .12, .066)
    y = np.zeros_like(t)
    for j, (r, a) in enumerate(zip(ratios, weights)):
        if f*r > 16000:
            continue
        d = (.55 if metal else .245) * (485/f)**.32 / (1 + (.52 if metal else 1.7) * j)
        y += a * (strength if j else 1) * mode(t, f*r, d, .003, .01, .002)
        if metal:
            y += a * .29 * mode(t, f*r + 2.1, d*.7)
    s = t[:frames(.065)]
    y[:len(s)] += .105 * impact(f*.54, len(s)/SR, 'stone' if metal else 'wood', strength)
    return y * edges(t, .001, .15)


def wind(f, hold, strength, reed=False, scoop=.038, fall=0):
    # Breath pressure controls pitch, harmonic balance, lip noise and vibrato.
    t = clock(hold + (.21 if reed else .115))
    breath = drift(t, 11)
    rate = rand(4.65, 5.55)
    vib = sin(TAU * rate * t + .19 * drift(t, 4)) * rise((t-.085)/.32)
    pitch = (1 - scoop * exp(-t/.025) + .00145 * breath + (.002 if reed else .0047)*vib
             - (.007 + fall) * rise((t - hold * .66) / (hold*.36+.01)))
    p = phase(f * pitch)
    amp = (.79 + .19 * sin(np.pi * t / t[-1]) + .035*breath + .042*vib)
    air = noise(t, (f*1.04, .13, .85), (f*2.02, .21, .45), (3340, .62, .19))
    if reed:
        y = sin(p) + .23*sin(2*p+.5) + .21*sin(3*p) + .083*sin(4*p) + .06*sin(5*p)
        y += .42*sin(p*1.0037) + .09*sin(3.01*p) + .023*air
        return y * amp * edges(t, min(.13, hold*.58), .21)
    jet = (.72 + .26*strength + .085*breath) * (.78+.22*rise(t/.08))
    y = sin(p) + jet * (.32*sin(2*p+.5) + .125*sin(3*p+.2) + .047*sin(4*p+1))
    y += (.082 + .188*exp(-t/.038) + .05*rise((t-hold)/.08)) * air
    return y * amp * edges(t, min(.037, hold*.32), .115)


def seedbrush(d, deep=False):
    t = clock(d)
    a = noise(t, (730 if deep else 3600, .55, 1), (6900, .32, .3))
    return a * (.56 + .21 * drift(t, 245)) * edges(t, .18*d, .78*d)


def room(y, length, wet, loop):
    # Early reflections followed by a diffuse, high-frequency damped tail.
    # Fold the linear convolution back onto the loop at sample precision.
    t = clock(length)
    n = len(y)
    m = 1 << (n + len(t) - 2).bit_length()
    mono = np.fft.rfft(y.mean(axis=1), m)
    for side in range(2):
        ir = noise(t, (670, 1.1, 1), (3000, .53, .26)) * exp(-6*t/length) * rise((t-.014)/.042)
        ir /= np.linalg.norm(ir)
        for delay, level in ((.012, .44), (.026, -.32), (.043, .28), (.078, .27), (.115, .22)):
            ir[frames(delay * rand(.88, 1.12))] += level
        z = np.fft.irfft(mono * np.fft.rfft(ir, m))
        y[:, side] += wet * z[:n]
        if loop:
            y[:len(t)-1, side] += wet * z[n:n+len(t)-1]


class Mix:
    def __init__(self, duration, loop=False):
        self.y = np.zeros((frames(duration), 2))
        self.loop = loop
        self.duration = duration

    def put(self, at, sound, gain=1, pan=0):
        pos = frames(at)
        if self.loop:
            pos %= len(self.y)
        if pos < 0 or pos >= len(self.y):
            return
        n = min(len(sound), len(self.y)-pos)
        for i, a in enumerate((1-pan, 1+pan)):
            scale = gain * math.sqrt(a)
            self.y[pos:pos+n, i] += scale * sound[:n]
            if self.loop and n < len(sound):
                self.y[:len(sound)-n, i] += scale * sound[n:]

    def note(self, at, name, key, hold, gain, pan=0, **kw):
        f = hz(key + rand(-.024, .024))
        strength = min(1.2, .65 + gain)
        if name in ('silk', 'bass'):
            sound = string(f, hold, strength, name=='bass')
        elif name in ('flute', 'reed'):
            sound = wind(f, hold, strength, name=='reed', **kw)
        else:
            sound = bar(f, hold, strength, name=='bell')
        self.put(at, sound, gain, pan)


def kcurve(freq):
    # Squared response of the BS.1770 filters at 44.1 kHz.
    z = np.exp((-2j*np.pi/SR) * freq)
    pre = (1.53084123 - 2.65097999*z + 1.16907908*z*z) / (1 - 1.66365511*z + .71259543*z*z)
    high = (1-z)**2 / (1 - 1.98916967*z + .98919904*z*z)
    return abs(pre*high)**2


def level(y, music):
    # 100 ms maximum for effects, integrated 400 ms blocks for music.
    size = 131072 if music else 32768
    curve = np.sqrt(kcurve(np.fft.rfftfreq(size, 1/SR)))
    power = np.empty(len(y))
    step = size-4096
    for start in range(0, len(y), step):
        offset = max(0, start-2048)
        a = y[offset:start+step]
        weighted = np.fft.irfft(np.fft.rfft(a, size, axis=0)*curve[:, None], axis=0)
        power[start:start+step] = (weighted[start-offset:len(a)]**2).sum(axis=1)
    acc = np.r_[0, np.cumsum(power)]
    n = frames(.4 if music else .1)
    blocks = (acc[n:] - acc[:-n])[::frames(.1 if music else .005)] / n
    value = np.mean(blocks[blocks > .1*np.mean(blocks)]) if music else max(blocks)
    return -.691 + 10*np.log10(value)


def tame(y, ceiling, loop):
    # Stereo linked. Interpolate across 5 ms blocks, anticipating the peak
    # by two blocks. A cosine release makes the gain continuous over bar one.
    hop = 210
    n = (len(y)+hop-1)//hop
    pad = np.pad(abs(y).max(axis=1), (0,n*hop-len(y)))
    peaks = pad.reshape(n,hop).max(axis=1)
    dip = np.maximum(0, 1-ceiling/np.maximum(peaks, 1.e-8))
    if not dip.any():
        return
    extend = np.pad(dip,(20,20),mode='wrap' if loop else 'constant')
    gain = np.zeros(n+1)
    for k in range(-3,19):
        weight = .5+.5*np.cos(np.pi*(max(0,k-1)/18 if k>0 else -k/4))
        gain = np.maximum(gain,weight*extend[20-k:21+n-k])
    y *= (1-np.interp(np.arange(len(y)),np.arange(n+1)*hop,gain))[:,None]


def write(out, name, mix, target, wet=.085, length=.35):
    y = mix.y
    room(y, length, wet, mix.loop)
    if not mix.loop:
        y *= edges(np.arange(len(y))/SR, .00045, min(.065, mix.duration*.14))[:, None]
    y *= 10**((target-level(y, mix.loop))/20)
    if mix.loop or name.startswith('eat'):
        tame(y, .46 if mix.loop else .225, mix.loop)
        y *= 10**((target-level(y, mix.loop))/20)
    # Soft knee on the very top of individual transients only.
    knee = .55
    hot = abs(y) > knee
    y[hot] = np.sign(y[hot]) * (knee + .215*np.tanh((abs(y[hot])-knee)/.215))
    # Triangular dither at the final quantization step.
    pcm = np.rint(y*32767 + rng.random(y.shape) - rng.random(y.shape)).astype('<i2')
    if not mix.loop:
        pcm[[0, -1]] = 0
    with wave.open(str(out / (name+'.wav')), 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', 'NONE'))
        w.writeframes(pcm.tobytes())

# D major. Each melody token is a degree with an optional length in eighths.
# A dot is a rest. A slash adds a crushed grace note.
def degree(i):
    octaves, step = divmod(i-1, 7)
    return 62 + 12*octaves + (0, 2, 4, 5, 7, 9, 11)[step]


CHORD = {
    # Bass, four inner voices from low to high, moving bass note.
    'D': (38, (54, 57, 62, 64), 45),
    'G': (43, (55, 59, 62, 69), 38),
    'b': (47, (54, 57, 62, 66), 42),
    'A': (45, (52, 57, 61, 64), 40),
    's': (45, (52, 57, 62, 64), 40),
    'e': (40, (55, 59, 62, 66), 47),
    'F': (42, (54, 57, 62, 69), 45),
    'g': (47, (55, 59, 62, 67), 43),
    'C': (49, (52, 57, 61, 64), 45),
    'h': (42, (54, 57, 61, 64), 49),
    'a': (45, (54, 57, 62, 66), 38),
}

LOOK = [
    '3 5 6:2 5 2:2 3', '1:4 .:2 2 3',
    '5:3 3 2 1 2:2', '0:3 .:2 1 2 5',
    '3 5 6:2 5 2:2 3', '4:3 3 2 1 -1:2',
    '1 2 3:2 . 2 1 0', '1:4 .:4',
    '6:3 5 3:2 2 1', '2:4 . 3 5 6',
    '7/8:3 6 5:2 3:2', '2:3 .:2 3 4 5',
    '6:2 8 9:3 8 6', '5:3 3 2:2 1:2',
    '2:3 4 3 2 1:2', '0:4 .:2 1 2',
    '3 5 5/6:2 5 2:2 3', '1:3 . 1 2 3 4',
    '5:3 6 8:2 6 5', '2:4 .:2 2 5',
    '3 5 6:2 8 9:2 8', '6:3 5 3:2 2 1',
    '2:2 3 4 5:2 2:2', '1:4 .:4'
]
LOOK_H = 'D G b A F G sA D g A F b G F e A D G b s F G eA Da'
RUN = [
    '3 5 6:2 5 2:2 3', '1:3 . 2 3 4 6',
    '5:2 3 2 . 1 2 3', '2:3 . 2 3 5 2',
    '3 5 6:2 5 2:2 3', '4:2 3 2 1:2 -1 1',
    '2 3 4:2 3 2 1 0', '1:3 .:2 3 5 6',
    '8:2 6 5 . 3 5 6', '9:2 7 5 . 2 3 5',
    '6:3 5 3 2 1 2', '3:3 .:2 3 4 5',
    '6 8 9:2 8 6 5:2', '3 5 7:2 6 5 3:2',
    '4 6 5 4 3 2 1 2', '0:3 .:3 1 2',
    '3 5 6:2 5 2:2 3', '1:2 . 1 2 3 4 6',
    '5:3 6 8 6 5 3', '2:3 . 5 6 7 9',
    '8:2 6 5 6:2 8 9', '10:3 9 8:2 6 5',
    '6 5 4 3 2:2 0:2', '1:4 .:4',
    '.:2 6:3 5 3 2', '1:3 . 2:3 3',
    '5:3 3 2 1 -1:2', '0:4 .:4',
    '6:3 8 9:2 8 6', '5:3 3 2:3 1',
    '2 4 6:2 5:2 4:2', '2:3 .:2 1 2 5',
    '3 5 5/6:2 5 2:2 3', '1:3 . 2 3 4 6',
    '5:2 3 5 8:2 6 5', '9:3 . 7 6 5 2',
    '3 5 6:2 8 9:2 8', '6 5 3:2 4 3 2 1',
    '2:2 3 4 5:2 2 0', '1:3 .:2 5 2 1'
]
RUN_H = ('D G b A F G eA D G A b F G h e A '
         'D G b A g F eA D b G e A G F e sA D G b C F G eA Da')


def play_score(busy):
    melody = RUN if busy else LOOK
    changes = (RUN_H if busy else LOOK_H).split()
    assert len(changes) == len(melody)
    beat = 60 / (128 if busy else 96)
    m = Mix(len(melody)*beat*4, True)
    # Timing offsets are shared across the ensemble. Eighth notes lean back.
    offsets = rng.normal(0, .006, 8*len(melody))
    # Let the last few notes of long phrases settle before the next pickup.
    for bar_index in (7, 15, 23, 31, 39):
        if bar_index < len(melody):
            offsets[bar_index*8:bar_index*8+8] += np.array([0,1,3,7,13,19,15,7])*.001
    for i, (tune, harmony) in enumerate(zip(melody, changes)):
        phrase, j = divmod(i, 8)
        open_air = busy and phrase == 3
        drive = busy and not open_air
        size = ([.91, .94, 1, .81, 1.03] if busy else [.90, .97, .94])[phrase]
        size *= (1, .96, 1.01, .93, 1.04, 1.02, 1.05, .88)[j]

        def when(u):
            delay = (.027 if busy else .041) if u % 2 == 1 else 0
            return ((i*8 + u + delay)*beat*.5 +
                    offsets[(i*8 + int(u)) % len(offsets)] + rand(-.005, .005))

        def note(u, voice, pitch, beats, gain, pan, delay=0, **kw):
            m.note(when(u)+delay, voice, pitch, beat*beats,
                   size*gain*rand(.936, 1.055), pan, **kw)

        lead = (['flute', 'silk', 'flute', 'flute', 'flute'] if busy
                else ['silk', 'flute', 'flute'])[phrase]
        if open_air and j < 4:
            lead = 'silk'
        u = 0
        for token in tune.split():
            word, _, span = token.partition(':')
            d = int(span or 1)
            if word != '.':
                tones = list(map(int, word.split('/')))
                pitch = degree(tones[-1])
                weight = 1 if u in (0, 4) else .91 if d > 1 else .8
                weight *= .90 if pitch >= 74 else 1
                if len(tones) > 1:
                    note(u, lead, degree(tones[0]), .095, .25, -.08, -.065)
                if lead == 'flute':
                    note(u, lead, pitch, d*.466-.057, .44*weight, -.09,
                         scoop=.054 if u == 0 or len(tones)>1 else .019)
                else:
                    note(u, lead, pitch, d*.48+.17, (.615 if drive else .69)*weight, -.17)
                if (j in (0, 4) and u in (0, 1, 2)) or (j==7 and u==0):
                    note(u, 'bell', pitch+12, .61, .092*weight, .34, .014)
                if busy and phrase in (2, 4) and (d > 1 or j in (4, 6)):
                    note(u, 'wood', pitch-12, .53, .33*weight, .23, .01)
            u += d
        assert u == 8, (i, tune)

        # Bass and interlocking strings. Change the pattern at the half bar.
        for half in range(2):
            root, voices, fifth = CHORD[harmony[min(half, len(harmony)-1)]]
            k = half*4
            walking = half and len(harmony)==1
            bottom = fifth if walking else root
            if not half or drive or len(harmony)==2 or j in (2, 5, 6):
                note(k, 'bass', bottom, .93 if drive else 1.67,
                     (.596 if drive else .611)*(.79 if walking else 1), -.025)
            if drive and half and j in (1, 3, 5, 6, 7):
                nextroot = CHORD[changes[(i+1)%len(changes)][0]][0]
                note(7, 'bass', nextroot-2 if nextroot in (40,45,47) else root, .36, .41, 0)
            if not half or len(harmony)>1:
                if not drive or phrase >= 2 or j in (0, 3, 6):
                    duration = (2 if len(harmony)>1 else 4) - (.65 if drive else .29)
                    for v, pan in zip((0, 1, 2), (-.52, .29, .53)):
                        note(k, 'reed', voices[v], duration, .062 if drive else .075, pan,
                             .032 + .018*v, scoop=.008)
            if drive:
                for off, v, g in ((0, 0, .245), (2, 2, .26), (2, 1, .22)):
                    note(k+off, 'silk', voices[v], .27 if off else .56,
                         g, .41, .011*v)
                if j != 7 or not half:
                    note(k+1, 'wood', voices[1+half], .48, .195, -.43)
                    if (i+half)%3 or j==6:
                        note(k+3, 'wood', voices[3-half], .42, .149, -.32)
            else:
                pattern = ((0, 2, 3, 1), (1, 2, 0, 3), (0, 1, 3, 2))[i % 3]
                for off in range(4):
                    v = pattern[(off+half)%4]
                    if off == 3 and (j+half)%3 or (off==1 and j in (3, 7)):
                        continue
                    if j==7 and half and off>0:
                        continue
                    note(k+off, 'wood' if lead=='silk' else 'silk', voices[v],
                         .96, (.223, .151, .189, .148)[off]*(1.15 if lead=='silk' else 1), .42-.08*v)
        # A short counterline on the return of the tune. Let it cross from
        # the left bank to the right as the last answer climbs.
        if phrase == (4 if busy else 2) and j in (0, 1, 2, 4, 5):
            echo = {0: [(3,1,1.44),(6,-2,.72)],
                    1: [(0,-1,1.91),(5,1,1.1)],
                    2: [(1,3,1.32),(4,1,1.53)],
                    4: [(3,1,.94),(5,3,1.25)],
                    5: [(0,4,1.56),(4,1,1.31)]}
            for off, p, dur in echo[j]:
                note(off,'reed',degree(p),dur,.112,-.43+j*.166,.018)
        # Answers in the holes at the ends of phrases.
        answers = ({1: (3,[3]), 3: (3,[6,5,3]), 7: (3,[5,6]),
                    11: (3,[6,5]), 15: (3,[5,2,0]), 19: (3,[2,5]),
                    23: (3,[3,5,6,5]), 27: (3,[2,3,5,2]), 31: (3,[5,2]),
                    35: (3,[5,2]), 39: (3,[3,5])} if busy else
                   {1: (3,[5,6,5]), 3: (3,[2,5]), 7: (3,[5,3,2,1]),
                    9: (3,[5,2]), 11: (3,[6,5]), 15: (3,[5,2,0]),
                    19: (3,[5,6,5]), 23: (3,[5,3,2])})
        if i in answers:
            offset, call = answers[i]
            for x, p in enumerate(call):
                voice = 'flute' if lead=='silk' else 'silk'
                note(offset+x, voice, degree(p), .43 if x<len(call)-1 else .69,
                     (.207 if voice=='flute' else .35), -.4, .028)

        def drum(u, f, vol, kind, pan):
            m.put(when(u), impact(f*rand(.96,1.04), .32, kind, .38),
                  vol*size*rand(.89,1.07)*(1.35 if drive else 1.1), pan)

        if drive:
            for x in range(8):
                if j==7 and x in (4, 5):
                    continue
                m.put(when(x)-.029, seedbrush(rand(.084,.134)),
                      (.045 if x%2 else .029)*size, .47)
            drum(0, 105, .34, 'skin', 0)
            drum(4 if j%3 else 3, 117, .255, 'skin', -.12)
            for off in (2, 6):
                drum(off, 418 if off==2 else 492, .127, 'wood', -.43)
                m.put(when(off)-.028, seedbrush(.158, True), .048, -.27)
            if j in (3, 7):
                for x, f in enumerate((167, 196, 236)):
                    drum(6+x*.5, f, .128+.021*x, 'skin', -.23+.23*x)
        elif phrase or j >= 4:
            if j != 7:
                drum(0, 126, .15, 'skin', 0)
                m.put(when(4)-.06, seedbrush(.24, True), .033, -.38)
            if j%2 == 0:
                drum(6, 343, .065, 'tube', .4)

    # Small eddies in two banks of the stream, low in the score.
    for side in (-.68, .68):
        for index in range(0, int(m.duration), 3):
            t = clock(4)
            brook = noise(t, (570,.8,1), (3100,.78,.36))
            m.put(index, brook*edges(t,.96,1)*(.84+.15*drift(t,6)),
                  .006 if busy else .013, side)
    for _ in range(43 if busy else 88):
        m.put(rand(0,m.duration), drop(rand(420,1470), rand(.012,.032)),
              rand(.012,.041), rand(-.66,.66))
    return m


def drop(f, d, lift=.29):
    # The air pocket shrinks as it detaches. Pitch rises with the inverse radius.
    t = clock(d*4.4)
    q = phase(f * (1 + lift*(1-exp(-t/(1.6*d)))))
    return (sin(q) + .125*sin(2.06*q)) * exp(-t/d) * edges(t,.0018,.013)


def water(m, at, length, power=1, scale=1, opening=.05, close=.7, spray=1, count=20):
    # Separate pressure, aerated spray, and individual glints of water.
    t = clock(length)
    env = edges(t, length*opening, length*close)
    for center, width, amp, pan in ((424,.87,.32,0), (1610,.72,.22,.31), (3780,.63,.13,-.39)):
        a = noise(t, (center*scale,width,1))
        a *= (.87+.14*drift(t,52)+.09*drift(t,147))
        m.put(at, a*env, power*amp*(spray if center>600 else 1), pan)
    for _ in range(count):
        time = length*rand(.002,.84)
        f = scale * np.exp(rand(math.log(335),math.log(2250)))
        d = rand(.009,.032)*math.sqrt(640/f)
        g = power * rand(.11,.41)*env[frames(time)]
        m.put(at+time, drop(f,d,rand(.12,.51)), g,rand(-.54,.54))


def scrape(d, direction=1):
    # Stick and slip under pressure, with the board resonating between slips.
    t = clock(d)
    h = t/d if direction>0 else 1-t/d
    squeak = phase((180+154*h) * (1+.034*drift(t,91)))
    friction = noise(t, (632,.46,1), (1980,.58,.44))
    y = ((.42 + .34*sin(phase(44+61*h))) * (.68*friction + .35*sin(squeak)
         + .33*sin(2*squeak) + .19*sin(3*squeak+.41)) + .21*friction)
    return y * edges(t,.002,.038)


def gates(out):
    for v, color in enumerate((1.,1.09,.934), 1):
        m = Mix(.50)
        release = (.109,.093,.128)[v-1]
        m.put(0, impact(292*color,.16), .81)
        m.put(.014, scrape(release+.025), .71, -.15)
        m.put(release, impact(504*color,.19,'tube'), .56, .11)
        m.put(release+.023, impact(216*color,.19), .61)
        water(m, release-.025, .5-release+.025, 1.05, color, .24, .65, .87, 33)
        m.put(release+.065, drop(352*color,.036,.55), .51)
        write(out,'gateup'+str(v),m,-20.25,.104,.38)

        m = Mix(.35)
        stop = (.114,.128,.099)[v-1]
        water(m,0,stop+.041,.88,color,.025,.31,.67,8)
        m.put(0,scrape(stop+.017,-1),.63,.13)
        m.put(stop-.008,impact(263*color,.2,'wood'),.69,-.08)
        m.put(stop,impact(155*color,.226,'skin'),.89)
        m.put(stop+.022,impact(388*color,.16,'wood'),.54,.14)
        m.put(stop+.065,drop(457*color,.017),.29,.28)
        write(out,'gatedown'+str(v),m,-20.25,.083,.3)

    m = Mix(.5)
    m.put(0,impact(247,.15),.87)
    m.put(.009,scrape(.115),.61)
    # Two short rasps of the cricket against the stalled lever.
    for pos, pitch in ((.073,812),(.224,1045)):
        t = clock(.14)
        p = phase(pitch*(1+.28*sin(22*t)+.018*drift(t,88)))
        y = (sin(p)+.33*sin(1.97*p)+.19*sin(3*p)) * (.63+.32*sin(2*np.pi*63*t))
        m.put(pos,y*edges(t,.006,.064),.53)
        for j in range(4):
            m.put(pos+.024*j,impact(rand(490,612),.072),.23,rand(-.21,.21))
    m.put(.34,impact(264,.15),.68)
    write(out,'jam',m,-16.4,.11,.34)


def shoots(out):
    for v in range(1,5):
        m = Mix(.35)
        scale = rand(.96,1.28)
        # Two broad, unpitched slaps of the paddle and a few short flecks.
        water(m,0,.146,.83,scale,.027,.94,.68,7)
        water(m,rand(.055,.089),.205,.68,scale*.83,.12,.95,.72,11)
        m.put(.002,seedbrush(.076,True),.21,-.24)
        write(out,'splash'+str(v),m,-26.1,.055,.25)
    for v, c in enumerate((1, .919, 1.072), 1):
        m = Mix(.45)
        m.put(0,impact(297*c,.186,'tube'),.94)
        m.put(.009,impact(171*c,.21,'skin'),.74)
        t = clock(.264)
        q = phase(c*(177+967*exp(-16*t)))
        jet = (.42*sin(q)+.24*sin(2*q)+noise(t,(1540,.59,1),(3520,.36,.32)))
        m.put(.007,jet*edges(t,.011,.234),.42)
        water(m,.029,.31,.75,.87,.18,.75,1.15,15)
        water(m,.215/c,.17,.52,1.32,.06,.91,.87,10)
        write(out,'shot'+str(v),m,-21.55,.079,.39)

        m = Mix(.7)
        # The tube pivots, hits the stone, bounces once, then empties.
        m.put(0,drop(396*c,.027),.39,-.21)
        m.put(.009,scrape(.082),.19)
        at = .086*c
        m.put(at,impact(818*c,.145,'stone',1.4),.51,.17)
        m.put(at+.002,impact(326*c,.51,'tube'),.87)
        t = clock(.55)
        ring = (mode(t,562*c,.148,.017)+.42*mode(t,1122*c,.081)
                +.29*mode(t,1602*c,.057)+.18*mode(t,3120*c,.035))
        m.put(at+.003,ring,.83)
        m.put(at+.054,impact(527*c,.35,'tube'),.184,-.16)
        water(m,at+.04,.324,.25,.88,.18,.68,.59,15)
        m.put(at+.206,ring,.082,.51)
        write(out,'knock'+str(v),m,-20.4,.16,.55)


def duck(c, duration, contour):
    # Quasi-periodic reed pulses through two moving vocal tract resonances.
    t = clock(duration)
    x = t/duration
    f = c*np.interp(x, [0,.11,.25,.56,.87,1], contour) * (1+.022*drift(t,168))
    p = phase(f)
    mouth = np.interp(x,[0,.24,.48,.8,1],[.54,1,.89,.62,.36])
    y = np.zeros_like(t)
    for h in range(1,18):
        w = (.45 / h**.86 + .66*exp(-((f*h - 590-461*mouth)/307)**2) +
             .41*exp(-((f*h - 1510-284*mouth)/348)**2) +
             .14*exp(-((f*h-2840)/581)**2))
        y += w*sin(h*p + h*h*.115)
    rasp = .17*noise(t,(950,.47,1),(2360,.4,.59))
    y = y * (.88+.16*drift(t,81)+.18*sin(.503*p)) + rasp
    return np.tanh(.85*y)*edges(t,.019,.38*duration)


def critters(out):
    for v, c in enumerate((1,1.092,.924),1):
        m = Mix(.4)
        m.put(0,impact(725*c,.078,'wood'),.36)
        m.put(.006,duck(c,.236*c,[211,321,353,264,201,168]),.77)
        m.put(.246*c,duck(c,.122,[195,244,256,206,174,162]),.4,-.18)
        m.put(.218*c,drop(471*c,.018),.19,.21)
        write(out,'quack'+str(v),m,-18.8,.098,.31)

        m = Mix(.35)
        # A paired bite, then fine irregular splinters of husk.
        for j, at in enumerate((0,.136*c)):
            t = clock(.123)
            pulp = noise(t,(1190*c,.54,1),(2650,.43,.48))
            a = (.8 if j else 1)
            m.put(at,pulp*edges(t,.001,.11)*(.62+.32*drift(t,152)),.42*a)
            for _ in range(8):
                m.put(at+rand(.0,.075),impact(rand(620,1100),.039,'wood',.42),
                      rand(.05,.154)*a,rand(-.3,.3))
            q = phase((1260-196*j)*c*(.6+.5*exp(-t*19)))
            m.put(at,(sin(q)+.47*sin(2.2*q))*edges(t,.008,.105),.327*a)
        write(out,'eat'+str(v),m,-21.9,.047,.24)
    for v, pitch in enumerate((74,69,78,71,76),1):
        m = Mix(.35)
        c = hz(pitch)
        water(m,0,.172,.315,1.15,.019,.88,.59,6)
        m.put(.002,drop(c*.84,.039,.43),.61)
        m.put(rand(.048,.075),drop(c*1.54,.024,.27),.25,.22)
        m.note(.031,'wood',pitch,.082,.379,-.25)
        write(out,'washed'+str(v),m,-24.45,.068,.28)
    for v, c in enumerate((1.03,.87,1.16,.95),1):
        m = Mix(.30)
        m.put(0,impact(536*c,.105,'wood',.62),.52)
        t = clock(.149)
        p = phase((179+427*exp(-t*38))*c)
        m.put(.004,(sin(p)+.34*sin(2.01*p))*exp(-t/.038)*edges(t),.94)
        m.put(rand(.043,.067),impact(349*c,.136,'tube',.29),.32)
        m.put(.027,seedbrush(.113,True),.089)
        write(out,'beaten'+str(v),m,-24.1,.066,.21)


def ui(out):
    m = Mix(.12)
    m.put(0,impact(681,.117,'wood',.47),.7)
    m.put(.005,drop(893,.014,.19),.39)
    write(out,'tap',m,-24,.043,.19)

    m = Mix(.30)
    for pos, f in ((0,416),(.108,311)):
        m.put(pos,impact(f,.18,'tube',.31),.57)
        t = clock(.142)
        p = phase(f*(.87+.18*exp(-t/.066)))
        m.put(pos,(sin(p)+.18*sin(3*p))*edges(t,.004,.11),.66)
    write(out,'no',m,-18.3,.072,.23)

    m = Mix(.70)
    for pos,f,g,pan in ((0,238,.69,-.15),(.1,364,.56,.22),(.214,176,.77,0)):
        m.put(pos,impact(f,.28,'stone' if f==176 else 'wood'),g,pan)
    m.put(.21,impact(109,.36,'skin'),.8)
    for j,p in enumerate([57,62,66,69]):
        m.note(.21+.029*j,'silk',p,.29,.54,-.32+.22*j)
    m.note(.31,'bell',81,.32,.23,.25)
    write(out,'build',m,-16.5,.102,.46)

    m = Mix(.70)
    m.put(0,impact(342,.22,'tube'),.66)
    for j,p in enumerate([62,69,71,74,78]):
        m.note(.004+.078*j,'wood' if j<3 else 'bell',p,.315,.53,-.34+.17*j)
        m.put(.079*j,drop(hz(p)*1.3,.018),.24)
    m.note(.307,'silk',50,.26,.7)
    m.note(.322,'silk',69,.22,.5)
    write(out,'better',m,-16.3,.113,.48)

    m = Mix(.4)
    m.put(0,scrape(.128,-1),.5)
    for j,p in enumerate((71,66,62)):
        m.note(.059*j,'wood',p,.107,.52)
    for j in range(10):
        m.put(.133+rand(0,.129),impact(rand(1430,2080),.06,'stone'),.082,rand(-.39,.39))
    m.note(.219,'bell',81,.1,.23,.19)
    write(out,'sell',m,-18.7,.067,.29)

    m = Mix(.5)
    m.put(0,impact(713,.17,'tube'),.32)
    for j,p in enumerate((86,93,98)):
        m.note(.037*j,'bell',p,.413,.42/(1+.65*j),.38*j-.32)
    m.note(.002,'silk',74,.234,.56)
    write(out,'star',m,-17.2,.142,.4)


def chord(m, at, notes, hold, gain, voice='silk', step=.018):
    for i, n in enumerate(notes):
        pan = (i/(len(notes)-1)-.5)*.83
        m.note(at+i*step,voice,n,hold,gain,pan)


def valley(out):
    m = Mix(1.1)
    t = clock(1.04)
    m.put(0,noise(t,(516,.96,1),(2522,.63,.33))*edges(t,.034,.91),.1)
    for i in range(21):
        m.put(rand(0,.58),seedbrush(rand(.03,.14),True),.041,rand(-.62,.62))
    m.note(.004,'flute',66,.47,.47,fall=.11)
    m.note(.398,'flute',62,.52,.42,fall=.082)
    m.note(.008,'reed',59,.83,.21,-.18,fall=.042)
    m.note(.122,'silk',54,.52,.39,.27)
    write(out,'wither',m,-17,.152,.72)

    m = Mix(1.6)
    # The lookout calls across the hill. A pair of high hollow knocks
    # distinguishes this pickup from the descending end-of-game phrase.
    m.put(0,impact(587,.39,'tube'),.76)
    m.put(.119,impact(881,.32,'tube'),.48,-.22)
    m.put(.342,impact(149,.41,'skin'),.49)
    for at,p,d in [(.048,69,.15),(.321,74,.163),(.561,76,.546)]:
        m.note(at,'flute',p,d,.53,0,scoop=.069)
        m.note(at+.026,'reed',p-12,d,.275,-.26,scoop=.051)
        m.note(at+.291,'flute',p,d,.114,.55)
    write(out,'wave',m,-15.2,.196,.97)

    m = Mix(1.2)
    for j, p in enumerate([71,69,64,66,62]):
        pos = [0,.15,.278,.425,.61][j]
        m.note(pos,'wood',p,.42,.44,-.18)
        m.note(pos+.019,'silk',p+12,.31,.31,.27)
    chord(m,.593,[50,57,62,66,69],.46,.4)
    for i in range(22):
        m.put(rand(.4,.94),impact(rand(1253,2119),.068,'stone'),.059,rand(-.66,.66))
    m.note(.653,'bell',86,.438,.16,.1)
    write(out,'clear',m,-15.65,.137,.61)

    m = Mix(3)
    # The village plays the full gate tune in unison and answers up the octave.
    for i, p in enumerate([66,69,71,69,64,66,74,78,81,86]):
        at = (0,.176,.352,.701,.87,1.18,1.38,1.55,1.727,1.91)[i]
        d = (.125,.129,.285,.121,.26,.131,.123,.127,.129,.64)[i]
        m.note(at,'flute',p if i<7 else p-12,d,.49,-.1)
        m.note(at+.009,'silk',p,d+.24,.57,.19)
        m.note(at+.012,'bell',p+12 if i<7 else p,d+.21,.22,-.39)
    for pos, keys in ((0,[43,55,59,62]),(.699,[45,57,61,64]),(1.38,[50,57,62,66]),(1.91,[38,57,62,66,69])):
        chord(m,pos,keys,.61,.41)
        chord(m,pos,keys[1:],.565,.123,'reed')
        m.put(pos,impact(119,.36,'skin'),.62)
        m.put(pos+.014,seedbrush(.233),.074,.36)
    for i in range(12):
        m.put(i*.173,impact(rand(378,450),.12,'wood'),.127,rand(-.52,.52))
    water(m,1.841,.81,.23,1.51,.083,.88,.9,27)
    write(out,'won',m,-14.0,.171,1.03)

    m = Mix(2.4)
    for pos, p, d in [(0,71,.313),(.355,69,.32),(.74,66,.427),(1.319,64,.2),(1.604,62,.48)]:
        m.note(pos,'flute',p,d,.57,-.1,fall=.012)
        m.note(pos+.013,'silk',p+12,d+.06,.178,-.36)
        m.note(pos,'silk',p-12,d+.21,.34,.31)
    for pos, keys in ((0,[47,54,62]),(.739,[43,55,59]),(1.575,[50,57,64,66])):
        chord(m,pos,keys,.599,.158,'reed')
        m.note(pos,'bass',keys[0],.5,.45)
    m.note(1.683,'bell',69,.55,.146,-.25)
    write(out,'lost',m,-15.1,.15,.85)


def main():
    start = time.perf_counter()
    out = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    out.mkdir(parents=True, exist_ok=True)
    info = {}
    for name, tempo, bars in [('calm',96,24), ('busy',128,40)]:
        music = play_score(name=='busy')
        assert music.duration == bars*240/tempo
        write(out,name,music,-18,.16,1.38)
        info[name] = dict(bpm=tempo, beats_per_bar=4, bars=bars, seconds=music.duration)
    (out/'music.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
    for family in (gates, shoots, critters, ui, valley):
        family(out)
    print(f'Rendered to {out} in {time.perf_counter()-start:.2f} seconds')


if __name__ == '__main__':
    main()
