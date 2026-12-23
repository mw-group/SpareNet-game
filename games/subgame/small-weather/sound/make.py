#!/opt/homebrew/bin/python3
"""Small Weather  •  The open latch.  Render with python3 make.py [folder]."""
from pathlib import Path
import json, re, subprocess, sys, wave
import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
TAU = 2*np.pi
rng = np.random.default_rng(173109)
u = rng.uniform
sin, exp = np.sin, np.exp
db = lambda d: 10.**(d/20)
samples = lambda s: int(round(s*SR))
clock = lambda s: np.arange(samples(s))/SR
def smooth(a):
    x = np.clip(a, 0, 1)
    return x*x*(3-2*x)

def env(t, attack=.003, release=.02):
    return smooth(t/attack)*smooth((t[-1]-t)/release)

def pitch(note):
    if isinstance(note, str):
        n = 12*(int(note[-1])+1) + 'C D EF G A B'.index(note[0])
        note = n + note.count('#')-note.count('b')
    return 440*2**((note-69)/12)

def air(t, *bands):
    """Random pressure filtered by overlapping resonances (centre, sigma, strength)."""
    n = len(t)
    f = np.fft.rfftfreq(n,1/SR)
    spec = np.zeros_like(f)
    for c, w, a in bands:
        i,j = max(1,int((c-4*w)*n/SR)), int((c+4*w)*n/SR)+1
        spec[i:j] += a*exp(-.5*((f[i:j]-c)/w)**2)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n))*spec,n)
    return x/(np.std(x)+1e-10)

def mix(y, x, start=0, level=1, pan=0, loop=False):
    i = samples(start)
    x = x*level
    if loop:
        i %= len(y)
    if np.ndim(pan):
        pan = pan[:len(x)]
    a, b = np.sqrt(1-pan),np.sqrt(1+pan)
    if i<0:
        x=x[-i:]
        i=0
    k = min(len(x),len(y)-i)
    if k<=0: return
    if np.ndim(pan):
        a,b=a[:k],b[:k]
    y[i:i+k,0] += x[:k]*a
    y[i:i+k,1] += x[:k]*b
    if loop and k<len(x):
        y[:len(x)-k,0] += x[k:]*a
        y[:len(x)-k,1] += x[k:]*b

def room(y, size, send, wrap=False):
    """A wooden room. Fold the impulse response at the bar line for the score."""
    mono = y.mean(axis=1)
    t=clock(size)
    n=1<<((len(t)+65535).bit_length())
    hop=n-len(t)+1
    for side in range(2):
        h=0.
        for c,w,v,rate in [(900,800,1,6.5),(3200,1900,.33,11),(6200,2200,.08,19)]:
            h += air(t,(c,w,1))*exp(-rate*t/size)*v
        h *= smooth((t-.019)/(.024*size+.008))*env(t,.001,.05)
        h *= .23/np.linalg.norm(h)
        for k,d in enumerate([.0063,.0108,.017,.0237,.031,.044,.059]):
            h[samples(d*(1+size*.19)*u(.87,1.14))] += (-1)**(k+side)*u(.065,.13)
        H=np.fft.rfft(h,n)*send
        for i in range(0,len(y),hop):
            block=mono[i:i+hop]
            tail=np.fft.irfft(np.fft.rfft(block,n)*H)[:len(block)+len(h)-1]
            m=min(len(y)-i,len(tail))
            y[i:i+m,side]+=tail[:m]
            if wrap: y[:len(tail)-m,side]+=tail[m:]

def body(t, freqs, life, bend=0):
    # Short resonances shared by the furniture, keys, paper and felt.
    x=np.zeros_like(t)
    for j,f in enumerate(freqs):
        x += sin(TAU*f*(t+bend*.013*(1-exp(-t/.013)))+u(-.6,.6))*exp(-t*(1+.29*j)/life)/(1+.5*j)
    return x*env(t,.00085,.006)

def strike(t, colour):
    n=min(samples(.104),len(t))
    z=t[:n]
    knock=body(z,[275,466,732,1170],.019)
    hiss=air(z,(970,530,1),(3200,1500,colour))
    return .26*knock + .21*hiss*exp(-z/.012)*env(z,.001,.01)

