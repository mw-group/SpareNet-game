#!/opt/homebrew/bin/python3
"""Magpie Bridge. Render the entire score and the playing sounds from equations."""
import json
import math
import sys
import time
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

SR = 44100
TAU = math.tau
BPM, BARS, METER = 120, 40, 4
BAR = 60 * METER / BPM
LENGTH = BAR * BARS
rng = np.random.default_rng(721707)
rand = rng.uniform
sin = np.sin
exp = np.exp


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def db(d):
    return 10 ** (d / 20)


@lru_cache(128)
def clock(n):
    return np.arange(n) / SR


def times(seconds):
    return clock(round(SR * seconds))


def smooth(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def gate(t, attack, release):
    return smooth(t / attack) * smooth((t[-1] - t) / release)


def phase(f):
    return np.cumsum(f) * (TAU / SR)


def noise(t, low, high):
    # A broad, rounded band of air or friction. Soft skirts avoid ringing.
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    shape = (1 - exp(-(f / low)**4)) * exp(-(f / high)**4)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * shape, n)
    return y / (np.std(y) + 1e-9)


def wander(t, rate):
    u = np.arange(-1, 2 + t[-1] * rate)
    return np.interp(t * rate, u, rng.normal(size=len(u)))


def strike(f, dur, modes, decay, sweep=0, attack=.001, bend=.014):
    """Impulse response of a struck body, with a short drop in tension."""
    t = times(dur)
    p = TAU * f * (t + sweep * bend * (1 - exp(-t / bend)))
    y = np.zeros_like(t)
    for r, amp, life in modes:
        y += amp * sin(p*r) * exp(-t/(decay*life))
    return y * gate(t, attack, min(.026, dur/4))


def silk(n, length=1.6, bright=.7, press=0):
    # Two courses on a hollow soundboard. Plucking position and partial
    # dispersion vary, and the left hand can press up behind the bridge.
    t = times(length)
    f = hz(n)
    pos = rand(.145, .218)
    p = TAU*f*(t + .00013*(1-exp(-t/.024)))
    if press:
        p += phase(f * (2**(press*smooth((t-.095)/.13)/12)-1))
    y = np.zeros_like(t)
    for k in range(1, min(13, int(13000/f)+1)):
        a = math.sin(pos*math.pi*k) / (math.sin(pos*math.pi)*k**(1.82-.55*bright))
        h = k * (1+.000115*(k*k-1))
        life = .52 * (330/f)**.31 / (1+.084*(k-1)**1.65)
        m = p*h + rand(-.12,.12)
        y += a * exp(-t/life) * (sin(m) + .32*sin(m*1.0021+.16))
    # A second, much shorter wave travels back from the far bridge.
    y += .084 * bright * sin(p*6.012+.23*sin(p))*exp(-t/.053)
    y *= gate(t, .0022, min(.16, length*.35))
    pick = times(min(length, .066))
    y[:len(pick)] += (.177*bright*noise(pick, 1200, 6500) +
                       .36*sin(TAU*511*pick)+.26*sin(TAU*277*pick)
                       ) * exp(-pick/.011) * gate(pick,.0009,.012)
    return y


