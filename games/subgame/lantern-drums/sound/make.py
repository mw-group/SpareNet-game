#!/opt/homebrew/bin/python3
"""Lantern Drums. All instruments, acoustic spaces and crowds are synthesized here."""
from pathlib import Path
import json
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 806372
rng = np.random.default_rng(SEED)
FFMPEG = '/opt/homebrew/bin/ffmpeg'
MUSIC = {'firstlight': dict(bpm=120, beatsPerBar=4, bars=38, seconds=76, loop=False),
         'evening': dict(bpm=80, beatsPerBar=4, bars=16, seconds=48, loop=True)}


def time(s):
    return np.arange(round(s*SR))/SR


def db(d):
    return 10**(d/20)


def hz(n):
    return 440*2**((n-69)/12)


def rms(x):
    return np.sqrt(np.mean(x*x))


def fade(t, attack, release):
    return (np.minimum(t/attack, 1)*np.minimum((t[-1]-t)/release, 1))**1.3


def air(t, lo, hi):
    """Smooth, band-limited turbulent noise, unit RMS."""
    n = 1 << (len(t)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/SR)
    spectrum = np.fft.rfft(rng.normal(size=n))
    window = (1-np.exp(-(f/lo)**4))*np.exp(-(f/hi)**2)
    y = np.fft.irfft(spectrum*window)[:len(t)]
    return y/rms(y)


def combine(y, x, start=0, amp=1, wrap=False):
    i = round(start*SR)
    if wrap:
        i %= len(y)
        if i+len(x) > len(y):
            y[:len(x)+i-len(y)] += x[len(y)-i:]*amp
    k = max(0, -i)
    n = min(len(x), len(y)-i)
    if n > k:
        y[i+k:i+n] += x[k:n]*amp


def stereo(x, pan=0):
    return x[:, None]*np.sqrt([1-pan, 1+pan])


def echo(x, length=.65, low=150, high=4200):
    """Two independent diffuse responses after the first reflections off the shops."""
    t = time(length)
    out = np.zeros((len(x)+len(t), 2))
    n = 131072
    stride = n-len(t)
    for c in range(2):
        h = air(t, low, high)*np.exp(-t*6/length)*np.minimum(t/.026, 1)
        h[t < .012] = 0
        h /= np.linalg.norm(h)
        for d, a in zip([.014, .023, .042, .071], [.49, -.38, .28, .24]):
            h[round((d+rng.uniform(0,.006))*SR)] += a
        spec = np.fft.rfft(h, n)
        for i in range(0, len(x), stride):
            a = np.fft.irfft(spec*np.fft.rfft(x[i:i+stride], n))
            block = out[i:i+n, c]
            block += a[:len(block)]
    return out


def modes(t, freq, ratios, gains, taus, bend=0, fall=.02, scatter=.001):
    # The membrane relaxes after impact. The higher modes die independently.
    clock = TAU*freq*(t + bend*fall*(1-np.exp(-t/fall)))
    y = np.zeros_like(t)
    for r, g, tau in zip(ratios, gains, taus):
        phase = rng.uniform(-.32, .32)
        y += g*np.sin(clock*r*rng.normal(1, scatter)+phase)*np.exp(-t/tau)
    return y


def drum(kind, v=1):
    center = kind == 'skin'
    t = time(.49 if center else .25)
    if center:
        # Opposite head and shell couple to the skin. The 180-370 Hz modes
        # carry its identity even when the fundamental is lost on a small speaker.
        y = modes(t, 91*v, [1, 1.52, 2.04, 2.66, 3.12, 4.06, 5.21, 7.8],
                  [1, .19, .68, .44, .39, .28, .16, .094],
                  [.076, .046, .073, .046, .057, .038, .023, .014], .31, .012)
        y += .21*air(t, 115, 650)*np.exp(-t/.031)
        y += .232*air(t, 520, 3600)*np.exp(-t/.009)
        y += modes(t, 650*v, [1, 1.6, 2.84], [.28, .2, .15], [.01, .008, .006])
    else:
        y = modes(t, 486*v, [1, 1.45, 2.35, 3.71, 4.52, 6.76],
                  [.48, .69, .91, .62, .3, .23], [.032, .022, .033, .015, .01, .006], .026, .004)
        y += modes(t, 183*v, [1, 1.65], [.26, .21], [.055, .029], .13, .009)
        y += air(t, 720, 4800)*(.33*np.exp(-t/.011)+.18*np.exp(-t/.003))
        y += .13*air(t, 350, 1350)*np.exp(-t/.025)
    return np.tanh(1.08*y)*(.024+.976*np.minimum(t/.00052, 1))