def string(f, length, energy, pluck=False, damp=False):
    # Two string colours on one soundboard. The faster transverse mode dies first.
    release=.094 if damp else (.135 if pluck else .55)
    t=clock(length+release)
    x=np.zeros_like(t)
    det=u(-.0007,.0007)
    stiff=.000045+.00008*(f/500)**1.4
    point=u(.155,.23) if pluck else u(.087,.13)
    loss=(1.51 if pluck else .68)*(f/280)**.38
    for k in range(1, min(18, int(8800/f)+1)):
        h=k*f*np.sqrt(1+stiff*(k*k-1))
        n=min(len(t),samples(7/(loss*(.7+.34*k))))
        z=t[:n]
        a=sin(np.pi*point*k)/sin(np.pi*point)/k**(1.29 if pluck else 1.49)
        a*=exp(-(.096 if pluck else .139)*(k-1)/energy)
        a*=u(.88,1.12)*(1+.26*exp(-((h-385)/187)**2)+.34*exp(-((h-1260)/440)**2))
        p=TAU*h*(1+det)*z + .0001*TAU*h*(1-exp(-z/.045)) + u(-.21,.21)
        tone=sin(p)
        if not pluck and k<=7:
            tone=.6*tone+.4*sin(p+TAU*(.26+.00043*h)*z+u(-.16,.16))
        x[:n]+=a*tone*(.63*exp(-loss*(1.24+.77*k)*z)+.37*exp(-loss*(.58+.29*k)*z))
    # The short, less harmonic sound of the hammer striking through felt.
    z=t[:samples(.086)]
    x[:len(z)]+=body(z,[f*3.14,f*5.23,f*8.42],.016)*energy*.073
    hit=strike(t,.76 if pluck else .48)
    x[:len(hit)]+=hit*(.84 if pluck else .62)
    return x*env(t,.0025 if pluck else .005,release)

def comb(f, length, table=1):
    # A plucked steel tooth, with a much shorter high flexural mode.
    t=clock(length)
    x=sin(TAU*f*t)*(.65*exp(-4.9*t)+.35*exp(-2.15*t))
    for r,a,d in [(2,.115,8),(3,.078,12),(6.24,.21,22),(10.4,.054,39),(17.46,.053,66)]:
        if f*r<14600: x+=a*sin(TAU*f*r*t+.25)*exp(-d*t)
    hit=strike(t,.85)
    x[:len(hit)]+=.84*table*hit
    return x*env(t,.00145,min(.16,length*.27))

def sing(f, length, ensemble=False):
    # The cloud's pitched breath, and the little free reeds behind it.
    t=clock(length+(.29 if ensemble else .09))
    v=smooth(t/.38)
    phase=TAU*(u(4.4,5.35)*t+u(0,1))
    drift=.0013*sin(11*t)+.0034*v*sin(phase+.31*sin(t*5))
    p=TAU*f/SR*np.cumsum(1+drift-.017*exp(-t/.025))
    if ensemble:
        x=np.zeros_like(t)
        for d in [-.0039,.0007,.0041]:
            q=p*(1+d)+u(0,4)+.28*sin(u(5,12)*t)
            for k,a in enumerate([1,.44,.29,.13,.11,.06,.037,.022],1):
                x+=a*sin(q*k+u(-.3,.3))/2.25
        return x*env(t,min(length*.5,.52),.39)*(.74+.24*sin(np.pi*t/t[-1]))
    wind=air(t,(f,49,1),(f*2,152,.49),(2400,820,.176),(4800,900,.091))
    x=sin(p)+.223*sin(2*p+.3)+.136*sin(3*p+.4)+.071*sin(4*p)+.032*sin(5*p+.6)
    return env(t,min(.083,length*.31),.135)*((.9-.1*sin(phase))*x+wind*(.093+.24*exp(-t/.064)))*(.82+.18*sin(np.pi*t/t[-1]))

def brush():
    t=clock(.16)
    return air(t,(1740,900,.63),(5100,1900,.39))*exp(-t/.033)*env(t,.004,.052)

