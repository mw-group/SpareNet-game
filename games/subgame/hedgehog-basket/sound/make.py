"""Hedgehog Basket | A Pocketful of October. All sources are synthesized here."""
import json
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
BPM, METER, BARS = 80, 3, 40
BEAT = 60 / BPM
LOOP = BARS * METER * BEAT
TAU = 2*np.pi
SEED = 817239
rng = np.random.default_rng(SEED)


def rand(low, high):
    return rng.uniform(low, high)


def frames(sec):
    return round(SR * sec)


def clock(sec):
    return np.arange(frames(sec)) / SR


def pitch(name):
    if isinstance(name, str):
        n = 'C D EF G A B'.index(name[0]) + (int(name[-1])+1)*12
        name = n + name.count('#') - name.count('b')
    return 440 * 2**((name-69)/12)


def attack(t, sec):
    return np.sin(1.57079633*np.clip(t/sec, 0, 1))**2


def edges(t, a, b):
    return attack(t, a)*attack(t[-1]-t, b)


def phase(freq):
    return (TAU/SR)*np.cumsum(freq)


def drift(t, interval):
    x = np.arange(0, t[-1]+interval, interval)
    return np.interp(t, x, rng.normal(size=len(x)))


def grain(t, low, high, slope=2):
    """A band of real noise. Both corners roll off smoothly."""
    n = len(t)
    f = np.fft.rfftfreq(n, 1/SR)
    curve = ((1+(low/(f+0.01))**(2*slope))*(1+(f/high)**(2*slope)))**-.5
    y = np.fft.irfft(np.fft.rfft(rng.normal(size=n))*curve, n=n)
    return y / (np.std(y)+1e-12)


class Stage:
    """Positions sources in a direct field and an independent room feed."""
    def __init__(self, length, loop=False):
        self.loop = loop
        self.x = np.zeros((frames(length), 2))
        self.send = np.zeros_like(self.x)

    def add(self, start, s, gain=1, pan=0, wet=.2):
        i = frames(start)
        lr = gain * np.sqrt([1-pan, 1+pan])
        src = s[:, None]*lr
        if self.loop:
            i %= len(self.x)
        if i < 0:
            src, i = src[-i:], 0
        while i < len(self.x) and len(src):
            k = min(len(src), len(self.x)-i)
            self.x[i:i+k] += src[:k]
            self.send[i:i+k] += src[:k]*wet
            if not self.loop:
                break
            src, i = src[k:], 0

    def mix(self):
        # Early wood reflections, then a darker, diffuse stereo decay.
        # Circular convolution also carries the last reflections into bar one.
        long = self.loop or len(self.x) > SR
        rt = 1.75 if self.loop else (.95 if long else .30)
        t = clock(rt*1.1)
        n = len(self.x) if self.loop else len(self.x)+len(t)
        for c in (0, 1):
            h = grain(t, 240, 5100)*np.exp(-6.91*t/rt)
            h += .8*grain(t, 310, 1800)*np.exp(-5.9*t/rt)
            h *= attack(t-.012, .034 if long else .013)
            h *= .76/np.linalg.norm(h)
            for ms, amp in [(13,.31),(21,-.24),(29,.21),(43,.18),(65,-.14)]:
                h[frames(.001*(ms+rand(-2,2))*(1 if long else .55))] += amp
            feed = .71*self.send[:,c]+.29*self.send[:,1-c]
            self.x[:,c] += np.fft.irfft(np.fft.rfft(feed,n)*np.fft.rfft(h,n), n)[:len(feed)]
        # Keep the center solid when short sounds are folded down to mono.
        if not self.loop:
            mid = self.x.mean(axis=1,keepdims=True)
            self.x[:] = mid + (.86 if long else .62)*(self.x-mid)
        return self.x


# String models. Each course has a strike position, dispersion, a changing
# spectrum and a second, more slowly decaying polarization.
# Stiffness, strike position, decay, high damping, attack, release, body pitch.
STR = {
    'felt': (.00017, .126, 1.33, .26, .004, .34, 490),
    'gut':  (.00008, .225, .78, .46, .0028, .22, 385),
    'bass': (.00014, .258, .53, .26, .006, .20, 185),
    'wire': (.00046, .165, .93, .32, .003, .37, 850),
}


