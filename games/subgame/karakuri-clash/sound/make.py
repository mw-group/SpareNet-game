"""Karakuri Clash. Original score and procedural foley, rendered entirely in memory."""
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import wave

import numpy as np

SR = 44100
FFMPEG = '/opt/homebrew/bin/ffmpeg'
SEED = 721403
rng = np.random.default_rng(SEED)
tau = 2*np.pi
sin, exp, sqrt = np.sin, np.exp, np.sqrt


def frames(seconds):
    return round(seconds*SR)


def axis(seconds):
    return np.arange(frames(seconds))/SR


def db(d):
    return 10**(d/20)


def hz(midi):
    return 440*2**((midi-69)/12)


def phase(frequency):
    return tau/SR*np.cumsum(frequency)


def ramp(x):
    x = np.clip(x, 0., 1.)
    return x*x*(3-2*x)


def envelope(t, rise=.0006, fall=.008):
    return ramp(t/rise)*ramp((t[-1]-t)/fall)


def rms(x):
    return sqrt(np.mean(x*x)+1e-20)


def band(t, low, high, slope=3):
    # Independent turbulent excitations, with rounded skirts at both edges.
    n = len(t)
    size = 1 << (n-1).bit_length()
    f = np.fft.rfftfreq(size, 1/SR)
    a = (f/low)**slope
    spec = np.fft.rfft(rng.normal(size=size))
    spec *= a/sqrt((1+a*a)*(1+(f/high)**(slope*2)))
    x = np.fft.irfft(spec)[:n]
    return x/rms(x)


def drift(t, rate):
    n = max(3, int(t[-1]*rate)+2)
    return np.interp(t, np.arange(n)/rate, rng.normal(size=n))


def modes(t, f, decay, ratios, gains, bend=0., relax=.02, spread=.006):
    # Ratios encode the non-harmonic flexural modes of bars, shells and plates.
    ph = tau*f*(t+bend*relax*(1-exp(-t/relax)))
    x = np.zeros_like(t)
    for r, a in zip(ratios, gains):
        u = r*rng.uniform(1-spread,1+spread)
        x += a*sin(u*ph+rng.uniform(-.6,.6))*exp(-t*(.6+.4*r**.64)/decay)
    return x


def wood(f=390, decay=.036, edge=1., length=None):
    t = axis(length or min(.52, decay*5))
    y = modes(t, f, decay, [1,1.53,2.64,4.18,6.27,8.4],
              [.93,.32,.59,.27,.16,.095], .056,.005,.028)
    y += edge*(.64*band(t,1250,8100)*exp(-t/.0021)
               +.38*band(t,480,2600)*exp(-t/.009))
    return np.tanh(y*.98)*envelope(t,.00035,.006)


def skin(f, d, stick=.42, scoop=.84):
    t = axis(d*5)
    x = modes(t, f, d, [1,1.5,1.6,2.02,2.41,2.98,3.55,4.72],
              [1,.19,.25,.22,.15,.13,.09,.06],scoop,.017,.014)
    x += (.33*band(t,140,650)*exp(-t/.027)+stick*band(t,850,4700)*exp(-t/.006))
    return np.tanh(1.22*x)*envelope(t,.00058,.013)


def bronze(f, length, gong=False):
    t = axis(length)
    y = np.zeros_like(t)
    # Paired, beating partials. The large plate blooms after its initial pitch dive.
    for i, r in enumerate([1,1.47,2.18,2.75,3.91,4.13,5.72,6.43,7.77,9.23,11.71,13.1,15.2]):
        if r*f>15000:
            break
        p = tau*f*r*(t+(.007 if gong else .00038)*(1-exp(-t/(.077 if gong else .016))))
        if gong:
            p += .29*sqrt(r)*sin(tau*1.47*f*t)*exp(-t/.22)
        q = tau*rng.uniform(1.2,4.2)*t
        e = ramp(t/(.004 if i<2 or not gong else .028+.009*r))
        a = (1 if i!=1 else .58)/r**.68
        y += a*e*(sin(p)+.53*sin(p+q+.8))*exp(-t*(1.7+.56*r)/length)
    y += .32*band(t,860,5200)*exp(-t/.018)
    return .72*y*envelope(t,.00055,length*.24)


def add(buf, at, x, vol=1., pan=0.):
    # Clip only the local working buffer. Music is folded onto the loop later.
    i = frames(at)
    lo, hi = max(i,0), min(i+len(x),len(buf))
    if hi<=lo:
        return
    z = x[lo-i:hi-i]*vol
    buf[lo:hi,0] += z*sqrt(1-pan)
    buf[lo:hi,1] += z*sqrt(1+pan)


def room(x, wet, decay, periodic=False):
    # Scattering off the stage, two side walls and a diffuse, dark auditorium.
    # Circular convolution for the score includes even the last note's reflections.
    n = len(x)
    size = n if periodic else 1 << (n+frames(decay)-1).bit_length()
    src = np.fft.rfft(x.mean(axis=1), size)
    t = axis(decay)
    tail = ramp((t-.012)/.035)*exp(-6*t/decay)
    for c in (0,1):
        h = (band(t,160,4100)*exp(-3*t/decay)+band(t,180,1800))*tail
        h *= .72/np.linalg.norm(h)
        for dt, v in zip([.009,.014,.023,.036,.047,.068],[.42,.37,-.28,.29,-.2,.12]):
            h[frames(dt+rng.uniform(-.002,.002))] += v
        x[:,c] += wet*np.fft.irfft(src*np.fft.rfft(h,size),size)[:n]


