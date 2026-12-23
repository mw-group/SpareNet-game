#!/opt/homebrew/bin/python3
"""Hyakki: Night Parade. Render the instrumental score and one-shots from scratch."""
import json
import sys
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
T = np.pi * 2
SEED = 814216
rng = np.random.default_rng(SEED)
MUSIC = dict(title=(80, 20), night1=(112, 16), night2=(112, 16),
             night3=(112, 16), night4=(112, 16), battle=(128, 24))


def frames(s):
    return int(round(SR * s))


def clock(s):
    return np.arange(frames(s)) / SR


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])


def edges(x, a=.001, r=.015):
    for y, d in [(x, a), (x[::-1], r)]:
        n = min(frames(d), len(x))
        if n:
            y[:n] *= .5 - .5 * np.cos(np.linspace(0, np.pi, n))
    return x


def unit(y, seconds=.045):
    # Level voices by the energy of their strongest syllable.
    w = min(len(y), frames(seconds))
    z = np.cumsum(y*y)
    peak = max(z[w-1], np.max(z[w:] - z[:-w], initial=0))
    return y / np.sqrt(peak/w + 1e-14)


def grain(t, *bands):
    """Independent filtered noise. Bands are (frequency, half-width, gain)."""
    n = 1 << (len(t)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/SR)
    spec = sum(g / (1 + ((f-c)/b)**2) for c, b, g in bands)
    spec *= (1 - np.exp(-(f/65)**2)) * np.exp(-(f/14000)**4)
    y = np.fft.irfft(spec * np.fft.rfft(rng.standard_normal(n)))[:len(t)]
    return y / np.sqrt(np.mean(y*y) + 1e-14)


def wobble(t, rate):
    n = int(t[-1]*rate) + 3
    return np.interp(t*rate, np.arange(n), rng.standard_normal(n))


def modes(t, phase, partials):
    y = np.zeros(len(t))
    for ratio, gain, life in partials:
        n = min(len(t), frames(life*7))
        y[:n] += gain*np.sin(phase[:n]*ratio)*np.exp(-t[:n]/life)
    return y


def dive(t, f, bend, life):
    return T*f*(t - bend*life*np.expm1(-t/life))


def whistle(note, length, effort=1, scoop=-.6):
    # Air-jet noise follows both the bore and the changing embouchure.
    t = clock(length + .11)
    f = hz(note)
    a = min(.055, length*.24)
    shape = curve(t, 0,0, a*.4,.36, a,1, length*.64,.88, length,.72, length+.105,0)
    wavelet = np.sin(T*t*rng.uniform(4.65,5.45)+.8*np.sin(t*6))
    pitch = (scoop*np.exp(-t/(a*.56)) + .044*wobble(t,11)
             + .155*wavelet*np.minimum(t/.45,1) - .34*(1-shape)**2)
    p = T/SR*np.cumsum(f*2**(pitch/12))
    lip = (effort*.8 + .33*np.exp(-t/.12)) * (1 + .061*wobble(t,18))
    y = (np.sin(p) + lip*(.33*np.sin(2*p+.6)+.21*np.sin(3*p-.8))
         + lip**2*(.089*np.sin(4*p)+.053*np.sin(5*p+.5)+.036*np.sin(6*p)))
    wind = grain(t, (f,85,1),(2*f,160,.63),(2700,1200,.6),(4800,1600,.19))
    breath = .064 + .15*np.exp(-t/.065)
    y = lip*shape*y + wind*breath*(.22+.78*shape)
    return edges(y,.012,.067)


def string(kind, note, length, v):
    # Displaced string with a moving bridge pitch, pick-position nulls,
    # dispersive partials, a second polarization and a noisy plectrum.
    f = hz(note)
    snap = kind == 'bachi'
    low = kind == 'low'
    t = clock(length+.035)
    pos = (.119 if snap else .206) + (v-1)*.013
    fall = (.213 if snap else .46) * (200/f)**.19
    ph = dive(t,f, .035 if snap else .014,.022)
    if kind == 'press':
        ph += T*f/SR*np.cumsum(curve(t,0,0,.13,0,.241,.057,.34,.06,.52,.0001))
    y = np.zeros(len(t))
    for k in range(1, min(26,int(13500/f))):
        life = fall / (1 + .112*(k-1)**1.34)
        n = min(len(t), frames(6.5*life))
        gain = (np.sin(np.pi*k*pos)/k**(1.02 if snap else 1.27))
        freq = f*k
        gain *= (.74 + .42*np.exp(-((freq-490)/220)**2)
                 + (.57 if snap else .31)*np.exp(-((freq-1700)/790)**2))
        angle = ph[:n]*k*np.sqrt(1 + (.000058 if low else .00013)*(k*k-1))
        h = np.sin(angle+.22*k)
        if k <= 4:
            h += .31*np.sin(angle*1.0034 + k*.36)
        y[:n] += gain*h*np.exp(-t[:n]/life)
    # A shamisen bridge buzzes where the string grazes the neck.
    if snap:
        y += .23*(np.abs(y)-.27*np.exp(-t/.17))*(1+.3*wobble(t,340))
    amp = np.std(y[:frames(.03)])
    z = t[:frames(.084)]
    knock = grain(z, (390,92,1),(1050,300,.6),(3100,1100,.52),(6100,1300,.21))
    y[:len(z)] += (.84 if snap else .41)*amp*knock*np.exp(-z/(.013 if snap else .007))
    return edges(y,.00078,.036)


def reed(note, length, v):
    # A small beating pair of free reeds in the sustained chords.
    f = hz(note)
    t = clock(length+.26)
    p = T*f*t + .23*np.sin(t*8+v) + .12*wobble(t,10)
    y = np.zeros(len(t))
    for det in [1,.9957]:
        q = p*det + v*1.2
        y += np.sin(q)+.43*np.sin(2*q)+.24*np.sin(3*q+.45)
        y += .124*np.sin(4*q)+.103*np.sin(5*q)+.042*np.sin(7*q)
    return edges(y*(1+.07*wobble(t,6)), min(length*.55,.365),.37)


