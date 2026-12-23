#!/opt/homebrew/bin/python3
"""Toybox Golf -- The Crooked Windmill. Render with python3 make.py [folder]."""
import sys
import wave
import json
import re
import subprocess
from pathlib import Path
import numpy as np

SR = 44100
BPM = 102.4
BEAT = 60 / BPM
BARS = 32
SECONDS = BARS * 4 * BEAT
TAU = 2 * np.pi
SEED = 258104
rng = np.random.default_rng(SEED)


def rand(*args):
    return rng.uniform(*args)



sin, exp = np.sin, np.exp


def frames(d):
    return round(SR * d)


def clock(d):
    return np.arange(frames(d)) / SR


def edge(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def gate(t, a=.001, r=.01):
    return edge(t/a) * edge((t[-1]-t)/r)


def phase(f):
    return np.cumsum(f)*(TAU/SR)


def pitch(n):
    return 440 * 2**((n-69)/12)


def note(name):
    return 12*(1+int(name[-1])) + dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[name[0]] + name.count('#') - name.count('b')


def fuzz(t, lo, hi, slope=2):
    # A band of friction noise. Both shoulders are smooth even for tiny bursts.
    n = len(t)
    f = np.fft.rfftfreq(n, 1/SR)
    w = np.exp(-(f/hi)**slope) * (1 - exp(-(f/lo)**2))
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*w, n)
    return x / (x.std()+1.e-12)


def osc(t, freqs, amps, decays, attack=.00065):
    x = np.zeros_like(t)
    for f,a,d in zip(freqs, amps, decays):
        if f < 15500:
            x += a * sin(TAU*f*t + rand(-.8,.8)) * exp(-t/d)
    return x * gate(t, attack, min(.018,t[-1]/4))


class Mix:
    def __init__(self, length, loop=False):
        self.audio = np.zeros((frames(length),2))
        self.loop = loop

    def add(self, start, x, gain=1, pan=0):
        i = frames(start)
        if self.loop:
            i %= len(self.audio)
        pan = np.asarray(pan)
        y = np.column_stack((x*np.sqrt(1-pan), x*np.sqrt(1+pan))) * gain
        k = min(len(x),len(self.audio)-i)
        if k > 0:
            self.audio[i:i+k] += y[:k]
        if self.loop and k < len(x):
            self.audio[:len(x)-k] += y[k:]

    def room(self, wet):
        # A small wood-floored room. Convolution is circular for the score,
        # zero padded for the one-shots. Keep the apparent source in focus.
        t = clock(.78 if self.loop else .235)
        n = len(self.audio)
        size = n if self.loop else n+len(t)
        mono = np.fft.rfft(self.audio.mean(axis=1),size)
        for ch in (0,1):
            ir = fuzz(t,270,5300)*exp(-t/(.127 if self.loop else .044))*edge((t-.012)/.036)
            ir *= .80 / np.linalg.norm(ir)
            for at, a in ((.009,.34),(.016,.31),(.023,-.26),(.037,.21),(.042,-.16),(.061,.12)):
                ir[frames(at+rand(-.002,.002))] += a
            self.audio[:,ch] += wet*np.fft.irfft(mono*np.fft.rfft(ir,size),size)[:n]
        if not self.loop:
            self.audio[-frames(.024):] *= edge(np.linspace(1,0,frames(.024)))[:,None]
        return self.audio


# The little orchestra. Decay constants are in seconds, not beats.
def bar(f, dur, hard=1):
    t = clock(dur+.068)
    # The tuned first overtone, two very short transverse modes, and the box.
    x = osc(t, [f, f*4.012, f*9.38, f*2.71, 523, 812],
            [1,.24*hard,.078*hard,.105,.16,.12],
            [.24*(390/f)**.46,.068,.024,.021,.013,.011],.0013)
    # The underside of the bar couples into the open tube below it.
    p = TAU*f*(t+.00017*(1-exp(-t/.008)))
    x += .153*sin(2*p)*exp(-t/.133) + .084*sin(3.014*p+.35)*exp(-t/.046)
    return (x + .102*hard*fuzz(t,680,4900)*exp(-t/.009))*gate(t,.001,.071)