# Plectrum, bridge and strings. Each string has independent pitch settling,
# touch point, soundboard response and partial decay rates.
def string(note, dur, kind='lute', scoop=0.):
    harp = kind=='zither'
    bass = kind=='bass'
    f = hz(note+rng.normal(0,.024))
    release = .105 if harp else .051 if bass else .064
    decay = .53 if harp else .32 if bass else .196
    t = axis(min(4.7*decay,dur+release))
    bend = .011*exp(-t/.042)+scoop/17.3*exp(-t/.032)
    ph = phase(f*(1+bend+.0035*sin(tau*5.7*t)*ramp(t/.22)))
    point = rng.uniform(.115,.196) if not bass else .215
    y = np.zeros_like(t)
    for h in range(1,min(20 if not bass else 13, int(14800/f)+1)):
        freq = f*h
        a = sin(np.pi*h*point)/h**(.96 if harp else 1.18 if bass else .84)
        a *= 1+.31*np.exp(-((freq-920)/350)**2)
        if kind=='lute' and h==1:
            a *= 1.29
        d = decay/(.8+.2*h**(1.04 if harp else 1.29))
        angle = ph*h*(1+(.000046 if harp else .000019)*h*h)
        y += a*sin(angle+rng.uniform(-.33,.33))*exp(-t/d)
        if harp and h<=4:
            y += .29*a*sin(angle*1.002-.36)*exp(-t/(d*1.21))
    if kind=='lute':
        # Sawari buzz against the neck and a sharp bachi stroke on the skin.
        y += .115*np.tanh(5*(y-.52))*exp(-t/.059)+.115*exp(-t/.059)
        y += .27*modes(t,327,.023,[1,1.49,2.17],[1,.54,.33],.09,.009)
    y += (.05 if bass else .085 if harp else .21)*band(t,1350,6500)*exp(-t/.005)
    y = np.tanh(y*1.26)
    return y*envelope(t,.0013 if bass else .00068,release)


def flute(note, dur, slide=0):
    t = axis(dur+.055)
    v = ramp((t-.066)/.23)
    flutter = sin(tau*rng.uniform(4.9,5.6)*t+.29*drift(t,5))
    f = hz(note)*(1+.008*v*flutter+.0024*drift(t,19)
                  -.014*exp(-t/.023)+slide/17.3*exp(-t/.039)-.009*ramp((t-dur)/.054))
    p = phase(f)
    pressure = (1+.05*flutter*v+.033*drift(t,23))*(.83+.17*sin(np.pi*t/t[-1]))
    air = band(t,1600,6300)
    p += .019*air
    y = sin(p)+(.28+.09*pressure)*sin(2*p+.27)+.165*sin(3*p+.8)+.059*sin(4*p)
    y *= pressure*envelope(t,min(.043,dur*.27),.069)
    y += (.049+.155*exp(-t/.027))*air*envelope(t,.007,.066)
    return y


def bow(note, dur, short=False):
    # A small section of players, each changing bow pressure and pitch.
    t = axis(dur+(.048 if short else .169))
    y = np.zeros_like(t)
    f = hz(note)
    for detune in [-.005,.001,.0054]:
        ph = phase(f*(1+detune+.003*drift(t,11)+.004*sin(tau*rng.uniform(4.6,5.9)*t)))
        ph += rng.uniform(0,tau)
        for k in range(1,min(15,int(9000/f))):
            y += sin(k*ph+.19*k)*(.76+.34*sin(1.71*k))/k**1.13
    y *= (.46+.05*drift(t,7))
    y += .038*band(t,600,4200)
    amp = (.92+.08*sin(np.pi*t/t[-1])) if short else (.59+.41*sin(np.pi*t/t[-1]))
    return amp*y*envelope(t,.021 if short else min(.15,dur*.4),.06 if short else .18)


def silk(dur, bright=1., lift=False):
    t = axis(dur)
    x = band(t,3200*bright,10200*bright)+.37*band(t,1100*bright,6500*bright)
    y = x*exp(-t*5/dur)*envelope(t,.0018,.01)
    return y[::-1] if lift else y


def write_wav(path,x):
    dither = rng.random(x.shape)-rng.random(x.shape)
    y = np.rint(32768*x+dither).astype('<i2')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','NONE'))
        w.writeframes(y.tobytes())


def loudness(x):
    cmd = [FFMPEG,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
           '-ac','2','-i','pipe:0','-af','ebur128=peak=true','-f','null','-']
    log = subprocess.run(cmd,input=x.astype('<f4').tobytes(),stderr=subprocess.PIPE,
                         check=True).stderr.decode()
    return float(re.findall(r'I:\s+([-\d.]+) LUFS',log)[-1])


def tone(x, curve, loop=False):
    n = len(x)
    size = n if loop else 1 << (2*n-1).bit_length()
    gain = db(np.interp(np.fft.rfftfreq(size,1/SR),*zip(*curve)))
    for c in (0,1):
        x[:,c] = np.fft.irfft(np.fft.rfft(x[:,c],size)*gain,size)[:n]


