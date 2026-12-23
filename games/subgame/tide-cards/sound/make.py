"""Tide Cards. Run with Python and NumPy. All oscillators and noises start here."""
import sys
import json
import wave
from pathlib import Path

import numpy as np

SR = 44100
BPM, BARS, METER = 90, 32, 4
BEAT = 60 / BPM
LENGTH = round(BARS * METER * BEAT * SR)
TAU = 2 * np.pi
rng = np.random.default_rng(244031)
rand = rng.uniform
sin = np.sin
exp = np.exp


def time(sec):
    return np.arange(round(sec * SR)) / SR


def stereo(sec):
    return np.zeros((round(sec * SR), 2), np.float32)


def env(t, *points):
    return np.interp(t, points[::2], points[1::2])


def attack(t, sec):
    return np.sin(np.minimum(t / sec, 1) * (np.pi / 2)) ** 2


def ends(t, start=.001, end=.015):
    return attack(t, start) * attack(t[-1] - t, end)


def osc(freq):
    return sin(TAU / SR * np.cumsum(freq))


def noise(t, low, high, slope=2):
    # Smooth spectral skirts keep the swishes free of tuned edges.
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    w = (1 + (f / high)**(2*slope))**-.5
    w *= (1 + (low / (f+.01))**(2*slope))**-.5
    x = np.fft.irfft(np.fft.rfft(rng.normal(size=n)) * w, n=n)
    return x / np.sqrt(np.mean(x*x))


def note(s):
    if isinstance(s, (float, int)):
        return s
    return (int(s[-1])+1)*12 + 'C D EF G A B'.index(s[0]) + s.count('#')-s.count('b')


def hz(p):
    return 440 * 2**((note(p)-69)/12)


def put(bus, sec, x, gain=1, pan=0, loop=False):
    # Equal-power position. At a loop boundary keep even the last sample of a tail.
    i = round(SR * sec)
    if loop:
        i %= len(bus)
    if x.ndim == 1:
        x = x[:, None] * (gain * np.sqrt([1-pan, 1+pan]))
    else:
        x = x * gain
    count = min(len(bus)-i, len(x))
    if count > 0:
        bus[i:i+count] += x[:count]
    if loop and count < len(x):
        bus[:len(x)-count] += x[count:]


def diffuse(x, decay, wet, loop=False):
    # A short wooden veranda. Uncorrelated late reflections with a shared early wall.
    t = time(decay)
    mono = x.mean(1)
    y = x.copy()
    block = 131072
    n = 2**int(np.ceil(np.log2(block+len(t))))
    kernels = []
    for _ in range(2):
        ir = (noise(t, 240, 4500) * exp(-10*t/decay) +
              noise(t, 150, 1700) * exp(-6.7*t/decay))
        ir *= attack(t, .064*decay) * ends(t)
        ir /= np.linalg.norm(ir)
        for delay, level in [(.012, .43), (.023, -.34), (.037, .25), (.052, .27)]:
            ir[round(delay * rand(.79, 1.22)*SR)] += level
        kernels.append(np.fft.rfft(ir, n=n))
    for i in range(0, len(x), block):
        part = mono[i:i+block]
        out = np.fft.irfft(np.fft.rfft(part, n=n)*kernels, n=n).T
        out = out[:len(part)+len(t)-1]
        put(y, i/SR, out, wet, loop=loop)
    return y


def body(t, modes, bend=0, speed=.012):
    # A short impulse excites independent, differently damped resonances.
    u = TAU * (t + bend*speed*(1-exp(-t/speed)))
    return sum(a*sin(f*u) * exp(-t/d) for f, a, d in modes)