def sing(n, length, bow=False, entry=0, linked=False, intensity=1):
    """The voice on each bank. Shape the breath, bow and pitch within the note."""
    tail = .096 if linked else (.28 if bow else .19)
    t = times(length + tail)
    strength = smooth(t/(.064 if linked else .105))
    vib = smooth((t-.095)/.38) * sin(TAU*rand(4.85,5.65)*t + .19*wander(t,5))
    cents = (26 if bow else 17)*vib + 4*wander(t,13)
    cents += 100*entry*(1-smooth(t/min(.145, length*.4))) - 17*exp(-t/.03)
    if not bow and length > .52 and intensity > .974 and entry == 0:
        # Momentarily crack a finger hole near the front of a held note.
        centers = .146 + .044 * sin(.71*n + length)
        cents += 106 * exp(-((t-centers)/.018)**2)
    cents -= (0 if linked else 22)*smooth((t-length)/tail)
    p = phase(hz(n) * 2**(cents/1200))
    attack = min(length*.37, (.069 if bow else .046) if entry == 0 else .037)
    env = smooth(t/attack)*(1-smooth((t-length+.016)/(tail+.016)))
    env *= (1+.042*wander(t,10) + .023*vib) * (1-.14*strength+.12*sin(3.9*t))
    env *= 1 - .118*smooth((t-length*.61)/(length*.32))
    y = np.zeros_like(t)
    if bow:
        for k in range(1, min(20, int(10800/hz(n)))):
            f = hz(n)*k
            # Nasal body resonance with a softer, moving band of bow hair.
            form = .58+.49*math.exp(-((f-920)/340)**2)+.43*math.exp(-((f-2450)/680)**2)
            a = form * k**(-1.14) * math.exp(-(f/5800)**2)
            y += a * sin(k*p+.35*k**.5) * (1+.09*wander(t,8)*min(1,k/4))
        # A soft body resonance follows the bow change at the start.
        u = 1 + .022*wander(t,18)
        y *= u
        y += noise(t,850,4800)*(.017+.034*exp(-t/.066))
        y *= 1.37
    else:
        air = noise(t,850,5500)
        pressure = (.82+.18*strength+.055*wander(t,12))*intensity
        y = sin(p+.028*air) + .32*pressure*sin(2*p+.34)
        y += pressure**2 * (.145*sin(3*p+.62)+.063*sin(4*p+.7)+.037*sin(5*p))
        y += (.042 + .14*exp(-t/.058)) * air + .038*noise(t,300,1150)
        # A reed membrane buzzes on stronger breaths around 3 kHz.
        r = max(4,round(3150/hz(n)))
        y += pressure**3 * (.072*sin(r*p+.21*air)+.048*sin((r+1)*p))
        y += .037 * noise(t,2450,7900) * (.72 + .3*strength)
    return y*env


def haze(n, dur):
    # Slow string choir. Independent drifting players keep chords alive in mono.
    t = times(dur)
    y = np.zeros_like(t)
    for detune in (-.006, -.001, .005):
        p = phase(hz(n)*(1+detune+.0018*wander(t,3))) + rand(0,TAU)
        y += (.49*sin(p)+.16*sin(2*p)+.086*sin(3*p)+.053*sin(4*p)+.039*sin(5*p))*(1+.12*wander(t,3))
    return y*gate(t, min(.59,dur*.34), min(.78,dur*.4))


def jade(n, dur=1.2, soft=.4):
    # Small tuned stone with a rim mode and a faint split octave.
    f = hz(n)
    return strike(f,dur,[(1,1,1),(2.003,.32, .7),(2.011,.17,.81),
                         (2.758,.3*soft,.26),(4.15,.27*soft,.18),
                         (5.43,.14*soft,.11)],dur*.31,.009,.002)


@lru_cache(4)
def room(size, side):
    # Model a handful of early reflections followed by a diffuse field.
    t = times(size)
    ir = noise(t,170,4600)*exp(-6.5*t/size)*smooth((t-.017)/.048)
    ir *= .42/np.linalg.norm(ir)
    for at, amp in zip([.021,.037,.051,.073,.103,.146], [.19,.16,-.13,.118,-.09,.08]):
        ir[round((at+rand(-.005,.005))*SR)] += amp
    return ir


def space(x, loop):
    size = 2.55 if loop else 1.12
    block = 131072
    y = np.zeros((len(x)+block*2,2))
    for c in range(2):
        ir = np.fft.rfft(room(size,c), block*2)
        for i in range(0,len(x),block):
            y[i:i+2*block,c] += np.fft.irfft(np.fft.rfft(x[i:i+block],block*2)*ir)
    if loop:
        y[:block] += y[len(x):len(x)+block]
    return y[:len(x)]