def key(f,dur,hard=1):
    t = clock(dur+.098)
    x = np.zeros_like(t)
    # A slightly bent, double-struck tongue and the sympathetic rail.
    for h,a,d in [(1,.77,.39),(1.0038,.27,.34),(2.006,.32,.21),
                  (3.023,.17,.12),(5.28,.11,.087),(7.41,.044,.041),(10.6,.034,.016)]:
        if h*f < 13000:
            x += a*(hard if h>2 else 1)*exp(-t/d)*sin(TAU*f*h*t+rand(-.5,.5))
    x += .12*fuzz(t,460,3700)*exp(-t/.009)
    return x*gate(t,.002,.102)


def chime(f,dur,hard=1):
    t = clock(dur)
    return osc(t,[f,1.002*f,2.76*f,5.39*f,8.92*f],
               [.74,.29,.21*hard,.094*hard,.03],[.265,.19,.112,.069,.033],.002)*gate(t,.001,.067)


def string(f,dur,bass=False):
    t = clock(dur+.055)
    x = np.zeros_like(t)
    pick = rand(.185,.28)
    p = TAU*f*(t+.0004*(1-exp(-t/.022))+rand(.000025,.00009)*sin(27*t))
    for h in range(1,14):
        timbre = abs(sin(np.pi*pick*h)) / sin(np.pi*pick)
        a = timbre/h**(1.16 if bass else 1.38)
        d = (.63 if bass else .31)/(1+.24*h)
        x += a*exp(-t/d)*sin(h*(1+.000068*h*h)*p+rand(-.35,.35))
    x += fuzz(t,220 if bass else 760,1800 if bass else 5200)*exp(-t/.013)*.072
    x += .145*sin(TAU*(192 if bass else 456)*t)*exp(-t/.031)
    return x*gate(t,.004 if bass else .0016,.058)


def reed(f,dur,bend=0):
    t = clock(dur+.052)
    breath = fuzz(t,260,4100)
    v = sin(TAU*rand(4.9,5.6)*t+rand(0,TAU))
    cents = -rand(14,48)*exp(-t/.024) + bend*edge((t-dur+.096)/.135)
    p = phase(f*2**((cents+10*v*edge(t/.28))/1200))
    # Reed opens gradually on the longer notes. The breath also modulates the bore.
    press = edge(t/.068)*(1-.48*edge((t-.089)/.26))*(1+.037*v)
    tone = sin(p)+.19*sin(2*p+.4)+(.22+.23*press)*sin(3*p+.7)
    tone += press*(.087*sin(4*p)+.15*sin(5*p+.2)+.06*sin(7*p+.5))
    tone += (.18*exp(-t/.036)+.044*v)*sin(2*p+.2)
    tone *= 1-.21*edge((t-.16)/.32)+.10*edge((t-dur+.14)/.093)
    return (tone*(.84+.16*press+.015*breath)+breath*(.027+.084*exp(-t/.027)))*gate(t,.021,min(dur*.51,.107))


def kick():
    t = clock(.25)
    return (sin(TAU*(77*t+1.52*(1-exp(-t/.015))))*exp(-t/.062)
            + .23*sin(TAU*162*t)*exp(-t/.037)
            + .14*fuzz(t,350,1900)*exp(-t/.012))*gate(t,.0018)


def sand(long=False):
    t = clock(.182 if long else .092)
    return fuzz(t,3100,9700)*gate(t,.042 if long else .013,t[-1]*.74)


def brush():
    t = clock(.188)
    head = osc(t,[238,372,583,981],[.67,.37,.28,.16],[.048,.038,.016,.011])
    return head + .54*fuzz(t,910,6400)*exp(-t/.049)*gate(t,.004)


# Two harmonies per measure. The third of the verse's D7 walks the bass
# chromatically up to G. The bridge answers with a minor subdominant.
VOICES = {
    'F':  ('F2','C3','A3 C4 D4 F4'), 'D': ('D2','A2','A3 C4 D4 F#4'),
    'Ds': ('F#2','A2','A3 C4 D4 F#4'), 'Gm': ('G2','D3','Bb3 D4 F4 G4'),
    'C':  ('C2','G2','Bb3 D4 E4 G4'), 'Am': ('A2','E3','A3 C4 E4 G4'),
    'F7': ('F2','C3','A3 C4 Eb4 F4'), 'Bb': ('Bb2','F2','Bb3 D4 F4 A4'),
    'Bbm':('Bb2','F2','G3 Bb3 Db4 F4'),'Fa':('A2','C3','A3 C4 F4 A4'),
    'A':  ('A2','E3','G3 A3 C#4 E4'), 'Dm': ('D2','A2','A3 C4 D4 F4'),
    'G':  ('G2','D3','B3 D4 F4 G4')
}
VERSE = 'F Ds Gm C Am D Gm/C '
CHANGES = (VERSE+'F/C '+VERSE+'F7 Bb Bbm Fa D Gm A Dm/G Gm/C '+VERSE+'F/C').split()