def glue(x, amount):
    # Linked level control using smoothed power across the loop boundary.
    e = (x*x).mean(axis=1)
    radius = frames(.052)
    q = np.cumsum(np.pad(e,(radius,radius),mode='wrap'))
    e = (q[2*radius:]-q[:-2*radius])/(2*radius)
    x *= ((e/e.mean()+.45)/1.45)[:,None]**(-amount)


def finish_score(x, path):
    tone(x,[(0,-70),(30,-12),(48,-1),(110,0),(190,-1),(360,-1.8),
            (700,-1.8),(1000,-2.5),(1400,-1.6),(2700,-1.8),(4400,.1),(8800,2),(18500,-7)],True)
    room(x,.222,1.28,True)
    glue(x,.135)
    x *= .096/rms(x)
    for _ in range(2):
        x *= db(-18-loudness(x))
        # Smooth knee leaves space for foreground transients.
        over = np.maximum(np.abs(x)-.52,0)
        x += np.sign(x)*(.24*np.tanh(over/.24)-over)
    # Place the cut near a stereo zero crossing for a cold start. Rotating
    # preserves all the pickup notes and tails, and the exact bar count.
    radius = frames(.010)
    edge = np.max(np.abs(x[-radius-1:]),axis=1)
    shift = radius-int(np.argmin(np.maximum(edge[1:],edge[:-1])))
    write_wav(path,np.roll(x,shift,axis=0))

# Score notation: sixteenth-note offset, scale tone, length in sixteenths.
# Small letters start on D4, capitals on D5. A tilde marks a bent attack.
PITCH = dict(zip('defgabchDEFGABCHi',[62,64,65,67,69,70,72,73,74,76,77,79,81,82,84,85,86]))
# Harmonic bass and open voicings for the thirteen-string koto.
CHORD = {
    'd': (38,[50,57,62,65,69,74,76]),
    'b': (34,[46,53,58,62,65,69,74]),
    'c': (36,[48,55,60,64,67,72,74]),
    'a': (33,[45,52,57,61,64,67,73]),
    'g': (31,[43,50,55,58,62,67,69]),
    'f': (41,[48,53,57,60,65,69,72]),
    's': (33,[45,52,57,62,64,69,74]),
    'm': (33,[45,52,57,60,64,67,72]),
}
# The repeated A-C-D figure is answered by the lower F-G-A.
A = ('dbcdbgsa',[
    '0a2 3c1 4D5~ 10a2 12f1 14g2',
    '0a5~ 6f2 8d4 13f1 14a2',
    '0g3 4e2 6g2 9c3~ 12a2 14g1',
    '0f3 4e1 6d6~ 14d1',
    '0a2 3c1 4D4~ 9F3 12D2 14a2',
    '0b3 4a2 6g4 12d2 14f2',
    '0e3 4g2 7a4~ 12D2 14c2',
    '0a5 6g1 8e3 12h2~ 15a1'])
A2 = ('dbcfbgsa',[
    '0a2 3c1 4D4 9a2 12F2~ 14E2',
    '0D6 7a1 8f3 12d2 14f1',
    '0g2 3a1 4c4~ 10g2 12e2 14g2',
    '0a3 4c2 6a4 11f1 12a3',
    '0D5~ 6a2 8F4 12E2 14D1',
    '0b3 3a1 4g4 10d2 12g2 14a2',
    '0e2 3g1 4a5 10D2 12E3~',
    '0E3 4D2 6h5 12a2 14c2'])
B = ('fgdmbcsa',[
    '0F7~ 8E2 10D4 14c2',
    '0D4 6b2 8g5~ 14a2',
    '0f2 3a1 4D6 11E1 12F4',
    '0E8~ 10c2 12a2 14g2',
    '0a3 4F4~ 9D3 12a3',
    '0g2 2a2 4c4 8G4~ 12F2 14E2',
    '0D5 6a2 8e2 11g1 12a4',
    '0h7~ 8e3 12a2 14c2'])
C = ('dcdgbcsa',[
    '0d2 3f1 4g2 6a3~ 12d2',
    '2e2 4g1 7c4 12g2 14e1',
    '0d2 3f1 4g2 6a3 10c2 12D3~',
    '0b2 4g4 10d2 12f2 14g2',
    '0a4~ 6d2 8f2 11a1 12D3',
    '0c2 3e1 4g2 6c3 10E2 12G3',
    '0A6~ 7E1 8D4 12a4',
    '0e2 3g1 4a2 6h4~ 12E2 14h2'])
LAST = ('dbcdgbsa',[
    '0A2 3G1 4F4 10D2 12F2 14E2',
    '0D4 6a2 8f3 12d2 14f2',
    '0g2 3a1 4c4~ 9E3 12D2 14c2',
    '0a6 8f2 11g1 12a3',
    '0b3 4a2 6g3 10D2 12b3',
    '0a2 3c1 4D6~ 11E1 12F4',
    '0E4 4D2 6a4 10g2 12e4',
    '0h5 6a2 8e2 10h2 14a1 15c1'])


