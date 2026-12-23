#!/opt/homebrew/bin/python3
"""Bluebreak. A little orchestra of air, wood and wound metal."""
import sys, time, wave, re, json, subprocess
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
SEED = 712043
FF = '/opt/homebrew/bin/ffmpeg'
TAU = 2*np.pi
sin, exp = np.sin, np.exp

def times(d):
    return np.arange(round(d*SR), dtype=np.float32)/SR

def hz(m):
    return 440*2**((m-69)/12)

def ramp(t, d):
    return np.clip(t/d, 0, 1)

def attack(t, d):
    return sin(1.5707963*ramp(t,d))**2

def noise(t, rng, low, high):
    # A band of turbulent air, with rounded edges on both slopes.
    n = len(t)
    f = np.fft.rfftfreq(n,1/SR).astype('f')
    a = (1-exp(-(f/low)**2))*exp(-(f/high)**2)
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(n, dtype='f'))*a,n)
    return x/(x.std()+1e-8)

def place(buf, i, x, level=1., pan=0., loop=True):
    if loop:
        i %= len(buf)
    n = min(len(x), len(buf)-i)
    if n<=0:
        return
    if x.ndim==1:
        buf[i:i+n,0] += x[:n]*(level*(1-pan)**.5)
        buf[i:i+n,1] += x[:n]*(level*(1+pan)**.5)
    else:
        buf[i:i+n] += x[:n]*level
    if loop and n<len(x):
        place(buf,0,x[n:],level,pan)

def room(buf, wet, decay, circular, seed):
    # Common early reflections, independent diffuse tails. Fold the full
    # convolution, including its last partial block, around the loop.
    rng = np.random.default_rng(seed)
    src = buf.mean(axis=1)
    t = times(decay)
    block = 65536
    for channel in [0,1]:
        ir = noise(t,rng,230,4800)*.55 + noise(t,rng,150,1900)
        ir *= exp(-6*t/decay)*attack(t-.024,.029)
        ir *= .79/np.linalg.norm(ir)
        for ms,g in [(14,.27),(27,.26),(43,.22),(72,.16),(114,.12)]:
            ir[round((ms+rng.uniform(-3,3))*SR/1000)] += g
        h = np.fft.rfft(ir,2*block)
        for i in range(0,len(src),block):
            seg = src[i:i+block]
            conv = np.fft.irfft(np.fft.rfft(seg,2*block)*h)[:len(seg)+len(ir)-1]
            n = min(len(conv),len(src)-i)
            buf[i:i+n,channel] += wet*conv[:n]
            if circular and n<len(conv):
                buf[:len(conv)-n,channel] += wet*conv[n:]

# Each entry gives breath time, release, vibrato depth (in cents), partials.
wind = {
 'flute':(.037,.115,14,[1,.31,.225,.063,.044,.023]),
 'reed': (.023,.087,9,[1,.14,.51,.12,.19,.04,.067,.035,.03]),
 'horn': (.048,.142,8,[.81,.73,.52,.36,.23,.15,.12,.08,.05,.03,.02]),
 'silk': (.058,.18,17,[.87,.58,.41,.27,.31,.2,.13,.16,.1,.085,.06,.05,.045,.04]),
 'bow': (.018,.09,6,[.87,.53,.43,.28,.26,.17,.16,.13,.1,.081,.07,.058,.04]),
 'cloud':(.22,.39,6,[1,.48,.21,.15,.074,.059,.035,.02]),
}
# Body decay, overtone amplitudes, inharmonicity and pitch of the striker.
pluck = {
 'bass':(.46,[.91,.68,.38,.19,.09,.1,.06,.03],.00016,720),
 'lute':(.38,[1,.54,.27,.13,.21,.14,.04,.08,.05],.00032,2200),
 'tine':(1.11,[1,.34,.22,.13,.097,.065],.00042,1260),
 'box':(.39,[1,.15,.22,.21,.09],.0048,3800),
 'wood':(.14,[1,.09,.33,.15],.009,1430),
 'pizz':(.21,[1,.69,.19,.25,.23,.12,.08],.00056,1670)
}
@lru_cache(maxsize=750)
def instrument(v,m,art):
    rng = np.random.default_rng(SEED+100*m+art+10000*list((*wind,*pluck)).index(v))
    f = hz(m)*(1+(art-.5)*.0019)
    if v in wind:
        a,r,vib,amps = wind[v]
        t = times(3.7 if v in ('cloud','silk','horn','flute') else 2.5)
        y = np.zeros_like(t)
        ensemble = v in ('cloud','silk','bow')
        # Independent desks breathe and tune separately, even in unison.
        for dt in ([-.0049,0,.0053] if ensemble else [0]):
            mod = TAU*rng.uniform(4.65,5.65)*t+rng.uniform(0,6)
            p = TAU*f*((1+dt)*t + (.00061+.00025*art)*exp(-t/.041)
                       + vib*.000018*sin(mod)*ramp(t,.24))
            voice = np.zeros_like(y)
            for k,g in enumerate(amps,1):
                x = g*exp(-float((k*f/5100)**2))*sin(k*p+rng.uniform(-.52,.52))
                if k>2:
                    x *= (.77+.23*exp(-t/.115))*ramp(t,a*1.13)
                voice += x
            y += voice*(1+.036*sin(mod+.4))*(.53 if ensemble else 1)
        air = noise(t,rng,650,4200)
        y += air*((.043 if v=='flute' else .013)+.074*exp(-t/.043))
        y *= attack(t,a)*(.82+.22*exp(-t/.36)+.05*sin(12*t))
    else:
        d,amps,b,clack = pluck[v]
        t = times(min(3.5,d*5+.1))
        y = np.zeros_like(t)
        for k,g in enumerate(amps,1):
            part = k*(1+b*(k*k-1))**.5
            if v in ('wood','box'):
                part = ([1,2.02,3.93,6.56,8.21] if v=='box' else [1,2,3.97,9.19])[k-1]
            if part*f>14000:
                continue
            phase = TAU*f*part*(t-(.00041 if v=='bass' else .000114)*exp(-t/.011))
            y += g*sin(phase+rng.uniform(-.25,.25))*exp(-(1+.56*(k-1))*t/d)
        y += (.077+.02*art)*noise(t,rng,clack*.41,clack*1.63)*exp(-t/.009)
        y *= attack(t,.0028 if v!='tine' else .006)
    y *= attack(t[-1]-t,.035)
    return y

