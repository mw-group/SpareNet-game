#!/opt/homebrew/bin/python3
"""The Lost-Property Tower. Render with python3 make.py [folder]."""
import json
import math
import sys
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2 * math.pi
rng = np.random.default_rng(527190)
rand = rng.uniform
sine = np.sin
exp = np.exp
frames = lambda d: round(d * SR)
metadata = {}


def clock(d):
    return np.arange(frames(d)) / SR


def pitch(p):
    if isinstance(p, str):
        p = (12 * (int(p[-1]) + 1) + 'C D EF G A B'.index(p[0])
             + p.count('#') - p.count('b'))
    return 440 * 2 ** ((p - 69) / 12)


def unit(x):
    return x / (np.sqrt(np.mean(x*x)) + 1e-15)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def drift(t, rate):
    return np.interp(t*rate, np.arange(int(t[-1]*rate)+2),
                     rng.normal(size=int(t[-1]*rate)+2))


def band(t, lo, hi, order=2):
    # Broadband surface excitation with smooth skirts.
    n = 1 << (len(t)-1).bit_length()
    f = np.fft.rfftfreq(n, 1/SR)
    h = 1 / np.sqrt((1+(lo/(f+.1))**(2*order))*(1+(f/hi)**(2*order)))
    return unit(np.fft.irfft(np.fft.rfft(rng.normal(size=len(t)),n)*h,n)[:len(t)])


def ir(seconds, side):
    t = clock(seconds)
    h = np.zeros_like(t)
    for ms, a in zip([11, 17, 24, 33, 41, 56, 67], [.43,-.31,.36,.27,-.22,.19,.17]):
        h[frames(.001*(ms+rand(-2,2)+side))] = a
    tail = smooth((t-.02)/.038)
    for lo, hi, decay, amp in [(140,1100,6,1),(900,3300,8,.72),(2800,6600,13,.37)]:
        h += unit(tail*band(t,lo,hi)*exp(-decay*t/seconds))*amp/np.sqrt(len(t))
    return unit(h)/math.sqrt(len(t))


class Scene:
    def __init__(self, seconds, room=.49, wet=.115, loop=False):
        self.d = seconds
        self.x = np.zeros((frames(seconds), 2))
        self.loop, self.room, self.wet = loop, room, wet

    def add(self, at, mono, gain=1, pan=0):
        n = len(self.x)
        start = frames(at)
        if self.loop:
            start %= n
        a = gain*np.sqrt([1-pan, 1+pan])
        while len(mono) and start < n:
            take = min(n-start, len(mono))
            for c in range(2):
                self.x[start:start+take,c] += a[c]*mono[:take]
            if not self.loop:
                break
            start, mono = 0, mono[take:]

    def render(self):
        # Circular convolution on integer-bar scores includes the previous lap.
        n = len(self.x)
        m = n if self.loop else 1 << (n+frames(self.room)).bit_length()
        send = np.fft.rfft(self.x.mean(axis=1),m)
        for i in range(2):
            h = np.fft.rfft(ir(self.room, i),m)
            self.x[:,i] += self.wet*np.fft.irfft(h*send,m)[:n]
        if not self.loop:
            t = clock(self.d)
            self.x *= (smooth(t/.00075)*smooth((self.d-t)/min(.176,self.d*.30)))[:,None]
        return self.x


# Each wind stop has a bore spectrum, onset, release, air, vibrato depth,
# then fixed resonances. Overblowing introduces more upper partials.
winds = {
 'reed': ([1,.16,.52,.095,.25,.055,.096,.048,.07,.016,.04], .038,.083,.028,.0021, (1280,2550)),
 'flute': ([1,.34,.097,.058,.025,.02], .047,.103,.064,.0031,(1050,2350)),
 'horn': ([.72,1,.65,.38,.23,.16,.08,.06,.025,.019,.012], .067,.136,.017,.0019,(560,1220)),
 'bassoon': ([.64,.78,1,.52,.31,.23,.16,.09,.063,.04,.05,.03], .029,.071,.031,.002,(510,1420)),
 'bow': ([1,.76,.52,.39,.29,.27,.19,.145,.16,.12,.114,.08,.09,.08,.053,.066,.05,.045,.037,.04,.032,.028], .158,.216,.05,.0037,(510,2470)),
}


def wind(kind, f, d, forte):
    harm, attack, rel, air, depth, peaks = winds[kind]
    attack = min(attack*rand(.84,1.13), d*.4)
    t = clock(d+rel)
    arch = smooth(t/attack)*smooth((d+rel-t)/(rel*1.23))
    slow = smooth(t/.34)
    vib = sine(TAU*rand(4.62,5.58)*t + rand(0,6) + .28*drift(t,4))
    delta = (.0009*drift(t,11)+.00048*drift(t,68)+depth*(.25+.75*slow)*vib
             - rand(.002,.016)*exp(-t/.029) - .003*smooth((t-d)/rel))
    if kind == 'bow':
        delta += .0014*drift(t,5)+.001*drift(t,97)
    phase = (TAU*f/SR)*np.cumsum(1+delta)
    low = np.zeros_like(t)
    top = np.zeros_like(t)
    for k,a in enumerate(harm,1):
        hz = f*k
        if hz > 11900:
            break
        body = 1 + sum(.84*math.exp(-((hz-r)/(.34*r))**2) for r in peaks)
        amp = a*body*rand(.88,1.12)/(1+(hz/4350)**2)
        z = low if k <= (1 if kind in ('flute','reed') else 2) else top
        z += amp*sine(k*phase+rand(0,TAU))
    breath = band(t, max(330,.85*f), 3900)
    colour = (.42+.58*forte)*(.77+.23*smooth(t/(attack*1.9))+.08*drift(t,6))
    tone = unit(low+colour*top)
    tone += air*breath*(1+.36*sine(phase)+2.6*exp(-t/(attack*.7)))
    env = (1+.042*drift(t,8)+.038*vib)*arch
    if kind == 'bow':
        env *= .61+.39*smooth(t/(.72*d))
    else:
        env *= 1-.15*(t/d)+.11*sine(math.pi*t/d)
    return env*tone


# Decay constants are amplitude time constants. Iron, wood, glass and
# strings have different mode spacing, damping and contact transients.
struck = {
 'felt': ([1,2.002,3.007,4.018,5.039,6.065,7.12,8.17], [1,.56,.19,.087,.12,.05,.035,.02], .57,.005, .23,1450),
 'harp': ([1,2.001,3.002,4.005,5.012,6.021,7.033,8.06,9.08,10.11], [1,.51,.14,.25,.145,.085,.093,.037,.062,.03], .43,.003,.17,3100),
 'pizz': ([1,2.002,3.006,4.014,5.028,6.043,7.071,8.09], [.95,.82,.43,.27,.31,.12,.095,.06], .151,.004,.34,1450),
 'wood': ([1,3.99,7.32,10.14], [1,.22,.088,.048], .171,.0025,.43,2300),
 'star': ([1,2.017,3.962,5.48,7.64], [1,.13,.24,.094,.045], .69,.003,.115,4900),
 'bell': ([1,1.501,2.01,2.98,4.1,5.43,6.83], [1,.27,.42,.15,.17,.053,.025], .49,.002,.135,5100)
}


def pluck(kind, f, d, forte):
    ratios, amps, decay, att, hit, cutoff = struck[kind]
    decay *= rand(.92,1.07)*(330/f)**.23
    t = clock(min(d+.1, 6.6*decay))
    y = np.zeros_like(t)
    bend = (.022 if kind=='pizz' else .003)*.027*(1-exp(-t/.027))
    for i,(ratio, a) in enumerate(zip(ratios, amps)):
        hz = f*ratio
        if hz > 13900:
            break
        a *= rand(.89,1.11)*(.59+.41*forte if i else 1)/(1+(hz/6200)**2)
        angle = rand(0,TAU)
        base = sine(TAU*hz*(t+bend)+angle)
        if kind in ('felt','star','harp') and i < 2:
            # The two courses start together at the hammer and then drift.
            base = .78*base+.22*sine(TAU*((hz+rand(.47,1.52))*t+hz*bend)+angle)
        tau = decay/(1+.38*i)
        y += a*base*exp(-t/tau)
    y += hit*band(t,260,cutoff)*exp(-t/.016)
    return 1.35*y*smooth(t/att)*smooth((t[-1]-t)/min(.095,len(t)/SR*.4))


seat = dict(felt=-.14,harp=.31,pizz=-.12,wood=-.36,star=.29,bell=0,
            reed=-.09,flute=.19,horn=-.13,bassoon=.16,bow=0)


def note(s, at, kind, p, length, gain, pan=None, force=.86):
    pan = seat[kind] if pan is None else pan
    f = pitch(p)*2**(rand(-2.6,2.6)/1200)
    if kind=='bow':
        for i in (-1,0,1):
            x = wind(kind,f*(1+i*rand(.002,.005)),length,force)
            s.add(at+rand(0,.018),x,gain*.56,pan+.31*i)
    else:
        x = (wind if kind in winds else pluck)(kind,f,length,force)
        s.add(at,x,gain,pan+rand(-.035,.035))


