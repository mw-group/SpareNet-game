#!/opt/homebrew/bin/python3
"""Render More or Less a Cat. All oscillators, noises and room responses are local."""
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import sys
import wave
import numpy as np

SR = 44100
FF = '/opt/homebrew/bin/ffmpeg'
TAU = 2*np.pi
rng = np.random.default_rng(89173)
u = rng.uniform
scores = {
    'kitchen': dict(bpm=96, beats_per_bar=3, bars=32, seconds=60),
    'scribble': dict(bpm=80, beats_per_bar=4, bars=30, seconds=90),
}
def frames(s):
    return int(round(s*SR))

def time(s):
    return np.arange(frames(s), dtype=np.float32)/SR

def silence(s):
    return np.zeros((frames(s),2), np.float32)

def rms(x):
    return np.sqrt(np.mean(x*x))

def unit(x):
    return x/(rms(x)+1e-10)

def rise(t, a):
    return np.minimum(1, np.maximum(0,t/a))

def hz(m):
    return 440*2**((m-69)/12)

def noise(n, lo, hi, slope=2):
    # The frequency-domain filters make this noise circular by construction.
    f = np.fft.rfftfreq(n,1/SR).astype('f')
    w = (1+(f/hi)**(2*slope))**(-.5)
    w *= (f/np.maximum(f,lo))**slope
    return unit(np.fft.irfft(np.fft.rfft(rng.standard_normal(n,dtype='f'))*w,n))

def put(out,at,x,g=1,p=0,loop=False):
    pos = frames(at)
    if loop:
        pos %= len(out)
    start = max(0,-pos)
    end = min(len(out)-pos,len(x))
    lr = np.array([np.sqrt(1-p), np.sqrt(1+p)],'f')*g
    if end>start:
        out[pos+start:pos+end] += x[start:end,None]*lr
    if loop and end<len(x):
        out[:len(x)-end] += x[end:,None]*lr

def room(dry, amount, wrap):
    # A few walls, then diffuse reflections of diminishing brightness.
    size = 32768
    hop = 16384
    t = time(.365)
    wet = np.zeros_like(dry)
    for side in range(2):
        impulse = noise(len(t),190,3900)*np.exp(-t*19)*rise(t-.010,.017)
        impulse *= .46/np.linalg.norm(impulse)
        for delay, gain in zip([.009,.014,.021,.029,.038,.044,.060,.081],
                               [.41,-.29,.22,.18,-.19,.13,.11,-.07]):
            impulse[frames(delay+u(-.002,.002))] += gain
        h = np.fft.rfft(impulse,size)
        for i in range(0,len(dry),hop):
            part = dry[i:i+hop]
            x = part[:,side]*.63+part[:,1-side]*.37
            tail = np.fft.irfft(np.fft.rfft(x,size)*h,size)[:len(x)+len(t)-1]
            n = min(len(dry)-i,len(tail))
            wet[i:i+n,side] += tail[:n]
            if wrap and n<len(tail):
                wet[:len(tail)-n,side] += tail[n:]
    return dry + amount*wet