@lru_cache(None)
def drum(v,art):
    rng = np.random.default_rng(SEED+ord(v)*13+art)
    t = times(.96 if v=='c' else .39)
    def band(a,b):
        return noise(t,rng,a,b)
    def skin(f,d,bend):
        return sin(TAU*(f*(1+.012*art)*t-bend*exp(-t/.016)))*exp(-t/d)
    if v=='k':
        y = skin(69,.092,1.68)+.4*skin(137,.053,1.9)+.14*band(520,2200)*exp(-t/.01)
    elif v=='s':
        y = .76*skin(189,.052,.79)+.36*skin(315,.032,.43)
        y += (.5*band(860,5500)+.3*band(310,1500))*exp(-t/.061)
        y += .25*band(1100,6800)*exp(-abs(t-.018)/.013)
    elif v in 'hojc':
        d = dict(h=.026,o=.077,j=.036,c=.239)[v]
        y = (.47*band(4200,9900)+.26*band(2200,6500))*exp(-t/d)
        if v=='j':
            y *= attack(t,.023)
        else:
            for freq in (4217,5188,6225,7520,8261):
                y += .092*skin(freq,d*.78,.1)
    elif v=='r':
        y = .65*skin(461,.024,.13)+.37*skin(872,.017,.07)+.25*band(600,4100)*exp(-t/.013)
    else:
        f = {'l':113,'m':147,'u':212}[v]
        y = skin(f,.083,.92)+.46*skin(f*1.56,.066,1.2)+.2*band(310,2800)*exp(-t/.021)
    return y*attack(t,.0014)*attack(t[-1]-t,.03)

@lru_cache(None)
def clock_bell(m):
    # Hum, strike, tierce, quint and octave of a cast bell. The two axes
    # of the casting are slightly out of round and beat against one another.
    t=times(2.36)
    y=np.zeros_like(t)
    for r,g,life in [(.501,.39,.73),(1,.71,.64),(1.196,.18,.33),
                     (1.498,.32,.52),(2.014,.42,.35),(2.671,.19,.18),
                     (3.129,.12,.14),(4.026,.08,.16)]:
        y+=g*sin(TAU*hz(m)*r*t)*np.cos(3.8*r*t)*exp(-t/life)
    return y*attack(t,.004)*attack(t[-1]-t,.2)

# Notes use concert D major as the writing key. Uppercase starts in
# octave 4, lowercase in 5, comma drops an octave, n cancels a sharp.
def pitch(s):
    pc = dict(C=1,D=2,E=4,F=6,G=7,A=9,B=11)[s[0].upper()]
    return 60+pc+12*(s[0].islower()-s.count(','))+s.count('+')-s.count('n')-s.count('-')

# Close upper parts are inverted independently of the bass.
chart = {
 'D':('D','A, D F A'), 'D9':('D','A, E F A'), 'Df':('F','A, D E A'),
 'Da':('A','A, D F A'), 'D7':('D','Cn E F A'),
 'G':('G','B, D G B'), 'G9':('G','B, D F A'), 'Ga':('A','B, D G A'),
 'A':('A','A, C E A'), 'A7':('A','C E G A'), 'Ac':('C','A, C E A'),
 'As':('A','A, D E G'), 'Bm':('B','B, D F B'), 'B9':('B','C D F A'),
 'B7':('B','B, D+ F A'), 'Em':('E','B, D E G'), 'E':('E','B, E G+ B'),
 'E7':('E','B, D G+ B'), 'Eg':('G','B, D E G'),
 'Fm':('F','A, C F A'), 'Fs':('F','B, C F A,'), 'F7':('F','A,+ C E F'),
 'F':('F','A,+ C F A+'), 'C':('Cn','Cn D E G'), 'Gm':('G','B,- D G B-'),
 'Bb':('B-','B,- D Fn A'), 'Dm':('D','A, D Fn A'), 'Am':('A','Cn E G A'),
 'Fc':('Fn','A, Cn Fn A'), 'Cs':('C','B, C E G'), 'Ab':('B','A, C E A'),
 'Eb':('E-','B,- E- G B-'), 'BmA':('A','B, D F A')
}
# Eighth-note units. A dash is a rest. The final low A is the anacrusis.
themes={}
def theme(key,chords,*lines):
    ch = chords.split()
    bars = ' '.join(lines).split('|')
    assert len(ch)==len(bars),(key,len(ch),len(bars))
    for c,b in zip(ch,bars):
        assert c in chart,c
        assert sum(d for n,d in notes(b))==8,(key,b)
    themes[key]=list(zip(ch,bars))

def notes(bar):
    for token in bar.split():
        name, length = re.fullmatch('([^0-9.]+)([0-9.]+)?',token).groups()
        yield name,float(length or 1)

theme('promise','D9 Df G9 A Bm Fm Em As',
 'D2 E A3 F2 | E3 D -2 A,2 | B,2 D G3 F E | E4 -2 E F |',
 'B3 A F2 D2 | C2 E F3 A,2 | B,2 D E2 F G2 | E5 -2 A,')
theme('window','G9 A Fm Bm Em Gm D9 A7',
 'B2 A G D3 E | C3 E A3 G | F2 E C A,2 C2 | D5 - D E |',
 'G3 F E2 B,2 | D3 E G2 B-2 | A4 F2 E D | C2 E2 -3 A,')
theme('rain','D G9 Df A7 B9 Em Ga D',
 'D E F2 A2 - F | G2 B, D -2 A, B, | D E F A - F3 | E3 C A,2 - A, |',
 'B,2 D F2 A B2 | G2 E - B, D E G | F E D2 C E3 | D5 -2 A,')
theme('boats','G9 A7 D B7 Em A Fm Bm',
 'B, D G2 - B A G | A3 E C2 - A, | D2 E A2 F D2 | F D+ B,2 -2 F2 |',
 'G2 B2 e2 - B | A2 C E - G F E | C2 F A3 E F | D4 - D E F')