class Score:
    def __init__(self, fight):
        self.fight = fight
        self.bpm = 168 if fight else 105
        self.parts = [A,A2,B,C,A,LAST] if fight else [A,B,A2]
        self.bars = len(self.parts)*8
        self.step = 15/self.bpm
        self.n = frames(self.step*16*self.bars)
        self.offset = 1.
        self.bus = np.zeros((self.n+frames(6),2))

    def play(self, pos, sound, v, p=0., loose=.003):
        at = self.offset+(self.bar*16+pos)*self.step+rng.normal(0,loose)
        add(self.bus,at,sound,v*rng.uniform(.946,1.047),p)

    def solo(self, line):
        fight, k, j, dt = self.fight, self.part, self.j, self.step
        wind = (k in (2,4,5) or (k==1 and j>=4)) if fight else (k==1 or k==2 and j<4)
        for z, item in enumerate(line.split()):
            off,key,num,b = re.fullmatch(r'(\d+)(\w)(\d+)(~?)',item).groups()
            pos, pitch, length = int(off), PITCH[key], int(num)
            dur = length*dt
            accent = (1.09 if pos%4==0 else .91)*(.78 if length==1 else 1)
            bend = -1.55 if b else 0
            if b and length>3 and (j+k)%3==0:
                self.play(pos-.51,string(pitch-2,.039,'lute'),.21,-.17)
            if wind:
                self.play(pos,flute(pitch,dur*.90,bend),.365*accent,.11)
                if (length>2 and k!=2) or (fight and k==4):
                    self.play(pos,string(pitch-12,dur*.81,'lute',bend),.32*accent,-.21)
            else:
                self.play(pos,string(pitch,dur*.93,'lute',bend),.661*accent,-.115)
                if length>=4 and (j%2 or k==0 and fight):
                    self.play(pos+.12,flute(pitch,dur*.84,bend*.5),.235,.18)
                # Split a sustained note into softer alternating pick strokes.
                if length>=4 and (j+z)%2==0:
                    for i in range(2,length):
                        self.play(pos+i,string(pitch,.75*dt),.27 if i%2 else .36,-.15)
            if j in (0,4) and pos==4 or j==7 and pos==0:
                self.play(pos+.13,string(pitch,dt*4,'zither'),.26,.43)

    def answer(self):
        # A second player replies in the gaps of the long flute phrases.
        # The final statement in the ring has bowed notes under the response.
        k,j,dt = self.part,self.j,self.step
        if self.fight and k==2 or not self.fight and k==1:
            line = [
                [(3,53),(5,57),(7,60)],[(9,55),(11,58),(13,62)],
                [(6,57),(8,53),(10,50)],[(3,57),(5,60),(7,64),(9,60)],
                [(5,58),(7,53)],[(5,55),(7,60)],[(2,57),(4,62)],[(2,57),(4,61),(6,64)]
            ][j]
            for i,(pos,n) in enumerate(line):
                self.play(pos,string(n,dt*1.8,'lute',-.65 if i==0 else 0),.289-.028*i,-.32)
        if self.fight and k==4:
            low = [(50,57),(53,50),(55,52),(50,53),(53,58),(55,50),(57,52),(52,49)]
            for i,n in enumerate(low[j]):
                self.play(i*8,bow(n,dt*6.23),.208,-.25)
        if not self.fight and j in (6,7):
            # Slow the winding key into the suspended dominant.
            for i,pos in enumerate([1,2,3,5,7,10,14]):
                self.play(pos,wood(1318 if i%2 else 988,.015,.34),.084-.006*i,.3-i*.1)

    def backing(self, chord):
        fight, k, j, dt = self.fight, self.part, self.j, self.step
        root, v = CHORD[chord]
        sparse = (k==3 and j<4) if fight else (k==0 and j<4)
        stop = j==7 and (k==2 or k==len(self.parts)-1)
        # Uneven groupings of 3+3+2 offset the straight pulse in the melody.
        patterns = [[0,3,6,10,12,14],[0,2,6,8,11,14],[0,4,6,9,12,15],[0,3,6,8,10,12,14]]
        beats = patterns[(j+2*k)%4] if fight else [[0,6,10],[0,4,9,14]][j%2]
        if sparse:
            beats = [0,6,12] if fight else [0,10]
        for idx, pos in enumerate(beats):
            if stop and pos>=9:
                break
            note = root+(12 if pos in (6,11,15) else 7 if pos in (14,10) else 0)
            dur = dt*(1.72 if fight else 3.56)
            self.play(pos,string(note,dur,'bass'),.54 if idx==0 else .411,.01)
            if fight and not sparse and pos in (0,3,8,12):
                self.play(pos,bow(root+12,dt*1.16,True),.22,-.26)
        if not sparse:
            # Sustained fifths open into fuller chords under the second strain.
            for i in ([1,2,3] if k in (1,2,5) else [1,3]):
                voice = v[i]+(12 if i==3 and j in (2,5,6) else 0)
                self.play(-.14,bow(voice,dt*(8 if stop else 15.64)),.142 if fight else .156,
                          [-.4,-.47,.37,.51][i])
        if fight:
            seq = [[2,3,4,3],[4,3,2,4],[2,3,5,4],[4,3,2,1]][j%4]
            steps = [2,5,10,14] if k!=3 else [0,3,6,12]
        else:
            seq = [[1,3,4,5,4,3,2],[0,2,4,3,5,4,3],[1,2,3,4,5,3,4]][(k+j)%3]
            steps = [0,2,5,8,10,12,14] if j%2==0 else [0,3,6,8,11,13,15]
        for i,(pos,vi) in enumerate(zip(steps,seq)):
            if stop and pos>8 or sparse and i in (1,4):
                continue
            self.play(pos,string(v[vi],dt*4.18,'zither',.63 if i==3 and j%2 else 0),
                      (.193 if fight else .238)*[1,.73,.91,.8][i%4],.36)
        if j in (0,4,6) or fight and k in (1,4):
            for pos in ([0,6,12] if fight and not sparse else [0]):
                for i in (1,2,3):
                    self.play(pos+.072*(i-1),string(v[i],1.37*dt,'lute'),.15,-.43)
        if j in (3,7):
            for i, vi in enumerate([1,2,3,4,5,6] if j==7 else [6,5,4,3]):
                self.play(13+i*.43,string(v[vi],3*dt,'zither'),.155+.018*i,.6-.13*i)

    def drums(self):
        fight,k,j = self.fight,self.part,self.j
        sparse = k==3 and j<4 if fight else k==0 and j<4
        stop = j==7 and (k==2 or k==len(self.parts)-1)
        if fight:
            deep = [[0,6,10,12],[0,3,8,14],[0,6,8,11,14],[0,3,6,12]][j%4]
            high = [[4,9,12,15],[4,7,12],[4,10,12,15],[4,8,10,12,14]][(j+k)%4]
        else:
            deep = [[0,10],[0,6,12],[0,8,14]][j%3]
            high = [4,12] if j%2==0 else [4,11,14]
        if sparse:
            deep, high = ([0,6],[8,14]) if fight else ([0] if j%2==0 else [],[12])
        for pos in deep:
            if stop and pos>=9:
                continue
            f = 76 if pos in (0,8,12) else 95
            self.play(pos,skin(f,.119 if f<90 else .088,.26),.66 if pos==0 else .47,-.06,.0013)
        for pos in high:
            if stop and pos>=9:
                continue
            level = (.415 if fight else .285)*(1 if pos%4==0 else .68)
            self.play(pos,skin(183 if pos%4==0 else 220,.064,.65,.42),level,.21)
            if pos in (4,12) and not sparse:
                self.play(pos-.1,wood(657,.021),.135,-.37)
        # Small alternating escapement ticks, with open chappa on the upbeats.
        for pos in range(0,16,2):
            if (stop and pos>=9) or (sparse and pos%4==0):
                continue
            side = .41 if pos%4 else -.34
            self.play(pos+.047,silk(.103 if pos%4 else .055,.87),.078 if pos%4 else .045,side)
            if pos%4==2 and (k+j)%2==0:
                self.play(pos,wood(1220 if pos%8==2 else 936,.012,.52),.067,side)
        if j==0 or j==4 and not sparse:
            self.play(0,bronze(586,1.05),.107,-.36)
            self.play(0,silk(.82,.75),.124,.43)
        if j in (3,7):
            if not stop:
                roll = [12,13.5,14,15,15.49] if j==7 else [13,14,15]
                for i,pos in enumerate(roll):
                    self.play(pos,skin(138+22*(i%2),.049,.51),.155+.054*i,(-1)**i*.32)
            else:
                self.play(8,wood(811,.055),.38)
            length = .58 if j==7 else .275
            self.play(16-length/self.step,silk(length,.61,True),.144,.18)

    def render(self,folder):
        name = 'battle' if self.fight else 'song'
        for self.part,(changes,lines) in enumerate(self.parts):
            assert len(changes)==len(lines)==8
            for self.j,(ch,line) in enumerate(zip(changes,lines)):
                self.bar = self.part*8+self.j
                self.solo(line)
                self.backing(ch)
                self.drums()
                self.answer()
        start = frames(self.offset)
        loop = self.bus[start:start+self.n]
        loop[-start:] += self.bus[:start]
        rest = self.bus[start+self.n:]
        loop[:len(rest)] += rest
        # Shape the dynamic arc across sections, keeping the seam at unity.
        if self.fight:
            contour = [(0,0),(7,-.4),(12,.34),(16,.63),(19,-.5),(23,.33),
                       (25,-2.2),(27,-1.9),(31,.27),(32,.84),(39,.67),(44,.38),(47,.71),(48,0)]
        else:
            contour = [(0,0),(3,-.6),(7,.75),(9,-.45),(14,0),(16,.79),(21,.52),(24,0)]
        bars, levels = zip(*contour)
        loop *= db(np.interp(np.arange(self.n)*self.bars/self.n,bars,levels))[:,None]
        finish_score(loop,folder/(name+'.wav'))
        return dict(tempo=self.bpm,beats_per_bar=4,bars=self.bars,seconds=self.n/SR)


