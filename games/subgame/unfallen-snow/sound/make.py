#!/opt/homebrew/bin/python3
"""The Unfallen Snow. Original score and sound design. Run with Python and NumPy."""
import json
import sys
import time
import wave
from pathlib import Path
from functools import lru_cache

import numpy as np

SR = 44100
TAU = 2 * np.pi
F = np.float32
SEED = 150119
rng = np.random.default_rng(SEED)
sin, exp = np.sin, np.exp
U = lambda a,b: float(rng.uniform(a,b))

def frames(s):
    return round(s*SR)

def axis(s):
    return np.arange(frames(s), dtype=F)/SR

def smooth(x):
    x = x.clip(0,1)
    return x*x*(3-2*x)

def window(t, attack, release):
    return smooth(t/attack)*smooth((t[-1]-t)/release)

def hz(n):
    return 440 * 2**((n-69)/12)

def pitch(token):
    # In D major. Capital letters are the octave below middle C.
    c = token[0]
    return (60 + dict(c=1,d=2,e=4,f=6,g=7,a=9,b=11)[c.lower()]
            - 12*c.isupper() + 12*token.count("'") - 12*token.count(",")
            - token.count("!") + token.count("+"))

def noise(t, center, width, slope=1.0):
    # Bell-shaped noise bands with the DC and ultrasonic ends rejected.
    n = 1 << (len(t)-1).bit_length()
    f = np.arange(n//2+1,dtype=F)*(SR/n)
    env = (f/(f+center*.24))**slope * exp(-.5*((f-center)/width)**2)
    z = rng.standard_normal((2,len(f)),dtype=F)
    a = np.fft.irfft((z[0]+1j*z[1])*env)[:len(t)]
    return a/(np.std(a)+1e-8)

class Stage:
    def __init__(self, length, loop=False):
        self.length = length
        self.buf = np.zeros((2,frames(length)),F)
        self.loop = loop

    def put(self, start, x, gain=1., pan=0.):
        i = frames(start)
        n = self.buf.shape[1]
        if self.loop:
            i %= n
        else:
            if i<0:
                x,i = x[-i:],0
            if i>=n: return
        p = np.clip(pan,-.93,.93)
        for ch,side in enumerate((-1,1)):
            a = x*F(gain*np.sqrt(1+side*p))
            end = min(n-i,len(a))
            self.buf[ch,i:i+end] += a[:end]
            if self.loop and end<len(a):
                self.buf[ch,:len(a)-end] += a[end:]

    def room(self, tail, amount, size=1):
        # Convolution with two different, progressively darker diffuse fields.
        # Circular convolution is also the steady state of an infinite repeat.
        n = self.buf.shape[1]
        m = n if self.loop else 1<<(n+frames(tail)-1).bit_length()
        src = np.fft.rfft(self.buf.mean(axis=0),m)
        t = axis(tail)
        for ch in range(2):
            ir = np.zeros_like(t)
            for freq,decay,level in [(650,6,1),(2200,8,.68),(4900,13,.36)]:
                field = noise(t,freq,freq*.78)*exp(-decay*t/tail)*smooth((t-.021*size)/.042)
                ir += level*field
            ir *= .64/np.linalg.norm(ir)
            for k,d in enumerate([.012,.017,.023,.029,.037,.046,.061,.072,.088]):
                ir[frames(d*size*U(.89,1.12))] += (.32-.024*k)*(-1)**(k+ch)
            wet = np.fft.irfft(src*np.fft.rfft(ir,m),m)[:n]
            self.buf[ch] += amount*wet
        return self.buf

# Strings are excited at a particular point. The partials lose energy at
# different rates, and the two strings of a course slowly drift apart.
@lru_cache(maxsize=1200)
def wire(kind,n,variation):
    f = hz(n)*U(.9987,1.0013)
    # sustain, high frequency damping, spectral slope, stiffness, contact point
    decay,loss,tilt,stiff,pos = {
        'felt':(1.48,.145,1.04,.000095,.126),
        'silk':(.83,.147,.88,.000043,.19),
        'pick':(.50,.139,.73,.000052,.109),
        'pizz':(.265,.26,.62,.00010,.225),
        'bass':(.515,.144,.69,.000064,.159),
        'wool':(1.57,.36,1.48,.00004,.246),
        'glass':(1.68,.22,1.18,.0008,.185)
    }[kind]
    life = decay*(245/f)**.26*U(.94,1.06)
    t = axis(min(life*5,5.5))
    pos *= U(.9,1.1)
    base = TAU*f*(t + (.00010 if kind in ('bass','pizz') else .000035)*(1-exp(-54*t)))
    x = np.zeros_like(t)
    detune = U(.0013,.0036)
    for k in range(1,min(25,int(11400/f)+1)):
        b = k*(1+stiff*k*k)**.5
        level = np.sin(k*pos*np.pi)/np.sin(pos*np.pi)/k**tilt
        level *= U(.83,1.16)/(1+(k*f/(1750 if kind=='felt' else 3500))**2)
        if kind=='wool' and f<220:
            # Give the stopped strings a quiet soundboard resonance near
            # middle C. It carries the bass line through small speakers.
            level *= .86+.75*np.exp(-((k*f-315)/127)**2)
        # Stop expensive high harmonics once they are below -94 dB.
        rate = (1+loss*(k-1)**1.48)/life
        stop = min(len(t),frames(11/rate))
        phase = base[:stop]*b + U(-.25,.25)
        v = sin(phase)
        if kind in ('silk','felt','glass') and k<=6:
            v = .68*v+.32*sin(phase+b*(detune*base[:stop])+.17)
        x[:stop] += level*v*exp(-rate*t[:stop])
    x /= max(.14,float(np.std(x[:3000]))*1.55)
    # Hammer felt, nail, and the hollow soundboard immediately under the note
    s = t[:frames(.124)]
    x[:len(s)] += (noise(s,1380,1030)*(.105 if kind!='felt' else .061)
                   +.26*sin(TAU*188*s)+.14*sin(TAU*367*s))*exp(-53*s)
    if kind=='wool':
        return x*window(t,.039,.16)
    return x*window(t,.005 if kind in ('felt','bass') else .0022,.075)

def pluck(kind,n,duration):
    x = wire(kind,n,int(rng.integers(3)))
    release = dict(wool=.78,felt=.52,silk=.32,pick=.13,bass=.16,pizz=.085,glass=.6)[kind]
    end = frames(duration+release)
    if end>=len(x): return x
    y = x[:end].copy()
    k = frames(release)
    y[-k:] *= smooth(np.linspace(1,0,k,dtype=F))**1.6
    return y

def sing(kind,n,duration,from_note=None):
    # Continuous pitch and noisy excitation model a soft hum, bamboo pipe,
    # chamber strings, and a small, breath-driven free reed.
    f = hz(n)
    attack,release,vib,air = {
        'reply':(.16,.28,.0036,.061),
        'hum':(.126,.22,.0046,.052),'pipe':(.079,.17,.0037,.097),
        'bow':(.14,.26,.0045,.075),'reed':(.056,.135,.002,.034),
        'cello':(.102,.19,.004,.075)
    }[kind]
    a = min(duration*.41,attack*U(.8,1.18))
    t = axis(duration+release)
    m = t / duration
    vibrato = sin(TAU*U(4.6,5.35)*t + .42*sin(8*t)+U(0,6))
    drift = vib*vibrato*smooth((t-.085)/.29) + .0016*sin(12*t+U(0,6))
    scoop = -.014 if from_note is None else np.clip((from_note-n)*.007,-.046,.036)
    step = (1 + drift + scoop*exp(-t/(.34*attack)) + U(-.0016,.0016))
    phase = (np.cumsum(step,dtype=np.float64)*(TAU*f/SR)).astype(F)
    x = np.zeros_like(t)
    count = {'reply':12,'hum':10,'pipe':9,'reed':15,'bow':18,'cello':23}[kind]
    for k in range(1,min(count+1,int(9300/f)+1)):
        h = k*f
        if kind=='hum':
            w = (1.2*np.exp(-((h-282)/208)**2)+.35*np.exp(-((h-830)/230)**2)
                 +.23*np.exp(-((h-2150)/410)**2)+.11)/k**.91
        elif kind=='reply':
            # A slightly more open vowel, with air escaping between notes.
            w = (.83*np.exp(-((h-415)/255)**2)+.55*np.exp(-((h-1030)/285)**2)
                 +.17*np.exp(-((h-2650)/470)**2)+.14)/k**1.04
        elif kind=='pipe':
            w = (1,.30,.21,.086,.06,.037,.022,.012,.008)[k-1]
        elif kind=='reed':
            w = (1 if k%2 else .38)/k**.97/(1+(h/2650)**2)
        else:
            w = (.64+.73*np.exp(-((h-475)/260)**2)
                 +.54*np.exp(-((h-2050)/530)**2))/k**.86/(1+(h/4300)**2)
        y = sin(k*phase+U(0,TAU))
        if kind=='bow':
            y = .61*y+.39*sin(k*(phase*1.003+.22*sin(t*13))+U(-1,1))
        x += U(.87,1.13)*w*y*(1+.065*sin(U(8,23)*t+U(0,6)))
    x *= .63/(np.std(x)+.0001)
    breath = noise(t,1000 if kind=='hum' else 1940,1050)
    x += air*breath*(.6+1.6*exp(-16*t))
    env = window(t,a,release)*(1+.14*sin(np.pi*m.clip(0,1))+.025*vibrato-.16*m.clip(0,1))
    return x*env

def modes(t,f,parts,fall=0,attack=.0016):
    # Ratios, initial amplitudes and e-folding times for freely ringing solids.
    phase = TAU*f*(t+fall*.024*(1-exp(-t/.024)))
    x = np.zeros_like(t)
    for ratio,amp,decay in parts:
        x += amp*sin(phase*ratio+U(-.27,.27))*exp(-t/decay)
    return x*window(t,attack,min(.055,t[-1]*.25))

def bronze(f,length):
    t = axis(length)
    return modes(t,f,[(.501,.28,.32*length),(1,1,.265*length),
        (1.004,.34,.233*length),(1.192,.37,.14*length),(1.497,.17,.17*length),
        (2.007,.48,.22*length),(2.66,.26,.096*length),(3.018,.19,.082*length),
        (4.115,.13,.055*length),(5.42,.093,.038*length),(6.77,.081,.025*length)],attack=.004)

@lru_cache(maxsize=100)
def drum(kind,v):
    f,d,drop,tone,rustle,grain = {
        'skin':(103,.149,.63,.9,1420,.25),
        'deep':(72,.32,.46,1,880,.21),
        'rim':(376,.056,.17,.73,2870,.32),
        'heel':(148,.087,.32,.8,840,.44),
        'stick':(595,.037,.12,.56,2600,.45),
        'brush':(182,.112,.28,.19,2320,.51),
        'seed':(882,.044,.14,.04,5450,.37)
    }[kind]
    d *= U(.94,1.09)
    t = axis(5*d)
    body = modes(t,f*U(.96,1.04),[(1,1,d),(1.51,.56,d*.68),(1.97,.43,d*.52),
        (2.39,.3,d*.4),(3.12,.17,d*.23),(4.39,.13,d*.29)],drop)
    s = noise(t,rustle,rustle*.62)
    if kind in ('brush','seed'):
        s *= (.88+.35*sin(t*U(170,240)))*window(t,.014,.03)*exp(-1.45*t/d)
    else:
        s *= (exp(-3*t/d)+.55*exp(-135*t))*window(t,.001,.03)
    return body*tone+s*grain

# bar counts, beats per bar and quarter notes per minute
FORM = dict(title=(24,3,67.5),home=(28,4,80),uneasy=(18,4,60),
            road=(36,4,96),fight=(40,4,120),boss=(48,3,90),
            town=(42,3,90),still=(20,4,60),city=(28,4,840/11),
            mountain=(40,3,80),last=(52,3,90),firstsnow=(24,3,1080/19))
# Bass, then open inner voices. Slashes indicate the sounding bass note.
HARMONY = {
    'Bm/D':'D, F B D f','Gm':'G, D G B! d',
    'Dm':'D, A D F! d','G/A':'A, G B D g','C7':'C! G B E g',
    'D':'D, A D F a','D9':'D, A E F d','D/F':'F, A D F a',
    'D/A':'A, F A d e','G':'G, D G B d','G6':'G, D G B e',
    'G7':'G, D B d f','G/B':'B, D G B d','G/D':'D, B D G d',
    'Bm':'B,, F B D f','B7':'B,, F A D f','B/A':'A,, F B D f',
    'Em':'E, B E G d','E7':'E, G B D f','E/G':'G, B E G d',
    'A':'A, E A c e','As':'A, E A d e','A/G':'G, E A c e',
    'A/C':'C E A c e','A7':'A, G A c e','Am':'A, E A c! e',
    'Fm':'F, C F A e','F/A':'A, C F A c','Fs':'F, C F B c',
    'F':'F, C F A+ c','C':'C! G C! E g','C/D':'D, G C! E g'
}
# D3 is 146.8 Hz. Keep bass between B1 and C#3 and spread chords above it.
CHORD = {k:list(map(pitch,v.split())) for k,v in HARMONY.items()}
PAN = dict(wool=-.06,reply=.26,hum=-.035,pipe=.12,reed=-.19,cello=-.13,bow=.28,
           felt=-.23,silk=.31,pick=-.29,pizz=.22,bass=0,glass=.38)
SUSTAIN = ('reply','hum','pipe','reed','bow','cello')

class Score(Stage):
    def __init__(self,name):
        self.bars,self.meter,bpm = FORM[name]
        self.q = 60/bpm
        self.name = name
        super().__init__(self.bars*self.meter*self.q,True)

    def note(self,bar,beat,inst,n,dur,vol,pan=None,prev=None):
        n = pitch(n) if isinstance(n,str) else n
        p = PAN[inst] if pan is None else pan
        delay = U(-.012,.012)
        if self.name=='home' and abs(beat%1-.5)<.001:
            delay += self.q*.16
        if self.name=='uneasy' and bar==0 and beat==0:
            delay = .046
        if inst in SUSTAIN:
            delay -= min(dur*self.q*.1,.046)
            x = sing(inst,n,dur*self.q,prev)
        else:
            x = pluck(inst,n,dur*self.q)
        self.put((self.meter*bar+beat)*self.q+delay,x,vol*U(.936,1.059),p+U(-.045,.045))

    def line(self,bar,inst,vol,phrase,shift=0,gate=.9,pan=None):
        prev = None
        for offset,part in enumerate(phrase.split('|')):
            beat = 0
            for token in part.split():
                key,_,d = token.partition(':')
                d = float(d or 1)
                if key=='-':
                    prev = None
                else:
                    n = pitch(key)+shift
                    stress = 1.07 if beat==0 else (.81 if d<=.5 else .97)
                    self.note(bar+offset,beat,inst,n,d*gate,vol*stress,pan,prev)
                    prev = n
                beat += d
            assert beat<=self.meter+.001, (bar+offset,part)

    def part(self,bar,inst,vol,chord,pattern,shift=0,gate=1,pan=None):
        # Each digit is a voicing index, the dash a rest, the dot a tie.
        unit = self.meter/len(pattern)
        for j,key in enumerate(pattern):
            if key in '.-': continue
            k = j+1
            while k<len(pattern) and pattern[k]=='.': k+=1
            note = chord[int(key)]+shift
            if inst=='bass' and note-chord[0]>12:
                note -= 12
            self.note(bar,j*unit,inst,note,(k-j)*unit*gate,
                      vol*(1.11 if j==0 else .78 if j%2 else .96),pan)

    def beat(self,bar,kind,vol,pattern,pan=0,swing=0):
        for i,key in enumerate(pattern):
            if key=='-': continue
            x = drum(kind,int(rng.integers(6)))
            when = (self.meter*bar+self.meter*(i+swing*(i%2))/len(pattern))*self.q
            self.put(when+U(-.009,.009),x,vol*int(key)/9*U(.91,1.09),pan+U(-.08,.08))

    def bell(self,bar,beat,key,length,vol,pan):
        self.put((self.meter*bar+beat)*self.q,bronze(hz(pitch(key)),length),vol,pan)

# The five-note call is A D E | B A. The answer puts F# at the top,
# then steps home through G, B, A, C#. The line breathes after bar four.
SONG = ("A d:1.5 e:.5|B:1.5 A F:.5|A:.5 B A:.5 d|c:1.5 A:.75 -:.75|"
        "d f:1.5 e:.5|B d A|G B:.5 A c:.5|d:2.5")
def title(s):
    changes = ("D G7 B7 A D/F G6 Em D "
               "Bm Fm G D/A E7 D/F G6 As "
               "D9 G7 B7 A D/F G6 A7 D").split()
    s.line(0,'hum',.77,SONG,gate=.99)
    s.line(6,'felt',.33,"-:1.5 A c:.5|d:2",12)
    s.line(8,'pipe',.59,"-:.5 f e:.5 d|c:1.5 A c:.5|B:1.5 d:.5 e:.5 f:.5|a:2 f|"
        "g:1.5 f:.5 e|d A:.5 B:1.5|B:.5 d e:1.5|d c:1.5")
    s.line(8,'cello',.32,"D:2 F|A:2.5|G:2 B|F:2|E:2 G|F:2 D|G:2.5|A:2",0,.98)
    s.line(16,'hum',.77,SONG,gate=1)
    s.line(16,'silk',.38,"- d:2|-:1.5 A:1.5|F:2 A|e:1.5 c|A d:2|G:2.5|E G E|F:2",12)
    s.line(20,'bow',.26,"A:2.8|B:2.5|A:2.8|F:2")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'felt',.57,ch,'0..' if i%8!=7 else '0.-')
        if i not in [0,7,15,23]:
            s.part(i,'silk',.35,ch,['-12.3.','-21.4.','1.2.31','--3.1.'][i%4])
        if i%8 in [0,3,4,7]:
            s.note(i,.045,'felt',ch[1],2,.31)
        if i in [1,5,10,14,17,21]:
            s.note(i,2.45,'glass',ch[4]+12,1.2,.185)
    s.line(23,'felt',.23,"-:1.5 A:.5 d",12)