theme('mist','C G D9 D7 G Gm Da A7',
 'G4 E3 D | B,3 D G2 -2 | A3 F E2 D2 | Cn4 -2 B, Cn |',
 'D2 G2 B3 A | B-3 G D2 -2 | F2 A2 d2 A F | E4 -2 E A')
theme('rainHigh','D9 G9 Df A Bm E7 Ga A7',
 'd2 e f3 e d | B2 G D - G A B | A3 F D E F A | E4 - C E A |',
 'B2 d2 f2 e d | B G+ E2 -2 B2 | A3 G F E D2 | E2 C A,2 -2 A,')
theme('sail','D9 Ac Bm G Df E7 Ga A',
 'D2 E A3 F2 | E2 A3 G E2 | F4 B3 A | G2 D3 - E F |',
 'A3 F d3 A | B2 G+ E2 D B,2 | D E F G A2 B2 | A5 -2 A,')
theme('ridge','Bm G D A G9 Fm Em A7',
 'B,2 F2 B3 A | G2 D2 - D E G | F2 A2 d3 F | E5 - F G |',
 'B2 A G D2 B, D | C3 E F2 A2 | G3 F E D B,2 | C2 E A3 E F')
theme('ice','Em Bm C G Em Df G9 A7',
 'e4 B G E2 | F3 D B,2 -2 | E2 G2 Cn3 D | B,4 - B, D G |',
 'B3 A G2 E G | A3 F D2 -2 | B, D G A B3 d | e4 -2 A2')
theme('summit','D9 Ac Bm G9 Em Df C Ga',
 'd3 A F2 A d | e2 A3 e d A | B4 f2 e d | B3 G - E F A |',
 'G3 B e2 B G | F2 A3 d3 | e2 d Cn2 E G2 | A5 -2 A,')
theme('heat','Bm BmA G9 F7 Em Bm Cs F7',
 'B,2 - D F2 E D | - C D2 A,2 - C | B, D - F A2 G2 | F3 C A,+2 - F, |',
 'G, B, D2 - E2 D | F2 D B,2 - F,2 | G,2 C2 E G - E | F3 A,+ C2 - F,')
theme('pursuit','Bm G E7 F7 Bm A G F7',
 'B,2 C F3 D2 | G2 D - B, D F G | G+3 E D2 B,2 | C3 A,+ -2 C F |',
 'B2 A B d2 B A | E2 A2 - E F A | B G D2 - B,2 D | C2 E F3 - A,+')
theme('neon','Em A7 D9 B7 Em C Fs F7',
 'E3 B G2 E2 | C2 E A3 G E | F4 A3 F | D+3 B, -2 D+ F |',
 'G B e3 B A G | E3 D Cn2 E2 | F4 B,2 C D | C3 A,+ -2 F,2')
theme('flash','Bm D7 G E7 Em Bm G F7',
 'd2 - B f2 e d | A3 F Cn2 D F | G2 B - d3 B | G+ B - D E3 G+ |',
 'B2 G E2 - D E | F2 B, D - F A B | d3 B A G D2 | C3 F -2 A,+2')
theme('squall','Dm Bb Fc C Gm Dm Bb As',
 'D2 E A3 Fn2 | D3 Fn B-2 A G | A2 Fn Cn2 - D Fn | G4 E2 Cn2 |',
 'D2 G B-3 A G | Fn3 E D2 A,2 | B,- D Fn2 A2 B-2 | A4 -2 A,2')
theme('climb','Bm G Em F7 Bm A E7 Ga',
 'D3 F B2 A F | G2 D B,2 D G2 | B3 G e3 B | A+4 F2 E C |',
 'D F B2 d2 c B | C2 E A2 B A E | G+3 B e2 D2 | G2 A B3 - A,')
theme('tower','G9 A Bm D7 G Gm Df A7',
 'B4 d2 B G | A3 E C2 E2 | F3 B A F D2 | Cn2 D F3 - A |',
 'B2 d2 g2 f d | B-3 G D2 G2 | A2 F A d2 A F | E4 -2 E A')
theme('engine','Em Bm G F7 Em C Bm F7',
 'E B, E2 G2 - E | F D B,2 -2 D F | G B D2 G B D2 | A,+2 C F3 - F |',
 'G E B,2 D E G2 | Cn2 G2 E3 D | F B, D F B2 A F | E2 C A,+3 - F,')
theme('bell','Bm G D F7 Bm C Em F7',
 'B,3 F B3 A | G3 D B,2 D2 | A, D F A d3 A | A+4 - F E C |',
 'D3 F B2 d2 | e2 Cn E G3 E | B2 G2 E G B2 | A+3 F C2 - F,')
theme('pendulum','G A Fm Bm G E7 Ga A7',
 'G2 D G B2 A G | E2 C E A2 B A | F2 C F A2 G F | D2 B, D F3 B, |',
 'G2 B2 d2 B G | E3 B, G+2 B2 | A G F E D2 B,2 | C2 E2 A3 A,')
theme('brass','D9 A Bm G Em Bm G F7',
 'D2 E A3 F2 | E3 A e3 d | B2 F2 B2 d2 | B3 G -2 D2 |',
 'E2 G B3 G E | F3 D B,2 D F | G2 B2 d3 B | A+4 F2 E C')
theme('midnight','Bm G D F7 Em Bm G F7',
 'B,2 C F3 D2 | B3 G D2 F G | A2 d2 f3 e | c3 A+ F2 E C |',
 'E G B e2 B A G | F3 D B,2 D F | G B d e d2 B G | F2 A+ c2 A+ F2')
theme('home','D9 A G9 Df Em Gm D9 As',
 'D2 E A3 F2 | E4 -2 A,2 | B,2 D G3 F E | D5 - A, D |',
 'E3 D B,2 E2 | G3 B- A2 G2 | F2 E D4 - | -4 E2 A,2')

# The machines turn in three. The second voice enters across the bar line.
def waltz(key,chords,lines):
    bars=lines.split('|')
    assert len(bars)==len(chords.split())
    assert all(sum(d for n,d in notes(b))==6 for b in bars)
    themes[key]=list(zip(chords.split(),bars))
