"""Rumble Alley. Run with Python and NumPy, optionally supplying a destination."""
import sys
import wave
import json
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 19490817
rng = np.random.default_rng(SEED)
def reset(name):
    global rng
    rng = np.random.default_rng([SEED, *name.encode()])
    voice.cache_clear()
    drum.cache_clear()

def u(a=0., b=1.):
    return rng.uniform(a,b)

def frames(d):
    return int(round(SR*d))

def time(d):
    return np.arange(frames(d), dtype=np.float32) / SR

def decay(t,d):
    return np.exp(-t/d)

def attack(t,d):
    return -np.expm1(-t/d)

def fade(x,d=.008):
    n = min(len(x),frames(d))
    x[-n:] *= np.linspace(1,0,n,dtype=np.float32).reshape((n,)+(1,)*(x.ndim-1))
    return x

def field(d):
    return np.zeros((frames(d),2),np.float32)

def pan(p):
    return np.sqrt(np.array([1-p,1+p],np.float32))

def put(buf,start,x,g=1.,p=0.,loop=False):
    i = frames(start)
    if loop:
        i %= len(buf)
    gg = pan(p)*g
    if x.ndim == 1:
        x=x[:,None]
    n = min(len(x),len(buf)-i)
    if n>0:
        buf[i:i+n] += x[:n]*gg
    if loop and n<len(x):
        buf[:len(x)-n] += x[n:]*gg

def noise(t,*bands):
    # Filter white excitation with overlapping broad resonances (center, sigma, weight).
    n = len(t)
    m = n if n==3*SR else 1 << (n-1).bit_length()
    f = np.fft.rfftfreq(m,1/SR).astype('f')
    h = sum(a*np.exp(-.5*((f-c)/w)**2) for c,w,a in bands)
    h[0] = 0
    x = np.fft.irfft(np.fft.rfft(rng.standard_normal(m,dtype='f'))*h,n=m)[:n]
    return x/np.sqrt(np.mean(x*x)+1e-12)

def hit(d,modes,air,airtime,amount,bend=.018):
    # Each normal mode has its own decay, slightly imperfect tuning and start phase.
    t = time(d)
    clock = TAU*(t + bend*.006*attack(t,.006))
    y = np.zeros_like(t)
    for f,a,tau in modes:
        y += a*np.sin(clock*(f*u(.983,1.017))+u(-1.2,1.2))*decay(t,tau*u(.85,1.12))
    y += amount*noise(t,*air)*decay(t,airtime)
    return fade(y*attack(t,.00032))

def space(x,wet,rt,loop=False):
    # Overlap-add with a sparse set of early reflections and a diffuse, darkening tail.
    # In a loop *all* convolution output beyond the last bar wraps to the first.
    mono=x.mean(axis=1)
    t=time(rt)
    m=1 << (2*len(t)-1).bit_length()
    step=m-len(t)+1
    for ch in range(2):
        early=noise(t,(1650,1100,1),(4200,2200,.48))
        late=noise(t,(690,540,1),(1700,900,.27))
        ir=(early*decay(t,rt/11)+late*decay(t,rt/6.7))*attack(np.maximum(0,t-.016),.014)
        ir*=.8/np.linalg.norm(ir)
        for dt,level in zip([.009,.018,.026,.041,.057,.078],[.36,-.28,.27,.21,-.15,.12]):
            ir[frames(dt*u(.85,1.15))]+=level
        response=np.fft.rfft(ir,m)*wet
        for i in range(0,len(x),step):
            part=mono[i:i+step]
            tail=np.fft.irfft(np.fft.rfft(part,m)*response,m)[:len(part)+len(ir)-1]
            n=min(len(x)-i,len(tail))
            x[i:i+n,ch]+=tail[:n]
            if loop and n<len(tail):
                x[:len(tail)-n,ch]+=tail[n:]
    return x

def db(d):
    return 10**(d/20)