def metal(note, length, kind):
    t = clock(length)
    bowl = kind == 'bonsho'
    suzu = kind == 'suzu'
    ratios = ([1,1.014,1.516,2.27,2.34,3.58,4.88,5.35,7.03,9.56] if bowl else
              [1,1.005,2.002,2.71,3.017,4.11,5.39,6.8,7.31,8.91])
    amps = [1,.36,.46,.36,.22,.19,.16,.13,.09,.07]
    f = hz(note)
    if suzu:
        amps = [.53,.24,.42,.43,.34,.32,.25,.23,.14,.17]
    parts = [(r,g, length/(3.8+1.55*(r-1))) for r,g in zip(ratios,amps) if r*f<14500]
    y = modes(t, dive(t,f,.0035,.027), parts)
    z = t[:frames(.048)]
    y[:len(z)] += .23*grain(z,(2100,870,1),(6000,2500,.42))*np.exp(-z/.007)
    return edges(y,.0017,.045)


def drum(kind, v):
    # Two heads, body modes, impact on the skin and stick sound.
    f, dur, drop, stick = {
        'o':(66,1.44,.86,.39),'don':(106,.74,.67,.43),
        'ko':(156,.43,.5,.55),'shime':(286,.28,.32,.77),
        'rim':(478,.16,.13,1.), 'wood':(737,.206,.058,.61)
    }[kind]
    f *= (1 + .017*(v-1))
    t = clock(dur)
    p = dive(t,f,drop,.038 if f<130 else .016)
    parts = [(1,1,dur/6.3),(1.51,.62,dur/7),(1.975,.54,dur/9),
             (2.32,.36,dur/14),(2.89,.28,dur/15),(3.91,.28,dur/24),
             (4.53,.16,dur/28),(6.37,.13,dur/34)]
    if kind in ('wood','rim'):
        parts = [(1,1,dur/7),(1.42,.5,dur/10),(2.73,.53,dur/13),(4.18,.41,dur/21)]
    y = modes(t,p,parts)
    z = t[:frames(.202)]
    y[:len(z)] += stick*grain(z,(3*f,1.24*f,1),(1600,760,.53),(4100,1700,.33))*np.exp(-z/(.01+1.3/f))
    if f < 140:
        y = np.tanh(.93*y)
    return edges(y,.00083,.014)


@lru_cache(maxsize=550)
def voice(name, note, ms, v):
    length = ms*.001
    if name in ('koto','press','bachi','low'):
        y = string(name,note,length,v)
    elif name == 'sho':
        y = reed(note,length,v)
    elif name in ('rin','bonsho','suzu'):
        y = metal(note,length,name)
    elif name == 'silk':
        t = clock(.19)
        y = edges(grain(t,(3200,1600,1),(7100,2700,.97))*np.exp(-t/.036),.004)
    else:
        y = drum(name,v)
    return unit(y)


def add(x, y, i, loop):
    if loop:
        i %= len(x)
        n = min(len(x)-i,len(y))
        x[i:i+n] += y[:n]
        if n < len(y):
            x[:len(y)-n] += y[n:]
    else:
        a,b = max(-i,0),min(len(y),len(x)-i)
        if b>a:
            x[i+a:i+b] += y[a:b]


# Frequency-dependent decay and a short, irregular pattern of early
# reflections. The courtyard has stone underfoot and a wooden gallery.
@lru_cache(None)
def impulse(channel):
    t = clock(1.65)
    local = np.random.default_rng(990+channel)
    h = np.zeros(len(t))
    for delay, amp in zip([[.019,.041,.071,.092,.135],[.026,.036,.058,.103,.149]][channel],
                          [.39,-.28,.23,.15,-.11]):
        h[frames(delay)] = amp
    f = np.fft.rfftfreq(len(t),1/SR)
    for high,life,amp in [(1800,.265,.307),(6200,.149,.218),(600,.345,.096)]:
        filt = (1-np.exp(-(f/183)**2))/(1+(f/high)**4)
        n = np.fft.irfft(np.fft.rfft(local.normal(size=len(t)))*filt,len(t))
        n *= np.exp(-t/life)*curve(t,0,0,.032,0,.083,1,1.56,1,1.65,0)
        h += amp*n/np.sqrt(np.sum(n*n))
    return h


def reflect(x, channel, loop):
    h = impulse(channel)
    size = 1 << max(17, (len(h)+min(49152,len(x))-1).bit_length())
    H = np.fft.rfft(h,size)
    y = np.zeros_like(x)
    for i in range(0,len(x),49152):
        a = x[i:i+49152]
        add(y,np.fft.irfft(np.fft.rfft(a,size)*H)[:len(a)+len(h)-1],i,loop)
    return y


class Mix:
    def __init__(self, seconds, bpm=0):
        self.b = 60/bpm if bpm else 1.
        self.loop = bool(bpm)
        self.x = np.zeros((frames(seconds),2))
        self.room = np.zeros(len(self.x))

    def put(self, s, y, gain, pan=0., wet=.18):
        i = frames(s)
        a = y*gain
        add(self.x[:,0],a*np.sqrt(.5-.5*pan),i,self.loop)
        add(self.x[:,1],a*np.sqrt(.5+.5*pan),i,self.loop)
        if wet:
            add(self.room,a*wet,i,self.loop)

    def play(self, beat, name, note, duration, gain, pan=0., wet=.24, echo=0., scoop=-.65):
        s = beat*self.b
        v = int(rng.integers(3))
        if name == 'flute':
            y = unit(whistle(note,self.b*duration,1+v*.048,scoop),.11)
        else:
            y = voice(name,note,round(duration*self.b*1000),v)
        self.put(s,y,gain,pan,wet)
        if echo:
            self.put(s+self.b*.753,y,gain*echo,-pan*.6-.27,.45)
            self.put(s+self.b*1.502,y,gain*echo*.42,.37,.53)

    def beat(self, beat, name, gain, pan=0, wet=.19):
        self.play(beat,name,0,0,gain,pan,wet)

    def finish(self):
        for c in range(2):
            amount = .48 if len(self.x)<=frames(.45) else .73
            self.x[:,c] += reflect(self.room,c,self.loop)*amount
            if not self.loop:
                edges(self.x[:,c],.00042,min(.09,len(self.x)/SR*.155))
        return self.x