class Score(Scene):
    def __init__(self, name, bpm, beats, bars, room, wet):
        self.bar, self.beat = beats, 60/bpm
        seconds = round(bars*beats*self.beat, 8)
        metadata[name] = dict(bpm=bpm,beats_per_bar=beats,bars=bars,seconds=seconds)
        super().__init__(seconds,room,wet,True)

    def time(self, b, q):
        # A little lift on the offbeat of the cellar walk.
        swing = .034*(1-math.cos(TAU*q)) if self.bar==4 else 0
        return ((b-1)*self.bar+q+swing)*self.beat

    def put(self,b,q,k,p,d,a,pan=None):
        at = self.time(b,q)
        length = self.time(b,q+d)-at
        note(self,at+rand(-.009,.009),k,p,length,a*rand(.94,1.06),pan,.61+.35*min(a,.99))

    def line(self,b,k,a,lyrics,q=0):
        # Numbers after a slash count sixteenths, dots shorten, ! accents.
        for word in lyrics.split():
            p,_,u = word.partition('/')
            d = int(u or '1')*.25
            if p != '_':
                g = a*(1.09 if q%self.bar==0 else 1)*(.89 if d<.49 else 1)
                g *= 1.17 if '!' in p else 1
                self.put(b,q,k,p.strip('!.'),d*(.48 if '.' in p else .985),g)
            q += d
        return q

    def strings(self,b,notes,a,beats=None,delay=0):
        for i,p in enumerate(notes.split()):
            self.put(b,delay,'bow',p,beats or self.bar,a,[-.13,.23,-.32,.3][i])


def title():
    s = Score('title',86.4,3,24,1.93,.235)
    # One lit window. A pick-up over the turn of the loop.
    chords = [
        'G2 D3 B3 D4 A4', 'F#2 D3 A3 D4 F#4', 'E2 B2 G3 B3 E4', 'D2 A2 F#3 B3 D4',
        'C3 G3 B3 D4 E4', 'B2 G3 B3 D4 G4', 'A2 E3 G3 C4 E4', 'D2 A2 C4 E4 F#4',
        'Eb2 Bb2 G3 Bb3 D4','F2 C3 A3 C4 D4','G2 D3 G3 B3 D4','F2 D3 G3 B3 D4',
        'C3 G3 A3 C4 E4','B2 E3 G#3 B3 D4','A2 E3 A3 C4 E4','D2 A2 G3 C4 F#4',
        'G2 D3 G3 B3 D4','F#2 D3 A3 D4 F#4','E2 B2 G3 B3 E4','D2 B2 G#3 B3 E4',
        'C3 A3 C4 E4 G4','Eb2 C3 G3 C4 Eb4','G2 D3 A3 B3 D4','D2 A2 G3 A3 D4']
    # These two answers share the same first breath. The second lifts away.
    a = ['G4/3 B4 A4/2 D5/6','B4/5 A4 G4/2 F#4/2 D4/2',
         'E4/3 G4 F#4/2 B4/4 A4/2','F#4/6 _/2 D4/2 F#4/2',
         'G4/3 B4 A4/2 E5/4 D5/2','B4/6 G4/4 E4/2',
         'C5/3 B4 A4/3 G4 E4/2 G4/2','F#4/6 _/6']
    bridge = ['G4/6 Bb4/3 A4 G4/2','A4/3 C5 D5/4 C5/2 A4/2',
              'B4/7 A4 G4/2 A4/2','B4/3 C5 D5/4 _/2 G4/2',
              'E5/6 D5/3 C5 B4/2','D5/4 B4/3 A4 G#4/2 B4/2',
              'C5/3 E5 A5/4 G5/2 E5/2','D5/5 C5 A4/2 _/2 D4/2']
    coda = [a[0],'B4/4 A4/3 G4 A4/2 D5/2','E5/6 B4/3 C5 D5/2',
            'B4/6 G#4/2 E4/2 B4/2','C5/3 E5 D5/2 G5/4 E5/2',
            'Eb5/5 D5 C5/4 G4/2','B4/6 A4/2 G4/4','_/10 D4/2']
    for b,row in enumerate(a+bridge+coda,1):
        lead = 'reed' if b<=8 or b in (15,16,22,23,24) else 'horn' if b<=12 else 'flute'
        vol = [.74,.71,.72,.62,.79,.72,.72,.68,.64,.71,.75,.76,.84,.77,.92,.83,
               .93,.87,.95,.84,.88,.65,.62,.57][b-1]
        assert s.line(b,lead,vol,row)==3
        p = chords[b-1].split()
        energy = [.78,.74,.75,.68,.84,.77,.81,.7,.74,.83,.84,.9,.95,.9,1,1.1,1.09,1,1.05,.91,.89,.68,.58,.48][b-1]
        s.put(b,0,'felt',p[0],2.9,.62*energy,-.06)
        if 3<=b<=22:
            s.strings(b,p[0],.285*energy)
        pattern = ('012-32','01324-','01234-','0-231-')[(b-1)%4]
        if b in (9,10,11,12,22,23,24):
            pattern = '0-2-3-' if b!=24 else '01-2--'
        if 13<=b<=21:
            pattern = '012343' if b%2 else '013243'
        for j,i in enumerate(pattern):
            if i not in '-0':
                s.put(b,.5*j,'harp',p[int(i)],2.08,.35*energy*(1 if j%2==0 else .81))
        if b in (1,3,5,7,11,13,15,17,19,21,23):
            s.put(b,0,'harp',p[1],2.4,.39*energy)
        if 5<=b<=22 and b!=8:
            s.strings(b,' '.join(p[1:4]),energy*(.194 if 13<=b<=21 else .131))
        if 13<=b<=21:
            s.put(b,0,'pizz',p[0],.69,.52)
            s.put(b,1.5,'pizz',p[1],.56,.34)
    # Little glints of metal and a second melody below the flight.
    for b,row in [(1,'G5/3 B5 A5/2 D6/6'),(4,'_/4 D5/2 F#5/2 A5/4'),
                  (8,'_/4 A5/2 G5/3 F#5 D5/2'),(17,'G5/3 B5 A5/2 D6/6'),
                  (21,'C6/6 G6/6'),(23,'_/3 D5 G5/2 B5/2 A5/4'),(24,'D6/10')]:
        s.line(b,'star',.26 if b!=24 else .29,row)
    s.line(5,'bassoon',.27,'E3/8 G3/4 D3/6 B2/4 D3/2 E3/6 C4/4 B3/2 A3/8')
    s.line(9,'felt',.46,'_/4 G4/3 Bb4 A4/2 D5/6 C5/4 A4/4 B4/4 G4/8 _/4 D4/2 G4/2 B4/4')
    s.line(13,'horn',.47,'G3/4 A3/4 C4/4 B3/6 E4/6 A3/6 C4/2 E4/4 F#4/8 A3/4')
    s.line(17,'horn',.55,'B3/6 D4/6 A3/7 B3 D4/4 G4/6 F#4/2 E4/4 D4/6 B3/4 E4/2 A3/6 C4/6 C4/6 G3/4')
    s.line(22,'felt',.33,'_/4 G4/2 C5/2 Eb5/4 D5/8 B4/4 A4/6')
    s.strings(24,'D3 A3',.14,2.92)
    s.put(24,1.44,'harp','A4',1.32,.29)
    return s


def thud(s,at,f,a,pan=0):
    t = clock(.19)
    y = sine(TAU*f*(t+.005*(1-exp(-t/.012))))
    y += .54*sine(TAU*f*1.71*t)+.48*band(t,300,1300)*exp(-t/.017)
    s.add(at,a*y*smooth(t/.0025)*exp(-t/.039)*smooth((.19-t)/.03),1,pan)


def drip(s,at,f,a,pan):
    # A trapped air bubble under a drop, then the pipe's hollow response.
    t = clock(.27)
    y = sine(TAU*f*(1.36*t+.011*exp(-t/.028)))
    y += .23*band(t,830,4600)*exp(-t/.009)
    s.add(at,smooth(t/.002)*y*exp(-t/.032)*smooth((.27-t)/.03),a,pan)
    s.add(at+.014,smooth(t/.006)*sine(TAU*.502*f*t)*exp(-t/.075)*smooth((.27-t)/.05),.45*a,-pan*.4)