waltz('iris','Bm Bm G F7 Em Bm Cs F7',
      'B, D F2 - F | B2 A F D2 | G2 D B, D G | F3 - C2 | E G B2 G E | D3 B, D2 | C E G2 E2 | F3 A,+ - F,')
waltz('petals','Bm A G D Em Bm G F7',
      'B,2 D F2 B | A3 E F A | B2 G D B, A, | D E A2 F2 | E2 G B2 e | d3 B A F | G2 D2 B,2 | C E F2 - F,')
waltz('orbit','G A D B7 Em C Fs F7',
      'G3 B A G | E2 C E A2 | F3 D A,2 | B, D+ F2 - F | G3 B e2 | Cn2 E2 G2 | B2 F2 D2 | C3 A,+ - F,')
waltz('gear','Bm C G F7','B,2 - F, B, D | Cn2 - G, Cn E | D2 G2 B2 | A+3 F E C')
theme('clock','Bm Cs G F7',
      'B,2 - F, B,2 D F | C2 - G, C2 E G | D2 G2 B3 A | A+2 F C2 - F,2')
theme('up','Bm G E7 A7','B,2 D2 F2 B2 | G3 A B2 d2 | e3 B G+ E D2 | C2 E G A2 - A,')
theme('lift','Ga A7','-4 B, D G2 | A3 E C2 - A,')
theme('tail','G9 Df Em A7','B2 A G2 D F G | A4 -2 D F | G2 B E3 D2 | C2 E2 -3 A,')
theme('turn','G F7 Bm','D2 G B3 G D | C3 F A+2 C2 | B,4 -3 F,')
theme('landing','G Df Em A7 G Gm D9 D9',
      'B,2 D G2 A B2 | A4 F2 - D | E2 G B3 A G | E5 - E F | G2 D B,2 - D G | B-3 G E2 D2 | D6 -2 | -6 A,2')

# (tempo, meter, transposition, sections). Each part gets its own bowing,
# drum pattern and density. A stanza may be reprised by different players.
scores={
 'title':(120,4,0,'promise:flute:1 window:silk:2 promise:horn:3'),
 'sky1':(128,4,0,'rain:reed:3 boats:flute:3 rain:lute:2 mist:horn:1 boats:reed:3 rainHigh:flute:4'),
 'sky2':(144,4,5,'lift:lute:2 sail:silk:3 ridge:horn:4 sail:flute:2 ice:tine:1 ridge:silk:3 summit:horn:4 tail:flute:2'),
 'sky3':(136,4,0,'heat:lute:2 pursuit:reed:3 neon:flute:3 heat:reed:2 flash:silk:4 pursuit:horn:4 turn:tine:2'),
 'sky4':(150,4,0,'squall:horn:3 climb:silk:3 tower:flute:4 squall:reed:2 up:horn:3 promise:horn:4 window:silk:3 tower:horn:4'),
 'boss':(150,3,0,'gear:wood:3 iris:reed:3 petals:horn:4 iris:lute:2 orbit:flute:2 petals:silk:4 orbit:horn:3 iris:reed:4'),
 'last':(160,4,0,'clock:horn:3 engine:reed:4 bell:silk:4 pendulum:flute:3 engine:lute:2 brass:horn:4 bell:horn:4 midnight:silk:4'),
 'blue':(96,4,0,'home:tine:1 landing:flute:1')
}

def plan(name):
    bpm,meter,tr,parts = scores[name]
    seq=[]
    for j,s in enumerate(parts.split()):
        theme_id,lead,force=s.split(':')
        stanza=themes[theme_id]
        for k,(c,b) in enumerate(stanza):
            seq.append((c,b,lead,int(force),j,k,len(stanza)-k))
    return seq,bpm,meter,tr