def string(kind, f, hold, accent):
    stiff, pos, decay, damp, rise, rel, body = STR[kind]
    t = clock(hold + rel)
    pos *= rand(.89, 1.12)
    decay *= (330/f)**.26 * rand(.90, 1.07)
    det = rand(.00067, .00194)
    p = TAU*f*(t + (.00019 if kind != 'bass' else .00056)*(1-np.exp(-31*t)))
    y = 0.
    for j in range(1, min(20, int(11500/f))+1):
        amp = np.sin(np.pi*j*pos)/np.sin(np.pi*pos) / j**(1.32 if kind=='felt' else 1.17)
        amp *= (1+.32*np.exp(-((j*f-body)/(.43*body))**2))
        amp *= np.exp(-(j-1)*(.096 if kind == 'felt' else .061)/accent)
        # More upper partials get through the bridge in the first instant.
        brilliance = np.exp(-((j*f-2300)/1450)**2)
        amp *= (1+.32*brilliance)
        ang = p*j*np.sqrt(1+stiff*(j*j-1))
        env = np.exp(-(1+damp*(j-1))*t/decay)
        if j>1:
            env *= 1+.81*brilliance*accent*np.exp(-15*t)
        part = np.sin(ang + .11*j)
        if j <= 5:
            part = (.73*part + .27*np.sin(ang*(1+det)+.25))
        y += amp * part * env
    # A short impulse sets off fixed modes of the box as well as the string.
    # These vary by instrument but stay in place when the player moves fret.
    tc = t[:frames(.126)]
    box = np.zeros_like(tc)
    for r, strength in ((.55,.094),(.935,.079),(1.35,.071),(2.81,.05),(4.23,.031)):
        box += strength*np.sin(TAU*tc*body*r+rand(-.6,.6))*np.exp(-tc*(32+12*r))
    y[:len(tc)] += box + (.145*grain(tc,body*.70,body*2.3) +
                    .077*grain(tc,1500,4800))*np.exp(-tc*58)*accent
    if kind=='felt':
        # A little key and damper noise without a hard edge at note-off.
        key = grain(tc,190,610)+.32*grain(tc,1150,2600)
        idx = frames(hold+.023)
        y[idx:idx+len(tc)] += .032*key*edges(tc,.007,.026)*np.exp(-tc*45)
    return y * edges(t, rise, rel) * (.70 if kind=='bass' else .79)


def wind(kind, f, hold, accent):
    bow = kind == 'viola'
    rel = .24 if bow else .14
    t = clock(hold+rel)
    vib = np.sin(TAU*rand(4.63,5.45)*t+rand(0,6)+.10*drift(t,.11))
    slow = drift(t,.15)
    h = .00155*slow + .00048*drift(t,.007)
    h += (.0048 if bow else .0032)*vib*attack(t,.46)
    h -= rand(.006,.019)*np.exp(-39*t) + .007*(1-attack(t[-1]-t,rel))
    p = phase(f*(1+h))
    env = edges(t, min(.18 if bow else .072, hold*.38), rel)
    env *= .93 + .042*slow + .024*vib + .14*np.sin(t/t[-1]*np.pi)
    y = np.zeros_like(t)
    spec = ([1,.57,.37,.24,.165,.13,.096,.095,.057,.048,.039,.020] if bow
            else [1,.29,.22,.089,.058,.026,.021,.012])
    for j, amp in enumerate(spec,1):
        if bow:
            amp *= (.78+.44*np.cos(j*f*.007)**2)*np.exp(-j*.035)
        else:
            amp *= 1 if j == 1 else accent*(1+.11*slow+.08*vib)
        y += amp*np.sin(j*p + rand(-.5,.5)) * (1 if j==1 else env**.65)
    breath = grain(t, 560, 3200 if bow else 2500)
    y += (.039 if bow else .054)*breath*(.82+.28*np.cos(p))
    if not bow:
        y += .056*grain(t, f*1.6, f*2.25, 4)
        y += .32*grain(t, 1100, 4400)*np.exp(-30*t)
    return y*env


def struck(f, length, ratios, weights, decay, rise=.002, bend=0, scatter=.001):
    t = clock(length)
    p = TAU*f*(t+bend*.026*(1-np.exp(-t/.026)))
    y = np.zeros_like(t)
    for j, (r, w) in enumerate(zip(ratios, weights)):
        if r*f < 16500:
            a = p*r*rand(1-scatter, 1+scatter)
            y += w*np.sin(a+rand(-.45,.45))*np.exp(-(1+.42*j)*t/decay)
    return y*edges(t, rise, min(length*.38, .095))