def cellar():
    s = Score('cellar',100,4,40,1.41,.179)
    # Bass, alternate bass, and three close voices for each coat hook.
    changes = {
      'e':'E2 B2 G3 B3 F#4', 'a':'A2 E3 A3 C4 F#4', 'b':'B2 F#3 A3 D#4 F#4',
      'g':'G2 D3 G3 B3 E4', 'd':'D2 A2 F#3 C4 E4', 'c':'C3 G2 G3 B3 E4',
      'f':'F#2 C3 A3 C4 E4', 'h':'B2 D3 F#3 A3 D4','m':'A2 E3 G3 C4 E4',
      'u':'G2 E3 G3 B3 D4','j':'C#3 A2 G3 A3 E4', 'k':'B2 F#3 G3 B3 E4',
      'l':'C3 G2 A3 C4 Eb4','s':'B2 F#3 A3 C4 E4', 't':'F#2 D3 A3 D4 F#4',
      'r':'G#2 E3 G#3 B3 D4','p':'A2 E3 G3 C#4 E4'}
    chart = ('e e a b  e a d g c f b e  e a d g c j s b  '
             'g t u r m u l d  e c f b  e a d g c a b e').split()
    # Silence in the tune is written into the score. Bass and brush keep time.
    for b,ch in enumerate(chart,1):
        p=changes[ch].split()
        quiet = b in (4,12,20,28,29,30,31,32,40)
        middle = 21<=b<=28
        level = .77 if quiet else .91 if middle else 1
        s.put(b,0,'pizz',p[0],.86,.92*level)
        if b not in (4,20,28,32):
            s.put(b,2 if b%4!=3 else 2.5,'pizz',p[1],.6,.71*level)
        if b in (2,6,10,14,18,24,34,38):
            s.put(b,3.5,'pizz',p[0],.31,.39)
        # Different pairs answer the bass, sometimes anticipating beat four.
        rhythm = [(1,2,3),(3,3,4)]
        if b%4==2:
            rhythm=[(.75,3,4),(2,2,3),(3.5,3,4)]
        if quiet:
            rhythm=[(1,2,4)]
        for q,i,j in rhythm:
            for n in (i,j):
                k='felt' if middle or quiet else 'pizz'
                s.put(b,q,k,p[n],.82 if k=='felt' else .39,level*(.236 if n==j else .301),.32)
        if not quiet:
            thud(s,s.time(b,0),rand(95,108),.25*level)
            if b%2:
                thud(s,s.time(b,2),119,.15,-.23)
            for q in ([1,2.5,3] if b%4==3 else [1,3]):
                t=clock(.118)
                brush=band(t,1400,4800)*smooth(t/.009)*exp(-t/.023)*smooth((.118-t)/.028)
                s.add(s.time(b,q)+rand(0,.009),brush,rand(.051,.073),-.28)
        if middle or 33<=b<=38 or b in (11,18,19):
            s.strings(b,' '.join([p[2],p[3]]),.137 if middle else .089,3.8)
        if b in (1,3,7,9,13,15,17,25,29,31,35,37):
            s.put(b,0,'felt',p[0],2,.43)
        if b in (21,22,23,24,25,26,27,28):
            s.put(b,0,'bow',p[0],3.76,.179)
            for q,n in [(.5,1),(1.5,3),(2,4),(2.5,3),(3.5,2)]:
                s.put(b,q,'harp',p[n],1.1,.205)
    for b,q,f in [(1,1.5,720),(1,3,498),(3,2,856),(4,1.5,604),(8,3,729),
                  (12,1,970),(12,1.63,651),(16,2.5,507),(19,3,624),(20,1.5,778),
                  (28,3,596),(29,1.5,732),(30,.5,491),(30,3,655),(32,2,602),(36,3,726),(40,2.5,488)]:
        drip(s,s.time(b,q),f,.155,rand(-.65,.65))
    # Stops and starts in the low woodwinds. Motif falls on the heel this time.
    def phrase(first,k,a,rows):
        for i,row in enumerate(rows):
            assert s.line(first+i,k,a,row)==4, (first+i,row)
    s.line(1,'wood',.44,'_/6 B3./2 E4/3 G4 F#4./2 _/2')
    s.line(2,'bassoon',.49,'_/8 B2./2 E3/3 G3 F#3./2')
    s.line(3,'wood',.42,'A3/3 C4 E4./2 _/4 C4/2 B3/2 A3/2')
    s.line(4,'reed',.47,'_/12 F#4./2 D4/2')
    theme = [
      'G4/3 B4 A4./2 _/2 D5/4 B4./2 G4./2',
      'E4/5 F#4 G4./2 _/4 E4./2 C4/2',
      'F#4/3 A4 G4./2 E4/4 _/2 D4./2 F#4/2',
      'B4/6 G4./2 _/8',
      '_/2 E4./2 G4/3 B4 A4/4 G4/2 E4/2',
      'C4/5 D4 E4./2 _/4 C4/2 A3/2',
      'B3/3 D#4 F#4./2 A4/3 G4 F#4/2 D#4/4',
      'E4/7 _/9']
    phrase(5,'reed',.57,theme)
    for b,row in [(6,'_/8 C3./2 E3./2 A3/4'),(8,'_/8 D3/3 G3 B3./2 A3./2'),
                  (10,'_/8 A3./2 C4./2 _/4'),(12,'_/8 B2/3 E3 G3./2 D3/2')]:
        s.line(b,'bassoon',.423,row)
    phrase(13,'bassoon',.58,[
        'G3/3 B3 A3./2 _/2 D4/4 B3./2 G3./2',
        'E3/5 F#3 G3./2 _/8','_/2 D3 F#3 A3/4 C4/3 B3 A3/2 F#3/2',
        'G3/6 _/4 D3./2 G3./2 B3./2','E4/5 D4 B3./2 G3/4 _/4',
        'A3/3 C#4 B3/2 E4/4 C#4./2 A3/4','C4/5 B3 A3/4 F#3/2 E3/4','D#3/6 _/10'])
    for b,row in [(14,'_/8 A4/3 C5 B4./2 A4./2'),(16,'_/4 G4/2 B4/2 D5/4'),
                  (17,'_/8 E5/5 D5 B4/2'),(19,'_/8 A4/4 C5/4'),(20,'B4/4 _/6 F#4./2 A4/2 D4/2')]:
        s.line(b,'wood',.39,row)
    phrase(21,'flute',.49,[
        'G4/3 B4 A4/2 D5/6 _/2 G4/2','F#4/6 A4/2 D5/4 C5/2 A4/2',
        'B4/7 A4 G4/4 _/4','_/2 E4/2 G#4/3 B4 D5/4 B4/4',
        'C5/6 E5/3 D5 C5/2 B4/2 A4/2','B4/8 G4/4 _/4',
        'A4/3 C5 Bb4/2 G4/6 Eb4/4','F#4/6 _/10'])
    s.line(23,'reed',.321,'_/8 E4/3 G4 F#4/2 B4/4 G#4/4 E4/4')
    s.line(26,'reed',.34,'_/6 D4/2 E4/6 B3/2 C4/6 Eb4/4 D4/2 C4/4 A3/6')
    for b,row in [(29,'_/2 B3./2 E4/3 G4 F#4./2 _/2 B4./2 G4./2'),
                  (30,'E4/6 _/4 C4/2 G4./2 E4./2'),(31,'C4/3 E4 A4/4 _/2 F#4/2 E4/4'),
                  (32,'D#4/4 _/12')]:
        s.line(b,'wood',.54,row)
    s.line(32,'bassoon',.45,'_/10 B2./2 F#3./2 D3/2')
    phrase(33,'reed',.55,theme[:3]+[
        'B4/4 D5/3 B4 G4/4 _/4',
        'E5/6 D5/3 C5 B4/2 G4/4','A4/3 C5 B4/2 A4/4 _/2 E4/2 C4/2',
        'D#4/3 F#4 E4./2 B3/4 D#4/2 F#4/4','E4/6 _/10'])
    s.line(34,'bassoon',.34,'_/8 A3/3 C4 B3./2 A3./2 F#3/4 _/4')
    s.line(36,'bassoon',.38,'_/8 D3./2 G3/3 B3 A3/2 G3/4 E3/4')
    s.line(38,'wood',.366,'_/8 C4/3 E4 F#4/2 A4/2 B4/4 A4/4 F#4/6 D#4/2 E4/6')
    # Long, quiet pipe tones behind the holes in the walking rhythm.
    for b in (1,2,3,4,12,20,28,29,30,31,32,40):
        p=changes[chart[b-1]].split()
        s.strings(b,p[2]+' '+p[3],.086 if b<28 else .118,3.7)
        if 29<=b<=32:
            s.put(b,1.58,'felt',p[1],2.64,.35)
    return s


# Foley. A patch of friction, a vibrating surface, and a sliding resonance.
def rub(s,at,d,lo,hi,g,pan=0,rise=.05,grain=.25):
    t=clock(d)
    envelope = smooth(t/(d*rise))*smooth((d-t)/(d*(1-rise)))
    cloth = .4+.6*np.abs(1+grain*drift(t,126))
    s.add(at,band(t,lo,hi,3)*envelope*cloth,g,pan)


surfaces={
 'oak': ([1,1.64,2.76,3.42,5.51,7.1],[1,.59,.36,.35,.27,.13]),
 'hide':([1,1.51,1.98,2.43,3.55,4.81],[1,.7,.56,.37,.29,.14]),
 'tin': ([1,1.38,2.61,3.85,5.44,6.78],[1,.45,.37,.19,.26,.13]),
 'gold':([1,2.19,3.14,4.58,6.67],[1,.51,.43,.16,.12]),
 'pot': ([1,1.072,1.72,2.21,3.46,4.73],[1,.7,.69,.31,.26,.14])
}


def knock(s,at,mat,f,decay,g,pan=0,bend=.025):
    t=clock(min(s.d-at,6.5*decay))
    modes,levels=surfaces[mat]
    y=np.zeros_like(t)
    p=TAU*f*(t+bend*.009*(1-exp(-t/.009)))
    for i,(r,v) in enumerate(zip(modes,levels)):
        if r*f<14500:
            y+=v*sine(r*rand(.994,1.006)*p+rand(0,TAU))*exp(-(1+i*.22)*t/decay)/(1+(r*f/6100)**2)
    s.add(at,y*smooth(t/.001)*smooth((t[-1]-t)/.004),g,pan)


def slide(s,at,d,freq,g,pan=0,rise=.06,colour=.29,flutter=0):
    t=clock(d)
    p=np.interp(t,np.linspace(0,d,len(freq)),freq)*(1+flutter*drift(t,68))
    ph=TAU/SR*np.cumsum(p)
    y=sine(ph)+colour*(sine(2*ph+.6)+.58*sine(3*ph)+.34*sine(5*ph+.3))
    s.add(at,y*smooth(t/(rise*d))*smooth((d-t)/((1-rise)*d)),g,pan)


def paper(s,at,d,a,pan):
    rub(s,at,d,510,3900,.39*a,pan,.46,.7)
    rub(s,at,d*.41,1960,7800,.21*a,pan,.15,.83)
    for i in range(15):
        x=rand(.01,.79)
        knock(s,at+x*d,'oak',rand(460,1430),rand(.0016,.0057),a*rand(.07,.26),pan)
    knock(s,at+.43*d,'hide',305,.018,.35*a,pan,.48)


def foot(s,at,v,a,pan=0):
    f=[198,182,208,189][v]
    knock(s,at,'hide',f,.013,a,pan,.41)
    rub(s,at,.037,290,1650,.45*a,pan,.06,.43)
    knock(s,at+.008,'oak',f*2.22,.009,a*.28,pan)
    rub(s,at+[.018,.023,.015,.021][v],.049,1230,4250,.16*a,pan,.16,.65)