def music(name):
    seq,bpm,meter,tr = plan(name)
    beat = 60/bpm
    duration = len(seq)*meter*beat
    buf = np.zeros((round(SR*duration),2),'f')
    rng = np.random.default_rng(SEED+list(scores).index(name))
    soft = name in ('title','blue')
    clock = name in ('last','boss')
    hot = name in ('sky3','last')
    # Play into the long line, pulling back before each new stanza. This
    # affects the players, leaving the existing resonance to trail off.
    dynamics=[0,.735,.865,1.,1.115]
    def note(v,m,start,d,g,pan=0,lag=.007):
        art = int(rng.integers(2))
        m += tr
        x = instrument(v,m,art)
        rel = wind[v][1] if v in wind else min(.18,.047+d*beat*.09)
        end = round(d*beat*SR)
        n = min(len(x),end+round(SR*rel))
        x = x[:n].copy()
        if n>end:
            x[end:] *= attack(np.linspace(1,0,n-end,dtype='f'),1)
        # A small scoop into the note has to begin ahead of the beat.
        pre = wind[v][0]*.45 if v in wind else 0
        i = round(SR*(start*beat-pre+rng.uniform(-lag,lag)))
        place(buf,i,x,g*expression*rng.uniform(.94,1.05)*min(1.14,2**((71-m)*.019)),pan)
    def perc(v,start,g,pan=0):
        i = round(SR*(start*beat+rng.uniform(-.004,.004)))
        place(buf,i,drum(v,int(rng.integers(3))),g*expression*rng.uniform(.91,1.06),pan)
    for i,(c,b,lead,f,j,k,left) in enumerate(seq):
        t = i*meter
        root,voicing = chart[c]
        ch = list(map(pitch,voicing.split()))
        bass = 36+(pitch(root)%12)
        nxt = 36+pitch(chart[seq[(i+1)%len(seq)][0]][0])%12
        if bass+tr>48: bass-=12
        if nxt+tr>48: nxt-=12
        cut = left==1
        expression=dynamics[f]*[1,.95,1.005,.946,1.02,1.072,1.12,.94][k]
        exposed=(name=='last' and j==4) or (name=='boss' and j==3)
        if exposed:
            expression*=.763+.031*k
        if name=='last' and j in (0,2,5,7) and k in (0,4):
            place(buf,round(t*beat*SR),clock_bell(bass+12),.29,.26 if k else -.26)
        if name=='blue':
            expression*=1.07 if j==0 else (1.21-.061*k)
        if cut and seq[(i+1)%len(seq)][3]<f:
            expression*=.89
        sw = .046 if name=='sky1' else .018 if name=='sky3' else 0
        # Sing the upper part in breaths, lengthening the ends of phrases.
        pos=0
        for n,d in notes(b):
            if n!='-':
                m=pitch(n)
                when=t+pos/2+sw*(pos%2)
                length=d*.5*(.77+.08*sin(i+pos) if d==1 else .965 if not cut else .88)
                # Off-beat entries pull the line ahead of the accompaniment.
                if k%2 and pos==0 and j%2 and not soft:
                    when-=.125
                    length+=.125
                if pos==0 and d>=2 and k in (2,6) and lead in ('flute','reed'):
                    grace=next((a for a in (m-1,m-2) if (a%12) in (1,2,4,6,7,9,11)),m-2)
                    note(lead,grace,when-.142,.103,.19,-.08)
                accent=(1 if pos%2==0 else .87)*(.96+.09*(d>=3))
                g={'lute':.59,'tine':.43,'flute':.38,'horn':.305,
                   'reed':.338,'silk':.338,'wood':.56}[lead]
                note(lead,m,when,length,g*accent*(1.13 if f<=2 else 1), -.08 if j%2 else .10)
                if f==4 or lead in ('lute','wood'):
                    v = 'bow' if lead in ('lute','wood') else 'flute' if lead!='flute' else 'silk'
                    note(v,m-12 if m>=71 else m,when+.012,length,.162*accent,-.2)
                if (soft or name=='sky2' or f==4) and (pos==0 or d>=3):
                    note('box',m+12,when+.016,.82,.092*accent,.34)
            pos+=d
        # Sustain and a quiet moving inner part in the gaps in the tune.
        if f>=3 or soft or name in ('sky2','sky4') or (j%2 and f==1):
            for u,index in enumerate([0,1,3]):
                m=ch[index]
                note('cloud',m,t,meter-.09,(.082 if f>=3 else .066),[-.56,.26,.55][u])
        if k%2 or f==1:
            a1,a2 = (1,2) if k%4!=3 else (3,2)
            note('silk' if soft else 'horn',ch[a1]-12,t+.5,meter-1.55,.107,-.37)
            note('silk' if soft else 'horn',ch[a2]-12,t+meter-1,.92,.118,-.34)
        # The propeller pulse changes hands between the playspaces.
        if exposed:
            # For eight bars only the escapement and the plucked strings
            # keep the machine running. Add teeth back one by one.
            for p,u in enumerate([0,2,1,3,0,3,1,2][:meter*2]):
                if k<4 and p%3==1: continue
                note('tine' if p%2 else 'pizz',ch[u],t+p*.5,.55,.144,(-1)**p*.56)
        elif soft or f==1:
            pattern=[0,2,3,1,2,3,2,1] if k%2 else [0,1,2,3,1,2,3,2]
            for p,index in enumerate(pattern[:meter*2]):
                if (name=='blue' and p in (1,5,7)) or (cut and p>4): continue
                note('lute' if name!='blue' else 'tine',ch[index],t+p*.5,.84,.145 if not p%3 else .107, -.46+p*.094)
        elif meter==3:
            for p in [0,1.5,2,2.5]:
                note('pizz',ch[int(2*p)%4]-12,t+p,.34,.189,-.38)
            for p in (1,2):
                for m in ch[1:]:
                    note('bow',m,t+p,.23,.103 if p==1 else .076,.48)
        elif hot or name=='sky4':
            for p in range(8):
                index=([0,2,1,3,2,1,0,2] if k%2 else [0,1,2,0,3,2,1,2])[p]
                if cut and p>=6: continue
                note('bow' if name!='sky3' else 'lute',ch[index]-12,t+.5*p,.33,.176 if p in (0,3,6) else .124,-.44)
            for p in ([.75,2.5,3.25] if hot else [.5,1.5,3]):
                for m in ch[1:]:
                    note('tine' if name=='sky3' else 'pizz',m,t+p,.31,.088,.49)
        else:
            for p in ([.5,1.5,2.75,3.5] if k%2==0 else [.5,1.75,2.5]):
                for u,m in enumerate(ch[1:]):
                    note('lute' if name=='sky1' else 'pizz',m,t+p+sw+.017*u,.31,.129,-.45)
            for p,index in enumerate(([0,1,3,2] if k%2 else [2,1,0,3])):
                if name=='sky1' and p in [1,3] and k%2: continue
                note('wood' if name=='sky1' else 'tine',ch[index]+(12 if p==3 else 0),t+p,.5,.124,.46)
        # A bell that answers on the far side of the stage.
        if k%4 in (1,3) and not cut and name!='blue':
            for p,u in enumerate([1,3,2]):
                note('box' if not hot else 'wood',ch[u]+12,t+meter-1.5+.5*p,.56,.103-.018*p,.55)
        # Distant responses to held notes. The tuned drops in the harbour
        # become a descending cascade in the pass, then the ticking of a clock.
        if name=='sky1' and k in (0,2,6):
            for p,u in enumerate([1,2,3]):
                note('box',ch[u]+12,t+2.5+p*.25,.47,.103-.013*p,.57-.54*p)
        if name=='sky2' and (j==4 or k in (1,5)):
            for p,u in enumerate([3,1,2,0]):
                note('box',ch[u]+12,t+1.75+.5*p,.87,.112-.013*p,.6-.33*p)
        if clock and not cut:
            for p in range(meter):
                note('wood',ch[2 if p%2 else 0]+12,t+p+.5,.18,.078,(-1)**p*.55)
        if meter==3 and j in (2,6) and k%2==1:
            for p,u in enumerate([0,1,2,3,2,1]):
                note('lute',ch[u]+12,t+1.5+p*.25,.26,.114-.009*p,.66-.25*p)
        if name in ('title','blue','sky4','last') and k in (1,3,5,7) and not cut:
            # A second player finishes the thought in contrary motion.
            for p,u in enumerate(([3,2,1] if k%4==1 else [0,1,2])):
                note('reed' if soft else 'silk',ch[u],t+2.25+p*.5,.46,.127,-.53)
        # Bass and approaches. The first inversion and suspended chords
        # borrow the fifth from their upper structure.
        fifth = bass+7
        if c in ('Ac','Df','Da','Ga','Eg','Ab','BmA','Cs'):
            fifth = min([m-12 for m in ch],key=lambda m:abs(m-bass-7))
        approach=nxt-1 if nxt>bass else nxt+1
        if f==1 or name=='blue' or exposed:
            bp=[(0,bass,1.8),(2,fifth,1.4)] if meter==4 else [(0,bass,2.2)]
        elif meter==3:
            bp=[(0,bass,.91),(1.5,fifth,.32),(2,bass+12,.38)]
        elif hot:
            bp=[(0,bass,.69),(.75,bass+12,.29),(1.5,fifth,.48),(2.5,bass,.54),(3.25,fifth,.27)]
        elif name=='sky2' or name=='sky4':
            bp=[(0,bass,.74),(1,fifth,.37),(1.5,bass+12,.37),(2,bass,.8),(3,fifth,.38)]
        else:
            bp=[(0,bass,1.07),(1.5,bass+12,.31),(2,fifth,.74),(3,bass,.4)]
        if k%2 and f>=2:
            bp.append((meter-.5,approach,.35))
        for p,m,d in bp:
            note('bass',m,t+p,d,(.352 if p==0 else .278)*(.84 if soft else 1),.015,.004)
        if name=='blue': continue
        if exposed and k<5:
            for p in (0,1.5):
                perc('r',t+p,.151,.33 if p else -.33)
            continue
        if k==0 and (f>=3 or j>0):
            perc('c',t,.112,-.33)
        if f==1:
            for p in range(meter):
                perc('j',t+p+.5,.055,.37)
            if soft or k<4: continue
        kicks = [0,1.5] if meter==3 else [0,1.5,2.5] if hot else [0,2]
        if name=='last' and j in (0,5,7): kicks=[0,1.5,3]
        if f>=3 and meter==4 and not hot: kicks.append(3.5 if k%2 else 1.5)
        for p in kicks:
            if p==0 or f>=2: perc('k',t+p,.47 if p==0 else .38)
        for p in ([1] if meter==3 else [1,3]):
            if f>=2 and not (cut and p==3):
                perc('r' if f==2 or name=='sky1' and k%2 else 's',t+p+.012,.258,.14)
        if f>=2:
            for p in range(2*meter):
                v='o' if p==meter*2-1 and k%2 else 'j' if p%2 else 'h'
                perc(v,t+.5*p+sw*(p%2),.096 if p%2 else .061,.32)
                if clock and p in (0,3,5):
                    perc('r',t+.5*p,.143 if p==0 else .094,-.46)
                if (f==4 or hot) and p in (1,4,7):
                    perc('j',t+.5*p+.25,.062,-.44)
        if cut or (k%4==3 and f>=3):
            for p,v in enumerate('suml' if cut else 'rs'):
                perc(v,t+meter-1+p*.25,.152+p*.034,-.4+p*.26)
        if cut and seq[(i+1)%len(seq)][3]>=3:
            a=times(beat*1.94)
            air=noise(a,rng,1800,5800)*ramp(a,a[-1])**2*attack(a[-1]-a,.038)
            place(buf,round(SR*beat*(t+meter-1.94)),air,.086,.4)
    room(buf,.245 if soft else .18,1.37 if soft else .95,True,SEED+7)
    return buf,dict(bpm=bpm,beats_per_bar=meter,bars=len(seq),seconds=duration)