def wood(f, duration=.14, hardness=1):
    t = time(duration)
    a = modes(t, f, [1, 1.62, 2.9, 4.25], [1, .58, .28, .15],
              duration*np.array([.19, .135, .093, .047]), .055, .004)
    a += .32*hardness*air(t, f*.7, 4700)*np.exp(-t/.006)
    return np.tanh(a)*np.minimum(.012+t/.00032, 1)


def shime(accent):
    t = time(.28)
    y = modes(t, rng.uniform(292,305), [1, 1.55, 2.12, 2.69, 3.32, 4.85],
              [.95, .31, .45, .17, .24, .12], [.05, .046, .03, .034, .019, .011], .19, .007)
    y += air(t, 450, 3100)*(.17+.16*accent)*np.exp(-t/.017)
    return np.tanh(y)*np.minimum(.053+t/.00044, 1)


def bronze(f, duration, muted=False):
    t = time(duration)
    r = np.array([1, 1.005, 1.52, 2.006, 2.63, 3.98, 5.18])
    if muted:
        r[2:] *= [1.083, 1.13, 1.15, 1.05, 1.02]
    y = modes(t, f, r, [.8,.38,.23,.25,.16,.13,.055],
              duration*np.array([.225,.19,.123,.16,.08,.1,.06]))
    y += .095*air(t, 1300, 6300)*np.exp(-t/.011)
    return y*np.minimum(.025+t/.0019,1)


def clap():
    t = time(.128)
    y = air(t, 740, 4800)*.63+air(t, 390, 1400)*.74
    y *= np.exp(-t/.016)
    for _ in range(3):
        combine(y, air(t, 730, 3900)*np.exp(-t/.0045), rng.uniform(.001,.014), .59)
    return np.tanh(y)*fade(t,.0006,.02)


def voice(start, end, length, vowel, laugh=False):
    """A glottal pulse train through three moving mouth resonances."""
    t = time(length)
    u = t/length
    f = start+(end-start)*u+start*(.123*np.sin(np.pi*u)+.011*np.sin(36*t))
    f += rng.normal(0, start*.025, len(t))
    phase = np.cumsum(f)*TAU/SR
    y = t*0
    for k in range(1, min(30, int(4100/min(start,end)))):
        g = 0
        for formant, bw, a in zip(vowel,[100,149,226],[1,.53,.22]):
            d = (f*k-formant*(.93+.1*np.sin(np.pi*u)))/bw
            g += a/(1+d*d)
        y += (.19+g*2.8)*np.sin(phase*k)/k**.83
    breath = air(t, 600, 3200)
    y = y*(1+.14*air(t, 30, 110))+.056*breath
    if laugh:
        y += .24*breath*np.exp(-u*7)
    return y*np.sin(np.pi*u)**(1.45 if laugh else .79)


def crowd(length, happy=False):
    x = np.zeros((len(time(length)),2))
    for j in range(12 if happy else 9):
        tone = rng.uniform(145, 348)
        pan = rng.uniform(-.85,.85)
        onset = rng.uniform(.03,.85) if happy else rng.uniform(0,.062)
        if happy and j < 6:
            for _ in range(rng.integers(3,6)):
                length1 = rng.uniform(.099,.185)
                combine(x, stereo(voice(tone*1.16,tone*.89,length1,[803,1340,2800],True),pan),
                        onset, rng.uniform(.2,.45))
                onset += length1+.032
                tone *= .952
        else:
            a = voice(tone*.81,tone*1.34,rng.uniform(.43,1.25) if happy else .38,
                      [rng.uniform(430,730),rng.uniform(960,1920),2720])
            combine(x, stereo(a,pan),onset,.26)
    if happy:
        for _ in range(16):
            pan = rng.uniform(-.93,.93)
            d = rng.uniform(.187,.335)
            for p in np.arange(rng.uniform(0,.32), length-.19,d):
                combine(x,stereo(clap(),pan),p+rng.uniform(-.03,.03),rng.uniform(.1,.39))
    return x