# Roots and three strings above them. The same bridges stay in place
# throughout all four orchestrations. Notes use MIDI numbers only as pitch.
BRIDGES = [
    (38,50,57,65), (43,50,58,65), (36,48,55,64), (38,50,57,65),
    (38,53,57,62), (34,50,53,60), (36,48,55,62), (33,52,57,62),
    (34,50,57,65), (36,52,55,62), (38,50,57,65), (41,48,57,60),
    (43,50,58,65), (38,53,57,62), (34,50,53,60), (33,52,57,61)
]
# "Mind your step" in eighths. The upper neighbour of the falling fourth
# is the fox's turn. The second pair of phrases answer it from below.
CALL = [
    [(0,74,2.65),(3,69,.85),(4,70,.65),(5,69,1.57),(7,65,.75)],
    [(0,67,3.6),(5,62,.83),(6,65,1.6)],
    [(0,67,1.55),(2,72,2.65),(5,69,.86),(6,67,.75),(7,64,.78)],
    [(0,65,1.5),(2,62,3.5)],
    [(0,74,2.5),(3,69,.86),(4,70,.74),(5,69,1.35),(7,74,.82)],
    [(0,77,2.92),(3,74,1.81),(6,72,1.63)],
    [(0,69,1.58),(2,67,.81),(3,64,1.67),(5,65,.77),(6,67,1.66)],
    [(0,64,3.3),(4,62,.72),(5,64,1.44)],
    [(1,65,.77),(2,69,1.64),(4,70,2.73),(7,69,.76)],
    [(0,67,1.7),(2,64,1.49),(4,67,.82),(5,72,2.56)],
    [(0,74,2.67),(3,69,.84),(4,70,.68),(5,69,1.6),(7,65,.8)],
    [(0,69,3.38),(4,72,.73),(5,77,2.55)],
    [(0,79,1.48),(2,77,.82),(3,74,2.63),(6,70,1.74)],
    [(0,69,2.6),(3,65,1.67),(5,62,2.56)],
    [(0,65,1.57),(2,62,.77),(3,60,1.55),(5,62,.77),(6,65,1.59)],
    [(0,64,2.65),(3,61,.87),(4,57,1.89),(7,69,.78)]
]


def sway(e):
    return .5*e + (.059 if e%2==1 else 0)


def tune(m, bar, phrase, gain, voice_name, shift=0, echo=.14, ornaments=False):
    for i,(e,n,l) in enumerate(phrase):
        beat = 4*bar+sway(e)+rng.uniform(-.009,.014)
        g = gain*(1 if i==0 or l>2 else .86 if e%2==0 else .73)
        g *= rng.uniform(.964,1.04)
        if voice_name == 'flute':
            if ornaments and l>=2.5 and i==0:
                m.play(beat-.126,'flute',n+shift-2,.087,g*.51,.16,.25)
            m.play(beat,'flute',n+shift,l*.49,g,.13,.34,echo,
                   -1.35 if i==0 else (.47 if i%2 else -.32))
        else:
            kind = 'press' if voice_name=='koto' and l>3 and bar%3==1 else voice_name
            m.play(beat,kind,n+shift,l*.51+.47,g,-.25,.32,echo)


def reeds(m, b, chord, length, g):
    for k,n in enumerate(chord):
        m.play(b+k*.042,'sho',n,length-k*.043,g*(1-.09*k),(-.43,.36,-.14,.57)[k],.4)


def yard(m, count):
    # Pairs of distant insects and little gusts between the phrases.
    for i in range(count):
        s = i*6.64+rng.uniform(.17,1.3)
        pan = rng.uniform(-.69,.69)
        t = clock(7.5)
        y = grain(t,(382,212,1),(1190,440,.26))
        m.put(s,edges(y*(.84+wobble(t,2)*.14),1.84,2.27),.036,pan,.11)
        for j in range(2+i%2):
            t = clock(.35)
            p = dive(t,2910+88*(i%3),.08,.052)
            y = np.sin(p+.29*wobble(t,116))*(.52+.48*np.sin(t*T*(25+i)))**2
            m.put(s+j*.55,edges(y,.03,.14),.025,-pan,.58)


def title():
    m = Mix(60,80)
    yard(m,9)
    # Four distant bells, then the unaccompanied pluck becomes a duet.
    for b,n in [(0,50),(14.5,45),(32,46),(62,50)]:
        m.play(b,'bonsho',n,6,.27,.31,.59)
    for j in range(20):
        b = j*4
        i = (j-4)%16 if j>=4 else [0,1,4,7][j]
        r,x,y,z = BRIDGES[i]
        m.play(b,'low',r+12,3.86,.55,-.09,.46)
        if j%2==0 or j in (9,11,17,19):
            reeds(m,b,[x+12,y+12],3.74,.11)
        pattern = [(1,x), (2.55,y), (3,z)] if j%2==0 else [(.55,y),(2,x)]
        for k,(pos,n) in enumerate(pattern):
            m.play(b+pos,'koto',n,2.32,.28+.06*k,.41,.4,.19)
        if j==0:
            tune(m,0,CALL[0][:1],.69,'koto')
        if j==1:
            tune(m,1,[(0,69,1.5),(2,70,.8),(3,69,1.47),(5,65,2)],.62,'koto')
        if j==2:
            m.play(8.03,'flute',62,2.66,.48,.14,.51,.23,-1.9)
        if j==3:
            m.play(14.55,'rin',81,2,.24,.38,.49)
        if 4<=j<18:
            lead = 'koto' if i in (2,3,6,7,10,11) else 'flute'
            tune(m,j,CALL[i],.61 if lead=='flute' else .81,lead,echo=.192,ornaments=j>11)
        if 11<=j<18:
            m.beat(b,'don',.29,-.21,.48)
            m.beat(b+2.55,'wood',.14,.32,.55)
            m.play(b+1.54,'koto',y+12,1.59,.29,.42,.46)
        if j==18:
            tune(m,j,[(0,65,2.7),(3,62,2),(6,60,1.5)],.6,'koto')
        if j==19:
            m.play(b,'flute',64,1.96,.45,.13,.52,.21,-1)
            m.play(b+3.51,'koto',57,1.4,.46,-.29,.42)
    return m.finish()