# Eighth-note grid. Each token is position/pitch, optionally :length in
# eighths. A space in the melody is an invitation for the other player.
THEME = [
    '1A4 2C5 3D5:1.9 5C5 6A4:1.4',
    '0F#4:2.5 3A4 5E4 6D4',
    '1Bb4 2D5 3E5:1.9 5D5 6Bb4',
    '0G4:2.5 3E4:1.6 6F4 7G4',
    '0A4:1.6 2E5 3C5:2.5 6A4',
    '1F#4 2A4 3C5:1.7 5A4 6F#4',
    '0G4:1.6 2Bb4 3A4:1.8 5G4 6E4',
    '0F4:3',
]
SECOND = THEME[:3]+[
    '0G4:2 3E4 5G4 6C5 7D5',
    '0E5:2.5 3C5:2 5A4 7G4',
    '0F#4:1.8 3A4 4C5 5D5:2.4',
    '0Bb4:1.5 2G4 3D5:2 5C5 6E4',
    '0F4:2.6 4A4 5C5 6Eb5:1.3'
]
BRIDGE = [
    '0D5:3.2 4F5:1.5 6D5',
    '0Db5:3.3 4Bb4:1.7 6G4',
    '1A4 2C5 3D5:1.8 5C5 6A4',
    '0F#4:3 5A4 6C5',
    '0Bb4:2.6 3A4 4G4:2.7',
    '1E4 2A4 3C#5:2 5E5 6C#5',
    '0D5:2.6 3A4 4B4:1.8 6D5',
    '0Bb4 1G4 2D4 4E4:1.3'
]
LAST = THEME[:4]+[
    '0A4 1C5 2E5:1.9 4G5:2.2 7E5',
    '0F#5:2.5 3D5 5C5 6A4',
    '0Bb4:1.7 2D5 3C5:2.3 6G4 7E4',
    '0F4:3'
]
ANSWERS = {
    1:'4C5 6A4 7F#4', 3:'1C4 2G4 4Bb4', 7:'3C5 4Bb4 5G4 7E4',
    9:'4D5 5C5 7A4', 11:'0C4 2E4 3G4', 12:'1C4 3E4 4G4',
    15:'2C4 3F4 5A4', 16:'3F4 5A4 7Bb4', 17:'3F4 5G4 7Db4',
    19:'1D4 2F#4 3A4 4C5', 20:'5D4 6F4 7G4', 22:'2F4 3D4 5G4',
    23:'7C5', 25:'3D5 4C5 6A4 7F#4', 27:'1G3 2C4 4E4',
    29:'1A3 2D4 4F#4', 31:'3C4 4E4 5G4 7Bb4'
}


