"""Kitsunebi • Lanterns beyond the cedar trees
Run with Python and numpy. All resonators, noise, rooms and notes are made here.
"""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
BPM, METER, BARS = 120, 4, 40
BEAT = 60 / BPM
SPAN = BARS * METER * BEAT
TAU = np.pi * 2
SEED = 713907
rng = np.random.default_rng(SEED)


def time(s):
    return np.arange(round(SR * s)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def ramp(t, d):
    a = np.clip(t / d, 0, 1)
    return a*a*(3 - 2*a)


def env(t, a=.002, r=.014):
    return ramp(t, a) * ramp(t[-1]-t, r)


def phase(f):
    return (TAU/SR) * np.cumsum(f)


def noise(t, *bands):
    """A band is a center, standard deviation and relative amplitude."""
    f = np.fft.rfftfreq(len(t), 1/SR)
    w = sum(g * np.exp(-.5*((f-c)/b)**2) for c, b, g in bands)
    w *= (1 - np.exp(-(f/85)**2)) * np.clip((16000-f)/4000, 0, 1)
    z = np.fft.irfft(w * (rng.normal(size=len(f)) + 1j*rng.normal(size=len(f))), n=len(t))
    return z / (z.std() + 1e-12)


def drift(t, step):
    knots = np.arange(0, t[-1]+2*step, step)
    return np.interp(t, knots, rng.normal(size=len(knots)))


def modes(t, f, spectrum, detune=0):
    p = TAU*f*t if np.isscalar(f) else phase(f)
    y = np.zeros(len(t))
    for k, a, d in spectrum:
        phi = rng.uniform(-1.4, 1.4)
        y += a*np.exp(-t/d)*np.sin(k*p*(1+detune*rng.normal())+phi)
    return y


class Stage:
    def __init__(self, length, loop=False):
        self.loop = loop
        self.n = round(length*SR)
        self.dry = np.zeros((self.n, 2))
        self.send = np.zeros(self.n)

    def add(self, sec, y, gain=1, pan=0, wet=.2):
        i = round(sec*SR)
        if self.loop:
            i %= self.n
        elif i < 0:
            y, i = y[-i:], 0
        if i >= self.n:
            return
        k = min(len(y), self.n-i)
        mono = gain*y[:k]
        self.dry[i:i+k, 0] += mono*np.sqrt(1-pan)
        self.dry[i:i+k, 1] += mono*np.sqrt(1+pan)
        self.send[i:i+k] += mono*wet
        if self.loop and k < len(y):
            self.add(0, y[k:], gain, pan, wet)

    def space(self, rt, predelay=.018, echo=False):
        # Scattered reflections followed by a dense, progressively darker tail.
        # The score and its impulse response live on the very same circle.
        t = time(rt)
        size = self.n if self.loop else self.n+len(t)
        src = np.fft.rfft(self.send, size)
        for side in (0, 1):
            ir = noise(t, (850, 1700, 1), (3800, 1600, .3))
            ir *= ramp(t-predelay, .042)*np.exp(-6.91*t/rt)
            ir *= .46/np.linalg.norm(ir)
            for dt, a in [(0, .43), (.021, -.32), (.043, .21), (.081, .23)]:
                ir[round(SR*(predelay+dt+rng.uniform(0,.009)))] += a
            if echo:
                ir[round(SR*BEAT*(.75+.5*side))] += .52
                ir[round(SR*BEAT*(1.5+.5*side))] += .24
            f = np.fft.rfftfreq(size, 1/SR)
            filt = (1-np.exp(-(f/210)**2))/(1+(f/5400)**4)
            wet = np.fft.irfft(src*np.fft.rfft(ir, size)*filt, size)
            self.dry[:, side] += wet[:self.n]
        return self.dry


def string(n, dur, kind='silk', bend=0):
    # Stiff string with two slightly separated planes of vibration. The pick
    # position leaves holes in the spectrum and changes on every stroke.
    t = time(dur)
    bass, skin = kind == 'bass', kind == 'skin'
    f = hz(n + rng.normal()*.026)
    bright = .11 if bass else .18 if skin else .235
    pos = bright + rng.uniform(-.032,.032)
    sharp = (.17 if skin else .08)*np.exp(-t/.035)
    change = bend*ramp(t-dur*.22, dur*.21)*(1-ramp(t-dur*.61, dur*.22))
    p = phase(f*2**((sharp+change)/12))
    y = np.zeros(len(t))
    for k in range(1, min(19, int(12000/f)+1)):
        q = p * (k*np.sqrt(1+(.000035 if bass else .00021)*k*k))
        a = np.sin(k*pos*np.pi)/np.sin(pos*np.pi)/k**(1.53 if bass else 1.24)
        life = (.52 if bass else .27 if skin else .79)/(1+.19*(k-1))
        y += a*np.exp(-t/life)*(.76*np.sin(q)+.24*np.sin(q*1.0027+.4))
    if skin:
        # The edge of the bridge rattles only on large excursions.
        y += .38*np.tanh(5*np.maximum(y-.46, 0))*np.sin(5.02*p)
    pick = noise(t, (1500,720,1), (4100, 1600, .48))
    y += (.038 if bass else .25 if skin else .115)*pick*np.exp(-t/.014)
    y += .14*modes(t, 162, [(1,1,.045),(2.56,.6,.026),(3.4,.3,.015)])
    return y*env(t, .003 if bass else .0011, min(.1,dur*.29))


def pipe(n, dur, scoop=0, legato=False, fall=0):
    # Pressure, pitch, jet noise and the upper registers breathe together.
    t = time(dur)
    v = rng.uniform(4.7,5.8)
    wiggle = np.sin(TAU*v*t+rng.uniform(0,6)) * ramp(t-.09, .23)
    cents = (12*wiggle + 4*drift(t,.035) - (9+100*scoop)*np.exp(-t/.044)
             - (12+100*fall)*ramp(t-dur*.76,dur*.24))
    f = hz(n+cents/100)
    phi = phase(f)
    pr = (1+.029*drift(t,.023)+.06*wiggle)*env(t,.012 if legato else .038,min(.115,.28*dur))
    # Slightly overblow notes in the upper register, then let the bore
    # settle back towards its fundamental as the player runs out of air.
    edge = (.42+.61*np.exp(-t/.13)+.024*(n-69))*(1-.32*ramp(t,dur))
    body = np.sin(phi)+pr*(edge*.5*np.sin(2*phi+.5)+.14*np.sin(3*phi+.9))
    body += pr**2*(.059*np.sin(4*phi)+.032*np.sin(5*phi))
    air = noise(t, (hz(n)*1.9, 495, 1), (3500, 1450, .44), (6500,1800,.14))
    return pr*(body + air*(.064+.128*np.exp(-t/.058))*(.74+.26*np.cos(phi)))


def reeds(chord, dur):
    t = time(dur)
    y = np.zeros(len(t))
    for j, n in enumerate(chord):
        q = phase(hz(n + rng.normal()*.043 + .033*drift(t,.11)))
        a = env(t, .23+.037*j,.36)*(.9+.08*drift(t,.1))
        y += a*(np.sin(q)+.24*np.sin(2*q)+.156*np.sin(3*q)+.049*np.sin(5*q))
    return y/np.sqrt(len(chord))


def drum(f, dur, snap=1):
    t = time(dur)
    pitch = f*(1+.48*np.exp(-t/.017)+.102*np.exp(-t/.135))
    y = modes(t,pitch,[(1,1,.295),(1.58,.58,.152),(2.12,.38,.21),(2.67,.33,.104),
                       (3.81,.25,.061),(4.64,.17,.091),(6.7,.12,.035)], .004)
    y += snap*(.41*noise(t,(460,230,1),(1920,860,.34),(4600,1540,.13))*np.exp(-t/.029)
               + .38*np.sin(TAU*773*t)*np.exp(-t/.014))
    return np.tanh(.92*y)*env(t, .0014,.042)


def wood(f, dur=.18):
    t = time(dur)
    return env(t,.00085,.021)*(modes(t,f,[(1,1,.047),(1.51,.48,.027),(2.93,.38,.022),
                       (4.72,.25,.008)],.008)+.25*noise(t,(2800,1300,1))*np.exp(-t/.008))


def chime(n, dur, soft=0):
    t = time(dur)
    f = hz(n)
    metallic = [(1,.84,.33),(1.005,.31,.26),(2.018,.28,.18),
                (2.73,.102,.122),(4.16,.063,.086),(5.7,.041,.055)]
    return env(t,.002+.006*soft,.06)*modes(t,f,[(k,a/(1+soft*(k-1)),d*dur/.8)
                                                 for k,a,d in metallic])

# Root, fifth or passing bass, sustained voices, plucked voicing (low to high).
CHORD = {
    'd': (38,45,[53,60,64,69],[50,57,62,64,65,69,72,74,76]),
    'c': (36,43,[55,60,64,69],[48,55,60,62,64,67,69,72,74]),
    'b': (34,41,[53,57,62,65],[46,53,58,60,62,65,69,72,74]),
    'a': (33,40,[55,61,64,69],[45,52,57,61,64,67,69,73,76]),
    's': (33,40,[55,62,64,69],[45,52,57,62,64,67,69,74,76]),
    'f': (41,48,[53,60,64,69],[53,57,60,64,65,69,72,76,77]),
    'g': (43,38,[53,58,62,69],[50,55,58,62,65,67,69,70,74]),
    'm': (33,40,[55,60,64,69],[45,52,57,60,64,67,69,72,76]),
    'e': (40,43,[55,60,64,67],[52,55,60,62,64,67,72,74,76]),
    'i': (41,45,[53,57,62,69],[50,53,57,62,65,69,72,74,77]),
    'j': (45,41,[53,60,64,69],[53,57,60,64,65,69,72,76,77]),
    'h': (40,46,[55,58,62,67],[52,55,58,62,64,67,70,74,76]),
}
HARMONY = 'dcbsdfgd' 'bcdfgihs' 'fedmbjgs' 'bcgs' 'dcbsdfgs' 'bcds'
# A4 C5 D5 E5 A5. Capitals begin at middle C's upper octave.
SPARKS = (69,72,74,76,81)
PITCH = dict(zip('cdefgaqCXDEFGAQH',[60,62,64,65,67,69,70,72,73,74,76,77,79,81,82,84]))
# Lengths in sixteenths. A dash gives the player time to inhale.
TUNE = [
    'a2 C2 D5 E1 D2 a2 -2', 'g2 a1 C5 -2 a2 g2 e2',
    'f2 a2 C2 D4 C2 a4', '-2 g2 a4 E3 D1 X2 -2',
    'a2 C2 D5 E1 D2 a2 C2', 'F4 E2 C2 a4 -2 g2',
    'q3 a1 g2 d2 f2 g2 a2 C2', 'D7 -3 a2 g2 e2',
    # Second voice takes the tune on silk. Phrases end differently.
    'a2 C2 D5 E1 D2 a4', 'g2 a1 C5 E2 D2 C2 g2',
    'a2 C2 D2 F4 E2 D2 a2', 'C6 a2 -2 C2 D2 E2',
    'F3 E1 D2 q2 g4 -2 a2', 'D4 a2 f2 d2 f2 a2 C2',
    'q2 g2 e2 g2 D4 q2 g2', 'a6 -2 E3 D1 X2 E2',
    # High on the roofs, longer arcs over a descending bass.
    'F6 E2 C3 a1 C2 F2', 'G4 E2 D2 C4 -2 C2',
    'A6 G2 F3 E1 D2 F2', 'E6 C2 a4 -4',
    'D4 F2 A2 H4 A2 F2', 'G3 F1 E2 C2 a4 C2 E2',
    'D4 q2 g2 q3 C1 D2 F2', 'E7 -1 D2 X2 a2 -2',
    # Across the water, reduced to wood, strings and a breath.
    '-4 a2 C2 D4 -4', '-2 g2 a2 C4 E2 -4',
    'D3 q1 g4 -4 d2 f2', 'a6 -4 X2 D2 E2',
    # Return, then the last four bars lead straight back to the downbeat.
    'a2 C2 D5 E1 D2 a2 -2', 'g2 a1 C5 -2 a2 C2 E2',
    'F3 E1 D2 C2 D4 a2 C2', 'E4 D2 a2 X4 -2 E2',
    'a2 C2 D5 E1 D2 F2 A2', 'G3 F1 E2 C2 a4 -2 C2',
    'D2 q2 g2 d2 f2 a2 q2 D2', 'E6 D2 X4 -2 a2',
    'a2 C2 D2 E2 A5 F1 E2', 'G4 E2 D2 C6 a2',
    'D7 -1 a2 f2 e2 d2', '-4 e2 g2 a4 -4'
]


def score():
    assert len(HARMONY) == len(TUNE) == BARS
    stage = Stage(SPAN, True)
    for bar, (symbol, line) in enumerate(zip(HARMONY, TUNE)):
        start = bar*4
        hush = 24 <= bar < 28
        silk = 8 <= bar < 16 or 24 <= bar < 26
        lift = 16 <= bar < 24
        last = 28 <= bar < 38
        fill = bar % 4 == 3
        root, fifth, held, tones = CHORD[symbol]
        intensity = .73 if hush else 1.08 if last else .94 if silk else 1

        def at(b, offset=.0):
            lilt = {0:0,1:.024,2:.046,3:.044}[round(4*b)%4]
            return BEAT*(start+b+lilt)+rng.normal(0,.005)+offset

        def play(b, y, gain, pan=0, wet=.21, offset=0):
            stage.add(at(b,offset), y, gain*intensity,pan,wet)

        def pluck(b, k, g, d, skin=False, pan=-.37, bend=0):
            notes = CHORD['a'][3] if symbol=='s' and b>=2 else tones
            play(b,string(notes[k],d,'skin' if skin else 'silk',bend),g,pan,.29)

        # Each bar's bass pickup points to the next root.
        nxt = CHORD[HARMONY[(bar+1)%BARS]][0]
        bass = [(0,root,.82,.28)]
        if not hush and bar != 39:
            if lift:
                bass.extend([(1.5,root+12,.245,.15),(2,fifth,.46,.21),(3,root,.37,.19)])
            else:
                bass += [(1.5,fifth,.29,.175),(2,root+12,.395,.168)]
                if bar%2:
                    bass.append((3, fifth,.19,.146))
                else:
                    bass.append((3.0,root,.39,.2))
            if bar%2 or last:
                bass += [(3.5,nxt+2 if nxt in (36,38,43) else nxt+7,.23,.127)]
        elif bar%2:
            bass.append((2,root+12,.48,.164))
        for b,n,d,g in bass:
            play(b,string(n,d,'bass'),g*.94,0,.063)
        if bar not in (6,14,24,25,39):
            pad = .094 if lift or last else .071
            if symbol=='s':
                play(0,reeds(held,1.16),pad,.23,.52)
                play(1.89,reeds(CHORD['a'][2],1.29),pad,-.19,.51)
            else:
                play(-.12,reeds(held,2.36),pad,.21*(-1)**bar,.58)

        # Low bachi strokes interlock with the answering treble strings.
        if not hush and bar!=39:
            rhythm = [(0,0,.166,.42),(1,2,.117,.22),(1.5,1,.118,.35),
                      (2.5,3,.113,.22),(3,1,.129,.29)]
            if lift or bar%4==2:
                rhythm = [(0,1,.14,.43),(.75,2,.095,.19),(1.5,3,.134,.33),
                          (2,1,.14,.4),(3.5,2,.115,.21)]
            if fill:
                rhythm = rhythm[:3]+[(2,1,.146,.29),(2.75,2,.087,.15),(3.5,3,.1,.2)]
            for b,k,g,d in rhythm:
                pluck(b,k,g,d,True)
                if b==1 or b==2.5:
                    pluck(b+.032,k+2,g*.64,d*.81,True)
            if not silk:
                patterns = [[(.5,4),(1.5,5),(2.75,3),(3.5,6)],
                            [(.5,3),(1.75,4),(2.5,6),(3.5,4)],
                            [(.5,5),(1,4),(2.5,5),(3.25,4),(3.5,3)],
                            [(0,2),(.5,4),(1,6),(2,3),(3,5)]]
                for b,k in patterns[bar%4]:
                    pluck(b,k,.106 if lift else .119,.66,False,.43,.18 if k==6 else 0)
        else:
            for j,k in enumerate((0,1,3,4,6)):
                pluck(j*.128,k,.181-.011*j,1.25,False,.39-j*.11)
            if bar in (27,39):
                for j,k in enumerate((1,2,3,4,6)):
                    pluck(2+j*.25,k,.105+j*.015,.53,True)

        pos = 0
        previous = None
        for token in line.split():
            count = int(token[1:])
            b = pos/4
            pos += count
            if token[0]=='-':
                previous = None
                continue
            n = PITCH[token[0]]
            leap = 0 if previous is None else n-previous
            d = count*BEAT/4
            # Breathe through a phrase instead of accenting every bar line.
            arch = (.99,1.025,1.065,.94)[bar%4]
            level = (1 if b%1==0 else .92)*(.85 if count==1 else 1)*arch
            if fill and b>=2:
                level *= .92
            if silk:
                play(b,string(n,d+.42,'silk',.32 if count>=4 else 0),.258*level,.09,.35)
                play(b,string(n-12,d+.18,'skin'),.135*level,-.09,.28,.009)
            else:
                scoop = .56 if leap>3 else -.19 if leap<0 else .14
                legato = previous is not None and abs(leap)<=3
                length = d*(.9 if count>=4 else .97)+.038
                # A little finger cut at the top of selected held notes.
                if count>=5 and n in (74,77,81) and bar%3!=1:
                    play(b,pipe(n+2,.071,legato=True),.114,-.08,.3,-.04)
                level *= np.clip(1-(n-72)*.019,.79,1.12)
                play(b,pipe(n,length,scoop,legato,.38 if count>=5 else 0),
                     .209*level,-.066,.39)
                if last and (count>=4 or b==0):
                    play(b,string(n-12,d+.32),.169,.32,.34,.022)
            previous = n
        assert pos==16, (bar,pos)

        # Countermelody is given to whichever player is resting.
        replies = {0:[(3,76),(3.5,74)],3:[(3,69),(3.5,64)],
                   7:[(1.5,69),(2,72),(2.5,74)],19:[(3,72),(3.5,76)],
                   23:[(3,69),(3.5,73)],28:[(3,81),(3.5,76)],
                   31:[(3,69),(3.5,76)],38:[(1.5,81),(2,76),(2.5,74)]}
        for b,n in replies.get(bar,[]):
            play(b,string(n,.69),.195,.46,.48)
        answers = {8:[(2.5,65,1.3)],9:[(.5,64,1.2),(2,67,1.6)],
                   11:[(0,69,1.6),(2,67,1),(3,65,.9)],12:[(2,62,1.7)],
                   13:[(0,65,1.6),(2,69,1.5)],14:[(0,67,1.7),(2,70,1.6)],
                   15:[(0,69,1.85)],25:[(2.5,67,1.7)]}
        for b,n,d in answers.get(bar,[]):
            play(b,pipe(n,d*BEAT,.38),.141,-.21,.55)

        # Procession. The two sizes of drum have different hands and rooms.
        if not hush and bar!=39:
            hits = [(0,.383),(1.5,.247),(2,.297)]
            if bar%2:
                hits = [(0,.348),(.75,.168),(2,.344),(3.5,.215)]
            if lift:
                hits = [(0,.366),(1.5,.232),(2.5,.273),(3,.191)]
            if fill:
                hits = [(b,g) for b,g in hits if b!=3]+[(2.75,.156),(3,.248)]
            for b,g in hits:
                play(b,drum(rng.uniform(94,99) if g>.27 else rng.uniform(119,126),.8),
                     g,-.118,.264)
            for b in ([1,3] if not fill else [1,2.5,3.25,3.5,3.75]):
                play(b,drum(rng.uniform(218,234),.31,1.32),.188 if b%1==0 else .131,.26,.32)
                if b%1==0:
                    play(b,wood(rng.uniform(820,863)),.102,.32,.335,.009)
            for j in range(8):
                t = time(.124)
                sh = noise(t,(5800,1950,1),(2600,1000,.35))
                sh *= env(t,.022,.055)*np.exp(-t/.055)
                play(j/2,sh,rng.uniform(.045,.057) if j%2 else .022,-.43+.11*(j%2),.17)
            if last or bar%2==0:
                for b in ([.5,1.5,3] if last else [1.5,3]):
                    t = time(.44)
                    y = modes(t,1240,[(1,.7,.116),(1.47,.72,.093),(2.62,.39,.048),
                                      (3.26,.3,.045),(4.1,.17,.035)],.002)
                    play(b,y*env(t),.061,.52,.47)
        else:
            play(0,drum(98,.98,.6),.329,0,.46)
            for b in ([1.5,3.5] if bar!=27 else [1.5,2,2.75,3,3.5,3.75]):
                play(b,wood(540+74*b),.125,-.28,.41)
            if bar==39:
                for b,g in [(2.5,.16),(3,.206),(3.5,.263),(3.75,.127)]:
                    play(b,drum(151,.51),g,-.13,.32)

        # Cicada pulses behind the trees and the occasional glass wind bell.
        if bar%4==1 or hush or bar==39:
            t = time(1.38)
            s = (1+.82*np.sin(TAU*31*t))*(.59+.41*np.sin(TAU*3.16*t))
            y = noise(t,(4230,135,1),(6270,285,.36))*env(t,.27,.46)*s
            play(.27,y,.011 if hush else .006,.58*(-1)**bar,.33)
        if bar in (2,7,11,16,21,24,26,30,36,39):
            play(1.5,chime(93 if bar%2 else 86,1.37,.69),.048,.47*(-1)**bar,.63)
    # Gently open up the pick, breath and distant percussion above the
    # flute fundamentals. A periodic filter preserves the loop boundary.
    y = stage.space(1.64,echo=True)
    f = np.fft.rfftfreq(len(y),1/SR)
    eq = 1+.23*(1-np.exp(-(f/2100)**2))-.08*np.exp(-((f-510)/240)**2)
    for ch in y.T:
        ch[:] = np.fft.irfft(np.fft.rfft(ch)*eq,len(ch))
    return y

def brush(d, high=1, attack=.003, decay=.035):
    t = time(d)
    y = noise(t,(520*high,290*high,.67),(1320*high,610*high,1),(3300*high,980*high,.29))
    return y*env(t,attack,d*.23)*np.exp(-t/decay)


def sweep(d, nodes, attack, decay, breath=.14, bright=.27):
    # A puff passing through a moving resonance. Nonlinear pitch contours
    # keep the launch, disappearance and shiver distinct even in mono.
    t = time(d)
    x, f = zip(*nodes)
    p = phase(np.interp(t,x,f)*(1+.006*drift(t,.009)))
    tone = np.sin(p)+bright*np.sin(2*p+.6)+.12*np.sin(3*p+.2)
    air = noise(t,(950,500,1),(2600,930,.55))
    return env(t,attack,.32*d)*np.exp(-t/decay)*(tone+breath*air*(1+.63*np.sin(p)))


def fire(d):
    t = time(d)
    y = noise(t,(287,151,1),(830,441,.58),(2820,1220,.22))
    y *= .59+.3*np.sin(TAU*17*t)+.23*drift(t,.014)
    for _ in range(round(32*d)):
        k = int(rng.uniform(0,len(t)*.88))
        c = time(.018)
        y[k:k+len(c)] += rng.uniform(.35,.92)*env(c,.0006,.008)*np.exp(-c/.004)*np.sin(
            TAU*rng.uniform(1100,3960)*c)
    return y*env(t,.008,d*.39)


def steps():
    a = Stage(.22)
    a.add(0,wood(665,.143),.58)
    a.add(.012,chime(86,.205,.52),.47,.08)
    a.add(.033,wood(1024,.117),.18,-.12)
    yield 'select',a,-21.7
    for i in range(3):
        n = i+1
        f = (315,344,299)[i]
        a = Stage(.25)
        a.add(0,brush(.13,1.12),.4,-.1)
        a.add(.004,wood(f,.112),.32)
        a.add(.019,sweep(.222,[(0,f*.8),(.037,f*1.28),(.109,f*1.79),(.21,f*1.96)],
                         .021,.084,.23,.16),.49,.09,.126)
        a.add(.026,brush(.202,1.44,.055,.069),.29,.16)
        yield 'jump'+str(n),a,-23.3
        a = Stage(.14)
        a.add(0,brush(.111,(.73,.8,.68)[i],.0018,.038),.57,-.14,.12)
        # The second paw damps the plank very quickly.
        a.add(.001,drum(f*.53,.135,.43)*np.exp(-time(.135)/.057),.88,0,.08)
        toe = (.025,.031,.022)[i]
        a.add(toe,wood(f*1.57,.103),.29,.14,.09)
        # A tiny nail touching dry wood reads on a small speaker, even
        # underneath a low drum hit. Let the cloth soften its leading edge.
        t = time(.041)
        tap = np.sin(TAU*(2240+76*i)*t+.23*np.sin(TAU*185*t))
        a.add(toe-.006,tap*np.exp(-t/.008)*env(t,.0017,.015),.255,.13,.07)
        a.add(.032,brush(.103,.99,.004,.031),.34,.23,.12)
        yield 'land'+str(n),a,-24.4
    for i in range(2):
        a = Stage(.55)
        a.add(0,fire(.263),.185,-.2)
        a.add(.002,wood(472+38*i),.43)
        f = (331,382)[i]
        a.add(.003,sweep(.409,[(0,f),(.051,.89*f),(.133,2.18*f),(.317,3.01*f)],
                         .028,.137,.33),.55,.04,.32)
        for j,n in enumerate(((81,88,93),(79,86,93))[i]):
            a.add(.057+.061*j,chime(n,.393,.6),.4-.055*j,.27*(j-1),.33)
        yield 'leap'+str(i+1),a,-19.9
    for i,n in enumerate(SPARKS):
        a = Stage(.4)
        t = time(.377)
        f = hz(n+12)*(1-.095*np.exp(-t/.005))
        # Pearl-like onset followed by two beating glass modes and a wing.
        y = modes(t,f,[(1,1,.082+i*.004),(1.009,.21,.086),(2.012,.34,.039),
                       (3.22,.16,.023),(4.17,.056,.02)])
        a.add(0,y*env(t,.002,.067),.73,.044*(i-2),.28)
        a.add(.001,wood(490+i*46,.091),.25,0,.12)
        a.add(.007,string(n,.177,'silk',.51),.243,-.1,.18)
        a.add(.014,brush(.161,1.9,.023,.035),.18,.18)
        a.add(.048,chime(n+24,.249,.89),.133+.019*i,-.16,.27)
        if i==4:
            a.add(.104,chime(100,.28,.8),.182,.24,.33)
        yield 'fly'+str(i+1),a,-23.4+.32*i


def collisions():
    for i in range(2):
        a = Stage(.35)
        f = 650+59*i
        a.add(0,drum(152+18*i,.274,1.16),.76)
        a.add(.004,wood(503+i*57,.136),.45,-.12)
        a.add(.018,sweep(.271,[(0,f),(.04,f*1.12),(.125,276),(.25,118)],
                         .015,.119,.23,.46),.52,.09)
        a.add(.04,brush(.304,1.32,.051,.124),.38,.17)
        yield 'stomp'+str(i+1),a,-17.6
        a = Stage(.7)
        a.add(0,drum((111,125)[i],.69,1.36),1.01,-.082,.34)
        a.add(.005,wood(635+i*42),.63,.14)
        # A taut outer ring radiates the strike above the phone's low cut.
        t = time(.451)
        ring = modes(t,(429+i*50)*(1+.13*np.exp(-t/.037)),
                     [(1,1,.144),(1.66,.57,.084),(2.74,.35,.054),(4.9,.22,.018)])
        a.add(.003,ring*env(t,.002,.073),.375,-.04,.24)
        a.add(.055,drum(193+21*i,.548,.39),.48,.12,.29)
        a.add(.053,sweep(.55,[(0,218),(.079,262),(.26,640+73*i),(.46,874)],
                         .069,.215,.26,.35),.568,.08,.38)
        a.add(.08,brush(.442,1.62,.135,.15),.18,-.2)
        yield 'drum'+str(i+1),a,-15.9

    a = Stage(.45)
    # A split reed bends down, then catches twice as the wick sputters.
    a.add(0,wood(741,.185),.59)
    a.add(0,brush(.158,1.53,.001,.035),.46)
    for j,(s,d,f) in enumerate(((0,.201,820),(.112,.158,615),(.218,.188,397))):
        y = sweep(d,[(0,f),(.021,f*1.07),(.088,f*.57),(.18,f*.46)],.005,.082,.15,.48)
        t = time(d)
        a.add(s,y*(.8+.24*np.sin(TAU*44*t)),.69-.104*j,.1*(-1)**j,.102)
        a.add(s+.006,sweep(d,[(0,f*1.07),(.085,f*.606),(.18,f*.464)],.009,.047),
              .35,0,.063)
    a.add(.018,fire(.412),.257)
    yield 'hurt',a,-14.6


def milestones():
    a = Stage(1.2)
    a.add(0,wood(384),.49)
    a.add(.002,fire(.497),.213)
    a.add(.011,drum(147,.671,.48),.38)
    for j,n in enumerate((62,69,74,76,81)):
        s = (0,.071,.132,.21,.32)[j]
        a.add(s,string(n,.79),.46-.032*j,.14*(j-2),.34)
        if j in (2,4):
            a.add(s+.011,chime(n+12,.825,.78),.22,-.15,.48)
    a.add(.145,reeds([62,65,69,76],.98),.25,.08,.42)
    yield 'lamp',a,-16.4

    a = Stage(1.3)
    a.add(0,wood(737),.79,-.26,.41)
    a.add(.099,wood(512),.53,.24,.43)
    a.add(.042,brush(.72,1.25,.36,.55),.096,-.35,.42)
    a.add(.09,pipe(76,.519,1.98,False,1.78),.318,.14,.52)
    for j,n in enumerate((86,85,81,74)):
        duration = 1-.112*j
        y = chime(n,duration,.41)
        if j<2:
            y *= np.exp(-time(duration)/.215)
        a.add(.261+j*.13,y,.354,.36-j*.2,.49)
        a.add(.264+j*.13,string(n-12,.613,'silk',-.43),.26,-.16,.38)
    a.add(.638,reeds([57,64,67,74],.654),.158,-.11,.43)
    yield 'mask',a,-16

    a = Stage(3)
    a.add(0,drum(98,1.08,1.29),.93,-.05,.35)
    a.add(0,chime(74,2.12,.36),.31,.19,.62)
    # The opening cell, now completed with the upper A. A major third
    # lights up the final D, after a fleeting suspended fourth.
    for j,n in enumerate(SPARKS+(79,76,78,81,86)):
        s = (0,.17,.34,.51,.69,1.023,1.188,1.36,1.53,1.696)[j]
        a.add(s,string(n,.88),.39,.16*(-1)**j,.4)
        if j<8:
            a.add(s,pipe(n,.352 if j==4 else .491 if j==7 else .192,
                         .36,j>0),.336,.032,.426)
        if j in (2,4,7,9):
            a.add(s+.013,chime(n+12,1.32,.85),.194,-.23,.47)
    for j,n in enumerate((50,45,50)):
        s = .68*j
        chord = ([57,62,64,69],[57,62,67,69],[54,57,62,69])[j]
        a.add(s,reeds(chord,.94 if j!=2 else 1.513),.272,.22,.47)
        a.add(s,string(n-12,.931,'bass'),.484,0,.18)
        for k,p in enumerate(chord):
            a.add(s+k*.027,string(p,1.171),.216,.24-k*.16,.38)
    for s,f,g in ((.516,214,.37),(.694,125,.68),(1.044,217,.39),(1.199,185,.46),(1.36,98,.88)):
        a.add(s,drum(f,.996),g,-.19,.37)
    yield 'goal',a,-14.3

    a = Stage(1.9)
    a.add(0,fire(.39),.231)
    a.add(0,sweep(.596,[(0,442),(.066,368),(.25,162),(.54,70)],.006,.198,.21,.25),.59)
    a.add(.009,drum(94,.672,.54),.42,.0,.23)
    for j,n in enumerate((69,65,62)):
        a.add(.132*j,string(n,.612,'silk',-.79),.32,.14-.14*j,.31)
    a.add(.22,brush(.524,.69,.071,.224),.18,-.14,.29)
    # In the gap, a single spark tries to light again.
    a.add(1.16,wood(396),.119)
    a.add(1.168,string(57,.634),.151,-.14,.28)
    a.add(1.312,chime(76,.579,.86),.112,.126,.38)
    yield 'fail',a,-15.4


def weight(f):
    # BS.1770 shelf and high-pass at 44.1 kHz.
    z = np.exp(-1j*TAU*f/SR)
    b = 1.53084123005-2.65097999515*z+1.16907907992*z*z
    a = 1-1.66365511326*z+.71259542807*z*z
    return (b/a)*(1-2*z+z*z)/(1-1.98916967363*z+.98919903579*z*z)


def level(y, loop):
    n = len(y)
    w = weight(np.fft.rfftfreq(n,1/SR))
    p = sum(np.fft.irfft(np.fft.rfft(ch)*w,n)**2 for ch in y.T)
    if loop:
        energy = p.mean()
    else:
        # For very short effects use the loudest 100 ms, including both ears.
        s = np.cumsum(np.r_[0,p])
        k = SR//10
        energy = np.max(s[k:]-s[:-k])/k
    return 10*np.log10(energy)-.691


def save(path, y, target, loop=False):
    if not loop:
        t = time(len(y)/SR)
        y *= env(t,.00063,min(.119,t[-1]*.19))[:,None]
    y *= 10**((target-level(y,loop))/20)
    # Round only exceptional stick transients.
    y = .88*np.tanh(y/.88)
    y *= 10**((target-level(y,loop))/20)
    y *= min(1,.785/np.abs(y).max())
    dither = rng.random(y.shape)-rng.random(y.shape)
    data = np.rint(32768*y+dither).astype('<i2')
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,2,SR,len(data),'NONE','not compressed'))
        wav.writeframes(data.tobytes())


def main(folder):
    global rng
    rng = np.random.default_rng(SEED)
    folder.mkdir(exist_ok=True,parents=True)
    save(folder/'festival.wav',score(),-18,True)
    for group in (steps,collisions,milestones):
        for name,a,db in group():
            render = a.space(min(1.51,max(.26,a.n/SR*.88)),.011)
            if name=='fail':
                t = time(1.9)
                hush = 1-ramp(t-.72,.21)+ramp(t-1.09,.065)
                render *= hush[:,None]
            save(folder/(name+'.wav'),render,db)
    meta = {'festival':dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=SPAN)}
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