# Foley. The times and the target loudest 100 ms (K-weighted stereo) are
# specified per gesture, independently of how long its reverberation lasts.
CUES = {
    'tap':(1,.12,-23), 'swing':(3,.18,-21.3), 'whoosh':(2,.35,-17.8),
    'light':(4,.18,-19.25), 'heavy':(3,.30,-15.25), 'big':(2,.50,-11.75),
    'guard':(3,.20,-18.4), 'jump':(2,.20,-20.1), 'land':(2,.20,-19.6),
    'dash':(1,.25,-18.2), 'grab':(1,.28,-16), 'slam':(1,.70,-12.1),
    'shot':(2,.45,-16.6), 'burst':(1,.80,-13.9), 'super':(1,1.30,-11.85),
    'gong':(1,1.80,-13.1), 'ko':(1,1.60,-10.75), 'clap':(1,.60,-16.4),
    'win':(1,2.20,-12.2), 'lose':(1,1.60,-13.2)
}


def rush(d, start, end, peak=.31, grit=.33):
    # Swept turbulent bands and a faint, unstable whistling edge.
    t = axis(d)
    u = t/d
    env = np.where(u<peak,.18+.82*ramp(u/peak),ramp((1-u)/(1-peak))**1.6)
    f = start*(end/start)**ramp(u*1.18)
    wind = np.zeros_like(t)
    for center in np.geomspace(min(start,end),max(start,end),5):
        weight = exp(-3*np.log(f/center)**2)
        wind += weight*band(t,center*.67,center*1.42,5)
    wind += grit*band(t,2450,8200)
    wind += .51*sin(phase(f*(1+.061*drift(t,72))))*(1+.22*drift(t,40))
    return .62*wind*env*envelope(t,.001,.008)