def home(s):
    changes = ("D G7 D/F As B7 E7 A7 D "
               "G6 A/G Fm Bm E7 A D9 D "
               "Bm B/A G7 A "
               "D G6 Fm B7 Em A7 G/D D").split()
    s.line(0,'reed',.56,
        "A:.66 d:1.34 -:.66 e:.34 f|B:1.66 A:.34 - G:.66 A:.34|"
        "d:1.66 A:.34 F:.66 A:.34 B|A:2.5|"
        "F:.66 A:.34 B d:1.66 c:.34|B G:.66 E:.34 F G|A:.66 B:.34 c e:1.66 c:.34|d:2.3",gate=.8)
    s.line(2,'silk',.45,"-:3 d|e:.66 d:.34 A B:.66 A:.34 E",12)
    s.line(7,'pipe',.45,"-:2 d:.66 e:.34 f|g:1.66 f:.34 e d|c:2.66 A:.34 c|"
        "e:.66 f:.34 A:2 c|B:2.5|G B:.66 d:.34 f:1.66 e:.34|e c B:.66 A:1.34|d:2")
    s.line(10,'reed',.36,"-:2.66 F:.34 A|B:.66 d:.34 F A:1.66 F:.34|G:2")
    s.line(14,'felt',.51,"-:2 F:.66 G:.34 A|d:1.66 A:.34 F D|"
        "B:.66 d:.34 f d:1.66 B:.34|A F:.66 D:.34 B:1.6|G B d:2|e:1.66 c:.34 A",12)
    s.line(20,'silk',.63,"A:.66 d:2 e:.34 f|B:1.66 A:.34 G E|F A c:1.66 B:.34|"
        "A:.66 B:1.34 F|G:.66 A:.34 B d e|c:1.66 B:.34 A:.66 G:.34 E|G:2 B A|F:2",12)
    s.line(21,'reed',.43,"-:2 B G|A:2|-:2 d:.66 c:.34 B|G:2|E G A|B:2 A G|F:2")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'bass',.63,ch,'0...-1..' if i%4==2 else '0...1.--',gate=.81)
        if i%4==3:
            s.note(i,3.66,'pizz',CHORD[changes[(i+1)%28]][0]+12,.33,.38)
        s.part(i,'felt',.35,ch,['--3.--2.','--1.3.--','--2.--3.','--31--2.'][i%4],gate=.68)
        if i<15 or i>=20:
            s.part(i,'pick',.265,ch,['-2-4-3-1','-1-3-4--','-3-1-2-4','-2-3----'][i%4],gate=1.4)
            s.beat(i,'brush',.19,'--7---5-',.29,.26)
            if i%4!=3: s.beat(i,'stick',.105,'---5--7-' if i%2 else '----5--4',-.3,.27)
        else:
            s.part(i,'bow',.18,ch,'2...',gate=.95)
    s.bell(19,3,'a',1.8,.105,.38)