def interface():
    s=Scene(.12,.27,.085)
    knock(s,0,'oak',718,.015,.62)
    knock(s,.006,'hide',359,.019,.47)
    rub(s,0,.029,1050,4700,.17)
    yield 'tap',s,-26
    s=Scene(.30)
    paper(s,0,.176,.83,-.18)
    paper(s,.097,.18,.58,.17)
    knock(s,.182,'hide',193,.021,.37,.2)
    yield 'page',s,-24
    for v in range(4):
        s=Scene(.08,.22,.084)
        foot(s,0,v,1,(-1)**v*.085)
        yield 'step'+str(v+1),s,[-31,-31.7,-31.3,-32][v]
    s=Scene(.25,.36,.097)
    for at,f in [(0,392),(.097,311)]:
        slide(s,at,.139,[f*1.045,f,f*.966],.76,0,.12,.47,.009)
        knock(s,at,'hide',f*.51,.018,.52)
        note(s,at,'bassoon', 'G3' if not at else 'Eb3',.055,.31)
        rub(s,at,.045,450,1400,.064)
    yield 'nope',s,-20
    s=Scene(.30,.55,.11)
    for at,f in [(0,336),(.098,289)]:
        knock(s,at,'oak',f*.64,.026,.93)
        knock(s,at+.004,'pot',f*3.54,.031,.36,.13)
        rub(s,at,.05,900,6300,.21)
        knock(s,at+.033,'tin',f*2,.013,.47,-.07)
    slide(s,.126,.104,[1770,1490,1550,1320],.13,.14,.04,.22,.024)
    yield 'locked',s,-19


def slash(s,v,big):
    # A crossing swish, a yielding body, a seam popping, a short blade sound.
    f=[192,213,179,201][v]
    at=[.043,.038,.046,.04][v]
    side=(-1)**v*.26
    rub(s,0,.083,620,2450,.30,-side,.21)
    rub(s,.012,.059,1600,5700,.17,side,.42)
    slide(s,0,.068,[1280,875,428],.116,-side,.57,.19,.052)
    knock(s,at,'hide',f,.031,1,0,.96)
    knock(s,at+.003,'oak',f*2.7,.016,.67,side*.4,.28)
    rub(s,at,.074,480,3620,.51,0,.025,.59)
    rub(s,at+.009,.115,280,1270,.24,side,.13,.63)
    for i in range(5):
        knock(s,at+rand(.005,.039),'oak',rand(670,1320),.005,rand(.11,.28),side)
    knock(s,at+.006,'tin',f*6.5,.032,.155,side)
    if big:
        thud(s,at+.027,111,.97)
        rub(s,at+.033,.19,630,4780,.25,side,.15,.85)
        knock(s,at+.054,'gold',784,.086,.53,-side)
        slide(s,at+.059,.151,[572,809,819],.32,side,.17,.24)
        note(s,.138,'star','D6',.22,.38,side)


def combat():
    for v in range(6):
        big=v>=4
        s=Scene(.35 if big else .20,.6 if big else .35,.129 if big else .085)
        slash(s,v%4,big)
        yield ('finish' if big else 'strike')+str(v%4+1),s,-16.8 if big else -21.6
    for v,f in enumerate([306,324,286],1):
        s=Scene(.20,.35,.085)
        knock(s,0,'hide',f*.52,.034,.89,0,.79)
        rub(s,0,.077,250,2860,.32,0,.035,.51)
        slide(s,.004,.181,[f*1.27,f*.89,f*.65,f*.59,f*.51],1.12,0,.085,.74,.032)
        knock(s,.028,'oak',f*1.58,.029,.48,.11,.49)
        rub(s,.049,.138,420,1670,.125,-.075,.12,.58)
        yield 'ouch'+str(v),s,-21.3
    for v,f in enumerate([904,925],1):
        s=Scene(.20,.47,.108)
        knock(s,0,'pot',f*.44,.035,.71)
        knock(s,0,'tin',f,.059,.94,.08,.006)
        knock(s,.027,'gold',f*1.5,.039,.51,-.15)
        rub(s,0,.069,880,6120,.24)
        slide(s,.012,.107,[f*1.15,f*1.7,f*1.82],.31,.19,.3,.12,.01)
        yield 'block'+str(v),s,-20.6
    for v,ps in enumerate(['G4 B4 D5 G5','G4 A4 D5 G5'],1):
        s=Scene(.70,1.12,.25)
        rub(s,0,.48,810,4220,.036,-.15,.56)
        for i,p in enumerate(ps.split()):
            at=[0,.086,.177,.299][i]
            note(s,at,'harp',p,.54,.59-i*.061,-.24+i*.15)
            note(s,at+.021,'star',p[0] + str(int(p[-1])+1),.392,.17-i*.021,.27-i*.14)
        note(s,.083,'flute','D5',.441,.32)
        note(s,.246,'bow','B4',.283,.27)
        yield 'home'+str(v),s,-19


def items():
    s=Scene(.35,.73,.168)
    knock(s,0,'tin',1190,.044,.38)
    knock(s,.03,'tin',1920,.034,.32,-.18)
    for t,p in [(0,'D5'),(.092,'D6')]:
        note(s,t,'bell',p,.28,.56)
        knock(s,t,'gold',pitch(p)*1.5,.073,.27)
    yield 'key',s,-18.4
    s=Scene(.50,.96,.208)
    knock(s,0,'pot',786,.049,.32)
    for i,p in enumerate('B4 F#5 B5 D6'.split()):
        note(s,i*.064,'star',p,.4,.61-i*.054,.2*(-1)**i)
        note(s,i*.064,'felt',p,.37,.47-i*.035)
    yield 'gem',s,-18.2
    s=Scene(.45,.58,.124)
    knock(s,0,'pot',532,.031,.43)
    slide(s,0,.058,[469,690,1280],.83,0,.145,.23)
    rub(s,.024,.351,330,2200,.114,.12,.41,.77)
    for i,(at,f) in enumerate([(.04,314),(.13,397),(.214,531),(.28,792)]):
        slide(s,at,.096,[f*.83,f*1.21,f*1.59],.83-i*.065,.14*(-1)**i,.21,.31)
        drip(s,at+.018,f*1.85,.39,-.09)
    note(s,.27,'felt','G5',.18,.33)
    yield 'drink',s,-19.2
    s=Scene(.4,.61,.139)
    for i,at in enumerate([0,.027,.061,.115,.137,.181]):
        pan=rand(-.25,.25)
        f=rand(1280,2140)
        knock(s,at,'gold',f,.032,.57,pan)
        knock(s,at+.004,'pot',f*.39,.019,.32,pan)
        rub(s,at,.05,2400,6800,.116,pan)
    note(s,.134,'wood','B4',.18,.56)
    note(s,.205,'bell','E5',.19,.48)
    yield 'buy',s,-19.4


def travel():
    s=Scene(.60,.94,.18)
    knock(s,0,'tin',1240,.026,.49)
    rub(s,0,.096,730,4400,.186,-.21,.33)
    for i in range(5):
        knock(s,.018+.014*i,'oak',530-i*35,.009,.31,-.15)
    knock(s,.09,'pot',374,.033,.75,-.15)
    thud(s,.105,113,.84)
    # The hinge slips in little jumps as the weight shifts.
    for i in range(16):
        x=i/15
        knock(s,.132+.29*x**1.23,'oak',209+95*math.sin(x*4),.023,.22,.4*x)
    slide(s,.13,.38,[271,331,369,312,212,188],.36,.19,.19,.78,.057)
    rub(s,.127,.42,135,1130,.13,.13,.24,.47)
    knock(s,.456,'hide',133,.036,.69,.23,.29)
    yield 'door',s,-18.5
    s=Scene(.8,1.28,.219)
    for i in range(42):
        at=0 if not i else rand(.01,.698)
        scale=1.18-abs(at-.26)*1.98
        pan=rand(-.54,.54)
        f=rand(130,660)
        knock(s,at,'oak',f,rand(.009,.044),scale*rand(.19,.69),pan,.19)
        rub(s,at,.093,f,rand(1350,6100),scale*.16,pan,.029,.68)
    for at in (.06,.17,.326,.41):
        thud(s,at,rand(85,128),.84)
    rub(s,0,.776,85,770,.39,0,.34,.38)
    note(s,.425,'star','D5',.37,.41)
    note(s,.539,'star','A5',.26,.33)
    yield 'crumble',s,-14.9
    s=Scene(.60,1.14,.223)
    for i,p in enumerate('B3 D4 G4 B4'.split()):
        at=[0,.139,.268,.382][i]
        foot(s,at,i,.57,.17*(-1)**i)
        note(s,at+.009,'wood',p,.222,.62,-.21+.14*i)
    yield 'stairs',s,-19.4
    s=Scene(.8,1.31,.227)
    paper(s,0,.153,.26,-.18)
    for i in range(4):
        rub(s,.062*i,.548,420+i*390,2190+i*1200,.107,-.39+i*.26,.48,.16)
    slide(s,0,.692,[274,358,534,824,1102,1338,1489,1420],.285,.14,.49,.18,.012)
    # A single breath through the vane of the feather. Fine rapid flutter
    # on the leading edge, and a broad falling hiss after the lift.
    t=clock(.72)
    flutter=1+.24*sine(TAU*(22*t-11*t*t))
    gust=band(t,1340,6260,3)*smooth(t/.33)*smooth((.72-t)/.46)
    s.add(.022,gust*flutter,.147,.35)
    for i,p in enumerate('D4 A4 E5 B5'.split()):
        note(s,.012+i*.126,'harp',p,.256,.184-.021*i,-.38+.21*i)
    yield 'fly',s,-18.5
    s=Scene(.60,.72,.154)
    paper(s,0,.146,.61,-.19)
    paper(s,.117,.142,.74,.17)
    paper(s,.19,.198,.49,-.09)
    slide(s,.267,.108,[1270,1560,1527],.245,.18,.37,.12)
    slide(s,.354,.159,[1230,1780,1930,1635],.219,.21,.34,.13)
    note(s,.322,'felt','D5',.25,.423)
    yield 'letter',s,-20
    s=Scene(.35,.52,.153)
    knock(s,0,'oak',368,.013,.45)
    for i,p in enumerate(['D5','A4','G4']):
        x=pluck('harp',pitch(p),.071,.78)[::-1]
        s.add(.072*i,x,.63,.16-i*.16)
    rub(s,0,.316,630,4100,.092,0,.73)
    slide(s,.03,.274,[1160,939,620,402],.24,0,.61,.27)
    knock(s,.278,'hide',245,.018,.73,0,.16)
    yield 'undo',s,-20.5