def crack(d, lo, hi, decay):
    t = axis(d)
    return band(t,lo,hi)*exp(-t/decay)*envelope(t,.00035,.009)


def thump(f,d,drive=1.):
    t = axis(d)
    y = modes(t,f,d*.24,[1,1.88,2.31,3.23,4.27],[1,.41,.34,.27,.11],2.48,.012)
    y += .37*band(t,75,480)*exp(-t/(d*.166))
    return np.tanh(y*drive)*envelope(t,.00086,.014)


def chips(put,at,d,count,vol,base=480):
    # Pins rattle in the joints, getting farther apart as the frame settles.
    for i in range(count):
        u = (i+rng.random())/count
        put(at+u**1.49*d, wood(base*rng.uniform(.72,2.42),rng.uniform(.006,.019),1.18),
            vol*(1-.64*u)*rng.uniform(.62,1.17),rng.uniform(-.64,.64))


def sparkles(put,at,d,n,vol):
    for _ in range(n):
        u = rng.random()
        t = axis(rng.uniform(.008,.058))
        f = rng.uniform(1640,6870)
        z = (.69*band(t,2600,9800)+sin(tau*f*(t-6*t*t)))*exp(-4*t/t[-1])
        put(at+u*d,z*envelope(t,.00023,.003),vol*rng.uniform(.35,1.18)*(1-.59*u),
            rng.uniform(-.8,.8))


def crowd(put, at, d, vol, cheering):
    # Vowels formed by moving harmonic stacks, diffused by many independent
    # pitch paths. A short collective intake for impacts, applause for a win.
    for _ in range(52 if cheering else 25):
        pan = rng.uniform(-.9,.9)
        length = d*rng.uniform(.39,.81)
        t = axis(length)
        u = t/length
        pitch = rng.uniform(151,381) if cheering else rng.uniform(128,251)
        arc = sin(np.pi*u**.66)
        p = phase(pitch*(1+arc*rng.uniform(.14,.74)+.029*drift(t,25)))
        v = rng.uniform(.83,1.21)
        x = np.zeros_like(t)
        for i in range(1,12):
            f = pitch*i*1.24/v
            a = .59/i+exp(-((f-690)/220)**2)+.53*exp(-((f-1150)/285)**2)
            a += .19*exp(-((f-2550)/360)**2)
            x += a*sin(p*i+rng.uniform(0,tau))
        x = x/rms(x)+band(t,470,3100)*(.52 if cheering else 1.22)
        put(at+rng.uniform(0,d-length)*.64,x*arc**1.53,vol*.118,pan)
    if cheering:
        for _ in range(int(d*80)):
            u = rng.random()
            put(at+d*u,crack(.047,710,4850,.008),vol*.63*sin(np.pi*u)**.7,rng.uniform(-1,1))


def strike(put, tier, r):
    f = [483,303,204][tier]*r
    d = [.161,.286,.468][tier]
    put(0,wood(f,.024+.008*tier,1.48),.89)
    put(.001,crack(.09,660,6850,.012+.003*tier),.62)
    put(.002,thump([159,103,70][tier]*r,d,1.47),[.81,1.19,1.55][tier])
    put(.006,wood(f*.61,.025+.015*tier,.51),.55,-.17)
    chips(put,.009,d*.56,[4,8,13][tier],.365+.08*tier)
    if not tier:
        # A tiny fibre tear above the pitched frame and the flute register.
        put(.002,crack(.055,2050,5550,.009),.68,-.08)
        put(.004,wood(1077*r,.012,.84),.39,.17)
    if tier:
        put(.016,skin(137*r,.082,.4,1.28),.58,.2)
        # A splitting cross-grain crack that survives a small loudspeaker.
        put(.004,wood(794*r,.021,1.37),.68,-.22)
        put(.012,crack(.12,810,4150,.028),.43,.18)
        put(.025,crack(.18,130,1670,.048),.51)
        put(.043,wood(f*1.59,.034),.48,.34)
    if tier==2:
        put(.051,thump(88,.374),.72)
        put(.069,wood(523*r,.051,1.4),.89,.19)
        put(.047,crack(.14,490,1960,.042),.67,-.24)
        put(.034,bronze(366*r,.39),.47,-.32)
        crowd(put,.076,.407,.625,False)