@lru_cache(None)
def weighting():
    # K weighting at 44.1 kHz, evaluated in the frequency domain.
    z=np.exp(-2j*np.pi*np.fft.rfftfreq(8192))
    shelf=(1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    low=(1-z)**2/(1-1.98916967363*z+.98919903579*z*z)
    return (abs(shelf*low)**2).astype('f')

def level(x):
    # Overlapping sine windows have constant summed power. Include short sounds
    # in a 400 ms window and gate long rests in one-shot tails.
    hop=4096
    a=np.pad(x,((hop,hop-len(x)%hop),(0,0)))
    win=np.sin(np.pi*np.arange(8192)/8192).astype('f')
    energy=[]
    for k in (0,hop):
        b=a[k:k+(len(a)-k)//8192*8192].reshape(-1,8192,2)
        spec=np.fft.rfft(b*win[None,:,None],axis=1)
        energy.append((np.abs(spec)**2*weighting()[None,:,None]).sum(axis=(1,2))*2/8192)
    e=np.concatenate(energy)
    if len(x)>SR*.8:
        e=e[e>e.mean()*.04]
        denom=len(e)*hop
    else:
        denom=max(len(x),frames(.4))
    return float(-.691+10*np.log10(e.sum()/denom+1e-16))

def limit(x,ceiling,loop):
    # A short look-ahead with smooth gain recovery. Always wrap on cyclic material.
    block=147
    n=(-len(x))%block
    peaks=np.max(np.abs(np.pad(x,((0,n),(0,0))).reshape(-1,block*2)),axis=1)
    g=np.minimum(1.,ceiling/(peaks+1e-8))
    edge='wrap' if loop else 'edge'
    g=np.lib.stride_tricks.sliding_window_view(np.pad(g,(8,3),mode=edge),12).min(axis=1)
    g=np.convolve(np.pad(g,(2,2),mode=edge),np.array([1,2,3,2,1])/9,'valid')
    x*=np.interp(np.arange(len(x))/block,np.arange(-1,len(g)+1),np.pad(g,(1,1),mode=edge))[:,None]

def remove_drift(x,loop):
    # Asymmetric brass and saturated wood waveforms can carry a small DC bias.
    # Subtract a triangular moving average, with its first null near 31 Hz.
    width=1423
    for ch in range(2):
        low=np.pad(x[:,ch],width-1,mode='wrap' if loop else 'constant')
        for _ in range(2):
            acc=np.cumsum(np.pad(low,(1,0)),dtype=np.float64)
            low=(acc[width:]-acc[:-width])/width
        if not loop:
            low[:132]*=np.linspace(0,1,132)
        x[:,ch]-=low

def save(name,x,target,peak,loop=False):
    remove_drift(x,loop)
    if not loop:
        fade(x,.028 if len(x)>SR*.4 else .008)
        x[:12]*=np.linspace(0,1,12)[:,None]
    x*=db(target-level(x))
    limit(x,db(peak),loop)
    x+= (rng.random(x.shape,dtype='f')-rng.random(x.shape,dtype='f'))/32768
    with wave.open(str(DEST/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(np.rint(x*32767).astype('<i2').tobytes())

# The lane. The maple skin speaks quickly, then the floor joists take over.
WOOD=((1100,560,1),(2800,1000,.88),(5700,2200,.5))
def floor_hit(f,soft=False):
    modes=[(f,.95,.083),(1.57*f,.72,.052),(2.64*f,.43,.042),
           (3.93*f,.31,.031),(6.4*f,.19,.019),(10.7*f,.12,.013)]
    if soft:
        return hit(.52,modes[:4],[(183,86,1),(362,106,.47)],.041,.52,.23)
    return hit(.39,modes,[(345,177,1),(880,570,.48),(2200,950,.22)],.014,.64,.32)

def maple(f=1.,hard=1.):
    # Two bodies meet at different points. A transient contact tick precedes
    # the pin's belly, neck, and higher flexural modes.
    modes=[(361,.5,.032),(567,1,.041),(836,.64,.027),(1273,.66,.024),
           (1727,.5,.018),(2440,.42,.014),(3670,.28,.009),(5140,.21,.006)]
    return hit(.265,[(q*f*u(.96,1.04),a*u(.65,1.2)*(hard if q>900 else 1),d)
                     for q,a,d in modes],WOOD,.009,.98*hard)

def lane():
    for i in range(1,4):
        name='drop'+str(i)
        reset(name)
        x=field(.45)
        put(x,0,floor_hit([84,93,79][i-1]))
        put(x,.002,maple(u(.61,.72),.57),.41)
        t=time(.36)
        put(x,.027,noise(t,(125,48,1),(342,94,.67),(800,370,.14))*attack(t,.022)*decay(t,.093),.26)
        save(name,space(np.tanh(.76*x),.13,.36),-21.2,-8.4)
    for i in range(1,3):
        name='thud'+str(i)
        reset(name)
        x=field(.6)
        put(x,0,floor_hit(u(67,75),True))
        put(x,u(.075,.12),floor_hit(87,True),.27,u(-.26,.26))
        save(name,space(np.tanh(.8*x),.23,.53),-22.9,-10)
    reset('roll')
    t=time(3)
    x=field(3)
    # Sample only integral Fourier bins. Nonlinearities and grain modulation
    # operate on periodic signals too, including the two side channels.
    bed=noise(t,(76,22,1),(119,29,.74),(191,36,.54),(293,63,.49),(436,103,.245))
    grain=noise(t,(605,180,1),(1160,360,.42),(2250,620,.14))
    flutter=noise(t,(16,6,1),(36,10,.65))
    center=np.tanh(.65*bed)+.122*grain*(1+.24*flutter+.14*bed)
    side=.078*noise(t,(240,76,1),(490,180,.45),(1050,520,.15))
    x[:,0]=center+side
    x[:,1]=center-side
    save('roll',x,-21.6,-10,True)
    for i,f in enumerate([1.,1.115,.91,1.054,.854],1):
        name='pin'+str(i)
        reset(name)
        x=field(.35)
        put(x,0,maple(f,u(.86,1.12)))
        put(x,u(.0018,.005),maple(f*u(.77,1.21),.69),u(.43,.67),u(-.35,.35))
        save(name,space(np.tanh(.89*x),.142,.32),-22.65,-10.6)
    for i in range(1,4):
        name='crash'+str(i)
        reset(name)
        x=field(1.3)
        put(x,0,floor_hit(u(90,108)),1.35)
        put(x,0,maple(.85,1.25),1.28)
        # Fan from the pocket to the corners in four rows.
        for row in range(1,4):
            for col in range(row+1):
                p=(col-row/2)*.42
                dt=.029*row+u(-.012,.015)
                put(x,dt,maple(u(.84,1.15),1.16),u(.78,1.14),p)
                put(x,dt+u(.009,.044),maple(u(.72,1.06)),.59,p*.8)
        # Independent trajectories. Long flights bounce, skitter and lose energy.
        for j in range(10):
            dt=.115+j*u(.025,.057)
            p=u(-.8,.8)
            gap=u(.065,.19)
            for k in range(3):
                amp=u(.49,.84)*.62**k
                put(x,dt,maple(u(.68,1.13),.84),amp,p)
                if k==0:
                    put(x,dt+.002,floor_hit(u(127,185)),amp*.65,p)
                dt+=gap
                gap*=.57
        for dt in [.74,.89,1.04]:
            put(x,dt+u(-.04,.04),maple(u(.79,1.1),.72),.17,u(-.6,.6))
        t=time(.95)
        put(x,.009,noise(t,*WOOD)*attack(t,.057)*decay(t,.217),.33)
        x[:]=np.tanh(x*.49)
        # Leave a crest for the headpin before the volleys of smaller knocks.
        x*= (1+.61*decay(time(1.3),.052))[:,None]
        save(name,space(x,.225,.64),-15.7,-5.9)

def metal(f):
    return hit(.27,[(f,.81,.05),(1.37*f,.54,.049),(2.75*f,.39,.029),
                   (4.8*f,.26,.021),(7.1*f,.27,.017)],WOOD,.008,.52)

def hardware():
    for i in range(1,3):
        name='gutter'+str(i)
        reset(name)
        x=field(.92)
        p=.49 if i==1 else -.49
        put(x,0,floor_hit(113),.85,p*.5)
        # The trough flexes, then the ball runs over the joints, receding.
        t=time(.64)
        phase=TAU*(113*t+(51+i*20)*.17*attack(t,.17))
        put(x,0,(np.sin(phase)+.56*np.sin(phase*2.07)+.34*np.sin(phase*3.13))
            *attack(t,.009)*decay(t,.176),.77,p)
        put(x,.003,noise(t,(209,74,1),(463,190,.46),(1530,510,.15))*attack(t,.038)*decay(t,.27),.38,p)
        for j,dt in enumerate([.006,.083,.138,.193,.285,.403,.549,.72]):
            put(x,dt*u(.956,1.05),metal((396-29*j)*u(.9,1.11)),.8*.84**j,p*(1-j*.086))
        save(name,space(np.tanh(.89*x),.16,.39),-19.5,-6.7)
    for name,d in [('sweep',.9),('set',.7)]:
        reset(name)
        x=field(d)
        sweep=name=='sweep'
        t=time(.72 if sweep else .5)
        speed=np.interp(t,[0,.09,.21,t[-1]-.1,t[-1]],[.54,.89,1,.92,.32]).astype('f')
        ph=np.cumsum(speed,dtype=np.float64)*(TAU*(81 if sweep else 133)/SR)
        motor=.48*np.sin(ph*2)+.25*np.sin(ph*4)+.14*np.sin(ph*7)
        grit=noise(t,(390,220,1),(950,420,.52),(2650,870,.16))
        put(x,.022,(motor+.52*grit)*(1+.15*np.sin(.31*ph))*attack(t,.046)*speed**2,.56)
        put(x,0,metal(340 if sweep else 527),.69,-.25)
        put(x,.025,floor_hit(136),.53,.18)
        if sweep:
            t=time(.56)
            put(x,.138,noise(t,(1230,580,1),(3350,1150,.4))*np.sin(t*np.pi/.56)**2,.27)
            for j in range(6):
                put(x,u(.25,.64),maple(.83,.68),u(.1,.19),u(-.56,.56))
            put(x,.704,floor_hit(122),.71)
            put(x,.736,metal(307),.38,.35)
        else:
            put(x,.348,floor_hit(119),.93)
            for j in range(10):
                put(x,u(.343,.368),maple(u(.69,.91),.53),.25,u(-.55,.55))
            put(x,.477,metal(645),.47,.28)
            put(x,.502,metal(763),.35,-.28)
        save(name,space(x,.17,.31),-22.1,-9.6)

# Club instruments. Pitch is MIDI, duration is the held part of the note.
def hz(m):
    return 440*2**((m-69)/12)

@lru_cache(1024)
def voice(kind,m,d,v,color):
    f=hz(m)
    release=dict(bass=.079,pick=.097,keys=.19,bars=.22,horn=.074,air=.36)
    r=release[kind]
    t=time(d+4.3*r)
    y=np.zeros_like(t)
    tail=decay(np.maximum(0,t-d),r)
    a=u(0,TAU)
    if kind in ('bass','pick'):
        bass=kind=='bass'
        tension=(.018 if bass else .007)*v
        phase=TAU*f*(t+tension*.032*attack(t,.032))
        phase+=.002*f/100*attack(t,.15)*np.sin(t*29+a)
        point=u(.18,.31) if bass else u(.12,.22)
        # Pluck location sets harmonic nulls. A bridge/body transfer boosts
        # the bass's second and third partials for small speakers.
        for k in range(1, min(21,int(15800/f))):
            q=f*k
            body=.62+.59*np.exp(-((q-(148 if bass else 510))/(102 if bass else 310))**2)
            strength=np.sin(k*np.pi*point)*body/k**(1.28 if bass else 1.38)
            tau=(.72 if bass else .89)/(1+.056*k**1.8)
            y+=strength*np.sin(phase*(k*(1+.000028*k*k))+u(-.26,.26))*decay(t,tau)
        y=np.tanh(y*(1.39 if bass else 1.07))*attack(t,.003)
        pick=noise(t,(310,120,1),(870,340,.71),(2100,820,.38))
        y+=.145*v*pick*decay(t,.014)*attack(t,.001)
        return fade(y*tail)
    if kind=='keys':
        # Hammer, tine, and a slightly sharp, rapidly decaying upper tine mode.
        phase=TAU*f*t
        modulation=(.16+.84*v*v*decay(t,.127))*np.sin(phase*2.001)
        y=np.sin(phase+modulation)*decay(t,1.26)
        y+=.29*np.sin(phase*1.998+.7)*decay(t,.59)
        y+=.18*v*np.sin(phase*4.012)*decay(t,.18)
        y+=.093*v*np.sin(phase*7.024)*decay(t,.067)
        y*=.92+.08*np.sin(31*t+a)
        y+=.107*noise(t,(730,480,1),(2200,840,.42))*decay(t,.012)
        return fade(.71*y*tail*attack(t,.002))
    if kind=='bars':
        phase=TAU*f*t
        y=np.sin(phase)*decay(t,.87)
        for k,w,l in [(3.992,.23,.153),(9.84,.115,.048),(14.3,.055,.026)]:
            if k*f<16600:
                y+=w*v*np.sin(phase*k)*decay(t,l)
        y+=.16*noise(t,(1100,560,1),(2820,1150,.73))*decay(t,.009)
        return fade(.79*y*(.92+.08*np.cos(t*27+a))*attack(t,.0011)*tail)
    if kind=='air':
        # A soft, slowly beating chord behind the night melody.
        for k in [-.0041,0,.0034]:
            ph=TAU*f*(1+k)*t+.12*np.sin(t*3.8+a)+u(0,TAU)
            y+=np.sin(ph)+.23*np.sin(2*ph)+.079*np.sin(3*ph)
        return fade(y*.29*attack(t,.28)*tail)
    # Small brass bell. Tongue, lip scoop, vibrato and a moving spectral envelope.
    bend=[-.034,-.012,-.059,-.023][color]
    ph=TAU*f*(t+bend*.044*attack(t,.044))
    ph+=f*.00083*attack(t,.23)*np.sin(t*u(29,35)+a)
    if color==2:
        ph-=f*1.16*np.maximum(t-d+.083,0)**2
    swell=attack(t,.024)*decay(t,.58)
    for k in range(1,min(16,int(16000/f))):
        q=f*k
        bell=.49+.74*np.exp(-((q-1130)/684)**2)
        brightness=(.65+(.47*v+.18)*swell)**min(k-1,5)
        y+=bell/k**.94*brightness*np.sin(k*ph-.27*k**1.21)
    y+=noise(t,(1240,540,1),(3100,1230,.44))*(.016+.089*decay(t,.022))
    return fade(.82*np.tanh(y*1.13)*tail*attack(t,.009))

def play(x,s,kind,m,d,g,p=0,loop=False,color=None):
    if color is None:
        color=int(rng.integers(4))
    v=[.81,.99,.89,1.08][color]
    note=voice(kind,m,round(d,2),v,color)
    put(x,s,note,g*u(.96,1.04),p,loop)

@lru_cache(128)
def drum(kind,variant):
    if kind=='kick':
        t=time(.35)
        phase=TAU*(61*t+1.65*attack(t,.018))
        y=(np.sin(phase)+.25*np.sin(phase*2.05))*decay(t,.083)
        y+=.26*noise(t,(760,460,1),(2450,890,.29))*decay(t,.009)
    elif kind=='rim':
        return hit(.16,[(452,.58,.022),(896,.66,.014),(1452,.82,.016),(1980,.57,.011)],WOOD,.011,.48)
    elif kind=='snare':
        t=time(.29)
        y=noise(t,(1150,580,1),(2840,930,.82),(6100,1850,.5))*decay(t,.056)*.65
        y+=.86*np.sin(TAU*(193*t+.37*attack(t,.014)))*decay(t,.053)
        y+=.35*np.sin(TAU*327*t)*decay(t,.041)
    elif kind=='brush':
        t=time(.64)
        y=noise(t,(1760,770,1),(3570,1020,.61),(6590,1750,.33))
        y*=attack(t,.14)*decay(t,.245)*(.9+.13*np.sin(12*t))
    else:
        tau={'hat':.044,'ride':.25,'splash':.394,'chick':.024}[kind]
        t=time(5*tau)
        y=noise(t,(5470,1510,.71),(8640,1940,1),(12120,1560,.46))
        for k in range(19):
            y+=.112*np.sin(TAU*u(3810,11730)*t+u(0,6))
        y*=decay(t,tau)
        if kind in ('ride','splash'):
            y+=.28*noise(t,(2450,1020,1))*decay(t,.76*tau)
    return fade(y*attack(t,.001))

def beat(x,s,kind,g,p=0,loop=False):
    put(x,s,drum(kind,int(rng.integers(9))),g*u(.91,1.08),p,loop)

# "House Shoes" — lead sheets. Root, then a four-note voicing above the bass.
CHORDS={
 'F': (41, [53,57,62,67]), 'Fa':(45,[53,57,60,64]),
 'D': (38, [53,57,60,64]), 'D7':(38,[54,57,60,64]),
 'G': (43, [53,57,58,62]), 'G7':(43,[53,57,59,64]),
 'C': (36, [52,57,58,62]), 'Cs':(36,[53,55,58,62]),
 'Bb':(34, [53,57,60,62]), 'Bm':(34,[53,56,60,61]),
 'A': (33, [52,55,58,61]), 'Am':(33,[52,55,60,64]),
 'E': (40, [50,55,58,62]), 'Eb':(39,[53,55,61,65]),
 'B': (35, [50,53,57,62]), 'Db':(37,[53,56,60,63]),
 'Ab':(44, [51,55,58,60]), 'Cm':(36,[51,55,58,62]),
 'F7':(41, [51,55,57,62]), 'Ds':(38,[52,57,60,65])
}
A='F D7 G C Fa D7 G C'
B='Bb Bm Fa D G7 G7 G C'
# Pairs of consecutive digits in the melody are eighth-note position and
# gate length, followed by the note. Dashes leave space for the rhythm section.
HEAD=[
 '02A4 31C5 42D5 61A4 71G4','03F#4 51A4 61C5 71E5',
 '03D5 32Bb4 51G4 72A4','13G4 51E4 61G4',
 '02A4 31C5 42D5 61A4 71G4','02F#4 22A4 51C5 62E5',
 '03D5 31Bb4 42G4 71A4','02G4 31E4 43F4 71G4']
BRIDGE=[
 '04F5 51D5 62C5','13Db5 42C5 62Ab4',
 '03A4 31C5 42E5 71C5','24A4 71F4',
 '03B4 31D5 43A4','11G4 21A4 31B4 43E5',
 '02D5 31C5 42Bb4 61A4','03G4 51C4 61E4 71G4']
RETURN=[
 HEAD[0],'03F#4 31A4 42C5 61D5 71E5',
 '02F5 31D5 42Bb4 62G4','12A4 32G4 52E4',
 '03F4 32A4 51C5 62D5','02C5 21A4 31F#4 42E4 62F#4',
 '02G4 31A4 42Bb4 61D5','01C5 11A4 21G4 34F4']
WARM=[
 HEAD[0],'04F#4','32Bb4 51A4 62G4','23E4 71G4',
 '04A4 51C5 62D5','21C5 31A4 43F#4','14G4','51E4 62G4',
 '03A4 31C5 43D5','32A4 52F4','03D4 51G4 62A4','13G4',
 '34C5','11A4 21C5 31E5 43D5','23Bb4 51A4 62G4','-',
 '14F5 62D5','13Db5 43Ab4','32A4 51C5 62E5','34C5',
 '03B4 31D5 43A4','-','13Bb4 42A4 62G4','53C4',
 '02A4 31C5 42D5 61A4 71G4','04F#4 61A4 71C5','05D5','32G4 52E4',
 '14F4 61G4 71A4','04C5','13Bb4 42G4 61A4','02G4 33F4']
NIGHT=[
 '02A4 31C5 43D5','21A4 31G4 44F4','34D4','51E4 62G4',
 '14A4 61C5','04D5 62F5','14E5','-',
 '32A4 51C5 62D5','12A4 32G4 53E4','04F4','34C5',
 '03Bb4 31A4 43F4','24G4 71Bb4','04A4','51E4 61G4 71A4',
 '05C5 61Eb5','14D5','03Db5 32C5 62Ab4','14A4 61G4 71E4',
 '02A4 31C5 42D5 61A4 71G4','05F4','33Bb4 62D5','04E5',
 '14F5 62D5','14C5','22G4 51F4 62E4','05D4']
SCORES={
 'lobby':(112.5,A+' '+B+' '+A,HEAD+BRIDGE+RETURN),
 'warm':(96,A+' F D G Cs Am D7 G C '+B+' '+A,WARM),
 'night':(84,'D Am Bb A D Bb E A Ds Am Bb C G Cs Fa A Cm Bb Bm A D Fa G C Bb Am E A',NIGHT)
}

def midi(s):
    return 12*(int(s[-1])+1)+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[s[0]]+{'':0,'b':-1,'#':1}[s[1:-1]]

def music(name):
    reset(name)
    lobby=name=='lobby'
    night=name=='night'
    bpm,changes,lines=SCORES[name]
    chords=[CHORDS[c] for c in changes.split()]
    bars=len(chords)
    assert bars==len(lines)
    q=60/bpm
    seconds=bars*4*q
    band=field(seconds)
    solo=field(seconds)
    swing=.56 if night else .61
    def when(slot):
        return q*(4*bar+slot//2+swing*(slot%2))
    def kit(slot,k,g,p=0):
        beat(band,when(slot)+u(-.006,.007),k,g,p,True)
    for bar,(root,harmony) in enumerate(chords):
        j=bar%8
        nextroot=chords[(bar+1)%bars][0]
        bridge=(16<=bar<20 if night else (8<=bar<16 if lobby else 16<=bar<24))
        # Two-feel with anticipations. Walk quarter notes through the middle eight.
        fifth=root+7 if root<41 else root-5
        if root in (35,40):
            fifth-=1
        approach=nextroot+(-1 if nextroot>root else 1)
        bass=[(0,root,1.39,1),(4,fifth,.97,.81)]
        if lobby and (bridge or j in [3,6,7]):
            third=next((root+k for k in (4,3) if (root+k)%12 in [n%12 for n in harmony]),root+2)
            bass=[(0,root,.8,1),(2,third,.78,.79),
                  (4,fifth,.81,.94),(6,approach,.73,.83)]
        elif night:
            bass=[(0,root,2.12,1),(5,fifth,.72,.75)] if j%2==0 else [(0,root,1.75,1),(6,approach,.82,.76)]
        elif j in (1,3,5,7):
            bass=[(0,root,1.29,1),(3,root+12,.31,.52),(4,fifth,1.12,.88),(7,approach,.34,.62)]
        elif j==4:
            bass=[(0,root,1.7,1),(5,fifth,.4,.78),(6,root+12,.81,.75)]
        for s,m,d,g in bass:
            play(band,when(s)+u(-.004,.006),'bass',m,d*q,(.325 if lobby else .247)*g,0,True)
        # Comping varies by phrase and inversion. Roll the voicings by hand.
        patterns=[[(0,1.21),(5,.59)],[(1,.74),(4,1.15)],[(0,1.72),(6,.65)],[(0,.72),(3,1.18)],
                  [(1,1.48),(5,.71)],[(0,1.6),(7,.32)],[(0,1.35),(4,.63)],[(1,1.45),(6,.58)]]
        pattern=patterns[(j+bar//8*3)%8]
        if night:
            pattern=[(0,2.48),(6,.65)] if j in (1,4,7) else [(0 if j!=3 else 1,2.8)]
        if not lobby and not night and j in (0,3,6):
            pattern=[(0,2.2)]
        for z,(s,d) in enumerate(pattern):
            inst='pick' if lobby and z else 'keys'
            for k,m in enumerate(harmony):
                if k==1 and z:
                    continue
                play(band,when(s)+.006*k+u(-.004,.004),inst,m,d*q,
                     (.129 if night else .116)*(.81 if z else 1),-.5+.231*k,True)
        if night:
            for k,m in enumerate(harmony[::2]):
                play(band,when(0),'air',m+12,3.34*q,.074,(-.85,.85)[k],True)
        if not night and j in (1,3,6):
            for k,m in enumerate(harmony[1:]):
                play(band,when(2)+.008*k,'pick',m,.105,.107,.42,True)
        # Brushes and ride cymbal share a skip beat. Let a phrase breathe on eight.
        kit(0,'kick',.293 if lobby else .186)
        if j!=7:
            kit(5 if j%3 else 4,'kick',.168 if lobby else .135)
        if lobby and j in (0,2,4):
            kit(7,'kick',.135)
        for s in ([4] if night else [2,6]):
            kit(s,'rim' if (night or (not lobby and j%2)) else 'snare',
                .104 if night else (.155 if lobby else .098),-.17)
            kit(s,'chick',.063 if lobby else .042,-.41)
        if j!=7 or lobby:
            for s in ([0,3,4,7] if night else [0,2,3,4,6,7]):
                if not lobby and s==3 and j%2:
                    continue
                kit(s,'ride' if (s%4==0 and not night) else 'hat',
                    (.053 if lobby else .031)*(.58 if s%2 else 1),.37)
        if j%2==0 or not night:
            kit(0,'brush',.083 if lobby else .068,-.42)
            kit(4,'brush',.06,.32)
        if j==7:
            for s,g in [(5,.052),(6,.082),(7,.071)]:
                kit(s,'snare',g*(1.39 if lobby else .79),-.17)
        if j==0:
            kit(0,'splash',.069 if lobby else .034,.41)
        # Hand the melody between players, keeping the foreground clear in play.
        if lobby:
            inst='pick' if bridge else 'horn'
        elif night:
            inst='pick' if 8<=bar<16 else 'bars'
        else:
            inst='bars' if 8<=bar<16 or bar>=28 else 'pick'
        gain={'pick':.365,'horn':.325,'bars':.208}[inst]*(1 if lobby else .79)
        for token in lines[bar].split():
            if token=='-':
                continue
            s,length=int(token[0]),int(token[1])
            m=midi(token[2:])
            d=(when(s+length)-when(s))*(.81 if length==1 else .91)
            start=when(s)+u(.002,.017)
            g=gain*(.86 if s%2 else 1)*(.89 if length==1 else 1.08)
            play(solo,start,inst,m,d,g,.13 if inst=='pick' else -.1,True)
            if lobby and (bar>=16 or (s==0 and j in [0,2,4])):
                play(solo,start+.011,'bars',m+(12 if bar>=16 else 0),d,.083,.31,True)
        if (lobby and j in [1,3,7]) or (not lobby and lines[bar]=='-'):
            for s,m in zip([4,5,6],harmony[1:]):
                play(solo,when(s),'bars' if not night else 'keys',m+12,.21,.112,.4,True)
    if night:
        # Cross echoes in tempo, including the last pickup into bar one.
        dry=solo.copy()
        for delay,g in [(1.5,.237),(3,.119),(4.5,.063)]:
            solo+=np.roll(dry,frames(q*delay),axis=0)*pan(.69 if delay!=3 else -.71)*g
    space(solo,.39 if night else .206,1.92 if night else .92,True)
    space(band,.196 if night else .114,1.17 if night else .72,True)
    x=band+solo
    save(name,np.tanh(x*.98),-18,-6.9,True)
    return dict(bpm=bpm,beats_per_bar=4,bars=bars,seconds=round(seconds,9))

def cues():
    reset('tap')
    x=field(.12)
    put(x,0,hit(.114,[(610,1,.016),(918,.54,.012),(1914,.38,.006)],WOOD,.005,.29))
    save('tap',space(np.tanh(1.18*x),.085,.113),-24.7,-10.3)
    reset('turn')
    x=field(.60)
    for s,n in [(0,65),(.123,69),(.216,74)]:
        play(x,s,'bars',n,.126,.63,.11)
        play(x,s,'pick',n-12,.121,.73,-.17)
    save('turn',space(x,.138,.32),-22.4,-10.5)
    reset('open')
    x=field(.9)
    # A muted little downward fall, answered by a plucked bass.
    for s,n,d in [(0,65,.137),(.179,62,.091),(.324,57,.26)]:
        play(x,s,'horn',n,d,.58,-.11,color=2)
        play(x,s,'pick',n-12,d,.57,.16)
    beat(x,.325,'brush',.15)
    save('open',space(x,.18,.44),-20,-8)
    reset('split')
    x=field(.9)
    for s,n,p in [(0,67,-.69),(.248,73,.69)]:
        put(x,s,maple(1.2),.36,p)
        play(x,s,'bars',n,.28,.52,p)
    t=time(.443)
    put(x,.305,np.sin(TAU*hz(73)*(t+.047*t*t))*attack(t,.043)*decay(t,.135),.42,.34)
    save('split',space(x,.22,.44),-20,-7)
    reset('spare')
    x=field(1.4)
    for s,n in [(0,67),(.126,69),(.224,72),(.411,74),(.58,77)]:
        play(x,s,'pick',n,.21,.89,-.14)
        play(x,s,'bars',n,.29,.54,.24)
    for n in [41,53,57,62,67]:
        play(x,.572,'keys',n,.38,.34)
    beat(x,0,'brush',.24,-.32)
    beat(x,.58,'ride',.15,.39)
    save('spare',space(x,.22,.62),-17.7,-5.6)
    reset('end')
    x=field(2.2)
    for s,n in [(0,69),(.285,72),(.416,74),(.746,69),(.899,67),(1.18,65)]:
        play(x,s,'pick',n,.275,.82,.16)
        play(x,s+.012,'keys',n-12,.325,.64,-.23)
    for s,n in [(0,43),(.746,36),(1.18,41)]:
        play(x,s,'bass',n,.49,.82)
        beat(x,s,'brush',.25)
    for i,n in enumerate([53,57,62,67,72]):
        play(x,1.18+.048*i,'bars',n,.31,.33,-.45+.21*i)
    save('end',space(x,.24,.77),-17,-5)

def celebrate(name,rank):
    reset(name)
    # Brass calls, rising responses and a tutti on the button. Each run
    # retains the same first three intervals, then climbs a different way.
    x=field([2.2,2.6,2.6,2.6,3.2][rank])
    tunes=[
      [(0,69),(2,72),(3,74),(5,72),(6,77)],
      [(0,69),(2,72),(3,74),(5,77),(6,74),(7,77),(9,81)],
      [(0,69),(2,72),(3,74),(4,77),(5,79),(6,81),(8,77),(9,84)],
      [(0,69),(2,72),(3,74),(4,77),(5,79),(6,81),(7,84),(8,81),(9,86)],
      [(0,69),(2,72),(3,74),(5,69),(6,67),(8,72),(9,74),(10,77),(12,81),(13,79),(15,84)]]
    notes=tunes[rank]
    dt=[.143,.135,.133,.13,.126][rank]
    land=notes[-1][0]*dt
    for i,(slot,n) in enumerate(notes):
        s=slot*dt
        last=i==len(notes)-1
        d=.508 if last else (notes[i+1][0]-slot)*dt*.8
        harmony={67:64,69:65,72:69,74:70,77:72,79:76,81:77,84:81,86:81}[n]
        play(x,s,'horn',n,d,.68,-.21,color=1 if last else i%3)
        play(x,s+.009,'horn',harmony,d,.45,.32,color=0)
        play(x,s+.004,'bars',n+12 if n<=77 else n,d+.075,.32,.14)
        if last or (i%3==0 and land-s>.255):
            beat(x,s,'kick',.74)
            play(x,s,'bass',41 if last or i==0 else 36,.44,.84)
            beat(x,s,'snare',.39,-.17)
    for i,n in enumerate([53,57,60,62,67,72]):
        play(x,land+i*.006,'keys',n,.51,.46,-.54+.21*i)
    for j in range(4+rank):
        beat(x,land-(4+rank-j)*.052,'snare',.09+.038*j,.23)
    beat(x,land,'splash',.215,.38)
    # Palm claps in scattered groups, with small differences in hand cavity.
    for j in range(16+rank*7):
        s=land+u(.042,.72)
        t=time(.086)
        palm=noise(t,(u(690,1220),330,1),(2100,560,.7),(4040,1220,.44))
        put(x,s,palm*attack(t,.00051)*decay(t,.012),u(.086,.228),u(-.83,.83))
    if rank:
        for j,n in enumerate([77,81,84,86,89][:rank+1]):
            play(x,land+.115+j*.074,'bars',n,.113,.242,-.53+.26*j)
    if rank==4:
        # A short answer from the band after the winner's long high C.
        for n in [53,57,62,67,72]:
            play(x,land+.678,'keys',n,.125,.39)
        beat(x,land+.678,'kick',.64)
        beat(x,land+.671,'snare',.29,-.2)
        play(x,land+.678,'horn',77,.137,.57,.16,color=2)
    save(name,space(np.tanh(x*.82),.248,.83),[-14.9,-14.6,-14.3,-14.,-13.9][rank],-2.6)

def main():
    global DEST
    DEST=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    DEST.mkdir(parents=True,exist_ok=True)
    lane()
    hardware()
    cues()
    for rank,name in enumerate(['strike','more1','more2','more3','win']):
        celebrate(name,rank)
    info={name:music(name) for name in SCORES}
    (DEST/'music.json').write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':
    main()