def music():
    m = Mix(SECONDS,True)
    def at(b,s):
        return BEAT*(4*b+s*.5+(.064 if s%2==1 else 0)) + rand(-.008,.008)

    def line(b,score,voice,level,pan,transpose=0):
        for tok in score.split():
            s = int(tok[0])
            name,_,length = tok[1:].partition(':')
            f = pitch(note(name)+transpose)*rand(.9985,1.0015)
            d = float(length or .86)*.5*BEAT
            accent = (1.07 if length else .94)*rand(.94,1.06)
            start = at(b,s)
            if voice == 'reed':
                scoop = -120 if (b,s) in [(17,0),(19,0),(23,4),(13,5),(29,0)] else -12
                x = reed(f,d*.91,scoop)
                start -= .012
            elif voice == 'bar':
                x = bar(f,d*1.48,accent)
            elif voice == 'key':
                x = key(f,d*1.35,accent)
            else:
                x = chime(f,.64)
            m.add(start,x,level*accent,pan)

    for b,score in enumerate(THEME+SECOND+BRIDGE+LAST):
        if b < 8 or b in (18,23,26,27,31):
            line(b,score,'bar',.34,-.13)
        elif 16<=b<23 or b in (12,13,28,29):
            line(b,score,'reed',.192,.10)
        else:
            line(b,score,'key',.258,.13)
        # A grace note on the repeat, and the smallest player in the band
        # comes in a beat late with an octave hiccup before the last chorus.
        if b in (8,26):
            m.add(at(b,1)-.058,bar(pitch(67 if b==8 else 69),.065,.74),.124,-.12)
        if b==23:
            m.add(at(b,6)-.012,key(pitch(76),.074,.72),.108,.32)
        if b in ANSWERS:
            line(b,ANSWERS[b],'key' if b<8 or b>=16 else 'bar',.138,.33 if b<8 else -.36)
        if b in (0,8,24,26):
            line(b,score.split()[2],'bell',.062,.37,12)
        if b in (24,25,28,29,30):
            line(b,score,'bar',.152,-.25,-12)
        if b in (5,14,21,30):
            line(b,score.split()[-2],'bell',.048,.28,12)

        bridge = 16<=b<23
        changes = CHANGES[b].split('/')
        for half in (0,1):
            root,fifth,shape = VOICES[changes[half%len(changes)]]
            pos = half*4
            if b==23 and half:
                continue
            walking = half and b in (3,7,10,13,15,17,19,22,27,31)
            n = note(root if not half or len(changes)>1 else fifth)
            m.add(at(b,pos),string(pitch(n),.82 if bridge else .54,True),.195 if half else .222,-.02)
            if walking:
                nextroot = note(VOICES[CHANGES[(b+1)%32].split('/')[0]][0])
                m.add(at(b,7),string(pitch(nextroot+(-1 if b%3 else 2)),.195,True),.143,0)

            # Strum the backbeats with a few anticipations and missed strokes.
            chord = list(map(note,shape.split()))
            if bridge:
                strokes = [(pos,.52,.053),(pos+1,.32,.044),(pos+3,.33,.04)]
            else:
                strokes = [(pos+2,.155 if b%3 else .24,.074)]
                if (b+half*3)%5 in (1,4) and b!=23:
                    strokes.append((pos+.0 if half==0 else pos+3,.19,.041))
            for s,d,g in strokes:
                if b==31 and s>=6:
                    continue
                start = at(b,s)+.009
                ns = [chord[int((s+half)%4)]] if bridge and s!=pos else chord
                if half:
                    ns = ns[::-1]
                for j,k in enumerate(ns):
                    m.add(start+j*.009,string(pitch(k)*rand(.997,1.003),d),g*rand(.86,1.08),-.41)
        if b==23:
            m.add(at(b,4),brush(),.087,.08)
            continue
        for s in (0,4):
            if not (bridge and s==4):
                m.add(at(b,s),kick(),.157 if s==0 else .109)
            if b not in (7,16,17,31):
                m.add(at(b,s+2)+.012,brush(),(.061 if bridge else .081)*rand(.86,1.1),.19)
        for s in range(8):
            if (s%2==0 and b<8) or (bridge and s%4!=3) or (b in (7,31) and s>4):
                continue
            m.add(at(b,s)-.022,sand(s%4==3),(.023 if s%2 else .012)*rand(.8,1.16),.47)
        if b in (6,15,21,30):
            for s in (5,7,7.5):
                m.add(at(b,s),brush(),.036,-.27)
    return m.room(.204)

# Foley primitives. Change the resonator, the contact material and the
# excitation separately so successive collisions keep their family sound.
def knock(f, decay=.03, bite=1, hollow=1):
    t = clock(4.9*decay)
    x = osc(t, [f,1.61*f,2.57*f,3.92*f,5.18*f,7.1*f],
            [1,.28*hollow,.53*bite,.23,.17*bite,.12],
            [decay,decay*.73,decay*.44,.009,.007,.004],.00038)
    return x + bite*.32*fuzz(t,930,6200)*exp(-t/.0046)*gate(t,.00028)


def scrape(d,lo,hi,a=.1,r=.72):
    t = clock(d)
    return fuzz(t,lo,hi) * gate(t,d*a,d*r)