def results(put,won):
    if won:
        crowd(put,.077,2.08,.223,True)
        tune = [(0,69,.13),(.188,72,.09),(.284,74,.29),(.657,77,.16),
                (.83,79,.12),(.962,81,.71)]
        for at in [0,.28,.66,.96]:
            put(at,skin(93,.136),.64)
        put(.966,bronze(294,1.19),.24,-.32)
        for n in [50,57,62,65,69,74]:
            put(.97+.006*(n-50),string(n,.97,'zither'),.25,(n-62)/27)
    else:
        tune = [(0,69,.22),(.238,65,.215),(.486,64,.274),(.82,61,.48)]
        # Fold the curtain with a pulley squeak and a low descending answer.
        put(0,wood(465,.051,.57),.54)
        put(.042,wood(337,.051,.47),.33,-.24)
        put(.19,bow(50,.52),.26,.24)
        put(.825,bow(45,.545),.34,-.21)
        put(.08,rush(1.38,1650,137,.44,.23),.216,-.17)
        put(.823,skin(91,.162,.17),.48)
        put(1.266,wood(431,.06),.32,.26)
        put(1.334,wood(306,.047),.29,-.14)
    for at,n,d in tune:
        put(at,string(n,d,'lute',-1),.62,-.16)
        put(at+.009,flute(n,d,-.76),.34,.24)
        put(at,string(n-12,d+.25,'zither'),.53,.11)


def gesture(name, variant, length):
    buf = np.zeros((frames(length),2))
    r = [1.,.917,1.086,.965][variant]
    def put(at, sound, amp=1, pan=0):
        add(buf,at,sound,amp,pan)

    if name=='tap':
        put(0,wood(654,.012,.37),.59)
        put(.016,wood(980,.012,.23),.31,.18)
    elif name in ('light','heavy','big'):
        strike(put,['light','heavy','big'].index(name),r)
    elif name in ('swing','whoosh'):
        small = name=='swing'
        side = .29 if variant%2 else -.29
        peak = [.243,.316,.191][variant]
        put(0,rush(length,(1730 if small else 845)*r,(425 if small else 143)*r,peak),.86,side)
        put(.009,rush(length*.83,3140*r,806*r,peak+.11,.53),.27,-side)
        put(.001,crack(.07,1620,5900,.017),.15)
        if not small:
            put(.043,rush(.279,426,88,.29,.02),.86,-side)
            put(.009,wood(338*r,.028),.23,side)
    elif name=='guard':
        # A locked stop: two bright metal edges with a shared, stable pitch.
        put(0,wood(707*r,.017,.62),.49)
        put(0,bronze(1125*r,.193),.73)
        put(.012,bronze(1688*r,.121),.48,.25)
        put(.024,wood(1460*r,.009),.43,-.19)
        put(.001,crack(.069,2700,8750,.012),.5)
    elif name=='jump':
        put(0,wood(343*r,.017),.61)
        put(.009,rush(.188,320*r,1830*r,.37,.27),.54)
        for i in range(4):
            put(.014+i*.017,wood((520+238*i)*r,.009),.39-.054*i,.17)
    elif name=='land':
        for i,off in enumerate([0,.074*r]):
            put(off,wood((352-i*86)*r,.018,.31),.56+.27*i,i*.53-.27)
            put(off+.002,wood((701-i*122)*r,.014,.27),.31,i*.4-.2)
            put(off,thump(115*r,.111,.61),.32)
        put(.02,crack(.15,510,1740,.036),.115)
    elif name=='dash':
        put(0,crack(.119,940,6800,.036),.36,-.31)
        put(.006,rush(.161,450,3500,.28),.45,-.42)
        put(.063,rush(.183,2090,238,.22),.72,.41)
        chips(put,.002,.073,6,.3,820)
    elif name=='grab':
        put(0,wood(290,.034),.83)
        put(.005,rush(.125,610,1630,.33),.352)
        for i,dt in enumerate([.029,.05,.067,.081,.093]):
            put(dt,wood(648+87*i,.012,.54),.56,.17)
        put(.102,wood(393,.041,1.33),1.08)
        put(.103,thump(133,.16),.89)
        put(.114,bronze(694,.158),.31,-.25)
    elif name=='slam':
        put(0,rush(.158,708,121,.19),.64)
        put(.048,thump(61,.596,1.71),1.24)
        put(.047,wood(193,.077,1.32),1.05)
        put(.049,crack(.18,375,3160,.047),.82)
        put(.055,wood(637,.044,.68),.647,-.12)
        put(.054,skin(104,.151,.21),.73)
        for dt,f in [(.165,238),(.291,296),(.37,317)]:
            put(dt,wood(f,.042),.72-dt,.34)
        chips(put,.066,.477,21,.49)
    elif name=='shot':
        put(0,wood(522*r,.022),.61)
        put(0,thump(154*r,.132),.69)
        put(.012,rush(.41,520*r,2810*r,.284,.41),.48)
        t = axis(.42)
        p = phase((443+1452*ramp(t/.21)-780*ramp((t-.21)/.21))*r*(1+.021*drift(t,100)))
        put(.009,(sin(p)+.5*sin(p*1.51))*envelope(t,.018,.26)*(.82+.18*sin(285*t)),.29)
        sparkles(put,0,.422,62,.39)
    elif name=='burst':
        put(0,crack(.31,520,6980,.041),.68)
        put(0,thump(94,.47,1.53),1.03)
        put(.023,crack(.68,139,1550,.139),.54)
        put(.012,rush(.575,2200,127,.21,.093),.39)
        sparkles(put,.023,.727,151,.72)
        for i,f in enumerate([1175,1760,2349,3520]):
            put(.027*i,bronze(f,.437),.193,(-1)**i*.44)
    elif name=='super':
        # The theatre darkens. A tightening winding key snaps into a vacuum.
        put(0,wood(793,.056),.84)
        put(0,thump(73,.53,1.44),1.)
        put(.015,bronze(220,.645,True),.43)
        put(.019,bronze(659,.58),.361,-.21)
        put(.18,rush(.687,167,1807,.82,.19),.54)
        for i in range(13):
            u = i/13
            put(.19+.62*(1-(1-u)**1.66),wood(496+784*u,.014),.34-.14*u,.47-u*.93)
        put(.363,bronze(587,.46)[::-1],.39,-.2)
        put(.917,wood(1187,.035),.84)
        put(.921,thump(77,.357),.91)
        put(.922,wood(586,.049),.73,-.13)
    elif name=='gong':
        put(0,wood(372,.038),.56)
        put(0,bronze(146.83,1.799,True),1)
        put(.014,bronze(295.2,1.56,True),.42,.22)
        put(.028,bronze(543.4,1.35,True),.44,-.15)
        put(.004,skin(82,.106,.28),.57)
    elif name=='ko':
        strike(put,2,1.04)
        put(.019,bronze(147,1.38,True),.41)
        t = axis(1.27)
        p = phase(73+375*exp(-t/.212))
        put(.009,(sin(p)+.47*sin(p*1.502)+.23*sin(p*2.35))*envelope(t,.035,.76),.53)
        for i,dt in enumerate([.09,.162,.278,.481,.819]):
            put(dt,wood(871-156*i,.033+.019*i),.38,i*.16-.32)
        put(1.035,thump(77,.455),.868)
        put(1.034,wood(189,.061),.794)
        chips(put,1.064,.389,14,.51)
    elif name=='clap':
        for dt,f in [(0,889),(.226,807)]:
            put(dt,wood(f,.056,1.72),.9)
            put(dt+.002,wood(f*.61,.046),.53,-.16)
            put(dt+.008,crack(.09,810,4340,.015),.21,.24)
    elif name in ('win','lose'):
        results(put,name=='win')
    else:
        raise ValueError(name)
    return buf


