#!/opt/homebrew/bin/python3
"""Paper Boats. All synthesis, score, mixing and mastering in one file."""
import sys
import json
import time
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = np.pi * 2
sin, exp = np.sin, np.exp
rng = np.random.default_rng(206431)
U = rng.uniform
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")


def clock(length):
    return np.arange(round(length * SR)) / SR


def db(x):
    return 10 ** (x / 20)


def ramp(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])


def edge(t, attack=.001, release=.012):
    return ramp(t / attack) * ramp((t[-1] - t) / release)


def phase(freq):
    return TAU / SR * np.cumsum(freq)


def noise(t, lo, hi, peaks=()):
    """Band-limited turbulence, optionally coloured by a list of resonances."""
    n = len(t)
    f = np.fft.rfftfreq(n, 1 / SR)
    w = 1 / np.sqrt((1 + (lo / (f + .1)) ** 6) * (1 + (f / hi) ** 8))
    for center, width, gain in peaks:
        w *= 1 + gain / (1 + ((f - center) / width) ** 2)
    w[0] = 0
    y = np.fft.irfft(w * np.fft.rfft(rng.standard_normal(n)), n)
    return y / (np.std(y) + 1e-9)


def drift(t, speed):
    n = int(t[-1] * speed) + 2
    return np.interp(t * speed, np.arange(n), rng.standard_normal(n))


def stereo(a, pan):
    theta = (np.clip(pan, -1, 1) + 1) * (np.pi / 4)
    return np.column_stack((a * np.cos(theta), a * sin(theta)))


class Bus:
    def __init__(self, sec, loop=False):
        self.x = np.zeros((round(sec * SR), 2))
        self.loop = loop

    def put(self, start, y, level=1, pan=0):
        a = stereo(y * level, pan) if y.ndim == 1 else y * level
        pos = round(start * SR)
        n = len(self.x)
        if self.loop:
            pos %= n
            if pos + len(a) > n:
                self.x[:len(a) + pos - n] += a[n - pos:]
        if pos < n:
            self.x[max(0, pos):pos + len(a)] += a[max(0, -pos):n - pos]

    def room(self, wet, decay=.68, echo=0):
        """Early reflections plus a diffusing stereo tail. Fold the delay lines too."""
        n = len(self.x)
        t = clock(decay * 1.22)
        for ch in (0, 1):
            impulse = noise(t, 220, 4400) * exp(-6.9 * t / decay) * ramp((t-.014)/.05)
            impulse *= .66 / np.linalg.norm(impulse)
            for when, power in zip([.013, .021, .033, .041, .052, .068, .086],
                                   [.34, -.25, .24, .22, -.16, .14, -.12]):
                impulse[int((when + U(-.003, .003)) * SR)] += power
            if echo:
                impulse[round((echo + ch * .008) * SR)] += .48
            m = 1 << (n + len(t) - 1).bit_length()
            source = self.x[:, ch] * .55 + self.x[:, 1-ch] * .45
            tail = np.fft.irfft(np.fft.rfft(source, m) * np.fft.rfft(impulse, m))
            self.x[:, ch] += wet * tail[:n]
            if self.loop:
                self.x[:len(t), ch] += wet * tail[n:n + len(t)]


# Chamber ensemble. The score uses D major by default. An extra '-' lowers
# that letter by a semitone (c- is C natural), '+' raises it.
def midi(s):
    if not isinstance(s, str):
        return s
    return 12*(int(s[-1])+1) + dict(c=1,d=2,e=4,f=6,g=7,a=9,b=11)[s[0]] + s.count('+') - s.count('-')


def hz(note):
    return 440 * 2 ** ((midi(note) - 69) / 12)


def mallet(f, dur, kind):
    # Ratio, strength and time constant of each vibrating mode.
    modes = {
        'wood': [(1,1,.124),(2.01,.13,.076),(3.97,.36,.046),(9.2,.12,.022),(15,.055,.014)],
        'tine': [(1,.92,.36),(2,.19,.21),(3.02,.10,.075),(5.87,.18,.08),(9.16,.08,.028)],
        'glass': [(1,1,.46),(2.002,.24,.37),(2.71,.29,.13),(4.12,.12,.09),(6.86,.1,.045)],
        'key': [(1,.78,.57),(2.001,.47,.35),(3.008,.18,.19),(4.02,.135,.13),(5.04,.08,.06),(7.07,.055,.046)]
    }[kind]
    t = clock(dur + (.12 if kind == 'wood' else .32))
    y = 0
    for r, a, d in modes:
        if f*r < 16500:
            y += sin(TAU*f*r*t + U(-.3, .3)) * a * exp(-t / (d*(530/f)**.32))
    if kind in ('key', 'glass'):
        y += .32 * sin(TAU*(f*1.0007+.48)*t) * exp(-2.1*t)
    y += .12*noise(t, 400, 4900)*exp(-t/.006)
    return y * edge(t, .0016, .028) * exp(-np.maximum(0,t-dur)*15)