def flourish():
    # The little retrieval call becomes a brass answer for the zone lord.
    s=Scene(1.4,1.05,.195)
    for at,p,d in [(0,'D4',.114),(.117,'G4',.186),(.315,'B4',.093),
                   (.417,'A4',.16),(.606,'D5',.472)]:
        note(s,at,'horn',p,d,.71,.02)
        note(s,at,'star',p[0]+str(int(p[-1])+1),d+.184,.46)
        note(s,at,'pizz',p,.169,.59)
    for p in ['G2','D3','B3','G4']:
        note(s,.606,'felt',p,.71,.62)
    thud(s,0,126,.86)
    thud(s,.606,108,1.05)
    rub(s,.589,.525,2450,8130,.088,.26,.039)
    yield 'treasure',s,-13.8
    s=Scene(3,1.64,.233)
    for at,p,d in [(0,'D4',.175),(.19,'G4',.263),(.475,'B4',.088),(.57,'A4',.177),
                   (.76,'D5',.46),(1.30,'B4',.18),(1.52,'E5',.251),(1.805,'D5',.092),
                   (1.90,'B4',.183),(2.09,'G4',.625)]:
        note(s,at,'horn',p,d,.769,.015)
        note(s,at,'flute',p[0]+str(int(p[-1])+1),d,.399)
        note(s,at,'harp',p,d+.09,.562)
    for at,chord,d in [(0,'D3 A3 F#4',.18),(.19,'G2 D3 B3',.35),(.57,'D3 F#3 C4',.18),
                       (.76,'G2 B3 G4',.605),(1.52,'C3 G3 C4',.343),
                       (1.9,'D3 F#3 A3',.18),(2.09,'G2 D3 B3 D4',.678)]:
        for i,p in enumerate(chord.split()):
            note(s,at,'bow',p,d,.47,-.25+.157*i)
            note(s,at,'felt',p,d,.64)
        thud(s,at,102,1.17)
    for i,p in enumerate('G4 B4 D5 G5 B5 D6 G6'.split()):
        note(s,1.998+.058*i,'star',p,.58,.43,-.35+.12*i)
    for at in (.19,.76,2.09):
        rub(s,at,.609,2320,9420,.098,.27,.027)
        knock(s,at,'gold',783,.21,.38)
    yield 'victory',s,-13.3


# Additional stops share the chamber players' breath and hammer models.
winds.update({
    'pipe': ([1,.31,.23,.06,.065,.02,.025],.115,.16,.053,.0007,(680,1540)),
    'viol': ([.84,1,.55,.37,.28,.19,.15,.105,.11,.07,.068,.038,.05,.034,.026],
             .088,.145,.033,.0041,(430,1780)),
})
struck.update({
    'toy': ([1,2.006,3.97,5.87,9.11],[1,.22,.30,.14,.052],.346,.003,.29,2700),
    'tine': ([1,2.008,4.83,5.94,8.12],[1,.32,.103,.145,.05],.89,.006,.085,2200),
    'lute': ([1,2.001,3.003,4.006,5.01,6.021,7.03,8.05],
             [.79,.94,.33,.29,.122,.13,.06,.05],.34,.003,.28,1850),
})
seat.update(pipe=-.23,viol=.07,toy=.15,tine=-.22,lute=.32)


class Suite(Score):
    # Straight subdivisions, even when the cellar's four-beat metre returns.
    def time(self,b,q):
        return ((b-1)*self.bar+q)*self.beat

    def render(self):
        x=super().render()
        # Recenter the whole performance without moving individual players.
        energy=np.sum(x*x,axis=0)
        x*=np.sqrt(energy.mean()/energy)
        return x

    def song(self,b,kind,gain,rows):
        for row in rows.split('|'):
            end=self.line(b,kind,gain,row)
            if end!=self.bar:
                raise ValueError((b,row,end))
            b+=1

    def figure(self,b,kind,p,pattern,gain,step=.5,length=1.5,delay=0,pan=None):
        # Digits are voices of a voicing, from bass to treble.
        for j,i in enumerate(pattern):
            if i!='-':
                self.put(b,delay+j*step,kind,p[int(i)],length,
                         gain*(1 if j%2==0 else .81),pan)


def loft():
    # A rocking horse in D. Two swings to the bar against three little feet.
    s=Suite('loft',90,3,48,1.16,.158)
    chords={
        'D':'D3 A3 D4 F#4 A4','A':'C#3 A3 E4 A4 C#5','b':'B2 F#3 D4 F#4 B4',
        'f':'A2 F#3 C#4 F#4 A4','G':'G2 D3 B3 D4 G4','d':'F#2 A3 D4 F#4 A4',
        'e':'E3 B3 D4 G4 B4','V':'A2 E3 G3 C#4 E4','B':'B2 F#3 A3 D#4 F#4',
        'g':'G2 D3 Bb3 D4 G4','m':'D3 A3 D4 F4 A4','C':'C3 G3 C4 E4 G4',
        'L':'Bb2 F3 D4 F4 A4','F':'A2 F3 C4 F4 A4','h':'E3 Bb3 D4 G4 Bb4',
        's':'A2 E3 A3 D4 G4','E':'G#2 E3 B3 D4 E4','r':'D3 A3 C4 F#4 A4'}
    chart='D A b f G d e V  D A b B e d g V  m C L F g m h V  L C F m L G s V  D A b f G d e V  D r G g d b e V'.split()
    a="""D5/3 F#5 E5/2 A5/4 _/2 | F#5/3 E5 D5/2 C#5/3 A4 _/2 |
         B4/2 D5./2 F#5./2 E5/3 D5 B4/2 | C#5/4 A4/2 _/6 |
         G4/3 B4 A4/2 D5/4 B4/2 | A4/3 D5 F#5/2 A4/4 _/2 |
         B4/2 G5/2 F#5/2 E5/3 D5 B4/2 | C#5/4 _/2 A4./2 _/4"""
    s.song(1,'toy',.83,a)
    s.song(9,'reed',.49,"""
        D4/3 F#4 E4./2 A4/5 A3 | C#4/2 E4./2 G4./2 E4/4 _/2 |
        F#4/3 B4 A4/2 F#4/3 E4 D4/2 | D#4/5 B3 _/6 |
        E4/3 G4 F#4/2 B4/4 A4/2 | F#4/4 D4/2 A3/4 _/2 |
        Bb3/3 D4 C4/2 G4/4 E4/2 | C#4/6 _/6""")
    s.song(17,'flute',.46,"""
        D4/3 F4 E4/2 A4/6 | G4/4 E4/2 _/4 C4/2 |
        F4/5 E4 D4/4 C4/2 | A3/6 _/6 |
        Bb3/3 D4 C4/2 G4/4 F4/2 | E4/2 F4/2 A4/2 D5/4 C5/2 |
        Bb4/5 A4 G4/4 E4/2 | E4/4 C#4/2 _/6""")
    s.song(25,'wood',.67,"""
        D5./2 _/2 F5./2 A5/3 F5 D5/2 | E5./2 G5./2 E5./2 _/6 |
        C5/3 F5 E5/2 A5/4 G5/2 | F5/4 D5./2 _/6 |
        _/2 D5./2 F5./2 Bb5/4 A5/2 | G5/3 F#5 E5/2 D5/4 B4/2 |
        A4/2 D5/2 E5/2 G5/2 E5/2 D5/2 | C#5/6 _/6""")
    s.song(33,'toy',.74,'|'.join(a.split('|')[:4])+"""|
        G4/3 B4 A4/2 D5/3 E5 G5/2 | F#5/4 E5/2 D5/3 A4 F#4/2 |
        G4/2 B4/2 D5/2 E5/3 F#5 G5/2 | E5/4 C#5/2 _/6""")
    s.song(41,'reed',.47,"""
        D4/3 F#4 E4/2 A4/4 F#4/2 | C5/4 A4/2 _/4 F#4/2 |
        B4/3 A4 G4/2 D4/4 B3/2 | Bb3/6 _/4 D4/2 |
        F#4/5 E4 D4/4 A3/2 | B3/4 F#4/2 _/6 |
        E4/4 G4/2 B4/3 A4 G4/2 | E4/5 C#4 _/6""")
    for b,ch in enumerate(chart,1):
        p=chords[ch].split()
        sad=17<=b<=24
        feet=25<=b<=32
        end=b%8==0 or b in (4,12,44,46)
        v=.74 if end else .86 if sad else 1
        s.put(b,0,'felt' if sad else 'pizz',p[0],2 if sad else .62,.76*v)
        if not end:
            s.put(b,1.5,'lute' if sad else 'pizz',p[1],.82,.54*v,.23)
        if sad or 33<=b<=39 or b in (7,14,15,29,30,31,43,44,47,48):
            s.strings(b,' '.join(p[1:3]),.136*v,2.89)
        if sad:
            s.figure(b,'harp',p,'-123-4' if b%2 else '-1--32',.31)
        elif feet:
            s.figure(b,'pizz',p,'--2-3-' if b%2 else '-12-32',.43)
            for q in (0,1,2) if not end else (0,):
                thud(s,s.time(b,q),141,.19)
        else:
            s.figure(b,'lute',p,'--2-3-' if not end else '--2---',.4,.5,.62)
            s.figure(b,'wood',p,'-1---2' if b%2 else '--3--1',.32*v,.5,.37)
        if not feet and not sad and not end:
            for q,f in ((1,330),(2.5,239)):
                knock(s,s.time(b,q)+.012,'oak',f,.019,.104,-.41)
        if b<=8 or 25<=b<=32 or b>=41:
            s.put(b,0,'felt',p[2],1.61,.32)
    # The wooden child and the adult take turns completing each other's sentence.
    for b,row in [(4,'D4./2 F#4 E4 A4./2'),(8,'A3./2 C#4./2 E4./2'),
                  (26,'C4/3 E4 G4/2'),(28,'D4/3 F4 E4/2'),(32,'E4./2 C#4./2 A3./2')]:
        s.line(b,'bassoon',.39,row,1.5)
    for b,row in [(10,'A5/3 G5 E5/2'),(12,'F#5/2 D#5/2 B4/2'),(16,'E5/4 A5/2'),
                  (20,'C5/3 F5 E5/2'),(24,'A4/3 C#5 E5/2'),(44,'G5/3 F5 D5/2'),
                  (46,'B4/3 D5 F#5/2'),(48,'A4/3 C#5 E5/2')]:
        s.line(b,'toy',.47,row,1.5)
    s.song(25,'bassoon',.284,'''Bb2/4 F3/2 D3/4 F3/2 | G3/4 E3/2 _/6 |
        A3/4 F3/2 C3/4 F3/2 | A3/6 _/6 |
        Bb3/6 F3/4 D3/2 | G3/3 B3 A3/2 D4/4 B3/2 |
        D4/4 A3/2 G3/4 E3/2 | A3/6 _/6''')
    s.line(32,'lute',.421,'A3/3 C#4 E4/2',1.5)
    s.song(33,'reed',.39,"""F#4/6 A4/4 F#4/2 | E4/4 A3/2 C#4/4 E4/2 |
        D4/6 B3/3 D4 F#4/2 | E4/4 C#4/2 _/6 |
        B3/4 D4/2 G4/6 | A4/4 G4/2 F#4/6 |
        E4/3 G4 F#4/2 B4/4 G4/2 | A4/4 E4/2 _/6""")
    return s