def mallet(f, length, glass=False):
    if glass:
        return struck(f, length, [1,2.006,2.76,4.09,5.42,6.81],
                      [1,.35,.10,.18,.072,.044], length*.33, .004)
    y = struck(f, length, [1,2.01,3.96,6.18,9.34],
               [1,.28,.37,.17,.13], min(.211,length*.34), .0027, .021)
    t = np.arange(min(len(y),frames(.054)))/SR
    y[:len(t)] += .12*grain(t, 460, 2100)*edges(t,.001,.009)*np.exp(-85*t)
    return y


LEVEL = dict(felt=.76, gut=.72, bass=.83, pipe=.60, viola=.30, nut=.96, glass=.54, wire=.74)
PAN = dict(felt=-.15, gut=.29, bass=-.04, pipe=.10, viola=-.33, nut=.17, glass=-.26, wire=.24)


def note(stage, sec, kind, name, dur, v, pan=None, wet=None):
    f = pitch(name)*2**(rand(-2.5,2.5)/1200)
    if kind in STR:
        s = string(kind, f, dur, .60+v*.65)
    elif kind in ('viola','pipe'):
        s = wind(kind, f, dur, .66+v*.45)
    else:
        s = mallet(f, dur, kind=='glass')
    if wet is None:
        wet = dict(bass=.17, gut=.25, viola=.46, pipe=.40, glass=.42).get(kind,.32)
    if pan is None:
        pan = PAN[kind]+rand(-.045,.045)
    stage.add(sec, s, v*LEVEL[kind]*(360/f)**.17, pan, wet)


# Each line is a miniature score. Columns give beat, pitch, held beats
# and velocity. The rests are as much part of the theme as the notes.
THEME = [
    '0 F#4 1.19 84 / 1.5 E4 .36 58 / 2 D4 .36 66 / 2.5 A4 .46 81',
    '0 B4 .83 88 / 1 A4 1.33 74',
    '.5 E4 .39 58 / 1 F#4 .38 68 / 1.5 G4 .83 77 / 2.5 D4 .44 58',
    '0 C#4 1.39 64 / 2.5 E4 .35 53',
    '0 F#4 1.18 83 / 1.5 E4 .34 55 / 2 D4 .36 63 / 2.5 A4 .47 80',
    '0 C#5 .85 83 / 1 B4 .93 76 / 2 F#4 .66 58',
    '0 G4 1.28 78 / 1.5 F#4 .36 56 / 2 E4 .69 64',
    '0 C#4 1.06 62 / 1.5 E4 .41 54 / 2 D4 1.38 78',
]
WINDOW = [
    '', '1 A3 .44 55 / 1.5 D4 .40 58 / 2 E4 .78 61',
    '0 F#4 1.69 78', '1.5 E4 .46 57 / 2 C#4 .60 55',
    '0 B3 .74 63 / 1 D4 .32 60 / 1.5 E4 .82 74 / 2.5 B4 .40 65',
    '0 A4 1.22 76 / 1.5 F#4 .99 64',
    '0 E4 1.58 63', '2 A3 .33 48 / 2.5 C#4 .37 57'
]
TROT = THEME[:2]+[
    '0 G4 .58 71 / 1 B4 .38 60 / 1.5 A4 .34 55 / 2 G4 .34 67 / 2.5 E4 .34 52',
    '0 F#4 1.10 78 / 2 A3 .33 57 / 2.5 D4 .33 64',
    '0 E4 .72 72 / 1 F#4 .36 53 / 1.5 G4 .76 69 / 2.5 B4 .34 59',
    '0 A4 .77 74 / 1 F#4 .39 52 / 1.5 E4 .31 54 / 2 D4 .54 65',
    '0 C#4 .75 65 / 1 B3 .42 58 / 1.5 C#4 .39 63 / 2 E4 .68 67',
    '0 D4 1.54 72',
]
MIST = [
    '.5 B3 .39 56 / 1 D4 .42 61 / 1.5 F#4 1.43 77',
    '0 E4 1.24 68 / 1.5 C#4 .93 57',
    '0 D4 1.40 65 / 1.5 B3 .36 50 / 2 D4 .37 58 / 2.5 G4 .43 67',
    '0 A4 1.71 76',
    '.5 B4 .75 76 / 1.5 A4 .35 65 / 2 G4 .76 65',
    '0 F#4 1.36 64 / 1.5 D4 1.15 54',
    '0 E4 1.30 61 / 1.5 D4 .96 57', '0 C#4 1.44 55'
]
HOME = THEME[:5]+[
    '0 B4 .82 82 / 1 A4 .85 72 / 2 F#4 .35 56 / 2.5 D4 .40 48',
    '0 E4 .83 61 / 1 F#4 .35 54 / 1.5 D4 1.81 72', ''
]