def uneasy(s):
    # A few sounds of the house are left running behind the gaps in the song.
    for side in (-1,1):
        t = axis(9)
        for i in range(4):
            air = noise(t,U(290,460),190)+.23*noise(t,1900,620)
            s.put(i*18+U(0,9),air*window(t,3,4),.012,.65*side)
    for i,key in enumerate('D9 G7 B7 As D9 Em G/D As Bm G7 E7 As G/D A/G Em B7 As D9'.split()):
        ch = CHORD[key]
        if i not in [1,3,7,10,13,17]:
            s.note(i,.03,'felt',ch[0],2.7,.54)
        if i in [0,5,8,11,14]:
            s.note(i,.32,'bow',ch[1],3.9,.192)
        if i%4==1:
            s.part(i,'silk',.24,ch,'--2.3---',gate=1.35)
        if i in [3,6,10,15,17]:
            for b in range(3):
                s.put((4*i+U(.2,1.2)),drum('brush',b),U(.03,.087),U(-.62,.62))
    s.line(0,'felt',.58,"A d:2.5|-:2 e:1.5|B:1.6",12)
    s.line(4,'hum',.53,"- A d:1.7||B:1.4 A:1.7")
    s.line(8,'pipe',.41,"F B d:1.5|-:2 d:.7 c:.3|B:1.6")
    s.line(11,'felt',.49,"A:2.5|G:.6 B:2| -:1.5 c:1.5",12)
    s.line(14,'hum',.45,"-:.5 G:1.5 B|A:1.6 -:.9 d|e:1.7")
    s.bell(16,1.17,'a',3.7,.083,-.47)
    s.line(17,'silk',.19,"-:2.8 A",12)

def road(s):
    changes = ("D9 G/D D9 As "
               "D G6 B7 As G7 D/F Em A "
               "G6 D/A Em Bm G6 A D9 D "
               "Bm B/A G7 D/F C G/B As A "
               "D G6 B7 As Em G6 D/A A").split()
    s.line(0,'silk',.51,"A:.5 d:2 e:.5 A|B:1.5 A G:1.5|F A:.5 B:.5 d:2|A:2",12)
    walk = ("A d:1.5 e:.5 f|B:1.5 A:.5 G E|F:.5 A:.5 B d:1.5 c:.5|e:2.5 A:.5 B|"
            "d:1.5 B:.5 A B|A:2 F D|E G:.5 A:.5 B d|c:2.5")
    s.line(4,'pipe',.64,walk,gate=.94)
    s.line(8,'cello',.28,"G:2 D:2|F:2 A:2|G:3|E:2.5")
    s.line(11,'reed',.43,"-:3 A|B d:1.5 e:.5 g|f:1.5 e:.5 d A|"
        "G B:.5 d:.5 e:1.5 f:.5|d:2.5|B d g:1.5 f:.5|e c A:.5 B:.5 c|d:3.5")
    s.line(14,'pipe',.38,"-:2 G B|A:.5 B:.5 d:2 f|e:2 d:2|c:3|A:2",12)
    s.line(19,'cello',.52,"-:2 D F|B:2 A:.5 F:1.5|D F A:2|G:1.5 A:.5 B d|A:2.5 F:.5 A|"
        "G:1.5 E:.5 C!:2|D G B:1.5 A:.5|E:2 A:2|c:2")
    s.line(22,'glass',.28,"-:1.5 B:.5 d:2|A:2|-:2 G E|D:2|-:2 E A|c:2",12)
    s.line(28,'pipe',.63,'|'.join(walk.split('|')[:4])+
           "|G B:1.5 d:.5 e|g:2 e d|f:1.5 e:.5 d A|c:2")
    s.line(29,'reed',.33,"- A B:.5 d:1.5|F:2 A:1.5|A:2|B:1.5 A:.5 G E|G:2 B|A:3|E:2")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        mist = 20<=i<26
        s.part(i,'bass',.53 if mist else .64,ch,'0.......' if mist else
               ['0...1..-','0..1..2.','0...1..1','0..1..0.'][i%4],gate=.82)
        s.part(i,'silk' if mist else 'pick',.33,ch,[
            '1.231.32','2.13.421','1.32.314','2.314.3.'][i%4] if not mist else '1..3..4.',gate=1.28)
        if i>=4 and i not in [11,19,27,35]:
            s.part(i,'bow',.218,ch,'3...' if i%2 else '2...',gate=.93)
        if not mist and i<35:
            s.beat(i,'heel',.32,'8---6---' if i%4!=3 else '8--5--7-')
            s.beat(i,'seed',.185,'-5-7-4-6',.29)
            if 8<=i<20 or i>=26:
                s.beat(i,'brush',.28,'--8---7-',-.15)
                s.beat(i,'rim',.152,'---4---6' if i%2 else '------5-',-.32)
        if i in [10,18,26,34]:
            s.part(i,'felt',.27,ch,'--1.3.4.',12)
    s.bell(24,0,'C!',4,.153,.38)

def fight(s):
    changes = ("Bm G7 D/F A B7 Em Fs F "
               "Bm G6 D/A A G D/F Em F "
               "D G6 D A/C B7 G6 E7 A "
               "Em Bm G F "
               "Bm G7 D/F A B7 Em Fs F "
               "G6 A Fs F").split()
    spar = ("A:.5 d -:.5 e:.5 f d:.5|B A:.5 B -:.5 G:.5 A:.5|"
            "d:1.5 A:.5 F A:.5 B:.5|c e:.5 c A:1.5|"
            "F:.5 B d:.5 f:1.5 e:.5|d B:.5 G B:.5 A:.5 G:.5|"
            "F:.5 B c:.5 B:1.5 F:.5|A+:1.5 c:.5 F")
    s.line(0,'reed',.64,spar,gate=.72)
    s.line(7,'pick',.44,"-:2 F:.5 A+:.5 c:.5 e:.5",12)
    s.line(8,'pipe',.63,
        "f:1.5 d:.5 B d:.5 e:.5|g:1.5 e:.5 d B|A:.5 d e:.5 f d|e:2 c:.5 A:1.5|"
        "B:.5 d B:.5 G B:.5 d:.5|A F:.5 D F:1.5|G:.5 B d:.5 e G|A+:1.5 c:.5 F")
    s.line(10,'reed',.35,"-:2 A F|A:.5 c A:.5 E:1.5|D:2|F:2|E:2 G B|A+:1.5")
    s.line(16,'bow',.49,
        "A d:1.5 e:.5 f|B:2 A G|A d e:.5 f:1.5|e:3 c|"
        "d:2 f:1.5 d:.5|g:2 e d|B:1.5 d:.5 e G|A:2 c")
    s.line(17,'silk',.42,"-:2 B:.5 A:.5 G:.5 E:.5|F:2|-:2 A:.5 B:.5 c:.5 A:.5|B:2|"
                         "-:2 G:.5 B:.5 d|G:1.5 B:.5 d B|c:2",12)
    s.line(24,'pizz',.68,"E:.5 B G:.5 E -:.5 G:.5|F:.5 B d:.5 F:1.5|G:.5 B d:.5 g B|A+:1.5 F",gate=.67)
    s.line(24,'reed',.49,"-:2 e:.5 d:.5 B|-:2 f:.5 d:.5 B|-:2 d g:.5 d:.5|c:1.5 -:.5 F:.5 A+:.5 c:.5 e:.5")
    s.line(28,'pipe',.57,spar,gate=.85)
    s.line(28,'pick',.32,spar,12,.67)
    s.line(32,'reed',.36,"B:2 A:1.5|G:2 E:2|F:2 B:1.5|A+:2")
    s.line(36,'reed',.59,"G:.5 B d:.5 e d|c A:.5 c e:1.5|f B c B|A+:1.5 -:.5 F:.5 A+:.5 c")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        duel = 24<=i<28
        s.part(i,'bass',.76,ch,['0..1..01','0.1.0..1','0..1.0.1','0.1.0.1.'][i%4] if not duel else '0..-0---',gate=.85)
        s.part(i,'pizz',.47,ch,'--2--3-1' if i%2==0 else '-3-1--2-',gate=.8)
        if not duel:
            s.part(i,'pick',.35,ch,['1-23-421','2-31-42-','1-3-21-3','2.314.31'][i%4],gate=1.18)
            s.beat(i,'skin',.48,['9--6--7-','9---7--4','9--5-58-','9---7-55'][i%4])
            s.beat(i,'brush',.38,'--8---7-',-.25)
            s.beat(i,'seed',.22,'-4-7-5-7' if i%4!=3 else '-5-7-454',.39)
        if i%8<7:
            s.beat(i,'rim',.265,'--6---8-' if i%2 else '--7--46-',.15)
        else:
            s.beat(i,'stick',.29,'---5--74',-.3)
        if 8<=i<16 or 28<=i<36:
            s.part(i,'cello',.29,ch,'0..1..2.',gate=.61)