class Stage:
    def __init__(self, length, loop=False):
        self.loop = loop
        self.x = np.zeros((round(SR*length),2))
        self.send = np.zeros(len(self.x))

    def put(self, at, y, amp=1, pan=0, wet=.12):
        i = round(at*SR)
        if self.loop:
            i %= len(self.x)
        if i >= len(self.x):
            return
        m = min(len(y), len(self.x)-i)
        a = amp*y[:m]
        self.x[i:i+m,0] += a*math.sqrt(1-pan)
        self.x[i:i+m,1] += a*math.sqrt(1+pan)
        if wet:
            self.send[i:i+m] += a*wet
        if self.loop and m < len(y):
            self.put(0, y[m:], amp, pan, wet)

    def finish(self):
        x = self.x
        if np.any(self.send):
            x += space(self.send, self.loop)
        if not self.loop:
            n = min(len(x)//4, round(.125*SR))
            x[-n:] *= smooth(np.linspace(1,0,n))[:,None]
        return x


def drum(big):
    if big:
        y = strike(83,.48,[(1,1,1),(1.53,.36,.56),(2.44,.24,.43),(4.14,.17,.19)],.107,1.5,.002)
        y += noise(times(.48),370,2700)*.085*exp(-times(.48)/.015)*gate(times(.48),.001,.01)
    else:
        t = times(.23)
        y = strike(316,.23,[(1,1,1),(1.62,.62,.8),(2.17,.37,.44),(4.3,.38,.29)],.048,.12)
        y += .51*noise(t,670,4400)*gate(t,.001,.01)*exp(-t/.034)
    return y


def brush(dur=.13):
    t = times(dur)
    return noise(t,3200,9300)*gate(t,dur*.13,.025)*exp(-3*t/dur)*(.82+.18*wander(t,125))


def low(n,dur):
    t = times(dur)
    p = TAU*hz(n)*(t+.00048*(1-exp(-t/.038)))
    return gate(t,.009,min(.135,dur*.42))*(.87*sin(p)+.54*sin(2*p)*exp(-t/.51)
            +.31*sin(3*p)*exp(-t/.31)+.11*sin(4*p)*exp(-t/.09))*exp(-t/.82)

# Bass, plucking order from low to high, and sustained upper voices.
CHORDS = {
    'b': (35, [47,54,59,62,66,69,74], [54,57,62,66]),
    'g': (31, [43,50,57,59,62,69,71], [55,59,62,69]),
    'd': (38, [50,57,62,64,66,69,76], [54,57,62,64]),
    'f': (30, [42,50,57,62,66,69,74], [54,57,62,69]),
    'a': (33, [45,52,57,62,64,69,74], [52,57,62,64]),
    'A': (33, [45,52,57,61,64,71,76], [52,57,61,64]),
    'm': (30, [42,49,57,61,64,69,76], [52,57,61,66]),
    'e': (40, [47,52,55,59,62,66,71], [55,59,62,66]),
    's': (33, [45,54,59,62,66,71,74], [54,59,62,66]),
}
HARMONY = 'bgfa' 'bgfAbgda' 'dgmebgfA' 'gmea' 'gAmbgAbs' 'gAmbefga'
# One letter per eighth, a dash lets the previous note ring.
PATTERNS = ['0132-435','0-234152','01432543','0-31-542','02351243','01-4325-']
NOTES = dict(zip('dexgabCDEXGAB', [62,64,66,67,69,71,73,74,76,78,79,81,83]))


def pitch(s):
    return NOTES[s[-1]] - 12*s.count('-') + 12*s.count('+')


def melody(bus, bar, voice, score, level, pan, transpose=0):
    # Each duration is in sixteenths. ~ leans from the last pitch.
    loc = 0
    prev = None
    tokens = score.replace('|',' ').split()
    for i, token in enumerate(tokens):
        key = token.rstrip('0123456789')
        steps = int(token[len(key):])
        if key != '.':
            n = pitch(key.lstrip('~')) + transpose
            entry = prev-n if key.startswith('~') else 0
            at = bar*BAR + loc*.125 + rand(-.008,.008)
            dur = steps*.125
            connected = i+1 < len(tokens) and not tokens[i+1].startswith('.')
            vol = level * rand(.93,1.045) * (.84 if steps<=2 else 1)
            if voice == 'pluck':
                y = silk(n+entry, min(2,dur+.85), .88, -entry)
                vol *= .91
            else:
                y = sing(n, dur*(.965 if connected else .92), voice=='bow',
                         entry, connected, rand(.9,1.05))
            bus.put(at,y,vol,pan,.57)
            bus.put(at+.375,y,.118*vol,-pan*2,.34)
            prev = n
        loc += steps
    assert loc%16==0, (bar,loc,score)


def river():
    bus = Stage(LENGTH, True)
    put = bus.put
    boom, rim = drum(True), drum(False)
    assert len(HARMONY)==BARS
    for i, chord in enumerate(HARMONY):
        at = i*BAR
        root, arp, pad = CHORDS[chord]
        lift = 24<=i<32
        thin = i<2 or 20<=i<22 or i>=38
        full = lift or 12<=i<20 or 32<=i<36
        # String voices enter independently, with bass plucks just behind the drum.
        for j,n in enumerate(pad):
            put(at-.16+j*.038,haze(n,2.7),(.112 if lift else .085) if i else .059,
                [-.28,.53,-.63,.24][j],.48)
        put(at+.019,low(root,1.26 if full else 1.72),.41 if thin else .52,0,.09)
        if not thin:
            put(at+1.258,low(root+12 if i%2==0 else root,.63),.35,0,.11)
            if full and i%2:
                put(at+1.76,low(CHORDS[HARMONY[(i+1)%BARS]][0]+12,.224),.205,0,.08)
        pattern = PATTERNS[([0,1,2,3,4,5,2,1][i%8]+int(lift))%6]
        if thin:
            pattern = ['0-23-5-4','01-3--4-'][i%2]
        for j,idx in enumerate(pattern):
            if idx=='-':
                continue
            n = arp[int(idx)]
            v = [.178,.105,.127,.101,.148,.126,.113,.109][j]
            if thin or i==23:
                v *= 1.16
            put(at+.25*j+rand(-.009,.009)+.009*(j%2),silk(n,1.24,.46),
                v*rand(.86,1.13),-.38 if j%3 else .32,.39)
        if full:
            # A muted answer on the opposite bank between the main strokes.
            for j,k in [(3,3),(9,4),(14,2)]:
                put(at+.125*j+rand(-.01,.01),silk(arp[k],.235,.69),.115,.5,.23)
        if i in [3,11,19,23,27,31,35,39]:
            for j,n in enumerate(arp[1:]):
                put(at+1.44+j*.067,silk(n,.91,.9),.081+j*.008,-.6+j*.2,.63)
        if i%2==0:
            put(at+.006,jade(arp[4]+12,2.21),.089,.52,.86)
        if not thin:
            for beat in ([0,1.5,2.5] if full else [0,2.5]):
                if i in (11,23,31,37) and beat>1:
                    continue
                put(at+beat*.5,boom,.47 if beat==0 else .33,0,.16)
            for beat in [1,3]:
                put(at+beat*.5+rand(.005,.013),drum(False),
                    rand(.119,.149) if full else rand(.084,.11),-.16,.32)
            for k in range(8):
                put(at+k*.25+rand(0,.011),brush(.095 if k%2==0 else .153),
                    (.053 if k%2==0 else .097)*rand(.8,1.1),.31,.18)
            if full:
                for j in [3,7,13,15]:
                    put(at+j*.125,brush(.074),.052,-.35,.16)
        if i in (3,11,23,31):
            t = times(1.35)
            put(at+.97,noise(t,800,7400)*gate(t,1.02,.34),.022,-.31,.62)
            if i==23:
                for j in range(5):
                    put(at+1.375+j*.125,rim,.065+.025*j,.18,.25)

    # The two pickup notes return at the joint between the last and first bars.
    hook = 'D6 X2 E6 ~D2 | b6 a4 x2 a2 b2'
    melody(bus,0,'pluck',hook+' | D4 a2 x2 e6 d2 | e8 .8',.365,.16)
    melody(bus,3,'flute','.12 a2 b2',.318,-.09)
    melody(bus,4,'flute',hook+'''
        | D5 b1 a2 x4 e2 d2 | e9 .3 a2 b2
        | D6 X2 ~A6 X2 | E4 D2 b2 a5 .1 b2
        | D6 a2 x4 ~e4 | d9 .7''',.339,-.09)
    melody(bus,7,'pluck','.8 e2 x2 a4',.185,.35)
    melody(bus,11,'pluck','.6 a2 b2 D2 E2 X2',.26,.35)
    # An answer in a lower register. The flute occupies gaps in the bow.
    melody(bus,12,'bow','''
        x6 ~a2 b4 a2 x2 | e4 d2 -b2 d5 .3
        | -a2 d2 e4 ~x6 a2 | b8 .4 a2 b2
        | D4 b2 a2 x6 e2 | d6 e2 ~x4 a4
        | x4 e2 d2 -b4 d4 | e10 .6''',.362,.074)
    melody(bus,13,'flute','.10 a2 b2 D2 | E6 .10',.213,-.29)
    melody(bus,15,'pluck','X3 E1 D2 b2 a4 .4',.216,-.37)
    melody(bus,17,'flute','.8 D4 E2 X2 | ~E6 D2 .8',.202,-.21)
    melody(bus,19,'pluck','.8 e2 a2 b2 E2',.234,-.34)
    # Four bars suspended over a descending bass.
    melody(bus,20,'pluck','b3 D1 E4 D4 b4 | a3 b1 a4 x8 | e3 x1 a2 b2 D4 E4 | E8 .8',.334,.11)
    melody(bus,20,'bow','d10 .6 | -a6 -b2 -a4 .4 | -b6 d2 e6 x2 | a9 .7',.302,-.15)
    melody(bus,23,'flute','.12 a2 b2',.36,-.09)
    melody(bus,24,'flute','''
        D6 X2 E6 ~D2 | E4 a4 b2 D2 E4
        | X6 E2 X4 ~A4 | X6 E2 D4 .4
        | b2 D2 E4 ~X4 A4 | B6 A2 X4 E4
        | D9 b1 a2 b4 | ~D10 .2 a2 b2''',.353,-.11)
    melody(bus,24,'bow','''
        -b6 d2 e4 x4 | a6 e2 .4 e4
        | x6 a2 -a6 -b2 | d8 ~x4 .4
        | d6 e2 x6 d2 | e6 x2 a4 ~b4
        | x8 e4 d4 | -b8 .8''',.251,.24)
    melody(bus,32,'flute',hook+'''
        | a4 x2 e2 x6 a2 | b8 .4 a2 x2
        | e6 ~x2 a4 b4 | a6 x2 e4 d4
        | -b6 d2 e6 ~d2 | e8 .8''',.326,-.085)
    melody(bus,35,'pluck','D4 ~E2 D2 b4 .4',.198,.43)
    # Delicate, off-beat high string answers as the river slows.
    melody(bus,33,'pluck','.6 E2 X3 E1 D2 b2 | x6 .10',.156,.38)
    melody(bus,37,'pluck','.8 X3 E1 D4 | b6 a2 .8',.189,.32)
    melody(bus,39,'pluck','.8 e4 a2 b2',.333,.16)
    x = bus.finish()
    # Gentle high shelf and subsonic rolloff. Circular filtering preserves tails.
    f = np.fft.rfftfreq(len(x),1/SR)
    shelf = (1+.48*f*f/(f*f+2400**2))*(1-exp(-(f/34)**4))
    for c in range(2):
        x[:,c] = np.fft.irfft(np.fft.rfft(x[:,c])*shelf)
    return x


def grain(d, lo, hi, fall, attack=.001):
    t = times(d)
    return noise(t,lo,hi)*gate(t,attack,d*.23)*exp(-t/fall)


def stone(f, d, life, sweep=.04):
    return strike(f,d,[(1,.71,1),(1.49,.51,.79),(2.34,.39,.66),
                       (3.84,.31,.39),(6.23,.16,.23)],life,sweep)


def controls():
    s = Stage(.12)
    s.put(0,stone(802,.12,.021),.93)
    s.put(.006,jade(90,.108),.62,.12)
    s.put(0,grain(.055,1800,6900,.006),.27,-.1)
    yield 'tap',s,-25
    s = Stage(.25)
    for at,n in [(0,71),(.094,66)]:
        s.put(at,strike(hz(n),.148,[(1,1,1),(2,.31,.65),(3,.13,.43)],.053,.145,.003,.042))
        s.put(at,stone(hz(n)/2,.09,.028),.34,.18)
        s.put(at,grain(.075,720,2900,.013),.16)
        s.put(at,stone(hz(n)*2.01,.077,.018,.12),.23,-.11)
    yield 'nope',s,-20
    for i,ratio in enumerate([1,1.048,.957],1):
        pan = (i-2)*.095
        # A brief scrape and two tiny contacts, like sliding over a joint.
        s = Stage(.08)
        s.put(0,grain(.064,620,3060,.019,.003),.35,pan)
        s.put(0,stone(575*ratio,.059,.015),.63,-pan)
        s.put(.014*i/2,stone(893*ratio,.052,.011),.31,pan)
        yield 'move'+str(i),s,-28
        s = Stage(.15)
        s.put(0,stone(479*ratio,.092,.024,.13),.77,-.18)
        s.put(.039+.002*i,stone(724*ratio,.098,.031,-.17),.86,.19)
        s.put(.048, jade([83,83.35,82.61][i-1],.102),.31,.15)
        s.put(.001,grain(.105,1550,5300,.05,.032),.175,-pan)
        yield 'turn'+str(i),s,-24
        s = Stage(.2)
        s.put(0,stone(193*ratio,.194,.048,.42),1)
        s.put(0,stone(419*ratio,.12,.028),.64,-pan)
        s.put(0,grain(.097,390,2600,.015),.29,pan)
        s.put(.045+i*.005,stone(514*ratio,.096,.023),.214,pan)
        yield 'land'+str(i),s,-22.7
    s = Stage(.3)
    t = times(.12)
    # Air is displaced just before the impact.
    s.put(0,noise(t,510,4900)*gate(t,.018,.068)*.229 + .53*sin(
        phase(212+920*exp(-t/.036)))*gate(t,.002,.055),.8,-.1)
    s.put(.067,stone(132,.23,.067,1.12),1.4)
    s.put(.068,stone(349,.186,.039,.26),1.06,.065)
    s.put(.067,grain(.152,400,4400,.024),.42)
    s.put(.134,stone(626,.117,.022),.28,-.21)
    yield 'drop',s,-20.2


def feathers(s):
    # Several wing pairs, with the downstroke larger than the upstroke.
    for bird in range(5):
        pos = (bird-2)*.36
        t0 = 0 if bird==0 else rand(.014,.24)
        speed = rand(.142,.219)
        for i in range(6):
            at = t0+i*speed
            for delay,amp,lo,hi in [(0,1,290,1800),(.066,.52,1050,4700)]:
                t = times(.124)
                flutter = noise(t,lo,hi)*(.91+.18*wander(t,119))
                s.put(at+delay,flutter*gate(t,.011 if at==0 else .028,.088),amp*.67**i,pos,.28)
        # Fleeting two-syllable calls recede with the wings.
        if bird in (1,3):
            for at,f in [(.21,1710),(.31,1390)]:
                t = times(.106)
                p = phase((f+bird*105+430*sin(t*31))*(1+.023*sin(423*t)))
                s.put(t0+at, (sin(p)+.25*sin(2*p))*gate(t,.014,.077),.31,pos,.34)


def bloom(s, at, notes, amp, dur):
    for j,n in enumerate(notes):
        s.put(at+.014*j,haze(n,dur),amp,(j%2-.5)*.89,.48)


def bridge(i):
    dur = [1.2,1.2,1.3,1.5][i]
    s = Stage(dur)
    line = [[69,71,74,78],[71,74,78,81],[74,78,81,83,86],[78,81,83,86,90,93]][i]
    root = [62,66,69,71][i]
    s.put(0,stone(295,.32,.086),.47)
    s.put(0,grain(.43,1940,8700,.095,.037),.075,-.22,.58)
    bloom(s,0,[root-12,root,line[2]],.32,.94+i*.128)
    for j,n in enumerate(line):
        at = j*(.105-i*.007)
        pan = -.38+.76*j/(len(line)-1)
        last = j==len(line)-1
        s.put(at,silk(n-12,.81,.94),.68 if last else .54,-pan,.36)
        s.put(at,jade(n,.93,.57),.74 if last else .56,pan,.55)
        if last or i>=2:
            s.put(at+.035,jade(n+12,.57),.155,-pan,.53)
    if i:
        s.put(.34,sing(line[-1]-12,.28+i*.107,False,-2),.31,.13,.63)
    if i==3:
        # A high, wordless chord opening from a rounded to a brighter vowel.
        for j,n in enumerate([62,69,78]):
            t = times(1.1)
            p = phase(hz(n)*(1+.0028*sin(TAU*(4.9+j*.16)*t)+.0015*wander(t,7)))
            form = 540+220*smooth(t/.44)
            y = np.zeros_like(t)
            for k in range(1,11):
                f = hz(n)*k
                a = (.55*exp(-((f-form)/220)**2) + .31*math.exp(-((f-1210)/300)**2)
                     + .21*math.exp(-((f-2750)/460)**2)+.33/k)
                y += a*sin(p*k+.2*k)/k**.45
            s.put(.328+.026*j, y*gate(t,.31,.61),.42,[-.44,.36,-.09][j],.6)
        bloom(s,.32,[57,62,66,69],.19,1.19)
        for j,n in enumerate([90,86,83,86,90,93,95,98]):
            s.put(.563+j*.057,jade(n,.47),.16,rand(-.65,.65),.75)
    return s


def events():
    for i in range(4):
        yield 'bridge'+str(i+1),bridge(i),-16.4+i*.6
    s = Stage(1.2)
    feathers(s)
    yield 'birds',s,-25.3
    s = Stage(.6)
    s.put(0,stone(247,.19,.058,.47),.78)
    for j in range(7):
        pan = rand(-.73,.73)
        t = times(.44)
        w = noise(t,300+j*167,1900+j*980)*gate(t,.018,.398)
        s.put(.016*j,w,.21-.022*j,pan,.33)
        s.put(.028*j,stone(rand(610,1430),.113,.033),.24,pan)
    yield 'cloud',s,-21
    s = Stage(1.4)
    s.put(0,jade(78,1.34),.51,.04,.66)
    bloom(s,0,[61,66,73],.37,1.36)
    # A halo converging on the octave.
    t = times(1.23)
    for j in [-1,1]:
        p = phase(hz(90)*2**(j*.085*(1-smooth(t/.78))))
        s.put(0,sin(p)*gate(t,.47,.6),.146,j*.68,.55)
    for j,n in enumerate([95,93,90,86,83,81,83,86,90,93,95]):
        s.put(.032+j*.079,jade(n,.56),.265,math.sin(j*.8)*.65,.51)
    yield 'moon',s,-17
    s = Stage(.8)
    for j,(at,n) in enumerate(zip([0,.227,.397,.521,.612],[74,74,76,78,81])):
        s.put(at,stone(hz(n)*.5,.15,.033),.92,-.14)
        s.put(at,silk(n,.33,.86),.66,.16,.21)
        s.put(at,grain(.098,2600,8600,.024),.116)
    yield 'faster',s,-19.3
    for i,n in enumerate([78,81,86]):
        d = [.7,.7,.9][i]
        s = Stage(d)
        s.put(0,jade(n,d,1),1,-.08,.49)
        s.put(0,silk(n-12,d,.84),.74,.18,.31)
        s.put(.076,jade(n+12,d*.72),.49,.29,.58)
        if i==2:
            bloom(s,0,[62,69,78],.42,.83)
            s.put(.179,jade(93,.54),.41,-.39,.48)
        yield 'star'+str(i+1),s,-18+i*.85
    s = Stage(3)
    # Both voices finish the opening question together, in D.
    for j,n in enumerate([47,54,59,62,66,71]):
        s.put(j*.038,silk(n,1.15,.68),.41,-.5+j*.16,.4)
    bloom(s,0,[47,54,62],.39,1.27)
    bloom(s,.79,[43,55,59,62],.38,1.18)
    bloom(s,1.55,[50,57,62,66,69],.5,1.4)
    for at,n,d,b in [(0,69,.13,0),(.14,71,.13,0),(.28,74,.34,-2),(.65,78,.17,0),
                   (.84,76,.34,0),(1.19,74,.17,0),(1.37,71,.18,0),(1.57,74,.91,-3)]:
        s.put(at,sing(n,d,False,b,d<.4),.67,-.135,.62)
        s.put(at,jade(n+12,.91),.31,.31,.56)
    for at,n,d in [(0,59,.51),(.55,62,.24),(.82,67,.43),(1.27,64,.27),(1.56,66,.97)]:
        s.put(at,sing(n,d,True,0,d<.6),.57,.2,.47)
    for j,n in enumerate([50,57,62,66,69,74,78,81,86,90,93,98]):
        s.put(1.45+j*.064,silk(n,1.44,.78),.56-.024*j,-.5+.079*j,.44)
    yield 'win',s,-15
    s = Stage(2)
    bloom(s,0,[43,55,59,62],.26,.97)
    bloom(s,.58,[47,54,57,62],.32,1.4)
    for at,n,d,b in [(0,74,.343,0),(.35,71,.267,1),(.63,69,.32,0),(.96,66,.69,2)]:
        s.put(at,sing(n-12,d,True,b,d<.4),.65,.116,.59)
        s.put(at,silk(n,1.26,.37),.43,-.25,.5)
    s.put(.64,low(35,1.28),.33)
    s.put(.95,silk(66,.92,.57),.3,-.26,.6)
    s.put(1.31,jade(76,.67),.18,-.43,.69)
    yield 'lose',s,-18.3


def write(path,x):
    pcm = np.rint(np.clip(x,-1,1)*32767).astype('<i2')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(pcm.tobytes())


def master(x,level):
    # Hold the loudest 80 ms of each gesture to its assigned foreground level.
    frame = int(.08*SR)
    power = np.r_[0,np.cumsum(np.mean(x*x,axis=1))]
    rms = ((power[frame:] - power[:-frame]).max()/frame)**.5
    x = x * (db(level)/rms)
    # Round only the very tops of coincident attacks, leaving the body intact.
    ceiling = min(-3.5, level+13.2)
    knee = db(ceiling-3.5)
    width = db(ceiling)-knee
    ix = abs(x) > knee
    x[ix] = np.sign(x[ix])*(knee + width*np.tanh((abs(x[ix])-knee)/width))
    return x


def main(folder):
    t0 = time.monotonic()
    folder.mkdir(parents=True,exist_ok=True)
    x = river()
    x *= db(-20.2)/x.std()
    write(folder/'river.wav',x)
    info = dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LENGTH)
    (folder/'music.json').write_text(json.dumps({'river':info},indent=2)+'\n')
    for name,bus,level in (*controls(),*events()):
        write(folder/(name+'.wav'),master(bus.finish(),level))
    print('Rendered in %.2f seconds' % (time.monotonic()-t0))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else Path('out'))