# Explicit voice leading. Bass, tenor and three fretted notes, low to high.
CHANGES = """
D2 A3 D4 E4 F#4 | B2 F#3 A3 D4 F#4 | G2 D3 B3 D4 F#4 | A2 E3 G3 B3 E4
F#2 D3 A3 D4 E4 | B2 F#3 A3 C#4 D4 | E2 B3 D4 G4 B4 | A2 E3 G3 A3 C#4
D2 A3 B3 D4 F#4 | C#3 A3 D4 E4 A4 | B2 F#3 A3 D4 F#4 | A2 E3 B3 C#4 E4
G2 D3 G3 B3 D4 | F#2 A3 D4 E4 F#4 | E2 B3 D4 E4 G4 | A2 E3 G3 B3 C#4
D2 A3 B3 D4 F#4 | B2 F#3 A3 D4 F#4 | G2 D3 B3 D4 E4 | F#2 D3 A3 D4 F#4
E2 B3 D4 G4 B4 | F#2 D3 A3 D4 E4 | A2 E3 G3 B3 C#4 | D2 A3 D4 F#4 A4
B2 F#3 A3 C#4 D4 | A2 E3 A3 C#4 F#4 | G2 D3 B3 D4 F#4 | F#2 A3 D4 E4 A4
E2 B3 D4 G4 B4 | D2 F#3 B3 D4 F#4 | Bb2 G3 Bb3 D4 E4 | A2 E3 G3 B3 C#4
D2 A3 D4 E4 F#4 | B2 F#3 A3 D4 F#4 | G2 D3 B3 D4 F#4 | A2 E3 G3 B3 E4
F#2 D3 A3 D4 E4 | G2 D3 B3 D4 F#4 | D2 A3 B3 D4 F#4 | D2 A3 E4 F#4 A4
"""
CHORDS = [s.split() for s in CHANGES.strip().replace('\n','|').split('|')]
assert len(CHORDS) == BARS