# The latch tune is G E' D' B C'. Chord spellings run from bass up.
CHORDS={
'C':'C3 G3 D4 E4 B4','C6':'C3 G3 E4 A4 D5','Ce':'E3 G3 C4 D4 G4',
'Cg':'G2 G3 C4 E4 A4','Am':'A2 E3 G3 C4 E4','Am9':'A2 G3 B3 C4 E4',
'F':'F2 C3 A3 E4 G4','Fa':'A2 F3 C4 E4 G4','F6':'F2 C3 A3 D4 G4',
'Dm':'D3 A3 C4 F4 A4','Dm9':'D3 F3 C4 E4 A4','G':'G2 D3 B3 E4 G4',
'G7':'G2 F3 B3 D4 A4','Gs':'G2 D3 A3 C4 F4','Gb':'B2 G3 D4 G4 A4',
'Em':'E3 B3 D4 G4 B4','E7':'E3 G#3 D4 E4 B4','Bb':'Bb2 F3 A3 D4 F4',
'Fm':'F2 C3 Ab3 D4 F4','Ab':'Ab2 Eb3 C4 Eb4 G4','D7':'D3 A3 C4 F#4 A4',
'Bdim':'B2 F3 A3 D4 F4','Gm':'G2 F3 Bb3 D4 G4','C7':'C3 Bb3 E4 G4 C5',
}
# Each melody bar lists beat/pitch/duration. Trailing + or - changes touch.
HOME = [
('C', '0G4:1+ 1.5E5:.72 2.5D5:.6 3.5B4:.4-'),
('Fa','0C5:2.15 3G4:.5-'),
('Dm9','0A4:.85 1E4:.4- 1.5G4:1.1 3F4:.8'),
('G','0D4:1.4'),
('Ce','1G4:.5 1.5E5:.75+ 2.5D5:.45 3.25B4:.35-'),
('Am','0C5:1.35 2A4:.6 3E4:.45-'),
('F6','0G4:1.12 1.5A4:.42- 2D4:1.4'),
('Gs',''),
('Em','0B4:.9 1.5D5:.36 2E5:1.25'),
('Am9','0G5:.66- 1E5:.7 2.5C5:1.1'),
('F','0A4:1.4 2C5:.8 3G4:.73'),
('Ce','0E4:1.9'),
('Dm','0F4:.8 1A4:.5 1.5C5:1.15 3D5:.75-'),
('Fm','0C5:1.4 2Ab4:.86 3F4:.5-'),
('Cg','0G4:2.1'),
('G','2D4:.53- 3E4:.57-'),
('C6','0G4:.84+ 1.5E5:.76 2.5D5:.54 3.5B4:.4-'),
('F','0C5:2.5'),
('Dm','0A4:.8 1.5C5:.5 2D5:.9 3A4:.46-'),
('G','0B4:1.62 2.5G4:.45-'),
('Em','0E4:.7 1G4:.5 1.5B4:1 3D5:.75'),
('Am','0C5:1.35 2.5A4:.75'),
('D7','0E4:.52 1F#4:.76 2A4:1.54'),
('Gs','0G4:1.3'),
('F','1.5E5:.65 2.5D5:.65 3.5B4:.37-'),
('Ce','0C5:1.53 2.5G4:.7'),
('Dm9','0A4:.92 1.5F4:.46 2E4:1.26'),
('Am','0C4:1.3'),
('Bb','0D4:.73 1F4:.6 2A4:.78 3C5:.62-'),
('F','0G4:1.5 2E4:.9'),
('C6','0D4:.8 1C4:1.9'),
('Gs','')]
TITLE=[
('C','0G4:1.4 2E5:.74'),('Ce','0D5:1.26 2B4:.68'),
('F','0C5:2.1'),('G','1D4:.66- 2E4:.45-'),
('Am','0G4:.84 1C5:.49 1.5B4:.5 2A4:.75'),('Em','0G4:1.6'),
('Dm9','0F4:.93 1E4:.76 2C4:.63'),('Gs','0D4:1.2'),
('C','0G4:1.25 1.5E5:.62+ 2.5D5:.44'),('Gb','0B4:1.4 2G4:.4-'),
('Am','0C5:1 1.5E5:.48 2G5:.6'),('Ce','0E5:1.72'),
('F6','0D5:.7 1C5:.75 2A4:.62'),('Fm','0Ab4:1.4 2F4:.64'),
('Cg','0G4:2'),('G7',''),
('Em','0B4:.82 1.5D5:.48 2E5:.79'),('Am','0C5:1.67 2A4:.62'),
('Dm','0F4:.8 1A4:.66 2C5:.72'),('G','0B4:1.49 2D5:.74'),
('C6','0G4:1 1.5E5:.65+ 2.5D5:.44'),('Em','0B4:1.42 2G4:.54'),
('F','0C5:1.9'),('G','1A4:.68 2B4:.7'),
('C6','0C5:1.76'),('Fa','1G4:.92-'),('Dm9','0E4:.7 1D4:1.27'),('Gs','')]
WALK=[
('C6','0G4:.68+ 1E5:.59 1.75D5:.43 2.5B4:.42 3C5:.65'),
('Fa','0A4:.53 1C5:.48 1.5E5:1.2 3G4:.47-'),
('Dm','0A4:.68 1F5:.51 1.75E5:.37 2.5C5:.44 3D5:.66'),
('G','0B4:1.35 2G4:.37 2.5A4:.42 3B4:.38'),
('Ce','0G4:.65+ 1E5:.53 1.75D5:.4 2.5B4:.42 3C5:.59'),
('Am','0E5:.64 1G5:.58 2E5:1.49'),
('D7','0D5:.52 1A4:.52 2C5:.51 2.5A4:.4 3F#4:.4'),
('G','0G4:1.36 3D5:.58'),
('F','0C5:.65 1A4:.52 1.5C5:.85 3E5:.59'),
('Em','0D5:.63 1B4:.54 1.5G4:1.12 3B4:.52'),
('Dm','0A4:.57 1F4:.42 1.5A4:.85 3C5:.62'),
('C','0B4:.43 1C5:1.53 3E5:.55'),
('Bb','0F5:1.1 1.5D5:.44 2F5:.72 3A5:.58-'),
('Fa','0G5:.45 1E5:.45 1.5C5:1.22 3A4:.62'),
('Gs','0D5:.57 1C5:.53 2A4:.69 3F4:.51'),
('G7','0G4:.89 2D4:.44 2.5E4:.36 3F4:.36'),
('C','0G4:.68+ 1E5:.57 1.75D5:.38 2.5B4:.4 3C5:.67'),
('F','0A4:.46 1C5:.5 1.5E5:1.33 3C5:.53'),
('Em','0B4:.58 1G4:.5 1.5B4:.88 3D5:.61'),
('Am','0C5:1.47 2E5:.38 2.5G5:.36 3E5:.56'),
('Dm','0D5:.63 1A4:.47 1.5C5:.82 3F5:.47'),
('G7','0E5:.54 1D5:.49 2B4:.52 3G4:.51'),
('C6','0C5:1.56 2G4:.52 3E4:.42'),
('G','0D4:.87 2D5:.44- 2.5B4:.4- 3G4:.39-')]
LAST=[
('C','0G4:1.5 2E5:1.38'),('Em','0D5:1.65 2.5B4:1.22'),
('F','0C5:2.9'),('Gs','1D4:.82 2E4:.77 3F4:.71'),
('C','0G4:1.34 1.5E5:.85 2.5D5:.73 3.5B4:.46'),
('Am','0C5:2 2.5G4:.7 3A4:.69'),
('Dm9','0F4:1.4 1.5A4:.42 2C5:1.4'),('G','0B4:2.4 3D5:.9'),
('Ce','0E5:1.5 2G5:1.55'),('F','0E5:1.25 1.5C5:.9 3A4:.91'),
('Gm','0Bb4:1.33 1.5D5:.72 2.5F5:1.28'),('C7','0E5:1.94 2.5D5:.67 3C5:.85'),
('F','0A4:1.42 1.5C5:.54 2E5:1.46'),('Fm','0D5:1.32 1.5C5:.75 3Ab4:.94'),
('Cg','0G4:2.8'),('G7','1D4:.8 2F4:.47 2.5G4:1.27'),
('C6','0G4:1.34+ 1.5E5:1.99+'),('Gb','0D5:2.12 2.5B4:1.36'),
('Am','0C5:1.24 1.5E5:.73 2.5G5:1.34'),('F','0A5:1.11 1.5G5:.71 2.5E5:1.22'),
('Dm9','0D5:1.4 1.5C5:.76 3A4:.71'),('G','0G4:1.1 1.5D5:.72 2.5B4:1.24'),
('C6','0C5:3'),('F','1G4:.81- 2E4:1.2-')]