def boss(s):
    changes = ("Bm B/A G7 Fs Bm G D/F A "
               "Bm G6 Em Fs G7 D/F Em F "
               "Bm A G7 D/F Em G Fs F "
               "D G7 B7 A D/F G6 Em As "
               "Bm B/A G7 Fs Bm G D/F A "
               "G6 D/F Em Bm G7 Em Fs F").split()
    toll = ("A d:1.5 e:.5|B:2 A|G:1.5 F:.5 D|F:2.5|"
            "F B:1.5 d:.5|B:2 G|A:1.5 F:.5 D|E:2.5")
    s.line(0,'cello',.63,toll,gate=.97)
    s.line(4,'reed',.31,"- F B|d:2 B|F A d|c:2.6")
    lament = ("B d:1.5 f:.5|g:2 f:.5 e:.5|d:1.5 B:.5 G|F:2 B|"
              "B d:1.5 e:.5|f:2 d|e:1.5 d:.5 B|A+:2.5")
    s.line(8,'pipe',.63,lament)
    s.line(8,'bow',.33,"F:2 D|G:2 B|G:2.5|F:2 C|D:2 G|A:2 F|G:2 E|F:2")
    s.line(16,'bow',.54,"f:2 d|e:2 c|d B:2|A:2 F|G B d|g:1.5 f:.5 d|c:2 B|A+:2")
    s.line(16,'cello',.4,"D:2 F|E:2 A|B:2 G|F:2 D|E G B|D:2 G|F:2 C|F:1.8")
    s.line(24,'hum',.71,SONG,gate=1)
    s.line(28,'silk',.35,"- A d|G:1.5 B:1.5|E G B|A:2",12)
    s.line(32,'bow',.52,toll,12,.96)
    s.line(32,'cello',.58,toll)
    s.line(40,'pipe',.62,"g:2 f:.5 e:.5|f:2 d|e:1.5 d:.5 B|d:2 F|G B d|B:1.5 G:.5 E|F B c|A+:2")
    s.line(40,'cello',.46,"D:2 G|A:2 F|G:2 E|F:2 D|G:2.5|E:2 G|F:2 C|F:2")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        if 24<=i<32:
            s.part(i,'felt',.47,ch,'0..' if i<31 else '0.-')
            s.part(i,'silk',.28,ch,'--1.3.' if i%2 else '-21.3.')
            continue
        s.part(i,'bass',.69,ch,'0..0.1' if i%2==0 else '0..1..')
        s.part(i,'bow',.32,ch,'0..',gate=.98,pan=-.05)
        s.part(i,'felt',.41,ch,'1..2..' if i%2==0 else '2..31.')
        if i>=8:
            s.part(i,'pick',.34,ch,['123-21','1234-3','12-314','12-34-'][i%4],gate=1.25)
        if i!=23:
            s.beat(i,'deep',.63,'9--7--' if i%2==0 else '8-----')
            s.beat(i,'skin',.4,'--5-7-' if i%2==0 else '---7-5',-.16)
            s.beat(i,'brush',.28,'--6-8-',.3)
            if 16<=i<23 or i>=32:
                s.beat(i,'rim',.23,'--7-6-' if i%2 else '---7-6',-.29)
                s.beat(i,'seed',.22,'-5-7-6',.35)
        if i in [0,4,8,16,32,36,43]:
            s.bell(i,0,'B,',5.25,.61,.15)
        if i in [2,12,18,22,34,40,46]:
            s.bell(i,0,'F' if i in [22,46] else 'G',3.65,.31,-.24)
    s.bell(30,1.5,'B',3.2,.139,.36)


# A finger passed around a rim. Two nearly coincident modes beat slowly
# against one another. The breath is local to the player, out at the sides.
def halo(s,bar,beat,key,beats,vol,pan):
    t = axis(beats*s.q)
    f = hz(pitch(key))
    p = TAU*f*t
    x = (.7*sin(p+.19*sin(4*t))+.33*sin(p+TAU*U(.27,.56)*t)
         +.15*sin(p*2.006)+.075*sin(p*3.004)+.087*noise(t,f*2,.52*f))
    s.put((bar*s.meter+beat)*s.q,x*window(t,t[-1]*.46,t[-1]*.51),vol,pan)

def town(s):
    changes = ("D G7 B7 A D/F G6 G/A D "
               "G6 D/F Em Bm G D/A A7 D As A "
               "B7 Fm G D/F Em Bm G/A A "
               "G7 A/G Fm B7 Em D/F G6 A "
               "D G7 B7 A D/F G6 A7 D").split()
    # Take the last eighth out of the call. The queue keeps moving.
    cut = ("A d:1.5 -:.5|B:1.5 A F:.5|A:.5 B A:.5 d|c A:.5 -:.5 F:.5 G:.5|"
           "A d:.5 f -:.5|B d A|G:.5 B A c:.5|d:1.5")
    s.line(0,'reed',.55,cut,gate=.71)
    s.line(3,'pizz',.44,"-:1.5 A:.5 D:.5 F:.5")
    s.line(7,'silk',.56,"-:1.5 F:.5 G:.5 A:.5"
        "|B:1.5 d:.5 B|A:.5 f d:1.5|G:.5 B d:.5 g|f:2 d:.5 B:.5|"
        "d G:.5 B:1.5|A:.5 d f:.5 d|c:1.5 B:.5 A|F:2",12,.92)
    s.line(9,'pipe',.39,"-:2 A|B:.5 G:.5 E G|F:1.5|-:1.5 G:.5 B|A:2|G:.5 A B:.5 c|d:1.8")
    # The oars keep time through the two-bar break in the market.
    s.line(15,'silk',.315,"-:1.5 A d:.5|E:1.5 -:.5 A|E:1.5 -:.5 G",12,pan=-.22)
    s.line(16,'pizz',.62,"A d:1.5 -:.5|c -:.5 A:.5 F",gate=.75)
    s.line(18,'felt',.57,"F:.5 B d:1.5|c:1.5 A F:.5|G:.5 A:.5 B d|A:2 F|"
           "G B:.5 d B:.5|A F:.5 B:1.5|G:.5 B d:1.5|c:1.5",12)
    s.line(18,'cello',.34,"D:2 F|A:2|G:1.5 D:1.5|F:2|E B:2|D:2 F|G:2 B|A:2")
    s.line(25,'pipe',.54,"-:2 A:.5 B:.5|d:1.5 f:.5 g|e:1.5 c A:.5|"
           "c:.5 A c:.5 f|d:2 B|G B:.5 d:1.5|f:1.5 d:.5 A|B d:.5 g f:.5|e:1.5 c")
    s.line(26,'pick',.4,"B:2 G|A:.5 c A:.5 E|F:2|-:1.5 B:.5 A:.5 F:.5|G:2|A:2|G B:2|A:2",12)
    s.line(34,'silk',.565,cut,12,.87)
    s.line(35,'reed',.43,"-:1.5 G:.5 B|F:1.5 D:1.5|E:.5 A c:.5 A|F:2 A|"
           "G:.5 B G:.5 E|G E:.5 A:1.5|F:1.6")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        j = (i if i<16 else i-18)%8
        s.part(i,'bass',.52,ch,['0..-1-','0..1.-','0..-12','0...1-'][j%4]
               if j!=7 else '0..---',gate=.7)
        if i in (16,17): continue
        # Six eighths rocking between twos and threes, with a pair of dry
        # scissors (the brush and the wooden rim) at the end of a phrase.
        s.part(i,'pizz',.33,ch,['--2-3-','-3--1-','--3--2','-23---'][j%4],gate=.67,pan=.42)
        if j!=7:
            s.part(i,'silk' if i<8 or 18<=i<26 else 'felt',.29,ch,
                   ['1.3.2.','-12.3.','1.-32.','1.23.-'][j%4],gate=1.14,pan=-.36)
            if i<18 or i>=26:
                s.beat(i,'brush',.21,'---7--' if j%2 else '--5-6-',-.31)
                s.beat(i,'seed',.13,'-5--4-' if j<4 else '-4-5-3',.35)
        if j in (3,7):
            s.beat(i,'stick',.147,'---6-4',.21)
            s.beat(i,'brush',.135,'----7-',.21)
    s.note(41,.53,'felt','A',2.58,.212,-.24)
    s.line(41,'pizz',.32,"-:2 D:.5 F:.5")

def still(s):
    # A low thumb keeps the distances irregular. All the motion on the
    # outside of the lamp is slower than a breath.
    changes = ("D9 G7 D/F As B7 G6 Em D/A "
               "G7 Fm E7 B7 G6 D/F Em As G/D D9 G/D D").split()
    s.line(0,'wool',.428,"-:.75 A:1.25 d:2|-:1.5 e:1.7|B:2 A:1.5|")
    s.line(3,'felt',.19,"-:2 E:1.5|F:2 -:.5 A|G:2.5",12,pan=.19)
    s.line(5,'hum',.26,"- B:2|A:1.5 -:.5 G:1.6|F:2.2",gate=.98)
    s.line(8,'wool',.44,"- D B:2|A:2.5 F|G:1.5 B:.5 d:2|-:1.5 B:1.8")
    s.line(12,'hum',.249,"-:.5 d f:2 e:.5|B:1.5 d A:1.5|G:2 B:1.5|A:1.75 -:.75 c:1.2|d:2.5",gate=.97)
    s.line(16,'wool',.41,"-:2 G:1.7|F A:2|B:1.5 -:.5 A:1.6|F:2.4")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.note(i,.11 if i%3==1 else 0,'wool',ch[0],3.7,.347,0)
        s.note(i,[.34,1.15,.63,.24,1.87][i%5],'wool',ch[1],2.9,.226,.2)
        # Let an upper string resonate after the low note dies away.
        s.note(i,1.48 if i%2 else 2.12,'wool',ch[1]+12,2.24,.182,.08)
        if i in (2,4,7,9,11,15,18):
            s.note(i,2.77,'felt',ch[2],2.5,.145,-.25)
        if i in (3,7,11,17):
            s.note(i,1.3,'bow',ch[2],2.95,.122,.07)
    for i,n in enumerate("a f a e f d e a f d".split()):
        halo(s,i*2,-1.6,n,9,.104,(-1)**i*.8)
        halo(s,i*2,1.9,'d' if i not in (1,3,7) else 'A',8,.084,(-1)**(i+1)*.7)