def string(p, dur, bass=False, palm=0):
    f = hz(p)*rand(.9986, 1.0014)
    t = time(dur+.13)
    # Displacement of a triangular pluck, sampled a little away from the bridge.
    pos = rand(.17, .29) if bass else rand(.112, .204)
    u = TAU*f*(t + .006*.04*(1-exp(-t/.04)))
    decay = (.58 if bass else .52) * (1-.64*palm)
    y = np.zeros(len(t))
    for k in range(1, 15 if bass else 19):
        a = np.sin(k*np.pi*pos) / (k**(1.30 if bass else 1.14)*np.sin(np.pi*pos))
        # Body response of the small nylon guitar and the hollow bass.
        fk = f*k
        if bass:
            a *= (.76 if k == 1 else .87) * (1+.36*exp(-((fk-190)/80)**2))
        else:
            a *= .83 + .4*exp(-((fk-405)/100)**2) + .33*exp(-((fk-970)/375)**2) + .41*exp(-((fk-2340)/1025)**2)
        phase = k*u*(1+.000032*k*k) + rand(-.4, .4)
        y += a*sin(phase)*exp(-t*(1+.109*(k-1)**1.34)/decay)
    # Finger release, a resonating soundboard, then the left hand damps the string.
    n = min(len(t), round(SR*.14))
    v = t[:n]
    y[:n] += ((.09 if bass else .19)*noise(v, 680, 3640)*exp(-v/.008) +
              body(v, [(101, .2, .032), (205, .15, .023), (428, .12, .014)]))*ends(v)
    return y*exp(-np.maximum(t-dur, 0)/.027)*ends(t, .003)


def pan_note(p, dur):
    # Tuned steel with a wooden mallet, including two slightly split modes.
    f = hz(p)*rand(.9988, 1.0012)
    t = time(dur+.23)
    d = min(.54, .23+dur*.47)
    y = body(t, [(f, .84, d), (f*1.004, .21, d*.8), (f*2.004, .45, .236),
                 (f*3.002, .31, .15), (f*3.953, .154, .076), (f*5.37, .126, .032),
                 (f*2.945, .072, .084)], .013, .016)
    y += .211*noise(t, 810, 3700)*exp(-t/.009)
    return y*ends(t, .0026, .09)*exp(-np.maximum(0, t-dur)/.069)


def flute(p, dur, into=0):
    # A little air before the pitch settles. Vibrato grows only on long notes.
    t = time(dur+.085)
    a = rand(.027, .057)
    breath = noise(t, 550, 5100)
    vib = sin(TAU*rand(4.65, 5.4)*t+rand(0, TAU))*np.minimum(t/.35, 1)
    cents = (-34 + into)*exp(-t/.035)+14*vib+4*sin(TAU*2.7*t)-23*exp((t-t[-1])/.05)
    phase = np.cumsum(hz(p)*(TAU/SR) * 2**(cents/1200))
    u = ends(t, a, min(.135, dur*.4))
    edge = .69+.34*exp(-t/.087)+.12*vib
    y = sin(phase)+edge*(.325*sin(2*phase+.4)+.23*sin(3*phase)+.12*sin(4*phase)
                         +.064*sin(5*phase+.12)+.042*sin(6*phase))
    y = y*(.92+.055*vib+.05*sin(t*13)+.10*sin(np.pi*t/t[-1])-.11*(t/t[-1])**2) + breath*(.054+.15*exp(-t/.08))
    return y*u


def skin(f, d, slap):
    t = time(d*4)
    y = body(t, [(f, 1, d), (f*1.56, .48, d*.56), (f*2.07, .32, d*.35),
                 (f*2.63, .2, d*.28)], .53, .007)
    return (y + slap*noise(t, 560, 4200)*exp(-t/.011))*ends(t, .0017)


def stick(f):
    t = time(.14)
    return (body(t, [(f,.76,.024), (f*1.48,.46,.017), (f*2.7,.21,.01)],
                 .08,.004) + .45*noise(t,850,5500)*exp(-t/.012))*ends(t,.0007)


def seeds(d):
    t = time(d)
    pulse = env(t/d, 0,0, .09,.4, .28,1, .45,.76, .7,.28, 1,0)
    grains = np.interp(t, t[::91], rand(.27,1.32,len(t[::91])))
    return noise(t, rand(3350,4600), 9700) * grains*pulse*ends(t)


