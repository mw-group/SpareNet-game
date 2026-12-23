#!/opt/homebrew/bin/python3
"""Snowball Run. Render the two circular scores and all the one-shots."""
from pathlib import Path
import json
import math
import re
import sys
import time
import wave

import numpy as np

SR = 44100
TAU = math.tau
SEED = 571320
rng = np.random.default_rng(SEED)
FF = np.fft.rfft
IFF = np.fft.irfft
sin = np.sin
exp = np.exp


def frames(sec):
    return round(SR * sec)


def clock(sec):
    return np.arange(frames(sec)) / SR


def pitch(name):
    if isinstance(name, str):
        return 12 * (1 + int(name[-1])) + 'C D EF G A B'.index(name[0]) + name.count('#') - name.count('b')
    return name


def hz(note):
    return 440 * 2 ** ((pitch(note) - 69) / 12)


def phase(freq):
    return np.cumsum(freq) * (TAU / SR)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def gate(t, attack=.002, release=.01):
    return smooth(t / attack) * smooth((t[-1]-t) / release)


def power2(n):
    return 1 << (n-1).bit_length()


def air(t, lo, hi):
    """A new band of random air, with smooth skirts, unit RMS."""
    n = power2(len(t))
    f = np.arange(n//2+1) * (SR/n)
    shape = (1 + (lo / (f+1))**4)**-.5 * (1+(f/hi)**6)**-.5
    x = IFF(FF(rng.standard_normal(n))*shape)[:len(t)]
    return x / (x.std()+1e-9)


def irregular(t, rate):
    n = max(3, math.ceil(rate*t[-1])+1)
    return np.interp(t, np.linspace(0,t[-1],n), rng.normal(0,1,n))


def modes(t, frequencies, amplitudes, fades, detune=0):
    x = np.zeros(len(t))
    for f, a, d in zip(frequencies, amplitudes, fades):
        if f < 17500:
            x += a * sin((TAU*f*rng.uniform(1-detune,1+detune))*t + rng.uniform(-1,1)) * exp(-t/d)
    return x


class Mix:
    def __init__(self, seconds, loop=False):
        self.buf = np.zeros((frames(seconds),2))
        self.send = np.zeros_like(self.buf)
        self.loop = loop

    def put(self, sec, mono, volume=1, pan=0, wet=.16):
        k = frames(sec)
        p = min(1,max(-1,pan))
        x = (volume*mono[:,None]) * np.sqrt([1-p,1+p])
        n = len(self.buf)
        if self.loop:
            k %= n
        elif k < 0:
            x, k = x[-k:], 0
        while len(x) and k < n:
            chunk = x[:n-k]
            self.buf[k:k+len(chunk)] += chunk
            if wet:
                self.send[k:k+len(chunk)] += wet*chunk
            if not self.loop:
                break
            x, k = x[len(chunk):], 0

    def room(self, rt):
        # Two different diffuse tails fed by a mono send. Fold the complete
        # convolution into the loop, including the last partial FFT block.
        dry = self.send.mean(axis=1)
        t = clock(rt*1.22)
        n = power2(2*len(t))
        step = n-len(t)+1
        for side in range(2):
            h = (.72*air(t,150,3600)+.28*air(t,350,7000)*exp(-t*7/rt))
            h *= exp(-6.91*t/rt)*smooth((t-.019)/.029)
            h *= .78 / np.linalg.norm(h)
            for j, ms in enumerate([13,21,32,40,57,73]):
                h[frames(ms*.001+rng.uniform(0,.005))] += (.38-.042*j)*(-1)**(j+side)
            ir = FF(h,n)
            for k in range(0,len(dry),step):
                mono = dry[k:k+step]
                piece = IFF(FF(mono,n)*ir)[:len(mono)+len(t)-1]
                stop = min(len(piece),len(dry)-k)
                self.buf[k:k+stop,side] += piece[:stop]
                if self.loop:
                    self.buf[:len(piece)-stop,side] += piece[stop:]


# The struck and plucked family share a resonant wooden body. Hammered
# strings have stretched partials and paired courses with slow beating.
def plucked(kind, f, length, vel):
    # Natural decay, stiffness, partial weights, finger/hammer attack
    decay, stiff, weights, onset = {
        'felt': (.92,.00016,[1,.54,.32,.213,.139,.092,.072,.058,.033,.021],.003),
        'pick': (.43,.00004,[1,.61,.22,.075,.16,.1,.045,.07,.04],.0016),
        'pizz': (.19,.00011,[1,.65,.43,.16,.05,.08,.09],.0027),
        'bass': (.32,.00008,[.85,.96,.58,.34,.13,.07,.1,.046],.005),
        'box': (.43,.0006,[1,.19,.035,.14,.013,.042],.0018),
    }[kind]
    decay *= (320/max(f,175))**.38
    t = clock(min(decay*5, length+(.24 if kind in ('felt','box') else .09)))
    base = TAU*f*t + (.016*f/220)*(1-exp(-t*60))
    x = np.zeros_like(t)
    for h, level in enumerate(weights,1):
        if h*f >= 16500:
            continue
        a = base*(h*(1+stiff*(h*h-1))) + rng.uniform(-.42,.42)
        tone = sin(a)
        if kind == 'felt':
            tone = .58*tone+.42*sin(a*1.00165)
        d = decay/(1+.42*(h-1)**1.21)
        x += level * (vel**.65 if h>2 else 1) * tone * exp(-t/d)
    if kind == 'box':
        x += .13*sin(TAU*f*3.025*t)*exp(-t/.095)
    m = min(len(t), frames(.085))
    x[:m] += (.136*air(t[:m],750,4300)+.13*sin(TAU*318*t[:m]))*exp(-65*t[:m])
    return x * gate(t,onset,min(.14, t[-1]*.32))


# Dynamic reed, flute, bellows, horn and bowed string spectra. A soft core
# speaks before the upper harmonics, each player breathes independently.
def sustained(kind, f, length, vel):
    partials, attack, release, depth, hiss = {
        'reed': ([1,.19,.52,.09,.20,.042,.066,.03,.026],.023,.051,.0034,.040),
        'flute': ([1,.28,.092,.038,.026],.031,.074,.005,.095),
        'horn': ([.80,1,.53,.29,.16,.105,.052,.028],.068,.12,.0027,.026),
        'bellows': ([1,.61,.41,.28,.12,.085,.079,.051,.037,.028],.035,.054,.001,.018),
        'bow': ([1,.65,.53,.35,.22,.17,.145,.106,.075,.085,.048,.027],.139,.18,.005,.048),
    }[kind]
    attack = min(attack, length*.37)
    t = clock(length+release)
    x = np.zeros_like(t)
    num = {'bow':4,'bellows':2}.get(kind,1)
    for i in range(num):
        dev = (i-(num-1)*.5)*.0042 + rng.normal(0,.00075)
        vib = sin(TAU*rng.uniform(4.65,5.65)*t+rng.random()*6)*depth*smooth(t/.27)
        p = phase(f*(1+dev+vib+.0012*irregular(t,17)-.016*exp(-t/.021)))
        core, bright = np.zeros_like(t), np.zeros_like(t)
        for h,a in enumerate(partials,1):
            if h*f < 14000:
                lane = core if h<=2 else bright
                lane += a*sin(h*p+rng.random()*TAU)
        x += (core+bright*(.38+.6*vel*smooth(t/(attack*1.65)))*exp(-.35*t))*(1+.035*irregular(t,20))
    x /= math.sqrt(num)
    x += hiss*air(t,max(700,f*1.6),4800)*(.65+1.45*exp(-t/.05))
    env = gate(t,attack,release)
    if kind == 'bow':
        env *= .65+.35*sin(np.pi*t/t[-1])
    else:
        env *= .87+.13*exp(-t/.14)+.055*sin(t*TAU*4.9)*smooth(t/.25)
    return x*env


def voice(kind, note, seconds, vel=1):
    f = hz(note)*rng.uniform(.9991,1.0009)
    if kind in ('felt','pick','pizz','bass','box'):
        return plucked(kind,f,seconds,vel)
    return sustained(kind,f,seconds,vel)


def drum(kind):
    if kind == 'boot':
        t = clock(.32)
        p = phase(76+97*exp(-t/.021))
        x = (sin(p)+.52*sin(2*p)+.21*sin(3*p))*exp(-t/.082)+.26*air(t,340,2000)*exp(-t/.014)
    elif kind == 'brush':
        t = clock(.214)
        x = .6*air(t,930,5700)*exp(-t/.058)+.4*air(t,230,760)*exp(-t/.05)
        x += .58*sin(1250*t)*exp(-t/.042)
    elif kind == 'rim':
        t = clock(.105)
        x = modes(t,[532,811,1365,2208],[.7,.4,.48,.21],[.029,.026,.015,.01],.03)+.23*air(t,800,5100)*exp(-t/.01)
    elif kind == 'sleigh':
        t = clock(.237)
        x = np.zeros_like(t)
        for i in range(4):
            o = frames(rng.uniform(.001,.024))
            x[o:] += modes(t[:-o], [2700,4200,5960,8100],[.2,.23,.13,.07],[.04,.055,.06,.03],.19)*smooth(t[:-o]/.001)
    else:
        t = clock(.099)
        x = air(t,3400,9800)*exp(-t/.034)*smooth(t/.012)
    return x*gate(t,.0015,.018)

# Each entry is a bass pair followed by a close voicing, low to high.
CHORD = {k:v.split() for k,v in {
    'G':'G2 D3 B3 D4 G4', 'GB':'B2 D3 G3 B3 D4', 'GD':'D3 A2 G3 B3 D4',
    'C':'C3 G2 G3 C4 E4', 'CM':'C3 G2 B3 E4 G4', 'D':'D3 A2 A3 D4 F#4',
    'D7':'D3 A2 C4 F#4 A4', 'Ds':'D3 A2 C4 G4 A4', 'DC':'C3 A2 A3 D4 F#4',
    'E':'E2 B2 G3 B3 E4', 'A7':'A2 E3 G3 C#4 E4', 'Am':'A2 E3 G3 C4 E4',
    'Bm':'B2 F#3 A3 D4 F#4', 'B7':'B2 F#3 A3 D#4 F#4',
    'F':'F2 C3 A3 C4 F4', 'Cm':'C3 G2 G3 C4 Eb4',
}.items()}

# Durations are in eighths. A dot pops a note off early, a dash joins
# into the next breath. The hook vaults from G to high D, then tumbles.
A = [
 ('G',     'B4:3 G4. D5:2 B4 A4'),
 ('C',     'G4:2 E4:3 D4 E4 G4'),
 ('GB',    'B4:3 G4. E5:2 D5 B4'),
 ('D',     'A4:4. r D4 F#4 A4'),
 ('E',     'G4 B4:2 D5- E5:2 B4. G4'),
 ('A7',    'A4:2 C#5:2 E5:3 C#5'),
 ('Am D7', 'C5:2 B4 A4 F#4:2 A4:2'),
 ('G D',   'G4:4. r D4 G4 A4'),
]
ANSWER = [
 ('G',     'B4:3 G4. D5:2 B4 A4'),
 ('C',     'G4:2 E4:2. r G4 A4 B4'),
 ('Am',    'C5:3 A4. E5:2 D5 C5'),
 ('B7',    'B4:3- D#5 F#5:2. D#5 B4'),
 ('E',     'E5:3- D5 B4:2 G4. B4'),
 ('C A7',  'C5:2 E5:2 C#5 A4:2. E4'),
 ('GD D7', 'G4 B4 D5:2 C5 A4 F#4 D4'),
 ('G',     'G4:5. r:2 D5'),
]
OPEN = [
 ('CM',    'E5:6- D5 B4'),
 ('DC',    'A4:5- F#4 A4 D5'),
 ('Bm',    'D5:6- A4 B4'),
 ('E',     'G4:4. r B4 D5 G5'),
 ('Am',    'E5:5- C5 B4 A4'),
 ('GB',    'D5:4- B4:3 G4'),
 ('C A7',  'G4:2 E4 G4 A4:2 C#5:2'),
 ('Ds D7', 'D5:4. r D4 F#4 A4'),
]
CHASE = [
 ('G',     'B4. G4. D5:2. r B4 D5 G5'),
 ('D',     'F#5:2 D5:2. A4. F#4. D4:2'),
 ('E',     'G4. B4. E5:2. r G4 B4 D5'),
 ('Bm',    'F#5:2 D5:2. B4. A4. F#4:2'),
 ('C',     'E4 G4 C5 E5 G5:2 E5:2'),
 ('Cm',    'Eb5:3- D5 C5:2 G4:2'),
 ('GD D7', 'B4:2 D5 B4 A4 C5 A4 F#4'),
 ('G D7',  'G4:3. D4 G4:2 A4:2'),
]
LAST = A[:4]+[
 ('C',     'E5:3- D5 C5:2 G4. C5'),
 ('A7',    'E5:2 C#5:2 A4:2. E5:2'),
 ('GD D7', 'D5 B4 G4 B4 C5 A4 F#4 A4'),
 ('G D7',  'G4:3. r r D4 G4 A4'),
]
HUT = A + ANSWER[:5] + [
 ('C Cm',  'E5:2 C5:2 Eb5:3 G4'),
 ('GD D7', 'B4:2 D5:2 C5 A4 F#4 A4'),
 ('G D7',  'G4:4. r D4 G4 A4'),
]
SLOPE = A + ANSWER + OPEN + CHASE + LAST
MUSIC = {'hut':(84,HUT), 'slope':(150,SLOPE)}
LEVEL = dict(reed=.756, flute=.802, felt=.88, pick=.84, bass=1.09, pizz=.93,
             box=.74, horn=.465, bellows=.5, bow=.391)
PAN = dict(reed=-.075,flute=.13,felt=-.11,pick=.4,bass=-.02,pizz=-.31,
           box=.34,horn=-.23,bellows=.26,bow=-.42)


def score(name):
    bpm, chart = MUSIC[name]
    hut = name == 'hut'
    unit = 30/bpm
    mix = Mix(len(chart)*8*unit, True)

    def at(b):
        return unit*(b+(.125 if hut else .095)*math.sin(b*math.pi/2)**2)

    def play(k,b,n,d,v,pan=None,wet=.24,delay=0):
        dur = at(b+d)-at(b)
        v *= rng.uniform(.945,1.055)
        if hut:
            if k=='bow':
                v *= 1.24
            elif k=='pick' and int(b)%8 in (3,7):
                v *= 1.11
        else:
            section = int(b//64)
            if section==2:
                v *= .84 + .13*max(0,(b-168)/24)
            elif section>=3:
                v *= 1.048
        sound = voice(k,n,dur,v)
        mix.put(at(b)+rng.normal(0,.005)+delay,sound,LEVEL[k]*v,
                PAN[k] if pan is None else pan,wet)

    def line(k,bar,notes,v,shift=0,pan=None):
        pos = 0
        for word in notes.split():
            key, count, art = re.fullmatch(r'([A-G][b#]?\d|r)(?::(\d+))?([.-]?)',word).groups()
            d = int(count or 1)
            if key != 'r':
                length = d*{'.':.54,'-':1,'':.88}[art]
                vel = v * (1.05 if pos==0 else .9 if pos%2 else 1)
                play(k,8*bar+pos,pitch(key)+shift,length,vel,pan,.25 if hut else .22)
            pos += d
        assert pos == 8, notes

    def hit(k,b,v,p=0):
        mix.put(at(b)+rng.normal(0,.004),drum(k),v*(1.67 if hut else 1.45)*rng.uniform(.9,1.1),p,.145)

    # Independent inner parts give short replies in the gaps left by the tune.
    replies = {
        1:'r:3 C4 E4:2 r:2', 3:'r:2 F#4 A4 D5:2 r:2',
        7:'r:2 B4 A4 F#4:2 r:2',9:'r:2 C4 E4 G4:2 r:2',
        12:'r:4 E4 G4 B4:2',15:'r:2 D4 G4 B4:3 r',
    }
    for i,(ch,mel) in enumerate(chart):
        first = pitch(mel.split()[0].split(':')[0].rstrip('.-'))
        b = i*8
        s = i//8
        j = i%8
        if hut:
            line('felt' if s==0 else 'reed',i,mel,1 if s==0 else .86)
            if j in (0,2,5):
                play('box',b,first+12,2,.36,wet=.43)
            if i in replies and i<14:
                line('reed' if not s else 'felt',i,replies[i],.5,pan=.21)
        else:
            lead = ['reed','flute','horn','reed','reed'][s]
            line(lead,i,mel,[1,1.03,1.02,1,1.02][s],-12 if s==2 else 0)
            if s == 1:
                line('pizz',i,mel,.46,-12,-.36)
            if s == 2:
                # Long notes, broad stereo strings, a flute takes the high ridge.
                line('bow',i,mel,1.05,0,.32)
                if j in (0,2,4,5):
                    play('flute',b,first+12,3.7,.32,.18,.46)
            if i in replies:
                line('pick' if s==1 else 'flute',i,replies[i],.68,pan=.26)
            if s==3 and j<4:
                line('box',i,mel,.42,12)
            if s==4:
                harmony = [
                    'G4:3 D4. B4:2 G4 F#4','E4:2 C4:3 B3 C4 E4',
                    'G4:3 D4. B4:2 B4 G4','F#4:4. r:4',
                    'C5:3 B4 G4:2 E4. G4','C#5:2 A4:2 E4:2. C#5:2',
                    'B4 G4 D4 G4 A4 F#4 D4 F#4','D4:3. r:5'][j]
                line('flute',i,harmony,.59,pan=.25)
            if s in (0,1,4) and j in (0,2,4,6):
                play('box',b,first+12,2,.49,wet=.33)
        parts = ch.split()
        for h,key in enumerate(parts):
            width = 8//len(parts)
            root,fifth,*tri = map(pitch,CHORD[key])
            start = b+width*h
            valley = not hut and s==2
            play('bass',start,root,3.6 if hut or valley else 2.38,.86 if hut else 1)
            if width==8:
                play('bass',start+4,fifth,2.3,.57 if valley else .76)
            if hut:
                for a,q in enumerate(([root+12,tri[1],tri[0],tri[2],fifth+12,tri[1],tri[0],tri[1]]
                                      if i%2==0 else [root+12,tri[0],tri[2],tri[1],tri[0],tri[2],tri[1],tri[0]])[:width]):
                    if a!=7 or j not in (3,7):
                        if i in (1,3,6,8,10,12,14) and a in (5,7):
                            q += 12
                        play('pick',start+a,q,2.3,.45 if a%2==0 else .34,delay=.012)
            elif valley:
                for a in range(width):
                    q = [root+12,*tri,tri[0]+12,tri[1]+12,tri[2]+12,tri[1]+12][a]
                    play('felt',start+a,q,3.8,.44-.021*a,.29,.41)
            else:
                # The backbeat starts as a two-finger chop and grows a bellows part.
                for a in range(2,width,4):
                    if j==7 and a==6:
                        continue
                    for r,q in enumerate(tri):
                        play('pizz',start+a,q,1.12,.48 if r<2 else .36,delay=.009*r)
                        if s in (1,4) or (s==3 and j>3):
                            play('bellows',start+a,q,1.28,.36,delay=.004*r)
                if (s or j>=4) and not (j==7 and h==1):
                    for a in range(1,width,2):
                        play('pick',start+a,tri[((a//2)+i)%3],1,.37,.44)
                if s>=3 and width==8:
                    play('bass',start+7,root+12,.75,.48)
            if valley or (hut and 4<=i<=13) or (not hut and (i in (12,13,14) or i>=36)):
                for r,q in enumerate(tri):
                    play('bow',start,q-12 if r==0 else q,width-.23,
                         .57 if valley else .32,[-.56,-.32,.53][r],.39)
        if hut:
            if i>=4 and i!=15:
                hit('brush',b+2,.106,-.32)
                hit('brush',b+6,.14,-.27)
                hit('sleigh',b+5,.066,.43)
        elif s==2 and j<6:
            hit('boot',b,.53)
            hit('brush',b+4,.24,.2)
            hit('sleigh',b+4,.134,-.36)
        else:
            for a in (0,4):
                hit('boot',b+a,.76 if s<3 else .86)
                if j!=7 or a==0:
                    hit('brush',b+a+2,.33 if s else .25,-.18)
                    if s>=3 or i in (5,6,10,12):
                        hit('rim',b+a+2,.22,.16)
            for a in range(8):
                if (j==7 and a>=4) or (i<4 and a%2):
                    continue
                hit('hat',b+a,.112 if a%2==0 else .077,.22)
                if (a in (2,6) and i>=4) or (s>=3 and a%2):
                    hit('sleigh',b+a,.108 if a%2 else .17,-.37)
            if j==7:
                for a in [4.5,5,6,6.5,7]:
                    hit('brush',b+a,.16+.046*(a-4),.2*(a-6))
            if s>=3 and j in (1,3,5,6):
                hit('boot',b+3,.44)
    if not hut:
        # Brushes sweep into the valley. A roll tightens towards the re-entry.
        for bar,vol in [(16,.10),(24,.15),(32,.084)]:
            t = clock(.98)
            cloth = air(t,1800,8700)*gate(t,.71,.27)
            mix.put(at(bar*8)-.71,cloth,vol,.38,.38)
        for k in range(8):
            hit('rim',24*8-2+k*.25,.051+.026*k,-.31+.072*k)
    mix.room(1.22 if hut else 1.05)
    return mix.buf

# Foley. The same materials return at different scales, from one key on
# the menu to a whole fence. All frequencies below are in Hz.
def thump(m, start, f, length, v, pan=0, hard=1):
    t = clock(length)
    p = phase(f*(.82+.48*exp(-9*t/length)+hard*1.23*exp(-t/.008)))
    x = sin(p)+.62*sin(1.997*p)+.34*sin(3.01*p)+.17*sin(4.03*p)
    x += hard*.59*air(t,450,2400)*exp(-t/.017)
    m.put(start, x*exp(-t*3.94/length)*gate(t,.0018,.025),v,pan,.105)


def crack(m, start, length, v, pan, lo=600, hi=6900):
    t = clock(length)
    x = air(t,lo,hi) * exp(-t*5.8/length)*gate(t,.00055,length*.18)
    m.put(start,x,v,pan,.129)


def chip(m,start,f,size,v,pan,glass=False):
    t = clock(size)
    ratios = [1,1.53,2.63,3.88,5.12] if glass else [1,1.87,2.62,4.16,5.53]
    x = modes(t,np.array(ratios)*f,[1,.54,.46,.28,.13],
              np.array([.235,.176,.105,.073,.047])*size,.015)
    x += .38*air(t,f,6000)*exp(-t*65/size)
    m.put(start,x*gate(t,.00065,.006),v,pan,.21)


def powder(m,start,length,v,pan=0,roll=False):
    # Low granular rubbing, grains of crust, and a softer powder spray.
    t = clock(length)
    u = t/length
    env = np.interp(u,[0,.15,.4,.77,1],[.31,.68,.93,1,0]) if roll else (1-u)**1.92
    grit = air(t,200,1160) * (.78+.14*irregular(t,87))
    spray = air(t,1450,4900) * (.28+.22*irregular(t,44))
    pulse = 1+.31*sin(41*t-16*t*u) if roll else 1
    m.put(start, (grit+spray)*env*pulse*gate(t,.006,.021),v,pan,.12)
    for _ in range(4+int(length*74)):
        frac = rng.random()**(1 if roll else 2)
        crack(m,start+frac*length,rng.uniform(.009,.032),
              v*env[int(frac*len(env))]*rng.uniform(.15,.75),
              rng.uniform(-.48,.48),rng.uniform(650,2100),rng.uniform(2700,6100))


def rubber(m,start,length,freqs,v,pan=0,nasal=False):
    # A sliding pitch inside a fixed mouth cavity gives the snowman a voice.
    t = clock(length)
    u = t/length
    f = np.interp(u,np.linspace(0,1,len(freqs)),freqs)
    p = phase(f*(1+.008*sin(36*t)))
    x = sin(p)
    for h in range(2,10):
        strength = (.76 if nasal else .36)*exp(-((h*f-(710 if nasal else 490))/345)**2)
        x += (strength+.46/h)*sin(h*p+.28*h)
    env = smooth((1-u)*2)*gate(t,.004,.011)
    m.put(start,x*env,v,pan,.185)


def chime(m,start,note,length,v,pan=0,bright=1):
    t = clock(length)
    f = hz(note)
    # Paired principal modes and a quiet lower hum. The non-harmonic
    # crown decays first, leaving a single pitch for the ear to follow.
    x = modes(t,f*np.array([.5,1,1.003,2.006,2.706,3.99,5.38,6.82]),
              [.19,1,.32,.29,.18*bright,.105*bright,.086*bright,.05*bright],
              length*np.array([.128,.249,.225,.131,.084,.08,.043,.032]),.0006)
    x += .052*air(t,1800,6400)*exp(-t/.0065)
    m.put(start,x*gate(t,.0019,.036),v,pan,.28)


def smash(m, ice, index):
    f = ([695,815] if ice else [252,317,211])[index]
    thump(m,0,81 if ice else 109,.345 if ice else .227,1.06,hard=1.34)
    chip(m,.001,f,.292 if ice else .148,1.13,-.07,ice)
    crack(m,.002,.113 if ice else .076,.73,.06,790,8500 if ice else 4450)
    # Two major fractures, each followed by smaller brittle failures.
    for k in range(2):
        a = (.026,.083)[k]*rng.uniform(.8,1.21)
        p = (-.27,.34)[k]
        chip(m,a,f*rng.uniform(1.23,2.02),.23 if ice else .1,.86,p,ice)
        crack(m,a,.071,.58,p,920 if ice else 410,7700 if ice else 4050)
        for s in range(7):
            b = a + rng.random()**1.8*.068
            crack(m,b,.019,.37,p*rng.random(),600,8100 if ice else 4200)
    powder(m,.051,.35,.21)
    if ice:
        rubber(m,.009,.129,[1850,1340,990,820],.23,-.02)
        thump(m,.046,118,.32,.76,.11)
    for _ in range(38 if ice else 19):
        u = rng.random()**1.63
        start = .073+u*(.58 if ice else .32)
        size = rng.uniform(.058,.207) if ice else rng.uniform(.035,.12)
        v = (.43-.22*u)*rng.uniform(.45,1)
        pitch_hz = rng.uniform(1150,4020) if ice else rng.uniform(290,1290)
        pan = rng.uniform(-.78,.78)
        chip(m,start,pitch_hz,size,v,pan,ice)
        if rng.random()<.42:
            chip(m,start+size*.46,pitch_hz,size*.58,v*.42,pan,ice)


def effects():
    m = Mix(.12)
    chip(m,0,624,.085,.82,-.07)
    thump(m,.003,264,.086,.64,.025,.34)
    yield 'tap',m
    for i,n in enumerate('G5 A5 B5 C6 D6 E6'.split(),1):
        m = Mix(.6)
        chime(m,0,n,.572,1,bright=.82)
        chip(m,.002,465,.049,.27,.05)
        yield 'bell'+str(i),m
    m = Mix(1.2)
    for j,n in enumerate('G5 B5 D6 G6'.split()):
        chime(m,[0,.067,.128,.238][j],n,.89,1-.094*j,-.19+.112*j,1.38)
    chime(m,.228,'G4',.92,.71)
    for j in range(7):
        chime(m,.31+.058*j,[86,91,95,98,95,91,86][j],.34,.17,rng.uniform(-.6,.6))
    yield 'gold',m
    for ice in [False,True]:
        for j in range(2 if ice else 3):
            m = Mix(.8 if ice else .5)
            smash(m,ice,j)
            yield ('ice' if ice else 'wood')+str(j+1),m
    for j in range(2):
        m = Mix(.4)
        # A double stone click followed by a pinched downward yelp.
        chip(m,0,1175+107*j,.066,1.06,-.07)
        chip(m,.022,907-33*j,.091,.78,.092)
        thump(m,0,115,.167,.88,hard=1.46)
        rubber(m,.009,.286,np.array([518,342,210,167,142])*(1-.10*j),.93,.06,True)
        powder(m,.036,.345,.235,-.08)
        yield 'dent'+str(j+1),m
    m = Mix(1.3)
    thump(m,0,85,.319,1.13,hard=1.5)
    powder(m,0,.81,.52)
    rubber(m,.004,.546,[904,1013,815,516,273,151,91],.71,.04)
    for a,p in [(.103,-.3),(.183,.25),(.232,-.14)]:
        powder(m,a,.266,.24,p)
    for a,f,v,p in [(.26,180,.41,-.41),(.486,123,.65,.33),(.68,94,.85,-.12),(.994,284,.53,.04)]:
        powder(m,a,.255,.32*v,p)
        thump(m,a,f,.199,v,p,.45)
    rubber(m,.997,.192,[256,491,426],.33)
    yield 'burst',m
    m = Mix(.7)
    powder(m,0,.338,.275,roll=True)
    rubber(m,0,.314,[124,147,176,196,247,316],.61)
    # A woody D springs into the upward slide before the heavy landing.
    m.put(0,voice('pizz','D5',.13),1.15,-.11,.12)
    rubber(m,.049,.24,[392,440,528,588,740,932],.36,-.06)
    chip(m,.247,392,.22,.39,.04)
    thump(m,.247,86,.414,1.13,hard=.48)
    for j,n in enumerate(['G3','D4','B4']):
        m.put(.251+.013*j,voice('pizz',n,.36),.52,j*.17-.17,.16)
    yield 'grow',m
    m = Mix(.9)
    # A high glint falls into a warm octave. Gold climbs in the other direction.
    for j,n in enumerate(['G6','D6','B5']):
        m.put(.076*j,voice('box',n,.47),.47+j*.17,.14*j-.14,.29)
    chime(m,.152,'B4',.72,.82,.07)
    for a in [.12,.24,.36]:
        m.put(a,drum('sleigh'),.16,.26)
    m.put(0,air(clock(.208),3300,8900)*gate(clock(.208),.099,.109),.059,.21)
    yield 'star',m
    m = Mix(1.6)
    powder(m,0,.854,.435,roll=True)
    rubber(m,.006,.745,[192,165,142,110,86],.25)
    thump(m,.674,90,.317,.79,hard=.47)
    powder(m,.696,.35,.32)
    rubber(m,.837,.315,[706,759,738,603,441],.303)
    thump(m,1.116,171,.308,.85,hard=.48)
    powder(m,1.123,.3,.22)
    chime(m,1.17,'D5',.396,.4,.09)
    yield 'arrive',m
    yield from cadences()


def cadences():
    def note(k,start,n,d,v,p=0):
        m.put(start,voice(k,n,d),v,p,.28)

    def chord(k,start,ns,d,v):
        for j,n in enumerate(ns.split()):
            note(k,start+j*.009,n,d,v,(-.32,.22,-.16,.32)[j])

    m = Mix(3)
    # A compressed quotation of the first two bars with a big tonic button.
    for a,n,d in [(0,'B4',.27),(.346,'G4',.088),(.462,'D5',.197),(.692,'B4',.097),
                  (.808,'A4',.097),(.923,'G4',.204),(1.154,'B4',.164),(1.385,'D5',.17),(1.615,'G5',.73)]:
        note('reed',a,n,d,.79)
        note('box',a,pitch(n)+12,d+.19,.44,.18)
    for a,ns,root in [(0,'G3 B3 D4','G2'),(.462,'G3 B3 D4','B2'),(.923,'C4 E4 G4','C3'),
                      (1.385,'A3 C4 F#4','D3'),(1.615,'B3 D4 G4 B4','G2')]:
        final = a>1.5
        chord('horn',a,ns,.69 if final else .153,.49)
        note('bass',a,root,.79 if final else .267,1.02)
        m.put(a,drum('boot'),.59)
        m.put(a,drum('sleigh'),.47,.32)
    for j,n in enumerate('G5 B5 D6 G6'.split()):
        chime(m,1.64+.084*j,n,.87,.48,.16*j-.21)
    yield 'win',m

    m = Mix(1.6)
    rubber(m,0,.37,[196,243,246,242],.67,-.1,True)
    rubber(m,.405,.654,[285,272,228,182,161,156],.74,.11,True)
    note('bass',.007,'G2',.294,.75)
    note('bass',.414,'C#3',.392,.8)
    # The hat tips back up.
    rubber(m,1.146,.229,[389,622,776],.41)
    chip(m,1.14,736,.153,.48,.18)
    yield 'odd',m

    m = Mix(2.4)
    # Borrow the minor third for the tumble, then get back on our feet
    # with a major third in the same register as the start of the tune.
    for a,n,d in [(0,'D5',.22),(.283,'Bb4',.15),(.533,'G4',.33),(.98,'F#4',.3),
                  (1.487,'G4',.093),(1.636,'A4',.09),(1.79,'B4',.212)]:
        note('bellows' if a<1.4 else 'reed',a,n,d,.69,-.07)
        note('pizz',a,pitch(n)-12,d+.06,.76,.14)
    chord('felt',0,'G3 Bb3 D4',.408,.46)
    chord('horn',.93,'D3 A3 C4',.377,.35)
    for a in [1.352,1.506,1.672]:
        powder(m,a,.16,.15)
    chord('felt',1.789,'G3 B3 D4',.369,.55)
    note('box',1.79,'G5',.45,.38)
    yield 'lose',m

# K weighting at 44.1 kHz, computed in blocks with overlap and discard.
def weighted(x):
    n = 16384
    z = exp((-1j*TAU/n)*np.arange(n//2+1))
    h = ((1.53084123-2.65098*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z) *
         (1-z)**2/(1-1.98916967*z+.98919904*z*z))
    pad = 2048
    data = np.pad(x,((pad,0),(0,0)))
    w = np.empty_like(x)
    for i in range(0,len(x),n-pad):
        y = IFF(FF(data[i:i+n],n,axis=0)*h[:,None],axis=0)
        w[i:i+n-pad] = y[pad:pad+min(len(x)-i,n-pad)]
    return w


def loudness(x, music):
    # Use the loudest 400 ms for events. A short sound contributes its
    # energy only once, even when its file is shorter than the window.
    power = np.sum(weighted(x)**2,axis=1)
    if music:
        energy = power.mean()
    else:
        count = frames(.4)
        cs = np.cumsum(np.pad(power,(1,max(0,count-len(x)))))
        energy = (cs[count:]-cs[:-count]).max()/count
    return -.691+10*np.log10(energy)


TARGET = dict(tap=-26,bell=-23.6,gold=-16.5,wood=-18.5,ice=-17.5,dent=-18,
              burst=-15.6,grow=-19,star=-19,arrive=-16.4,win=-15,odd=-16,lose=-16)


def master(name,x):
    music = name in MUSIC
    if not music:
        x *= gate(clock(len(x)/SR),.00052,.036 if name!='tap' else .008)[:,None]
    target = -18 if music else TARGET[name.rstrip('123456')]
    x *= 10**((target-loudness(x,music))/20)
    # Soft knee only on unusually high crests, with intersample headroom.
    over = np.abs(x)>.55
    x[over] = np.sign(x[over])*(.55+.235*np.tanh((np.abs(x[over])-.55)/.235))
    return x


def write(folder,name,x):
    x = master(name,x)
    q = x*32767
    q += rng.random(q.shape)-rng.random(q.shape)
    data = np.rint(q).astype('<i2')
    if name not in MUSIC:
        data[[0,-1]]=0
    with wave.open(str(folder/(name+'.wav')),'wb') as out:
        out.setparams((2,2,SR,0,'NONE','not compressed'))
        out.writeframes(data.tobytes())


def main(folder):
    global rng
    start = time.perf_counter()
    folder.mkdir(parents=True,exist_ok=True)
    info = {}
    for j,(name,(bpm,chart)) in enumerate(MUSIC.items()):
        rng = np.random.default_rng(SEED+j)
        audio = score(name)
        info[name] = dict(bpm=bpm,beats_per_bar=4,bars=len(chart),seconds=len(audio)/SR)
        write(folder,name,audio)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')
    rng = np.random.default_rng(SEED+2)
    for name,mix in effects():
        mix.room(.51 if len(mix.buf)<SR else .77)
        write(folder,name,mix.buf)
    print(f'Rendered in {time.perf_counter()-start:.2f} s')


if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
