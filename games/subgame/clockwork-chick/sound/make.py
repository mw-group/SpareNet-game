"""Clockwork Chick • The night shift. Render with Python 3 and NumPy."""
import json
import math
import sys
import wave
from pathlib import Path
from functools import lru_cache

import numpy as np

SR = 44100
TAU = 2*np.pi
rng = np.random.default_rng(725193)
sin, exp, sqrt = np.sin, np.exp, np.sqrt
R = rng.uniform


def line(seconds):
    return np.arange(round(seconds*SR)) / SR


def hz(note):
    return 440 * 2**((note-69)/12)


def phase(freq):
    return np.cumsum(freq)*(TAU/SR)


def ramp(x):
    p = np.clip(x, 0, 1)
    return p*p*(3-2*p)


def window(t, attack=.002, release=.012):
    return ramp(t/attack)*ramp((t[-1]-t)/release)


def air(t, low, high, slope=1):
    # Random phases in a band, with Gaussian shoulders.
    f = np.fft.rfftfreq(len(t), 1/SR)
    env = exp(-((f-low).clip(max=0)/max(1, low*.32))**2
              -((f-high).clip(min=0)/(high*.24))**2)
    env /= (1 + (f/max(low, high*.25))**2)**(slope*.5)
    z = rng.standard_normal(len(f))+1j*rng.standard_normal(len(f))
    z[0] = 0
    x = np.fft.irfft(env*z, len(t))
    return x / (1e-9+x.std())


def resonances(t, f, modes, lifetime=1, bend=0):
    p = TAU*f*(t + bend*.012*(1-exp(-t/.012)))
    x = np.zeros_like(t)
    for multiple, gain, decay in modes:
        if multiple*f < 15500:
            x += gain*sin(p*multiple)*exp(-t/(lifetime*decay))
    return x


def box(t, f, length=1):
    # The tooth and the two sides of its little resonating case.
    x = resonances(t, f, [(1,.79,.34),(1.003,.23,.29),(2.006,.24,.12),
                       (3.01,.08,.082),(5.18,.086,.035),(6.31,.075,.026),
                       (9.43,.021,.016)], length, .008)
    return (x+.073*air(t,880,5100)*exp(-t/.005))*window(t,.0017,.045)


def wood(t, f, length=1):
    return (resonances(t,f,[(1,1,.134),(2,.16,.064),(3.96,.24,.036),
                    (5.5,.069,.024),(9.2,.058,.012)],length,.023)
            +.13*air(t,460,2600)*exp(-t/.006))*window(t,.001,.021)


def pluck(t, f, bass):
    # String stiffness and loss increase with partial number.
    modes = [(i*sqrt(1+.000061*i*i), a, (.32 if bass else .183)/(1+.14*i**1.6))
             for i,a in enumerate([0,.91,.55,.355,.117,-.074,-.093,-.048,.033,.046,.04,.021]) if i]
    return (resonances(t,f,modes,1,.035) + .072*air(t,300,2700)*exp(-t/.012)
            +.15*sin(2.5*f*TAU*t)*exp(-t/.019))*window(t,.003,.034)


def pipe(t, f, voice):
    # Tongued reed, small brass horn and a pair of bowed strings.
    pad = voice == 'bow'
    brass = voice == 'horn'
    rise = .12 if pad else .021 if brass else .031
    v = sin(TAU*t*R(4.7,5.9)+R(0,6))*ramp((t-.035)/.21)
    breath = air(t,4,22,0)
    pitch = 1+.0049*v+.0017*breath-(.046 if brass else .019)*exp(-t/.021)
    p = phase(f*pitch)
    amps = ([1,.51,.29,.26,.131,.135,.092,.093,.076,.047,.04,.04] if pad else
            [1,.72,.51,.22,.145,.11,.085,.059,.035,.02] if brass else
            [1,.14,.48,.063,.20,.076,.088,.032,.043,.011,.023])
    x = np.zeros_like(t)
    for k,a in enumerate(amps,1):
        if f*k > 12600:
            break
        amp = a/(1+(k*f/(2360 if brass else 1780))**2)
        if pad:
            q = R(0,TAU)
            x += amp*(.55*sin(k*p+q)+.35*sin(k*p*1.004+q+.85)+.28*sin(k*p*.996+q-.91))
        else:
            x += amp*sin(k*p+.12*k*k)*(.78+.33*exp(-t/.124) if k>1 else 1)
    puff = air(t,700,3400)*(.021+.079*exp(-t/.032))
    return ((1+.056*v+.016*breath)*x + puff)*window(t,rise,.103 if pad else .039)*(.83+.17*exp(-t/.11))


def flute(t, f):
    # Air across a tiny stopped pipe, brightening as the pressure rises.
    pressure = window(t,.049,.086)*(.94+.05*sin(TAU*5.3*t)+.017*air(t,7,23))
    p = phase(f*(.985+.015*pressure+.0036*sin(TAU*5.26*t)-.026*exp(-t/.013)))
    jet = (.026+.068*exp(-t/.043))*air(t,1050,5100)
    return pressure*(sin(p)+pressure*(.19*sin(2*p)+.133*sin(3*p)+.042*sin(5*p))+jet)