# Each chord contains four strings from low to high. Slash bass is scored separately.
CHORDS = {
    'D': 'F#3 B3 E4 A4', 'D7': 'F#3 C4 E4 A4', 'Dmaj9': 'F#3 A3 C#4 E4',
    'F#m': 'A3 C#4 E4 A4', 'F#7': 'A#3 C#4 E4 G#4', 'Ch': 'G3 B3 C#4 E4',
    'Bm': 'F#3 A3 D4 F#4', 'B7': 'F#3 A3 D#4 F#4', 'B9': 'A3 C#4 D#4 F#4',
    'Em': 'G3 B3 D4 F#4', 'A': 'G3 B3 C#4 F#4', 'A7': 'G3 A3 C#4 E4',
    'Am': 'G3 B3 C4 E4', 'G': 'F#3 A3 B3 D4', 'G6': 'G3 B3 D4 E4',
    'Gm': 'G3 Bb3 D4 E4'
}
# Chords, bass pattern. A trailing + is a late pickup to the next bar.
CHART = [
    ('D', 'D2 A2 E2+'), ('Dmaj9', 'C#2 D2'), ('Bm', 'B1 F#2 E2+'), ('F#m B7','F#2 B1 D#2+'),
    ('Em','E2 B2'), ('A','A1 E2 C#2+'), ('D','D2 A2 F#2+'), ('Em A7','E2 A1 C#2+'),
    ('D','D2 A2'), ('Ch F#7','C#2 F#2 A#1+'), ('Bm','B1 F#2 B2+'), ('Am D7','A2 D2'),
    ('G','G2 D2'), ('Gm','G2 D2 G2+'), ('Dmaj9 Bm','F#2 B1'), ('Em A','E2 A1 C#2+'),
    ('G','G2 D2'), ('A','G2 E2 G2+'), ('F#m','F#2 C#2'), ('B9','B1 F#2 D#2+'),
    ('Em','E2 B1'), ('Gm','G2 D2 G#2+'), ('D B7','A2 B1 D#2+'), ('Em A7','E2 A1 C#2+'),
    ('D','D2 A2'), ('Dmaj9','F#2 D2 A#1+'), ('Bm','B1 F#2 B2+'), ('Am D7','A2 D2 F#2+'),
    ('G6','G2 D2'), ('A','A1 E2 C#2+'), ('D','D2 A2 F#2+'), ('Em A7','E2 A1')
]
# Beat, pitch, length in beats. A little late on the upbeats.
THEME = [
    '0 F#4 .42  .5 A4 .4  1 B4 1.25  2.5 A4 .56  3.5 E4 .45',
    '0 F#4 1.55  2 E4 .43  2.5 D4 1.05',
    '.5 F#4 .42  1 A4 .45  1.5 B4 1.22  3 D5 .4  3.5 C#5 .41',
    '0 A4 1.4  2 F#4 .76  3 D#4 .75',
    '0 E4 .42  .5 G4 .42  1 B4 1.23  2.5 A4 .71  3.5 F#4 .42',
    '0 E4 .83  1 C#4 .43  1.5 E4 1.08  3.5 A3 .42',
    '0 D4 1.25  1.5 F#4 .42  2 E4 .42  2.5 D4 1.15',
    '',
]
MELODY = THEME + [
    THEME[0], '0 G4 1.29  1.5 E4 .48  2 C#4 .5  2.5 A#3 .8  3.5 C#4 .42',
    '0 D4 .45 .5 F#4 .46 1 A4 1.25 2.5 F#4 .85 3.5 D4 .41',
    '0 E4 1.37  1.5 G4 .37  2 A4 .45  2.5 C5 1.15',
    '0 B4 1.44  1.5 A4 .47  2 F#4 .95  3.5 D4 .41',
    '0 E4 .91  1 G4 .36  1.5 Bb4 1.24 3.5 G4 .43',
    '0 A4 1.33  1.5 E4 .45  2 F#4 1.37',
    '0 E4 .68  1 G4 .42  1.5 F#4 .86  2.5 E4 .76',
    # Middle eight, longer breaths over a pedal G.
    '.5 D5 1.66  2.5 B4 .39  3 A4 .4  3.5 B4 .44',
    '0 C#5 1.14 1.5 A4 1.04',
    '.5 C#5 1.6  2.5 A4 .4  3 F#4 .44  3.5 A4 .41',
    '0 B4 1.35  1.5 F#4 .45  2 D#4 .75',
    '0 E4 .43  .5 F#4 .46  1 G4 1.04 2.5 B4 1.23',
    '0 Bb4 1.28  1.5 G4 .43  2 E4 1.34  3.5 G4 .41',
    '0 F#4 .9  1 A4 .45  1.5 D5 .39  2 D#5 1.46',
    '0 E5 .8 1 D5 .42  1.5 B4 .45  2 C#5 .85',
    THEME[0], THEME[1], THEME[2],
    '0 C5 1.24  1.5 A4 .43  2 F#4 .82  3 E4 .41  3.5 D4 .39',
    '0 G4 .43 .5 B4 .41 1 D5 1.21 2.5 B4 .76 3.5 G4 .45',
    '0 A4 1.29  1.5 F#4 .46  2 E4 1.12  3.5 C#4 .41',
    '0 D4 1.35  1.5 F#4 .43  2 A4 .43 2.5 D5 1.26', ''
]
ANSWERS = {
    1: '3 B4 .43 3.5 A4 .4', 3:'2 B4 .42 2.5 A4 .46 3 F#4 .83',
    6: '3 F#4 .43 3.5 A4 .45', 7: '0 B4 .92 1.5 G4 .41 2 E4 .69 3 C#4 .47',
    9: '2.5 C#5 .4 3 E5 .49', 12: '2.5 B4 .39 3 D5 .85',
    14: '2.5 D5 .4 3 C#5 .4 3.5 B4 .4',
    16: '0 B3 .7 1.5 D4 .41 2 F#4 .74', 17:'2.5 E4 .48 3 G4 .39 3.5 B4 .43',
    18: '0 A3 .79 1.5 C#4 .41 2 E4 .82', 19:'2.5 A4 .44 3 B4 .45 3.5 F#4 .46',
    21:'2.5 G4 .38 3 Bb4 .78', 23:'3 E4 .41 3.5 C#4 .4',
    25:'3 C#5 .44 3.5 A4 .42', 27:'2.5 A4 .47 3 C5 .8',
    30:'3 B4 .44 3.5 A4 .44', 31:'0 G4 .78 1 E4 .4 1.5 D4 .45 2 C#4 .9 3 A3 .4'
}