# duration, number of takes, level of the strongest 60 ms (stereo dB)
effects={
 'tap':(.1,1,-23),'shot':(.06,4,-27.5),'hit':(.06,4,-30.5),'pop':(.3,4,-21),
 'crash':(.8,2,-17),'spray':(.18,3,-21.5),'graze':(.07,3,-28.5),'sun':(.09,3,-26),
 'power':(.5,1,-19),'gift':(.9,1,-18),'bomb':(1.6,1,-17),'ouch':(.9,1,-16),
 'warn':(1.8,1,-13.4),'shift':(.7,1,-17),'fall':(2.4,1,-16.5),'clear':(5,1,-16),
 'over':(3,1,-19)
}

def effect(key,take,duration,db):
    buf=np.zeros((round(duration*SR),2),'f')
    rng=np.random.default_rng(SEED+800*list(effects).index(key)+take)
    u=rng.uniform
    variant=[1.,.953,1.059,.982][take]
    def add(at,x,g,p=0):
        place(buf,round(at*SR),x,g,p,False)
    def puff(at,d,g,lo,hi,rise=.002,p=0,fall=4.):
        t=times(d)
        add(at,noise(t,rng,lo,hi)*attack(t,rise)*exp(-fall*t/d)*attack(t[-1]-t,min(.03,d*.19)),g,p)
    def ring(at,f,d,g,p=0,bend=0,tau=.03,material='tin',rise=.0015):
        # Freely decaying shell modes. A chirped fundamental models the
        # pressure drop inside a hollow object or a spring under tension.
        t=times(d)
        phase=TAU*f*(t-bend*tau*exp(-t/tau))
        modes={
         'tin':[(1,1),(1.47,.56),(2.32,.41),(3.81,.29),(5.06,.17)],
         'glass':[(1,1),(2.002,.23),(3.02,.19),(4.87,.16),(6.96,.09)],
         'drum':[(1,1),(1.93,.58),(2.44,.21),(3.03,.24)],
         'wood':[(1,1),(2.01,.24),(3.94,.49),(5.51,.1)],
         'pipe':[(1,1),(2,.45),(3,.41),(4,.25),(5,.18),(6,.09)]
        }
        x=np.zeros_like(t)
        for ratio,a in modes[material]:
            if f*ratio*(1+max(0,bend))<13000:
                x+=a*sin(phase*ratio+u(-.3,.3))*exp(-(4+ratio*.79)*t/d)
        add(at,x*attack(t,rise)*attack(t[-1]-t,.009),g,p)
    def sweep(at,d,frequencies,g,rise,release,p=0,spread=0,rough=0):
        t=times(d)
        curve=np.interp(t,np.linspace(0,d,len(frequencies)),frequencies)
        phi=TAU*np.cumsum(curve*(1+rough*sin(87*t)))/SR
        y=(sin(phi)+.36*sin(2*phi)+.135*sin(3*phi))*attack(t,rise)*attack(t[-1]-t,release)
        add(at,y,g,p+spread*(2*t/d-1))
    def play(at,v,m,d,g,p=0):
        x=instrument(v,m,take%2)[:round(d*SR)].copy()
        x*=attack(np.arange(len(x)-1,-1,-1,dtype='f')/SR,min(d*.38,.24))
        add(at,x,g,p)
    def burst(at,g,scale,p):
        ring(at,94*scale,.54,g,p,2.5,.022,'drum')
        puff(at,.61,.59*g,76,774,.004,p)
        puff(at,.23,.28*g,680,4390,.003,p,5.7)
        ring(at+.017,254*scale,.23,.36*g,p,.45,.03)
        # Buckling plates above the rumble survive small speakers.
        ring(at+.034,456*scale,.37,.313*g,-p,.33,.054,'tin',.006)
        ring(at+.083,744*scale,.243,.197*g,p,.16,.034,'tin',.003)
        puff(at+.032,.293,.28*g,631,2800,.021,-p)
        for i in range(7):
            a=at+u(.04,.32)
            ring(a,u(350,1380)*scale,u(.068,.22),u(.037,.119)*g,u(-.8,.8),u(.01,.23))
            puff(a,.074,.063*g,720,3620,.001,u(-.7,.7))
    if key=='tap':
        ring(0,637,.092,.68,.08,.21,.006,'wood')
        ring(.011,998,.082,.34,-.18,-.032,.01,'glass')
        puff(0,.03,.18,870,3140)
    elif key=='shot':
        puff(0,.058,.69,342,1630,.002,0,3.25)
        ring(0,247*variant,.055,.53,0,.85,.009,'drum',.0028)
        puff(.004,.049,.21,1040,2950,.004,u(-.3,.3))
    elif key=='hit':
        ring(0,882*variant,.055,.55,u(-.16,.16),.063,.004)
        puff(0,.038,.34,1300,3720,.0016)
        ring(.006,577*variant,.051,.29,.16,.09,.007,'wood')
        # Round off the very short crest of the striker before levelling.
        buf[:]=.48*np.tanh(buf/.48)
    elif key=='pop':
        ring(0,175*variant,.23,.78,0,1.26,.021,'drum')
        puff(0,.18,.51,315,2400)
        ring(.012,510*variant,.126,.4,-.3,.38,.014,'wood')
        for i in range(4):
            a=.035+i*.04+u(-.009,.009)
            ring(a,u(670,1150),u(.078,.126),.218-.04*i,(-1)**i*.48,u(.03,.22))
            puff(a,.044,.116,980,3670,.001,u(-.65,.65))
    elif key=='crash':
        burst(0,1.,variant,.14)
        burst(.132+.046*take,.71,.72,-.29)
        puff(.238,.53,.27,142,1372,.035,.37)
    elif key=='spray':
        # Three bronze reeds bloom outward and scatter into air.
        for i in range(3):
            f=(416+89*i)*variant
            sweep(i*.016,.135,[f*.76,f,f*1.58],.31,.023,.097,(i-1)*.44)
        puff(0,.17,.46,650,2900,.009,0,3)
        puff(.024,.11,.21,1720,4540,.028,-.42)
    elif key=='graze':
        s=1 if take%2 else -1
        sweep(0,.068,np.array([2260,1930,1150,841])*variant,.21,.018,.044,0,.78*s)
        puff(0,.067,.31,1930,4810,.018,-.4*s,1.45)
        puff(.014,.054,.34,1190,3740,.011,.52*s,2)
    elif key=='sun':
        f=hz([81,83,86][take])
        ring(0,f,.11,.67,0,-.092,.006,'glass',.0035)
        ring(.014+.002*take,f*1.501,.074,.29,.24,-.027,.003,'glass')
        puff(0,.026,.085,820,2700,.001,-.17)
    elif key in ('gift','power'):
        big=key=='gift'
        tune=[69,74,76,81,78,86] if big else [62,69,74,78]
        rhythm=[0,.096,.158,.24,.35,.42] if big else [0,.053,.12,.185]
        for j,(a,m) in enumerate(zip(rhythm,tune)):
            play(a,'box' if big else 'lute',m,.46,.56,(-1)**j*.29)
            play(a,'pizz',m-12,.32,.4)
        for m in [62,69,78]:
            play(rhythm[-1],'tine',m,.53,.24)
        sweep(0,rhythm[-1]+.13,[206,380,587],.19,.046,.139)
        puff(0,.19,.14,500,2600)
    elif key=='bomb':
        ring(0,296,.32,.64,0,1.64,.016,'wood')
        ring(.012,116,1.37,.53,0,.92,.112,'drum',.03)
        for p in [-.74,.74]:
            puff(0,1.48,.55,107,890,.145,p,3.3)
            puff(.085,1.35,.29,520,2350,.306,p,3.1)
            puff(.18,1.397,.163,1860,6390,.4,p,3.4)
        for i,m in enumerate([50,57,64,69,74,78,83]):
            play(.066+i*.061,'cloud',m,1.4-i*.052,.147,.6*sin(i*2.2))
            ring(.16+i*.071,hz(m+12),.773,.092,(-1)**i*.54,-.24,.071,'glass',.037)
    elif key=='ouch':
        puff(0,.24,.5,420,3270)
        ring(0,335,.26,.67,0,.74,.014)
        sweep(.024,.69,[723,576,559,406,259,195],.47,.018,.28,0,.25,.022)
        sweep(.064,.72,[460,429,378,241,153,104],.25,.03,.4,0,-.3,.049)
        puff(.19,.66,.17,165,1370,.069)
        ring(.475,166,.38,.36,.22,.51,.041,'wood')
    elif key=='warn':
        # Two slow strokes of the Office's great escapement.
        for j,(a,m) in enumerate([(0,40),(.73,35)]):
            ring(a,hz(m),1.35,.413,0,.21,.035,'pipe')
            ring(a,hz(m+24),1.02,.48,.22-.44*j,.016,.14,'tin',.007)
            ring(a+.012,hz(m+31),1.12,.40,-.22+.44*j,.025,.1,'glass',.013)
            add(a,clock_bell(m+24),.3,-.17)
            # The striker sets the higher modes in motion before the
            # weight of the second stroke arrives.
            if not j:
                add(.022,clock_bell(m+31),.63,.18)
                play(.062,'horn',m+31,.612,.393,-.12)
                ring(.006,hz(m+36),.832,.32,.13,.032,.04,'glass',.011)
            puff(a,.45,.233,175,1680,.006)
            for p in [-.44,.44]:
                play(a+.058,'horn',m+12,1.02,.222,p)
                play(a+.046,'reed',m+24,.81,.147,p)
                play(a+.11,'cloud',m+19,1.13,.16,-p)
        puff(0,1.74,.265,104,659,.47,0,2.45)
        for j in range(13):
            ring(.133*j,174,.122,.109+.012*j,(-1)**j*.4,.29,.021,'drum')
    elif key=='shift':
        for j in range(5):
            a=.045*j
            ring(a,331+59*j,.19,.44,.55-.23*j,.23,.01)
            puff(a,.13,.27,650,3700,.001)
        burst(.212,.873,1.26,.14)
        sweep(.25,.36,[195,294,440,440],.29,.073,.084)
    elif key=='fall':
        burst(0,.83,1.19,-.19)
        sweep(.062,1.59,[518,482,396,342,208,151,83],.237,.062,.36,0,.52,.081)
        a=0
        for j in range(18):
            a+=.035*1.097**j
            ring(a,692-26*j,.16+.011*j,.268,(-1)**j*.54,.18,.016)
            puff(a,.121,.163,357,2640,.001,.5*sin(j))
        burst(1.44,1,.84,.23)
        burst(1.683,.833,.623,-.32)
        puff(1.596,.79,.35,133,866,.087)
        for i in range(9):
            ring(1.87+.042*i,u(660,1600),.184,.143-i*.012,u(-.78,.78))
    elif key=='clear':
        # The title pickup finally resolves, in full daylight.
        puff(0,1.92,.36,370,2810,.174,0,3.8)
        for a,m,d in [(0,69,.24),(.24,74,.42),(.67,76,.19),(.88,81,.64),(1.51,78,.42),
                      (1.95,79,.21),(2.17,81,.23),(2.42,86,1.83)]:
            play(a,'horn',m-12,d,.37,-.17)
            play(a,'flute',m,d,.341,.16)
            play(a,'box',m,.81,.28)
        for a,ms,d in [(0,[43,55,59,62,69],.867),(.87,[42,57,62,66,69],1.04),
                       (1.93,[45,55,61,64,69],.486),(2.42,[38,57,62,66,76],2.44)]:
            add(a,drum('k',0),.37)
            for j,m in enumerate(ms):
                play(a,'silk' if j else 'bass',m,d,.186,.29*(j-2))
                play(a+.024*j,'tine',m+12,d,.133,-.29*(j-2))
        add(2.42,drum('c',0),.218)
        for j,m in enumerate([62,69,74,76,78,81,86,90]):
            play(2.44+j*.103,'box',m,1.4,.179,.56*sin(j*1.5))
    elif key=='over':
        for a,m,d in [(0,69,.52),(.5,66,.4),(.9,64,.44),(1.4,62,1.4)]:
            play(a,'tine',m,d+.2,.5,-.23)
            play(a,'reed',m,d,.31,.18)
        for j,m in enumerate([47,54,59,62,69]):
            play(.05*j,'cloud',m,1.42,.17,.26*(j-2))
            play(1.39+.047*j,'tine',[43,55,59,66,69][j],1.39,.23,.26*(2-j))
        puff(0,1.3,.176,190,1920,.082)
    if duration>=.3:
        room(buf,.24 if key in ('over','clear','gift','bomb','warn') else .116,min(1.34,duration*.76),False,SEED)
    t=times(duration)
    buf*= (attack(t,.00096)*attack(t[-1]-t,min(duration*.14,.22)))[:,None]
    power=np.cumsum(np.sum(buf**2,axis=1),dtype='d')
    n=round(.06*SR)
    level=max(power[n-1],(power[n:]-power[:-n]).max(initial=0))/n
    return buf*(10**(db/20)/float(level**.5))