SCORES = dict(title=(TITLE,90,3), home=(HOME,80,4), walk=(WALK,120,4), last=(LAST,80,4))

def score(name):
    bars,bpm,meter = SCORES[name]
    beat=60/bpm
    seconds=60*len(bars)*meter/bpm
    y=np.zeros((samples(seconds),2))
    walking=name=='walk'
    final=name=='last'
    def play(part, offset, note, length, gain, pan=0, damp=False):
        f=pitch(note)
        tick = (offset%1)
        delay=(.063 if walking else .022) if tick==.5 else 0
        start=(i*meter+offset+delay)*beat+push+u(-.011,.011)
        length*=beat*u(.956,1.026)
        if part in 'pn':
            x=string(f,length,u(.77,1.13),part=='n',damp)
            pan+=np.clip(.135*np.log2(f/330),-.22,.22)
        elif part=='t':
            x=comb(f,length+.14)
        elif part=='s':
            x=brush()
        elif part=='k':
            x=body(clock(.125),[382,540,1071,2100],.022,.085)
        else:
            x=sing(f,length,part=='r')
        mix(y,x,start,gain*arc*u(.938,1.058),pan,True)

    for i,(ch,melody) in enumerate(bars):
        b,l,m,h,top = CHORDS[ch].split()
        if ch=='Dm9' and 'F4' in melody:
            h='A3'
        if ch=='Am9' and 'C5' in melody:
            m='E4'
        push=.014*sin(TAU*i/8)+u(-.009,.009)
        arc={'home':[.94,.9,1,.93,.89,.96,.94,.82],
             'title':[1.14,.89,1,.93,.96,1.08,.96],
             'walk':[1,1,.96,1.03,1.04,1],
             'last':[.75,.91,1,.92,1.08,.77]}[name][i//4]
        if name=='home':
            # Offset left and right hands and let one occasionally forget to play.
            plan=['a','b','d','c', 'e','a','b','f', 'c','a','b','d',
                  'a','d','c','f', 'b','e','a','c', 'd','a','b','f',
                  'e','b','a','c', 'd','b','c','f'][i]
            play('p' if plan in 'aecf' else 'n',0,b,2.76 if plan!='f' else 2.95,.61)
            parts={'a':[(.58,l),(1,m),(2.46,h),(3.08,l)],
                   'b':[(.13,m),(.22,h),(1.55,l),(2.53,m)],
                   'c':[(.09,l),(.78,h),(1.47,m)],
                   'd':[(.52,m),(1.52,l),(2,h),(3.53,m)],
                   'e':[(.93,l),(1.04,m),(2.94,h)],
                   'f':[(.44,l),(.97,m),(1.12,h)]}
            for j,(at,note) in enumerate(parts[plan]):
                play('n' if (i//4+j)%3==1 else 'p',at,note,1.51,.31 if j<2 else .24,-.17)
            if i in [3,7,11,15,17,23,27,31]:
                play('t',1.55 if i==15 else 2.12,top,1.3,.19,.38)
            if i in [1,5,10,14,18,22,25,29]:
                play('r',.14,m,2.78,.165,.29)
            lead='w' if i in [8,9,10,11,20,21,22,23] else 'p'
        elif name=='title':
            play('p',0,b,2.25,.52)
            if i%4!=3 or i==15:
                play('n',.72 if i%3==0 else 1,l,1,.43,-.22)
                play('p',1.09,m,1.23,.32,-.08)
                play('p',1.94 if i%3 else 1.56,h,.85,.24,.23)
            else:
                play('p',.55,m,1.5,.32)
            if 8<=i<24:
                play('r',.05,l,2.66,.205,-.24)
            if i in (2,7,11,15,19,22,26):
                play('t',2.06,top,1.15,.235,.39)
            lead='t' if i<4 or i>=24 else ('w' if i in range(8,14) or i>=20 else 'p')
        elif walking:
            lead='w' if i<8 or 12<=i<22 else 'p'
            play('n',0,b,.83,.79,-.04)
            play('n',2,l if i%4!=3 else b,.62,.58,-.04)
            for j,at in enumerate((.5,1.5,3) if i%2==0 else (1,2.5,3.5)):
                if i%8==7 and j==2: break
                play('n',at,[m,h,m][j],.42,.46,-.32)
                if j!=1: play('p',at+.035,h,.47,.32,.21)
            for at in (0,1,2,3):
                play('s',at,'C4',1,.082 if at%2 else .047,.31)
            play('k',1,'C4',1,.152,-.3)
            if i%4!=3: play('k',3,'C4',1,.113,-.28)
            if i%4==3 or 8<=i<12:
                play('t',1.5,top,.81,.33,.38)
        else:
            lead='p' if i<4 or i in [14,15,22,23] else 'w'
            play('p',0,b,3.28,.84)
            # Leave the window empty on the second statement. A lower voice
            # gradually learns the tune, then takes it up in contrary motion.
            figure='abcc abdc badb addc ebec bdcc'.replace(' ','')[i]
            hands={'a':[(.47,l),(1,m),(1.56,h),(2.5,m),(3.45,l)],
                   'b':[(.05,l),(.17,m),(2.03,h),(2.61,m)],
                   'c':[(.18,m),(.34,h)],
                   'd':[(.53,l),(1.15,h),(2,m)],
                   'e':[(.09,m),(.21,h),(1,l),(1.5,m),(2,h),(2.54,m)]}
            for j,(at,note) in enumerate(hands[figure]):
                play('p' if j%3 or i<4 else 'n',at,note,1.64,.41 if j<2 else .31,-.21)
            answer={
                2:[(2.48,'G3'),(3.5,'A3')], 3:[(0,'B3')],
                6:[(2.55,'A3'),(3.51,'C4')],7:[(0,'D4'),(1.5,'B3')],
                10:[(3,'Bb3')],11:[(0,'C4'),(1.48,'D4'),(2,'E4')],
                13:[(2,'F3'),(3.5,'Ab3')],14:[(0,'G3'),(1.48,'E4'),(2.5,'D4'),(3.5,'B3')],
                15:[(0,'C4'),(1.02,'B3')],
                17:[(2.5,'G3'),(3,'A3'),(3.5,'B3')],18:[(0,'C4')],
                19:[(1,'A3'),(2,'C4'),(3,'D4')],
                20:[(2.5,'F4'),(3.5,'E4')],21:[(0,'D4'),(1.53,'B3')],
                22:[(1.5,'G3'),(2.53,'E3')]}
            for at,note in answer.get(i,[]):
                play('p',at,note,.83,.48,.16,True)
            if i not in [0,23]:
                for j,note in enumerate([l,m,h]):
                    if (i<4 or i==22) and j!=1: continue
                    play('r',u(-.056,.086),note,3.56,.215 if i<16 else .284,[-.48,.42,-.16][j])
            if i in [2,5,7,11,13,15,17,19,21,22]:
                play('t',2.7,top,1.5,.25,.49)
            if 16<=i<22:
                play('n',2,b,1.31,.51)
        for j,token in enumerate(melody.split()):
            at,note,d,accent=re.fullmatch(r'([.0-9]+)([A-G][b#]?\d):([.0-9]+)([+-]?)',token).groups()
            at,d=float(at),float(d)
            a={'+':1.12,'-':.73,'':1}[accent]*(1 if not j else .9)*(.93 if d<.57 else 1.)
            g={'p':.93,'w':.744,'t':1.06}[lead]
            # Lower the damper before the leading note resolves up a semitone.
            lift=note=='B4' or (note in ('F4','E4','Ab4') and d<=.85)
            play(lead,at,note,d if lead=='w' or lift else d+.32,g*a,.072,lift)
            if lead=='w' and (final or (walking and (j==0 or i in [0,16]))):
                play('p',at,note,d if lift else d+.14,.59*a,-.085,lift)
            if (final and 16<=i<22) or (walking and i in [0,4,16,20] and j==1):
                play('t',at+.024,note,d+.29,.32*a,.32)
            if lead=='t' and (j==0 or i<4):
                play('p',at,note,d+.48,.51,-.14)
    room(y,1.85 if final else (1.03 if walking else 1.38),
         1.02 if final else (.6 if walking else .735),True)
    return y,dict(bpm=bpm,beats_per_bar=meter,bars=len(bars),seconds=seconds)

def loudness(x):
    r=subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','-',
                      '-af','ebur128=framelog=verbose','-f','null','-'],
                     input=x.astype('<f4').tobytes(),stderr=subprocess.PIPE,check=True)
    return float(re.findall(rb'I:\s*([-0-9.]+) LUFS',r.stderr)[-1])

def strength(x):
    # RMS in the busiest 80 ms, K-weighted, with no minimum gate for tiny cues.
    z=exp(-1j*TAU*np.fft.rfftfreq(len(x)))
    w=(1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    w*= (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    k=np.fft.irfft(np.fft.rfft(x,axis=0)*w[:,None],len(x),axis=0)
    acc=np.r_[0,np.cumsum(np.sum(k*k,axis=1))]
    n=samples(.08)
    return 10*np.log10(np.max(acc[n:]-acc[:-n])/n)-.691

def write(name,y,target,is_music=False):
    if not is_music:
        y*=env(clock(len(y)/SR),.00058,min(.047,len(y)/SR*.16))[:,None]
    measure=loudness if is_music else strength
    y*=db(target-measure(y))
    # Only round off unusually high crests. The linear region includes the tails.
    mask=np.abs(y)>.60
    y[mask]=np.sign(y[mask])*(.60+.18*np.tanh((np.abs(y[mask])-.60)/.18))
    if mask.sum()>len(y)*.001: print('crest reduction:',name,mask.sum())
    pcm=np.rint(y*32767+rng.random(y.shape)-rng.random(y.shape)).astype('<i2')
    if not is_music:
        pcm[[0,-1]]=0
    with wave.open(str(folder/(name+'.wav')),'wb') as out:
        out.setparams((2,2,SR,0,'NONE',''))
        out.writeframes(pcm.tobytes())

def music():
    meta={}
    for name in SCORES:
        print(name,flush=True)
        y,meta[name]=score(name)
        write(name,y,-18,True)
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')

def blank(d):
    return np.zeros((samples(d),2))

def cloth(t,bright=.3):
    return air(t,(450,220,.74),(1150,520,.74),(2510,535,bright),(4780,1330,bright*.32))

def button(y,f,at,amp,pan=0):
    t=clock(.098)
    pad=body(t,[f,f*1.58,2.28*f,3.78*f],.019,.145)
    press=cloth(t,.18)*env(t,.001,.029)*(.52*exp(-t/.014)+.092*exp(-((t-.038)/.02)**2))
    mix(y,pad+press,at,amp,pan)

def page(y,delay,weight):
    # Flex of the sheet, dry fibres passing the thumb, corners arriving separately.
    t=clock(.35)
    bend=np.interp(t,[0,.05,delay,.35],[.24,.85,1,.0])
    x=cloth(t,.48)*bend*env(t,.01,.13)*(.55+.25*sin(84*t)+.14*sin(207*t))
    x+=air(t,(210,105,1),(573,154,.7))*exp(-((t-delay)/.049)**2)
    mix(y,x,0,.62,.42-t*2)
    for k in range(32):
        z=clock(u(.011,.031))
        at=u(.002,delay+.042)
        mix(y,air(z,(u(1000,4400),980,1))*env(z,.001,.008)*exp(-z/.008),
            at,u(.049,.31),u(-.4,.4))
    for at,vol in [(delay-.028,.49),(delay,1),(delay+.04,.3)]:
        z=clock(.10)
        mix(y,body(z,np.array([149,237,356,496,671,1103])*weight,.024,.32)+
            .38*cloth(z,.32)*env(z,.001,.018)*exp(-z/.025),at,vol,-.13)

def voice(t,curve,grit=.08):
    # A rounded vowel with a changing aperture, including a little air leakage.
    f=np.interp(t,np.linspace(0,t[-1],len(curve)),curve)
    f*=1+.009*sin(t*59)+.006*sin(t*103)
    phase=TAU*np.cumsum(f)/SR
    x=sin(phase)
    mouth=665+117*sin(t*17)
    for k in range(2,7):
        resonance=.57*exp(-((f*k-mouth)/260)**2)+.145*exp(-((f*k-1280)/320)**2)
        x+=(.48/k+resonance)*sin(phase*k-.35*k)
    return x+grit*air(t,(540,255,1),(1320,296,.4),(2810,834,.15))

def bubble(d,f,fall=False):
    t=clock(d)
    p=t/d
    freq=f*(1-.52*exp(-p*11)+.093*sin(p*4)) if not fall else f*(.81+.75*exp(-p*7))
    phase=TAU*np.cumsum(freq)/SR
    return (sin(phase)+.23*sin(2*phase+.1)+.08*sin(3*phase))*exp(-p*3.2)*env(t,.002,d*.38)

def effects():
    # Isolate the Foley seed from changes in the orchestration.
    global rng,u
    rng=np.random.default_rng(61925)
    u=rng.uniform
    def save(name,level,depth=.25):
        if depth: room(y,.26 if len(y)<SR else .62,depth)
        write(name,y,level)
    y=blank(.12)
    button(y,339,0,1)
    save('tap',-22.1)
    y=blank(.10)
    # The edge of the label brushes the one next to it.
    t=clock(.093)
    mix(y,body(t,[693,1192,1618],.010,-.22)*.72+
        cloth(t,.39)*env(t,.002,.044)*(.34+.18*sin(104*t))*exp(-21*t),0,.61,.13)
    save('move',-24.4,.15)
    y=blank(.25)
    # A very short stopped knock, a distinct gap, then a lower, longer one.
    for at,f,d in [(0,416,.066),(.108,278,.138)]:
        t=clock(d)
        close=env(t,.003,.49*d)
        x=body(t,[f,f*1.52,f*2.13,f*3.72],.039,.052)
        mix(y,(x*.93+.39*voice(t,[f,f*.98,f*.92],.048))*close,at,.78)
        mix(y,cloth(t,.36)*close*exp(-64*t),at,.145)
    save('nope',-16.8)
    for i,(lag,w) in enumerate([(.174,1),(.148,1.08),(.194,.95)],1):
        y=blank(.35)
        page(y,lag,w)
        save(f'page{i}',-21.5)
    for i,(lag,f) in enumerate([(.076,480),(.059,523),(.093,448)],1):
        y=blank(.35)
        button(y,246,0,.68)
        t=clock(.32)
        mix(y,cloth(t,.21)*env(t,.012,.145)*exp(-9*t),0,.39)
        t=clock(.35-lag)
        mix(y,voice(t,[f*.64,f*.89,f*1.11,f*.97,f*1.02,f*.85],.16)*
            env(t,.055,.14)*exp(-5*t),lag,.49,.09)
        save(f'poke{i}',-20.4)
    for i,(f,r) in enumerate([(183,23),(202,26.5)],1):
        y=blank(.8)
        t=clock(.8)
        throat=TAU*(r*t+.15*sin(t*12)+.03*sin(t*49))
        pulse=(.64+.36*sin(throat))**1.4
        x=voice(t,[f*.87,f,f*1.07,f*.95,f*.84,f*.72],.18)*pulse
        x+=.34*cloth(t,.13)*(.76+.24*sin(throat-.9))
        mix(y,x*env(t,.093,.29)*(.85+.15*sin(12*t)),0,1,.19*sin(6*t))
        mix(y,cloth(t,.12)*env(t,.005,.19)*exp(-6*t),0,.18,-.22)
        save(f'purr{i}',-21.2,.39)
    for i,(lag,f) in enumerate([(.114,328),(.134,375),(.101,300)],1):
        y=blank(.35)
        t=clock(.12)
        mix(y,cloth(t,.8)*env(t,.002,.051)*exp(-22*t),0,.36)
        mix(y,bubble(.072,f*2.24,True),.005,.69)
        button(y,791,.034,.96)
        t=clock(.35-lag)
        mix(y,voice(t,[f*1.22,f*.68,f*.54,f*.87,f*.83,f*.6],.075)*
            env(t,.014,.097)*exp(-7*t),lag,.82)
        mix(y,bubble(.064,f*1.39),lag+.11,.27)
        save(f'eat{i}',-19.4)
    for i,f in enumerate([pitch('C5'),pitch('E5'),pitch('G5')],1):
        y=blank(.25)
        mix(y,bubble(.109,f*1.17),0,.82)
        mix(y,comb(f,.183,.36),.022,.46,.13)
        t=clock(.098)
        mix(y,cloth(t,.63)*env(t,.001,.047)*exp(-31*t),0,.31)
        save(f'catch{i}',-21.2,.14)

    y=blank(1.4)
    # Keep the tooth phase-locked. Only the wooden case is off centre.
    mix(y,comb(523.25,1.4,1.3))
    for pan,f in [(-.55,347),(.55,384)]:
        mix(y,body(clock(.145),[f,819,1522,2746],.018),.001,.115,pan)

    save('pling',-18.7,0)
    y=blank(.9)
    for j,(at,note) in enumerate([(0,'E4'),(.083,'G4'),(.204,'C5'),(.39,'E5'),(.5,'G5')]):
        mix(y,bubble(.17,pitch(note)),at,.85-j*.07,.18*sin(j*2.6))
    mix(y,comb(pitch('G5'),.39),.501,.38,.25)
    save('granted',-18.1,.52)
    y=blank(1.4)
    button(y,274,0,.91)
    for at,note,g,pan in [(0,'C4',.61,-.24),(.046,'G4',.44,.16),(.36,'D5',.31,.25),(.56,'C5',.52,.06)]:
        mix(y,comb(pitch(note),1.37-at),at,g,pan)
    save('keep',-15.7,.76)
    y=blank(1.8)
    button(y,316,0,.76)
    button(y,237,.052,.33)
    for at,n in [(0,'E4'),(.28,'C4'),(.64,'G3')]:
        mix(y,string(pitch(n),1.42-at,.71),at,.57)
    t=clock(1.46)
    mix(y,cloth(t,.09)*env(t,.36,.86)*exp(-1.6*t),.26,.26,.17)
    save('night',-19,.52)
    y=blank(1.2)
    t=clock(.94)
    mix(y,cloth(t,.54)*env(t,.083,.48)*(.54+.16*sin(42*t)+.07*sin(t*107)),0,.42,.54-1.18*t)
    button(y,462,0,.34)
    for j,(at,n) in enumerate([(.19,'G4'),(.41,'D5'),(.57,'E5')]):
        mix(y,comb(pitch(n),1.19-at),at,.4,.28-j*.24)
    save('morning',-18.8,.52)
    y=blank(1.8)
    t=clock(.75)
    mix(y,(.59*cloth(t,.11)+.64*air(t,(221,88,1)))*env(t,.058,.46),0,.47)
    mix(y,voice(t,[168,188,310,398,372,384],.12)*env(t,.154,.32),0,.46)
    for at,n in [(.43,'G3'),(.47,'C4'),(.59,'E4'),(.86,'A4'),(.97,'G4')]:
        mix(y,string(pitch(n),1.46-at,1.06),at,.49,u(-.38,.38))
    save('grow',-14.0,.79)
    y=blank(3.2)
    t=clock(3.2)
    for side in [-1,1]:
        x=air(t,(305,154,1),(746,180,.4),(1430,430,.22))
        x*=np.interp(t,[0,.36,.83,1.08,1.59,2.56,3.2],[.044,.14,.32,.107,.26,.12,0])
        x+=air(t,(3380,1130,1))*exp(-((t-1.65)/.55)**2)*.074
        mix(y,x*env(t,.009,.69),0,1,side*.65)
    for j,note in enumerate(['C3','G3','E4','G4','D5','E5','G5']):
        at=.04+.168*j
        x=sing(pitch(note),2.84-at,True)
        z=np.arange(len(x))/SR+at
        mix(y,x*smooth(z/1.54)*smooth((3.15-z)/1.36),at,.51-.038*j,(-1)**j*(.16+.08*j))
    for j,n in enumerate(['G4','E5','D5','B4','C5','C6']):
        at=[1.12,1.28,1.5,1.68,1.92,2.04][j]
        mix(y,comb(pitch(n),3.16-at),at,.46 if j<5 else .24,.53*sin(j*1.53))
    save('form',-11.9,1.04)
    y=blank(2)
    t=clock(1.81)
    for j,(f,w) in enumerate([(318,112),(621,263),(1640,719),(3600,780)]):
        swell=exp(-((t-.45-j*.06)/(.37+j*.036))**2)
        mix(y,air(t,(f,w,1))*env(t,.029,.52)*swell,0,.63/(1+.48*j),-.56+1.2*smooth(t/1.4))
    mix(y,voice(t,[405,466,492,385,316,283,268],.32)*env(t,.225,.98),0,.32,.5*sin(2*t))
    t=clock(.73)
    mix(y,cloth(t,.19)*env(t,.12,.39)*(.7+.3*sin(25*t)),1.26,.17,-.22)
    save('wind',-16.2,.58)

if __name__=='__main__':
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    music()
    effects()