def forest():
    stage = Stage(LOOP, True)

    def play(bar, beat, inst, name, length, vel, delay=0, pan=None):
        # The second beat leans forward. Short subdivisions lie a hair late.
        beatpos = bar*METER+beat
        time = BEAT*beatpos + .013*np.sin(TAU*beatpos/12)
        time += (.024 if beat%1 == .5 else 0) - (.015 if beat==1 else 0)
        time += rand(-.012,.012) + delay
        note(stage,time,inst,name,length*BEAT*rand(.97,1.04),vel*.01*rand(.96,1.04),pan)

    def phrase(start, bars, kind, dynamic=1, octave=0):
        for i,line in enumerate(bars):
            for event in line.split('/') if line else []:
                b,n,d,v = event.split()
                n = n[:-1]+str(int(n[-1])+octave)
                play(start+i,float(b),kind,n,float(d),float(v)*dynamic)

    phrase(0, THEME[:4], 'felt')
    phrase(4, THEME[4:], 'pipe', .88)
    phrase(8, WINDOW[:4], 'gut', 1.07)
    phrase(12, WINDOW[4:], 'pipe', .80)
    phrase(16, TROT[:4], 'nut', 1.19)
    phrase(16, TROT[:2], 'wire', .46, 1)
    phrase(20, TROT[4:], 'felt', 1.05)
    phrase(24, MIST[:4], 'pipe', .89)
    phrase(28, MIST[4:], 'felt')
    phrase(32, HOME[:4], 'pipe', .84)
    phrase(36, HOME[4:], 'felt')

    # Moving inner voices, often answering after the singer stops.
    phrase(1,['1.5 D4 .45 34 / 2 F#4 .43 37 / 2.5 A4 .44 39'], 'gut')
    phrase(3,['1.5 G3 .32 39 / 2 A3 .38 39'], 'felt')
    phrase(5,['.5 F#3 1.27 48 / 2 B3 .86 41','0 E3 2.36 48','0 G3 1.36 42'], 'viola')
    phrase(8,['.5 F#4 .6 46 / 1 A4 1 50 / 2 E5 1.18 39'], 'wire')
    phrase(10,['1.5 D5 1.46 41','0 C#5 1.26 38'], 'felt')
    phrase(14,['1.5 B3 .43 43 / 2 D4 .36 47 / 2.5 F#4 .40 51',
               '0 E4 1.02 53 / 1.5 C#4 .44 42'], 'felt')
    phrase(17,['1.5 F#4 .42 51 / 2 D4 .42 43 / 2.5 B3 .43 47'], 'gut')
    phrase(19,['.5 A4 .41 52 / 1 D5 .41 58 / 1.5 A4 .43 46'], 'wire')
    phrase(23,['1 F#4 .5 50 / 1.5 A4 .52 49 / 2 C#5 1.10 45'], 'wire')
    phrase(24,['0 D3 2.65 55','0 F#3 2.40 54','0 G3 2.70 55','0 F#3 1.89 52',
               '0 G3 2.78 64','0 B3 2.5 61','0 Bb3 2.33 60','0 A3 1.52 49'], 'viola')
    phrase(31,['2 A3 .38 46 / 2.5 E4 .42 54'], 'gut')
    phrase(33,['1.5 F#3 .46 46 / 2 A3 .46 40 / 2.5 D4 .53 51',
               '0 B3 1.22 47','1.5 E4 .75 44'], 'felt')
    phrase(36,['0 D3 2.68 51','0 G3 2.64 52','0 F#3 1.9 47'], 'viola')
    phrase(38,['1.5 A4 1.28 45 / 2 B4 1.12 34', '0 A4 1.5 36'], 'wire')
    phrase(39,['1.5 A3 .65 47 / 2 D4 .65 49 / 2.5 E4 .78 54'], 'gut')

    for b,(root,a,h,m,u) in enumerate(CHORDS):
        trot = 16 <= b < 23
        thin = b in (3,7,11,14,15,23,27,30,31,38,39)
        if b not in (11,39):
            play(b,0,'bass',root,.52 if trot else 1.51,40 if thin else 48)
        if trot:
            for at, n, v in [(0,a,37),(.5,h,35),(1,m,43),(1,u,27),(2,h,33),(2,m,34)]:
                play(b,at,'gut',n,.34,v, .024 if n==m else 0)
            if b%2==0:
                play(b,1.53,'bass',a,.40,32)
            else:
                play(b,2.5,'nut',a,.33,29,-.005,-.35)
        elif b in (8,9,10,11,24,25,26,27,28,29,30):
            play(b,.06,'felt',a,1.35,34)
            if not thin or b==30:
                play(b,1,'felt',h,1.03,28)
            if not thin:
                play(b,1.04,'felt',m,1.38,33)
                play(b,2.48,'gut',u,.79,27)
        elif b not in (31,39):
            play(b,.04,'gut',a,1.4,36)
            if b%4 in (0,2):
                play(b,.5,'gut',h,1.2,35)
                if b not in (14,38):
                    play(b,1,'gut',m,1.16,36)
                if b in (2,4,12,34):
                    play(b,2,'gut',h,.76,26)
            else:
                play(b,.96,'gut',h,1.2,35)
                play(b,1.02,'gut',m,1.13,34)
                if b in (5,13,37):
                    play(b,2,'gut',u,.75,28)
    # Faint moving air, much lower than the musicians. Overlapping swells
    # have no individual start or end at the loop point.
    for i in range(18):
        t = clock(rand(7,13))
        air = grain(t,210,790) + .23*grain(t,1700,3900)
        stage.add(5*i-3, air*edges(t,4,4),.004,(-1)**i*.66,0)
    return stage.mix()


# Foley. Individual folds excite several weak, short-lived modes of the
# dry leaf. They bunch up at the moment it bends, then scatter as it lands.
def fold(length, size=1., intensity=1.):
    t = clock(length)
    x = np.zeros_like(t)
    for k in range(int(42*intensity)):
        start = int(len(t)*rng.beta(1.42,2.1))
        p = t[:min(len(t)-start,frames(rand(.004,.022)))]
        hz = rand(1050,3620)*size
        z = TAU*hz*p
        d = rand(.00065,.0024)
        y = (np.sin(z) + .55*np.sin(1.53*z) + .29*np.sin(2.13*z))
        y += .56*rng.normal(size=len(p))
        x[start:start+len(p)] += (y*edges(p,.00035,.001)*np.exp(-p/d)
                                    *rand(.18,1.02))
    # Take the sharp edge off the tiniest fractures.
    x = np.convolve(x,[.08,.24,.36,.24,.08],mode='same')
    rasp = .28*grain(t,1250*size,4470*size)+.26*grain(t,470,1650)
    rasp *= np.clip(1+.58*drift(t,.004),.08,1.74)
    return (rasp+x)*edges(t,.006,length*.49)