def at(bar, beat):
    return BEAT*(4*bar + beat + (.042 if beat % 1 == .5 else 0)) + rand(-.009,.009)


def backing(b, strings, beat):
    symbols, bass = CHART[b]
    chords = symbols.split()
    bridge = 16 <= b < 22
    quiet = b in (7,15,23,31)
    # Thumb and three fingers, alternating between rolled and choked chords.
    rhythm = [
        [(0,.81), (1.5,.34), (2.5,.72), (3.5,.25)],
        [(.5,.38), (1,.64), (2,.4), (3,.69)],
        [(0,.48), (1.5,.68), (2.5,.33), (3,.61)],
        [(.5,.37), (1,.41), (2,.77), (3.5,.25)]
    ][b%4]
    if quiet:
        rhythm = [(0,.9),(1.5,.29),(2,.94)]
    if bridge:
        rhythm = [(0,1.45),(1.5,.34),(2.5,1.25)]
    if b in (8,24):
        rhythm = [(.5,.41),(1.5,.61),(2.5,.66),(3.5,.24)]
    if b==23:
        rhythm = [(0,.62),(1.5,.26),(2,.46)]
    for pos, span in rhythm:
        voicing = CHORDS[chords[int(pos>=2 and len(chords)>1)]].split()
        level = (.108 if span>.45 else .081)*rand(.87,1.1)
        start = at(b,pos)
        order = [0,1,2,3] if span>.4 else [3,2,1]
        if bridge or b in (6,30):
            order = [0,2,1,3]
        for i,k in enumerate(order):
            offset = (.077 if bridge and span>1 else .009)*i
            y = string(voicing[k], span*BEAT, palm=.16 if span>.45 else .74)
            put(strings, start+offset, y, level*(1-.067*k), -.4+.067*k, True)
    for k,p in enumerate(bass.split()):
        pos = (0,2,3.5)[k]
        d = (1.33,1.12,.38)[k]
        if bridge and k==0:
            d = 1.82
        put(beat,at(b,pos),string(p.strip('+'),d*BEAT,True),(.325,.288,.192)[k],0,True)
    # A second guitar picks an occasional note out of the voicing.
    if (b%4 in (1,2) or bridge) and b not in (16,17):
        for pos,k in [(.5,1),(1.5,3),(2.5,2),(3.5,3)]:
            tones = CHORDS[chords[int(pos>=2 and len(chords)>1)]].split()
            put(strings,at(b,pos)+.018,string(tones[k],.35),.081,.46,True)