def books():
    # E minor. The answer enters after the reader has left the desk.
    s=Suite('books',80,4,32,2.48,.247)
    changes={
        'e':'E2 B2 G3 B3 F#4','a':'A2 E3 G3 C4 E4','b':'B2 F#3 A3 D#4 F#4',
        'c':'C3 G3 B3 E4 G4','f':'F#2 C3 A3 C4 E4','g':'G2 D3 B3 D4 A4',
        'd':'D3 A3 C4 F#4 A4','u':'G2 E3 G3 B3 D4','m':'A2 E3 A3 C4 F#4',
        'h':'B2 F#3 A3 D4 F#4','l':'Eb3 Bb3 G3 Bb3 D4','r':'G#2 E3 B3 D4 E4',
        's':'B2 F#3 A3 C4 E4','k':'B2 E3 G3 B3 E4','t':'F#2 D3 A3 D4 F#4'}
    chart='e c a b u c f b  e m d g c l s b  c d h r a u f b  e c a b c m s b'.split()
    a="""E4/5 G4 F#4/2 B4/6 _/2 | G4/6 E4/2 _/8 |
         _/2 C4/3 E4 D4/2 A4/4 G4/2 E4/2 | D#4/7 _/9 |
         B3/3 E4 G4/4 F#4/3 E4 B3/4 | C4/6 B3/2 G3/4 _/4 |
         A3/3 C4 B3/2 E4/6 C4/2 A3/2 | B3/8 _/8"""
    s.song(1,'pipe',.49,a)
    s.song(9,'reed',.41,"""
        _/4 E4/3 G4 F#4/2 B4/6 | A4/5 G4 F#4/2 E4/4 _/4 |
        F#4/6 A4/3 G4 E4/2 D4/4 | B3/6 _/10 |
        G4/3 B4 A4/2 D5/6 B4/2 G4/2 | Bb4/6 G4/2 _/4 D4/4 |
        E4/4 F#4/2 A4/2 C5/4 B4/2 A4/2 | F#4/6 D#4/2 _/8""")
    s.song(17,'felt',.74,"""
        E5/3 G5 F#5/2 B5/6 G5/4 | A5/4 F#5/4 D5/4 _/4 |
        _/2 B4/2 D5/4 F#5/6 A5/2 | G#5/6 E5/4 D5/4 B4/2 |
        C5/3 E5 D5/2 A5/6 G5/2 E5/2 | B4/6 G4/4 _/6 |
        A4/4 C5/4 E5/6 C5/2 | B4/6 F#4/2 _/8""")
    s.song(25,'flute',.394,'|'.join(a.split('|')[:4])+"""|
        E4/3 G4 F#4/2 B4/4 C5/2 D5/4 | C5/5 B4 A4/2 F#4/6 E4/2 |
        C4/4 E4/4 A4/5 F#4 E4/2 | D#4/6 _/10""")
    # Staggered imitations in the stacks. Two books shut on a false cadence.
    for b in (2,26):
        s.line(b,'felt',.56,'E3/5 G3 F#3/2 B3/6 G3/2 E3/4',1)
    for b,row in [(4,'B4/3 D#5 C5/2 F#5/6'),(8,'F#4/3 B4 A4/2 D#5/6'),
                  (12,'G4/3 B4 A4/2 D5/6'),(16,'B4/6 F#4/2 D#4/3'),
                  (28,'B4/3 D#5 C5/2 F#5/6'),(32,'F#4/6 D#4/2 B3/6')]:
        s.line(b,'tine',.32,row,1.0 if b in (4,8,16,28) else 1.75)
    s.song(17,'pipe',.36,"""_/8 E4/3 G4 F#4/2 B4/2 | A4/7 F#4 D4/6 _/2 |
        B3/4 D4/4 F#4/4 D4/4 | E4/6 B3/2 _/8 |
        _/6 E4/2 C4/4 A3/4 | B3/3 D4 B3/2 E4/6 G4/4 |
        F#4/4 E4/2 C4/2 A3/6 C4/2 | B3/6 _/10""")
    for b,ch in enumerate(chart,1):
        p=changes[ch].split()
        v=.83 if b%4==0 else 1
        s.put(b,0,'felt',p[0],3.5,.64*v)
        s.put(b,.04,'pipe',p[1],3.67,.18*v,.25)
        if 9<=b<=16 or 21<=b<=31:
            s.put(b,0,'bow',p[0],3.82,.121*v)
        if b%4 in (1,3) or 17<=b<=24:
            s.put(b,1.41,'bow',p[2],2.46,.12,-.33)
        s.figure(b,'lute',p,('1--2-3--','--1-2--3','-1---23-','1--2----')[(b-1)%4],.31*v,.5,1.3)
        if b%4==2 or b in (1,7,15,21,25,31):
            s.figure(b,'tine',p,'---4---3' if b%4!=2 else '3----4--',.236,.5,2.29)
        if b in (3,7,11,15,23,27,31):
            s.put(b,2.53,'felt',p[1],1.63,.39)
    for b,q,pan in [(1,3.25,.49),(6,2.6,-.44),(12,3.28,.52),(16,2.85,-.51),
                    (22,3,.42),(28,2.4,-.45),(32,3.4,.38)]:
        at=s.time(b,q)
        rub(s,at,.42,680,3150,.026,pan,.72,.89)
        rub(s,at+.29,.19,1150,5400,.019,-pan,.21,.53)
    return s


