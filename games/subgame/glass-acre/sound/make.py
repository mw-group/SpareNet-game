#!/opt/homebrew/bin/python3
"""Glass Acre. Run with an optional destination directory. Only NumPy and the standard library."""
import json
import math
from pathlib import Path
import sys
import wave

import numpy as np

SR = 44100
TAU = 2 * math.pi
SEED = 731046
MUSIC = dict(day=dict(bpm=64, beats_per_bar=4, bars=32, seconds=120),
             night=dict(bpm=48, beats_per_bar=3, bars=24, seconds=90))
rng = np.random.default_rng(SEED)


def u(a, b):
    return rng.uniform(a, b)


def samples(seconds):
    return round(seconds * SR)


def clock(seconds):
    return np.arange(samples(seconds), dtype='f') / SR


def blank(seconds):
    return np.zeros((samples(seconds), 2), dtype='f')


def curve(t, *points):
    return np.interp(t, points[::2], points[1::2]).astype('f')


def wander(n, rate, loop=False):
    # A smooth, irregular control signal. Use integer cycles on continuous beds.
    m = max(2, round(rate * n / SR))
    y = rng.uniform(-1, 1, m+1)
    if loop:
        y[-1] = y[0]
    return np.interp(np.arange(n), np.linspace(0, n, m+1), y).astype('f')


def noise(n, lo, hi, slope=2, focus=()):
    """Band-shaped noise of unit RMS. The spectrum defines a periodic process."""
    x = rng.standard_normal(n, dtype='f')
    f = np.fft.rfftfreq(n, 1/SR).astype('f')
    a = 1 / np.sqrt((1+(lo / np.maximum(f, 1))**(2*slope)) * (1+(f/hi)**(2*slope)))
    for center, width, gain in focus:
        a *= 1 + gain / (1+((f-center)/width)**2)
    a[0] = 0
    x = np.fft.irfft(np.fft.rfft(x)*a, n)
    return x / np.sqrt(np.mean(x*x))


def env(t, attack, decay):
    return (1 - np.exp(-t/attack))*np.exp(-t/decay)


def edge(y, seconds=.006):
    k = min(len(y), samples(seconds))
    y[-k:] *= np.linspace(1, 0, k, dtype='f')**2
    return y


def place(bus, time, x, level=1, pan=0, loop=False):
    i = samples(time)
    if loop:
        i %= len(bus)
    elif i < 0:
        x = x[-i:]
        i = 0
    k = min(len(x), len(bus)-i)
    if k <= 0:
        return
    gains = level*math.sqrt(1-pan), level*math.sqrt(1+pan)
    for c, gain in enumerate(gains):
        bus[i:i+k, c] += x[:k] * gain
        if loop and k < len(x):
            bus[:len(x)-k, c] += x[k:] * gain


def room(bus, rt, amount, loop=False):
    # Two independent impulse responses with a small common component.
    # The scattered reflections lose their high frequencies before their lows.
    n = len(bus)
    t = clock(min(rt*1.2, (n-1)/SR))
    common = noise(len(t), 160, 3100)
    size = n if loop else n+len(t)
    src = np.fft.rfft(bus.mean(axis=1), size)
    for ch in range(2):
        h = (noise(len(t), 105, 2300, 2) + .36*common +
             .68*noise(len(t), 2050, 7200)*np.exp(-9*t/rt))
        h *= env(t, .016*rt, rt/6.91)
        h[:samples(min(.018, rt*.062))] = 0
        h /= np.linalg.norm(h)
        for dt, g in [(.043, .39), (.076, -.31), (.119, .26), (.157, .18)]:
            h[samples(rt*dt*u(.84, 1.16))] += g
        bus[:, ch] += amount*np.fft.irfft(src*np.fft.rfft(h, size), size)[:n]


def frequency(note):
    return 440 * 2**((note-69)/12)