def percussion(b, beat):
    bridge = b in range(16,20)
    rest = b in (7,15,23,31)
    def hit(pos, x, amp, pan):
        put(beat, at(b,pos),x,rand(.89,1.1)*1.66*amp,pan,True)
    if b not in (16,17,31):
        for pos in [0,2]:
            hit(pos,skin(rand(78,83),.084,.08),.146,0)
            if not bridge and not rest and (pos==2 or b%3):
                hit(pos+1.5,skin(94,.048,.052),.089,.03)
    for k in range(8):
        if (bridge and k%2==0) or (rest and k>4):
            continue
        hit(k/2-.038+.025*(k%2), seeds(rand(.112,.179)), [.031,.048,.027,.041][k%4],.51-k%2*.15)
    if not bridge and b:
        for pos in [[1,2.5],[1,3],[1.5,3],[1]][b%4]:
            hit(pos,stick(rand(827,857)),.112,-.52)
    if b>=4 and not bridge:
        fill = [(1.5,208,.067),(3,166,.106)] if b%2==0 else [(.5,184,.066),(2.5,203,.064)]
        if rest:
            fill = [(1,175,.09),(1.5,231,.10),(2,171,.12)]
        if b==31:
            fill = [(1,191,.086)]
        for pos,f,amp in fill:
            hit(pos,skin(f,rand(.046,.094),.36),amp,.39)
    if b in (7,15,23):
        for k in range(4):
            hit(3+.25*k, seeds(.081),.019+k*.009,.5-.2*k)


# Lower voice under the held notes of the last chorus, indexed by bar and beat.
HARMONY = {
    (24,1):'F#4', (25,0):'D4', (25,2.5):'A3', (26,1.5):'F#4',
    (27,0):'A4', (27,2):'D4', (28,1):'B4', (28,2.5):'G4',
    (29,0):'F#4', (29,2):'C#4',
}


def tune(b, lead):
    for answer, part in enumerate([MELODY[b], ANSWERS.get(b,'')]):
        tokens = part.split()
        wind = (8 <= b < 24) != bool(answer)
        for i in range(0,len(tokens),3):
            pos, p, span = tokens[i:i+3]
            pos, d = float(pos), float(span)*BEAT
            start = at(b,pos) + (.024 if wind else .013)
            accent = (1 if d>.47 else .88)*rand(.94,1.06)
            base = .258 if not answer else .148
            if 16<=b<20:
                base *= .89 if not answer else 1.17
            if b in (17,19,21) and answer:
                base *= 1.18
            if i+3==len(tokens) and d>.47:
                accent *= .91
            if wind:
                sound = flute(p,d, -64 if i==0 else 0)
                put(lead,start,sound,accent*base*.69,.17,True)
            else:
                put(lead,start,pan_note(p,d),accent*base,-.07,True)
            if not answer and (b,pos) in HARMONY:
                q = HARMONY[b,pos]
                put(lead,start+.028,flute(q,d*.95),.092,.31,True)
            if b in (0,4,8,24,28,30) and i<=6 and not answer:
                put(lead,start+.012,string(note(p)+12,d*.64),.048,.38,True)