def slide(d, contour, harmonics=(1,.24,.11), attack=.004, release=.055, vibrato=0):
    t = clock(d)
    p = phase(np.interp(t,np.linspace(0,d,len(contour)),contour)*(1+vibrato*sin(42*t)))
    return sum(a*sin((i+1)*p+.14*i) for i,a in enumerate(harmonics))*gate(t,attack,release)


def bubble(f,d=.077,up=1.7):
    t = clock(d)
    p = phase(f*(1+(up-1)*(1-exp(-4*t/d))**2))
    skin = .11*fuzz(t,760,min(7200,4*f))*exp(-t/.006)
    return (sin(p)+.18*sin(2.03*p)+skin)*exp(-3.9*t/d)*gate(t,.00085,d*.2)


def brass(f,d):
    t = clock(d)
    return osc(t,[f,f*1.006,f*1.47,f*2.62,f*4.21,f*5.92,f*7.69],
               [.68,.37,.32,.42,.25,.21,.09],np.array([.24,.21,.16,.14,.086,.04,.022])*d/.42)


def coil(d,up):
    t = clock(d)
    u = t/d
    p = phase((176+310*(u if up else 1-u)**1.45)*(1+.022*sin(96*t)))
    return (sin(p+.95*sin(2*p))+.26*sin(4*p)+.22*sin(6*p))*gate(t,.023,.039)*(.34+.66*u)