def effects():
    for j, v in enumerate([1,.981,1.017],1):
        yield 'skin'+str(j), stereo(drum('skin',v)[:round(.45*SR)],-.07), -10.3, .064
        yield 'rim'+str(j), stereo(drum('rim',v),.1), -12, .084
        t = time(.3)
        spark = bronze(1174.66*v,.3)*.32
        spark += .23*air(t, 1060, 5300)*np.exp(-t/.036)
        combine(spark, bronze(1760/v,.233),.037,.17)
        yield 'glow'+str(j),stereo(spark,rng.uniform(-.45,.45)),-30,.19
    x = stereo(drum('skin',.944),-.05)
    combine(x,stereo(drum('rim',.967),.13),.0016,.66)
    x += stereo(modes(time(.49),73.42,[1,2,3.04],[.56,.27,.21],[.126,.089,.06],.22,.02)
                *fade(time(.49),.002,.05))
    yield 'both',x,-2.65,.137
    t = time(.18)
    for j,v in enumerate([1,1.08],1):
        y = air(t, 185, 970)*np.exp(-t/.049)*.39
        y += np.sin(TAU*v*(165*t+5*(1-np.exp(-31*t))))*np.exp(-t/.045)
        yield 'slip'+str(j),stereo(y*np.minimum(.04+t/.003,1)), -17.7,.048
    x = crowd(.48)
    combine(x,stereo(bronze(880,.38)),.068,.31)
    combine(x,stereo(wood(842)),0,.21)
    yield 'streak',x,-5.2,.186
    yield 'tick',stereo(wood(1240,.08,.35)),-13.7,.028
    yield 'tap',stereo(wood(595,.10)),-13.5,.069
    t = time(.45)
    x = stereo(.18*air(t,800,5200)*np.sin(np.pi*t/.45)**2)
    for p,f in [(0,734),(.137,983),(.204,1468)]:
        combine(x,stereo(wood(f,.19)),p)
    combine(x,stereo(bronze(880,.24)),.205,.56)
    yield 'choose',x,-5.9,.158
    x = crowd(2.2,True)
    combine(x,stereo(wood(571,.15)),0,.65)
    for j,n in enumerate([62,69,74,78,81]):
        combine(x,stereo(pluck(n,1.55,'silk'),.18*j-.36),.068*j,.58)
    yield 'finish',x,-3.7,.215
    for j, n in enumerate([74,78,81],1):
        x = stereo(bronze(hz(n),.5))
        combine(x,stereo(pluck(n-12,.46,'silk')),.003,.74)
        for i in range(j):
            combine(x,stereo(bronze(hz(n+[12,7,17][i]),.33),[-.4,.4,0][i]),.053+i*.052,.31)
        yield 'lamp'+str(j),x,-7.1+1.18*j,.155


def pluck(n, duration, kind):
    """Dispersive strings, with a movable picking point and a short bridge buzz."""
    f = hz(n)*rng.normal(1,.0018)
    t = time(duration)
    bass, lute = kind=='bass', kind=='lute'
    pick = rng.uniform(.10,.17) if lute else rng.uniform(.165,.246)
    pitch = [.004,.012,.02][int(bass)+int(lute)*2]
    clock = TAU*f*(t+pitch*.044*(1-np.exp(-t/.044)))
    if not bass and not lute and duration>.75 and rng.random()<.38:
        # Pressing the string behind the bridge after the attack.
        clock += np.cumsum(.019*TAU*f/SR*np.exp(-((t-.39)/.12)**2))
    y = np.zeros_like(t)
    sustain = .198 if lute else (.31 if bass else .61)
    for k in range(1,min(19,int(8100/f))):
        amp = np.sin(np.pi*k*pick)/k**(.79 if lute else 1.17)
        stiff = np.sqrt(1+k*k*(.000032 if lute else .000086))
        body = 1 + .46*np.exp(-((k*f-510)/146)**2)
        decay = (1+.127*(k-1)**1.21)/sustain
        y += body*amp*np.sin(clock*k*stiff+.21*k)*np.exp(-t*decay)
    y += air(t, 620, 3880)*(.19 if lute else .097)*np.exp(-t/.012)
    if lute:
        y += .093*np.tanh(7*y)*air(t, 1450, 5470)*np.exp(-t/.058)
        y += modes(t,395,[1,1.58,3.8],[.25,.19,.12],[.027,.015,.01])
    return y*fade(t,.0014,min(duration*.23,.126))