def pluck(f, dur, bass=False, muted=False):
    """A lossy string with moving pick position, bridge modes and finger release."""
    t = clock(dur + (.092 if muted else .22))
    pick = U(.14,.27)
    body = ((118,37),(245,59),(460,110)) if bass else ((220,55),(410,75),(820,160))
    y = 0
    p = TAU*f*(t + .00019*(1-exp(-t/.028)) + U(-.00009,.00009)*sin(15*t))
    for k in range(1, 17 if bass else 11):
        freq = k*f
        g = .68 + sum(.54/(1+((freq-c)/w)**2) for c,w in body)
        amp = sin(k*np.pi*pick)*g/k**(1.14 if bass else 1.29)
        life = (.38 if bass else .52)/(1+.17*k+.035*k*k)
        y += amp*exp(-t/life)*sin(p*k*(1+.000033*k*k)+U(-.15,.15))
    y += noise(t, 450, 1600 if bass else 5100)*(.092 if muted else .045)*exp(-t/.01)
    y += .035*noise(t, 240, 1300)*exp(-abs(t-dur)/.009)
    return y * edge(t, .0027, .022)*exp(-np.maximum(0,t-dur)*(65 if muted else 23))


def wind(f, dur, kind, scoop=0):
    """Voiced air jet or reed, with tongue, pitch sag and delayed vibrato."""
    t = clock(dur + .115)
    reed = kind == 'reed'
    vib = sin(TAU*U(4.85,6.1)*t+U(0,6)) * ramp((t-.042)/.24)
    cent = (6.8*vib + drift(t,24)*1.65 + U(-3,3) + (scoop-24)*exp(-t/.022)
            - 16*ramp((t-dur)/.09))
    p = phase(f * 2 ** (cent/1200))
    puff = noise(t, 670, 7200, [(f*2,260,3),(3100,500,1.4)])
    p += .009*puff
    tone = sin(p)
    harmonics = [.135,.61,.10,.28,.065,.105,.043,.047] if reed else [.31,.119,.06,.022,.017]
    bright = .77 + .43*exp(-t/.062) + .12*vib + .063*drift(t,18)
    for i, v in enumerate(harmonics, 2):
        tone += v * bright * sin(i*p + .61*i) / (1 + (i*f/3600)**3)
    y = tone + puff * (.016 if reed else .044) + puff*.13*exp(-t/.019)
    env = (.82+.21*exp(-t/.115)+.048*vib+.032*drift(t,17)) * edge(t,U(.013,.03),.05)
    return y * env * exp(-np.maximum(t-dur,0)*32)


def bow(f, dur):
    t = clock(dur+.24)
    y = 0
    for detune in (-.004, .003):
        p = phase(f*(1+detune+.003*sin(t*TAU*U(4,6)+U(0,6))+.0013*drift(t,14)))
        y += sum(sin(k*p+U(0,6))/k**1.27 for k in range(1,8))
    return y*.59*edge(t,.13,.24)*(.74+.23*sin(t*3)+.034*drift(t,9))


def instrument(kind, key, dur):
    f = hz(key)*U(.999,1.001)
    if kind in ('bass','uke','guitar'):
        return pluck(f,dur,kind=='bass',kind=='uke')
    if kind in ('flute','reed'):
        return wind(f,dur,kind)
    if kind == 'bow':
        return bow(f,dur)
    return mallet(f,dur,kind)


def drum(kind):
    if kind == 'kick':
        t = clock(.31)
        p = TAU*(80*t+2.8*(1-exp(-t/.023)))
        y = (.88*sin(p)+.31*sin(2*p)+.21*sin(3.06*p))*exp(-t/.074)
        y += .26*noise(t, 320, 2400)*exp(-t/.009)
    elif kind in ('snare','brush'):
        t = clock(.23)
        y = noise(t, 490, 6900, [(2030,500,.6)])*exp(-t/.048)*.48
        if kind == 'snare':
            y += (.56*sin(1320*t+2*(1-exp(-87*t)))+.28*sin(2744*t))*exp(-t/.049)
            y += noise(t, 700,3900)*.37*exp(-abs(t-.016)/.009)
        else:
            y *= ramp(t/.038)*2
    elif kind == 'rim':
        t = clock(.106)
        y = (sin(5950*t)+.57*sin(9455*t)+.34*sin(15700*t)+noise(t,710,6000)*.53)*exp(-t/.014)
    elif kind in ('seed','wash'):
        t = clock(.116 if kind=='seed' else .84)
        y = noise(t,5100,12700)*(.55+.18*drift(t,270))*exp(-t/(t[-1]*.27))
        y *= ramp(t/(.011 if kind=='seed' else .004))
    else:
        t = clock(.22)
        p = TAU*float(kind)*(t+.003*(1-exp(-t/.027)))
        y = (sin(p)+.42*sin(1.54*p)+.22*sin(2.2*p)+noise(t,320,3100)*.17)*exp(-t/.062)
    return y * edge(t,.0008,.014)