def procession(m, i, stage):
    b = 4*i
    def pat(name, pan, events, wet=.21):
        for e,g in events:
            shift = rng.uniform(-.014,.015) if e else 0
            m.beat(b+sway(e)+shift,name,g*rng.uniform(.94,1.06),pan,wet)
    if stage==1:
        pat('don',-.1,[(0,.53)] if i%2==0 else [(3,.33)],.48)
        pat('wood',.26,[(4,.238),(7,.126)] if i%2==0 else [(6,.22)],.39)
        if i%4==3:
            pat('rim',-.24,[(6,.21),(7,.16)])
        return
    # The dancers suspend the beat for two counts before the last rolls.
    if stage==4 and i in (7,15):
        pat('o',0,[(0,1.32),(6,.74)])
        pat('wood',.3,[(0,.54),(2,.37)])
        pat('ko',.19,[(4,.42),(5,.53),(5.5,.36),(6,.64),(7,.86)])
        pat('shime',-.27,[(4,.62),(4.5,.29),(5.5,.46),(6.5,.55),(7.5,.72)])
        return
    pat('don',-.09,[(0,.94),(3,.57),(6,.79)] if i%2==0 else [(0,.79),(4,.65),(5,.49)])
    pat('wood',.36,[(2,.28),(6,.34)] if i%2==0 else [(2,.32),(5,.18),(7,.37)])
    pat('silk',-.37,[(e,.16 if e%2 else .085) for e in range(8)],.1)
    if stage>=3:
        pat('o',0,[(0,.76),(4,.54)] if stage==3 else [(0,.88),(3,.55),(4,.68),(6,.58)])
        pat('shime',-.29,[(1,.23),(2,.48),(5,.3),(6,.45),(7.5,.24)])
        pat('ko',.19,[(3,.42),(5,.31),(7,.54)] if i%2 else [(1.5,.34),(4,.55)])
    if stage==4:
        pat('rim',.36,[(.5,.17),(3,.48),(4.5,.22),(5.5,.28)])
        pat('silk',.39,[(0,.19),(3,.31),(6,.28)])
        # Little struck bronze answers on the off-beat.
        for e in ([3,7] if i%2 else [3,6]):
            m.play(b+sway(e),'suzu',86 if e==3 else 81,.38,
                   .297 if e==3 else .21,.27,.18)
        if i%2==0:
            m.play(b,'suzu',81,1.6,.25,.49,.36)
        else:
            m.play(b+1.55,'suzu',79,.86,.18,.49,.3)
    if i%4==3:
        pat('ko',.2,[(6,.55),(6.5,.32),(7,.49),(7.5,.63)][:stage])
        if stage>=3:
            pat('shime',-.22,[(4,.48),(4.5,.3),(5.5,.36),(7,.5)])


def night(stage):
    m = Mix(64*60/112,112)
    if stage==1:
        yard(m,5)
    for i,(r,x,y,z) in enumerate(BRIDGES):
        b = 4*i
        procession(m,i,stage)
        bass = [(0,r,1)]
        if stage>=2:
            bass += [(3,x,.65),(6,r,.79)] if i%2==0 else [(4,r,.81),(7,x,.58)]
        if stage>=3:
            bass.append((2,r+12,.52))
        for e,n,g in bass:
            m.play(b+sway(e)+.013,'low',n,2.91 if stage==1 else 1.36,g*.86,0,.19)
        if stage==1 or stage>=3 or i%4 in (1,3):
            reeds(m,b,[x+12,y+12] if stage<4 else [x+12,y+12,z+12],
                  3.64,.102 if stage<3 else .14)
        # Keep the answer on the far side of the yard from the main pluck.
        arp = [(0,x),(3,y),(6,z)] if i%2==0 else [(1,x),(4,z),(7,y)]
        if stage>=2:
            arp += [(2,z),(5,y+12)] if i%2==0 else [(3,y),(6,x+12)]
        for e,n in arp:
            m.play(b+sway(e)+.018,'koto',n,1.69,.47 if e<4 else .37,.42,.3,.11)
        if stage>=2 and not (stage==4 and i in (7,15)):
            chops = [(0,x),(3,y),(6,x+12)] if i%2==0 else [(1,y),(4,x),(5,z),(7,y)]
            if stage>=3:
                chops += [(1.5,x+12),(4,z),(7,y)] if i%2==0 else [(0,x),(2,x+12),(6,z)]
            if stage==4:
                chops += [(2.5,y),(5.5,x+12)]
            for e,n in chops:
                m.play(b+sway(e)-.008,'bachi',n,.48 if e%1 else .78,
                       .57 if e%1==0 else .31,-.38,.19)
        lead = 'flute'
        if stage==1 and i in (2,3,6,7,8,9,12,14,15):
            lead = 'koto'
        if stage==2 and i in (3,7,8,9,14):
            lead = 'bachi'
        gain = [.67,.81,.97,1.02][stage-1]
        if stage==4 and i in (4,5,6,10,11,12,13):
            # Exchange registers. Let the shamisen take the original octave.
            tune(m,i,CALL[i],.79,'flute',12,.093,True)
            tune(m,i,CALL[i],.91,'bachi',0,.06)
        else:
            tune(m,i,CALL[i],gain*(1 if lead=='flute' else 1.27),lead,
                 echo=.19 if stage==1 else .119,ornaments=stage>=3)
        if (stage==4 and i not in (4,5,6,10,11,12,13)) or (stage==3 and i%4 in (0,3)):
            tune(m,i,CALL[i],.66,'bachi',-12,.06)
        if stage==4 or (stage==3 and i%2==1):
            # A higher festival flute answers in the holes in the melody.
            replies = {1:[(3,79,.69),(4,77,.83)],3:[(4,77,.8),(5,76,.73),(6,74,1.54)],
                       5:[(3,81,.66),(4,82,.74),(5,81,.67)],
                       7:[(2,76,.72),(3,79,.71),(4,81,2.23)],
                       9:[(5,76,.77),(6,79,1.62)],11:[(1,77,.77),(2,81,1.52)],
                       13:[(5,74,.72),(6,77,.67),(7,81,.7)],
                       15:[(4,76,.6),(5,73,.81),(6,69,1.36)]}
            for e,n,l in ([] if stage==4 and i in (5,11,13) else replies.get(i,[])):
                m.play(b+sway(e),'flute',n,l*.47,.48,-.47,.36,.135)
            if stage==4 and i%2==0 and i not in (4,6,10,12):
                for e,n in [(1,y+24),(2,z+12),(5,x+24),(7,y+24)]:
                    m.play(b+sway(e),'koto',n,.72,.395,.33,.34,.12)
        if i%4==0:
            m.play(b,'bonsho',50,3.8,.23+stage*.043,.19,.39)
    return m.finish()