def effects():
    m = Mix(.12)
    # Short button travel, then a higher, rounded detent on release.
    m.add(0,knock(912,.009,.35),.62,-.09)
    m.add(.024,bubble(1072,.072,1.33),.79,.09)
    m.add(.025,knock(1470,.009,.31),.19,.04)
    yield 'tap',m,.09,-24

    m = Mix(.25)
    for j,f in enumerate((421,314)):
        at = j*.11
        m.add(at,slide(.085+j*.05,[f*1.04,f,f*.98,f*.9],(1,.29,.54,.12,.095),.008,.046),.73)
        m.add(at,knock(f*1.5,.012,.42),.39,.06)
        m.add(at,slide(.071+j*.041,[f*2.05,f*1.92,f*1.8],(1,.17),.019,.048),.16,-.12)
    yield 'nope',m,.074,-17

    for i,(f,hard) in enumerate(((486,.92),(531,1.03),(456,1.12))):
        m = Mix(.20)
        m.add(0,scrape(.069,590,4400,.19,.81),.18,-.22)
        m.add(.004,knock(f*.52,.032,.67),.82)
        m.add(.007,knock(f*1.89,.026,hard),1,.09)
        m.add(.008,brass(f*3.09,.143),.19,-.08)
        m.add(.023,slide(.112,[451,344,220],(1,.29),.002,.11),.21,.22)
        yield 'hit'+str(i+1),m,.13,-20.7+.22*i

    for i,(f,d) in enumerate(((553,.021),(612,.019),(527,.024),(581,.022))):
        m = Mix(.14)
        m.add(0,knock(f,d,.62,rand(.61,1.24)),1,rand(-.09,.09))
        m.add(.003+i*.0006,knock(f*.59,d*1.19,.31),.53,.08)
        # Very short off-axis contact, above the tune, audible on small speakers.
        m.add(.0013,knock(2.37*f,.009,.29),.41,-.075)
        yield 'wall'+str(i+1),m,.109,-23.7+rand(-.34,.34)

    for i,f in enumerate((186,219)):
        m = Mix(.4)
        t = clock(.39)
        # Head tension drops under the beater, then the spring kicks back.
        p = phase(f*(1+.79*exp(-t/.022)+.64*edge((t-.063)/.177)))
        x = sin(p)+.48*sin(1.59*p+.6)*exp(-t/.081)+.34*sin(2.14*p)*exp(-t/.054)
        m.add(0,x*exp(-t/.113)*gate(t,.001,.054))
        m.add(0,knock(791-i*72,.024,.81),.52,-.1)
        m.add(.014,scrape(.122,400,4700,.036,1),.087,.2)
        m.add(.067,slide(.26,[f*1.5,f*1.61,f*2.8,f*3.04],(1,.23),.082,.143),.198,.14)
        yield 'drum'+str(i+1),m,.167,-15.8

    m = Mix(.5)
    m.add(0,scrape(.314,970,6700,.021,.94),.14,-.09)
    m.add(0,bubble(395,.12,2.2),.91)
    for j in range(32):
        at = rand(.006,.294)
        m.add(at,bubble(rand(720,2780),rand(.012,.062),rand(1.2,1.79)),rand(.061,.25),rand(-.48,.48))
    for at,f in [(.057,682),(.113,538),(.226,908),(.34,1263)]:
        m.add(at,bubble(f,.109,2.12),.63,at*1.8-.27)
    yield 'wet',m,.14,-17.7

    m = Mix(.50)
    m.add(0,knock(281,.026,.37),.57)
    m.add(0,slide(.42,[348,446,356,260,216,193,154],(1,.52,.26,.12),.023,.168,.065),.54)
    m.add(.01,scrape(.31,390,2020),.089)
    for i,(at,f) in enumerate(((.017,437),(.06,591),(.097,514),(.184,330),(.292,251),(.371,335))):
        m.add(at,bubble(f,.09+i*.008,1.62+i*.17),.7,(-1)**i*.16)
    yield 'honey',m,.099,-17.5

    m = Mix(.45)
    m.add(0,knock(1568,.009,.43),.135)
    m.add(0,coil(.131,False),.52)
    m.add(0,scrape(.121,640,7100,.91,.08),.21,-.2)
    m.add(.093,knock(312,.029,1.24),.99)
    m.add(.095,brass(1047,.34),.84,.12)
    m.add(.112,brass(1566,.244),.33,-.18)
    yield 'cling',m,.116,-15.7

    m = Mix(.25)
    m.add(0,knock(264,.021,.31),.64)
    m.add(0,scrape(.049,510,2860,.027,.93),.34)
    for i in range(10):
        m.add(rand(.004,.064),bubble(rand(368,931),rand(.019,.051)),rand(.22,.43),rand(-.29,.29))
    m.add(.034,slide(.143,[530,357,201,157],(1,.5,.18),.011,.096),.54)
    m.add(.137,bubble(294,.09,2.85),.81)
    yield 'stick',m,.069,-18.1

    m = Mix(.40)
    for i,(at,d) in enumerate(((0,.186),(.159,.23))):
        t = clock(d)
        x = fuzz(t,560,4100)+.39*fuzz(t,3210,9400)
        m.add(at,x*gate(t,.021 if i==0 else .044,.128)*(.77+.21*sin(TAU*34*t+sin(102*t))),.26,
              (-1)**i*np.linspace(-.51,.51,len(t)))
        m.add(at,slide(d,[697,869,1131] if i else [980,740,592],(1,.18),.058,.118,.036),.092)
    yield 'dry',m,.10,-18.4

    m = Mix(.5)
    m.add(0,knock(851,.012,.5),.48,-.19)
    m.add(.002,coil(.41,True),.303)
    m.add(.024,slide(.376,[734,812,1088,1480],(1,.18),.251,.036,.014),.119,.15)
    # Paper spool teeth speed up and move past the ear.
    for i in range(24):
        u = i/24
        at = .39*(1-(1-u)**1.62)
        pan = .47*sin(u*TAU*2.6)
        m.add(at,scrape(.023,1620,7440,.07,.89),.22,pan)
        m.add(at,knock(634+461*u,.006,.76),.22,pan)
    m.add(.397,brass(784,.10),.46,.12)
    yield 'magnet',m,.098,-17.1

    m = Mix(.60)
    m.add(0,knock(736,.024),.7)
    m.add(.046,knock(419,.019),.69,-.16)
    m.add(.065,scrape(.41,280,2330,.26,.41),.084)
    t = clock(.388)
    motor = slide(.388,[143,186,204,216,201,154],(.48,.38,.32,.22,.19,.12,.07),.054,.069,.017)
    teeth = np.array([.089,.149,.195,.235,.272,.307,.347,.396,.444])
    # Let the pinion load and release in time with the nine wooden teeth.
    m.add(.082,motor*(.76+.24*sin(TAU*np.interp(t+.082,teeth,np.arange(9)))),.23)
    for j,at in enumerate(teeth):
        m.add(at,knock(rand(520,584),.009,.68),.41,at-.26)
        m.add(at+.009,knock(959 if j%2 else 847,.006,.52),.16,.26-at)
    m.add(.461,knock(251,.03,.82),1,.19)
    m.add(.489,knock(503,.021,.64),.55,.12)
    yield 'door',m,.12,-16.9

    m = Mix(.6)
    m.add(0,knock(384,.042,.54,2.4),.77,-.31)
    m.add(0,slide(.137,[793,523,376],(1,.09,.34),.009,.122),.44,-.29)
    t = clock(.523)
    p = phase(np.interp(t,[0,.045,.24,.371,.523],[665,402,266,319,753]))
    hollow = sin(p)+.37*sin(3*p)+.119*sin(5*p)
    # Turbulence excites a comb of standing waves inside the tube.
    jet = fuzz(t,490,4340)
    air = jet.copy()
    for k in range(1,19):
        air[k*98:] += .848**k*jet[:-k*98]
    pan = np.linspace(-.62,.62,len(t))
    m.add(0,(.19*hollow+.133*air)*gate(t,.039,.064)*(.8+.19*sin(44*t)),1,pan)
    m.add(.478,bubble(438,.115,2.4),.76,.34)
    m.add(.48,scrape(.103,890,4270,.04,.9),.14,.28)
    yield 'pipe',m,.184,-16.8

    m = Mix(.8)
    m.add(0,knock(692,.018,.59),.42)
    t = clock(.576)
    fall = slide(.576,[916,1047,985,801,571,390,238,115],(1,.15,.091),.03,.129,.015)
    m.add(.001,fall*(1+.089*sin(38*t)+.087*fuzz(t,610,1890)),.432,.12*sin(10*t))
    m.add(0,scrape(.505,370,3100,.096,.72),.105,-.16)
    m.add(.532,knock(149,.049,.44,1.52),.93)
    m.add(.533,scrape(.183,170,1680,.035,.89),.26,.16)
    m.add(.645,knock(211,.026,.41),.38,.09)
    yield 'pit',m,.199,-16.1

    m = Mix(.8)
    # Lip, cavity, bottom, four progressively faster contacts and a settling roll.
    m.add(0,knock(1107,.024,.93),.84,-.15)
    m.add(.017,knock(806,.027,.89),.43,.14)
    m.add(.03,scrape(.102,510,2850),.115)
    for at,f,g,p in ((.079,362,1,-.06),(.142,662,.78,.22),(.194,489,.71,-.21),
                     (.239,571,.55,.14),(.271,473,.45,-.12),(.295,431,.33,.078),
                     (.317,471,.26,-.047),(.334,402,.17,.04)):
        m.add(at,knock(f,.029,.75,1.72),g,p)
        m.add(at,osc(clock(.206),[311,624,993,1428],[.71,.78,.51,.31],
                     [.058,.039,.032,.026]),g*.63,-p*.5)
    m.add(.089,knock(196,.056,.44),.78)
    m.add(.081,slide(.149,[847,770,702,648],(1,.19,.11),.003,.129),.304)
    m.add(.293,chime(pitch(84),.49),.29,.23)
    m.add(.36,chime(pitch(89),.427),.183,-.18)
    yield 'cup',m,.177,-14.7

    m = Mix(.70)
    m.add(0,knock(1051,.021,.42),.39)
    m.add(0,chime(pitch(81),.69),.87,.04)
    m.add(.046,chime(pitch(93),.54),.35,-.26)
    m.add(.095,chime(pitch(100),.43),.17,.29)
    m.add(.171,chime(pitch(105),.30),.081,-.38)
    m.add(.025,scrape(.297,4320,10700,.33,.63),.032,.21)
    yield 'star',m,.187,-16.7

    m = Mix(2.2)
    # The opening three notes, squeezed together, then a leap off the spring.
    for i,(at,n,d) in enumerate(((0,69,.18),(.146,72,.18),(.27,74,.36),(.577,72,.18),
                                (.727,77,.21),(.886,81,.19),(1.064,84,1.04))):
        m.add(at,bar(pitch(n),d),.52,-.16)
        m.add(at+.007,key(pitch(n),d),.38,.16)
        if i in (2,4,6):
            m.add(at,chime(pitch(n+12),.86),.22,.28)
    for at,n,chord in [(0,41,[57,60,65]),(.55,48,[55,58,64]),(1.06,41,[57,60,62,65])]:
        m.add(at,string(pitch(n),.46,True),.52)
        m.add(at,kick(),.4)
        for j,k in enumerate(chord):
            m.add(at+j*.016,string(pitch(k),.33 if at<1 else .86),.226,-.34)
    for j in range(5):
        m.add(.634+.078*j,brush(),.069+.024*j,.24)
    m.add(1.054,scrape(.61,3400,10400,.022,.978),.076,-.2)
    for j,n in enumerate([81,84,89,93]):
        m.add(1.28+j*.083,chime(pitch(n),.631),.248-j*.033,-.34+j*.21)
    yield 'win',m,.226,-13.9

    m = Mix(1.7)
    for i,(at,n,d) in enumerate(((0,69,.15),(.166,68,.131),(.339,67,.242),
                                  (.663,61,.35),(1.087,60,.23))):
        m.add(at,bar(pitch(n),d,.68),.55,-.19)
        m.add(at,reed(pitch(n-12),d,-256 if i==3 else -52),.439,.13)
        m.add(at,string(pitch(n-24),d,True),.217)
        m.add(at+.015,key(pitch(n),d,.77),.208,.23)
    m.add(1.314,knock(323,.037,.32),.422,-.16)
    m.add(1.413,bubble(409,.179,2.11),.454,.17)
    yield 'lose',m,.176,-15.1