def leaf(s, at, length, amp, pan, variant):
    speed = [1.01,.93,1.08,.98][variant]
    pivot = [.34,.46,.29,.40][variant]
    t = clock(length)
    # The smooth low component is a leaf moving through the air.
    w = grain(t,230,790)*(.72+.18*drift(t,.018))
    env = np.interp(t/length,[0,.08,pivot,.66,.98],[.14,.46,1,.26,0])
    s.add(at,w*env*edges(t,.002,.028),amp*.41,pan,.09)
    s.add(at,fold(length*.48,speed),amp*.66,pan-.09,.10)
    s.add(at+length*pivot,fold(length*(.96-pivot),speed*.84),amp,pan+.09,.09)
    s.add(at+length*.69,fold(length*.29,speed*1.14,.35),amp*.36,pan+.12,.08)
    s.add(at+length*(pivot+.03),struck(580*speed,.066,[1,1.66,2.7,5.2],
          [1,.75,.52,.35],.009,.001,-.12),amp*.59,pan,.10)
    # Two or three louder creases break at the hinge, in quick succession.
    for i in range(2+variant%2):
        crack = struck(rand(1080,2110),.031,[1,1.37,1.89,2.47],
                       [1,.91,.77,.49],.0038,.00045,.13,.082)
        s.add(at+length*pivot+.015*i+rand(-.007,.007),crack,amp*.67,pan,.07)


def wood(s, at, f, vol, length=.115, pan=0, bend=-.04):
    body = struck(f,length,[1,1.59,2.32,3.72,5.06,7.61],
                  [1,.66,.43,.35,.31,.12],length*.194,.0012,bend,.018)
    t = clock(length)
    body += (.51*grain(t,690,2400)+.14*grain(t,2700,4900))*np.exp(-164*t)*edges(t,.00065,.004)
    s.add(at,body,vol,pan,.16)


def soil(s, at, length, vol, pan=0):
    t = clock(length)
    a = grain(t,175,670)+.51*grain(t,770,1800)
    a *= edges(t,.002,.015)*np.exp(-4*t/length)
    s.add(at,a,vol,pan,.09)
    s.add(at,fold(length,.58,.54),vol*.61,pan-.08,.09)


def puff(s, at, length, vol, inhale=False):
    t = clock(length)
    u = t/length
    contour = np.interp(u,[0,.12,.44,.80,1], [0,.35,.69,1,0] if inhale else [0,1,.63,.27,0])
    hiss = grain(t,400,1520)+.37*grain(t,1800,4400)
    q = u if inhale else 1-u
    nose = (1-q)*grain(t,630,930,6) + q*grain(t,1130,1660,6)
    s.add(at,(hiss+.92*nose)*contour*(1+.12*drift(t,.009))*edges(t,.006,.008),vol,.04,.17)


def voice(s, at, length, points, vol, breath=.11):
    """A small rounded animal voice, with noisy air through a changing vowel."""
    t = clock(length)
    u = t/length
    f = np.interp(u,*zip(*points))
    f *= 1+.005*drift(t,.008)+.010*np.sin(TAU*7.6*t)
    p = phase(f)
    v = np.zeros_like(t)
    open_mouth = np.sin(np.pi*u)**.7
    for k in range(1,12):
        a = .45/k**1.35
        a += .57*np.exp(-((k*f-555-310*open_mouth)/320)**2)
        a += .21*np.exp(-((k*f-1610)/345)**2)
        a += .065*np.exp(-((k*f-3100)/500)**2)
        v += a*np.sin(k*p+.27*k)/np.sqrt(k)
    v += breath*grain(t,490,2470)*(.8+.34*np.sin(p))
    v *= (1+.077*drift(t,.011))*(1-.54*u)*edges(t,.013,length*.44)
    s.add(at,v,vol,-.04,.22)