def city(s):
    # One lock every four bars. The upper manual works seven strokes in
    # eight spaces. The lower line keeps moving through the empty space.
    changes = ("Bm B/A G7 Fs Em Bm/D A/C F "
               "D9 G7 B7 A G6 Fm E7 Fs "
               "Dm C7 Gm As Bm B/A G7 D/F Em G6 Fs F").split()
    subject = ("A d:1.5 e:.5 c|B:1.5 A:.5 F:2|G:.5 B A:.5 d:1.5 B:.5|c:3")
    s.line(0,'felt',.55,subject,12,.91)
    s.line(2,'cello',.37,"D:2 G:2|F:2 C:1.5|E B:1.5 G:.5 E|F:3|A E A:2|A+:2.7")
    s.line(4,'glass',.31,"-:2 B d|f:2 d:2|e:2 c:1.5|A+:2",12)
    s.line(8,'reed',.5,subject.replace('G:.5 B','F:.5 B')+"|d f:1.5 e:.5 d|c:1.5 B:.5 A F|G B:.5 A:1.5 e|c:2 B:1.5",gate=.93)
    s.line(10,'bow',.29,"F:2 D:2|E:3|G:2 B:2|A:3|B:2 G:2|F:3.5")
    s.line(16,'cello',.51,"A d:1.5 e:.5 f!|E G:1.5 B:.5 G|D G:1.5 B!:.5 A|E A:2.5")
    s.line(16,'glass',.33,"-:2 A f!|e:2 d c!|B!:2 G:1.5|A:3",12)
    s.line(20,'bow',.48,"f:2 d:1.5 c:.5|B:1.5 A:.5 F:2|G B:.5 A:.5 d:2|A:3 F|"
           "G B d:1.5 e:.5|g:2 f:1.5 d:.5|c:2 B:2|A+:2.8")
    s.line(22,'felt',.39,"-:2 G B|A F A:2|B G E:2|D:2 G B|F:2 B:2|A+:2 C F",12)
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'wool',.515,ch,'0.......')
        if i%4!=3 and not 16<=i<20:
            s.part(i,'pizz',.31,ch,['1234321-','1324312-','1234132-'][i%4],gate=.77,pan=-.41)
            s.part(i,'silk',.32,ch,'--3.2.1.' if i%2 else '1.2.3.--',gate=1.48,pan=.38)
        else:
            s.part(i,'felt',.31,ch,'1...2.3.',gate=1.33)
        if i%4==0:
            s.bell(i,0,'F' if i!=16 else 'D',4.1,.21,.37)
            halo(s,i,2,'a' if i%8==0 else 'e',11,.105,-.62)
        if i%4==3:
            s.beat(i,'rim',.11,'------65',-.35)
        if i<10 or 16<=i<20 or i>=24:
            s.note(i,.6,'bow',ch[0],3.55,.199,.05)

def mountain(s):
    changes = ("D/A G/A D/A As B7 G7 Em As "
               "D9 D/F G6 A Bm D/A G6 As "
               "Em Bm/D C G/B D/A G6 Em As "
               "B7 B/A G7 D/F Em D/F G6 A "
               "D G7 B7 A D/F G6 G/D As").split()
    # The stride belongs to all four players. Each takes the next few
    # stairs, a little higher than the last, over the same quiet footfall.
    s.line(0,'wool',.57,"A d:2|-:2 e|B:2 A|E:2.5|F B:2|d:2 B|G:2 E|A:2",12)
    s.line(1,'glass',.231,"-:.5 G B:1.5||-:1.5 E A:.5",12)
    s.line(7,'cello',.43,"-:2 A|D:1.5 F:.5 A|F A:2|G:1.5 B:.5 d|c:2 A|B d:2|A:2 F|G B d|e:2.5")
    s.line(12,'glass',.26,"- B d|e:1.5 d:1.5|B:2 A|E:1.7",12)
    s.line(16,'pipe',.48,"B:1.5 A:.5 G|F B:1.8|G:1.5 c!:.5 e|d:2 B|"
           "A d:1.5 e:.5|B:1.5 A G:.5|E G B|A:2.4")
    s.line(18,'wool',.33,"E:2 G|B:2|F:2 D|G D:2|E:1.5 G:1.5|E:2",12)
    s.line(24,'bow',.44,"F B:2|A:2 F|G B d|A:2.5|B d:2|A d f|g:1.5 f:.5 d|e:2")
    s.line(27,'cello',.31,"-:2 D|E G:2|F:2 D|G:2 B|A:2")
    s.line(32,'hum',.5,"A d:1.5 e:.5|B:1.5 A F:.5|A:.5 B A:.5 d|c:2 A|"
           "d f:1.5 e:.5|B d A|G:2 B|A:2.4",gate=.98)
    s.line(32,'pipe',.223,"-:2 A|G B:2|F:1.5 A:1.5|E:2|F:2 A|G:2 B|d:2.5|e:1.8",12)
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'wool',.51,ch,'0..',pan=.02)
        s.part(i,'felt',.251,ch,['-1.2.-','--1.3.','1.-2.-','--2.1.'][i%4],gate=1.52,pan=-.29)
        s.beat(i,'heel',.225,'7-4-5-' if i%4!=3 else '7-4---',.04)
        s.beat(i,'brush',.134,'-4---6' if i%2 else '---5--',.32)
        if 8<=i<16 or 24<=i<39:
            s.part(i,'silk',.206,ch,'--3.4.' if i%2 else '-2.3.-',gate=1.3,pan=.41)
        if i%2==0:
            halo(s,i,-1,'a' if i%4==0 else 'd',8,.17,.68 if i%4 else -.62)
        if i%8==7:
            halo(s,i,0,"e'",5.7,.092,.48)

def last(s):
    changes = ("Bm B/A G7 Fs "
               "Bm G6 D/F A B7 G6 Em Fs "
               "Bm D/A G7 As B7 Fm G6 A "
               "Em Bm/D G6 D/A C G/B As A "
               "G7 A/G Fm B7 Em D/F G6 A "
               "B7 D/A G7 As "
               "D G7 B7 A D/F G6 A7 D "
               "G/D D9 G6 Fs").split()
    # A single sheet gives way above the first downbeat. Let the wind
    # through the gap between the final chord and the first low strings.
    for side in [-1,1]:
        t = axis(8.9)
        snow = (.73*noise(t,164,90)+.41*noise(t,515,330)+.19*noise(t,2280,1250))
        s.put(-1.1,snow*window(t,1.58,7.2),.105,side*.74)
    s.line(0,'felt',.52,"f:1.5 d:.5 B|A:1.5 F D:.5|B G:2|F:2",12)
    s.line(0,'bow',.34,"B:2.8|A:2.8|G:2.8|F:2.4")
    s.line(4,'cello',.53,"A d:1.5 e:.5|B:2 A|F A d|c:2 A|"
           "B:1.5 d:.5 F|G:2 B|E G B|F:2.5")
    s.line(10,'silk',.39,"-:1.5 G:.5 B|c:2 B:.5 A:.5|F:2",12)
    s.line(12,'reed',.49,"F B:1.5 d:.5|e:2 d|B d:1.5 f:.5|e:2 A|"
           "d f:1.5 e:.5|c:2 A|G B A|c:2.4")
    s.line(12,'cello',.32,"D:2 F|A:2 F|G:2 D|E:2.5|F:2 A|F:2 C|D G B|E:2.5")
    s.line(20,'pipe',.56,"B e:1.5 f:.5|d:1.5 B A:.5|G B d|e:2 d|"
           "c! e:1.5 g:.5|d:2 B|A d:1.5 e:.5|c:2 A")
    s.line(22,'reed',.34,"- G B|A:2 F|G:2 E|G:2 D|E G A|E:2")
    s.line(24,'bow',.41,"E:2 G|B:2 D|A:2 B|c:2.5|d f:1.5 e:.5|c:2 A|"
           "F A c|d:2 F|G B:1.5 d:.5|A d:1.5 f:.5|g:2 d|e:2")
    s.line(28,'cello',.39,"G:2 D|E:2 A|F:2 A|F D:2|E:2 G|F:2 A|G:2 B|A:2")
    s.line(32,'reply',.43,"B:2 G|F:2 A|B d B|A:2|F B:2|A:2 F|G:2 B|A:2")
    s.line(28,'silk',.346,"B:2 d|c A:2|F A:2|B:2 F",12)
    s.line(34,'reed',.33,"G:2 B|E A:2|D:2 F|F A:2|G B d|E:2.5")
    s.line(36,'pipe',.54,"d:2 f|e:1.5 d:.5 A|B d:2|e:1.5 d c:.5")
    # Mother has the whole line here. The others pass its upper octave
    # from desk to desk and keep their own moving parts underneath.
    s.line(40,'hum',.865,SONG,gate=1,pan=-.11)
    for j,inst in enumerate(('silk','pipe','felt','bow')):
        s.line(40+2*j,inst,(.321,.317,.396,.385)[j],'|'.join(SONG.split('|')[2*j:2*j+2]),12,.96)
    s.line(40,'reply',.45,"F:2 A|G:1.5 F D:.5|F:2 B|A:2 E|"
           "A d:2|G B F|E G:.5 F A:.5|F:2.6",gate=.98)
    s.line(40,'cello',.37,"D:2 F|G D:2|B,:2 F|E:2.5|F A:2|D:2 E|G E:2|D:2.8")
    # A last, high strand enters on the answer and rings over the release.
    s.line(44,'glass',.222,"-:1.5 A:1.5|B:2 d|e:2 c|d:2.85",12,pan=-.46)
    s.line(48,'wool',.56,"B:2 A|F:2 D|G D:2|F:2",12)
    s.line(48,'hum',.43,"G:1.5 B:1.5|A:2.3|G:1.6|F:1.6")
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'bass' if 4<=i<48 else 'wool',.61,ch,'0..1..' if 12<=i<47 else '0.....')
        s.part(i,'felt',.35,ch,'1.2.3.' if 4<=i<47 else '1..2..',gate=1.38)
        if 4<=i<47:
            s.beat(i,'deep',.41,'8-----' if i%2==0 else '7---5-')
        if 8<=i<47:
            s.part(i,'silk',.29,ch,'-2.3.4' if i%2 else '-1.4.3',gate=1.48)
        if 12<=i<48:
            s.note(i,0,'bow',ch[0],2.91,.26,-.05)
        if 16<=i<47:
            s.beat(i,'brush',.33,'--7-5-',-.32)
        if 20<=i<47:
            s.part(i,'pick',.29,ch,['12-431','13-241','12-314','1-23-4'][i%4],gate=1.18)
        if 24<=i<47:
            s.beat(i,'skin',.32,'8--6--' if i%2 else '8---6-',.16)
        if 28<=i<47:
            s.beat(i,'seed',.21,'-5-6-7',.39)
            s.part(i,'pizz',.34,ch,'--2--1' if i%2 else '---3-2',pan=-.37)
        if 36<=i<48:
            halo(s,i,-.5,'a' if i%2==0 else 'd',5,.18,(-1)**i*.7)
        if i in (0,20,40,47):
            s.bell(i,0,'B,' if i==0 else 'E' if i==20 else 'D',4.5,.32,-.15)