def pipe(n, seconds, prev=None, turn=0, far=False):
    """Bamboo flute. Finger transitions, embouchure, jet noise and late vibrato."""
    t = time(seconds)
    f = hz(n)
    cents = rng.normal(0,3.4)
    cents += rng.uniform(8,19)*np.sin(TAU*rng.uniform(4.7,5.8)*t)*np.clip((t-.11)*5,0,1)
    cents += 3*air(t,1.8,16) - 22*(t/seconds)**7
    if prev is None:
        cents -= 68*np.exp(-t/.032)
    else:
        cents += 100*(prev-n)*np.exp(-t/.006)
    if turn:
        cents += turn*100*np.exp(-((t-.044)/.024)**4)
    p = TAU*f/SR*np.cumsum(2**(cents/1200))
    pressure = (1+.029*air(t,2,21)-.13*(t/seconds)**2)
    y = np.sin(p)+(.27 if far else .37)*np.sin(2*p+.32)*pressure**2
    y += (.095*np.sin(3*p+.9)+.049*np.sin(4*p)+.027*np.sin(5*p+.28))*pressure**3
    edge = .069*air(t,f*.86,f*2.1)+.028*air(t,1750,6400)
    y += edge*(1+.56*np.sin(p)+1.6*np.exp(-t/.042))
    return y*pressure*fade(t,.026 if prev is not None else .049,min(.112,seconds*.22))


def night(duration):
    """Two patches of insects exchanging uneven groups of wing strokes."""
    x = np.zeros((len(time(duration)),2))
    for p in [-.76,.45]:
        t = time(duration)
        wind = air(t,160,590)+.24*air(t,670,3600)
        x += stereo(wind*fade(t,1,1)*(.46+.16*np.sin(t*1.52+p*3)),p)
        for j in range(2):
            f = rng.uniform(3370,4810)
            d = rng.uniform(.11,1.1)
            while d < duration-.53:
                for k in range(rng.integers(3,7)):
                    b = time(.037)
                    chirp = np.sin(TAU*(f*b-839*b*b))*np.sin(np.pi*b/.037)**2
                    combine(x,stereo(chirp,p),d,rng.uniform(.72,2.55))
                    d += .049
                d += rng.uniform(.48,2.31)
    return x