@lru_cache(maxsize=360)
def voice(kind, note, ms):
    t = line(ms*.001)
    f = hz(note)
    if kind == 'box':
        return box(t,f,.87/(f/530)**.28)
    if kind == 'bar':
        return wood(t,f,1.37)
    if kind == 'flute':
        return flute(t,f)
    if kind in ('bass','pizz'):
        return pluck(t,f,kind=='bass')
    return pipe(t,f,kind)


@lru_cache(maxsize=48)
def drum(kind, v):
    t = line(dict(kick=.28, snap=.19, swish=.15, tick=.078, can=.24, knock=.12)[kind])
    k = 1+.03*v
    if kind == 'kick':
        p = phase(k*(72+114*exp(-t/.024)+178*exp(-t/.004)))
        x = (sin(p)+.38*sin(2*p)+.127*sin(3*p))*exp(-t/.078)+.15*exp(-t/.008)*air(t,400,3200)
    if kind == 'snap':
        x = (.58*air(t,900,5600)*exp(-t/.049)+.34*air(t,310,1600)*exp(-t/.077)
             + resonances(t,k*214,[(1,.77,.043),(1.69,.34,.04),(3.07,.27,.024)],1,.32))
    if kind == 'tick':
        x = air(t,4700,10400)*exp(-t/.019)+resonances(t,1778*k,[(1,.6,.017),(2.41,.3,.009)])
    if kind == 'swish':
        x = air(t,2100,8700)*exp(-t/.060)*ramp(t/.027)
    if kind == 'knock':
        x = wood(t,508*k,.43)
    if kind == 'can':
        x = (air(t,1400,8000)*exp(-t/.054)*.27
             + resonances(t,653*k,[(1,.66,.049),(1.46,.42,.063),(2.28,.33,.038),(4.2,.28,.022)]))
    return x*window(t,.00085,.021)


class Stage:
    def __init__(self, seconds, loop=False):
        self.audio = np.zeros((round(SR*seconds),2))
        self.loop = loop

    def add(self, when, x, gain=1, pan=0):
        i = round(SR*when)
        if self.loop:
            i %= len(self.audio)
        n = min(len(x),len(self.audio)-i)
        if n <= 0:
            return
        a = self.audio
        for c, side in enumerate([-1,1]):
            y = x*(gain*sqrt(1+side*pan))
            a[i:i+n,c] += y[:n]
            if self.loop and n<len(y):
                a[:len(y)-n,c] += y[n:]

    def room(self, span, level):
        # Early reflections, then a dense wooden room. Each tap wraps on music.
        t = line(span)
        dry = self.audio.copy()
        for c in range(2):
            ir = air(t,240,4700)*exp(-6*t/span)*ramp((t-.019)/.028)
            ir *= .73/np.linalg.norm(ir)
            for ms, a in [(13,.44),(28,.35),(43,-.29),(67,.26),(91,-.18)]:
                ir[int(SR*(ms+R(-3,3))*.001)] += a
            size = 1 << (2*len(t)-1).bit_length()
            h = np.fft.rfft(ir, size)
            src = dry[:,c]*.56+dry[:,1-c]*.44
            for start in range(0,len(src),len(t)):
                block = src[start:start+len(t)]
                y = np.fft.irfft(np.fft.rfft(block, size)*h,size)[:len(block)+len(t)-1]
                n = min(len(y),len(src)-start)
                self.audio[start:start+n,c] += y[:n]*level
                if self.loop and n<len(y):
                    self.audio[:len(y)-n,c] += y[n:]*level