def effect(name):
    if name=='tap':
        s = Stage(.12)
        wood(s,0,740,.93,.088,.01)
        # The edge of the shell adds a short tick above the music.
        s.add(.001,struck(2150,.039,[1,1.4,2.32],[1,.49,.23],
              .008,.00085,.028),.56,.06,.08)
        wood(s,.017,446,.31,.077,-.08)
    elif name=='nope':
        s = Stage(.25)
        # A short, closed-mouth "mm-mm" with two separate stress peaks.
        wood(s,0,468,.23,.068)
        voice(s,0,.10,[(0,400),(.38,454),(1,412)],.84,.056)
        voice(s,.108,.133,[(0,360),(.27,347),(.84,296),(1,301)],.76,.065)
    elif name.startswith('leaf'):
        k = int(name[-1])-1
        dur = [.247,.264,.238,.255][k]
        s = Stage(dur)
        leaf(s,0,dur,1,rand(-.12,.12),k)
    elif name=='sweep':
        s = Stage(.62)
        for k,at in enumerate([0,.051,.085,.132,.188,.225,.268,.318,.384]):
            leaf(s,at,rand(.165,.235),.40+.20*np.sin(k*.42),-.65+.16*k,k%4)
        t = clock(.58)
        air = grain(t,220,840)*(1-t/.58)+grain(t,960,3150)*t/.58
        s.add(0,air*edges(t,.18,.31),.55,0,.13)
        for j,n in enumerate(['D4','A4','B4','E5']):
            note(s,.056+.096*j,'nut',n,.24,.57,-.42+.28*j,.21)
    elif name.startswith('pick'):
        s = Stage(.45)
        alt = name=='pick2'
        dt = .112 if alt else .097
        # The cap comes free with a rubbery pop and lands in woven willow.
        soil(s,0,.085,.27)
        s.add(.003,struck(402 if alt else 393,.12,[1,2.05,3.21,4.4],
              [1,.47,.28,.12],.036,.003,-.36),.83,.09)
        wood(s,dt,565 if alt else 594,.5,.092,-.12)
        s.add(dt,fold(.12,.72,.43),.17,-.08,.12)
        note(s,.026,'nut','D5',.18,.66,.04)
        # A stopped string leaves space for the next transposed pickup.
        pluck = string('wire',pitch('A5'),.145,1.02)
        s.add(dt+.019,pluck*np.exp(-np.arange(len(pluck))/(.174*SR)),.51,-.04,.17)
    elif name.startswith('sign'):
        s = Stage(.20)
        alt = name=='sign2'
        dt = .055 if alt else .047
        wood(s,0,912 if alt else 865,.61,.060,.09)
        soil(s,dt-.017,.148,.51)
        wood(s,dt,352 if alt else 372,1.17,.133,-.05,-.13)
        wood(s,dt+.028,622,.30,.068,.10)
        # A little flex in the top of the post after the stake stops.
        s.add(dt+.002,struck(676 if alt else 638,.127,[1,2.57,4.8],
              [1,.39,.13],.034,.002,.067),.48,.06,.10)
    elif name=='unsign':
        s = Stage(.18)
        soil(s,0,.14,.52)
        t = clock(.116)
        p = phase((304+395*(t/.116)**2)*(1+.053*drift(t,.006)))
        friction = (np.sin(p)+.51*np.sin(2.09*p)+.30*grain(t,750,1900))
        friction *= np.clip(.86+.47*drift(t,.005),.09,1.25)
        s.add(.006,edges(t,.017,.022)*friction,.54,.02,.16)
        wood(s,.106,876,.71,.067)
    elif name=='ouch':
        s = Stage(.60)
        wood(s,0,261,.72,.168,-.09)
        soil(s,.004,.21,.28)
        voice(s,.022,.368,[(0,530),(.14,669),(.27,618),(.60,419),(.91,314),(1,302)],1.12,.14)
        s.add(.208,fold(.279,.83),.236,.15,.12)
        wood(s,.326,197,.54,.224,.07,-.18)
        puff(s,.37,.20,.074)
    elif name=='hint':
        s = Stage(.80)
        puff(s,0,.118,.25,True)
        puff(s,.145,.102,.31,True)
        for at,n,v in [(.26,'F#5',.69),(.34,'A5',.66),(.426,'E6',.79)]:
            note(s,at,'glass',n,.78-at,v,(at-.34)*2)
        note(s,.415,'gut','E5',.22,.40)
    elif name=='star':
        s = Stage(.70)
        note(s,0,'glass','A5',.66,.98)
        note(s,.061,'glass','E6',.59,.70)
        note(s,.101,'glass','A6',.48,.39)
        note(s,0,'wire','A4',.34,.44)
        for _ in range(7):
            s.add(rand(.055,.24),mallet(rand(2650,4360),.19,True),.034,rand(-.74,.74),.36)
    elif name=='win':
        s = Stage(2.4)
        # The opening figure in miniature, with a different last step.
        for at,n,d in [(0,'F#4',.27),(.285,'E4',.105),(.402,'D4',.109),
                       (.525,'A4',.19),(.752,'B4',.26),(1.08,'D5',.76)]:
            note(s,at,'pipe',n,d,.82,.09)
            note(s,at,'nut',n,.46,.83,-.13)
        for at,low,notes in [(0,'D2','A3 D4 F#4'),(.53,'G2','D3 B3 E4'),
                             (.81,'A2','G3 C#4 E4'),(1.075,'D2','A3 D4 F#4 A4 B4 D5')]:
            note(s,at,'bass',low,.55,.62)
            for i,n in enumerate(notes.split()):
                note(s,at+.032*i,'gut',n,.69,.47,-.35+.126*i)
        for i,n in enumerate(('F#5','A5','D6')):
            note(s,1.21+.105*i,'glass',n,.87,.54,-.39+.38*i)
    elif name=='lose':
        s = Stage(1.80)
        note(s,0,'felt','B3',.6,.54)
        note(s,0,'bass','B2',.83,.32)
        note(s,.296,'felt','A3',.65,.46)
        voice(s,.081,.75,[(0,361),(.13,423),(.47,320),(.74,261),(1,223)],.64,.25)
        puff(s,.25,.74,.148)
        note(s,.68,'felt','F#3',.71,.52)
        note(s,.695,'gut','D4',.56,.40)
        note(s,1.044,'wire','E4',.44,.41)
        note(s,1.27,'gut','F#4',.37,.42)
    else:
        raise KeyError(name)
    y = s.mix()
    y *= edges(np.arange(len(y))/SR,.0008,min(len(y)/SR*.21,.23))[:,None]
    return y