def firstsnow(s):
    changes = ("D G7 B7 A D/F G6 Em D "
               "G7 D/F Em D/A G6 B7 G/A A "
               "D9 G7 B7 A D/F G6 A7 D").split()
    # Her first answer comes in the space where the singer took a breath
    # in the title. She finishes the cadence after the singer lets go.
    s.line(0,'hum',.69,SONG,gate=.98,pan=-.16)
    s.line(3,'reply',.372,"-:2.25 A:.75|d:1.5 e:.5 -|B:1.5 A G:.5",gate=.94)
    s.line(6,'reply',.46,"E:1.5 F G:.5|F:2.5",gate=.99)
    s.line(8,'reply',.61,"B d:1.5 f:.5|A:1.5 F D:.5|G:.5 A B:.5 d|A:2|"
           "B e:1.5 d:.5|F B A|G B:.5 d:1.5|c:2.3",gate=.98)
    s.line(9,'hum',.484,"-:1.5 A:.5 d|e:2 B|F:1.5 A:1.5|G:2 B|D:2 F|E:2 G|A:2",gate=.98,pan=-.16)
    s.line(16,'hum',.62,SONG,gate=1,pan=-.16)
    s.line(16,'reply',.53,"- F:1.5 A:.5|G:1.5 F D:.5|F:.5 G F:.5 B|A:1.5 E:1.5|"
           "F A:1.5 B:.5|G B F|E G:.5 F A:.5|F:1.5 A:.5 d",gate=.99)
    for i,key in enumerate(changes):
        ch = CHORD[key]
        s.part(i,'wool',.54,ch,'0..')
        if i%8!=7:
            s.part(i,'felt',.27,ch,['-1.2..','--2.1.','-12.3.','1..2..'][i%4],gate=1.24)
        if i in (5,9,13,16,18,20,21):
            s.part(i,'silk',.202,ch,'--1.3.' if i%2 else '-2.1..',12,1.5,pan=.39)
        if i in (7,11,15,23):
            halo(s,i,-.5,'a',5,.117,-.62)
    s.line(7,'glass',.175,"-:1.5 a:.5 f|d:2",12)
    s.line(15,'glass',.161,"-:1.5 e:.5 c|A:2",12)
    s.note(23,2.54,'glass',"d'",2.68,.15,.43)