def clocks():
    # Ten subdivisions, four strokes and a missing fifth. Alternate pallets
    # across the bar line, so two bars make one trip of the pendulum.
    s=Suite('clocks',96,5,32,2.05,.202)
    changes={
        'b':'B2 F#3 B3 D4 F#4','g':'G2 D3 B3 D4 A4','d':'D3 A3 D4 F#4 A4',
        'a':'A2 E3 B3 C#4 E4','e':'E2 B2 G3 D4 F#4','f':'F#2 C#3 A3 C#4 E4',
        's':'F#2 C#3 B3 E4 F#4','V':'F#2 C#3 A#3 C#4 E4','E':'G#2 E3 B3 D4 F#4',
        'c':'C#3 E3 G3 B3 E4','h':'F#2 B2 B3 F#4 B4','C':'C3 G3 B3 E4 G4',
        'r':'A2 E3 G3 C#4 F#4','t':'C#3 A3 C#4 E4 A4'}
    chart='b g d a e b s V  d t b E g d C V  h f e V g e c V  b g d a e E s V'.split()
    a="""B4/3 D5 C#5/2 F#5/6 _/4 D5/4 | A4/6 B4/4 _/6 F#4/4 |
         A4/3 D5 E5/2 F#5/4 A5/2 F#5/6 E5/2 | C#5/8 _/12 |
         G4/3 B4 A4/2 D5/6 F#5/4 E5/2 D5/2 | B4/6 F#4/2 D4/4 _/8 |
         C#4/4 F#4/2 B4/6 A4/4 F#4/4 | A#4/6 _/14"""
    s.song(1,'tine',.76,a)
    s.song(9,'flute',.453,"""
        D4/3 F#4 E4/2 A4/6 _/4 D4/4 | E4/6 C#4/6 _/4 A3/4 |
        B3/3 D4 C#4/2 F#4/8 E4/2 D4/4 | E4/8 B3/4 _/8 |
        G4/3 B4 A4/2 D5/6 B4/4 A4/2 G4/2 | F#4/8 D4/4 _/8 |
        E4/6 G4/3 B4 A4/2 G4/4 E4/4 | C#4/8 _/12""")
    s.song(17,'viol',.389,"""
        B3/6 D4/2 C#4/4 F#4/8 | E4/8 C#4/4 _/8 |
        B3/6 G3/6 D4/6 E4/2 | C#4/6 A#3/6 _/8 |
        D4/6 F#4/2 E4/4 A4/6 G4/2 | F#4/4 E4/6 B3/6 G3/4 |
        E3/4 G3/4 B3/4 E4/6 D4/2 | C#4/8 _/12""")
    s.song(25,'tine',.72,'|'.join(a.split('|')[:4])+"""|
        G4/3 B4 A4/2 D5/6 E5/4 F#5/4 | B5/6 F#5/4 E5/2 D5/6 B4/2 |
        C#5/4 B4/2 F#4/6 E4/4 B3/4 | C#4/6 A#3/4 _/10""")
    for b,ch in enumerate(chart,1):
        p=changes[ch].split()
        held=17<=b<=20 or b in (8,16,24,32)
        v=.79 if held else 1
        s.put(b,0,'felt',p[0],3.87,.74*v)
        s.put(b,0,'pipe',p[1],4.91,.208*v,.23)
        if b%4 in (1,3) or 21<=b<=31:
            s.put(b,0,'bow',p[0],4.92,.154)
        if 17<=b<=23 or 25<=b<=30:
            s.strings(b,' '.join(p[2:4]),.091,4.89)
        # Three plus two in the bass, a three-three-two wheel above it.
        s.figure(b,'pizz',p,'0--1-' if not held else '0----',.48,1,.57)
        pattern='2--3--4-3-' if b%2 else '3--4--2-1-'
        if 9<=b<=15:
            pattern='-2--3--4-3'
        if held:
            pattern='2-----3---' if b%4 else '2--1------'
        s.figure(b,'harp',p,pattern,.347*v,.5,1.47)
        for j in range(1 if held else 4):
            side=1 if (5*b+j)%2 else -1
            at=s.time(b,j)
            knock(s,at,'oak',495+side*52,.025,.108*v,.31*side)
            knock(s,at+.018,'tin',1130+side*172,.013,.046*v,-.25*side)
            if j==2 or (j==0 and b%2):
                knock(s,at+.3125,'gold',1650,.012,.033,-.41*side)
        if b in (1,9,17,25):
            s.put(b,0,'bell',p[2],4,.248,.38)
        if b%4==0:
            s.line(b,'star',.253,'F#5/3 C#5 F#4/6' if b!=4 and b!=28 else 'E5/3 C#5 A4/6',2.5)
    s.song(1,'pipe',.31,"""_/12 F#4/4 D4/4 | B3/8 _/4 D4/6 E4/2 |
        F#4/8 D4/4 _/8 | _/8 E4/3 C#4 B3/2 A3/6""")
    s.line(9,'tine',.436,'_/12 A4/3 D5 C#5/2 F#5/4 E5/6')
    s.line(11,'tine',.409,'_/12 D5/4 F#5/4 E5/6 D5/4 B4/5')
    for b in (6,14,22):
        s.line(b,'tine',.369,'B4/3 D5 C#5/2 F#5/6',2)
    s.song(25,'reed',.368,"""
        B3/6 F#4/6 D4/6 B3/2 | D4/6 G4/6 F#4/4 E4/4 |
        D4/6 F#4/6 A4/6 F#4/2 | E4/6 C#4/6 _/8 |
        B3/3 D4 C#4/2 G4/6 F#4/6 E4/2 | D4/6 B3/6 _/8 |
        F#3/6 B3/6 C#4/4 E4/4 | F#4/6 _/14""")
    return s


def drum(s,b,q,p,a):
    # A soft mallet excites a skin tuned to the bass and a lower bowl mode.
    t=clock(.91)
    ph=TAU*pitch(p)*(t+.0029*(1-exp(-t/.024)))
    y=(sine(ph)+.38*sine(.685*ph)+.47*sine(1.5*ph)*exp(-t*4)
       +.29*sine(2.01*ph)*exp(-t*8)+.46*band(t,90,890)*exp(-t*39))
    s.add(s.time(b,q),smooth(t/.005)*y*exp(-t*5.6)*smooth((.91-t)/.15),a,.04)


class Procession(Suite):
    def render(self):
        # The low horn's upper partials compete with blows on small speakers.
        # Shape the circular mix, keeping the bass, air and mallet attacks.
        x=super().render()
        f=np.fft.rfftfreq(len(x),1/SR)
        db=np.interp(f,[0,270,370,600,730,950,1650,3400,8000],
                     [0,0,-4.5,-4.5,-2.75,0,1.8,2.25,0])
        gain=10**(db/20)
        for i in range(2):
            x[:,i]=np.fft.irfft(np.fft.rfft(x[:,i])*gain,len(x))
        return x


def hoard():
    # G minor procession. The doll remembers the original major third.
    s=Procession('hoard',76.8,4,32,2.61,.222)
    changes={
        'g':'G2 D3 G3 Bb3 D4','d':'F2 A2 D3 A3 F4','E':'Eb2 Bb2 G3 Bb3 D4',
        'V':'D2 A2 F#3 C4 D4','c':'C3 G3 Bb3 Eb4 G4','b':'Bb2 F3 G3 Bb3 D4',
        'a':'A2 Eb3 G3 C4 Eb4','s':'D2 D3 G3 Bb3 D4','B':'Bb2 F3 Bb3 D4 F4',
        'F':'A2 F3 A3 C4 F4','h':'C#3 A3 G3 A3 E4','L':'Ab2 Eb3 F3 C4 Eb4',
        'G':'G2 D3 G3 B3 D4','t':'F#2 A2 D3 A3 D4','e':'E2 B2 G3 B3 E4',
        'C':'C3 G3 B3 D4 E4','r':'B2 G3 B3 D4 G4','f':'F2 C3 A3 C4 Eb4'}
    chart='g d E V c b a V  B F g d E c h V  G t e d C r a V  g f E V c L s V'.split()
    a="""G3/3 Bb3 A3/2 D4!/6 _/2 D3/2 | F3/3 A3 D4/4 C4/3 Bb3 A3/4 |
         G3/6 Bb3/2 D4/5 C4 Bb3/2 | A3/6 F#3/2 _/8 |
         Eb4/3 G4 F4/2 Bb4/4 G4/2 Eb4/4 | D4/6 Bb3/2 G3/4 _/4 |
         A3/3 C4 Bb3/2 Eb4/6 D4/2 C4/2 | D4/6 A3/2 F#3/4 _/4"""
    s.song(1,'horn',.614,a)
    s.song(9,'viol',.537,"""
        Bb3/3 D4 C4/2 F4/6 D4/2 Bb3/2 | A3/6 C4/2 F4/4 _/4 |
        G4/4 D4/3 Bb3 G3/4 A3/2 Bb3/2 | A3/6 F3/2 D3/4 _/4 |
        Eb3/3 G3 F3/2 Bb3/4 D4/2 G4/4 | Eb4/6 C4/2 G3/4 Bb3/4 |
        A3/3 C#4 E4/2 G4/6 E4/2 C#4/2 | D4/8 _/8""")
    s.song(17,'toy',.683,"""
        G4/3 B4 A4/2 D5/6 _/4 | B4/5 A4 G4/2 F#4/2 D4/2 _/4 |
        E4/3 G4 F#4/2 B4/6 A4/4 | F4/6 D4/2 _/8 |
        G4/3 B4 A4/2 E5/6 D5/4 | B4/6 G4/4 _/6 |
        C5/3 Bb4 A4/2 G4/4 Eb4/2 C4/4 | D4/6 _/10""")
    s.song(25,'horn',.634,a.split('|')[0]+"""|
        A3/3 C4 Bb3/2 F4/6 Eb4/2 C4/2 | Bb3/6 G3/2 Eb4/4 D4/2 C4/2 |
        D4/6 A3/2 F#3/4 _/4 | G3/3 Bb3 A3/2 Eb4/6 D4/2 C4/2 |
        Eb4/4 C4/3 Bb3 Ab3/6 G3/2 | Bb3/6 D4/2 G4/4 D4/4 | A3/6 F#3/4 _/6""")
    for b,ch in enumerate(chart,1):
        p=changes[ch].split()
        small=17<=b<=24
        v=[1,.84,.93,.8,.98,.89,1.03,.88, .86,.77,.96,.81,.89,.88,1,.74,
           .64,.58,.68,.57,.7,.69,.79,.87, 1.01,1.01,1.06,.92,1.03,.93,1.07,.82][b-1]
        s.put(b,0,'felt',p[0],3.35,.66*v)
        if small:
            s.put(b,.06,'pipe',p[1],3.62,.275)
            s.figure(b,'harp',p,'-12-3-2-' if b%2 else '-1-2--3-',.317)
            if b>=20:
                s.put(b,0,'bow',p[0],3.78,.166+.021*(b-20))
            if b>=22:
                s.strings(b,' '.join(p[2:4]),.092+.034*(b-22),3.8)
            if b==24:
                s.line(b,'bassoon',.313,'_/6 D3/3 F#3 E3/2 A3/4')
            if b==24:
                drum(s,b,3.5,'D2',.48)
            continue
        s.strings(b,p[0],.266*v,3.86)
        s.strings(b,' '.join(p[1:4]),.158*v,3.68,.14)
        s.figure(b,'pizz',p,'0--10-1-' if b%2 else '0--1--1-',.673*v,.5,.47)
        s.figure(b,'harp',p,'--234-32' if b%2 else '-1--23--',.294*v)
        if b%2 or b>=25:
            drum(s,b,0,p[0],.61*v)
            drum(s,b,1.75,p[0],.32*v)
        if b%4==3:
            drum(s,b,3,p[0],.42)
        if b in (1,5,9,13,25,27,29,31):
            s.put(b,0,'bell',p[4],2.76,.271)
        if b<=8 or b>=25:
            s.put(b,2,'bassoon',p[1],1.3,.262)
            rub(s,s.time(b,1.69),.255,480,3440,.046,-.28,.29)
    for b in (4,8,12,16,24,28,32):
        s.line(b,'toy',.33,'D5/3 F#5 E5/2 A5/4' if b!=12 else 'D5/3 F5 E5/2 A5/4',2.5)
    s.song(20,'reed',.338,"""_/8 D4/3 F4 E4/2 A4/2 | G4/6 E4/2 _/8 |
        D4/6 B3/4 G3/6 | A3/6 C4/4 Eb4/6 | F#4/6 _/10""")
    s.song(25,'flute',.386,"""D5/6 Bb4/2 G4/4 A4/4 | C5/6 A4/2 F4/4 _/4 |
        G4/3 Bb4 A4/2 G5/4 F5/2 Eb5/2 C5/2 | A4/6 F#4/4 _/6 |
        Eb4/4 G4/4 C5/6 Bb4/2 | Ab4/4 G4/4 Eb4/6 C4/2 |
        D4/4 G4/4 Bb4/6 A4/2 | F#4/6 _/10""")
    return s