# Quarter-note tempi. Each cell of the score below lasts one measure.
FORM = {'shelf': (128,4,32), 'belt': (144,4,36), 'tower': (108,3,36), 'chase': (168,4,28)}
# Chords are arranged from a bass note up to a compact strumming voicing.
HARM = {
    'D': (38,54,57,59,62), 'D7': (38,54,57,60,62), 'Df': (42,54,57,62,64),
    'Dm': (38,53,57,62,64), 'Dm6': (38,53,57,59,62), 'Da': (33,54,57,62,64),
    'Dma': (33,53,57,62,64), 'G': (31,55,59,62,64), 'Gm': (31,55,58,62,65),
    'Gd': (38,55,59,62,64), 'E': (40,56,59,62,64), 'Em': (40,55,59,62,66),
    'A': (33,55,57,61,64), 'As': (33,55,57,62,64), 'A9': (33,55,58,61,64),
    'B': (35,54,57,60,63), 'Bm': (35,54,57,59,62), 'Bb': (34,53,57,58,62),
    'C': (36,55,58,60,64), 'C6': (36,55,57,60,64), 'F': (41,53,57,60,64),
    'F#': (30,54,58,61,64), 'Ed': (40,55,58,62,64), 'Eb': (39,55,58,62,63),
}
# Capitals begin at middle C, lower case an octave higher. Digits give
# duration in eighths. A comma drops an octave, + raises one, - is a rest.
SCORE = {
'shelf': (
'D D G A D Bm Em A | D D7 G Gm Df E Em A | Bm F# G Df Em Bm E A | D D7 G Gm Da B Em A',
"""
D F# A3 E2 G | F#3 D A,2 - A, | B, D G2 B3 A | E3 C# A,2 -2
D F# A3 E2 G | F# D B,2 D2 F#2 | G B d3 B G E | A4 -2 A, C#
D F# A3 E2 G | F#2 A c3 A F# | G B d3 B2 A | Bb3 G D2 E G
F#2 D A3 F# D | E G# B3 A G# E | G2 B A G F# E D | C#2 E2 A2 -2
d3 B F#2 D F# | A#2 B C#3 -2 | B3 A G2 D G | A2 F# D3 -2
E G B2 d3 e | f#2 d B3 A F# | G# B e3 d2 B | A3 E G2 E C#
D F# A3 E2 G | F#3 D c2 A F# | G B d3 e d B | Bb A G3 D E G
F# A d2 A2 F#2 | D# F# B3 D# F# A | G2 E B3 G E | C# E A2 - E C# A,
"""),
'belt': (
'Dm Dm Gd A | Dm Dm G C Dm Bb Ed A | Dm Dm G C F E As A | Bb C F Dm Bb Gm Ed A | Dm D7 G C Bb Gm A9 A',
"""
-3 D2 F G A | -2 D F - D -2 | -3 G2 B A G | E2 - C# E G A C#
D F A3 E2 G | F3 D A,2 - C | D G B2 - A G D | E2 G2 c2 - A
D F A3 E2 G | F2 D2 Bb, D F A | G Bb d2 - Bb G E | C#2 E A2 - A, C#
D F A2 - E2 G | F D - A, D2 F G | B2 G D2 G B d | c3 G E2 D C
A, C F2 A3 c | B2 G# E2 B G# E | D E G2 A2 d2 | c# A - E -2 C# E
F3 A d3 c | G2 E G3 A c | e3 c A2 G A | d2 A F3 D F
Bb3 A F2 D F | G2 Bb d3 c Bb | G Bb e3 d2 Bb | A3 E C#2 -2
D F A3 E2 G | F#2 - A c2 A F# | B G d2 - B A G | E2 G c2 - c E
F A d2 c A F D | G2 - Bb d2 Bb G | A Bb A2 E G E C# | D C# A,2 -4
"""),
'tower': (
'Dm Bb Gm A9 | Dm Dma Bb Gm Ed A Dm A | Dm C6 Bb A Gm Dma Ed A9 | F C6 Gm Dm Bb F Ed A | Dm Bb Gm Dma Ed Eb As A9',
"""
-6 | -4 A2 | Bb3 D2 F | E4 C#2
D F A2 E G | F3 D A,2 | Bb, D F A2 d | Bb3 G F D
E G Bb2 d2 | c#3 A E2 | F2 E D3 | -2 A, C# E G
D F A2 E G | E3 C G,2 | Bb, D F2 A d | c#4 A2
Bb2 G D2 G | A3 F E D | G Bb d2 e2 | c#4 -2
A3 c e f | e2 d c3 | d3 Bb G A | F4 D2
F3 A d e | c A G F3 | E G Bb d2 Bb | A3 E C#2
D F A2 E G | F3 D Bb,2 | D G Bb2 A G | F3 A d2
e2 d Bb2 G | F G Bb3 G | A D E G2 D | C#3 A, -2
"""),
'chase': (
'Dm Dm Bb A Dm Gm Ed A | F C6 Dm A Bb Gm Ed A9 | Dm D7 Gm A Bb Gm Ed A | Dm Bb A9 A',
"""
D F A3 E2 G | F3 D A,2 - A, | Bb, D F2 A d A F | E2 C# A, - E F E
D F A3 E2 G | Bb A G D - D F G | Bb2 G e2 d Bb G | A2 E C# A,2 -2
C F A2 c3 A | G2 E G3 E C | D F A2 d3 e | c#2 A E3 C# E
F A d2 f2 e d | Bb G D2 - G A Bb | d2 e d Bb G E D | C# E A2 -2 A, C#
D F A3 E2 G | F# D A,2 c2 A F# | G Bb d2 - Bb A G | E2 C# E A2 - A
d c A2 F2 D F | G2 Bb d2 Bb G D | E G Bb2 d e d Bb | A3 E C#2 -2
D F A2 - D F A | Bb2 F D - Bb, D F | E2 Bb A G E C# E | A,2 - A, C# E G C#
""")
}


def pitches(cell, meter):
    cursor = 0
    for token in cell.split():
        s = token.rstrip('0123456789')
        length = int(token[len(s):] or '1')
        if s != '-':
            n = 60+'C D EF G A B'.index(s[0].upper())+12*s[0].islower()
            n += s.count('#')-s[1:].count('b')+12*(s.count('+')-s.count(','))
            yield cursor, n, length
        cursor += length
    assert cursor == 2*meter, (cell,cursor)


# Short answering parts, placed in the spaces between statements of the call.
# Indices count bars from zero.
ANSWERS = {
    'shelf': {9:'-4 a2 g2',10:'f#3 e d2 -2',11:'-3 d2 c Bb G',
              15:'-4 e2 c# A',25:'-4 e2 f#2',26:'g3 f# e2 d2',
              27:'d4 -4',30:'-4 B2 G2',31:'A3 C# E2 -2'},
    'belt': {1:'A,2 -3 C D F',5:'-4 A, D F A',7:'-3 C2 E G E',
             15:'-4 E2 G2',17:'-4 G2 E2',23:'-4 F2 E D',27:'-3 A, C# E G A'},
    'tower': {13:'-2 c2 A2',14:'d3 c Bb A',15:'A4 -2',20:'c4 A2',21:'G3 A G E',
              22:'F3 G Bb2',23:'A4 -2',28:'-2 D2 E2',29:'F3 G A2',
              30:'Bb3 A G2',31:'F2 E D3'},
    'chase': {1:'-4 D F A F',3:'-4 A, C# E A',5:'-4 G, Bb, D G',
              9:'-4 G2 E2',11:'-4 E2 C#2',13:'-4 Bb, D F G',19:'-4 A,2 C# E'}
}