class Street:
    def __init__(self, name):
        data = MUSIC[name]
        self.beat = 60/data['bpm']
        self.loop = data['loop']
        self.mix = np.zeros((data['seconds']*SR,2))
        self.send = np.zeros(len(self.mix))

    def play(self, beat, x, level, pan=0, wet=.23):
        # All principal attacks use absolute beat numbers, never accumulated durations.
        pos = beat*self.beat
        combine(self.mix,stereo(x,pan),pos,level,self.loop)
        combine(self.send,x,pos,level*wet,self.loop)

    def string(self, beat, n, length, level, kind='silk', pan=-.34):
        self.play(beat,pluck(n,length*self.beat,kind),level,pan,
                  .14 if kind=='bass' else (.31 if kind=='lute' else .42))

    def flute(self, bar, line, level, pan=.09, far=False):
        prev = None
        i = 0
        while i < len(line):
            key = line[i]
            j = i+1
            while j < len(line) and line[j]=='-':
                j += 1
            if key != '.':
                n = dict(D=62,E=64,F=66,G=67,A=69,B=71,d=74,e=76,f=78,a=81)[key]
                end = j==len(line) or line[j]=='.'
                duration = (j-i)*.5*self.beat
                length = duration*(.94 if end else 1)+(.008 if end else .019)
                tilt = rng.uniform(.93,1.04)*(.86 if i%2 else 1)
                ornament = (2 if n in [62,64,69,74,76] else -2) if j-i>=2 and i%13==0 else 0
                self.play(4*bar+i*.5,pipe(n,length,prev,ornament,far),
                          level*tilt*(.88 if n>=74 else 1),pan,.74 if far else .285)
                prev = n
            else:
                prev = None
            i = j

    def render(self):
        y = echo(self.send,1.41 if self.loop else .91)
        self.mix += y[:len(self.mix)]
        if self.loop:
            self.mix[:len(y)-len(self.mix)] += y[len(self.mix):]
            # Preserve the distant flute and string body on a single speaker.
            self.mix = .72*self.mix + .28*self.mix.mean(axis=1,keepdims=True)
        else:
            self.mix[-SR//2:] *= np.linspace(1,0,SR//2)[:,None]**2
        return self.mix


# Eight eighth-notes per bar. Uppercase is the low register, lowercase the high one.
INVITE = ['A-dBA-F-','E-FAB-..','A-dBAFE-','F-EDE-..',
          'A-dBA-F-','E-FAB-d-','e-dBA-FE','D---..FE']
CLIMB = ['F-ABd-dB','A-BdB-..','A-d-e-dA','B-AFE-..',
         'F-ABd-ef','e-dBA-B-','G-Bde-dB','A---..FA']
RETURN = ['A-dBA-F-','E-FAB-..','A-dBAFE-','F-EDE-FA',
          'A-dBA-F-','E-FAB-d-','e-dBA-FE','D---..FA']
TAG = ['d-fed-BA','B-d-e-dB','A-dBA-FE','D---..FA','B-d-eA..','d-----..']
# Bass, alternate bass, then the open voicing on the upper strings.
CHORDS = dict(D=(50,45,57,62,66,69,74), G=(43,50,55,59,62,69,71),
              B=(47,54,54,59,62,66,69), A=(45,52,57,61,64,69,71),
              S=(45,52,57,62,64,69,74), E=(52,47,55,59,62,64,71),
              F=(42,49,57,62,66,69,74))
PROGRESSION = 'DS'+'DGBSFGAD'+'BGDABGEA'+'DGBGSA'+'DGBSFGAD'+'DGSDSD'


def firstlight():
    s = Street('firstlight')
    # The high drum and clapped backbeat give the player a two-bar count-in.
    for b,chord in enumerate(PROGRESSION):
        q = b*4
        low, fifth, *upper = CHORDS[chord]
        hush = 18<=b<24
        full = b>=24
        drive = 10<=b<18 or full
        if b==37:
            break
        for i in range(4):
            if b==36 and i==3:
                continue
            if hush:
                s.play(q+i,wood(696,.119,.3),.279 if i%2==0 else .172,-.13,.26)
                continue
            s.play(q+i,shime(i%2),[.51,.34,.41,.33][i]*(2.34 if b<2 else 1.22),
                   -.19,.191)
            if i%2:
                for j in range(5 if full else 3):
                    s.play(q+i+rng.uniform(.0,.043),clap(),.186 if drive else (.299 if b<2 else .172),
                           rng.uniform(-.85,.85),.34)
            if i%2==0 or drive:
                t = time(.128)
                s.play(q+i+.5,air(t,3450,8880)*np.exp(-t/.034)*fade(t,.008,.025),
                       .104 if drive else .079,.54,.19)
        if hush:
            if b in (18,20,22):
                s.string(q,low,3,.43,'silk',-.1)
            if b in (19,21):
                for i,n in enumerate([upper[1],upper[3],upper[2]]):
                    s.string(q+1.5+i*.5,n,2.4,.21)
            if b==23:
                for i in range(4):
                    s.play(q+2+i*.5,shime(False),.12+i*.074,-.19)
            continue
        s.string(q,low,1.62,1.43 if b<2 else 1.09,'bass',.02)
        s.string(q+2,fifth if chord!='F' else 50,1.21,1.18 if b<2 else .87,'bass',.02)
        if drive and b!=36:
            s.string(q+3.5,low+12,.5,.49,'bass',.02)
        if b<2:
            for beat in (1,3):
                s.string(q+beat,upper[0],.72,.55,'lute',-.26)
            s.play(q,bronze(1174,.91),.245,.34)
            s.string(q+.5,upper[0],.65,.45,'lute',.36)
            s.string(q+2.5,upper[2],.73,.49,'lute',.36)
            continue
        # The plectrum answers in the gaps in the flute line.
        pattern = [(0,1,.48),(1.5,3,.38),(2.5,2,.39)]
        if b%4==3:
            pattern = [(0,2,.45),(1.5,0,.31),(2.5,1,.47),(3,2,.41),(3.5,3,.49)]
        if drive and b%4!=3:
            pattern += [(.5,2,.29),(3.5,3,.38)]
        for p,k,a in pattern:
            if b!=36 or p<3:
                s.string(q+p,upper[k],.77,a,'lute',.41)
        if b%2==0 or drive:
            for i,n in enumerate(upper[:3]):
                s.string(q+.039*i,n,2.4,.27 if full else .224)
        if full:
            for i in range(3):
                s.string(q+1.5+.5*i,upper[[3,2,1][i]],1.35 if b!=36 else .49,.277)
        if b%4==2 or full and b%2==0:
            s.play(q,bronze(1174,.67),.156,.47,.38)
        if drive and b!=36:
            for p in ([1.5,3] if b%2 else [2.5]):
                s.play(q+p,bronze(1030,.161,True),.155,.39,.22)
        if b in [5,9,13,17,27,31,35]:
            for i,p in enumerate([2.5,3.25,3.5,3.75]):
                s.play(q+p,shime(False),.22+i*.049,-.19)
    s.flute(1,'......FA'+''.join(INVITE),.47)
    s.flute(10,''.join(CLIMB),.514)
    s.flute(19,'....A-dB'+'A-F-....',.14,-.37,True)
    s.flute(23,'......FA'+''.join(RETURN+TAG),.547)
    # A second player takes short answering phrases on the high strings.
    for bar,phrase in [(3,[66,69]),(9,[62,64]),(11,[71,69,66]),(13,[64,66,69]),
                       (25,[66,69]),(29,[71,74]),(33,[69,71]),(35,[62,64,66])]:
        for i,n in enumerate(phrase):
            s.string(4*bar+4-.5*(len(phrase)-i),n+12,1.69,.314)
    for bar,phrase in [(24,'F---D-..'),(25,'..DEG-..'),(28,'F---D-..'),
                       (30,'B-BAF-..'),(32,'A---F-..'),(33,'G-B-d-..')]:
        s.flute(bar,phrase,.184,-.42)
    combine(s.mix,night(15),33,.032)
    for b in [8,16,24,32]:
        combine(s.mix,crowd(.51)*fade(time(.51),.01,.12)[:,None],b*2-.39,.145 if b!=24 else .23)
    # A cutoff before the last downbeat, then two seconds for the unison to bloom.
    s.play(148,shime(True),1.17,-.19)
    s.play(148,bronze(1174,1.73),.455,.31,.52)
    s.string(148,50,3.8,1.54,'bass',0)
    for i,n in enumerate([57,62,66,69,74,81]):
        s.string(148+i*.013,n,3.64,.44,pan=(-1)**i*.46)
    for j in range(7):
        s.play(148+rng.uniform(0,.043),clap(),.25,rng.uniform(-.85,.85))
    return s.render()


def evening():
    s = Street('evening')
    for b,chord in enumerate('DGEABGSDDGBSFGES'):
        low, fifth, *upper = CHORDS[chord]
        q = b*4
        s.string(q,low,4.32,.59,'silk',-.19)
        for i in range(2):
            s.string(q+i*.077,upper[i],3.1,.225,'silk',.36)
        for j,p in enumerate(([1.5,2,3.5],[2.5],[1,2,2.5],[1.5,3])[b%4]):
            s.string(q+p,upper[[2,3,1,4][(b+j)%4]],2.71,.319,pan=-.34)
        if b in [0,6,10,15]:
            s.play(q+3.5,bronze(hz(81 if b!=10 else 78),2.2),.095,.55,.77)
    s.flute(1,'......FA'+INVITE[0]+'E-FAB-..',.159,.48,True)
    s.flute(6,'A-d-B-A-'+'F-ED----',.128,.29,True)
    s.flute(10,'....A-dB'+'A-F-E-..'+'..F-A-B-'+'d---....',.148,.38,True)
    s.flute(14,'..B-A-F-'+'E---....',.121,.46,True)
    for d in [0,12,24,36]:
        combine(s.mix,night(16),d,.026,True)
    return s.render()


def part():
    # Each group is a quarter. Capitals are the easy line, lowercase are
    # additions for normal play. + and - are expert skin and rim strokes.
    call = 'L..+ r... L.-. +.r.'
    reply = 'L.-. ..l. R..- l.-.'
    walk = 'L.-. r..- L.-. b...'
    skip = 'L..- ..l. R.-+ ..r.'
    turn = 'L.-. l... R..+ r.+-'
    up = 'L.-+ r... L.-. r..-'
    fall = 'R..- l.-. L... +.r.'
    space = 'L... ..-. R... ....'
    bars = [
        call, reply, call, 'R..- l... L..+ r.+-',
        walk, skip, 'L.-. r..+ R... l..-', 'L... ..r. L.-. b.+-',
        up, turn, 'L.-. r..- L... b.+.', fall,
        up, turn, 'L..- l.-. R..+ .+r.', 'L.-. r... L... ....',
        space, 'L... .... ..r. ..-.', space, 'L... ..r. R... ..+-',
        'L... r..- L.-. ..r.', None,
        'L.+. b... L.-. +.r.', reply, call, turn,
        walk, skip, 'L.-. b..+ R.-. ..l-', 'L... ..r. L.-. b.+-',
        'L.-+ r... L.-. b..+', 'R..- l.-. L... b.r.', 'L.-. r..- L..+ r.+.', None,
        'L... r.-. L... ....', 'B... .... .... ....']
    notes = []
    for b,pattern in enumerate(bars,2):
        if not pattern:
            continue
        for i,char in enumerate(pattern.replace(' ','')):
            if char=='.':
                continue
            hand = {'+':'L','-':'R','*':'B'}.get(char,char.upper())
            rank = 3 if char in '+-*' else (1 if char.isupper() else 2)
            notes.append(dict(beat=4*b+i/4,hand=hand,rank=rank))
    sections = [(0,'Two sticks'),(2,'Open doors'),(10,'Up the hill'),(18,'Crickets'),
                (24,'The whole lane'),(32,'Lantern sky'),(36,'Last call')]
    return dict(bpm=120,beatsPerBar=4,bars=38,
                sections=[dict(bar=b,name=n) for b,n in sections],notes=notes,
                rolls=[dict(beat=92,beats=4,rank=2),dict(beat=140,beats=4,rank=3)])


def write(path, y):
    assert np.isfinite(y).all() and np.max(abs(y)) < 1
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','NONE'))
        f.writeframes(np.rint(32767*y).astype('<i2').tobytes())


def loudness(y):
    data = subprocess.run([FFMPEG,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                           '-ac','2','-i','pipe:0','-af','ebur128=peak=true','-f','null','-'],
                          input=y.astype('<f4').tobytes(),stderr=subprocess.PIPE,check=True)
    summary = data.stderr.decode().split('Summary:')[-1]
    return tuple(float(re.search(k+r'\s+(-?[.\d]+)', summary)[1]) for k in ['I:', 'Peak:'])


def knee(x, threshold=.56, limit=.766):
    gap = limit-threshold
    return np.where(abs(x)>threshold,np.sign(x)*(threshold+gap*np.tanh((abs(x)-threshold)/gap)),x)


def main(out):
    global rng
    out.mkdir(exist_ok=True,parents=True)
    for i,render in enumerate([firstlight,evening]):
        rng = np.random.default_rng(SEED+i)
        x = render()
        x /= rms(x)*10
        x *= db(-18-loudness(x)[0])
        print(render.__name__, 'peak before mastering',round(20*np.log10(np.max(abs(x))),2), flush=True)
        write(out/(render.__name__+'.wav'),knee(x))
    rng = np.random.default_rng(SEED+2)
    for name,x,peak,wet in effects():
        h = echo(x.mean(axis=1),.54)
        x += wet*h[:len(x)]
        x[:18] *= np.linspace(.14,1,18)[:,None]
        r = min(round(.066*SR),len(x)//5)
        x[-r:] *= np.linspace(1,0,r)[:,None]**1.5
        x = np.tanh(x*(.94/np.max(abs(x))))
        write(out/(name+'.wav'),x*db(peak)/np.max(abs(x)))
    for name,obj in [('firstlight.part',part()),('music',MUSIC)]:
        (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
