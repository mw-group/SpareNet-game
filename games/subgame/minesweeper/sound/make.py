"""Render the complete Minesweeper score and effects from oscillators and noise."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SEED = 261904
rng = np.random.default_rng(SEED)
TAU = 2 * np.pi
BPM, METER, BARS = 64, 4, 32
SECONDS = BARS * METER * 60 / BPM


def frames(sec):
    return round(sec * SR)


def clock(sec):
    return np.arange(frames(sec)) / SR


def blank(sec):
    return np.zeros((frames(sec), 2), np.float64)


def hz(note):
    key = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[note[0]]
    key += note.count('#') - note.count('b')
    return 440 * 2 ** ((12 * (int(note[-1]) - 4) + key - 9) / 12)


def put(dst, src, when=0., gain=1., pan=0., loop=False):
    start = frames(when)
    if src.ndim == 1:
        src = src[:, None]
    lr = gain * np.sqrt([1 - pan, 1 + pan])
    if loop:
        start %= len(dst)
        n = min(len(src), len(dst) - start)
        if n < len(src):
            dst[:len(src)-n] += src[n:] * lr
    else:
        n = min(len(src), len(dst) - start)
    if n > 0:
        dst[start:start+n] += src[:n] * lr


def taper(x, sec):
    n = min(len(x), frames(sec))
    shape = np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    x[-n:] *= shape if x.ndim == 1 else shape[:, None]
    return x


def air(t, lo, hi):
    """A fresh band of friction, with soft edges to avoid tonal ringing."""
    f = np.fft.rfftfreq(len(t), 1 / SR)
    a = (1 - np.exp(-(f / lo) ** 4)) * np.exp(-(f / hi) ** 2)
    z = np.fft.irfft(a * np.fft.rfft(rng.standard_normal(len(t))), n=len(t))
    return z / np.std(z)


def puff(t, decay, attack):
    return -np.expm1(-t / attack) * np.exp(-t / decay)


def room(dry, length, wet, loop=False):
    """Synthesize two diffuse impulse responses and convolve in overlapping blocks."""
    t = clock(length)
    ir = np.zeros((len(t), 2))
    for channel in range(2):
        # Darker and denser as the reflection path gets longer.
        tail = np.zeros(len(t))
        for band, speed, amp in [(6500, 12, .58), (2600, 8, .67), (950, 6, .33)]:
            tail += amp * air(t, 100, band) * np.exp(-speed*t/length)
        tail *= (1 - np.exp(-t * 24 / length)) ** 2
        tail[:frames(min(.008, length*.052))] = 0
        tail /= np.linalg.norm(tail)
        for d, a in [(.012, .25), (.018, -.23), (.027, .20), (.039, .17), (.046, -.15)]:
            i = frames(min(1., length*2.5) * d * rng.uniform(.9, 1.1))
            tail[i:i+3] += a * np.array([.48, 1., .58])
        ir[:, channel] = taper(tail, length * .08)
    # Keep the reflected field coherent enough on a single speaker.
    ir = .84*ir + .16*ir[:, ::-1]
    size = 1 << (len(t) * 2 - 1).bit_length()
    step = size - len(t) + 1
    H = np.fft.rfft(ir, n=size, axis=0)
    out = dry.copy()
    for i in range(0, len(dry), step):
        seg = dry[i:i+step]
        source = .65 * seg + .35 * seg[:, ::-1]
        y = np.fft.irfft(H * np.fft.rfft(source, n=size, axis=0), axis=0)
        put(out, y[:len(seg)+len(t)-1], i / SR, wet, loop=loop)
    return out


# Each material has a set of bending modes (frequency, amplitude, 1/e time).
WOOD = [(295, .8, .013), (472, .6, .009), (734, .53, .009),
        (970, .33, .007), (1440, .18, .004), (2940, .11, .002)]
STONE = [(433, .56, .012), (676, .53, .014), (934, .42, .009),
         (1528, .35, .007), (2420, .24, .006), (3740, .13, .004)]
CHINA = [(1048, .65, .021), (1710, .48, .015), (2364, .41, .019),
         (3306, .30, .010), (4117, .19, .009), (5710, .12, .006)]
PIN = [(1610, .43, .024), (2592, .56, .032), (2990, .25, .021),
       (4182, .29, .016), (5800, .14, .011), (7165, .09, .007)]
IRON = [(371, .72, .019), (619, .54, .017), (1024, .40, .012),
        (1895, .29, .012), (2791, .16, .009), (4271, .10, .005)]


def contact(bank, scale=1., sustain=1., attack=.00032, grit=.2, bend=0.):
    t = clock(min(.36, 6 * sustain * max(row[2] for row in bank)))
    phase = TAU * scale * (t + bend * .009 * (1 - np.exp(-t / .009)))
    y = np.zeros(len(t))
    for f, amp, decay in bank:
        osc = np.sin(f * rng.uniform(.993, 1.007) * phase + rng.uniform(-1.9, 1.9))
        y += osc * amp * rng.uniform(.8, 1.2) * np.exp(-t / (decay * sustain))
    y += grit * air(t, 870, 5100) * np.exp(-t / (.0028 * sustain))
    return taper(y * -np.expm1(-t / attack), .005)


def brush(span, low, high, decay, rise):
    t = clock(span)
    return taper(air(t, low, high) * puff(t, decay, rise), span * .19)


def tile(scale, lift=1.):
    x = blank(.12)
    # A broad foot against the stone, a shearing edge and a freely ringing lip.
    put(x, contact(STONE, scale, .94, .00033, .31), 0, .77)
    put(x, brush(.058, 420, 2900, .013, .004), 0, .24)
    delay = rng.uniform(.0032, .0065) * lift
    put(x, contact(CHINA, scale, rng.uniform(.81, 1.03), .00045, .16), delay, .76, .08)
    put(x, contact(WOOD, .95, .79, .0007, .1, -.12), .001, .54)
    put(x, contact(CHINA, scale*1.012, .57), delay + rng.uniform(.009, .017), .19, -.13)
    return taper(x, .012)


def button():
    x = blank(.1)
    put(x, contact(WOOD, 1.27, 1., .00031, .25, .13))
    put(x, contact(STONE, 1.31, .56, .0005, .13), .008, .34)
    return x


def pin(scale, remove=False):
    x = blank(.14 if remove else .18)
    if remove:
        # The foot disengages first, leaving only a little wire vibration.
        put(x, contact(CHINA, scale*.87, .54, .0006, .23), 0, .66)
        put(x, brush(.085, 1120, 4160, .03, .011), .001, .33, -.11)
        put(x, contact(PIN, scale*1.06, .61, .0006, .11, -.087), .048, .38, .18)
        put(x, contact(WOOD, 1.6, .9, .0006, .11, -.19), .041, .62)
    else:
        put(x, contact(PIN, scale, .49, .00031, .28), 0, .74)
        d = rng.uniform(.017, .021)
        put(x, contact(CHINA, .99, .81), d, .62)
        put(x, contact(PIN, scale, 1.18, .00041, .12), d+.0016, .79, -.06)
        put(x, contact(WOOD, 1.31, 1.15, .00044, .16), d, .92)
        put(x, brush(.118, 770, 4500, .024, .012), d, .127, .21)
    return x


def blocked():
    x = blank(.15)
    for when, scale, amp in [(0, 1.02, 1.), (.068, .81, .87)]:
        put(x, contact(WOOD, scale, 1.38, .0019, .12, .09), when, amp)
        put(x, brush(.07, 480, 1760, .015, .0028), when, amp*.45)
    return x


def reveal(scale):
    x = blank(.10)
    put(x, contact(IRON, scale*1.26, .41, .0008, .41), 0, .59)
    put(x, brush(.059, 530, 3300, .009, .0011), 0, .34)
    put(x, contact(PIN, scale*.78, .26, .0007), rng.uniform(.006, .014), .17)
    return x


def loss():
    x = blank(1.2)
    t = clock(1.2)
    # Felt arrests the weight over several tens of milliseconds.
    put(x, brush(.32, 310, 1950, .049, .007), 0, .24)
    put(x, contact(IRON, .82, 3.1, .005, .08), .003, .23)
    for f, drift, decay, amp in [(88, 58, .19, .8), (147, 104, .157, .7),
                                (220, 124, .118, .48), (294, 107, .128, .36),
                                (349, 134, .164, .34), (440, 96, .09, .22)]:
        phase = TAU * (f*t + drift * .071 * (1 - np.exp(-t/.071)))
        put(x, np.sin(phase)*puff(t, decay, .025), .023, amp)
    for i, at in enumerate([.044, .203, .295, .351]):
        put(x, contact(IRON, .85-i*.03, 2., .0025, .11), at, .43*.56**i, .08*i)
    for p in [-.46, .46]:
        put(x, air(t, 215, 1120)*puff(t, .26, .086), 0, .46, p)
        put(x, air(t, 640, 3400)*puff(t, .19, .052), 0, .145, p)
    return x


def glaze(note, duration, decay, mellow=.7):
    """A lightly struck, pitched version of the ceramic sound."""
    f = hz(note)
    t = clock(duration)
    a = np.zeros(len(t))
    for ratio, weight, length in [(1, .82, 1.), (1.004, .28, .81), (2.006, .38, .6),
                                  (2.716, .18, .24), (4.092, .19, .32), (5.43, .1, .19)]:
        a += weight * mellow**(ratio-1) * np.sin(TAU*ratio*f*t) * puff(t, decay*length, .002)
    a += .085 * air(t, 1400, 4900)*puff(t, .009, .001)
    return taper(a, min(.07, duration*.21))


def cascade(i):
    x = blank(.7)
    put(x, tile(1), 0, 1)
    side = [1, -1, 1][i]
    for j in range(1, 16):
        u = j/16
        at = .021 + [.49, .458, .515][i]*u**[1.24, 1.04, 1.37][i] + rng.uniform(-.009, .009)
        pan = side*(-1)**j * (.16 + .57*u)
        put(x, tile(rng.uniform(.89, 1.13) + u*.12, .83), at, .61*(1-.76*u), pan)
    for j, note in enumerate(['D5', 'A5', 'B5']):
        put(x, glaze(note, .38, .105), .117+[.123, .114, .137][i]*j+i*.005, .19-j*.023, side*(j-1)*.29)
    put(x, brush(.58, 860, 3900, .144, .065), .025, .113)
    return x


def point():
    x = blank(.4)
    put(x, tile(1.04), 0, .36)
    put(x, glaze('E5', .23, .062), .006, .81, -.16)
    put(x, glaze('F#5', .29, .094), .108, .92, .16)
    return x


def string(note, hold, touch, nylon=False):
    """A damped bridge, stretched partials and a slower aftersound from coupled strings."""
    f = hz(note) * rng.uniform(.99955, 1.00045)
    release = .49 if nylon else .74
    t = clock(hold + release)
    B = .00006 + .00012 * (f / 440) ** 1.8
    life = (1.16 if nylon else 1.97) * (260/f) ** .41
    onset = (.0022 if nylon else .0055) * (310/f) ** .28
    detuning = rng.uniform(.00085, .0019)
    y = np.zeros(len(t))
    position = rng.uniform(.16, .235) if nylon else rng.uniform(.114, .141)
    # A displaced string is slightly sharp at first. The excess tension
    # falls away quickly, especially under the felt hammer.
    string_time = t - (.000059 if nylon else .000018)*np.exp(-t/.033)
    # A fingertip excites different modes from the wide, soft head of a hammer.
    for k in range(1, 16):
        freq = k*f*np.sqrt((1+B*k*k)/(1+B))
        if freq > 9000:
            break
        strength = np.sin(np.pi*k*position) / (np.sin(np.pi*position)*k**1.35)
        strength *= np.exp(-(freq-f)/((1990 if nylon else 1540)*(.74+.52*touch)))
        # A broad soundboard resonance and a short bright attack from the
        # hammer. Bass strings lose energy to the bridge below the main body mode.
        strength *= .66 + .34 * min(freq/245, 1.)
        strength *= 1 + .24*np.exp(-((freq-840)/350)**2)
        if nylon and k > 1:
            strength *= 1.19
        phase = rng.uniform(-.6, .6)
        phase_t = TAU * freq * string_time
        decay = life / (1+.39*(k-1))
        mode = np.sin(phase_t+phase) * np.exp(-t/decay)
        if k > 2:
            mode += .76*np.sin(phase_t*1.0008+phase) * np.exp(-t/.064)
        if k <= 6:
            if nylon or f < 106:
                # Two planes of vibration with different coupling to the body.
                beat, level = .46*detuning, .18
            else:
                beat, level = detuning, .40
            mode += level*np.sin(phase_t*(1+beat)+phase+.29) * np.exp(-t/(decay*1.72))
        y += mode * strength * rng.uniform(.91, 1.09)
    y *= -np.expm1(-t/onset)
    attack = brush(.147, 480 if nylon else 190, 3000 if nylon else 1280, .014, onset*.49)
    y[:len(attack)] += (.136 if nylon else .108) * attack
    body = contact(WOOD, .71 if nylon else .61, 2.9, .003, .04)
    y[:len(body)] += body * (.116 if nylon else .09)
    off = np.maximum(t - hold, 0.)
    y *= np.exp(-(off / (release * .39)) ** 1.55)
    # Voicing compensates for the ear's sensitivity in the treble.
    y *= touch * (260/f)**.11
    return taper(y, .06)


def bow(note, seconds):
    """A quiet inner voice. Continuous small changes of pressure and speed."""
    t = clock(seconds)
    u = t / seconds
    f = hz(note)
    controls = rng.normal(0, 1, int(seconds * 7))
    drift = np.interp(u, np.linspace(0, 1, len(controls)), controls)
    speed = .00115*drift + .0019*np.sin(TAU*4.61*t + .72*drift)*np.sin(np.pi*u)**2
    phase = TAU*f*np.cumsum(1 + speed) / SR
    y = np.zeros(len(t))
    for k, level in enumerate([1., .56, .32, .19, .11, .055, .036], 1):
        y += level*np.sin(k*phase + rng.random()*TAU) * (1+.1*np.sin(k*13*u+k))
    y += .065*air(t, 390, 1920)
    return y * np.sin(np.pi*u)**1.65 * (1 + .09*drift)


# One line per bar. Each gesture gives beat offset from the downbeat, pitches
# (low to high), touch and pedal length in beats. A slash marks a nylon answer.
# The fractional pickups and the gaps after each reply are part of the score.
SCORE = [
    # Morning light, D6/9
    '0 D2,A3 .49 6 | .58 F#3 .33 5 | 1.24 A4 .65 1.5 | 2.86 E4 .52 1.9',
    '1.03 F#4 .59 3.7 | 2.65 /B3 .35 1.7',
    '.13 G2,D3 .49 5.9 | .98 B3 .4 4 | 2.61 /D4 .49 2',
    '.2 /A4 .44 2.3 | 1.32 E3,G3 .34 2.9 | 2.25 /G4 .32 1.1',
    '.05 B2,F#3,A3 .46 5.1 | .87 F#4 .6 1.6 | 2.45 C#4 .48 1.6',
    '.17 D4 .53 3.7 | .78 A2 .37 3 | 2.78 /F#3 .41 1.5',
    '.04 G2,D3,B3 .47 4.3 | 1.68 /E4 .5 2.6 | 3.61 /D4 .42 1.5',
    '.25 A2,E3 .41 4.4 | 1.46 B3 .34 2.9 | 2.25 C#4 .36 1.8',
    # The upper line changes hands. C natural colours the middle distance.
    '.14 F#2,A3,D4 .44 4.3 | 1.64 /A4 .67 1.6 | 2.94 /E4 .58 1.5',
    '.12 G2,D3 .48 5.1 | .66 /F#4 .6 2.8 | 2.15 B3 .34 2.5',
    '.42 C3,G3 .49 5 | 1.12 D4 .44 3.3 | 2.82 /B4 .48 1.6',
    '.21 /A4 .38 1.3 | 1.05 B2,G3 .37 3.3 | 1.85 G4 .47 2.9',
    '0 E2,B2 .45 6.5 | .89 D4 .38 3 | 2.7 F#4 .53 1.4 | 3.87 E4 .42 1.2',
    '.46 D3,A3 .39 4.2 | 1.61 /B3 .45 2.2 | 2.49 /F#4 .39 2',
    '.1 A2,E3 .48 6.8 | .96 G3,D4 .35 4.3 | 2.04 /A4 .43 2.4',
    '1.67 C#4,E4 .36 2.8',
    # A lower register, a longer breath
    '.06 B2,F#3 .49 5.9 | .88 A3 .41 3.6 | 2.12 E4 .56 2',
    '.18 D4 .52 3.1 | .75 A2 .38 3.6 | 2.86 /F#4 .39 1.9',
    '.22 G2,D3 .49 4.7 | 1.47 /B3 .53 2.5 | 2.9 A3 .36 1.3',
    '0 F#2,C#3 .41 5.2 | .85 /E4 .44 3 | 2.14 A3 .35 2.4',
    '.34 E2,B2 .47 5.4 | 1.27 G3,D4 .39 3.1 | 3.42 /B3 .41 2.2',
    '.25 C#3,E3 .42 4.2 | 1.48 /G4 .47 1.3 | 2.88 /E4 .48 1.6',
    '.07 D2,A2 .49 6.9 | .85 F#3 .4 4.7 | 1.91 B3 .51 3.2',
    '.63 /A3 .44 2.4 | 2.12 C4 .37 2.1 | 3.15 /D4 .4 1.8',
    # A single borrowed minor chord and the return
    '.04 G2,D3,B3 .48 4.1 | .91 A4 .61 1.7 | 2.49 E4 .48 1.9',
    '.06 G3,Bb3 .39 4.1 | 1.01 D4 .5 3.4 | 2.9 /E4 .42 1.6',
    '.15 F#2,A3 .45 4.3 | 1.11 /D4 .52 2.8 | 2.76 A4 .47 2.5',
    '.41 B2,D3 .42 4.7 | 1.13 /F#4 .44 1.6 | 2.53 E4 .43 2.1',
    '.07 E2,B2 .46 4.8 | .87 G3,D4 .4 3.7 | 2.46 /B3 .43 2',
    '.13 A2,E3 .43 4.4 | 1.12 /A3 .45 2.2 | 2.24 C#4 .4 1.8',
    '.04 D2,A2,F#3 .45 6 | 1.47 /A4 .52 1.5 | 2.76 /E4 .48 1.8',
    '.68 /F#4 .47 2.5 | 1.31 E3,A3 .31 3.9 | 3.62 /B3 .26 1.9',
]

# Long bows overlap only at changes of colour. Times here are in bars from zero.
BOWS = [
    (-.64, 'A3', 2.8, .115), (.77, 'D4', 2.7, .098), (2.35, 'G3', 1.63, .11),
    (3.73, 'F#3', 2.63, .11), (5.22, 'A3', 3.27, .108), (6.07, 'E4', 1.86, .075),
    (7.92, 'D4', 3.82, .117), (9.37, 'G3', 3.41, .12), (11.4, 'B3', 2.98, .115),
    (13.53, 'A3', 3.91, .125), (14.12, 'E4', 2.66, .095), (15.96, 'F#3', 2.3, .11),
    (17.37, 'D4', 1.92, .106), (18.67, 'A3', 1.67, .11), (19.63, 'B3', 1.8, .115),
    (20.87, 'E4', 1.69, .093), (21.73, 'F#3', 2.5, .107), (22.75, 'A3', 2.45, .11),
    (23.92, 'D4', 3.62, .107), (24.78, 'G3', 1.52, .108), (25.84, 'F#3', 2.43, .108),
    (27.12, 'B3', 2.3, .118), (28.24, 'E4', 2.14, .087), (29.73, 'D4', 1.73, .097)
]


def beat_time(b):
    return b*60/BPM + .079*np.sin(TAU*b/16) + .055*np.sin(TAU*b/8)


def score():
    assert len(SCORE) == BARS
    x = blank(SECONDS)
    for bar, line in enumerate(SCORE):
        for gesture in line.split('|'):
            offset, pitches, touch, length = gesture.split()
            b = bar*METER + float(offset)
            nylon = pitches.startswith('/')
            hold = beat_time(b + float(length)) - beat_time(b)
            at = beat_time(b)
            for i, pitch in enumerate(pitches.lstrip('/').split(',')):
                if i:
                    at += rng.uniform(.028, .076)
                pan = .31 if nylon else -.135 + .116*np.log2(hz(pitch)/220)
                voice = string(pitch, hold, float(touch), nylon)
                put(x, voice, at, 1.04 if nylon else 1.-i*.075, pan, True)
    for i, (bar, pitch, span, amount) in enumerate(BOWS):
        put(x, bow(pitch, span*METER*60/BPM), beat_time(bar*METER),
            amount, -.29 if i%2 else .23, True)
    return room(x, 2.16, .166, True)


def ending(record):
    x = blank(1.8 if record else 2.2)
    if record:
        # Upper strings catch the light after the main chord.
        notes = [(0, 'F#4', .44), (.074, 'A4', .42), (.19, 'E5', .51),
                 (.36, 'F#5', .53), (.68, 'B5', .43), (.89, 'A5', .44)]
        put(x, string('D4', .96, .5, True), 0, .56, -.14)
        put(x, string('A3', .73, .45), .26, .39, .12)
        for i, (at, note, amp) in enumerate(notes):
            put(x, glaze(note, 1.24, .32, .97), at, amp, .42*np.sin(i*2.5))
        for j in range(10):
            t = .3 + j*.082 + rng.uniform(-.027, .027)
            put(x, glaze(rng.choice(['D6', 'F#6', 'A6']), .38, .091), t,
                .119*rng.uniform(.61, 1.), rng.uniform(-.7, .7))
    else:
        put(x, tile(.94), 0, .45)
        for at, note, weight in [(0, 'D3', .39), (.057, 'A3', .34), (.12, 'A4', .51),
                                 (.422, 'E4', .4), (.819, 'F#4', .5), (.888, 'D4', .33)]:
            put(x, string(note, 1.38-at*.51, weight, at==.422), at, 1., -.2+at*.4)
        for at, note, amp in [(.123, 'A5', .274), (.429, 'E5', .22), (.83, 'F#5', .41),
                              (1.04, 'A5', .16)]:
            put(x, glaze(note, 1.3, .342), at, amp, .34-at*.55)
        put(x, bow('A3', 1.93), .108, .16, -.26)
    return x


def level50(x):
    """Maximum K-weighted energy over 50 ms, in stereo, for short events."""
    n = len(x) + 4096
    z = np.exp((-1j * TAU / SR)*np.fft.rfftfreq(n, 1/SR))
    # BS.1770 filters at 44.1 kHz.
    h = (1.53084123 - 2.65097999*z + 1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-z)**2 / (1-1.98916967*z+.98919904*z*z)
    y = np.fft.irfft(np.fft.rfft(x, n=n, axis=0)*h[:, None], n=n, axis=0)
    s = np.cumsum(np.r_[0., np.sum(y*y, axis=1)])
    w = frames(.05)
    return -.691 + 10*np.log10(np.max(s[w:] - s[:-w])/w)


def integrated(x):
    r = subprocess.run([FFMPEG, '-hide_banner', '-nostats', '-f', 'f32le', '-ar', str(SR),
                        '-ac', '2', '-i', 'pipe:0', '-af', 'ebur128', '-f', 'null', '-'],
                       input=x.astype('<f4').tobytes(), stderr=subprocess.PIPE, check=True)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr.decode())[-1])


def ride_peaks(x, limit):
    """Reserve space for simultaneous effects, using linked, smooth gain rides."""
    # Find exceptionally loud 10 ms windows. Taper each gain change over
    # 20 ms before and 80 ms after it, also across the loop boundary.
    step = SR//100
    peaks = np.max(np.abs(x.reshape(-1, step, 2)), axis=(1,2))
    env = np.ones(len(x))
    before = np.sin(np.linspace(0, np.pi/2, 2*step))**2
    after = np.cos(np.linspace(0, np.pi/2, 8*step))**2
    shape = np.r_[before, np.ones(step), after]
    for j in np.flatnonzero(peaks>limit):
        indices = ((j-2)*step + np.arange(len(shape))) % len(x)
        env[indices] = np.minimum(env[indices], 1 - (1 - limit/peaks[j])*shape)
    x *= env[:,None]


def write(folder, name, x):
    if np.max(np.abs(x)) > .835:
        raise ValueError('Excess peak on ' + name)
    dither = rng.random(x.shape) - rng.random(x.shape)
    if name != 'quiet':
        dither[[0,-1]] = 0
    data = np.rint(x*32768 + dither).astype('<i2')
    with wave.open(str(folder / (name + '.wav')), 'wb') as stream:
        stream.setparams((2, 2, SR, 0, 'NONE', 'not compressed'))
        stream.writeframes(data.tobytes())


def main():
    global rng
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    music = score()
    music *= 10**((-18-integrated(music))/20)
    ride_peaks(music, .533)
    write(folder, 'quiet', music)
    del music
    info = dict(bpm=BPM, beats_per_bar=METER, bars=BARS, seconds=SECONDS)
    (folder/'music.json').write_text(json.dumps({'quiet': info}, indent=2)+'\n')

    def fx(name, x, target, wet=.105, length=.084):
        x = room(x, length, wet)
        taper(x, min(.24, len(x)/SR*.18))
        if name.startswith(('open','flag','tap','unflag','no','area')):
            # Round only the tallest impact spikes, then match short-term energy.
            knee = 10**(level50(x)/20) * (2.65 if name.startswith('area') else 2.03)
            x = knee*np.tanh(x/knee)
        x *= 10**((target-level50(x))/20)
        write(folder, name, x * min(1., .81/np.abs(x).max()))

    rng = np.random.default_rng(SEED+1)
    fx('tap', button(), -23)
    for i, scale in enumerate([.996, .958, 1.032, .981, 1.051, 1.014], 1):
        fx(f'open{i}', tile(scale), -23)
    for i in range(3):
        fx(f'area{i+1}', cascade(i), -18, .151, .34)
    for i, scale in enumerate([1., .972, 1.034, .99], 1):
        fx(f'flag{i}', pin(scale), -22)
    for i, scale in enumerate([.985, 1.021], 1):
        fx(f'unflag{i}', pin(scale, True), -22.5)
    fx('no', blocked(), -21.5)
    fx('lost', loss(), -17, .142, .56)
    for i, scale in enumerate([.93, 1.07, 1., .87], 1):
        fx(f'reveal{i}', reveal(scale), -38.5, .074)
    fx('won', ending(False), -14.5, .21, .96)
    fx('best', ending(True), -14.5, .23, .91)
    fx('hint', point(), -19, .15, .29)


if __name__ == '__main__':
    main()