def strings(f, hold, velocity, pluck):
    """A small felt upright, or the single course of a fingerpicked instrument."""
    t = clock(hold + (.54 if pluck else .86))
    low = min(1.7, (250/f)**.45)
    hard = min(1, .29+.64*velocity+u(-.07, .07))
    attack = u(.0021, .0048) if pluck else u(.007, .014)*(1.32-.39*velocity)
    tau = low * (1.03 if pluck else 1.8) * u(.9, 1.09)
    strike = u(.15, .24) if pluck else u(.102, .15)
    stiff = (.000035 if pluck else .00019) * (1+.6*(f/550)**2)
    y = np.zeros_like(t)
    detune = u(.00065, .00165)
    bend = (.00019 if pluck else .000053)*f*(1-np.exp(-t/.048))
    phase = TAU*(f*t + bend)
    # Hammer position leaves notches in the partial series. Upper modes die early.
    for p in range(1, min(15, int(9300/f)+1)):
        gain = (math.sin(math.pi*p*strike)/math.sin(math.pi*strike) *
                p**(-1.47 if pluck else -1.36) * hard**(.255*(p-1)))
        gain *= u(.85, 1.13) / (1+(f*p/4780)**2)
        # Broad soundboard and bridge resonances keep the low strings
        # identifiable by their overtones on a small loudspeaker.
        hz = f*p
        gain *= (.63+.54*hz**2/(hz**2+364**2)+.27/(1+((hz-1860)/570)**2))
        k = min(len(t), samples(7*tau / p**.84))
        a = phase[:k] * (p*math.sqrt(1+stiff*(p*p-1))) + u(-.24, .24)
        s = np.sin(a)
        if not pluck:
            # Coupled strings beat slowly, the quieter string outlasts the first.
            s = .64*s*np.exp(-.44*t[:k]/tau)+.39*np.sin(a*(1+detune)+u(-.28,.28))
        y[:k] += gain*s*np.exp(-t[:k]*(p**.75)/tau)
    y *= (1-np.exp(-t/attack))*np.exp(-np.maximum(0,t-hold)/(.079 if pluck else .13))
    k = min(len(t), samples(.14))
    # Felt, key bed and finger contact.
    y[:k] += noise(k, 140, 4300 if pluck else 1850, 2,
                   [(365, 63, 2), (735, 133, 1)])*env(t[:k], .0017, .023)*(.108 if pluck else .137)
    y[:k] += noise(k, 1850, 6450, 3, [(2750, 440, 1.3)])*env(t[:k], .0021, .013)*hard*.081
    return edge(y, .065)


def glass(f, hold):
    # A wood-backed glass tine, with two slowly separating modes at the root.
    t = clock(hold)
    y = np.zeros_like(t)
    for ratio, amp, tau in [(1,.63,.39),(1.002,.32,.55),(2,.2,.24),
                             (2.711,.155,.115),(4.13,.073,.081),(6.26,.027,.044)]:
        if ratio*f < 13500:
            y += amp*np.sin(TAU*f*ratio*t+u(-.3,.3))*env(t,.0038,tau*hold/1.8)
    return edge(y, min(hold*.3,.34))


def air(f, hold, flute):
    # The bow changes speed continuously. A solo air column has a slight scoop,
    # breath at its lip and a delayed vibrato that never quite locks to the beat.
    t = clock(hold)
    y = np.zeros_like(t)
    motion = wander(len(t), 2.7)
    vib = np.sin(TAU*u(4.46,5.15)*t + .64*motion + u(0,6))
    tune = .0021*motion + (.0028 if flute else .0016)*vib*(1-np.exp(-t/.52))
    if flute:
        tune -= .015*np.exp(-t/.054)
    a = (TAU*f/SR*np.cumsum(1+tune, dtype='d')).astype('f')
    color = [1,.25,.147,.059,.037,.018] if flute else [1,.57,.38,.28,.17,.12,.065,.042,.023]
    for p, gain in enumerate(color, 1):
        gain *= u(.84, 1.12)/(1+(f*p/3310)**2)
        gain *= .68+.67*(f*p)**2/((f*p)**2+472**2)
        y += gain*np.sin(p*a+u(0, TAU))*(1+.15*wander(len(t), 3.7))
    y += noise(len(t), 580, 4200, 2, [(f*2,125,2.2),(f*3,130,1)]) * (
        .061+.107*np.exp(-t/.095) if flute else .035)
    rise = min(.13 if flute else .94, hold*.21)
    fall = min(.31 if flute else 1.35, hold*.37)
    arch = np.sin(1.570796*np.minimum(t/rise,1))**2 * np.sin(
        1.570796*np.minimum((hold-t)/fall,1))**2
    return y * arch * (1 + .14*motion + .05*wander(len(t), 9))