def impact_level(x):
    # K weighting via the magnitude response of the BS.1770 shelf and RLB.
    w = np.exp(-2j*np.pi*np.fft.rfftfreq(len(x)))
    shelf = (1.53084123-2.65097999*w+1.16907908*w*w)/(1-1.66365511*w+.71259543*w*w)
    rlb = (1-w)**2/(1-1.98916967*w+.98919904*w*w)
    y = np.fft.irfft(np.fft.rfft(x,axis=0)*np.abs(rlb*shelf)[:,None],len(x),axis=0)
    e = np.cumsum((y*y).sum(axis=1))
    m = frames(.1)
    return -.691+10*np.log10(np.max(e[m:]-e[:-m])/m)


def finish_effect(x,target,name):
    d = len(x)/SR
    wet = .127 if d<.4 else .219 if name!='clap' else .35
    room(x,wet,min(d,.73))
    tone(x,[(0,-60),(30,-14),(65,0),(130,0),(276,1.3),(900,0),(2600,-1.9),
            (4800,-2.7),(9900,-3.3),(16800,-12),(22050,-36)])
    if name in ('big','heavy','slam','ko','super','gong'):
        tone(x,[(0,-1.4),(240,-1.2),(530,1.3),(1080,1.8),(3000,.6),(6000,0)])
    x *= envelope(axis(d),.00029,min(.077,d*.184))[:,None]
    if name=='super':
        u = axis(d)
        x *= (1-.96*ramp((u-.813)/.041)*ramp((.916-u)/.015))[:,None]
    # Gentle linked saturation of short, frequently repeated transients.
    ceiling = .353 if target<-18 else .73
    knee = ceiling*.68
    span = ceiling-knee
    for _ in range(3):
        x *= db(target-impact_level(x))
        peaks = np.maximum(np.abs(x).max(axis=1),1e-9)
        over = np.maximum(peaks-knee,0)
        x *= (1+(span*np.tanh(over/span)-over)/peaks)[:,None]
    return x


def main():
    global rng
    start = time.monotonic()
    folder = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    info = {}
    for i,name in enumerate(['song','battle']):
        rng = np.random.default_rng(SEED+i)
        info[name] = Score(bool(i)).render(folder)
        print(name,info[name],flush=True)
    (folder/'music.json').write_text(json.dumps(info,indent=2)+'\n')
    total = 0
    for i,(name,(count,d,target)) in enumerate(CUES.items()):
        for v in range(count):
            rng = np.random.default_rng(SEED+100+i*10+v)
            x = finish_effect(gesture(name,v,d),target,name)
            stem = name+str(v+1) if count>1 else name
            write_wav(folder/(stem+'.wav'),x)
            total += 1
    print(f'{total} effects and two scores rendered in {time.monotonic()-start:.2f} s')


if __name__=='__main__':
    main()