# Bass followed by the four upper voices. Slashes in the chart split a bar.
CHORDS = {
    'D': 'd2 f3 a3 d4 e4', 'D6':'d2 a3 b3 d4 f4', 'Df':'f2 a3 d4 e4 a4',
    'Ac':'c2 a3 b3 c4 e4', 'A':'a2 g3 a3 c4 e4', 'As':'a2 g3 b3 d4 e4',
    'D7':'a2 f3 a3 c-4 d4', 'Bm':'b2 f3 a3 d4 f4', 'BmA':'a2 f3 b3 d4 f4',
    'G':'g2 g3 b3 d4 a4', 'G6':'g2 g3 b3 d4 e4', 'Gm':'g2 g3 b-3 d4 e4',
    'Em':'e2 g3 b3 d4 f4', 'B7':'b2 a3 b3 d+4 f4', 'Fm':'f2 a3 c4 e4 f4',
    'F7':'f2 a+3 c4 e4 f4', 'E7':'e2 g+3 b3 d4 e4', 'Da':'a2 f3 a3 d4 f4',
    'GmB':'b-2 g3 b-3 d4 g4', 'C':'c-2 g3 b3 c-4 e4'
}
# One token is pitch/octave followed by its time in sixteenths. Underscore rests.
A = [
    ('D6','d53 f51 a54 _2 a52 f52 e52'),
    ('Ac','c53 e51 b46 _2 a42 c52'),
    ('Bm','d53 f51 a53 f51 b54 a52 f52'),
    ('D7','e52 d54 c-52 _4 a42 b42'),
    ('G6','d53 b41 g44 _2 g42 a42 b42'),
    ('Gm','e53 d51 b-44 g44 a42 b-42'),
    ('Df/B7','a42 d52 f54 f52 d+52 b42 a42'),
    ('Em/A','g43 b41 d52 e56 _2 a42')
]
ANSWER = [
    ('D','d53 f51 a54 _2 b52 a52 e52'),
    ('Ac','f52 e51 c51 b46 _2 a42 c52'),
    ('Bm','d53 f51 a52 f52 b53 a51 f52 d52'),
    ('D7','e52 d54 c-52 _4 c-52 d52'),
    ('G','b45 d51 e52 g54 f52 d52'),
    ('GmB','f52 e54 d52 b-44 g42 b-42'),
    ('Da/A','a43 d51 f52 a52 g52 e52 c52 a42'),
    ('D6','d510 _6')
]
CHASE = [
    ('Bm','b43 c51 d52 f52 _2 f52 e52 d52'),
    ('F7','c53 a+41 f46 _2 f42 a+42'),
    ('BmA','b42 d52 f52 b54 a52 f52 d52'),
    ('E7','e56 b42 _4 b42 e52'),
    ('G','g54 f52 e52 d53 b41 g42 a42'),
    ('Df','f44 a42 d52 f54 e52 d52'),
    ('Em','g43 b41 d52 g52 f52 e52 d52 b42'),
    ('As/A','a46 d52 c54 _4')
]
SUN = [
    ('G','b48 a42 b42 d54'),
    ('Fm','a410 _6'),
    ('Em','g43 a41 b44 f54 e54'),
    ('D6','d510 _2 a42 d52'),
    ('G','g56 f52 e54 b44'),
    ('Gm','g44 b-44 d56 e52'),
    ('Da','f54 a54 b52 a52 f52 d52'),
    ('As/A','e56 d52 c54 a42 c52')
]
CODA = [('Em','_2 b42 d52 g54 e52 d52 b42'),
        ('As/A','a44 _2 d52 c54 a43 c51')]


def read(line):
    beat = 0
    for token in line.split():
        i = token.index(next(c for c in token if c.isdigit())) + 1 if token[0]!='_' else 1
        ticks = int(token[i:])
        if i > 1:
            yield beat, token[:i], ticks
        beat += ticks
    assert beat == 16, line


def birds(b, start, pan, scale=1):
    for pos, length, freqs in [(0,.127,[1700,2690,2360]),(.17,.076,[2220,1950,1710]),
                               (.295,.163,[1980,2680,3150])]:
        t = clock(length)
        p = phase(scale*(np.interp(t,[0,length*.68,length],freqs)+35*sin(145*t)))
        b.put(start+pos,(sin(p)+.128*sin(2*p))*edge(t,.026,.047),.028*U(.65,1),pan)