@lru_cache(maxsize=1)
def weighting(n):
    # BS.1770 K weighting in the frequency domain.
    w = np.arange(n//2+1)*np.pi/n
    u = 1j*np.tan(w)
    a,b = np.tan(np.pi*1681.97445/SR),np.tan(np.pi*38.13547/SR)
    shelf = (1.5848647*u*u+1.25872*a*u/.707175+a*a)/(u*u+a*u/.707175+a*a)
    hp = (1+b/.500327+b*b)*u*u/(u*u+b*u/.500327+b*b)
    return (shelf*hp).astype('complex64')

def weighted_energy(x):
    # Overlap-save with 46 ms of filter history bounds peak memory on long loops.
    n,history = 16384,2048
    step = n-history
    size = x.shape[1]
    h = weighting(n)
    e = np.zeros(size,F)
    for y in x:
        padded = np.pad(y,(history,-size%step),mode='wrap')
        for j in range(0,size,step):
            v = np.fft.irfft(np.fft.rfft(padded[j:j+n])*h)
            e[j:j+step] += v[history:history+min(step,size-j)]**2
    return e

def level(x,music):
    e = weighted_energy(x)
    if music:
        step = SR//10
        m = e[:len(e)//step*step].reshape(-1,step).mean(1)
        l = np.convolve(m,[.25]*4,'valid')
        p = l[l>1.1725e-7]
        energy = p[p>p.mean()*.1].mean()
    else:
        # A short momentary window keeps a crisp strike from being turned
        # up just because its decay is very quiet.
        k = min(frames(.08),len(e))
        total = np.concatenate(([0.],np.cumsum(e,dtype=np.float64)))
        energy = (total[k:]-total[:-k]).max()/k
    return 10*np.log10(energy+1.e-12)-.691

def limit(x,music):
    # Stereo-linked, circular look-ahead gain. Fast attack, slower recovery.
    if np.max(np.abs(x)) <= .743: return
    size = 98
    n = x.shape[1]
    z = np.pad(np.abs(x).max(0),(0,-n%size),mode='wrap' if music else 'constant')
    peaks = z.reshape(-1,size).max(1)
    loss = (1-.743/np.maximum(peaks,.743))
    env = loss.copy()
    for i in range(-5,32):
        shift = np.roll(loss,i)
        if not music:
            if i>0: shift[:i]=0
            elif i<0: shift[i:]=0
        env = np.maximum(env,shift*exp(-max(0,abs(i)-1)/(2 if i<0 else 9)))
    xp = (np.arange(len(env)+2)-.5)*size
    gain = np.interp(np.arange(n),xp,1-np.pad(env,1,mode='wrap' if music else 'edge'))
    x *= gain

def save(folder,name,x,target,music=False):
    if not music:
        x *= window(axis(x.shape[1]/SR),.0007,min(.065,x.shape[1]/SR*.18))
    x *= 10**((target-level(x,music))/20)
    limit(x,music)
    if music and np.max(np.abs(x))>.742:
        x *= 10**((target-level(x,music))/20)
        limit(x,music)
    # TPDF dither. Leave the two zero crossings at effect boundaries exact.
    y = rng.random((x.shape[1],2),dtype=F)
    y -= rng.random(y.shape,dtype=F)
    y += x.T*32767
    np.rint(y,out=y)
    if not music: y[[0,-1]]=0
    with wave.open(str(folder/(name+'.wav')),'wb') as file:
        file.setparams((2,2,SR,0,'NONE','NONE'))
        file.writeframes(y.astype('<i2').tobytes())

def music(folder):
    global rng
    info = {}
    for i,song in enumerate([title,home,uneasy,road,fight,boss,
                             town,still,city,mountain,last,firstsnow]):
        rng = np.random.default_rng(SEED+i)
        drum.cache_clear()
        wire.cache_clear()
        name = song.__name__
        s = Score(name)
        song(s)
        # Shape the phrases before they reach the room. Match first and last
        # gain and slope so that a held tone can cross the repeat.
        curves = [
            [(0,-1),(4,-.3),(6,1),(8,-1),(11,1),(15,-1.9),(18,0),(21,1),(23,-1)],
            [(0,0),(6,.5),(8,-1.5),(13,1),(16,-.5),(19,-1.4),(22,0),(26,-1)],
            [(0,0),(7,-.8),(12,0),(15,-1.8),(17,0)],
            [(0,-.4),(5,0),(9,1),(12,-.3),(18,1),(20,-1.5),(24,-1.8),(29,.6),(34,0)],
            [(0,0),(6,-.3),(11,1),(16,-.7),(22,.6),(24,-1.6),(27,-1.4),(29,1),(37,0)],
            [(0,0),(7,-.6),(11,0),(19,1),(22,.8),(24,-3.6),(27,-3.3),(30,-2.4),(32,1),(40,.5),(47,0)],
            [(0,0),(6,.6),(9,-.8),(14,.8),(17,-1.3),(22,.1),(26,-1),(31,.5),(36,.8),(40,0)],
            [(0,-.4),(4,.4),(8,-.45),(12,-.3),(16,-.7),(19,-.4)],
            [(0,-.5),(6,.4),(12,-1),(16,.6),(19,0),(22,1),(26,-.5)],
            [(0,-1),(7,0),(13,.25),(16,-1),(21,.5),(24,-.8),(30,.5),(35,.9),(39,-1)],
            [(0,-2.6),(4,-2.7),(11,-2),(18,-1.33),(23,-.75),(24,-2.35),
             (31,-.25),(36,.44),(39,.69),(42,.57),(46,1.98),(48,0),(51,-2.45)],
            [(0,-1.3),(5,.1),(8,-1),(12,.3),(15,-2.4),(17,-.4),(21,1),(23,-1.3)]
        ]
        points = curves[i]+[(s.bars,curves[i][0][1])]
        def bar_frame(bar):
            return round(s.buf.shape[1]*bar/s.bars)
        for (bar,a),(end,b) in zip(points,points[1:]):
            u = np.linspace(0,1,bar_frame(end)-bar_frame(bar),endpoint=False,dtype=F)
            s.buf[:,bar_frame(bar):bar_frame(end)] *= 10**((a+(b-a)*smooth(u))/20)
        tail,send = [(2.45,.32),(1.25,.21),(3.15,.41),(2.05,.28),(1.24,.21),(2.95,.34),
                     (1.48,.2),(2.65,.23),(3.05,.35),(4.6,.42),(3.24,.31),(2.85,.29)][i]
        x = s.room(tail,send)
        save(folder,name,x,-18,True)
        info[name] = dict(bpm=FORM[name][2],beats_per_bar=s.meter,bars=s.bars,seconds=s.buf.shape[1]/SR)
        print(name,flush=True)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')

# Effects use the music's instruments plus a small set of physical gestures.
# Numbers on the right are short-window K-weighted levels, not peak levels.
CUES = {
    'tap':(.12,-25),'move':(.08,-29),'nope':(.25,-21.5),
    'page1':(.25,-26),'page2':(.25,-26),'page3':(.25,-26),
    'ring':(1.6,-17),'fray':(1.4,-16),'door':(.6,-18),'untie':(1.8,-13.8),
    'thread':(1.6,-17.8),'got':(.6,-19.5),'coin':(.35,-21),'wear':(.35,-20),
    'join':(1.6,-15.8),'memory':(1.8,-16.2),'chapter':(2.6,-14.8),'meet':(.9,-18),
    'hit1':(.22,-22),'hit2':(.22,-22),'hit3':(.22,-22),'hit4':(.22,-22),
    'smash1':(.45,-17.7),'smash2':(.45,-17.7),
    'hurt1':(.28,-21),'hurt2':(.28,-21),'hurt3':(.28,-21),
    'block1':(.30,-20.5),'block2':(.30,-20.5),'guard':(.35,-20.5),
    'mend':(.7,-19.5),'vow':(.9,-18.5),'kept':(.9,-17.5),'broken':(.8,-17.8),
    'foevow':(.8,-17.7),'knot':(.2,-23.5),'down':(.8,-19.2),'calm':(2.4,-13.8),
    'won':(1.8,-17),'level':(1,-16.4),'lost':(1.8,-17.2)
}

class Cue(Stage):
    def tone(self,start,key,kind,vol=1,dur=.42,pan=0):
        n = pitch(key) if isinstance(key,str) else key
        x = sing(kind,n,dur) if kind in SUSTAIN else pluck(kind,n,dur)
        self.put(start,x,vol,pan)

    def play(self,kind,vol,dur,notes):
        for i,(start,key) in enumerate(notes):
            self.tone(start,key,kind,vol,dur,.19*sin(1.83*i))

    def brush(self,start,duration,f,vol,peak=.17,pan=0,width=.61):
        t = axis(duration)
        a = smooth(t/(duration*peak))*smooth((duration-t)/(duration*(1-peak)))
        r = noise(t,f,f*width)*a**1.5
        self.put(start,r*(1+.18*sin(t*106)+.094*sin(t*217)),vol,pan)

    def grains(self,start,duration,n,f,vol,spread=.42,power=1):
        # Overlapping individual slips of fibres and paper. Scatter is wider
        # on shelves than on a single taut string.
        for i in range(n):
            q = U(0,1)**power
            t = axis(U(.006,.036))
            freq = f*U(.56,1.65)
            a = noise(t,freq,.36*freq)*exp(-t/U(.002,.009))
            a += sin(TAU*t*freq*.42)*exp(-t/.004)
            self.put(start+q*duration,a*window(t,.00065,.005),
                     vol*U(.32,1.2)*(1-.73*q),U(-spread,spread))

    def wood(self,start,f,vol,life=.048,pan=0):
        t = axis(5*life)
        x = modes(t,f,[(1,.95,life),(1.65,.68,life*.62),(2.41,.55,life*.58),
                      (3.86,.32,life*.38),(6.21,.19,life*.27)],.16,.0011)
        self.put(start,x,vol,pan)
        self.brush(start,life*1.3,1650,vol*.32,.049,pan)

    def metal(self,start,f,vol,life=.16,pan=0):
        t = axis(5*life)
        self.put(start,modes(t,f,[(1,1,life),(1.012,.52,life*.86),(1.52,.36,life*.66),
                    (2.714,.53,life*.61),(4.08,.24,life*.43),(5.37,.18,life*.21)],
                    attack=.00086),vol,pan)

    def pull(self,start,duration,f0,f1,vol,pan=0,shape=.7):
        t = axis(duration)
        u = t/duration
        a = f0+(f1-f0)*u**shape
        phase = (np.cumsum(a*(1+.008*sin(95*t)),dtype=float)*(TAU/SR)).astype(F)
        x = sin(phase)+.42*sin(2.01*phase)+.28*sin(3.02*phase)+.15*sin(4.14*phase)
        x += .16*noise(t,1470,680)
        self.put(start,x*window(t,duration*.13,duration*.47)*(.72+.26*sin(63*t)),vol,pan)

    def light(self,start,length,volume):
        # Each harmonic lights a little farther along the cord.
        for i,key in enumerate("A d e a b d' e' a'".split()):
            q = (i/8)**1.35
            self.tone(start+length*q,key,'glass',volume*(1-.67*q),.39,1.38*q-.55)
        self.brush(start,length*1.67,3700,volume*.109,.42,.28)

def interface(s,name):
    if name=='tap':
        s.wood(0,344,.68,.018)
        s.brush(.002,.069,1110,.52,.09)
        s.grains(.001,.05,15,3450,.37)
        s.wood(.036,517,.21,.014)
    elif name=='move':
        s.brush(0,.056,1670,.43,.235)
        s.wood(.005,723,.47,.011)
    elif name=='nope':
        s.wood(0,454,.38,.012)
        s.tone(0,'e','reed',.67,.035)
        s.buf[:,:frames(.18)] *= 1-smooth((axis(.18)-.041)/.029)
        s.wood(.134,347,.41,.018)
        s.tone(.132,'B','reed',.74,.047)
    elif name.startswith('page'):
        r = [.92,1.09,1.][int(name[-1])-1]
        s.brush(0,.101,2210*r,.24,.09,-.14)
        s.brush(.012,.193*r,1250*r,.45,.42,.16)
        s.grains(0,.168,42,3100*r,.23,power=1.4)
        s.wood(.126*r,467/r,.24,.021,.19)
        s.brush(.114*r,.103,3470,.085,.37,.26)

def story(s,name):
    if name=='ring':
        s.wood(0,493,.24,.021)
        for d,f,vol,p in [(0,988,.83,-.13),(.098,1001,.31,.14),(.485,987,.23,-.15)]:
            s.put(d,bronze(f,1.48),vol,p)
    elif name=='fray':
        for i in range(9):
            d = .115*i+U(.0,.032)
            p = (-1)**i*U(.21,.89)
            s.brush(d,.29,1230+i*320,.29,.295,p)
            s.pull(d,.193,U(172,310),U(368,830),.21,p)
            s.grains(d,.25,39,2050+i*225,.47,.86)
        s.wood(0,246,.38)
        s.brush(.073,1.27,630,.29,.65)
        s.pull(.37,.818,181,364,.27)
    elif name=='door':
        s.wood(0,387,.61,.026)
        s.wood(.062,204,.76,.037,-.16)
        s.pull(.028,.312,316,123,.48,-.15)
        s.brush(.069,.464,610,.47,.49,.21)
        s.wood(.268,105,1.23,.087,.1)
        s.wood(.292,275,.61,.053)
        s.grains(.27,.172,20,1240,.37)
        s.brush(.346,.244,1300,.24,.37)
    elif name=='untie':
        s.grains(0,.29,40,2700,.25,power=.56)
        s.wood(0,775,.16,.015)
        s.pull(0,.264,183,386,.41)
        s.wood(.208,526,.39)
        s.light(.21,.64,.57)
        s.play('bow',.32,.88,[(.24,'D'),(.31,'A'),(.44,'f')])
        s.play('felt',.78,.85,[(.205,'D,'),(.286,'A'),(.352,'d'),(.53,'e'),(.88,'b'),(1.08,'a')])
        s.metal(.763,hz(86),.19,.34,.3)
    elif name=='thread':
        s.grains(0,.56,28,3400,.27,.29,power=1.53)
        s.tone(0,'B','silk',.43)
        s.pull(.051,1.29,183,294,.41,.21,1.42)
        s.brush(.16,1.22,1800,.11,.76,-.22)
        s.tone(.66,'e','bow',.23,.53,-.12)
        s.tone(1.099,'a','glass',.32,.28,.39)
        s.grains(1.08,.092,8,4100,.14)
    elif name=='got':
        s.brush(0,.163,1040,.28)
        s.wood(.012,324,.45)
        s.play('silk',.76,.225,[(0,'A'),(.085,'d'),(.158,'f')])
        s.tone(.158,'a','felt',.39,.235)
    elif name=='coin':
        for d,f,p in [(0,1568,-.27),(.059,1860,.16),(.143,1398,-.1),(.208,1860,.3)]:
            s.metal(d,f,.54,.055,p)
            s.wood(d,f*.36,.47,.012,p)
        s.brush(.012,.223,3810,.15)
    elif name=='wear':
        s.brush(0,.063,1820,.22,.07)
        s.brush(0,.274,880,.51,.37,-.22)
        s.grains(.018,.15,21,1800,.26)
        s.wood(.166,236,.81,.034,.15)
        s.metal(.188,733,.33,.046,.15)
        s.tone(.172,'D','pizz',.61,.088)
    elif name=='join':
        for d,p in [(0,-.3),(.27,.27),(.535,-.17),(.553,.17)]:
            s.put(d,drum('heel',int(U(0,5))),.41,p)
        s.play('silk',.75,.55,[(0,'A'),(.27,'d'),(.535,'e'),(.832,'B'),(1.02,'A')])
        s.play('reed',.46,.27,[(.27,'F'),(.535,'G'),(.832,'G'),(1.02,'F')])
        s.play('felt',.66,.66,[(.53,'G,'),(1.02,'D,'),(1.05,'d')])
    elif name=='memory':
        s.tone(0,'f','glass',.46,.64)
        for i,key in enumerate(['A','d','e']):
            # A reversed swell meets the forward note at the point of recall.
            x = pluck('felt',pitch(key)+12,.4)
            s.put(i*.14,x[::-1],.42,.26-.28*i)
            s.tone(.89+i*.14,key,'felt',.59,.37,-.2+.21*i)
        s.tone(.492,'B','hum',.35,.68)
        s.brush(.09,1.58,2880,.036,.61)
    elif name=='chapter':
        s.wood(0,156,.65,.091)
        s.brush(0,.64,1180,.27,.45)
        s.grains(.02,.46,54,2680,.19)
        s.play('felt',.78,.95,[(.115,'D,'),(.27,'A'),(.565,'d'),(.95,'e'),(1.36,'B'),(1.7,'A')])
        s.play('bow',.29,1.24,[(.39,'D'),(.56,'F')])
        s.put(1.34,bronze(hz(74),1.68),.22,.25)
    elif name=='meet':
        s.wood(0,623,.63,.024)
        s.brush(0,.333,1560,.265,.61)
        s.put(.01,drum('skin',1),.61)
        s.play('pick',.57,.115,[(.017,'f'),(.132,'B'),(.24,'f')])
        s.wood(.24,402,.68,.078)
        s.tone(.264,'c','reed',.32,.115)
        s.metal(.436,882,.59,.135)
        s.metal(.51,1175,.37,.097)
        s.grains(.233,.24,21,2420,.31)

def contact(s,name):
    i = int(name[-1])-1
    if name.startswith('hit'):
        f = [206,248,176,220][i]
        s.brush(0,.083,1420,.53,.249)
        s.wood(.018,f,.98,.041)
        s.wood(.027,f*2.41,.48,.024,.19)
        s.grains(.018,.121,25,2850,.59,power=1.7)
        s.tone(.02,[50,52,47,54][i],'pizz',.55,.079)
    elif name.startswith('smash'):
        f = [126,109][i]
        s.brush(0,.119,1660,.46,.094)
        s.wood(.044,f*3.11,1.27,.054,-.15)
        s.put(.043,drum('deep',i),.68)
        s.wood(.043,f,1.14,.077)
        s.metal(.046,f*4.27,.82,.107,-.18)
        s.wood(.082,f*1.65,.49,.057,.2)
        s.grains(.049,.26,45,2370,.56,power=1.45)
    elif name.startswith('hurt'):
        k = [1,.91,1.1][i]
        s.wood(0,161*k,.74,.046)
        s.brush(.005,.21,732*k,.49,.26)
        s.pull(.02,.221,332*k,118*k,.79)
        s.brush(.036,.23,1980,.131,.32)
    else:
        k = [1,1.125][i]
        s.wood(0,262*k,.86,.04)
        s.metal(.006,588*k,.64,.068)
        s.metal(.039,881*k,.58,.072,.18)
        s.brush(0,.09,2860,.38)
        s.tone(.035,'D','pizz',.62,.12)

def battle(s,name):
    if name=='guard':
        s.put(0,drum('heel',4),.94,-.22)
        s.brush(.015,.166,960,.32)
        s.put(.123,drum('skin',3),1.16,.18)
        s.wood(.123,182,.52)
        s.tone(.144,'A','pick',.54,.109)
        s.wood(.126,346,1.02,.037)
        s.metal(.178,790,.34,.043)
    elif name=='mend':
        for i,d in enumerate([0,.084,.163,.232]):
            s.grains(d,.032,9,2620,.24)
            s.tone(d,[66,69,66,69][i],'pick',.52,.055,(-1)**i*.27)
        s.brush(.105,.59,1370,.119,.4)
        s.tone(.261,'d','hum',.57,.22)
        s.tone(.283,'f','silk',.55,.25)
    elif name=='vow':
        s.wood(0,205,.51)
        s.pull(.008,.489,154,218,.31)
        s.play('cello',.51,.32,[(0,'D'),(.33,'A')])
        s.play('pick',.68,.24,[(0,'D'),(.163,'F'),(.34,'A')])
        s.grains(.214,.27,30,1740,.24,power=.48)
        s.wood(.514,427,.84,.045)
        s.tone(.514,'d','pizz',.85,.21)
    elif name=='kept':
        s.pull(0,.127,159,322,.35)
        s.wood(.067,489,.55)
        s.light(.07,.41,.47)
        s.play('silk',.71,.42,[(.066,'F'),(.127,'A'),(.244,'d'),(.39,'f')])
        s.tone(.21,'D','bow',.32,.32)
    elif name=='broken':
        s.grains(0,.075,30,4240,.45)
        s.pull(0,.1,417,538,.38)
        s.wood(.069,620,.77,.017)
        s.pull(.07,.271,439,135,.62,shape=.41)
        s.play('pizz',.64,.163,[(.07,'f'),(.183,'c')])
        s.buf[:,frames(.23):] *= 1-smooth(axis(.57)/.062)
        s.tone(.461,'E','felt',.53,.184)
    elif name=='foevow':
        s.tone(0,'B,','cello',.32,.44)
        s.tone(.1,'F','reed',.155,.36)
        for i,d in enumerate([0,.217,.434,.651]):
            s.wood(d,657 if i%2 else 472,.63+.1*i,.019)
            s.metal(d,1260,.38,.038)
        s.tone(.638,'c','pick',.72,.085)
    elif name=='knot':
        s.grains(0,.04,7,2130,.23)
        s.wood(.003,711,.34,.014)
        s.tone(0,'b','pizz',.77,.064)
        s.tone(.023,"d'",'silk',.49,.055)
    elif name=='down':
        s.wood(0,219,.53)
        s.brush(.015,.626,1080,.224,.26)
        s.grains(.011,.616,87,2670,.26)
        s.play('silk',.48,.176,[(0,'e'),(.07,'d'),(.151,'A'),(.269,'F'),(.421,'D')])
        s.tone(.219,'A','hum',.233,.225)
    elif name=='calm':
        s.tone(0,'B','felt',.54,.62)
        s.grains(0,.28,25,1760,.137)
        s.play('hum',.52,.407,[(.077,'A'),(.56,'d'),(1.08,'e')])
        s.play('felt',.63,.7,[(.56,'G,'),(.61,'B'),(1.06,'A'),(1.38,'B'),(1.69,'A')])
        s.play('bow',.31,.58,[(1.17,'D'),(1.21,'F'),(1.27,'A')])
        s.light(1.17,.72,.31)
        s.tone(1.58,'d','felt',.54,.55)
    elif name=='won':
        s.put(0,drum('skin',2),.63)
        s.put(.231,drum('brush',2),.37,.22)
        s.play('pick',.67,.26,[(0,'A'),(.203,'d'),(.303,'e'),(.569,'B'),(.84,'A')])
        s.play('reed',.49,.33,[(.513,'G'),(.879,'F')])
        s.play('felt',.68,.51,[(.86,'D,'),(.88,'A'),(.912,'d')])
        s.brush(.63,1.08,1700,.073,.32)
    elif name=='level':
        s.wood(0,380,.47)
        s.metal(.012,932,.39,.077)
        s.metal(.077,1174,.41,.097)
        s.play('silk',.54,.167,[(0,'A'),(.071,'d'),(.141,'f'),(.201,'a')])
        s.tone(.342,"d'",'glass',.64,.48)
        s.put(.342,bronze(hz(74),.797),.57,.24)
        s.tone(.342,'d','pipe',.49,.345)
    elif name=='lost':
        s.brush(0,.37,830,.21)
        s.put(0,drum('heel',3),.62,-.23)
        s.put(.176,drum('heel',4),.49,.23)
        s.play('felt',.61,.355,[(.227,'d'),(.48,'B'),(.698,'F'),(1.169,'D')])
        s.play('cello',.49,.46,[(.116,'G'),(.99,'B,')])

def effects(folder):
    global rng
    for i,(name,(length,target)) in enumerate(CUES.items()):
        rng = np.random.default_rng(SEED+101+i)
        wire.cache_clear()
        drum.cache_clear()
        s = Cue(length)
        if name.startswith(('hit','smash','hurt','block')):
            contact(s,name)
        elif name.startswith(('tap','move','nope','page')):
            interface(s,name)
        elif name in 'ring fray door untie thread got coin wear join memory chapter meet'.split():
            story(s,name)
        else:
            battle(s,name)
        if length>=.7:
            x = s.room(min(length,1.75),.28 if length>=1.6 else .163,.69)
        else:
            x = s.room(.26,.106,.39)
        save(folder,name,x,target)
    print(len(CUES),'effects',flush=True)

if __name__=='__main__':
    then = time.perf_counter()
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    music(folder)
    effects(folder)
    print('Rendered in %.2f seconds' % (time.perf_counter()-then))