def beach():
    lead, strings, beat = [np.zeros((LENGTH,2),np.float32) for i in range(3)]
    for b in range(BARS):
        backing(b,strings,beat)
        percussion(b,beat)
        tune(b,lead)
    # A distant expanse of surf, quieter than the waves used for feedback.
    for i in range(15):
        d = rand(6,9)
        t = time(d)
        swell = ends(t,d*.52,d*.48)
        for side in [-.87,.87]:
            shore = noise(t,155,820)+.6*noise(t,820,4800)
            put(beat,i*BARS*4*BEAT/15+rand(-.5,.5),swell*shore,.005,side,True)
    mix = diffuse(beat,.52,.105,True) + diffuse(strings,.79,.185,True)
    # Quiet, offset returns of the tune off the beach huts.
    for delay, gain, pan in [(.75,.096,-.62),(1.5,.052,.65)]:
        put(mix,delay*BEAT,lead.mean(1),gain,pan,True)
    return mix + diffuse(lead,1.23,.247,True)


# Foley. The spring of bent card stock and the scrape of the two faces are separate.
def paper(d, flip=0):
    t = time(d)
    p = t/d
    rib = (.73+.19*sin(TAU*(47*t+152*t*t))+.08*sin(TAU*t*131))
    dry = noise(t,1400,6400) * env(p,0,.2,.31,1,.71,.67,1,0)
    thick = noise(t,390,1850) * env(p,0,.1,.15,.81,.64,.5,1,0)
    y = (.49*dry + .53*thick)*rib
    if flip:
        for i in range(3):
            a = p-(.05+i*.26)
            # The sheet relaxes after each flex, dropping the resonant frequency.
            pulse = np.maximum(0,1-abs(a)*5)
            phase_rate = (255+i*76)*(1-.32*np.tanh(a*9))
            y += (osc(phase_rate)+.22*osc(2.65*phase_rate))*pulse*.71
    return y*ends(t,.0013,.014)


def snap(f=415):
    t = time(.089)
    return (body(t,[(f,1,.014),(f*1.65,.51,.009),(f*3.1,.31,.006)],-.17) +
            noise(t,1450,5600)*.29*exp(-t/.008))*ends(t,.00075)


def shell(p,d=.21):
    t = time(d)
    f = hz(p)
    return (body(t,[(f,.95,d*.257),(f*1.998,.41,d*.185),(f*2.95,.21,d*.129),
                    (f*3.94,.18,d*.084),(f*5.13,.119,.009)],.024,.012)+
            noise(t,950,5100)*exp(-t/.005)*.085)*ends(t,.0016,.039)


def cards():
    x = stereo(.12)
    put(x,0,snap(668),.53)
    put(x,.007,stick(1170),.28,.13)
    put(x,.006,paper(.052),.097,-.11)
    yield 'tap',x
    x = stereo(.25)
    for i, f in enumerate([407,302]):
        t = time(.138)
        muted = body(t,[(f,.81,.037),(1.97*f,.65,.034),(2.9*f,.36,.024),
                         (4.27*f,.24,.017)],.23,.017)
        put(x,i*.103,muted*ends(t,.002),.75+i*.24,.07-.14*i)
        put(x,i*.103,snap(740-i*88),.44)
    yield 'nope',x
    for k,p in enumerate(['D5','F#5','A5']):
        x = stereo(.25)
        put(x,0,paper(.089),.32,-.16)
        put(x,.004,snap(454+25*k),.49)
        put(x,.012,shell(p),.84,.09)
        put(x,.026,shell(note(p)-12,.128),.28,-.12)
        yield 'take'+str(k+1),x
    for k in range(2):
        x = stereo(.22)
        put(x,0,snap(319+36*k),.41,-.22)
        put(x,.004,paper(.161+.009*k,1),.55,.05)
        put(x,.105+.016*k,snap(408-41*k),1,.19)
        put(x,.128+.011*k,paper(.064),.31,.2)
        yield 'turn'+str(k+1),x
    x = stereo(.30)
    put(x,0,paper(.204,1)[::-1],.46,.23)
    put(x,0,snap(590),.35,.24)
    put(x,.014,shell('A5',.105)[::-1],.45,.12)
    put(x,.093,shell('F#5',.103)[::-1],.54,-.05)
    put(x,.183,shell('D5',.115),.7,-.22)
    yield 'undo',x


def bubble(f, d, sweep=.19):
    # A trapped air bubble gets smaller as it breaks the surface.
    t = time(d)
    return body(t,[(f,1,d*.21),(2.02*f,.15,d*.11)],-sweep,d*.18)*ends(t,.001,.014)