def home():
    # Same waltz as the window at dusk. The pick-up now belongs to a duet.
    s=Suite('home',72,3,24,1.72,.153)
    chart=[
        'C3 G3 B3 D4 E4','B2 G3 B3 D4 G4','A2 E3 G3 C4 E4','D3 A3 C4 E4 F#4',
        'G2 D3 B3 D4 G4','F#2 D3 A3 D4 F#4','E2 B2 G3 B3 D4','D2 B2 G#3 B3 E4',
        'A2 E3 A3 C4 E4','G2 D3 G3 B3 D4','F#2 C3 A3 C4 E4','B2 F#3 A3 B3 D#4',
        'E2 B2 G3 B3 E4','G2 E3 G3 B3 D4','C3 A3 C4 E4 G4','D3 A3 C4 E4 F#4',
        'G2 D3 G3 B3 D4','B2 G3 B3 D4 G4','C3 G3 B3 D4 E4','B2 E3 G#3 B3 E4',
        'A2 E3 A3 C4 E4','Eb3 G3 C4 Eb4 G4','G2 D3 G3 B3 E4','G2 D3 G3 B3 D4']
    s.song(1,'felt',.812,"""
        G4/3 B4 A4/2 D5/6 | B4/5 A4 G4/2 D4/4 |
        E4/3 G4 B4/2 C5/4 A4/2 | F#4/6 _/6 |
        G4/3 B4 A4/2 E5/4 D5/2 | A4/6 F#4/4 D4/2 |
        E4/3 G4 F#4/2 B4/6 | G#4/6 _/6""")
    s.song(5,'viol',.364,"""
        B3/6 D4/6 | A3/6 D4/4 C4/2 | B3/5 A3 G3/4 B3/2 | D4/6 B3/4 E3/2 |
        A3/3 C4 B3/2 E4/6 | D4/5 B3 G3/4 D3/2 |
        F#3/4 A3/2 C4/4 E4/2 | D#4/6 B3/6 |
        E4/5 D4 B3/4 G3/2 | B3/3 D4 C4/2 G4/4 F#4/2 |
        E4/4 D4/2 C4/4 A3/2 | D4/6 _/4 D4/2""")
    s.song(9,'flute',.34,"""
        _/6 A4/3 C5 B4/2 | D5/6 B4/4 G4/2 |
        A4/6 E5/4 C5/2 | B4/6 F#4/6 |
        G4/3 B4 A4/2 E5/6 | D5/6 B4/3 A4 G4/2 |
        C5/4 B4/2 A4/4 G4/2 | F#4/6 _/6""")
    s.song(17,'reed',.474,"""
        G4/3 B4 A4/2 D5/6 | B4/4 A4/2 G4/2 D4/4 |
        E4/3 G4 F#4/2 B4/4 D5/2 | E5/6 B4/4 G#4/2 |
        A4/3 C5 B4/2 E5/4 D5/2 | Eb5/5 D5 C5/4 A4/2 |
        G4/10 _/2 | _/12""")
    s.song(17,'viol',.341,"""
        B3/4 D4/2 G4/4 F#4/2 | D4/6 B3/4 G3/2 |
        C4/3 E4 D4/2 G4/6 | G#4/6 E4/4 D4/2 |
        C4/4 E4/2 A4/4 G4/2 | G4/6 Eb4/4 C4/2 |
        B3/6 D4/2 B3/4 | G3/8 _/4""")
    for b,row in enumerate(chart,1):
        p=row.split()
        v=[.91,.86,.9,.8,.87,.85,.87,.82,.92,.83,.91,.92,.97,.99,.94,.85,
           1,.95,.99,1.03,.94,.79,.72,.53][b-1]
        s.put(b,0,'felt',p[0],3.5,.651*v,-.03)
        pattern=('1-23-2','-12-3-','1-234-','1--2--')[(b-1)%4]
        if b>=21:
            pattern=['123-43','1-23--','123---','1-----'][b-21]
        s.figure(b,'harp' if b>=5 else 'felt',p,pattern,.342*v,.5,1.87,.047,.41)
        if b>=5:
            s.put(b,0,'bow',p[0],2.91,.179*v)
        if b>=9 and b<=22:
            s.strings(b,' '.join(p[1:3]),.129*v,2.86)
            s.put(b,.031,'felt',p[3],2.66,.269*v)
        if b in (3,4,8,16,23,24):
            s.put(b,0,'pipe',p[1],2.86,.165,.27)
    s.line(4,'viol',.276,'A3/4 F#3/2 D3/4')
    s.line(8,'felt',.493,'B4/3 D5 E5/2',1.5)
    s.line(16,'felt',.47,'A4/4 D5/4 C5/2 A4/2')
    s.line(17,'star',.231,'G5/3 B5 A5/2 D6/6')
    s.line(21,'felt',.506,'A4/3 C5 B4/2 E5/4 D5/2 Eb5/6 C5/4 A4/2 G4/10')
    s.line(23,'tine',.297,'_/3 D5 G5/2 B5/2 A5/4 G5/10')
    s.line(24,'felt',.403,'G3/4 B3/2 D4/4 _/2')
    s.put(24,2.5,'felt','D4',.49,.273,.14)
    return s


def weighted(x):
    # ITU-R BS.1770 K weighting at 44.1 kHz, periodic for the loop.
    z=exp(-1j*TAU*np.fft.rfftfreq(len(x)))
    h=(1.530841230050347-2.650979995154729*z+1.1690790799215869*z*z)/(1-1.6636551132560204*z+.7125954280732254*z*z)
    h*=(1-2*z+z*z)/(1-1.9891696736297957*z+.9891990357870394*z*z)
    return np.fft.irfft(np.fft.rfft(x,axis=0)*h[:,None],len(x),axis=0)


def meter(x,loop):
    y=weighted(x)
    power=np.sum(y*y,axis=1)
    if loop:
        ms=power.reshape(-1,4410).mean(axis=1)
        w=np.convolve(ms,[.25]*4,'valid')
        v=w[w>.1*w.mean()].mean()
    else:
        p=np.cumsum(np.r_[0,power])
        window=min(4410,len(power))
        v=(p[window:]-p[:-window]).max()/window
    return -.691+10*np.log10(v+1e-16)


def master(s,goal):
    x=s.render()
    x*=10**((goal-meter(x,s.loop))/20)
    # Sparse peaks share a stereo gain envelope with a short look-ahead.
    blocks=np.max(np.abs(x.reshape(-1,441,2)),axis=(1,2))
    trim=np.minimum(1,.734/np.maximum(blocks,1e-9))
    gain=trim.copy()
    for i in range(-2,10):
        gain=np.minimum(gain,1-(1-np.roll(trim,i))*np.clip(1-(i-1)/9,0,1))
    if gain.min()<1:
        pos=np.arange(len(x))/441
        x*=np.interp(pos,np.arange(len(gain)),gain,period=len(gain))[:,None]
    return x


def write(folder,name,s,goal):
    x=master(s,goal)
    quantized=np.rint(x*32767)
    assert np.max(abs(quantized))<32767
    with wave.open(str(folder/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(quantized.astype('<i2').tobytes())


def render_piece(folder,n,score):
    rng.bit_generator.state=np.random.default_rng(84673+n).bit_generator.state
    write(folder,score.__name__,score(),-18)
    return metadata[score.__name__]


def main(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for group,fx in enumerate([interface,combat,items,travel,flourish]):
        rng.bit_generator.state=np.random.default_rng(527190+group).bit_generator.state
        for name,s,goal in fx():
            write(folder,name,s,goal)
    # Two independent renderers bound memory use. The longest scores go first.
    from concurrent.futures import ProcessPoolExecutor
    scores=(title,cellar,loft,books,clocks,hoard,home)
    with ProcessPoolExecutor(max_workers=2) as pool:
        jobs={n:pool.submit(render_piece,folder,n,scores[n]) for n in (5,4,1,6,0,3,2)}
        for n,score in enumerate(scores):
            metadata[score.__name__]=jobs[n].result()
    (folder/'music.json').write_text(json.dumps(metadata,indent=2)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