def battle():
    m = Mix(45,128)
    # The lord answers D - A - Bb with a flattened second against a D pedal.
    shadow = (39,51,58,67)
    order = [0,0,None,7,0,1,None,15,8,9,0,7,1,None,0,15,0,1,None,7,0,None,8,15]
    threats = [
        [(0,62,2.6),(3,57,.77),(4,58,.8),(5,57,1.58),(7,51,.7)],
        [(0,50,3.41),(4,62,1.35),(6,65,1.75)],
        [(0,67,1.5),(2,63,.82),(3,62,1.64),(5,58,1.47),(7,55,.84)],
        [(0,57,3.34),(4,58,.7),(5,57,1.68)]
    ]
    for i,j in enumerate(order):
        b = i*4
        r,x,y,z = shadow if j is None else BRIDGES[j]
        if i in (16,17,18):
            if i==16:
                m.play(b,'bonsho',38,8,1,.24,.55)
            reeds(m,b,[x+12,y+12],3.8,.143)
            tune(m,i,[CALL[0][:4],CALL[1][:1],[(2,75,1.53),(4,74,2.84)]][i-16],
                 .53,'flute',echo=.28)
            m.beat(b+3,'o',.36,-.1,.47)
            continue
        if i==19:
            for k in range(12):
                m.beat(b+1+.25*k,'ko' if k%2 else 'don',.21+.059*k,.2*(-1)**k)
            m.play(b,'flute',64,2.68,.62,.15,.5,.2,-1)
            continue
        last = i>=20
        reeds(m,b,[x,y,z],3.65,.24 if i%2==0 else .19)
        # The low section bows across the drum's three-three-two grouping.
        for e,n in [(0,r),(3,r),(6,r+12)]:
            m.play(b+.5*e,'sho',n,1.06,.42,0,.18)
            m.play(b+.5*e,'low',n,1.02,1.02,-.09,.16)
        if i%4==0 or i==23:
            m.play(b,'bonsho',r+12,5,.57,.24,.51)
        for e in ([0,3,4,6] if i%2==0 else [0,2,3,5,7]):
            m.beat(b+e*.5,'o',1.33 if e==0 else .87,0)
            m.beat(b+e*.5+.012,'don',.89 if e==0 else .65,.13)
        for e in range(8):
            s = b+e*.5+rng.uniform(-.008,.008)
            m.play(s,'bachi',[x,y,x,x,z,y,x+12,y][e],.54,.73 if e%3==0 else .49,-.34,.2)
            if e%2:
                m.beat(s,'ko',.56,-.22)
                m.beat(s+.228,'silk',.21,.29)
            if e in (2,6) or (last and e in (0,4)):
                m.beat(s,'shime',.56,.34)
            if (i%4==3 or last) and e>3:
                m.beat(s+.25,'shime',.37,-.22)
                m.play(s+.245,'bachi',x+12,.35,.43,.32,.19)
        phr = threats[i%4] if i<8 or last else CALL[j] if j is not None else threats[2]
        if last:
            phr = [threats[0],threats[2],CALL[14],threats[3]][i-20]
        high = 12 if (4<=i<8 or last or i==13) else 0
        tune(m,i,phr,1.08,'flute',high,.111,True)
        tune(m,i,phr,.92,'bachi',0 if i<8 or last or i==13 else -12,.063)
        if i%2==1 or last:
            for e,n in [(0,z+12),(3,y+12),(6,x+12)]:
                m.play(b+e*.5,'koto',n,1.24,.45,.41,.33)
    return m.finish()


# R128 K-weighting at 44.1 kHz. Filter power via overlapping 400 ms windows.
@lru_cache(maxsize=10)
def weight(n):
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(n))
    return ((1.53084123005-2.65097999515*z+1.16907907992*z*z) /
            (1-1.66365511326*z+.71259542807*z*z) *
            (1-z)**2/(1-1.98916967363*z+.98919903579*z*z))