# BS.1770 K weighting at 44.1 kHz, evaluated on the unit circle.
def weighted(x, loop=False):
    n = len(x) if loop else len(x)+frames(.08)
    z = np.exp(-1j*TAU*np.fft.rfftfreq(n))
    h = (1.53084123-2.65098*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    return sum(np.fft.irfft(np.fft.rfft(ch,n)*h,n)[:len(x)]**2 for ch in x.T)


def loudness(x, music):
    power = weighted(x, music)
    if music:
        return 10*np.log10(power.mean())-.691
    # Integrated gates are ambiguous on very short events. Use the loudest
    # 100 ms for the relative strength of a gesture, including both channels.
    cs = np.r_[0,np.cumsum(power)]
    k = frames(.10)
    return 10*np.log10((cs[k:]-cs[:-k]).max()/k)-.691


TARGET = dict(tap=-22.9,nope=-19.8,leaf1=-23,leaf2=-23,leaf3=-23,leaf4=-23,
              sweep=-18.4,pick1=-19.1,pick2=-19.1,sign1=-20.6,sign2=-20.6,
              unsign=-20.6,ouch=-15.6,hint=-17.2,star=-16.9,win=-14.7,lose=-15.4)


def leave_headroom(x):
    # Ride the few loudest attacks instead of reshaping their waveforms.
    # Both channels use one gain. Wrap lookahead and release across the loop.
    block = SR//100
    peaks = np.max(np.abs(x).reshape(-1,block,2),axis=(1,2))
    dip = np.maximum(0, 1-.54/np.maximum(peaks,1e-9))
    reduction = np.maximum(dip,np.roll(dip,1))
    for direction,steps in [(-1,2),(1,8)]:
        for j in range(1,steps):
            weight = .5+.5*np.cos(np.pi*j/steps)
            reduction = np.maximum(reduction,weight*np.roll(dip,direction*j+(direction>0)))
    nodes = np.r_[reduction,reduction[0]]
    gain = 1-np.interp(np.arange(len(x)),np.arange(len(nodes))*block,nodes)
    x *= gain[:,None]


def save(folder, name, x, target):
    x *= 10**((target-loudness(x,name=='forest'))/20)
    if name=='forest':
        leave_headroom(x)
        x *= 10**((target-loudness(x,True))/20)
    # Reserve a continuous safety knee for unusually high crests.
    a = np.abs(x)
    high = a > .60
    x[high] = np.sign(x[high]) * (.60 + .19*np.tanh((a[high]-.60)/.19))
    # Triangular dither, keeping the extreme endpoints of one-shots silent.
    x *= 32768
    x += rng.random(x.shape)-rng.random(x.shape)
    if name != 'forest':
        x[[0,-1]] = 0
    with wave.open(str(folder/(name+'.wav')), 'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(np.rint(x).astype('<i2').tobytes())


def main(folder):
    global rng
    folder.mkdir(parents=True,exist_ok=True)
    rng = np.random.default_rng(SEED)
    save(folder,'forest',forest(),-18.)
    for i,(name,level) in enumerate(TARGET.items()):
        rng = np.random.default_rng(SEED+1+i)
        save(folder,name,effect(name),level)
    meta = {'forest':dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LOOP)}
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