def short_level(x):
    # K-weighting at 44.1 kHz. Compare the strongest tenth of a second,
    # including the attack, even on sounds too short for an EBU block.
    n = len(x)+2048
    z = exp(-1j*TAU*np.fft.rfftfreq(n))
    h = (1.53084123-2.650979995*z+1.169079079*z*z)/(1-1.663655114*z+.712595428*z*z)
    h *= (1-2*z+z*z)/(1-1.98916967*z+.989199036*z*z)
    y = np.fft.irfft(np.fft.rfft(x,n,axis=0)*h[:,None],n,axis=0)
    e = np.cumsum(np.sum(y*y,axis=1))
    k = SR//10
    return -.691+10*np.log10(np.max(e[k:]-e[:-k])/k)


def save(folder,name,x):
    # TPDF dither only above the silence threshold.
    dither = rng.random(x.shape)-rng.random(x.shape)
    pcm = np.rint(32767*x+dither*np.minimum(1,abs(x)*65536)).astype('<i2')
    with wave.open(str(folder/(name+'.wav')),'wb') as stream:
        stream.setparams((2,2,SR,len(x),'NONE',''))
        stream.writeframes(pcm.tobytes())


def round_tips(x,ceiling):
    # Only bend the tallest transients. Leave headroom for simultaneous events.
    knee = .72*ceiling
    over = np.maximum(abs(x)-knee,0)
    return x+np.sign(x)*((ceiling-knee)*np.tanh(over/(ceiling-knee))-over)