def measure(x):
    r = subprocess.run([FF,'-nostats','-hide_banner','-f','f32le','-ar',str(SR),
        '-ac','2','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
        input=x.astype('<f4',copy=False).tobytes(),stderr=subprocess.PIPE,check=True)
    s = r.stderr.decode()
    return [float(re.findall(k+r':\s*(-?[.\d]+)',s)[-1]) for k in ('I','Peak')]

def energy(x):
    # Mean K-weighted energy over the cue, including its decay. Short events
    # don't fill the 400 ms blocks used by the EBU loudness gate.
    n = 1 << (len(x)+1023).bit_length()
    z = np.exp(-2j*np.pi*np.fft.rfftfreq(n))
    h = (1.53084123-2.65097999*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    h *= (1-z)**2/(1-1.98916967*z+.98919904*z*z)
    y = np.fft.rfft(x,n,axis=0)*h[:,None]
    return -.691 + 10*np.log10(2*np.sum(abs(y)**2)/(n*len(x)))

def save(folder,name,x,target):
    music = name in scores
    if name != 'crayon':
        x = room(x,.235 if music else .134,music)
    if not music and name!='crayon':
        n = min(frames(.034),len(x)//6)
        x[-n:] *= np.linspace(1,0,n,dtype='f')[:,None]**1.5
        x[:18] *= np.linspace(0,1,18,dtype='f')[:,None]
        # Remove net displacement without lifting either end off zero.
        window = np.sin(np.linspace(0,np.pi,len(x)))**2
        x -= window[:,None]*(x.sum(axis=0,dtype='d')/window.sum())
    if music:
        x -= x.mean(0,dtype='d').astype('f')
    for _ in range(3):
        loud = measure(x)[0] if music else energy(x)
        x *= 10**((target-loud)/20)
        # Keep the body linear. Round off only peaks above the knee.
        a = abs(x)
        mask = a>.48
        if not np.any(mask):
            break
        x[mask] = np.sign(x[mask])*(.48+.28*np.tanh((a[mask]-.48)/.28))
        if abs(loud-target)<.1:
            break
    peak = measure(x)[1]
    if peak > -1.9:
        x *= 10**((-1.9-peak)/20)
    dither = rng.random(x.shape,dtype='f')-rng.random(x.shape,dtype='f')
    pcm = np.rint(x*32768+dither).astype('<i2')
    with wave.open(str(folder/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,len(x),'NONE',''))
        f.writeframes(pcm.tobytes())
    print(name,flush=True)

# Instruments. Pitch, hammer weight, release and timing are independent.
# Fixed instrument bodies are shared across the score and the little fanfares.
@lru_cache(None)
def body(kind,m,colour):
    f = hz(m)
    t = time(2.65 if kind in ('felt','reed','wire') else 1.68)
    angle = TAU*f*t
    y = np.zeros_like(t)
    v = colour*.12
    if kind=='bellows':
        # Very soft sustained air behind the plucks, like a little lap organ.
        for i,a in enumerate([1,.38,.18,.12,.056,.021],1):
            phase = i*angle + u(0,TAU)
            y += a*(np.sin(phase)+.42*np.sin(phase*1.0038+.4))
        y *= rise(t,.153)**1.4*(.89+.11*np.sin(6*t))*.59
    elif kind=='reed':
        # Round stopped pipe with a breathy edge and a late, shallow vibrato.
        phase = angle-1.9*(1-np.exp(-t*39)) + (.21+.16*v)*np.sin(TAU*4.8*t)*rise(t-.06,.25)
        for i,a in enumerate([1,.19,.39,.073,.14,.043,.053,.019,.021],1):
            y += a*(1+v*(i-2))*np.sin(i*phase+i*i*.7)*rise(t,.019+i*.001)
        air = noise(len(t),760,3400)
        y = y*(.84+.16*np.exp(-t*4)+.024*np.sin(24*t))+.048*air*rise(t,.027)
        y += .083*air*np.exp(-42*t)
    elif kind in ('felt','wire','bass'):
        # A soft two-string upright, thumb-picked nylon, and a short upright bass.
        weights,decay,stretch,attack = {
            'felt':([1,.54,.27,.14,.069,.096,.052,.034,.019,.022,.009],1.47,.00017,.006),
            'wire':([1,.62,.17,.18,.21,.043,.071,.074,.013,.036,.014,.023],1.86,.00006,.003),
            'bass':([.84,1,.66,.22,.29,.17,.083,.056,.057,.038,.026,.021],2.75,.00015,.009)
        }[kind]
        phase = angle+.00035*f*(1-np.exp(-t*32))
        for i,a in enumerate(weights,1):
            w = phase*i*np.sqrt(1+stretch*(i*i-1))+u(-.5,.5)+i*1.4
            amp = a*u(.88,1.12)*(1+v*(i-1)*.45)
            amp *= .72+.39*np.exp(-((i*f-520)/255)**2)
            string = np.sin(w)
            if kind=='felt':
                string = string*.61+.39*np.sin(w*1.00185+.23)
            y += amp*string*np.exp(-t*(decay*(f/300)**.21+.58*(i-1)**1.28))
        y *= rise(t,attack)
        y += noise(len(t),340,1350 if kind=='bass' else 2850)*(.13+v*.18)*np.exp(-t*77)
        y += .17*np.sin(2*TAU*103*t)*np.exp(-t*44)
    else:
        # A tuned maple bar and enamel cups with an inharmonic lip.
        modes = ([(1,1,5),(2,.12,10),(3.94,.32,24),(7.46,.12,44),(9.37,.054,60)]
                 if kind=='wood' else [(1,1,3.3),(1.005,.36,4.4),(2.01,.25,7),
                                      (2.77,.17,8),(4.16,.1,11),(6.31,.047,14)])
        for r,a,d in modes:
            if f*r<14800:
                y += a*(1+v*np.log2(r))*np.sin(r*angle+u(0,1))*np.exp(-d*t)
        y += .21*noise(len(t),660,4000)*np.exp(-159*t)
        y *= rise(t,.0025)
    y *= rise(t,.001)*rise(t[-1]-t,.075)
    return y/rms(y[:frames(.135)])*.48

def note(out,at,kind,pitch,dur,g,p=0,wrap=False):
    wavelet = body(kind,pitch,int(rng.integers(2)))
    rel = dict(reed=.094,bass=.127,wire=.23,wood=.112,cup=.31,felt=.253,bellows=.36)[kind]
    x = wavelet[:frames(dur+rel)]
    end = min(frames(rel),len(x))
    x = x.copy()
    x[-end:] *= np.linspace(1,0,end,dtype='f')**2
    if kind=='reed':
        # Relax after the tongue attack and taper the breath before release.
        q = np.linspace(0,1,len(x),dtype='f')
        x *= np.interp(q,[0,.1,.34,.72,1],[.78,1,.85,.89,.52])
    put(out,at,x,g,p,wrap)

def knock(s,f,modes,hit=.2):
    t = time(s)
    x = hit*noise(len(t),550,5800)*np.exp(-t*240)
    for ratio,a,d in modes:
        x += a*np.sin(TAU*f*ratio*(t+.00011*(1-np.exp(-180*t))))*np.exp(-d*t)
    return x*rise(t,.00065)*rise(t[-1]-t,.015)

def brush(s,lo,hi,attack,decay):
    t = time(s)
    return noise(len(t),lo,hi)*rise(t,attack)*np.exp(-t*decay)*rise(t[-1]-t,.016)

# Chord shapes are written low to high, with a separate bass line.
chords = {
 'F':(41,[57,60,65,69]), 'F6':(41,[57,60,62,65]), 'FA':(45,[53,60,65,69]),
 'Bb':(46,[53,58,62,69]), 'Bbm':(46,[53,58,61,67]), 'C':(36,[55,58,64,67]),
 'C9':(36,[52,58,62,67]), 'Dm':(38,[53,57,60,65]), 'DC':(36,[53,57,62,65]),
 'A7':(45,[55,61,64,69]), 'Gm':(43,[53,58,62,69]), 'G7':(43,[53,59,62,67]),
 'Am':(45,[55,60,64,67]), 'FC':(36,[53,57,60,65]), 'CE':(40,[55,58,60,67]),
 'Eb':(39,[55,58,62,67]), 'D7':(38,[54,57,60,66]), 'B':(47,[53,56,62,65]),
}
# Each line is a bar. Tokens are beat/pitch/duration, with optional touch.
# The A-C-G, Ab-A-F figure is the cat catching its balance.
kitchen = [
 ('F', '0/69/.54 .66/72/.24 1/67/.7 1.84/68/.13/.6 2/69/.45 2.65/65/.28'),
 ('Bb','0/62/1.38 1.7/65/.21 2/69/.53'),
 ('Gm','0/67/.41 .64/70/.27 1/65/.63 2/62/.32 2.6/60/.27'),
 ('C9','0/64/1.5 2.48/60/.42/.8'),
 ('FA','0/69/.5 .68/72/.24 1/67/.69 1.83/68/.13/.55 2/69/.5 2.64/72/.24'),
 ('Dm','0/77/.85 1.31/76/.28 1.72/72/.22 2/69/.68'),
 ('Gm C','0/70/.58 .68/69/.26 1/67/.69 2/64/.55'),
 ('F6','0/65/1.55'),
 ('F','0/69/.56 .68/72/.25 1/67/.82 2/69/.35 2.55/65/.32'),
 ('Bb','0/62/1.3 1.6/65/.22 2/69/.42 2.64/70/.23'),
 ('Gm','0/74/.8 1/72/.37 1.69/70/.19 2/67/.69'),
 ('C','0/64/.7 1/67/1.18 2.6/60/.25'),
 ('FA','0/69/.53 .69/72/.21 1/67/.56 1.84/68/.14/.56 2/69/.43 2.58/65/.32'),
 ('Bbm','0/61/1.17 1.6/65/.32 2/70/.49'),
 ('FC C','0/69/.35 .63/65/.25 1/67/.95 2.1/64/.53'),
 ('F','0/65/1.6 2.67/69/.25/.8'),
 ('Dm','0/74/1.43 1.67/72/.23 2/69/.51'),
 ('A7','0/73/.36 .67/69/.2 1/67/.67 2/64/.85'),
 ('Dm','0/65/.82 1/69/.5 1.68/72/.21 2/74/.65'),
 ('G7','0/71/1.75 2.4/67/.4'),
 ('Bb','0/70/.52 .65/74/.29 1/69/.71 2/70/.71'),
 ('Bbm','0/73/.71 1/72/.54 1.64/70/.25 2/67/.76'),
 ('FA D7','0/69/.45 .66/72/.23 1/65/.68 2/66/.74'),
 ('Gm C','0/67/1.19 1.64/62/.23 2/64/.75'),
 ('F','0/69/.52 .67/72/.25 1/67/.71 1.84/68/.13/.61 2/69/.38 2.62/65/.26'),
 ('Bb','0/62/.87 1/65/.29 1.65/69/.21 2/72/.69'),
 ('Gm','0/70/.42 .64/74/.28 1/77/.74 2/74/.32 2.62/72/.32'),
 ('C','0/76/1.17 1.6/72/.32 2/67/.59'),
 ('FA','0/69/.5 .68/72/.23 1/67/.55 1.89/68/.09/.55 2.05/69/.43 2.65/65/.29'),
 ('Bb Bbm','0/62/.87 1/65/.88 2/61/.75'),
 ('FC C','0/60/.55 .66/65/.24 1/69/.56 1.63/67/.2 2/64/.66'),
 ('F6','0/65/1.32 2.32/60/.21/.75 2.68/64/.2/.8')
]
scribble = [
 ('F6','0/69/.78 1/72/.4 1.6/67/1.18 3/69/.52 3.6/65/.28'),
 ('Bb','0/62/2.2'), ('Am','1/60/.87 2/64/.38 2.59/67/.97'),
 ('Dm','0/65/1.5 3/60/.68'), ('Gm','0/62/.87 1/65/.38 1.6/60/1.2 3/62/.74'),
 ('C9','1/64/1.12 2.55/67/.33 3/70/.8'), ('FA','0/69/1.33 2.57/65/.74'),
 ('F6',''), ('Bb','0/65/.88 1/69/.41 1.6/62/1.51'),
 ('Bbm','0/61/.95 1.54/65/.41 2/67/1.51'),
 ('FA','0/69/1.35 2/72/.51 2.65/69/.66'), ('Dm','0/65/1.7'),
 ('Gm',' .58/62/.34 1/65/.8 2/69/1.44'), ('C','0/67/1.53 2.6/64/.8'),
 ('F6','0/65/2.3'), ('A7','2/64/.61 3/61/.72'),
 ('Dm','0/62/1.26 1.61/65/.34 2/69/1.33'),
 ('DC','1/72/.48 1.59/69/.91 3/65/.79'), ('Bb','0/62/1.6 2.6/60/.32 3/58/.8'),
 ('G7','0/59/1.71'), ('Gm','1/62/.41 1.59/65/.94 3/69/.76'),
 ('C9','0/67/2.02 3/64/.64'),
 ('F','0/69/.86 1/72/.38 1.58/67/1.03 2.83/68/.13/.49 3/69/.45 3.62/65/.3'),
 ('Bb','0/62/1.6 2.55/65/.35 3/69/.65'), ('Am','0/72/1.34 2/67/.72 3/64/.85'),
 ('Dm','0/65/1.58'), ('Gm','0/67/.9 1/70/.36 1.62/65/1.25 3/62/.74'),
 ('C9','0/64/1.33 2.57/67/.31 3/60/.76'), ('F6','0/65/2.2'), ('C9','')
]

def song(name):
    quiet = name=='scribble'
    spec = scores[name]
    b = spec['beats_per_bar']
    beat = 60/spec['bpm']
    out = silence(spec['seconds'])
    score = scribble if quiet else kitchen
    assert len(score)==spec['bars']
    # Short replies in the rests of the principal voice.
    answers = ({
        1:'2/58/.42 2.59/60/.24 3/62/.7', 3:'1.6/57/.31 2/60/.63',
        7:'0/57/.85 1.5/60/.29 2/62/.45 3/60/.68',
        11:'2/57/.71 3/60/.45 3.61/62/.27', 14:'2/72/.36 2.55/69/.48 3.5/65/.38',
        15:'0/61/.39 .6/64/.41 1/67/.74', 19:'2/62/.38 2.58/65/.26 3/67/.69',
        25:'2/60/.32 2.6/57/.28 3/53/.81', 28:'2/69/.59 3/65/.48',
        29:'0/62/1.12 1.62/60/.35 2/58/.52 3/60/.53'
    } if quiet else {
        1:'.7/58/.22 1/60/.24 1.4/62/.32',3:'1/55/.42 1.66/58/.3 2/60/.39',
        7:'1/72/.28 1.64/69/.21 2/65/.31 2.62/60/.22',
        9:'.65/70/.32 1/69/.33',11:'1.65/72/.25 2/70/.36',
        15:'1/60/.34 1.68/57/.24 2/53/.58',16:'1/57/.31 1.63/60/.21 2/62/.38',
        19:'1/62/.3 1.63/65/.2 2/67/.29',23:'1/58/.3 1.64/60/.3 2/64/.48',
        27:'1/55/.38 1.68/58/.27 2/60/.38',31:'1/69/.25 1.62/65/.42'
    })
    for bar,(symbol,line) in enumerate(score):
        pos = bar*b*beat
        lean = .009*np.sin(bar*1.8)
        def play(k,offset,m,d,g,p):
            jitter = u(-.010,.010)
            note(out,pos+offset*beat+lean+jitter,k,m,d*beat,g*u(.92,1.06),p,True)
        def phrase(notes,k,g,p,shift=0):
            for token in notes.split():
                a,m,d,*touch = map(float,token.split('/'))
                play(k,a,int(m)+shift,d,g*(touch or [1])[0]*(1 if d>.33 else .85),p)
        if quiet:
            lead = 'felt' if bar<8 or bar>=22 else 'wire' if bar<16 else 'reed'
            phrase(line,lead,.74 if lead!='reed' else .51,-.09)
            phrase(answers.get(bar,''),'wood' if bar<8 else 'felt',.48,.25)
        else:
            lead = 'felt' if bar<8 or bar>=24 else 'wood' if bar<16 else 'reed'
            phrase(line,lead,dict(felt=1,wood=1,reed=.7)[lead],-.08)
            phrase(answers.get(bar,''),'reed' if bar<8 or bar>=24 else 'wire',.54,.29)
            if bar in (0,4,8,12,20,24,28):
                play('cup',.68 if bar!=20 else .65,86 if bar==20 else 84,.46,.21,.33)
            if 24<=bar<28:
                phrase(line,'wire',.34,.15,-12)
        symbols = symbol.split()
        root,shape = chords[symbols[0]]
        play('bass',0,root,1.42 if quiet else .83,.57 if quiet else .72,0)
        if len(symbols)==2:
            play('bass',2,chords[symbols[1]][0],.61,.62,0)
        elif quiet or bar%4!=3:
            alt = root+7 if root<=41 else root-5
            if symbols[0] in ('FA','DC','CE'):
                alt = shape[0]-12
            play('bass',2.59 if quiet and bar%3==1 else 2,alt,.69 if quiet else .47,.52,0)
        if quiet:
            # Fingerstyle broken voicings, periodically let a whole beat pass.
            pattern = [
                [(0,0),(.58,1),(1.55,2),(2,1),(3,3)],
                [(0,1),(1,2),(1.58,0),(2.58,3),(3.55,1)],
                [(0,0),(.6,2),(1,1),(2.58,2),(3,0)],
                [(0,1),(.05,2),(1.6,3),(2.55,1)]
            ][bar%4]
            for a,i in pattern:
                play('wire' if lead!='wire' else 'felt',a,shape[i],u(.86,1.54),.35 if i!=3 else .28,-.43)
            if bar%3!=1:
                play('felt',.18,shape[2],1.82,.23,.42)
                play('felt',.13,shape[0],1.83,.24,.42)
            for i in (0,2):
                play('bellows',.92+i*.12,shape[i],2.97-i*.1,.111,(i-1)*.48)
        else:
            if bar%4==3 or 8<=bar<16:
                play('bellows',.55,shape[0],2.41,.118,-.42)
                play('bellows',.78,shape[1],2.16,.107,.37)
            play('wire',.03,shape[0],.71,.32,-.3)
            for a in (1,2):
                if bar in (7,15,23,31) and a==2:
                    continue
                ch = chords[symbols[-1 if a==2 else 0]][1]
                for j,m in enumerate(ch[:3] if a==1 else ch[1:]):
                    play('wire' if lead!='wood' else 'felt',a+j*.018,m,
                         .36 if a==1 else .22,.36 if a==1 else .26,-.32)
            if bar%4 in (0,2):
                play('wood',1.66,shape[0],.21,.32,.41)
        # Padded table, brush on cardboard, and tiny off-beat lid taps.
        def perc(a,x,g,p):
            put(out,pos+a*beat+u(-.015,.015),x,g,p,True)
        perc(0,knock(.29,u(86,92),[(1,1,18),(1.98,.56,32),(3.13,.21,47)],.06),.39,0)
        if quiet:
            if bar%4!=3:
                perc(1.84,brush(.37,750,3650,.115,7),.075,.38)
            if bar%2==0:
                perc(3.58,brush(.14,1700,5900,.013,32),.033,-.32)
        else:
            perc(.95,brush(.24,1050,4850,.039,15),.104,.36)
            if bar%4!=3:
                perc(1.99,knock(.16,u(410,460),[(1,1,49),(2.47,.64,65),(4.09,.42,98)],.7),.113,.32)
            for a in ([.65,2.67] if bar%2==0 else [1.67]):
                perc(a,brush(.124,1700,6300,.008,33),.048,-.35)
    # Rain against the window, down near the room's noise floor.
    for ch in range(2):
        for start in range(0,len(out),SR*3):
            # Overlap consecutive independent segments with equal-power fades.
            t = time(3.25)
            w = np.sin(np.pi/2*rise(t,.25))*np.sin(np.pi/2*rise(3.25-t,.25))
            rain = noise(len(t),380,2540)*w*.006
            out[start:start+3*SR,ch] += rain[:3*SR]
            next_start = (start+3*SR)%len(out)
            out[next_start:next_start+SR//4,ch] += rain[3*SR:]
    # Smooth the downbeat of the playing loop without altering the swing.
    # Use a circular envelope so the compressor's recovery crosses bar one.
    block = 441
    power = (out.reshape(-1,block,2)**2).mean((1,2))
    k = np.hanning(31)
    env = np.convolve(np.pad(power,15,mode='wrap'),k/k.sum(),mode='valid')
    gain = ((.025+env)/.12)**(-.185 if quiet else -.101)
    grid = np.arange(len(gain))*block+block//2
    out *= np.interp(np.arange(len(out)),grid,gain,period=len(out))[:,None]
    return out

# Sound effects. Each one is a small performance built around material transients.
def magnet(out,at,g):
    put(out,at,knock(.11,376,[(1,.75,55),(1.57,.42,71),(3.72,.35,93),(7.13,.15,137)],.39),g)
    # Ceramic cap lands just after the low thump of the door panel.
    put(out,at+.013,knock(.10,1074,[(1,.94,61),(1.62,.35,76),(3.09,.21,136)]),g,.13)
    put(out,at+.002,knock(.115,192,[(1,.59,34),(2.31,.23,57)],.06),g)

def crayon():
    # Independent, stationary fibre scales. Scatter individual grains on a ring.
    n = 2*SR
    x = silence(2)
    def grain():
        fibers = noise(n,280,1820)*.68+noise(n,960,3830)*.28
        wax = noise(n,160,610)
        drag = .052*noise(n,16,38)+.118*noise(n,55,145)
        y = (fibers+.47*wax)*(1+drag)
        impulses = np.zeros(n,'f')
        loc = rng.integers(n,size=6200)
        np.add.at(impulses,loc,rng.normal(size=len(loc)))
        kernel = knock(.008,1050,[(1,1,1180),(2.62,.62,1320),(4.42,.23,1660)],.15)
        tickle = np.fft.irfft(np.fft.rfft(impulses)*np.fft.rfft(kernel,n),n)
        return y+.26*unit(tickle)
    center = grain()
    for ch in range(2):
        x[:,ch] = center+.24*grain()
    # Reduce accidental accents that would give away the two-second repeat.
    # Hand speed in the game supplies the larger changes in pressure.
    power = np.mean(x*x,axis=1)
    kernel = np.zeros(n)
    kernel[:4411] = np.hanning(4411)
    h = np.fft.rfft(np.roll(kernel,-2205)/kernel.sum())
    local = np.fft.irfft(np.fft.rfft(power)*h)
    x *= (power.mean()/local[:,None])**.37
    return x

def flex(s,start,end,rate,bright=.26):
    t = time(s)
    a = TAU*(end*t+(start-end)*(1-np.exp(-rate*t))/rate)
    return (np.sin(a)+bright*np.sin(2*a+.19)+.12*np.sin(3*a))*rise(t,.002)*rise(t[-1]-t,.028)

def chirp(s,contour):
    # Voiced, nasal cat trill. Move the mouth from closed to open.
    t = time(s)
    a = np.linspace(0,1,len(t))
    f = np.interp(a,np.linspace(0,1,len(contour)),contour)
    phase = TAU*np.cumsum(f*(1+.012*np.sin(105*t)))/SR
    y = np.zeros_like(t)
    for k in range(1,13):
        formant = np.exp(-((k*f-980-600*a)/380)**2)
        y += (1+1.9*formant)/k**1.39*np.sin(k*phase+.5*k)
    return (y*(.88+.12*np.sin(153*t))+.047*noise(len(t),770,3100))*rise(t,.021)*rise(t[-1]-t,.064)

def paper(out,at,s,g,count):
    put(out,at,brush(s,385,3440,s*.24,3/s),g)
    for _ in range(count):
        t = u(0,s*.86)
        f = u(500,1660)
        snap = knock(u(.016,.059),f,[(1,.81,160),(1.74,.39,220),(2.31,.16,310)],.57)
        put(out,at+t,snap,g*u(.25,1.6),u(-.48,.48))

def effect(name):
    if name=='crayon':
        return crayon()
    s = durations[name]
    x = silence(s)
    def hit(a,k,m,d,g=1,p=0):
        note(x,a,k,m,d,g,p)
    def toss(a,d,f1,f2,rate,g=1,p=0):
        put(x,a,flex(d,f1,f2,rate)*np.exp(-time(d)*2.8/d),g,p)
    if name=='tap':
        magnet(x,0,1)
    elif name.startswith('pop'):
        f = 414 if name=='pop1' else 449
        toss(0,.154,f*1.55,f*.84,46 if name=='pop1' else 54,1)
        put(x,.004,knock(.09,f*.68,[(1,.81,57),(2.43,.25,74)],.19),.68)
        put(x,.027,brush(.085,560,2100,.006,46),.07)
    elif name=='close':
        for i,m in enumerate([74,75,74,75]):
            hit([0,.079,.15,.232][i],'wood',m,.052 if i<3 else .15,[.87,.65,.79,.6][i],(i-1.5)*.14)
        put(x,.1,brush(.33,1300,4100,.087,10),.19)
        toss(.239,.24,622,675,9,.47)
    elif name=='right':
        toss(0,.24,260,520,16,.55)
        for a,m in [(0,69),(.103,72),(.219,77),(.35,81)]:
            hit(a,'felt',m,.31,.84,(a-.15)*1.4)
        hit(.22,'wood',65,.21,.69)
        hit(.35,'cup',84,.33,.44,.12)
    elif name=='other':
        hit(0,'wire',72,.088,.85,-.1)
        hit(.128,'wood',69,.145,.9,.13)
        hit(.129,'wire',65,.13,.52)
    elif name=='turn':
        for a,m in ((0,60),(.152,60),(.366,65)):
            hit(a,'wood',m,.14,.86,-.15)
        put(x,.41,chirp(.47,[261,263,310,349,346,392,431]),.57,.1)
        hit(.63,'wire',72,.17,.43,.19)
    elif name=='tick':
        put(x,0,knock(.106,1430,[(1,1,54),(1.53,.48,90),(2.73,.24,119)],.27))
        put(x,.006,knock(.083,832,[(1,.62,86),(3.17,.27,124)],.28),.78)
    elif name=='over':
        paper(x,0,.31,.41,16)
        hit(.019,'wire',72,.23,.69,-.26)
        hit(.187,'wire',67,.21,.75,.09)
        magnet(x,.372,.98)
        for i,m in enumerate([53,60,65,69]):
            hit(.38+i*.021,'felt',m,.48,.54,(i-1.5)*.19)
    elif name=='all':
        for i,m in enumerate([65,69,72,74,77,81,84]):
            a = [0,.082,.166,.258,.353,.481,.65][i]
            hit(a,'wood',m,.245,.82,.46*np.sin(i*1.39))
            hit(a+.01,'cup',m,.4,.36,-.29*np.sin(i*1.39))
        for i,m in enumerate([53,60,65,69,74,77]):
            hit(.635+.017*i,'felt',m,.47,.48,(i-2.5)*.15)
        paper(x,.57,.59,.18,41)
    elif name=='wipe':
        paper(x,0,.27,.63,80)
        paper(x,.126,.182,.44,40)
        put(x,.253,brush(.246,340,3420,.114,5),.83,.19)
        put(x,.377,knock(.12,187,[(1,1,38),(1.74,.57,46)],.45),1.4)
    elif name=='undo':
        # A dry pull backwards, with a short pitched catch at the end.
        put(x,0,brush(.147,490,2870,.039,13),.37)
        put(x,.006,flex(.133,1340,537,8)[::-1],.38)
        put(x,.12,knock(.078,483,[(1,1,67),(2.32,.5,95)]),.63)
    elif name=='heart':
        for a,f in [(0,282),(.101,353)]:
            toss(a,.20,f*1.11,f*.74,27,.88)
        hit(.09,'cup',77,.117,.48,.13)
        hit(.101,'felt',81,.12,.31,-.15)
    elif name=='win':
        for i,(a,m) in enumerate([(0,69),(.193,72),(.31,67),(.533,68),(.61,69),(.79,65),(.937,74),(1.1,72),(1.36,77)]):
            hit(a,'reed',m,.41 if i==8 else .112,.59 if i!=3 else .39,-.11)
            hit(a,'felt',m-12,.35,.7,.12)
        for a,ms in [(0,[41,57,60]),(.6,[46,58,65]),(.937,[48,58,64]),(1.36,[41,57,60,65,69])]:
            for i,m in enumerate(ms):
                hit(a+.014*i,'bass' if i==0 else 'wire',m,.68,.67,.16*(i-1.5))
        hit(1.395,'cup',81,.58,.56,.31)
        # Four applauding cats, each with its own paw size and tempo.
        for j in range(4):
            a = u(.95,1.39)
            while a<2.49:
                gain = u(.38,.72)*min(1,(2.51-a)*3)
                p = j*.36-.54
                put(x,a,brush(.11,410,2600,.002,46),gain,p)
                put(x,a+.009,knock(.1,u(285,456),[(1,.87,48),(2.138,.59,82)],.31),gain,p)
                a += u(.145,.251)
    elif name=='join':
        magnet(x,0,.63)
        put(x,.058,chirp(.371,[354,323,376,487,531,514,411,382]),.82,.12)
        hit(.109,'cup',84,.127,.28,-.27)
    return x

durations = dict(tap=.12,crayon=2,pop1=.18,pop2=.18,close=.5,right=.9,other=.4,
                 turn=1,tick=.12,over=1.1,all=1.4,wipe=.5,undo=.2,heart=.35,win=2.6,join=.5)
levels = dict(tap=-23.5,crayon=-26.5,pop1=-24,pop2=-24,close=-19,right=-16.6,
              other=-21,turn=-17.6,tick=-24,over=-17.9,all=-15.5,wipe=-20,
              undo=-23,heart=-20,win=-15.5,join=-19)

def main():
    dest = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    dest.mkdir(exist_ok=True,parents=True)
    for name in scores:
        save(dest,name,song(name),-18)
    for name in durations:
        save(dest,name,effect(name),levels[name])
    (dest/'music.json').write_text(json.dumps(scores,indent=2)+'\n')

if __name__=='__main__':
    main()