def foam(x,start,d,shape,band,amp):
    t = time(d)
    for pan in (-.78,.78):
        coast = noise(t,*band)
        uneven = np.interp(t,t[::728],rand(.64,1.24,len(t[::728])))
        put(x,start,coast*uneven*env(t/d,*shape)*ends(t,.006,.038),amp,pan)


def spray(x, start, d, count, f1, f2, amp, spread=.55):
    for i in range(count):
        u = rand(0,1)
        f = f1*(f2/f1)**u * 2**rand(-spread,spread)
        y = bubble(f,rand(.032,.108),rand(.08,.38))
        put(x,start+u*d,y,amp*rand(.28,1)*(1-.44*u),rand(-.7,.7))


def tide(rise, variant):
    x = stereo(.9)
    if rise:
        foam(x,0,.89,[0,.13,.19,.52,.5,1,.68,.84,1,0],(125,623),.183)
        foam(x,.027,.85,[0,0,.43,.4,.63,1,.8,.45,1,0],(528,3480),.131)
        spray(x,.049,.61,52,379,1740,.27)
        # A pair of hollow surges under the breaking crest.
        for i,f in enumerate([262,387]):
            t = time(.385)
            u = f*(1+.047*variant)*(1-.27*exp(-t/.116))
            y = (osc(u)+.51*osc(u*1.96)+.16*osc(u*3.03))*ends(t,.066,.23)
            put(x,.013+i*(.255+.023*variant),y,.284,-.28+i*.52)
    else:
        foam(x,0,.88,[0,.12,.17,.65,.32,1,.61,.84,1,0],(162,748),.158)
        foam(x,0,.59,[0,.095,.1,.24,.24,1,.38,.74,.61,.28,1,0],(975,5770),.115)
        spray(x,.059,.686,67,2020,337,.33)
        for i,p in enumerate(['A5','F#5','D5']):
            put(x,.084+i*(.175-.011*variant),bubble(hz(p),.249,.11),.5,.29-i*.27)
    return x


def water():
    for k in range(2):
        yield 'up'+str(k+1),tide(True,k)
        yield 'down'+str(k+1),tide(False,k)
    x = stereo(.5)
    foam(x,0,.35,[0,.18,.06,1,.3,.46,1,0],(316,4700),.175)
    put(x,0,bubble(389,.198,.57),1)
    put(x,.059,bubble(743,.155,.44),.69,.21)
    spray(x,.023,.33,43,740,2140,.44)
    put(x,.286,bubble(1160,.135,.32),.49,-.34)
    yield 'splash',x
    x = stereo(.9)
    t = time(.55)
    pail = body(t,[(183,.78,.136),(448,.61,.127),(691,.39,.14),
                   (1020,.19,.19),(1918,.08,.038)],.12)
    put(x,0,pail*ends(t),1,-.24)
    put(x,.021,skin(123,.087,.23),.87)
    foam(x,0,.858,[0,.05,.18,.5,.41,1,.56,.84,1,0],(113,1153),.214)
    foam(x,.1,.78,[0,0,.22,.45,.36,1,.66,.37,1,0],(837,5800),.181)
    spray(x,.05,.31,33,319,1608,.45)
    spray(x,.36,.42,44,1320,319,.44)
    put(x,.39,pail[:round(.46*SR)]*attack(time(.46)[::-1],.08),.55,.26)
    for i,f in enumerate([665,586,447,297]):
        put(x,.4+.091*i,bubble(f,.19,.35),.72-i*.07,.43-i*.2)
    yield 'bucket',x


def glass(p,d):
    f = hz(p)
    t = time(d)
    return body(t,[(f,.86,.194),(1.004*f,.21,.23),(2.002*f,.23,.134),
                   (2.754*f,.18,.067),(4.222*f,.1,.057)],.006)*ends(t,.003,.103)