def mastering(x):
    # Read the integrated gated measurement, then leave room for overlap
    # with playback effects. A smooth linked gain curve catches rare peaks.
    p=subprocess.run([FF,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2',
                      '-i','pipe:0','-af','ebur128=framelog=verbose','-f','null','-'],
                      input=x.tobytes(),stderr=subprocess.PIPE,check=True)
    lu=float(re.findall(r'I:\s+([-0-9.]+) LUFS',p.stderr.decode())[-1])
    x*=10**((-18-lu)/20)
    return x

def save(path,x):
    if np.abs(x).max()>.733:
        # Look ahead 5 ms with a 46 ms recovery, and join both loop ends.
        n=220
        peaks=np.maximum.reduceat(np.max(abs(x),axis=1),np.arange(0,len(x),n))
        gain=np.minimum(1,.733/(peaks+1e-6))
        env=np.minimum(gain,np.roll(gain,-1))
        for i in range(1,10):
            env=np.minimum(env,np.roll(gain,i)+(i-1)*.096)
        x*=np.interp(np.arange(len(x)),np.arange(len(env)+1)*n,np.r_[env,env[0]])[:,None]
    with wave.open(str(path),'wb') as dest:
        dest.setparams((2,2,SR,len(x),'NONE',''))
        dest.writeframes(np.rint(x*32767).astype('<i2').tobytes())

def main(dest):
    start=time.monotonic()
    dest.mkdir(parents=True,exist_ok=True)
    info={}
    for name in scores:
        x,info[name]=music(name)
        save(dest/(name+'.wav'),mastering(x))
        print(name,info[name],flush=True)
    (dest/'music.json').write_text(json.dumps(info,indent=2)+'\n')
    for name,(d,count,db) in effects.items():
        for take in range(count):
            suffix=str(take+1) if count>1 else ''
            save(dest/(name+suffix+'.wav'),effect(name,take,d,db))
    print('Render took %.2f seconds'%(time.monotonic()-start))

if __name__=='__main__':
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'out'))