# Shape longer arcs as well as the two-bar pulses. Numbers are gains in dB
# at four-bar intervals, with a pickup back to the first bar.
ARCS = {'shelf': [-.6,.2,.7,.9,-1.7,-.6,1.1,1.45,-.6],
        'belt': [-1.7,.1,.8,1,.8,-1.8,-.7,1,1.4,-1.7],
        'tower': [-1.7,-.9,-.5,.5,1.1,-1.1,.2,1.4,.7,-1.7],
        'chase': [.2,.95,-1.6,-.45,.9,1.2,-.5,.2]}


def score(name):
    chords, tune = SCORE[name]
    chords = chords.replace('|','').split()
    tune = [cell.strip() for cell in tune.strip().replace('\n','|').split('|')]
    bpm, meter, bars = FORM[name]
    assert len(chords) == len(tune) == bars
    step = 30/bpm
    song = Stage(step*2*meter*bars,True)
    shelf, belt, tower, chase = [name==s for s in FORM]
    swing = .135 if shelf else .032 if belt else 0
    for b, (chord,cell) in enumerate(zip(chords,tune)):
        root, *h = HARM[chord]
        nxt = HARM[chords[(b+1)%bars]][0]
        bridge = (16<=b<24 if shelf else 20<=b<28 if belt or tower else 8<=b<16)
        last = b >= bars-8
        arc = ARCS[name]
        intensity = 10**(np.interp(b/4,range(len(arc)),arc)/20)
        lift = intensity*(1+.059*math.sin(b*1.57-1.3))
        def at(u):
            return (b*meter*2+u+swing*(1-abs(u%2-1)))*step
        def play(u, kind, n, dur, vol, pan=0, lag=0):
            duration = {'box':1.23, 'bar':.58}.get(kind, step*dur)
            snd = voice(kind,n,round(duration*1000))
            song.add(at(u)+lag+R(-.005,.005),snd,vol*lift*R(.924,1.053),pan)
        def hit(u, kind, vol, pan=0):
            song.add(at(u)+R(-.003,.003),drum(kind,int(rng.integers(-2,3))),vol*intensity*R(.9,1.04),pan)
        def chord_hit(u, kind, dur, vol, spread=0):
            for j,n in enumerate(h):
                play(u,kind,n,dur,vol*(1-.095*j),-.49+.295*j,j*spread)
        def bass(u,n,dur,vol=1):
            play(u,'bass',n,dur,.60*vol)
        if b in ANSWERS[name]:
            for u,n,d in pitches(ANSWERS[name][b],meter):
                if shelf or tower:
                    play(u,'flute',n,d+.23,.148 if tower else .121,-.37,.012)
                else:
                    play(u,'reed',n-12,d*.85+.2,.187,.34)
        # The same call moves between instruments as each verse turns.
        for u,n,d in pitches(cell, meter):
            dyn = (1 if u%2==0 else .86)*(.96+.04*d)
            if tower:
                play(u,'box',n+12,d,.38*dyn,.13)
                play(u+3,'box',n+12,d,.061*dyn,-.64)
                if 12<=b<20 or 24<=b<34:
                    play(u,'reed',n,d+.1,.21*dyn,-.13)
                if bridge:
                    play(u,'flute',n,d+.2,.264*dyn,.085)
            elif shelf:
                if b<16 or b>=24:
                    play(u,'box',n+12,d,(.285 if b<8 else .20)*dyn,.14)
                play(u,'flute' if bridge else 'reed',n,d*.85+.13,(.26 if b<8 else .353)*dyn,-.074)
                if bridge:
                    play(u,'pizz',n,d,.16*dyn,.19)
            else:
                kind = 'reed' if bridge or (belt and b<12) else 'horn'
                play(u,kind,n,d*(.87 if bridge else .73)+.115,.356*dyn,-.065)
                play(u,'bar',n+12,d,.30*dyn,.12)
                if last or bridge:
                    play(u,'box',n+12,d,.149*dyn,.24)
        fifth = root+7 if chord not in ('Df','Da','Dma','Gd','Ed') else h[2]-12
        approach = nxt+(1 if nxt<root else -1)
        if shelf:
            bass(0,root,2.55)
            bass(4,fifth if b%4!=3 else root+12,1.85,.81)
            if b%2 or bridge:
                bass(7,approach,1,.54)
            else:
                bass(3,root+12,.8,.46)
            for u in ([2,5,7] if b%4==2 else [2,6]):
                chord_hit(u,'pizz',.91,.133,.009)
            if 8<=b<12 or bridge or 26<=b<31:
                chord_hit(0,'bow',7.45,.054)
            if b%4 in (1,3) and b not in ANSWERS[name]:
                for j,k in enumerate(([1,2,3] if b%4==1 else [3,2,0])):
                    play(5+j,'bar',h[k]+12,1,.166,-.42)
            if not bridge or b%2==0:
                hit(0,'kick',.271)
                hit(4,'kick',.193)
            for u in ([] if b in (16,17,31) else [2,6]):
                hit(u,'swish',.107,.31)
                hit(u,'knock',.109,-.39)
            for u in ([] if bridge else range(1,8,2)):
                hit(u,'tick',.041,.37)
            if b in (7,15,23,31):
                for u in (5,6,7):
                    hit(u,'snap',.076+(u-5)*.021,-.2)
        if belt:
            # Offset the connecting rod by a sixteenth against the presses.
            space = b in (3,19,27,35)
            for u,n,d,g in [(0,root,1.4,1),(1.5,root+12,.77,.68),(3,fifth,1,.79),
                            (4,root,1.53,.91),(5.5,root+12,.73,.6),(7,approach,.9,.73)]:
                if not (space and u>=4):
                    bass(u,n,d,g)
            for j,u in enumerate([] if bridge else [0,1,2.5,3,4,5,6.5,7]):
                if space and j>3:
                    break
                play(u,'bar',h[[0,2,1,3,0,1,3,2][j]],1,.167 if j%2==0 else .119,(-1)**j*.39)
            for u in ([1,4.5,6] if not space else [0,2]):
                chord_hit(u,'pizz' if b<12 or bridge else 'horn',.76,.119 if b<12 or bridge else .073)
            if bridge:
                chord_hit(0,'bow',7.9,.067)
            for u in ([0,4] if bridge else [0,3,4,5.5] if b%2==0 else [0,1.5,4]):
                hit(u,'kick',.459 if u%2==0 else .31)
            for u in (2,6):
                hit(u,'snap',.253,.079)
                hit(u-.14,'swish',.127,-.36)
                if not bridge:
                    hit(u,'can',.139,-.28)
            if b%4==3:
                # Pressure release just before the next downbeat.
                t = line(step*1.91)
                steam = air(t,1240,5780)*window(t,.219,.078)
                song.add(at(6),steam,.061,.37)
            for u in range(8):
                if space and u>4:
                    hit(u,'can',.219,(u-6)*.36)
                    hit(u-.5,'snap',.151)
                else:
                    hit(u,'tick',.048+.039*(u%2),.38)
            if b%2==1:
                hit(7.5,'tick',.05,.44)
        if tower:
            bass(0,root,4,.91)
            if b%2==1:
                bass(4,fifth,1.75,.62)
            if b<4 or b>=8:
                chord_hit(0,'bow',6.44,.093 if bridge else .074,.023)
            for u,j in enumerate(([0,1,2,3,2,1] if b%2==0 else [0,2,3,1,2,0])):
                if (b<4 or b>=34) and u%2:
                    continue
                play(u,'pizz',h[j]+(12 if u==3 else 0),1.94,.23*(1-.073*u),-.36+.132*u)
                if 12<=b<28 and u%2:
                    play(u,'bar',h[j]+12,1,.119,.37)
            if b%4==0:
                # The tower's hour bell hangs across the following bar.
                t = line(step*10)
                bell = resonances(t,hz(root+12),[(.5,.37,.56),(1,.72,.78),(1.004,.26,.94),
                    (2,.38,.47),(2.399,.113,.28),(3.013,.19,.34),(4.172,.116,.118)])
                song.add(at(0),bell*window(t,.006,.23),.242,-.28)
            for u in [0,2,4]:
                hit(u,'knock' if u==0 else 'tick',.102 if u==0 else .056,(-1)**(b+u//2)*.51)
            if 12<=b<32:
                hit(0,'kick',.321)
                hit(3.85,'swish',.12,.34)
            if b in (3,11,19,27,35):
                for j in range(5):
                    play(3+j*.5,'box',h[j%4]+12+12*(j==4),1,.098+j*.015,-.59+j*.24)
        if chase:
            cut = b%8==7 or b==27
            for u in ([0,3,6] if b in (12,13,24,25) else range(0,8,2)):
                if cut and u>=4:
                    break
                bass(u,root if u%4==0 else fifth,1.34,.99 if u%4==0 else .83)
                hit(u,'kick',.354 if u%4==0 else .21)
                chord_hit(u+1,'pizz',.85,.174,.004)
                hit(u+1,'swish',.11,.37)
                if not bridge and b not in (24,25):
                    play(u+1.5,'bar',h[(u//2+1)%4],.5,.16,-.38)
                    hit(u+1.5,'tick',.058,-.28)
            for u in ([2,4,4.5,5,6,7] if cut else [2,6]):
                hit(u,'snap',.219 if u%2==0 else .14,.09)
            if bridge or 16<=b<24:
                chord_hit(0,'bow',7.3,.065)
            if b%4==3 and not cut and b not in ANSWERS[name]:
                for j in range(4):
                    play(6+j*.5,'reed',h[j]-12,.63,.24,-.28)
    song.room(.94 if tower else .48,.29 if tower else .178)
    return song.audio


def k_power(x):
    # BS.1770 at 44.1 kHz. Integrate both channels, including short effects
    # that won't fill a single 400 ms loudness block.
    size = 32768
    z = np.exp(-1j*TAU*np.fft.rfftfreq(size))
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    w = abs(h)**2*2
    w[-1] *= .5
    total = 0
    for i in range(0,len(x),size):
        f = np.fft.rfft(x[i:i+size],size,axis=0)
        total += np.sum(w[:,None]*abs(f)**2)
    return 10*np.log10(total/(len(x)*size))-.691


def master(x, target, loop):
    x -= x.mean(axis=0)
    if not loop:
        x *= window(np.arange(len(x))/SR,.0007,.016)[:,None]
    x *= 10**((target-k_power(x))/20)
    # Leave transients below the knee unchanged.
    a = np.abs(x)
    over = a > .515
    x[over] = np.sign(x[over])*(.515+.26*np.tanh((a[over]-.515)/.26))
    return x


def save(folder, name, x, target, loop=False):
    x = master(x,target,loop)
    with wave.open(str(folder/(name+'.wav')),'wb') as wav:
        wav.setparams((2,2,SR,0,'NONE','NONE'))
        for chunk in range(0,len(x),65536):
            y = x[chunk:chunk+65536]
            dither = rng.random(y.shape)-rng.random(y.shape)
            wav.writeframesraw(np.rint(32768*y+dither).astype('<i2').tobytes())


def music(folder):
    meta = {}
    for name,(bpm,meter,bars) in FORM.items():
        seconds = bars*meter*60/bpm
        meta[name] = dict(bpm=bpm, beats_per_bar=meter,bars=bars,seconds=seconds)
        print('Scoring',name,flush=True)
        save(folder,name,score(name),-18,True)
        voice.cache_clear()
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')


# A small Foley bench. Decays are in seconds and pitch curves in Hz.
TIN = [(1,.83,.044),(1.49,.39,.058),(2.36,.26,.033),(3.64,.22,.023),(5.7,.071,.016)]
OAK = [(1,1,.037),(1.59,.56,.022),(2.78,.31,.016),(4.21,.117,.011)]
CUP = [(1,.65,.137),(1.006,.25,.161),(2.04,.204,.092),(2.73,.18,.081),(4.16,.146,.048)]
BELL = [(1,.84,.245),(1.004,.27,.207),(2,.273,.142),(2.81,.14,.105),(4.03,.094,.058)]


class Cue(Stage):
    def __init__(self, duration):
        super().__init__(duration)
        self.duration = duration

    def tap(self, at, freq, level, material=TIN, decay=1, pan=0):
        t = line(min(.98,material[0][2]*6*decay))
        sound = resonances(t,freq,material,decay,.023)
        sound += .108*air(t,730,6400)*exp(-t/.003)
        self.add(at,sound*window(t,.00072,.011),level,pan)

    def tine(self, at, midi, gain, sustain=1, pan=0):
        self.add(at,box(line(sustain*1.55),hz(midi),sustain),gain,pan)

    def puff(self, at, duration, lo, hi, gain, pan=0, rise=.012, fall=0, flutter=0):
        t = line(duration)
        y = air(t,lo,hi)
        y *= window(t,min(rise,duration*.61),duration*.39 if fall else duration*.65)
        if fall:
            y *= exp(-t/fall)
        if flutter:
            y *= .66+.34*sin(TAU*flutter*t)
        self.add(at,y,gain,pan)

    def bend(self, at, dur, points, gain, harmonics=(1,.26,.11), pan=0,
             rise=.004, decay=0, wobble=0, rate=22, rasp=0):
        t = line(dur)
        freq = np.interp(t, np.linspace(0,dur,len(points)),points)
        freq *= 1+wobble*sin(TAU*rate*t)*exp(-2.6*t/dur)
        p = phase(freq)
        p += rasp*sin(p*1.414)*(.74+.26*sin(t*TAU*39))
        y = sum(a*sin(p*i+.23*(i-1)) for i,a in enumerate(harmonics,1))
        y *= window(t,rise,.49*dur)
        if decay:
            y *= exp(-t/decay)
        self.add(at,y,gain,pan)

    def ratchet(self, at, dur, teeth, f, gain, pan=.21):
        for i,u in enumerate(np.linspace(0,1,teeth)):
            self.tap(at+dur*u**1.32, f*(1-.29*u)*R(.96,1.04),
                     gain*(1-.44*u)*R(.77,1.14),TIN,.245,pan*(-1)**i)


def effects(folder):
    def finish(name, cue, level, room=.125):
        cue.room(.194 if cue.duration<.5 else .333,room)
        save(folder,name,cue.audio,level)

    c = Cue(.18)
    # Push the button in and let its short wooden stop catch on the rebound.
    c.tap(0,998,.32,TIN,.265)
    c.tap(.021,512,.68,OAK,.84,.15)
    c.tap(.052,369,.162,OAK,.46,-.13)
    c.puff(0,.043,980,4350,.144,rise=.001,fall=.008)
    finish('select',c,-23.4)
    for i, k in enumerate((1,.955,1.048),1):
        c = Cue(.22)
        c.tap(0,478*k,.43,OAK,.83,-.127)
        c.tap(.011,1120*k,.15,TIN,.47,.17)
        c.tap(.029+.002*i,826/k,.104,CUP,.275,-.12)
        c.bend(.003,.207,np.array([295,338,492,631,694,683,622])*k,.57,
               (1,.27,.115,.032),rise=.008,decay=.174,wobble=.065,rate=17+i,rasp=.053)
        c.puff(.006,.14,720,3750,.063,rise=.032)
        finish('jump'+str(i),c,-22.8)
        c = Cue(.12)
        c.tap(0,361*k,.82,OAK,.81,-.14)
        c.tap(.004,1169*k,.334,TIN,.52,-.19)
        c.tap([.021,.027,.016][i-1],786/k,.57,TIN,.48,.2)
        c.puff(0,.086,342,2842,.174,rise=.001,fall=.028)
        finish('land'+str(i),c,-23.6)

    c = Cue(.6)
    for j,at in enumerate([0,.078,.169,.275,.4]):
        p = .32*(-1)**j
        c.tap(at,681-j*41,.28,TIN,.51,p)
        c.puff(at,.126+j*.012,702,4188,.25-.023*j,p,rise=.027)
        c.bend(at,.12,[330,497,380],.196,(1,.33,.14),p,rise=.024,decay=.093)
    c.puff(0,.6,260,1360,.089,rise=.096,flutter=10)
    finish('wings',c,-21.3)

    c = Cue(.5)
    c.bend(0,.31,[248,105,82,74,71],1,(1,.54,.24,.12),decay=.112,rasp=.091)
    c.tap(0,228,.8,OAK,1.6)
    c.tap(.008,641,.69,CUP,.63)
    # The shelf itself flexes after the feet have hit.
    c.bend(.029,.304,[406,361,311,309],.418,(1,.44,.18),rise=.022,decay=.134)
    c.tap(.086,536,.298,OAK,1.45,-.17)
    c.puff(.001,.24,175,2880,.41,rise=.002,fall=.052)
    for j,dt in enumerate([.032,.065,.124,.198,.262,.343]):
        c.tap(dt,R(680,1470),.408*.77**j,TIN,.74,.5*(-1)**j)
    finish('pound',c,-17.6,.23)

    for i,k in enumerate((1,1.081),1):
        c = Cue(.32)
        c.tap(0,367*k,.72,OAK,.84)
        c.bend(.005,.117,[270,153,118,97],.56,(1,.41,.32),decay=.065)
        # A pinched mechanical mouse squeak and two loose teeth.
        c.bend(.041,.159,np.array([866,1362,1216,878,568])*k,.51,
               (1,.24,.14),.11,rise=.013,wobble=.103,rasp=.135)
        c.tap(.164,1100/k,.41,TIN,.61,-.195)
        c.tap(.216,792*k,.303,TIN,.51,.18)
        finish('stomp'+str(i),c,-19.8)
    c = Cue(.3)
    c.tap(0,762,.48,TIN)
    c.bend(0,.18,[502,818,1283,935,607],.361,pan=-.18,wobble=.139,rate=28)
    c.puff(0,.237,841,5188,.122,rise=.042)
    c.tap(.163,413,.52,CUP,.47,.29)
    c.tap(.219,854,.32,TIN,.41,.27)
    finish('flip',c,-20.2)
    c = Cue(.25)
    c.ratchet(0,.187,8,2170,.487)
    c.bend(0,.227,[322,513,785],.203,(1,.42,.23),rasp=.22)
    c.tap(.198,645,.68,TIN,.47)
    finish('spin',c,-20.8)
    for i,shift in enumerate([0,.055],1):
        c = Cue(.35)
        # Both versions share a pitch centre so the engine can transpose runs.
        c.tap(0,516+42*i,.21,OAK,.47)
        # An open fifth works in both D major and D minor.
        c.tine(0,74+shift,.67,.29 if i==1 else .333,-.083)
        c.tine(.026 if i==1 else .048,81+shift,.292 if i==1 else .36,.218,.142)
        c.tap(.015*i,hz(86),.141,CUP,.201,.08)
        finish('gear'+str(i),c,-23.65,.1)

    c = Cue(1)
    c.ratchet(0,.141,6,1360,.238)
    for j,n in enumerate([74,78,81,86,90,93]):
        c.tine(.031+j*.077,n,.69+.044*j,.79,-.35+j*.14)
    for j,n in enumerate((62,69,78,86)):
        c.tap(.428+j*.019,hz(n),.54,BELL,1,(-1)**j*.26)
    c.puff(.151,.71,3900,9810,.037,rise=.242)
    finish('key',c,-15.45,.281)
    c = Cue(.7)
    for at,k in [(0,1),(.155,1.16)]:
        c.bend(at,.238,[170*k,230*k,142*k],.61,(1,.46,.21),decay=.118)
    for j,n in enumerate([69,74,78]):
        c.bend(.04+j*.134,.382,[hz(n-2),hz(n),hz(n),hz(n+.08)],.462,
               (1,.167,.084),rise=.026)
        c.tine(.087+j*.134,n+12,.209,.39,.2*(-1)**j)
    finish('heart',c,-17.25,.181)
    c = Cue(.45)
    c.tap(0,831,.72,TIN)
    c.puff(0,.181,512,6060,.327,rise=.001,fall=.049)
    for at,f,d in [(0,779,.167),(.118,533,.296)]:
        c.bend(at,d,[f,f*.69,f*.55,f*.46],.606,(1,.62,.33,.17,.12),
               wobble=.113,rate=33,rasp=.409)
    c.ratchet(.243,.126,4,1278,.21)
    finish('hurt',c,-16.7)

    for i in [1,2]:
        c = Cue(.45)
        # A splitting seam, then three planks arriving at different times.
        c.tap(0,317+29*i,.551,OAK,.86)
        c.puff(0,.104,851,4387,.42,rise=.001,fall=.026)
        for j,dt in enumerate([.042,.105,.208]):
            dt += R(-.012,.012)
            p = (.46,-.42,.24)[j]
            f = R(197,288)
            c.tap(dt,f,.762-.114*j,OAK,1.27,p)
            c.tap(dt+.009,f*2.13,.361-.073*j,OAK,.87,p)
            c.puff(dt,.123,303,2132,.204,rise=.002,fall=.044,pan=p)
            c.tap(dt+.079,f*1.115,.25,OAK,.71,p)
        for j in range(26):
            dt = R(.002,.371)
            p = R(-.59,.59)
            c.tap(dt,R(619,1647),R(.215,.478)*exp(-dt/.276),OAK,R(.32,.61),p)
            c.puff(dt,R(.016,.055),1270,7543,.258*exp(-dt/.27),p,.0009,.009)
        finish('crate'+str(i),c,-18.76,.164)
    c = Cue(.65)
    c.tap(0,252,.62,OAK,1.4)
    c.ratchet(.003,.094,4,1026,.296)
    c.bend(.005,.6,[171,291,409,576,709,771,797,783],.656,(1,.43,.26,.121),
           wobble=.43,rate=13,rasp=.153,decay=.46)
    c.bend(.074,.486,[429,625,993,1317],.143,wobble=.16,rate=13)
    c.tap(.356,1184,.161,CUP,.65)
    finish('boing',c,-18.7,.163)
    c = Cue(.25)
    c.puff(0,.228,848,5211,.206,rise=.006,flutter=17)
    c.bend(0,.207,[442,383,223,162],.226,(1,.55,.113),decay=.135,rasp=.232)
    for j in range(16):
        dt = .196*(j/16)**1.22
        c.puff(dt,R(.009,.039),1327,8521,R(.196,.44),R(-.4,.38),.001,.006)
    finish('paper',c,-21.4)
    c = Cue(.5)
    c.bend(0,.49,[131,125,113,89,81],.54,(1,.72,.55,.355,.24),rise=.086,wobble=.052,rasp=.351)
    c.puff(0,.492,239,1260,.395,rise=.079,flutter=17)
    for j in range(9):
        dt = .046*j+.00081*j*j
        pan = -.648+.162*j
        c.tap(dt,277-10*j,.49*(1-.06*j),OAK,1.04,pan)
        c.tap(dt+.012,784-33*j,.313-.014*j,TIN,.612,pan)
        c.puff(dt,.056,480,2200,.127,pan,.006,.023)
    finish('roll',c,-19.35)

    for i,k in enumerate([1,.919],1):
        c = Cue(.6)
        # A motor winding up under a two-note rubber bulb horn.
        c.puff(0,.6,668,3200,.094,rise=.024,flutter=32)
        c.bend(0,.592,[97,134,174,177,134],.241,(1,.49,.33,.28,.23,.19,.14),
               decay=.665,rasp=.22)
        for at,d,f in [(0,.15,465*k),(.223+.018*i,.308,359*k)]:
            c.bend(at,d,[f*.84,f,f*1.025,f*.917],.514,(.76,.48,.529,.318,.134,.084),
                   rise=.009,wobble=.032,rate=28,rasp=.14)
            c.puff(at,.12,1612,4820,.119,rise=.007,fall=.038)
        c.ratchet(.363,.167,5,1197,.191)
        finish('sweeper'+str(i),c,-18.6,.151)
    c = Cue(1.1)
    for j in range(6):
        c.tap(.066*j,hz(86 if j%2 else 81),.286,BELL,.45,(-1)**j*.23)
    c.tap(.018,460,.372,TIN)
    for dt,n in [(.413,69),(.512,74),(.574,78),(.62,81)]:
        c.tine(dt,n,.583,.681)
    finish('clock',c,-16.49,.241)
    c = Cue(3.2)
    c.ratchet(0,.191,6,1280,.297)
    for dt,n in [(0,74),(.16,78),(.32,81),(.78,76),(1.06,79),(1.23,78),
                 (1.58,74),(1.743,81),(1.895,83),(2.097,86)]:
        c.tine(.017+dt,n,.85,.94,R(-.18,.18))
    for dt,ns in [(0,[50,57,66]),(.76,[45,55,61,64]),(1.22,[47,54,62,66]),
                  (1.72,[45,55,61]),(2.026,[50,57,62,66,71,78])]:
        for j,n in enumerate(ns):
            c.tine(dt+j*.029,n,.397,.97,.28*(-1)**j)
    c.tap(2.183,hz(93),.243,BELL,1.45,.21)
    finish('win',c,-15.27,.315)
    c = Cue(1.9)
    for j,(at,n) in enumerate([(0,74),(.163,77),(.347,81),(.609,75),(.939,69),(1.364,62)]):
        f = hz(n)
        c.bend(at,.268+j*.047,[f,f*.98,f*(.951-j*.047)],.51,(1,.34,.279,.137),
               wobble=.053+j*.018,rate=17-j,decay=.221)
        c.tap(at,f*.5,.283,CUP,.723,.164*(-1)**j)
    c.ratchet(.011,1.38,13,1454,.235)
    c.tap(1.705,347,.364,OAK)
    c.tap(1.797,758,.186,TIN,.623)
    finish('fail',c,-16.25,.167)


if __name__ == '__main__':
    path = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    path.mkdir(parents=True,exist_ok=True)
    music(path)
    effects(path)