def results():
    x = stereo(.7)
    for i,p in enumerate(['D6','A6','F#7']):
        put(x,i*.067,glass(p,.67-i*.07),[1,.52,.24][i],[-.21,.23,.01][i])
    put(x,.024,pan_note('D5',.33),.55)
    yield 'star',x
    # Compress the rhythm of the opening into a two-beat pickup and a held D6 chord.
    x = stereo(2.4)
    for i,(p,s) in enumerate(zip(['F#4','A4','B4','A4','D5'],[0,.177,.348,.714,.902])):
        d = .275 if i<4 else .93
        put(x,s,pan_note(p,d),.88 if i<4 else 1.05,-.17)
        put(x,s+.017,flute(p,d*.85),.48,.16)
        put(x,s+.008,shell(note(p)+12,.34),.39,.22)
    for i,p in enumerate(['D3','A3','B3','F#4','A4','D5','F#5','A5']):
        put(x,.887+i*.031,string(p,.99),.42,-.48+i*.12)
    for s,p in [(0,'D2'),(.34,'A2'),(.895,'D2')]:
        put(x,s,string(p,.32 if s<.8 else 1,True),.87)
        put(x,s,skin(138,.085,.31),.42)
    for i,p in enumerate(['A5','D6','F#6','B6','A6']):
        put(x,1.14+.087*i,glass(p,.82),.39-i*.042,.49-.21*i)
    foam(x,0,2.34,[0,.1,.16,.5,.39,1,1,0],(380,5250),.054)
    yield 'win',x
    x = stereo(1.8)
    for i,(p,s) in enumerate(zip(['B4','A4','F#4','E4'],[0,.23,.498,.804])):
        put(x,s,pan_note(p,.29 if i<3 else .634),.77,-.21)
        put(x,s+.01,string(note(p)-12,.56),.61,.16)
    for i,p in enumerate(['B2','F#3','A3','D4']):
        put(x,.801+i*.04,string(p,.685),.43,.4-i*.23)
    foam(x,0,1.77,[0,.1,.3,.54,.6,1,1,0],(162,1460),.092)
    spray(x,.84,.72,26,850,337,.19)
    yield 'lose',x


def weight(f):
    # Squared response of the two BS.1770 stages at this sampling rate.
    z = np.exp(-1j*TAU*f/SR)
    pre = (1.530841230050348-2.650979995154729*z+1.169079079921587*z*z)/(
        1-1.663655113256020*z+.712595428073225*z*z)
    hp = (1-z)**2/(1-1.9891696736297957*z+.9891990357870394*z*z)
    return np.abs(pre*hp)**2


def finish(name,x):
    if name == 'beach':
        y = x*.486
    else:
        # For brief sounds use the loudest 120 ms, independent of the tail length.
        x = diffuse(x,.46 if len(x)<SR else .87,.109 if len(x)<SR else .21)
        x *= ends(time(len(x)/SR),.00055,min(.069,len(x)/SR*.17))[:,None]
        k = weight(np.fft.rfftfreq(len(x),1/SR))**.5
        e = np.fft.irfft(np.fft.rfft(x,axis=0)*k[:,None],axis=0,n=len(x))
        energy = np.r_[0,np.cumsum((e*e).sum(1))]
        w = round(.12*SR)
        db = 10*np.log10(np.max(energy[w:]-energy[:-w])/w)-.691
        target = dict(tap=-24.5,nope=-18.9,take=-22.1,turn=-22.8,undo=-20,up=-22,down=-22.6,
                      bucket=-14,splash=-18,star=-15.8,win=-12.6,lose=-15.1)
        y = x*10**((target[name.rstrip('123')]-db)/20)
    return .81*np.tanh(y/.81)


def save(folder,name,x):
    y = finish(name,x)
    # TPDF dither for the last quantization.
    dither = rng.random(y.shape,dtype=np.float32)-rng.random(y.shape,dtype=np.float32)
    pcm = np.rint(y*32768+dither).astype('<i2')
    with wave.open(str(folder/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','NONE'))
        f.writeframes(pcm.tobytes())


def main():
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(exist_ok=True,parents=True)
    save(folder,'beach',beach())
    # Changing the orchestration must not randomize the card and water sounds.
    for seed,group in enumerate([cards,water,results],start=244032):
        rng.bit_generator.state = np.random.default_rng(seed).bit_generator.state
        for name,x in group():
            save(folder,name,x)
    meta = {'beach':dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LENGTH/SR)}
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__=='__main__':
    main()