def power(x):
    hop = SR//10
    n = max(4*hop,len(x)//hop*hop)
    f = 1 << (len(x)+2047).bit_length()
    p = np.zeros(n)
    for c in range(2):
        a = np.fft.irfft(np.fft.rfft(x[:,c],f)*weight(f))[:n]
        p[:len(a)] += a*a
    return np.convolve(p.reshape(-1,hop).mean(axis=1),np.ones(4)*.25,'valid')


def master(x, target, loop=False):
    # Remove DC and subsonic energy before setting levels.
    for c in range(2):
        n = len(x) if loop else 1 << (len(x)+2047).bit_length()
        f = np.fft.rfftfreq(n,1/SR)
        h = 1 - 1/(1+(f/43)**4)
        x[:,c] = np.fft.irfft(np.fft.rfft(x[:,c],n)*h,n)[:len(x)]
        if not loop:
            edges(x[:,c],.00065,.005)
    p = power(x)
    a = p[p>p.mean()*.1].mean() if loop else p.max()
    x *= 10**((target+.691)/20)/np.sqrt(a)
    # Round the tops of occasional coincident impacts only.
    ceiling = .746 if target>-22 else .396
    knee = .64 * ceiling
    width = ceiling-knee
    hot = abs(x)>knee
    x[hot] = np.sign(x[hot])*(knee+width*np.tanh((abs(x[hot])-knee)/width))
    return x


def write(folder, name, x):
    # Deterministic triangular dither, with exact silence at one-shot ends.
    d = np.random.default_rng(SEED+len(x))
    pcm = np.rint(x*32768+d.random(x.shape)-d.random(x.shape)).astype('<i2')
    if name not in MUSIC:
        pcm[[0,-1]] = 0
    with wave.open(str(folder/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(pcm.tobytes())


def score(folder):
    info = {}
    stages = []
    for name,(bpm,bars) in MUSIC.items():
        info[name] = dict(bpm=bpm, beats_per_bar=4, bars=bars, seconds=bars*240/bpm)
        print(name,flush=True)
        if name.startswith('night'):
            stages.append(master(night(int(name[-1])),-18,True))
            continue
        else:
            x = title() if name=='title' else battle()
        write(folder,name,master(x,-18,True))
    # Let the old room decay into the same waveform on each approach.
    # A tiny overlap into the next downbeat preserves its attack even if
    # the engine swaps buffers without a crossfade. No silence is inserted.
    ref = stages[1]
    offset = np.arange(-frames(.048),frames(.008))
    theta = np.interp(offset,[offset[0],-80,80,offset[-1]],[0,np.pi/2,np.pi/2,0])[:,None]
    for k,x in enumerate(stages):
        if x is not ref:
            for i in range(0,len(x),len(x)//4):
                q = (i+offset)%len(x)
                x[q] = x[q]*np.cos(theta)+ref[q]*np.sin(theta)
        write(folder,'night'+str(k+1),x)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')

# Effects use seconds. Each gesture has a material (paper, hide, wood,
# stone, water or bronze) as well as its own pitch and amplitude contour.
def puff(m,s,length,g,bands,attack,life,pan=0,wet=.09,rough=0):
    t = clock(length)
    a = grain(t,*bands)
    if rough:
        a *= 1+rough*wobble(t,115)
    m.put(s,edges(a*np.exp(-t/life),attack,min(length*.3,.045)),g,pan,wet)


def gliss(m,s,length,g,points,partials,attack=.002,pan=0,wet=.15):
    t = clock(length)
    p = T/SR*np.cumsum(curve(t,*points))
    m.put(s,edges(modes(t,p,partials),attack,min(.063,length*.24)),g,pan,wet)


def chip(m,s,f,g,pan,life=.022):
    gliss(m,s,life*5,g,[0,f,.032,.91*f],
          [(1,1,life),(1.61,.59,life*.61),(2.91,.39,life*.34)],.0009,pan,.09)


def light(m,s,n,g,pan=0,span=.445,wet=.22):
    t = clock(span)
    f = hz(n)
    p = dive(t,f,-.184,.010)
    y = modes(t,p,[(1,1,span*.24),(2.003,.26,span*.136),
                   (3.038,.19,span*.077),(4.29,.16,span*.051)])
    y += .22*np.sin(1.006*p)*np.exp(-t/(span*.33))
    m.put(s,edges(y,.005,.046),g,pan,wet)
    puff(m,s,.055,.061*g,[(2250,660,1),(4800,1300,.66)],.003,.011,pan)


def frequent(send):
    for j in range(4):
        v = [1,.916,1.087,.964][j]
        pan = [-.18,.09,-.075,.16][j]
        m = Mix(.16)
        # Folded washi springs off the hand and flaps once in flight.
        puff(m,0,.081,.7,[(1100*v,435,1),(3450,1480,.71)],.002,.014,pan,.03,.28)
        puff(m,.009,.141,.53,[(2140*v,570,1),(5190*v,1960,.44)],.026*v,.041,-pan,.05,.21)
        puff(m,.049/v,.069,.35,[(880,438,1),(2630*v,860,.61)],.003,.013,-pan,.04)
        gliss(m,0,.12,.42,[0,705*v,.053,1850*v,.12,1280*v],
              [(1,1,.032),(1.14,.45,.022)],.007,pan,.03)
        send('shot'+str(j+1),m,-29)
        m = Mix(.16)
        gliss(m,0,.15,1,[0,680*v,.009,361*v,.04,290*v,.15,225*v],
              [(1,1,.022),(1.86,.74,.017),(3.32,.48,.011),(4.8,.34,.009)],.00087,pan,.062)
        puff(m,0,.08,.53,[(1690*v,563,1),(3920,1840,.46)],.00075,.011,pan,.04)
        chip(m,.011*v,1200/v,.4,-pan,.009)
        send('hit'+str(j+1),m,-28.05)
        m = Mix(.42)
        # A hollow pop under a handful of dry, scattering flecks of ink.
        gliss(m,0,.247,1,[0,530*v,.017,205*v,.064,136*v,.23,89*v],
              [(1,1,.057),(1.51,.58,.05),(2.25,.48,.031),(3.81,.44,.018)],.002,pan)
        puff(m,.001,.25,.56,[(510*v,281,1),(1550,765,.4),(3790,1700,.17)],.007,.054,pan,.11,.48)
        for k in range(6):
            s = .026+.022*k*rng.uniform(.74,1.16)
            chip(m,s,(590+165*k)/v,.36*.82**k,rng.uniform(-.48,.48),.017)
        light(m,.061,[62,57,65,60][j],.18,-pan,.3)
        send('kill'+str(j+1),m,-24.45)
    for j,n in enumerate([74,77,79,81,84]):
        m = Mix(.45)
        light(m,0,n,1,.085*(-1)**j)
        light(m,.056,n+12,.156,-.21*(-1)**j,.275)
        send('soul'+str(j+1),m,-24)


def flourishes(send):
    m = Mix(.18)
    chip(m,0,721,.91,-.08,.021)
    chip(m,.017,1105,.56,.1,.024)
    puff(m,0,.07,.36,[(1140,430,1),(4310,1830,.27)],.001,.011)
    send('tap',m,-23)
    m = Mix(.75)
    m.beat(0,'rim',.48,-.19)
    for s,n,g in [(0,57,.64),(.057,64,.51),(.117,74,.88)]:
        m.play(s,'bachi',n,.53,g,s*3-.16,.22)
    m.beat(.117,'ko',.64)
    m.play(.117,'rin',81,.619,.39,.24,.32)
    send('pick',m,-17.8)
    m = Mix(2.2)
    for i,(s,n) in enumerate(zip([0,.084,.163,.246,.397,.478,.65],[62,65,69,74,81,82,86])):
        m.play(s,'koto',n,1.18,.67,-.42+i*.13,.39,.13)
        if i in (0,3,6):
            m.beat(s,'don',.69,.1)
            m.play(s,'rin',n,1.54,.43,.08,.43)
    reeds(m,.52,[65,69,74],1.1,.177)
    for i in range(5):
        light(m,.78+.12*i, [89,86,81,77,74][i],.21,.41*(-1)**i,.7)
    send('level',m,-13.4)
    m = Mix(1.4)
    puff(m,0,1.31,.25,[(417,170,1),(1670,850,.29)],.084,.33,.16,.31)
    for s,n in [(0,53),(.091,60),(.198,65),(.36,69)]:
        light(m,s,n,.86,s-.21,.94,.37)
    reeds(m,.124,[60,65,69],.76,.141)
    m.play(.36,'koto',72,.94,.284,.19,.32)
    send('heal',m,-17.45)
    m = Mix(.6)
    # Two bites, at a minor second, dropping in register.
    for s,f,g in [(0,964,1),(.116,707,.84)]:
        gliss(m,s,.37,g,[0,f,.025,.69*f,.157,.32*f,.37,.26*f],
              [(1,1,.081),(1.061,.55,.084),(2.01,.44,.052),(3,.25,.036)],.0025)
        puff(m,s,.126,.38,[(1450,579,1),(3470,1353,.32)],.001,.026)
    m.beat(.004,'don',.57)
    send('hurt',m,-13.6)


def storm(send):
    m = Mix(1.5)
    for k,s in enumerate([0,.032,.048,.106,.164,.287]):
        g = 1/(1+k*.32)
        pan = rng.uniform(-.35,.35)
        puff(m,s,.19,.88*g,[(867,420,1),(3100,1300,.6),(6700,2400,.26)],.001,.022,pan,.24,.63)
        gliss(m,s,.127,.59*g,[0,2600,.014,593,.113,146],
              [(1,1,.025),(2.33,.43,.016)],.001,pan)
    puff(m,.035,1.4,.85,[(132,64,.86),(328,107,.68),(590,220,.24)],.029,.34,0,.18,.35)
    for s,g in [(.053,.72),(.172,.43),(.394,.28),(.576,.19)]:
        m.beat(s,'o',g)
    send('thunder',m,-20)
    m = Mix(4.2)
    # The air is sucked out of the yard before the name board hits.
    t = clock(.95)
    air = grain(t,(240,129,1),(910,414,.37),(2140,1040,.24))
    air *= curve(t,0,.12,.61,.27,.84,.76,.914,.08,.95,0)
    m.put(0,edges(air,.008,.025),.59,.13,.08)
    gliss(m,0,.9,.57,[0,74,.7,118,.9,131],
          [(1,1,1.65),(1.51,.68,1.2),(3.01,.33,.65)],.39,0,.11)
    s = .95
    m.beat(s,'o',1.57,0,.58)
    m.beat(s,'don',1.17,.16,.41)
    m.beat(s,'wood',1.04,-.13,.41)
    # The top of the wooden frame and the bright edge of the struck bell
    # carry the blow on a small speaker even when its drum is inaudible.
    m.play(s,'bonsho',62,2.34,1.04,.04,.38)
    m.beat(s,'shime',.73,.18,.36)
    m.play(s,'bonsho',38,3.23,.89,-.17,.72)
    m.play(s,'bonsho',45,3.16,.62,.32,.67)
    puff(m,s,.96,1.16,[(430,185,1),(2110,1170,.62),(6030,2910,.26)],.001,.079,.09,.53)
    reeds(m,s+.042,[38,57,63],1.86,.225)
    send('boss',m,-12.1)
    m = Mix(1.3)
    # Accelerating clappers against a rising, beating reed.
    for k,s in enumerate([0,.302,.55,.743,.9,1.022,1.122,1.201]):
        chip(m,s,514+k*68,.81+k*.05,.172*(-1)**k,.041)
        m.beat(s,'ko',.39)
    # A bent high call precedes the low swell. Its two accents give an
    # immediate warning even when the drum and bass cover the first clack.
    for s,g in [(0,1.07),(.302,.84)]:
        gliss(m,s,.27,g,[0,782,.026,1110,.108,1202,.27,1267],
              [(1,1,.088),(1.018,.23,.077),(2,.41,.036),(3,.2,.03)],.006,0,.116)
    t = clock(1.3)
    p = T/SR*np.cumsum(201+149*t*t+4*np.sin(t*31))
    y = np.sin(p)+.45*np.sin(2*p)+.26*np.sin(3.05*p)+.37*np.sin(p*1.025)
    m.put(0,edges(y*(.12+.35*t),.065,.081),.89,0,.16)
    puff(m,0,1.29,.42,[(920,420,1),(2530,980,.37)],1,.95,0,.1)
    send('charge',m,-13.8)
    m = Mix(2.6)
    s = 1.07
    t = clock(s)
    noise = grain(t,(487,197,1),(1760,910,.62),(5310,2150,.32))
    p = T/SR*np.cumsum(147*2**(2*t/s))
    y = (.41*noise+.33*np.sin(p)+.17*np.sin(2.01*p))*(.052+.82*(t/s)**2)
    m.put(0,edges(y,.008,.006),1,-.17,.14)
    for k,n in enumerate([50,57,62,65,69,74,77,81]):
        pos = s*(1-2**(-k*.42))
        m.play(pos,'koto',n,.46,.13+.043*k,k*.112-.42,.32)
    m.beat(s,'don',.94)
    m.beat(s,'o',.78)
    m.play(s,'rin',74,1.5,.72,.19,.45)
    puff(m,s,1.48,.48,[(2920,1330,1),(7200,2470,.6)],.002,.226,.15,.35)
    send('swell',m,-15.75)


def endings(send):
    m = Mix(6.5)
    puff(m,0,6.49,.14,[(720,328,1),(3500,1870,.35)],1,4,.19,.38,.14)
    m.beat(0,'o',.86,0,.48)
    m.play(0,'bonsho',50,5.3,.56,-.25,.68)
    # The night call resolves into D major. The last sound is the garden.
    for i,n in enumerate([50,57,62,66,69,74,81]):
        m.play(.064*i,'koto',n,2.92,.62,i*.127-.41,.43,.21)
    for s,n,d in [(.39,74,.81),(1.29,69,.29),(1.61,71,.28),
                  (1.93,69,.51),(2.48,66,.49),(3.08,74,1.29)]:
        m.play(s,'flute',n,d,.55,.13,.52,.21,-.95)
    reeds(m,.04,[57,62,66],2.4,.16)
    reeds(m,2.72,[50,57,64,66],1.39,.14)
    for i,n in enumerate([50,57,62,69,78]):
        m.play(2.91+i*.072,'koto',n,2.88,.48,-.32,.61)
    m.play(3.14,'rin',86,3.2,.23,.36,.66)
    for s,f,pan in [(4.32,1920,.44),(4.52,2370,.45),(5.18,1580,-.45),(5.49,1920,-.43)]:
        gliss(m,s,.292,.087,[0,f,.054,1.32*f,.133,f,.275,.95*f],
              [(1,1,.108),(2,.21,.08)],.031,pan,.57)
    send('dawn',m,-13.74)
    m = Mix(4.6)
    puff(m,0,.631,.6,[(760,410,1),(3460,1500,.45)],.024,.088,.1,.26,.31)
    m.play(.01,'bonsho',45,3.27,.56,.32,.51)
    for s,n,g in [(0,74,.77),(.48,69,.57),(.72,70,.46),(1.12,69,.53),
                  (1.61,65,.61),(2.44,50,.66),(2.53,57,.37),(2.67,62,.48)]:
        m.play(s,'koto',n,1.91,g,-.24,.46,.132)
    m.play(.232,'flute',65,.88,.32,.17,.51)
    m.play(1.34,'flute',64,.91,.37,.17,.57,.11,.65)
    m.play(2.46,'flute',62,1.077,.349,.17,.48,.14,.68)
    send('over',m,-15.48)


def scenery(send):
    m = Mix(1.1)
    puff(m,0,.89,.45,[(341,159,1),(920,490,.58),(2700,1210,.16)],.021,.186,0,.22,.32)
    for k in range(17):
        s = rng.random()**2*.61
        puff(m,s,.047,.59*np.exp(-s/.31),[(2300,1355,1)],.001,.005,rng.uniform(-.4,.4))
    m.beat(0,'wood',.5)
    m.play(.074,'rin',69,.969,.48,.11,.28)
    light(m,.145,76,.37,-.18,.68)
    send('kindle',m,-18.63)
    m = Mix(1.9)
    m.play(0,'bonsho',57,1.86,.58,-.21,.56)
    for k,n in enumerate([76,81,88,93,88,81,76]):
        m.play(.069*k,'suzu',n,1.38,.262,.54*np.cos(k*.55),.47)
    reeds(m,.053,[57,64,71],1.13,.22)
    puff(m,0,1.84,.26,[(2750,1620,1),(6400,2700,.4)],.34,.46,-.18,.37)
    send('gate',m,-17.21)
    m = Mix(.8)
    puff(m,0,.52,.72,[(385,145,1),(974,451,.76),(2430,1220,.37)],.009,.084,0,.152,.63)
    puff(m,.042,.65,.49,[(2900,1340,1),(6900,3120,.47)],.065,.136,-.14,.11,.42)
    for k in range(43):
        s = .012+rng.random()**1.62*.512
        f = rng.uniform(490,2840)
        gliss(m,s,.098,.26,[0,f,.057,f*1.51],[(1,1,.016)],.002,rng.uniform(-.49,.49),.091)
    for s,f,g in [(0,295,1.13),(.183,366,.59),(.365,543,.43),(.571,770,.29)]:
        gliss(m,s,.207,g,[0,f,.073,1.84*f,.18,1.87*f],
              [(1,1,.042),(2,.15,.022)],.004,-.08,.18)
    send('splash',m,-17.38)
    m = Mix(1.4)
    m.beat(0,'o',1.3)
    m.beat(.009,'don',.89)
    puff(m,0,.561,1.06,[(232,130,1),(613,265,.72),(2100,1162,.47)],.001,.117,-.08,.32,.46)
    for k in range(25):
        s = .008+rng.random()**1.95*.685
        chip(m,s,rng.uniform(261,1300),.76*np.exp(-s/.38),rng.uniform(-.61,.61),.046)
    for s,n in [(.226,81),(.436,76),(.623,80)]:
        m.play(s,'rin',n,.741,.19,np.sin(16*s)*.42,.23)
    send('crash',m,-13.98)


def effects(folder):
    def send(name,m,target):
        write(folder,name,master(m.finish(),target))
    frequent(send)
    flourishes(send)
    storm(send)
    endings(send)
    scenery(send)


if __name__=='__main__':
    destination = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    destination.mkdir(exist_ok=True,parents=True)
    score(destination)
    effects(destination)