# The piano is in the middle. The nylon strings sit to its left, the breath
# instrument to its right. A note may start before bar one or end after the cut.
def score(title):
    spec = MUSIC[title]
    beat = 60/spec['bpm']
    bar = spec['beats_per_bar']
    dark = title == 'night'
    bus = blank(spec['seconds'])

    def play(kind, when, note, count, strength, pan=None):
        f = frequency(note) * (1+u(-.00085,.00085))
        dur = count*beat
        # Play the treble more lightly than the middle register. This also
        # softens the hammer spectrum where the glass doubles the piano.
        if kind=='p' and note>=59:
            strength *= 1-min(.21,.017*(note-58))
        if kind in 'pn':
            x = strings(f, dur, strength*(.8 if dark else 1), kind=='n')
        elif kind == 'g':
            x = glass(f, dur)
        else:
            x = air(f, dur, kind=='f')
        if pan is None:
            pan = dict(p=.008*(note-58), n=-.36, f=.26, g=.42, v=-.17)[kind]
        place(bus, when*beat+u(-.017,.017), x, strength*u(.93,1.06), pan+u(-.055,.055), True)

    # Voicings are written bottom up, in MIDI semitones, one breath per bar.
    # Different fingers ring through the changes at different lengths.
    day = [
        (38,57,64,66), (35,54,62,69), (43,59,62,69), (45,55,62,64),
        (42,57,61,64), (43,54,59,62), (40,55,62,66), (45,57,59,64),
        (38,54,61,69), (42,57,62,64), (43,59,62,66), (40,55,59,62),
        (35,54,57,62), (40,55,62,66), (43,57,59,62), (45,55,61,64),
        (43,54,59,62), (45,57,62,64), (42,57,61,66), (35,54,62,69),
        (40,59,62,66), (38,57,62,66), (43,55,59,64), (45,55,59,62),
        (38,54,57,64), (36,55,59,64), (43,54,59,62), (42,57,62,64),
        (40,55,59,62), (45,55,61,64), (38,54,57,62), (45,57,59,64)]
    night = [
        (38,54,59,62), (38,55,59,64), (35,54,57,62), (42,57,61,64),
        (43,54,59,62), (40,55,59,62), (45,55,59,64), (45,57,61,64),
        (43,54,59,62), (38,54,57,64), (40,55,59,62), (35,54,57,62),
        (43,54,59,64), (42,57,61,64), (40,55,59,62), (45,55,62,64),
        (38,54,57,62), (42,57,62,64), (43,54,59,62), (40,55,59,62),
        (35,54,57,62), (43,55,59,64), (45,55,61,64), (45,57,59,62)]
    # Each pattern gives (beat within the bar, finger). The rests are intentional.
    fingers = [
        [(0.08,1),(.15,2),(2.45,3)], [(.53,1),(1.04,3),(2.06,2)],
        [(.01,2),(1.52,1),(1.61,3)], [(.66,1),(.71,2)],
        [(.04,1),(.55,2),(1.53,3),(2.52,2)], [(.12,2),(.21,3),(2.02,1)],
        [(.42,1),(1.47,2),(2.46,3)], [(.08,1),(.14,2),(.23,3)]]
    patterns = ([7,3,1,5,2,6,0,3, 2,6,0,3,5,1,2,7, 0,3,5,6,2,7,3,1] if dark else
                [0,1,5,3,2,6,7,3, 1,4,2,5,6,0,4,7, 4,5,1,4,2,6,0,7, 3,5,6,3,1,2,7,6])
    for i, chord in enumerate(night if dark else day):
        b = bar*i
        push = u(-.046,.038)
        play('p', b+push, chord[0], bar*.89, .67 if dark else .63)
        for j,(dt,k) in enumerate(fingers[patterns[i]]):
            kind = ('n' if (i+j)%3==1 else 'p') if dark else ('p' if (i//2+j)%3==2 else 'n')
            play(kind, b+dt+push, chord[k], min(bar+.1-dt, u(1.52,2.73)), (.41,.35,.31,.26)[j])
        if not dark and i in (3,7,11,15,17,19,23,29):
            play('p', b+3.05, chord[0]+12, .77, .33)
        if i%4 != 3:
            play('v', b-.13, chord[0]+12, bar+.43, .19 if dark else .147, -.29)
        if i%8 in (0,1,4,5,6):
            play('v', b+.36, chord[2], bar+.14, .133, .34)

    # A D E B, the little reach and fold. The phrase begins on an upbeat.
    # Entries are (bar, instrument, notes as beat/pitch/length/touch).
    sunlight = [
        (0,'p',[(-.54,69,.57,.74),(0,74,1.38,.95),(1.54,76,.63,.81),(2.26,71,1.85,.84)]),
        (1,'p',[(1.45,69,.54,.67),(2.03,66,1.61,.74)]),
        (2,'f',[(.45,64,1.44,.37),(1.89,66,.64,.32),(2.47,69,1.78,.36)]),
        (3,'g',[(2.48,64,2,.36)]),
        (4,'p',[(-.5,64,.56,.67),(.03,69,1.51,.83),(1.56,71,.52,.68),(2.12,66,1.72,.75)]),
        (5,'n',[(.44,62,.97,.61),(1.52,64,1.49,.59)]),
        (6,'p',[(.03,67,1.69,.71),(1.72,66,.53,.59),(2.39,64,2.32,.66)]),
        (8,'f',[(-.53,69,.63,.39),(.01,74,1.52,.53),(1.5,76,.69,.45),(2.19,71,1.95,.48)]),
        (9,'f',[(.04,69,1.59,.44),(1.55,66,1.54,.37)]),
        (10,'n',[(.95,71,.49,.61),(1.48,69,1.11,.65),(2.67,66,1.04,.58)]),
        (11,'g',[(.19,64,1.9,.37)]),
        (12,'p',[(.51,66,.68,.69),(1.48,69,.55,.79),(2.03,71,1.7,.81)]),
        (13,'p',[(.09,74,1.32,.84),(1.49,69,.48,.65),(2.04,67,1.54,.69)]),
        (14,'f',[(.19,66,1.63,.42),(1.74,64,2.47,.36)]),
        (15,'n',[(2.48,61,.62,.48),(3.01,64,.61,.51)]),
        (16,'p',[(-.5,69,.5,.7),(0,74,1.47,.94),(1.53,76,.51,.75),(2.12,78,1.95,.81)]),
        (17,'p',[(.49,76,.56,.72),(1.04,74,1.05,.83),(2.51,69,1.55,.68)]),
        (18,'f',[(.38,73,1.32,.38),(1.62,74,.57,.43),(2.12,69,1.96,.45)]),
        (19,'p',[(1.52,66,.5,.64),(2.08,69,1.19,.68),(3.24,71,.68,.58)]),
        (20,'p',[(.04,74,1.45,.85),(1.57,71,.6,.69),(2.21,69,1.77,.72)]),
        (21,'g',[(.5,66,2.37,.48)]),
        (22,'n',[(.45,64,.53,.55),(1.03,67,.86,.57),(2.02,69,1.24,.58)]),
        (23,'p',[(.01,64,2.37,.64)]),
        (24,'p',[(-.53,57,.53,.59),(0,62,1.46,.81),(1.54,64,.67,.68),(2.28,59,1.82,.73)]),
        (25,'f',[(.35,67,1.55,.37),(1.88,64,1.8,.41)]),
        (26,'g',[(.54,71,2.3,.43),(2.14,69,2.13,.36)]),
        (28,'p',[(-.52,69,.57,.65),(.01,74,1.48,.83),(1.54,71,.65,.67),(2.21,67,1.45,.69)]),
        (29,'p',[(.55,66,.55,.6),(1.09,64,2.09,.66)]),
        (30,'f',[(.09,62,2.58,.38)]),
        (31,'g',[(.53,64,1.92,.3)])]
    moonlight = [
        (0,'p',[(-.57,69,.6,.62),(.01,74,1.37,.79),(1.54,76,.52,.63),(2.09,71,1.63,.7)]),
        (1,'p',[(1.15,69,1.12,.59)]),
        (2,'n',[(.08,66,1.55,.61),(1.67,62,1.4,.48)]),
        (3,'g',[(.76,64,1.86,.34)]),
        (4,'f',[(-.54,62,.61,.3),(.02,67,1.51,.41),(1.48,69,.61,.35),(2.04,64,1.66,.39)]),
        (5,'p',[(1.47,62,1.11,.57)]),
        (6,'p',[(.07,59,1.43,.65),(1.58,61,.49,.51),(2.07,64,1.59,.59)]),
        (8,'p',[(-.58,62,.6,.59),(.01,67,1.34,.72),(1.5,69,.54,.61),(2.1,66,1.64,.68)]),
        (9,'n',[(1.08,64,.76,.52),(2.04,62,1.14,.58)]),
        (10,'f',[(.42,59,1.69,.36),(2.03,64,1.04,.34)]),
        (11,'f',[(.02,66,1.89,.39)]),
        (12,'p',[(-.53,66,.53,.51),(.01,71,1.42,.72),(1.54,74,.56,.64),(2.1,69,1.65,.65)]),
        (13,'p',[(1.23,66,1.41,.57)]),
        (14,'g',[(.17,67,2.04,.39),(1.95,64,1.96,.36)]),
        (16,'p',[(-.54,57,.55,.61),(.01,62,1.44,.74),(1.51,64,.57,.63),(2.09,59,1.59,.66)]),
        (17,'f',[(.78,69,1.7,.33)]),
        (18,'p',[(.09,71,1.53,.7),(1.7,69,.86,.58)]),
        (19,'p',[(.08,67,1.48,.62),(1.63,64,1.5,.59)]),
        (20,'n',[(.29,66,1.17,.54),(1.66,62,1.46,.54)]),
        (21,'f',[(.15,59,1.97,.35)]),
        (22,'p',[(.09,61,.89,.57),(1.08,64,1.85,.63)]),
        (23,'g',[(.38,62,1.62,.33)])]
    for i,kind,line in (moonlight if dark else sunlight):
        for dt,note,dur,vel in line:
            play(kind, bar*i+dt, note, dur, vel)
    # A few points of light coincide with the theme, like the top of a struck key.
    for i, note in ([(0,74),(8,67),(12,71),(16,74)] if dark else [(0,74),(8,74),(16,74),(20,74),(24,74)]):
        play('g', bar*i+.028, note, 2.18, .21)
    room(bus, 3.3 if dark else 2.65, .235 if dark else .212, True)
    return bus


# Foley. The bed, the falling objects and their secondary contacts have
# separate time scales. Objects can straddle the loop, including their bounces.
def bed(bus, lo, hi, level, rate, depth, spread, focus=()):
    n = len(bus)
    slow = wander(n, rate, True)
    fast = wander(n, rate*6.7, True)
    motion = level * (1+depth*(slow+.48*fast))
    mid = noise(n,lo,hi,3,focus)*motion
    side = noise(n,lo,hi,3,focus)*motion*spread
    bus[:,0] += mid-side
    bus[:,1] += mid+side


def puff(dur, lo, hi, rise, decay, focus=()):
    t = clock(dur)
    return edge(noise(len(t),lo,hi,3,focus)*env(t,rise,decay), min(.008,dur*.2))


def hit(f, tau, modes, rise=.00048, dip=0):
    t = clock(tau*6.6)
    phase = TAU*f*(t+dip*tau*.32*(1-np.exp(-t/(tau*.32))))
    y = np.zeros_like(t)
    for ratio, amp, life in modes:
        if ratio*f < 16800:
            y += amp*np.sin(phase*ratio+u(-.48,.48))*np.exp(-t/(tau*life))
    return edge(y*(1-np.exp(-t/rise)), .0015)


wood = [(1,1,1),(1.58,.62,.75),(2.64,.45,.61),(3.86,.32,.49),(5.46,.24,.35),(7.2,.11,.23)]
mineral = [(1,.73,.9),(1.37,.9,1),(1.96,.63,.72),(2.39,.55,.89),(3.17,.35,.75),(4.46,.23,.58)]
shell = [(1,.72,1),(1.72,1,.85),(2.31,.49,.56),(3.32,.41,.5)]


def clot():
    f = u(132,375)
    y = puff(.069, f*.46, f*u(2.2,4.3), .0014, u(.007,.018))
    h = hit(f,.009,wood,.0013,.38)
    y[:len(h)] += h*.54
    return y


def grit():
    return puff(u(.004,.012), u(1400,3000), u(4800,9500), .00022, u(.0007,.0025))


def stream(name):
    sec = dict(earth=3, sand=3, stone=3, water=4, rain=8)[name]
    bus = blank(sec)
    def drop(x, amp, t=None, p=None):
        place(bus,u(0,sec) if t is None else t,x,amp,u(-.65,.65) if p is None else p,True)

    if name == 'earth':
        bed(bus,93,730,.39,6,.46,.19,[(247,115,.6)])
        bed(bus,430,2490,.2,16,.41,.25)
        bed(bus,1920,5200,.078,21,.52,.32)
        for _ in range(128):
            t, p, a = u(0,sec), u(-.56,.56), u(.38,1.72)
            drop(clot(),a,t,p)
            for j in range(rng.integers(2,6)):
                drop(puff(.022,460,u(1640,4250),.0006,.0043),a*u(.19,.54),
                     t+u(.002,.052),p+u(-.22,.22))
    elif name == 'sand':
        bed(bus,570,2600,.19,7,.36,.24)
        bed(bus,1750,7000,.35,10,.37,.34,[(3200,930,.63)])
        bed(bus,5200,11400,.15,23,.29,.41)
        for _ in range(2380):
            drop(grit(), u(.09,.68))
        for _ in range(118):
            drop(puff(.042,650,u(1900,4000),.003,.011),u(.09,.38))
    elif name == 'stone':
        bed(bus,165,930,.152,7,.49,.25)
        bed(bus,660,4200,.1,19,.53,.26)
        for _ in range(76):
            f, t, p = u(465,1470), u(0,sec), u(-.49,.49)
            speed, a = u(.016,.054), u(.63,1.19)
            for j in range(rng.integers(3,7)):
                # As a pebble rolls, the other stone changes at each contact.
                drop(hit(f*u(.91,1.1),u(.004,.011),mineral,.00034),a,t,p)
                drop(hit(u(254,738),.006,wood,.00062),.53*a,t+.0004,p)
                drop(puff(.017,700,6100,.00021,.002),.45*a,t,p)
                t += speed*u(.65,1.22)
                speed *= .69
                a *= u(.51,.85)
                p += u(-.06,.06)
    elif name == 'water':
        bed(bus,135,705,.17,5,.36,.24,[(328,134,.38)])
        bed(bus,550,2900,.213,11,.32,.32)
        bed(bus,2150,7700,.112,27,.41,.39)
        for _ in range(720):
            # A contracting cavity chirps up as the stream breaks at the surface.
            f = math.exp(u(math.log(345),math.log(3460)))
            tau = u(.007,.022)*(740/f)**.54
            a = u(.19,.86)*(830/f)**.29
            drop(bubble(f,tau),a)
        for _ in range(158):
            drop(puff(.038,1130,u(3000,7800),.00094,.007),u(.1,.47))
        # Groups of larger cavities, with a little spray at the entry point.
        for _ in range(42):
            t, p = u(0,sec), u(-.45,.45)
            for j in range(3):
                drop(bubble(u(310,860),u(.011,.027)),.79/(1+j*.36),t,p)
                drop(puff(.037,1500,7000,.0008,.008),.26,t+.001,p)
                t += u(.013,.041)
    else:
        bed(bus,160,1010,.23,1.45,.23,.41)
        bed(bus,630,3640,.25,2.6,.19,.53,[(1700,770,.52)])
        bed(bus,2810,6910,.107,4,.23,.62)
        for _ in range(1330):
            t, p, a = u(0,sec), u(-.84,.84), u(.085,.57)
            drop(puff(.041,590,u(1710,5650),.00064,u(.003,.011)),a,t,p)
            if u(0,1)<.23:
                drop(bubble(u(720,2430),u(.006,.016)),a*.91,t,p)
            else:
                drop(hit(u(305,1240),u(.002,.006),shell,.00056,.19),a*.48,t,p)
        for _ in range(146):
            t, p = u(0,sec), u(-.87,.87)
            drop(hit(u(514,1130),.008,shell,.00073,.27),u(.29,.68),t,p)
            drop(puff(.046,720,3890,.0004,.007),.57,t+.00034,p)
        bus *= (1+.19*wander(len(bus),.78,True))[:,None]
    room(bus,.29 if name!='rain' else .51,.114,True)
    return bus


def bubble(f,tau):
    t = clock(tau*6)
    a = TAU*f*(t+u(.08,.28)*t*t/tau)
    return edge((np.sin(a)+.15*np.sin(2.04*a))*env(t,.00081,tau),.003)


def action(name, take):
    bus = blank(dict(tap=.12,dig=.30,seed=.18,sprout=.35,build=.70,
                     no=.25,back=.35,came=.8,new=1.8,page=.3,evening=1.4)[name])
    def play(t, x, gain=1, pan=0):
        place(bus,t,x,gain,pan)

    if name == 'tap':
        play(0,hit(529,.013,wood,.00074,.064))
        play(.002,puff(.026,320,3120,.0008,.0046),.25)
        play(.018,hit(868,.008,shell,.00091),.26,.15)
    elif name == 'dig':
        # Tip, shearing edge, then the small load breaking up.
        length, f = u(.121,.175), u(178,262)
        play(0,hit(f,.024,wood,.001,.28),.97)
        play(.003,hit(f*4.41,.023,mineral,.0013),.36)
        t = clock(.284)
        scrape = curve(t,0,0,.009,.7,.039,.36,length*.77,.84,length,.29,.236,.09,.284,0)
        scrape *= 1+.46*wander(len(t),55)
        play(0,noise(len(t),117,996,3,[(430,111,1)])*scrape,.82)
        play(.003,noise(len(t),655,4140,3)*scrape,.31,.23)
        for _ in range(23):
            play(u(.024,length+.033),clot(),u(.16,.65),u(-.4,.4))
        for _ in range(24):
            play(u(.004,length),grit(),u(.08,.29))
    elif name == 'seed':
        play(0,puff(.094,1180,5200,.0021,.018),.29)
        for i in range(rng.integers(8,14)):
            t = 0 if not i else u(.005,.118)
            p, f = u(-.61,.61),u(1050,2430)
            a = u(.39,.74)*(.99-2.4*t)
            play(t,hit(f,u(.0024,.0051),shell,.00041,.1),a,p)
            play(t,puff(.016,630,3600,.00032,.003),a*.51,p)
            play(t+u(.008,.026),hit(f*.85,.0028,shell),.26*a,p)
    elif name == 'sprout':
        play(0,puff(.082,345,2060,.004,.021),.39,-.12)
        f = [740,659,587,880][take]*u(.994,1.006)
        play(.018,bubble(f*.63,.028),.67)
        play(.051,glass(f,.286),.6,.18)
        play(.063,puff(.189,1910,6210,.022,.037),.094,.29)
    elif name == 'build':
        f = [212,181][take]
        play(0,hit(f,.051,wood,.0021,.125),1.13)
        play(.002,puff(.148,92,1140,.002,.028),.49)
        play(.027,hit(2.99*f,.023,wood,.0011),.59,-.27)
        sit = u(.104,.147)
        play(sit,hit(f*1.18,.038,wood,.001,.08),.71,.22)
        play(sit+.022,hit(f*3.38,.019,mineral,.0011),.27,.18)
        play(sit+.036,glass([659.26,587.33][take],.513),.48,.17)
        for _ in range(16):
            play(u(.009,.175),clot(),u(.066,.166),u(-.56,.56))
    elif name == 'no':
        # Two padded stops. A descending minor third, away from the rising cues.
        for at,f,g in [(0,392,1),(.107,329.63,.88)]:
            play(at,hit(f,.026,[(1,1,1),(2,.6,.86),(3.06,.48,.73),(4.1,.32,.6)],.002,.08),g)
            play(at,puff(.072,370,2210,.0018,.012),g*.22)
    elif name == 'back':
        # A pull inwards with the timbre of the tool tray.
        play(0,hit(735,.013,shell,.001),.38,.3)
        play(.004,puff(.201,540,2860,.004,.065)[::-1],.48,.1)
        play(.012,glass(660,.196)[::-1],.73,-.12)
        play(.206,hit(440,.021,wood,.0012,.1),.9,-.17)
    elif name == 'came':
        play(0,puff(.182,730,4100,.009,.049),.15,-.43)
        play(.095,puff(.162,1340,6100,.015,.034),.091,.48)
        start = [69,74,71][take]
        for dt,offset,g in [(0,0,.71),(u(.138,.185),5,1)]:
            f = frequency(start+offset)
            play(dt,glass(f,.58),g,.2)
            play(dt+.021,chirrup(2*f,u(.12,.18)),.43*g,-.18)
        play(.32,glass(frequency(start+7),.43),.36,.38)
    elif name == 'new':
        play(0,puff(.36,1120,5290,.016,.076),.126,-.24)
        play(.001,strings(frequency(50),1.18,.87,False),.37)
        for at,n,g,p in [(0,69,.79,-.28),(.184,74,1,.05),(.507,76,.86,.26),
                         (.688,71,.88,-.12),(1.009,69,.57,-.26)]:
            play(at,glass(frequency(n),1.76-at),g,p)
            play(at,glass(frequency(n+12),1.12-at*.65),.39*g,-p)
            play(at,strings(frequency(n-12),.54,g,True),.52*g,-p)
        play(.21,air(frequency(66),1.46,False),.25,.23)
        play(.246,chirrup(1175,.163),.21,.41)
        play(.555,chirrup(1319,.205),.25,.35)
        for j,n in enumerate([78,81,86]):
            play(.79+.095*j,glass(frequency(n),.72),.27-j*.042,.45-.44*j)
    elif name == 'page':
        t = clock(.3)
        flap = curve(t,0,0,.007,.46,.028,.17,.064,.33,.115,.88,.143,.46,.19,.24,.214,.59,.29,0)
        flap *= 1+.31*wander(len(t),76)
        # Mid-band resonance travels with the bend of the sheet.
        play(0,flap*noise(len(t),330,1440,3,[(535,92,1)]),.81)
        play(0,flap*noise(len(t),1250,6450,3),.43,.23)
        for i in range(7):
            play(.053+i*.018+u(-.005,.005),hit(264+i*39,.008,wood,.001),.35,.4-.13*i)
        play(.211,puff(.08,150,2440,.0009,.014),.73,-.29)
    elif name == 'evening':
        # A curtain crossing the stereo field, and upper partials left in the air.
        t = clock(1.37)
        fold = curve(t,0,0,.035,.23,.21,.18,.53,.87,.65,1,.91,.42,1.37,0)
        for i,p in enumerate([-.61,0,.61]):
            w = np.exp(-((t-(.28+.28*i))/.36)**2)
            play(0,noise(len(t),240,2600+i*510,3)*fold*w,.21,p)
        for j,n in enumerate([78,76,69,62]):
            at = j*.125
            ring = glass(frequency(n),1.31-at)
            play(at,ring[::-1] if j==0 else ring,.19+.054*j,-.39+j*.26)
        play(.035,air(293.66,1.31,False),.37)
    long = name in ('evening','new','came')
    room(bus,.66 if long else .21,.134 if long else .089)
    tail = min(len(bus)//6,samples(.092))
    bus[-tail:] *= np.linspace(1,0,tail,dtype='f')[:,None]**2
    return bus


def chirrup(f, dur):
    t = clock(dur)
    z = t/dur
    hz = f*(.88+.175*np.sin(2.67*z)+.013*np.sin(32*z))
    a = np.cumsum(hz,dtype='d')*(TAU/SR)
    return ((np.sin(a)+.14*np.sin(2*a)+.065*noise(len(t),1300,4970))*
            np.sin(math.pi*z)**1.6).astype('f')


# BS.1770 K weighting at 44.1 kHz, measured in overlapping windows. Short
# gestures are matched by their strongest 100 ms rather than padded with silence.
def loudness(bus, continuous):
    n = len(bus)
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n)).astype('F')
    h = ((1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
         * (1-z)**2/(1-1.98916967*z+.98919904*z*z))
    energy = np.zeros(n,dtype='f')
    for c in range(2):
        energy += np.fft.irfft(np.fft.rfft(bus[:,c])*h,n)**2
    size = samples(.4 if continuous else .1)
    cumulative = np.concatenate(([0], np.cumsum(energy,dtype='d')))
    k = np.arange(0,n-size+1,size//(4 if continuous else 10))
    power = (cumulative[k+size]-cumulative[k])/size
    value = power[power > .1*np.mean(power)].mean() if continuous else power.max()
    return -.691+10*math.log10(value)


def restrain(bus, threshold, amount):
    # Look around each 10 ms frame, including through the loop point.
    # Move the two faders together over a rounded 180 ms window.
    energy = np.mean(bus.reshape(-1,882)**2,axis=1)
    window = np.hanning(19)
    local = np.convolve(np.pad(energy,9,mode='wrap'),window/window.sum(),'valid')
    excess = local/(np.mean(energy)*threshold)
    gain = (1+excess**3)**(-amount/6)
    grid = np.arange(len(gain))*441+220
    bus *= np.interp(np.arange(len(bus)),grid,gain,period=len(bus)).astype('f')[:,None]


def master(bus, level, loop_name=None):
    # Reject DC and sub-bass, keep the phone midrange and tame the very top.
    n = len(bus)
    f = np.fft.rfftfreq(n,1/SR).astype('f')
    eq = 1/np.sqrt((1+(57/np.maximum(f,1))**4)*(1+(f/11700)**8))
    eq[0] = 0
    for c in range(2):
        bus[:,c] = np.fft.irfft(np.fft.rfft(bus[:,c])*eq,n)
    if loop_name:
        if loop_name in MUSIC:
            restrain(bus,2.3,.53)
        elif loop_name in ('stone','earth','water'):
            restrain(bus,1.72,.64)
        region = bus[:1323]
        # Prefer a quiet sample on both sides of the cut.
        i = 1+np.argmin(np.max(np.maximum(abs(region[1:]),abs(region[:-1])),axis=1))
        bus = np.roll(bus,-int(i),axis=0)
        # Bring the crossing closer to zero for the first playback. A smooth
        # offset has the same value and slope on either side of the splice.
        radius = samples(.006)
        offset = np.hanning(radius*2)[:,None]*(bus[0]+bus[-1])*.5
        bus[-radius:] -= offset[:radius]
        bus[:radius] -= offset[radius:]
    else:
        bus[:18] *= np.linspace(0,1,18,dtype='f')[:,None]
        bus[-221:] *= np.linspace(1,0,221,dtype='f')[:,None]
    bus *= 10**((level-loudness(bus,bool(loop_name)))/20)
    # Rounded knee above the normal playing range.
    high = np.abs(bus)>.54
    bus[high] = np.sign(bus[high])*(.54+.22*np.tanh((np.abs(bus[high])-.54)/.22))
    return bus


def save(folder, name, bus):
    # Triangular dither at one quantisation step.
    pcm = np.rint(bus*32768 + rng.random(bus.shape,dtype='f') -
                  rng.random(bus.shape,dtype='f')).astype('<i2')
    with wave.open(str(folder/(name+'.wav')), 'wb') as out:
        out.setparams((2,2,SR,0,'NONE','not compressed'))
        out.writeframes(pcm.tobytes())


def render(folder):
    folder.mkdir(parents=True,exist_ok=True)
    def start(name):
        global rng
        # Per-file seeds keep unrelated takes stable when editing an instrument.
        rng = np.random.default_rng([SEED,*name.encode('ascii')])
    for name in MUSIC:
        start(name)
        save(folder,name,master(score(name),-18,name))
    (folder/'music.json').write_text(json.dumps(MUSIC,indent=2)+'\n')
    for name,level in dict(earth=-25.5,sand=-27,stone=-26,water=-25.5,rain=-30).items():
        start(name)
        save(folder,name,master(stream(name),level,name))
    for stem,level,count in [('tap',-25,1),('dig',-24.7,4),('seed',-26,4),('sprout',-27,4),
                             ('build',-20,2),('no',-19.4,1),('back',-22.5,1),('came',-19.8,3),
                             ('new',-17.55,1),('page',-23,1),('evening',-20.5,1)]:
        for j in range(count):
            name = stem+(str(j+1) if count>1 else '')
            start(name)
            gain = level+u(-.42,.42) if count>1 else level
            save(folder,name,master(action(stem,j),gain))


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