def music(fast):
    score = A+ANSWER+CHASE+SUN+A[:4]+ANSWER[4:]+CODA if fast else A+ANSWER
    bpm = 144 if fast else 84
    beat = 60/bpm
    sec = len(score)*4*beat
    b = Bus(sec,True)
    for bar, (changes, line) in enumerate(score):
        air = fast and 24 <= bar < 30
        last = fast and 32 <= bar < 40
        chase = fast and 16 <= bar < 24
        build = fast and bar in (30,31)
        lift = bar%8 == 7 or bar==41
        # A lilt in the eighths, a smaller inequality in pairs of sixteenths.
        def at(step):
            swing = (.036 if fast else .064) * (1 - abs(step%4-2)/2)
            return (bar*4+step*.25+swing)*beat

        def note(step, kind, key, ticks, gain, pan=0, delay=0, gate=.91):
            pos = at(step)+delay+U(-.006,.006)
            length = (at(step+ticks)-at(step))*gate
            b.put(pos,instrument(kind,key,length),gain*U(.94,1.055),pan)

        def hit(step, kind, gain, pan=0):
            b.put(at(step)+U(-.005,.005),drum(kind),gain*U(.9,1.08),pan)

        # The second crew answers on reed. The last lap gathers both voices.
        solo = 'reed' if (fast and (8<=bar<12 or chase)) or (not fast and 8<=bar<12) else 'flute'
        for j,(s,k,d) in enumerate(read(line)):
            key = midi(k) - 12*(solo=='reed')
            a = (.35 if fast else .31) * (1 if j==0 else .92 if d>1 else .77)
            # Ease off on high notes. Let short pickups speak above the upstrokes.
            a *= (1.13 if d == 1 else 1) * (1 - .019*max(0,key-76))
            gate = .72 if (d <= 2 and fast) or (s==4 and d==4) else .89
            note(s,solo,key,d,a,-.075 if solo=='flute' else .09,-.012,gate)
            if last or (fast and bar < 8) or (not fast and bar%4==0):
                note(s,'wood' if fast else 'tine',midi(k)-12 if fast else k,d,.265 if fast else .12,.29,.008)
            if (s==4 or d>=5) and (last or bar in (2,9,12,14,22,26,30)):
                note(s,'glass',midi(k)+12,3,.073,-.34,.016)
            if last and (d>=3 or j==0):
                note(s,'reed',key-12,d,.154,.18,-.021,.77)

        # A quiet pickup into the next phrase, and a lower, contrary-moving
        # line for the last eight. The high notes keep their own space.
        if last:
            counter = ['f4 a4 b4', 'a4 e4 c4', 'b3 d4 f4', 'f4 e4 d4',
                       'g4 d4 b3','d4 e4 g4','f4 e4 c4','a3 b3 d4'][bar-32]
            for step,key in zip([0,6,10],counter.split()):
                note(step,'guitar',key,5,.24,.48,.012)
        if not fast and bar in (3,7,11,15):
            pair = {3:['f4','a4'],7:['c4','e4'],11:['d4','f4'],15:['e4','a4']}[bar]
            for step,key in zip([13,15],pair):
                note(step,'wood',key,1.5,.124,.23)
        # A little reply in the gap left by the held note.
        replies = {1:'e4 a4 b4 c5',3:'a3 c-4 d4 f4',7:'e4 g4 a4 c5',
                   9:'e5 c5 b4 a4',11:'f4 a4 c-5 a4',15:'a4 f4 e4 d4',
                   17:'a+4 c5 e5 f5',19:'g+4 b4 d5 b4',23:'e5 c5 a4 f4',
                   25:'c5 e5 f5 a5',27:'f5 e5 d5 a4',33:'e4 a4 b4 c5',
                   35:'a3 c-4 d4 f4',39:'d4 f4 a4 d5'}
        if bar in replies:
            for i,key in enumerate(replies[bar].split()):
                note(8+2*i,'wood' if fast and not air else 'tine',key,2.8,.227 if fast else .145,-.38,.009)
        groups = changes.split('/')
        width = 16//len(groups)
        for gidx,chord in enumerate(groups):
            s = gidx*width
            root,*upper = map(midi,CHORDS[chord].split())
            # A walking lead-in to the next root on the last offbeat.
            nxt = groups[1] if len(groups)==2 and gidx==0 else score[(bar+1)%len(score)][0].split('/')[0]
            dest = midi(CHORDS[nxt].split()[0])
            fifth = root+7 if root<41 else root-5
            if chord in ('Df','Ac','D7','BmA','Da','GmB'):
                fifth = upper[1]-12
            walking = fast and not air and (bar%2 or chase or last)
            note(s,'bass',root,8 if air or not fast else 5.7,.73 if fast else .58,-.035)
            if width==16:
                note(s+8,'bass',fifth if not air else root+12,4.5 if walking else 6,.55,-.02)
                if walking:
                    note(s+14,'bass',dest+(1 if dest<root else -1),1.9,.44,-.02)
                elif fast and not air:
                    note(s+6,'bass',root+12,1.65,.37,-.02)

            if not fast or air:
                pattern = [0,2,1,3,1,2,3,2] if bar%2==0 else [0,1,3,2,1,3,2,1]
                for i in range(width//2):
                    note(s+i*2,'guitar',upper[pattern[i]],5.8,[.34,.19,.21,.28][i%4],-.33,.011)
                for i,key in enumerate(upper):
                    note(s,'key',key-12 if i==0 else key,width*.79,.106,.29,.011*i)
            else:
                strums = [(2,.235),(6,.18),(10,.245),(13,.13),(14,.185)]
                if chase:
                    strums = [(0,.185),(3,.225),(6,.22),(10,.24),(14,.19)]
                if lift:
                    strums = [(2,.21),(6,.20),(8,.23),(11,.17)]
                for pos,level in strums:
                    if s<=pos<s+width:
                        for i,key in enumerate(upper if pos%4==2 else upper[::-1]):
                            note(pos,'uke',key,1.21 if pos%4==2 else .76,level,-.41,.005*i)
                for i,key in enumerate(upper):
                    note(s,'key',key,width*.58,.114,.37,.008*i)
                for pos in range(s,s+width,4):
                    note(pos,'wood',upper[(pos//4+bar)%4],2,.188,.44,.008)
            if (not fast and 8<=bar<15) or air or build or last or chase:
                for i,key in enumerate(upper[1:]):
                    note(s,'bow',key,width,.061 if last or build else .049,[-.5,.14,.52][i],-.047,1.01)

        if fast and not air:
            for step in ([0,6,8,14] if last or chase else [0,6,10] if bar%2 else [0,8]):
                hit(step,'kick',.62 if step%8==0 else .445)
            for step in [4,12]:
                hit(step,'snare',.393 if last else .35,.08)
                hit(step+.09,'rim',.193,-.19)
            for i in range(8):
                hit(i*2,'seed',.169 if i%2 else .085,.39)
            if bar%2==0 or chase:
                hit(7,'rim',.123,-.48)
                hit(11,'rim',.095,-.38)
            if bar in (0,8,16,24,32,40):
                hit(0,'wash',.195,-.34)
            if lift or build:
                for i,pos in enumerate([10,12,13,14,15]):
                    hit(pos,[306,260,205,170,164][i],.177+i*.047, .34-i*.17)
                if build:
                    for i in range(8):
                        hit(2*i,'snare',.07+.02*i)
        elif air:
            hit(0,'kick',.36)
            hit(8,'brush',.215,.3)
            if bar==24:
                hit(0,'wash',.153,-.41)
        else:
            for i in range(8):
                hit(2*i,'seed',.078 if i%2 else .042,.47)
            if bar>=4:
                hit(0,'kick',.285)
                hit(10,'kick',.19)
                hit(4,'brush',.21,.24)
                hit(12,'brush',.18,.24)
                hit(12,'rim',.095,-.37)
            if bar%4==3:
                hit(14,317,.124,-.36)
                hit(15,245,.12,-.3)
    if not fast:
        for when,pan,rate in [(1.38,-.62,1),(10.53,.53,.87),(23.1,-.5,1.14),(42.44,.59,.95)]:
            birds(b,when,pan,rate)
        # Stream bed made from overlapping tapered stretches, including across zero.
        for pos in np.arange(0,sec,1.6):
            t = clock(3.2)
            pan = U(-.78,.78)
            y = noise(t,290,3300,[(1200,370,1.4)])*(1+.29*drift(t,6))
            b.put(pos,y*sin(np.pi*t/3.2)**2,.012,pan)
            for _ in range(32):
                b.put(pos+U(0,1.6),bubble(U(600,2450),U(.018,.053)),U(.007,.029),pan)
    # Lean back before the rapids. The reed, strings and drums climb together.
    if fast:
        bars = np.arange(len(b.x)) / (SR * 4 * beat)
        ride = curve(bars, 0,0, 15.7,0, 16,.3, 23.6,.3, 24.15,-2.7, 28,-2.4,
                     29.85,-2.1, 30,-1.2, 31.84,.05, 32,.87, 39.8,.87, 40,0, 42,0)
        b.x *= db(ride[:,None])
    b.room(.235 if fast else .305, .69 if fast else .92, .75*beat)
    save('stream' if fast else 'garden',b,-18)
    return dict(bpm=bpm,beats_per_bar=4,bars=len(score),seconds=sec)


def bubble(f, dur, bend=.29):
    t = clock(dur)
    p = phase(f*(1+bend*(1-exp(-3*t/dur))))
    return (sin(p)+.11*sin(2*p))*exp(-4.4*t/dur)*edge(t,.0012,.005)


# BS.1770 K weighting at 44.1 kHz. Convolve in blocks with overlap-save.
def loudness(x, loop):
    size = 32768
    z = np.exp(-1j*TAU*np.fft.rfftfreq(size))
    h = (1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967363*z+.98919903579*z*z)
    pad = 3072
    hop = SR//10
    n = max(hop*4, len(x)//hop*hop)
    y = np.zeros(n)
    xx = np.pad(x, ((pad,size),(0,0)), mode='wrap' if loop else 'constant')
    for i in range(0,n,size-pad):
        block = np.fft.irfft(h*np.fft.rfft(xx[i:i+size].T))[:,pad:]
        m = min(n-i,size-pad)
        y[i:i+m] = (block[:,:m]**2).sum(axis=0)
    e = np.convolve(y.reshape(-1,hop).mean(axis=1),np.ones(4)/4,'valid')
    if loop:
        e = e[e>1e-7]
        power = e[e>e.mean()*.1].mean()
    else:
        power = max(e)
    return 10*np.log10(power+1e-16)-.691


def protect(x, loop):
    # Link the two channels. Look ahead 6 ms, relax over 55 ms.
    step = 147
    pad = (-len(x))%step
    peaks = abs(np.pad(x, ((0,pad),(0,0)))).reshape(-1,step*2).max(axis=1)
    reduction = np.maximum(0,np.log((peaks+1e-9)/.734))
    env = np.zeros_like(peaks)
    for i in range(-3,18):
        env = np.maximum(env, np.roll(reduction,i) * min(1,(i+4)/3,(18-i)/16))
    gain = np.interp(np.arange(len(x)), np.arange(len(peaks))*step+step*.5,exp(-env))
    return x*gain[:,None]


def save(name, b, target):
    x = b.x
    if not b.loop:
        t = clock(len(x)/SR)
        x *= edge(t,.00065,min(.066,t[-1]*.13))[:,None]
    x *= db(target-loudness(x,b.loop))
    # Spread the crease energy over time so rapid contacts stay in the background.
    if name.startswith(('knock','pad','row')):
        knee = .149 if name.startswith('knock') else .189 if name.startswith('pad') else .185
        x = knee*np.tanh(x/knee)
    x = protect(x,b.loop)
    adjust = min(target-loudness(x,b.loop), 20*np.log10(.778/abs(x).max()))
    x *= db(adjust)
    q = np.round(x*32767 + rng.uniform(-.5,.5,x.shape) + rng.uniform(-.5,.5,x.shape))
    if not b.loop:
        q[0] = q[-1] = 0
    with wave.open(str(OUT/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,len(x),'NONE',''))
        w.writeframes(q.astype('<i2').tobytes())
    print(f'{name:9} {len(x)/SR:7.3f}s   peak {20*np.log10(abs(x).max()):5.1f}   gain recovery {adjust:.2f}',flush=True)


# Foley. A pressure wave, many small air cavities and a layer of aerated noise
# behave differently at the bow, under an oar, and at the bottom of a fall.
def spray(b, start, length, power, n, bottom, top, width=.45, decay=3.8):
    for _ in range(n):
        u = U(0,1)**1.45
        f = np.exp(U(np.log(bottom),np.log(top))) * (.84+.44*u)
        level = power*U(.46,1.18)*exp(-decay*u*.58)
        b.put(start+u*length,bubble(f,U(.021,.069)*(620/f)**.32,U(.14,.52)),
              level,U(-width,width))


def foam(b, start, dur, level, lo, hi, shape, width=.46):
    t = clock(dur)
    for side in (-1,1):
        a = noise(t,lo,hi,[(U(600,1350),300,.92),(U(2100,3300),520,.45)])
        a *= edge(t,.002,.019)*curve(t/dur,*shape)*np.maximum(.05,1+.25*drift(t,93))
        b.put(start,a,level*.68,width*side)


def paper(b, start, length, power, tune=1, pan=0):
    # A hollow flex, short broadband folds, and individual crease snaps.
    t = clock(length)
    pressure = noise(t,340,6900,[(670*tune,129,2.7),(1430*tune,245,2),(3620,590,1.3)])
    p = TAU*tune*(388*t+1.55*(1-exp(-t/.018)))
    a = pressure*.59*exp(-t/.033)+(.51*sin(p)+.31*sin(p*1.73))*exp(-t/.023)
    b.put(start,a*edge(t,.0011,.012),power,pan)
    for _ in range(round(length*154)):
        pos = U(0,1)**1.8
        t = clock(U(.002,.012))
        y = noise(t,1400,7900) * exp(-4*t/t[-1])*edge(t,.00032,.001)
        b.put(start+pos*length,y,power*U(.19,.84)*(1-pos),pan+U(-.18,.18))


def slide(start, end, dur, bright=.25, bend=.5):
    t = clock(dur)
    p = phase(start*(end/start)**ramp((t/dur)**bend))
    return (sin(p)+bright*sin(p*2)+.12*sin(p*3)+.051*noise(t,950,4100))*edge(t,.01,.041)


def short_fx():
    b = Bus(.12)
    b.put(0,mallet(1060,.041,'wood'),.69)
    b.put(.008,bubble(490,.085,.47),.51)
    paper(b,0,.053,.22)
    save('tap',b,-25.45)

    b = Bus(.35)
    b.put(0,drum('rim'),.4)
    b.put(0,mallet(hz('a4'),.17,'wood'),.9)
    b.put(.002,mallet(hz('a5'),.128,'glass'),.29)
    b.put(.02,slide(216,220,.19),.29)
    b.room(.18,.32)
    save('ready',b,-19)

    b = Bus(.9)
    for i,(s,n) in enumerate([(0,'d5'),(.074,'f5'),(.143,'a5')]):
        b.put(s,mallet(hz(n),.36,'glass'),.41,i*.18-.17)
        b.put(s,wind(hz(n)/2,.27+.06*i,'reed',-32),.48,i*.16-.16)
    b.put(0,drum('kick'),.81)
    b.put(.139,drum('wash'),.31)
    paper(b,0,.16,.34)
    spray(b,.078,.59,.217,95,280,2700,.72)
    foam(b,.07,.7,.216,340,6800,[0,.08,.2,1,.32,.68,.67,.22,1,0])
    b.room(.235,.54)
    save('go',b,-15.8)

    for i,base in enumerate([406,365,442,382],1):
        b = Bus(.3)
        foam(b,0,.25,.27,350,4300,[0,.16,.068,1,.21,.75,.48,.46,.73,.12,1,0],.25)
        foam(b,.019,.256,.21,122,890,[0,.07,.22,.92,.4,1,.88,.09,1,0],.24)
        b.put(.004,bubble(base,.089,.16),.36)
        spray(b,.006,.202,.153,39,base*.68,2100,.26,2.9)
        b.put(U(.118,.158),bubble(U(630,890),.081),.148,U(-.27,.27))
        save('row'+str(i),b,-24.95)

    for i,f in enumerate([229,201,245],1):
        b = Bus(.55)
        paper(b,0,.152,.47,U(.82,1.08))
        b.put(0,drum(f),.65)
        b.put(.008,drum(f*2.72),.67,-.14)
        # The stone rings briefly above a collapsing pitch and wet aftershock.
        t = clock(.32)
        y = sum(v*sin(TAU*f*r*t)*exp(-t/d) for v,r,d in
                [(.65,4.76,.069),(.58,6.33,.066),(.31,10.65,.036),(.12,14.8,.032)])
        b.put(.001,y*edge(t,.001,.023))
        b.put(.016,slide(f*2.17,f*.61,.213,.74,.56),.45)
        foam(b,.037,.415,.32,260,4850,[0,.23,.18,1,.5,.29,1,0])
        spray(b,.066,.38,.345,68,240,2010)
        b.room(.14,.36)
        save('bump'+str(i),b,-16.45)

    for i in range(1,3):
        b = Bus(1)
        t0 = U(.055,.096)
        foam(b,0,.32,.365,92,1200,[0,.23,.3,1,.53,.8,1,0])
        b.put(.008,slide(217,82,.175,.24,.46),.66)
        for j in range(5):
            b.put(U(.006,.051),bubble(U(110,270),.18,.32),.39,U(-.39,.39))
        foam(b,t0,.86,.41,390,7700,[0,.22,.13,1,.29,.71,.49,.45,.83,.094,1,0],.64)
        foam(b,t0+.088,.67,.2,170,2370,[0,0,.2,1,.48,.43,1,0])
        spray(b,.022,.65,.279,265,155,1640,.7,3.5)
        spray(b,.139,.79,.202,194,730,4120,.73,3)
        for j in range(4):
            b.put(U(.48,.875),bubble(U(440,1450),.098,.46),.19,U(-.6,.6))
        b.room(.126,.49)
        save('splash'+str(i),b,-16.45)

    b = Bus(1)
    # Passing through a narrow water chute. The noise brightens on approach.
    for i in range(9):
        t = clock(.31)
        x = i/8
        f = 440+4600*x*x
        y = noise(t,.34*f,1.6*f,[(f,.19*f,2.5)])
        b.put(i*.08,y*sin(np.pi*t/.31)**2,.21*(1-.5*x),.96*x-.48)
    b.put(0,bubble(346,.143),.39)
    b.put(.047,slide(240,887,.54,.19,.84),.265,-.13)
    b.put(.26,slide(492,1318,.45,.18,1.14),.124,.26)
    spray(b,.03,.81,.117,116,500,3400,.59,1.9)
    b.put(.51,mallet(hz('a5'),.26,'tine'),.24,.34)
    b.room(.166,.43)
    save('glide',b,-17.9)

    for i,f in enumerate([565,502],1):
        b = Bus(.4)
        # Leaf surface friction, then a rubbery second flex as the stem bends.
        for s,d,scale in [(0,.234,1),(.128,.237,.73)]:
            t = clock(d)
            p = phase(f*scale*(.66+.47*exp(-t/.071)+.028*drift(t,42)))
            y = noise(t,390,4660,[(1140,275,2.4)])*(.42+.16*drift(t,114))
            y += (.41*sin(p)+.17*sin(2*p)+.086*sin(3*p))*(.62+.35*sin(p*.091))
            b.put(s,edge(t,.006,.076)*exp(-t/.132)*y,scale,-.15 if s else .15)
        paper(b,0,.235,.32,.67)
        spray(b,.134,.181,.084,17,380,1120,.21)
        save('pad'+str(i),b,-21.2)

    for i,tune in enumerate([1,.91,1.087,.96],1):
        b = Bus(.25)
        paper(b,0,.142,.88,tune,-.09)
        paper(b,U(.032,.066),.143,.41,tune*1.28,.14)
        t = clock(.174)
        crinkle = noise(t,420,5300,[(850*tune,249,1.8)]) * (.58+.31*drift(t,156))
        b.put(.009,crinkle*edge(t,.008,.039)*exp(-t/.065),.38)
        save('knock'+str(i),b,-24.55)

    b = Bus(.9)
    paper(b,0,.254,.24,1.18)
    for i,(s,key) in enumerate([(0,'d5'),(.067,'a5'),(.144,'b5'),(.227,'f6'),(.338,'a6')]):
        b.put(s,mallet(hz(key),.37,'glass'),.48-i*.046,.23*(-1)**i)
    foam(b,0,.72,.071,2500,10400,[0,.07,.36,1,.49,.75,1,0],.62)
    b.room(.29,.64,.18)
    save('dry',b,-19.35)

    for sign in [1,-1]:
        b = Bus(.45)
        a,c = (hz('a4'),hz('f5')) if sign==1 else (hz('e5'),hz('b3'))
        b.put(0,mallet(a,.069,'wood'),.56,sign*-.21)
        b.put(.018,slide(a,c,.226,.26 if sign>0 else .52,1.35),.37)
        b.put(.146,mallet(c,.144,'tine' if sign>0 else 'wood'),.69,sign*.23)
        b.put(.16,bubble(c/2,.181,.026 if sign==1 else -.13),.41)
        b.room(.157,.32)
        save('up' if sign==1 else 'down',b,-19.85)


def voice(t, pitch, formants, grit):
    """Irregular vibrating membrane fed into moving resonances."""
    flow = noise(t,540,5900)
    p = phase(pitch*(1+grit*(.046*drift(t,142)+.009*flow)))
    y = 0
    for k in range(1,24):
        f = pitch*k
        a = .29/k**1.18
        for center, bw, gain in formants:
            a += gain / (1 + ((f-center)/bw)**2)
        y += a*sin(k*p+.29*sin(.7*k)+.014*k*grit*flow)/(1+.043*k)
    return y*(1+.087*grit*drift(t,97))+.058*flow


def ducks():
    for i,(base,length,peak) in enumerate([(292,.335,.29),(332,.314,.41),(276,.362,.22)],1):
        b = Bus(.4)
        t = clock(length)
        x = t/length
        bill = curve(x,0,0,.14,.94,.32,1,.55,.83,.8,.27,1,0)
        pitch = base*curve(x,0,.71,.11,1.12,peak,1.26,.51,1.01,.79,.78,1,.53)
        pitch *= 1+.025*sin(t*91)
        y = voice(t,pitch,[(618+390*bill,157,.93),(1390+208*bill,190,.82),
                           (2400+430*bill,330,.46),(3570,269,.31)],1.18)
        throat = 1 + .18*sin(phase(pitch*.48)) + .071*drift(t,61)
        env = curve(x,0,.14,.13,1,.37,.94,.59,.79,.81,.54,.95,.13,1,0)
        y = np.tanh(.96*y*throat)*edge(t,.006,.036)*env
        # Remove subsonic bias introduced by asymmetric reed saturation.
        f = np.fft.rfftfreq(len(y),1/SR)
        y = np.fft.irfft(np.fft.rfft(y)*ramp(f/125),len(y))
        b.put(0,y*edge(t,.004,.022))
        paper(b,0,.052,.093)
        b.room(.172,.38)
        save('quack'+str(i),b,-18.85)


def cheer(b):
    # Many unequal 'oo-ah!' arcs, scattered claps, and a whistle from the bank.
    for _ in range(20):
        dur = U(.37,1.15)
        t = clock(dur)
        x = t/dur
        peak = U(.26,.61)
        opening = curve(x,0,0,peak,.97,1,.34)
        f = U(216,557) * curve(x,0,.76,peak,1.45,.73,1.39,1,.92)
        a = voice(t,f,[(410+473*opening,172,.76),(1160+449*opening,270,.49),
                       (2700,360,.17)],.51)
        b.put(U(.22,1.45),a*edge(t,.085,.19),U(.048,.098),U(-.88,.88))
    for _ in range(76):
        s = U(.26,2.45)
        t = clock(.085)
        a = noise(t,810,7850,[(U(950,1800),300,2.7)])
        y = a*(exp(-t/.012)+.46*exp(-abs(t-.011)/.007)+.18*exp(-t/.029))
        b.put(s,y*edge(t,.0008,.016),U(.057,.172),U(-.91,.91))
    b.put(.786,slide(1190,2230,.285,.06,.82),.094,-.48)
    b.put(1.075,slide(2350,1650,.41,.05,1.35),.078,-.48)


def finish(won):
    b = Bus(3 if won else 2.2)
    if won:
        line = [(0,'d5',.18),(.211,'f5',.068),(.29,'a5',.28),(.695,'b5',.14),
                (.883,'a5',.16),(1.082,'f5',.13),(1.255,'g5',.134),(1.45,'a5',.129),
                (1.657,'d6',.637)]
        chords = [(0,'D6',.51),(.674,'G',.39),(1.071,'Df',.14),(1.25,'A',.32),(1.65,'D6',.78)]
        cheer(b)
        for j in range(7):
            b.put(1.22+j*.058,drum('snare'),.113+.029*j)
        b.put(1.65,drum('wash'),.45)
        birds(b,2.25,.56,.84)
    else:
        line = [(0,'b4',.098),(.146,'d5',.117),(.318,'b4',.091),(.465,'g4',.094),
                (.653,'a4',.151),(.874,'c5',.131),(1.07,'d5',.45)]
        chords = [(0,'G',.523),(.65,'A',.29),(1.064,'D6',.64)]
        b.put(1.43,mallet(hz('a5'),.38,'tine'),.187,.3)
        b.put(1.61,mallet(hz('b5'),.317,'tine'),.141,-.3)
    for pos,key,dur in line:
        b.put(pos,wind(hz(key)/2,dur,'reed',-24),.47 if won else .214,-.12)
        b.put(pos+.012,mallet(hz(key),dur,'tine'),.381,.22)
        if won:
            b.put(pos+.006,wind(hz(key),dur,'flute'),.341,.07)
        else:
            b.put(pos,mallet(hz(key),dur,'wood'),.556,-.17)
    for pos,chord,dur in chords:
        root,*notes = CHORDS[chord].split()
        b.put(pos,pluck(hz(root),dur,True),.86 if won else .64)
        b.put(pos,drum('kick'),.53 if won else .37)
        for j,key in enumerate(notes):
            b.put(pos+j*.009,pluck(hz(key),dur),.347,-.39)
            b.put(pos+.017,mallet(hz(key),dur,'key'),.16,.42)
    b.room(.295,.734)
    save('win' if won else 'end',b,-15.0 if won else -17.5)


if __name__ == '__main__':
    start = time.perf_counter()
    OUT.mkdir(exist_ok=True,parents=True)
    short_fx()
    ducks()
    finish(True)
    finish(False)
    # Keep performance variations stable across changes to the sound effects.
    rng = np.random.default_rng(93001)
    U = rng.uniform
    info = {'garden':music(False)}
    rng = np.random.default_rng(93002)
    U = rng.uniform
    info['stream'] = music(True)
    (OUT/'music.json').write_text(json.dumps(info, indent=2)+'\n')
    print('Render took %.2f seconds' % (time.perf_counter()-start))