def master(x):
    # Measure once before the final trim. Feed PCM directly to the meter.
    y = .865*np.tanh(.655*x/.865)
    meter = subprocess.run(['/opt/homebrew/bin/ffmpeg','-hide_banner','-nostats',
        '-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0',
        '-af','ebur128=framelog=verbose','-f','null','-'],
        input=y.astype('<f4').tobytes(),stderr=subprocess.PIPE,check=True)
    measured = float(re.findall(rb'I:\s+(-?[0-9.]+) LUFS',meter.stderr)[-1])
    return round_tips(y*10**((-18-measured)/20),.477)


def render(folder):
    global rng
    rng = np.random.default_rng(SEED)
    folder.mkdir(exist_ok=True,parents=True)
    x = music()
    save(folder,'toys',master(x))
    meta = dict(toys=dict(bpm=BPM,beats_per_bar=4,bars=BARS,seconds=SECONDS))
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')
    for name,m,wet,target in effects():
        x = m.room(wet)
        x *= 10**((target-short_level(x))/20)
        top = min(.806,.79*10**((target+15)/20))
        y = top*np.tanh(x/top)
        y *= min(10**((target-short_level(y))/20),.803/np.max(abs(y)))
        ceiling = {'cup':.333,'win':.286,'star':.198}.get(name,.44)
        save(folder,name,round_tips(y,ceiling))


if __name__ == '__main__':
    render(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
