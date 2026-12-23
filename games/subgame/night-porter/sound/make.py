#!/opt/homebrew/bin/python3
"""Seven Keys Till Dawn. All sources, including the rooms, are made here."""
from pathlib import Path
import json
import sys
import time
import wave
import numpy as np

SR = 44100
TAU = 2*np.pi
F = np.float32
rng = np.random.default_rng(7120517)
U = rng.uniform
OUT = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
SCORE = {
    'title': (60,4,16), 'house': (60,4,24), 'near': (60,4,16),
    'lobby': (60,3,24), 'dawn': (60,4,14), 'stay': (60,4,12)
}
ROOMS = {}


def frames(d):
    return round(SR*d)


def timeline(d):
    return np.arange(frames(d), dtype=F)/SR


def blank(d):
    return np.zeros((frames(d),2), F)


def smooth(x):
    z = np.clip(x,0,1)
    return z*z*(3-2*z)


def arch(t, attack, release):
    return smooth(t/attack)*smooth((t[-1]-t)/release)


def rms(x):
    return float(np.sqrt(np.mean(x*x, dtype=np.float64)))+1.e-12


def wander(t, rate):
    # Correlated irregularities, with no corners in the trajectory.
    v = rng.standard_normal(4+int(t[-1]*rate)).astype(F)
    x = t*rate
    k = x.astype(np.int32)
    return v[k]+smooth(x-k.astype(F))*(v[k+1]-v[k])


def noise(t, *bands, sr=SR):
    # A bed of stochastic modes. Each triple is centre, bandwidth, amplitude.
    n = len(t)
    f = np.arange(n//2+1,dtype=F)*(sr/n)
    a = np.zeros_like(f)
    for c,b,g in bands:
        k = min(len(f),int((c+5*b)*n/sr)+1)
        a[:k] += (g/np.sqrt(b))*np.exp(-.5*((f[:k]-c)/b)**2)
    a *= smooth((f-24)/65)
    z = rng.standard_normal((len(f),2),dtype=F).view(np.complex64).ravel()
    y = np.fft.irfft(z*a,n=n)
    return y/rms(y)


def put(buf, pos, x, level=1, pan=0, loop=False):
    # Power pan. Wrap the whole event, including key release and pedal decay.
    i = frames(pos)
    if loop:
        i %= len(buf)
    elif i < 0:
        x = x[-i:]
        i = 0
    while len(x) and i<len(buf):
        n = min(len(buf)-i,len(x))
        buf[i:i+n,0] += x[:n]*(level*np.sqrt(1-pan))
        buf[i:i+n,1] += x[:n]*(level*np.sqrt(1+pan))
        if not loop:
            break
        i = 0
        x = x[n:]


def hall(x, wet, rt, loop=False):
    """Early wall returns followed by a diffuse, frequency-dependent decay."""
    if not wet:
        return x
    if rt not in ROOMS:
        ir = []
        t = timeline(rt)
        for side in range(2):
            h = np.zeros_like(t)
            for c,b,w,fall in [(380,330,.77,6),(1250,765,.59,8),(3300,1400,.33,14)]:
                h += noise(t,(c,b,1))*w*np.exp(-fall*t/rt)*smooth((t-.021)/.044)
            h /= np.linalg.norm(h)
            for j,dt in enumerate([.013,.022,.031,.043,.057,.074,.092]):
                k = frames(dt*U(.90,1.1))
                h[k] += ((-1)**(j+side))*.32*.85**j
            ir.append(h)
        ROOMS[rt] = ir
    mid = x.mean(axis=1)
    size = len(x) if loop else 2**int(np.ceil(np.log2(len(x)+frames(rt))))
    src = np.fft.rfft(mid,size)
    for i,h in enumerate(ROOMS[rt]):
        y = np.fft.irfft(src*np.fft.rfft(h,size),size)[:len(x)]
        x[:,i] += y*(wet*rms(mid)/rms(y))
    return x


def kenergy(x):
    # BS.1770 shelf and RLB filter, evaluated on overlapping blocks.
    n = 32768
    z = np.exp(-1j*np.linspace(0,np.pi,n//2+1))
    h = (1.530841230050347-2.650979995154729*z+1.169079079921586*z*z)/(
        1-1.663655113256020*z+.712595428073225*z*z)
    h *= (1-z)**2/(1-1.9891696736297957*z+.9891990357870394*z*z)
    y = np.zeros(len(x),F)
    for ch in x.T:
        a = np.pad(ch,(1024,n))
        for k in range(0,len(x),n-1024):
            m = min(n-1024,len(x)-k)
            b = np.fft.irfft(np.fft.rfft(a[k:k+n])*h)
            y[k:k+m] += b[1024:1024+m]**2
    return y


def loud(x, score):
    power = np.cumsum(np.r_[0., kenergy(x)],dtype=np.float64)
    n = min(len(x), frames(.4 if score else .1))
    step = frames(.1 if score else .005)
    p = (power[n::step]-power[:-n:step])/n
    if score:
        q = p[p>1.17e-7]
        value = q[q>q.mean()*.1].mean()
    else:
        value = p.max()
    return -.691+10*np.log10(value+1.e-17)


def cue(x,score):
    # Move the splice a few milliseconds to a shared, low-slope crossing.
    # A tiny smooth correction centres the crossing between samples. This
    # allows cold starts while retaining ringing instruments on both sides.
    n = frames(.093 if score else .025)
    edge = np.vstack((x[-n-1:],x[:frames(.014)]))
    cost = abs(edge[:-1]+edge[1:]).sum(1)+1.5*abs(np.diff(edge,axis=0)).sum(1)
    shift = 0 if not np.any(x[0]) else n-int(np.argmin(cost))
    x = np.roll(x,shift,axis=0)
    offset = (x[-1]+x[0])*.5
    window = smooth(np.linspace(1,0,frames(.005),dtype=F))[:,None]
    x[:len(window)] -= window*offset
    x[-len(window):] -= window[::-1]*offset
    return x


def save(name,x,level,wet=.18,rt=.58,loop=False,fade=.035):
    hall(x,wet,rt,loop)
    if loop:
        x = cue(x,name in SCORE)
    else:
        n = min(len(x)//3,frames(fade))
        x[-n:] *= smooth(np.linspace(1,0,n,dtype=F))[:,None]
        x[:40] *= smooth(np.linspace(0,1,40,dtype=F))[:,None]
    x *= 10**((level-loud(x,name in SCORE))/20)
    # A soft knee only for the tallest excursions. Keep intersample headroom.
    hot = abs(x)>.60
    x[hot] = np.sign(x[hot])*(.60+.18*np.tanh((abs(x[hot])-.60)/.18))
    with wave.open(str(OUT/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,0,'NONE',''))
        for a in np.array_split(x,max(1,len(x)//SR)):
            dither = rng.random(a.shape,dtype=F)-rng.random(a.shape,dtype=F)
            dither[np.abs(a)<1.e-8] = 0
            f.writeframesraw(np.rint(a*32767+dither).astype('<i2').tobytes())


def pitch(key):
    return 440*2**((key-69)/12)


def phase(hz):
    return (np.cumsum(hz,dtype=np.float64)*(TAU/SR) % TAU).astype(F)


def double(x):
    # Cubic interpolation for sources confined to the lower octaves.
    y = np.empty(len(x)*2,F)
    y[::2] = x
    z = np.pad(x,(1,2))
    y[1::2] = (9*(z[1:-2]+z[2:-1])-z[:-3]-z[3:])*.0625
    return y


STRINGS = {}


def felt(key, hold, touch=.65):
    # The same wires ring each time, with a fresh action and changing touch.
    if key not in STRINGS:
        STRINGS[key] = wire(key)
    soft, bright = STRINGS[key]
    t = timeline(hold+1.45)
    y = soft[:len(t)]+touch*bright[:len(t)]
    y *= smooth(t/(.024-.012*touch))*np.exp(-4.7*np.maximum(t-hold,0))
    y *= smooth((t[-1]-t)/.25)
    n = timeline(.18)
    y[:len(n)] += (.106*noise(n,(270,145,1),(1420,720,.48),(3200,1250,.24))*
                   np.exp(-32*n)*arch(n,.009,.04))
    i = frames(hold)
    y[i:i+len(n)] += .012*noise(n,(315,185,1),(1600,690,.3))*arch(n,.029,.1)
    return y/(rms(y[:frames(.36)])+.02)*.46


def wire(key):
    """Felt upright. Coupled strings, two decay rates and a wooden action."""
    f = pitch(key)*U(.9994,1.0006)
    t = timeline(5.8)[::2].copy()
    bright = np.zeros_like(t)
    y = np.zeros_like(t)
    stiff = .00013+.00018*(f/700)**1.7+.00013*(110/f)**2
    detune = U(.00075,.0018)
    for h in range(1, min(17,int(6900/f))):
        freq = f*h*np.sqrt(1+stiff*(h*h-1))
        # Hammer location and bridge resonances colour each note differently.
        body = .75+.37*np.exp(-((freq-510)/260)**2)+.25*np.sin(freq*.012)
        strength = body*abs(np.sin(.39*h)/.38)*h**(-1.35)*np.exp(-(h-1)*.31)
        p = t*(TAU*freq)+U(-.35,.35)
        rate = (.25+f*.00049)*h**.72
        a = np.exp(-rate*t)
        s = .67*np.sin(p)+.33*np.sin(p*(1+detune))
        if key>51:
            s = .81*s+.19*np.sin(p*(1-detune*.73))
        mode = strength*s*(.68*a*a+.32*a)*U(.91,1.09)
        y += mode
        bright += mode*(np.exp(.22*(h-1))-1)
    return double(y),double(bright)


def bow(key,d,kind='viola',rise=.65):
    # Delayed vibrato, slight scoop, moving bow pressure and independent colour
    # changes at the body resonances. Glass barely bends the pitch.
    t = timeline(d)[::2].copy()
    f = pitch(key)
    glass = kind=='glass'
    vibr = (.0008 if glass else .0034)*smooth(t/.88)
    vib = np.sin(t*TAU*U(4.3,5.25)+wander(t,1.8)*.53)
    drift = wander(t,2)*.0011+wander(t,17)*.00021
    p = phase(2*f*(1+drift+vibr*vib-.006*np.exp(-9*t)))
    y = np.zeros_like(t)
    for h in range(1, 5 if glass else min(19,int(6900/f))):
        hz = h*f
        body = (.46+.68*np.exp(-((hz-470)/190)**2)+.40*np.exp(-((hz-1100)/310)**2)
                +.54*np.exp(-((hz-2380)/650)**2))
        strength = [1,.20,.073,.016][h-1] if glass else body/h**1.09
        y += strength*np.sin(h*p+U(0,TAU))*(1+.095*wander(t,1.65+.13*h))
    y = y/rms(y)+noise(t,(730,490,1),(2750,1200,.62),sr=SR//2)*(.009 if glass else .038)
    return double(y*.36*arch(t,min(rise,d*.53),min(d*.47,1.65))*(1+.085*wander(t,1.2)))


def air(buf,gain,swells,cold=False):
    # Fixed-distance breeze behind the walls. Periodic noise, slow uneven gusts.
    t = timeline(len(buf)/SR)
    env = np.zeros_like(t)
    for center,width,a in swells:
        dt = (t-center+len(t)/(2*SR))%(len(t)/SR)-len(t)/(2*SR)
        env += a*np.exp(-.5*(dt/width)**2)
    for i,pan in enumerate([0,-.84,.85]):
        x = noise(t,(122,68,1),(265,105,.53),(476,78,.22),(1000,440,.091))
        x += noise(t,(193,9,1),(300 if cold else 289,12,.53),(594,18,.21))*.32
        put(buf,0,x*env,gain*[.75,.48,.51][i],pan)


def music(name):
    bpm,beats,bars = SCORE[name]
    d = bars*beats*60/bpm
    b = blank(d)

    def key(at,n,dur,g,pan=0):
        put(b,at,felt(n,dur,min(1,g+.16)),g,pan+(n-62)*.009,True)

    def thread(at,n,dur,g,pan=0,voice='viola',rise=.83):
        put(b,at,bow(n,dur,voice,rise),g,pan,True)

    if name in ('house','near'):
        # Two different perspectives on the same air column. Avoid regular
        # timing or any isolated attacks that would announce a lap of the loop.
        if name=='house':
            air(b,.31,[(1,4,.53),(10,3,.25),(21,4.2,.85),(30,1.9,.21),
                       (39,5,.49),(52,3,.55),(60,4.8,.72),(74,2.9,.34),(86,4,.67)])
            wisps = [(3,45,13,.21),(10,57,9,.11),(17,50,12,.19),(25,64,10,.086),
                     (36,48,14,.13),(41,60,8,.09),(54,45,14,.19),(57,53,10,.11),
                     (69,43,11,.14),(78,50,12,.14),(84,57,10,.17),(92,52,9,.067)]
        else:
            air(b,.17,[(0,5,.55),(14,5,.44),(23,3,.31),(34,4,.8),(48,4,.52),(57,3,.4)],True)
            wisps = [(60,38,13,.31),(2,57,12,.21),(6,58,11,.10),(10,45,12,.26),
                     (14,64,9,.13),(18,53,12,.19),(21,50,13,.25),(26,61,9,.13),
                     (31,62,12,.18),(34,38,14,.32),(38,57,10,.17),(42,63,10,.12),
                     (45,52,12,.24),(50,46,10,.17),(53,45,9,.22),(56,64,10,.12)]
            for start,n in [(1,69),(17,74),(29,76),(42,72),(57,69)]:
                x = felt(n,4,.3)[::-1].copy()
                t = timeline(len(x)/SR)
                put(b,start,x*arch(t,1.4,1.36),.132,U(-.4,.4),True)
        for at,n,length,g in wisps:
            thread(at,n,length,g,U(-.44,.44),'glass' if n>47 else 'viola',length*.49)
        # Leave pockets of stillness between movements in the walls.
        t = timeline(d)
        dips = [(7.1,1.7,.67),(14,1.2,.48),(31.6,3,.74),(45.7,2.3,.68),
                (66.9,2.8,.63),(78.1,1.4,.64),(92.5,1.1,.39)] if name=='house' else [
                (0,1.6,.71),(9.2,2.1,.51),(23.8,2.65,.65),(36.7,1.7,.38),(51.6,2.1,.61),(60.4,1.45,.43)]
        for at,w,depth in dips:
            delta = np.minimum(abs(t-at),d-abs(t-at))
            b *= (1-depth*np.exp(-.5*(delta/w)**2))[:,None]
        save(name,b,-19 if name=='house' else -18.6,.40,3.7,True)
        return

    # Each bass entry gives a pedal, an inner voice and two open right-hand
    # voicings. The top line is played separately, across these changes.
    if name=='title':
        chords = [(38,45,53,64),(36,43,52,57),(34,41,50,57),(33,40,50,55),
                  (38,45,53,60),(41,48,57,64),(43,50,58,65),(33,45,52,61),
                  (34,41,53,57),(36,43,52,62),(33,40,48,55),(38,45,53,60),
                  (31,43,50,58),(34,41,50,57),(33,45,52,62),(33,40,49,55)]
        tune = [
          '0:69 1.5:74 3:76','0:72 2.5:69','0:67 1.5:65','2:64 3:67',
          '0:69 1.5:74 3:76','0:77 2:76 3:72','0:70 1.5:69 3:67','0:64 2.5:61',
          '0:65 1:69 2.5:74','0:79 2:76 3.45:74','0:72 1.5:69 2.5:67',
          '0:65 2:64 3:62','0:58 2:65 3:69','0:67 1.5:65','0:64 2.5:62','0:61']
        lines = [(6,48,6,.25),(10,46,6,.24),(16,50,5,.27),(20,53,5,.26),
                 (23,55,6,.31),(27,52,5,.24),(31,50,6,.39),(35,48,6,.34),
                 (39,45,6,.30),(43,50,6,.35),(47,46,6,.28),(51,50,6,.23),(55,45,7,.18)]
        halos = [(2,74,9),(13,69,6),(20,77,7),(34,74,8),(46,69,8),(56,64,6)]
    elif name=='lobby':
        chords = [(34,41,50,57),(38,45,53,60),(36,43,52,57),(41,48,57,60),
                  (31,43,50,58),(38,45,53,57),(40,46,55,62),(33,40,49,55),
                  (38,45,53,60),(36,43,52,57),(34,41,50,57),(41,48,53,57),
                  (31,38,50,58),(33,40,48,55),(34,41,50,57),(36,43,52,58),
                  (41,48,57,64),(40,48,55,60),(38,45,53,60),(33,40,49,55),
                  (34,41,50,57),(31,38,50,57),(33,45,52,62),(38,45,53,64)]
        tune = ['','1.5:65','0:64','0:60','1:62 2:65','0:64 2:62','0:58','1:61',
                '0:69 1:74 2.4:76','0:72 2:69','0:67 1:65','1.5:64 2:65',
                '0:67 1:70 2:74','0:72 2:69','0:65 1:69 2:74','0:76 1.8:79',
                '0:81 2:77','0:76 1:72 2:67','0:69 1:74 2.4:76','0:73 2:69',
                '0:70 1.5:69','0:67 1:65','0:64 1.5:61','0:62']
        lines = [(-.4,57,2,.48),(.76,62,2.42,.58),(2.23,64,1.6,.46),
                 (3.1,60,3,.64),(5.1,57,2,.45),(6.1,55,2,.53),(7.18,53,4.7,.63),
                 (11.6,50,4,.53),(14.6,53,3.7,.51),(17.7,55,3.6,.46),(20.7,52,4,.39),
                 (23.7,50,4,.44),(26.6,48,4,.44),(29.6,46,4,.40),(32.6,45,4,.32),
                 (35.7,46,4,.42),(38.6,48,4,.43),(41.7,50,4,.5),(44.5,52,4.2,.56),
                 (47.4,53,4.3,.61),(50.4,55,4,.47),(53.5,57,4,.52),(56.6,52,4,.38),
                 (59.5,50,4.1,.38),(62.5,46,4.1,.34),(65.6,45,4,.30),(68.5,38,4,.27)]
        halos = [(1,69,8),(10,65,6),(23,69,8),(31,65,7),(38,72,8),(44,70,6),
                 (47,72,6),(50,67,6),(53,69,7),(60,65,7),(67,64,5)]
    elif name=='dawn':
        chords = [(41,48,57,64),(40,48,55,60),(38,45,53,60),(34,41,50,57),
                  (31,38,53,58),(36,43,52,62),(41,48,57,60),(45,52,55,60),
                  (34,41,53,57),(36,43,52,58),(38,45,53,60),(31,43,53,58),
                  (36,43,52,62),(41,48,57,64)]
        tune = ['0:69 1.5:74 3:76','0:72 2.5:69','0:67 1.5:65','0:62 2:60 3:57',
                '0:58 1.5:62 3:65','0:67 1.5:72 3:76','0:77 2:76 3:72',
                '0:69 2:67','0:69 1.5:74 3:76','0:79 2.5:76','0:77 2:72 3:69',
                '0:70 1.5:69 3:65','0:67 2:64 3:62','0:65']
        lines = [(-1,53,6,.30),(3,55,6,.33),(7,57,6,.32),(11,50,6,.3),(15,46,6,.35),
                 (19,48,6,.4),(23,53,7,.45),(28,52,5,.34),(31,50,6,.46),(35,52,6,.46),
                 (39,53,6,.48),(43,50,6,.33),(47,48,6,.32),(51,41,6,.3)]
        halos = [(0,72,7),(6,69,7),(12,65,7),(19,67,6),(22,72,7),(26,76,6),
                 (31,77,7),(35,76,7),(39,74,7),(43,70,6),(47,67,6),(51,69,6)]
    else:
        chords = [(38,45,53,60),(36,43,52,57),(34,41,50,57),(33,40,49,55),
                  (31,38,50,58),(29,41,48,57),(28,40,50,55),(33,40,49,58),
                  (34,41,50,57),(31,38,50,58),(33,40,49,55),(38,45,52,57)]
        tune = ['0:57 1.5:62 3:64','0:60 2.5:57','0:55 1.5:53','1:52',
                '0:58 2:62 3:65','0:64 2:60','0:58 1.5:55','0:52 2:49',
                '0:50 1.5:53 3:57','0:55 2:53','0:52 2.5:49','0:50']
        lines = [(-.8,38,7,.38),(5,36,5,.28),(9,34,5,.29),(13,33,5,.25),
                 (15,46,7,.36),(20,45,6,.39),(24,43,6,.34),(28,40,6,.29),
                 (32,38,6,.35),(36,34,6,.27),(40,33,5,.27)]
        halos = [(3,64,8),(14,61,6),(21,60,7),(29,58,8),(37,55,7)]
        put(b,45.7,door(False,1).mean(axis=1),.32,-.22,True)
    assert len(chords)==len(tune)==bars
    air(b,.012,[(0,6,1),(d*.37,7,.8),(d*.78,6,1)])
    # Change the left hand under each return of the melody. At a cadence,
    # let the singer breathe while the dampers close on the lower notes.
    bare = {'title':(0,3,7,15),'lobby':(0,3,7,11,22,23),'dawn':(3,7,13),
            'stay':(0,2,3,7,9,10,11)}[name]
    breath = {'title':(3,7,11,14,15), 'lobby':(7,15,19,22,23),
              'dawn':(3,7,11,12,13), 'stay':(3,7,10,11)}[name]
    for j,(root,fifth,mid,top) in enumerate(chords):
        at = j*beats
        scale = .77+.27*np.sin(j*np.pi/bars)**2
        if name=='stay':
            scale *= .79
        if j in breath:
            scale *= .78
        down = at+(.063 if j in breath else -.033)
        key(down,root,beats+.24,.66*scale,-.055)
        if j in bare:
            key(at+(.12 if j%2 else 1.26),mid,beats-.51,.33*scale,.06)
            continue
        if name=='lobby':
            # In the gathering the guests fall into step, in threes.
            key(at+.06,fifth,2.47,.28*scale,-.12)
            key(at+1.047,mid,1.77,.38*scale,.06)
            key(at+1.103,top,1.66,.33*scale,.19)
            if 8<=j<=19:
                key(at+2.056,fifth+12,.83,.21*scale,-.04)
        elif name=='stay':
            key(at+.18,fifth,3.46,.29*scale,-.11)
            key(at+2.13,mid,2.15,.33*scale,-.09)
        else:
            key(at+U(.52,.77),fifth,beats-.47,.34*scale,-.12)
            key(at+U(.98,1.10),mid,beats-.74,.35*scale,.06)
            key(at+(1.56 if name=='dawn' else U(1.77,2.19)),top,beats*.57,.295*scale,.19)
            if name=='dawn' or j in (4,6,8,9,11,12):
                key(at+3.48,mid if j%2 else fifth+12,1.6,.21*scale,.18)
    if name=='dawn':
        # The answer now drifts above the melody, as light as harmonics.
        for at,n in [(8.62,81),(9.78,77),(23.61,79),(27.45,81),(30.6,76),
                     (40.57,81),(41.67,77),(44.63,74),(48.59,72),(53.1,69)]:
            key(at,n,2.4,.218,.27)
    notes = [(j*beats+float(a),int(n)) for j,bar in enumerate(tune)
             for a,n in (s.split(':') for s in bar.split())]
    for i,(at,n) in enumerate(notes):
        gap = (notes[i+1][0] if i+1<len(notes) else d)-at
        v = (.82+.17*np.sin(at/d*np.pi)**2)*(.82 if at%beats>1.8 else 1)
        lag = U(.015,.079)
        if int(at//beats) in breath:
            lag += .055+.14*(at%beats)/beats
            v *= .82
        key(at+lag,n,min(gap+.39,3.8),v*U(.93,1.04),.018)
    for at,n,length,g in lines:
        thread(at,n,length,g,-.29,'viola',.38 if length<4 else .81)
    for at,n,length in halos:
        thread(at,n,length,.21 if name in ('lobby','dawn') else .13,.42,'glass',1.95)
    save(name,b,-18,.37,3.25,True)


# Foley. Excite resonant objects with a combination of band-limited impact,
# decaying modes and, where appropriate, a slower friction component.
OAK = [(158,1),(253,.76),(428,.61),(666,.39),(1050,.24),(1690,.11)]
PANEL = [(94,1),(148,.9),(219,.76),(331,.48),(457,.47),(785,.25),(1131,.19)]
BRASS = [(479,.54),(873,1),(1519,.58),(2192,.57),(3131,.29),(4600,.16)]
IRON = [(327,1),(574,.85),(978,.46),(1770,.43),(2709,.26),(3604,.21)]
STONE = [(318,.89),(583,1),(959,.78),(1273,.53),(1904,.39),(2841,.23)]
FELT = [(138,1),(230,.66),(336,.29),(474,.2)]
LINEN = [(440,253,.45),(1170,570,.92),(2550,1100,.67),(4690,1450,.27)]
WOOL = [(230,117,.76),(620,330,1),(1520,610,.54),(3000,970,.16)]
GRIT = [(265,135,.71),(756,333,.88),(1870,610,1),(3580,1120,.44)]


def hit(b,at,g,modes=OAK,scale=1,d=.17,attack=.005,grain=.48,pan=0,loop=False):
    t = timeline(d)
    ringing = np.zeros_like(t)
    for j,(f,v) in enumerate(modes):
        p = TAU*scale*f*U(.986,1.014)*t
        ringing += v*U(.74,1.18)*np.sin(p+U(-1,1))*np.exp(-(3.7+.52*j)*t/d)
    c = modes[1][0]*scale
    scrape = noise(t,(c,c*.58,1),(c*2.3,c*.94,.55),(c*4,c*1.4,.31))
    y = ringing+grain*2.15*scrape*np.exp(-8*t/d)
    y *= arch(t,attack,d*.28)
    put(b,at,y,g*.29,pan,loop)


def rub(b,at,d,g,bands=WOOL,pan=0,rise=.38,grain=.25,loop=False):
    t = timeline(d)
    x = noise(t,*bands)
    amp = wander(t,14)*.48+wander(t,71)*.29+wander(t,6)*.65
    x *= np.maximum(.07,1+grain*amp)
    start = smooth(t/(d*rise))
    # A trace of friction is already there when the gesture begins.
    if at==0:
        start += .105*smooth(t/min(.018,d*.16))*(1-start)
    x *= start*smooth((t[-1]-t)/(d*(1-rise)))
    put(b,at,x,g*.31,pan,loop)


def strain(b,at,d,f,end,g,pan=0,rough=.45):
    # Static friction breaks loose in erratic groups of short slips.
    t = timeline(d)
    load = wander(t,8)
    speed = U(38,64)*(1+rough*(.5*load+.29*wander(t,23)))
    pulses = (.5+.5*np.sin(phase(speed)))**4
    env = np.maximum(.03,1+rough*(load+1.26*pulses+.34*wander(t,94)))
    p = phase((f+(end-f)*smooth(t/d))*(1+.04*load+.013*wander(t,28)))
    y = (.64*np.sin(p)+.33*np.sin(2.04*p)+.18*np.sin(3.13*p))
    y += noise(t,(f*1.28,f*.45,1),(f*3,f,.47))*.64
    put(b,at,y*env*arch(t,d*.34,d*.6),.23*g,pan)


def steps():
    for kind,count,body in [('carpet',5,FELT),('wood',5,OAK),('tile',4,STONE)]:
        for i in range(1,count+1):
            b = blank(.30)
            a = U(.068,.109)
            s = U(.9,1.08)
            side = U(-.12,.12)
            rub(b,0,.15,.47,WOOL,side,.2)
            hit(b,.009,.95,FELT,s,.161,.015,.72,side)
            hit(b,a,.56,FELT,s*.74,.185,.025,.78,side)
            if kind=='carpet':
                pile = [(216,102,.7),(546,233,1),(1050,412,.42),(2100,642,.093)]
                rub(b,a*.46,U(.18,.24),.76,pile,-side,.41,.49)
                rub(b,a+.013,.11,.16,LINEN,.11,.5,.44)
            else:
                wood = kind=='wood'
                hit(b,.008,1.15,body,s,.173 if wood else .102,.009,.45 if wood else .74,side)
                if wood:
                    hit(b,.033,.55,PANEL,s*1.36,.173,.016,.24,-side)
                hit(b,a,.49,body,s*U(.82,.96),.127,.012,.61,-side)
                rub(b,.052,.178,.38 if wood else .54,GRIT,-side,.48,.49)
                if wood and i in (2,5):
                    strain(b,.063,.204,260+17*i,217,.63)
                if not wood:
                    hit(b,.038,.58,STONE,s*1.36,.123,.01,.71,-.36)
            save(f'step-{kind}{i}',b,{'carpet':-28.2,'wood':-27.1,'tile':-26.7}[kind]+U(-.65,.55),
                 {'carpet':.07,'wood':.15,'tile':.26}[kind],.58,fade=.04)


def door(opening,k):
    b = blank(.9 if opening else .7)
    s = [1,.91][k-1]
    if opening:
        hit(b,0,.55,IRON,s,.135,.009)
        hit(b,.042,.63,OAK,s,.165,.009)
        rub(b,.032,.21,.38,GRIT,.06,.44)
        hit(b,.133,.50,BRASS,s*.7,.13,.008)
        hit(b,.167,.87,PANEL,s,.32,.022)
        rub(b,.135,.728,.46,[(136,74,1),(345,183,.45),(887,421,.19)],-.11)
        strain(b,.178,.6,190*s,290*s,.44,.16,.29)
        strain(b,.39,.407,360*s,324*s,.16,-.23,.26)
        hit(b,.652,.24,IRON,s*.84,.146,.011)
    else:
        rub(b,0,.42,.43,WOOL,.08,.67)
        strain(b,.014,.294,278*s,183*s,.3,.19,.21)
        hit(b,.268,.42,IRON,s*.87,.138,.008)
        hit(b,.305,1.34,PANEL,s,.37,.013,.46)
        hit(b,.329,.52,OAK,s*.88,.208,.018)
        hit(b,.38,.6,IRON,s,.155,.009)
        hit(b,.42,.28,BRASS,s*.81,.14,.008)
    return b


def furniture():
    b = blank(.10)
    hit(b,0,.98,OAK,2.28,.075,.0065,.56)
    hit(b,.029,.46,IRON,1.41,.062,.004,.55)
    save('tap',b,-27.7,0,fade=.012)
    b = blank(.12)
    rub(b,0,.071,.48,GRIT)
    hit(b,.006,.52,BRASS,.77,.063,.004)
    hit(b,.041,.87,STONE,1.23,.067,.004,.69)
    hit(b,.059,.47,BRASS,1.08,.052,.003)
    save('switch',b,-25.7,.07,fade=.018)
    for k in (1,2):
        save('door-open'+str(k),door(True,k),-25.4,.21,.92,fade=.09)
        save('door-shut'+str(k),door(False,k),-25.2,.23,.92,fade=.08)
        b = blank(.6)
        rub(b,0,.38,.46,WOOL,-.12,.38,.6)
        strain(b,.009,.28,145*k,213*k,.84,-.13,.61)
        hit(b,.246,.53,OAK,.92*k,.155,.013)
        hit(b,.323,.84,PANEL if k==2 else OAK,.97,.24,.011)
        hit(b,.364,.44,OAK,1.25,.17,.009)
        save('wood'+str(k),b,-23.7)
    b = blank(.7)
    rub(b,0,.52,.85,LINEN,-.42,.41,.37)
    rub(b,.145,.4,.47,WOOL,.31,.35,.52)
    rub(b,.329,.343,.61,LINEN,.43,.28,.28)
    rub(b,.41,.19,.28,[(182,105,1),(390,187,.62)],.29)
    save('cloth',b,-24.6,.11)
    b = blank(.6)
    hit(b,0,.64,IRON,.74,.16,.008)
    rub(b,.03,.36,.64,GRIT,-.1,.45,.51)
    strain(b,.021,.39,534,771,.44,.1,.61)
    for j in range(8):
        hit(b,.092+.031*j,U(.05,.18),IRON,.88,.093,.006,.77,-.32+j*.09)
    hit(b,.351,.95,IRON,.82,.24,.007)
    hit(b,.367,.84,PANEL,.95,.206,.012)
    hit(b,.395,.36,BRASS,.65,.14,.008)
    save('bolt',b,-21.7,.24)
    b = blank(.4)
    paper = [(590,273,.55),(1620,666,1),(3540,1298,.92),(5910,1610,.42)]
    rub(b,0,.184,.49,paper,.26,.48,.44)
    rub(b,.06,.24,.66,LINEN,.05,.59,.36)
    rub(b,.168,.209,.68,paper,-.35,.33,.53)
    for j in range(7):
        hit(b,.109+j*.024,.14,STONE,U(1.1,1.9),.047,.006,.99,.20-.061*j)
    hit(b,.26,.42,FELT,2.16,.119,.016,.75,-.32)
    save('page',b,-25.6,.1)
    b = blank(.5)
    rub(b,0,.47,.77,[(345,190,1),(864,439,.82),(2230,896,.41)],.03,.27,.12)
    rub(b,.037,.271,.49,[(152,86,1),(373,90,.36)],-.17,.28,.26)
    rub(b,.224,.14,.21,LINEN,.2,.34,.48)
    save('blow',b,-23.5,.14)


def pendulum(b,at,tock=False,level=1):
    f = .78 if tock else .95
    hit(b,at,.75*level,OAK,1.62*f,.131,.006,.32,.09,True)
    hit(b,at+.016,.41*level,BRASS,f,.102,.005,.34,-.1,True)
    hit(b,at+.042,.20*level,IRON,f,.13,.008,.36,.05,True)


def mechanisms():
    b = blank(4)
    for i in range(4):
        pendulum(b,i,i%2,U(.91,1.03))
    save('ticks',b,-26.6,.33,.92,True)
    b = blank(.9)
    rub(b,0,.39,.29,GRIT)
    for i in range(6):
        hit(b,.011+.029*i+.004*i*i,.32,BRASS,.72,.102,.005,.33)
    hit(b,.303,.49,OAK,1.14,.23,.011)
    pendulum(b,.513,True)
    save('clock',b,-23.5,.2)
    for name in ('gate','lift'):
        b = blank(.8 if name=='gate' else 4)
        rub(b,0,.57,.51,GRIT,-.2,.38,.42)
        for j,at in enumerate([0,.089,.16,.231,.288,.351,.438,.552]):
            hit(b,at,.41 if j<7 else .98,BRASS,.69+U(-.05,.05),.213,.01,.47,-.25+.06*j)
            hit(b,at+.025,.48,IRON,.64,.155,.015,.55)
        strain(b,.078,.48,386,264,.48,.09,.39)
        hit(b,.542,.84,PANEL,.88,.239,.019)
        if name=='lift':
            t = timeline(3.21)
            p = phase(52+4*smooth(t/.78)-9*smooth((t-2.36)/.79)+.19*wander(t,3))
            hum = sum(np.sin(h*p)*g for h,g in [(1,.43),(2,1),(3,.67),(5,.36),(8,.16),(11,.084)])
            hum += noise(t,(147,56,1),(465,156,.49),(924,395,.15))*.59
            put(b,.53,hum*arch(t,.71,.77)*(.9+.091*np.sin(.071*p)),.187)
            for at in [.86,1.65,2.39,3.21]:
                hit(b,at,.32,PANEL,1,.34,.048,.62)
            strain(b,2.97,.59,339,182,.53,-.13,.37)
            hit(b,3.48,1.06,PANEL,.91,.48,.035)
            hit(b,3.56,.47,IRON,.72,.31,.016)
        save(name,b,-23.8 if name=='gate' else -22.6,.26,.92,fade=.075)


def cold_rooms():
    for k in (1,2):
        b = blank(1.2)
        for j,at in enumerate([0,.312,.702] if k==1 else [0,.359,.681]):
            v = [1,.84,.76][j]
            hit(b,at,v,PANEL,1.29-.08*k,.31,.029,.41)
            hit(b,at+.009,.49*v,OAK,1.26,.185,.024,.51)
            rub(b,at,.124,.2*v,WOOL)
        save('knock'+str(k),b,-21.8,.43,1.35,fade=.113)
    for i,(f,h) in enumerate([(168,252),(376,234),(129,110),(296,409)],1):
        b = blank(1.2)
        rub(b,0,.68,.41,[(157,78,1),(377,165,.5)],.12,.4,.42)
        strain(b,.013,.71,f,h,1,-.29,.74)
        strain(b,.34,.61,h*.87,f*.76,.72,.31,.82)
        # Fine splinter movement cuts through even when the beam is very low.
        t = timeline(.73)
        slip = np.maximum(0,wander(t,43)+.2)**2
        dust = noise(t,(961,345,.86),(1773,436,.61),(2423,440,.28))
        put(b,.082,dust*arch(t,.31,.36)*slip,.029 if f<200 else .013,.25)
        hit(b,U(.61,.82),.37,PANEL,U(.91,1.54),.36,.033,.58)
        save('creak'+str(i),b,-24,.51,1.35,fade=.15)
    b = blank(1.6)
    rubber = [(186,1),(293,.7),(519,.49),(864,.22)]
    rub(b,0,1.47,.4,WOOL,0,.19,.47)
    for j,at in enumerate([0,.133,.281,.455,.664,.932,1.277]):
        pan = -.67+j*.22
        rub(b,at,.17+j*.016,.55-.043*j,[(271,124,1),(727,331,.54)],pan,.31,.36)
        hit(b,at,.66-.055*j,rubber,1-.014*j,.138,.028,.71,pan)
    strain(b,1.13,.29,407,335,.34,.51,.23)
    hit(b,1.363,.43,PANEL,1.66,.209,.023,.53,.59)
    save('ball',b,-22.8,.26,.92,fade=.09)
    b = blank(2.4)
    for j,pan in enumerate([-.83,-.49,-.18,.28,.64,.83]):
        rub(b,.245*j,.97,[.39,.56,.73,.74,.52,.25][j],WOOL if j%2 else LINEN,pan,.4,.32)
    rub(b,.04,2.16,.67,[(127,62,1),(495,153,.48),(1073,409,.23)],0,.42,.16)
    hit(b,.86,.74,FELT,1,.32,.041,.62,-.17)
    hit(b,1.54,.39,FELT,.9,.31,.041,.62,.41)
    put(b,.276,bow(62,1.85,'glass',.83),.19,.16)
    save('guest',b,-18.6,.45,1.78,fade=.24)
    b = blank(3)
    rub(b,0,2.97,.56,[(473,183,1),(1360,590,.38),(2567,764,.28)],0,.16,.14)
    for at,d,pan in [(0,1.31,-.18),(1.19,1.76,.21)]:
        rub(b,at,d,.66,[(297,88,.8),(674,161,1),(1190,222,.45)],pan,.53,.16)
    rub(b,.3,2.66,.41,[(220,17,1),(408,31,.4)],-.32,.69,.27)
    save('line',b,-22,.39,1.35,fade=.25)


def ring(b,at,d,g,f,partials,rise=.04,pan=0,decay=4.4):
    t = timeline(d)
    y = np.zeros_like(t)
    for ratio,w in partials:
        p = TAU*f*ratio*t
        y += w*(.67*np.sin(p)+.33*np.sin(p*1.0027))*np.exp(-decay*t/d*ratio**.41)
    put(b,at,y*arch(t,rise,d*.31),g,pan)


def signs():
    b = blank(1.8)
    hit(b,0,.66,BRASS,.79,.114,.013)
    ring(b,.012,1.77,.54,1174.66,[(1,1),(1.526,.31),(2.12,.33),(2.609,.18),(3.807,.051)],.022)
    save('bell',b,-21.8,.33,1.35,fade=.14)
    b = blank(3)
    hit(b,0,.49,PANEL,1.33,.37,.05)
    ring(b,0,2.97,.59,pitch(50),[(.5,.42),(1,.79),(1.2,.37),(1.503,.33),
         (2.009,.58),(2.71,.46),(3.121,.41),(4.16,.29),(5.31,.15),(8.98,.163),(12.13,.113),(15.61,.092)],.095,decay=3.1)
    save('chime',b,-17.7,.55,2.31,fade=.23)
    b = blank(2)
    for at in (0,.764):
        for i in range(11):
            ring(b,at+.042*i,.55,.46,(694,858)[i%2]*U(.996,1.004),
                 [(1,1),(1.48,.34),(2.24,.26),(3.37,.055)],.014,(-.13,.12)[i%2],6.7)
        hit(b,at,.41,IRON,.72,.46,.06,.47)
    b *= (smooth(timeline(2)/.16)*smooth((2-timeline(2))/.51))[:,None]
    save('phone',b,-22.4,.65,1.78,fade=.32)
    for k,keys in enumerate([[(0,69),(.61,74),(1.24,76)],[(0,72),(.94,69)]],1):
        b = blank(2.6)
        for at,n in keys:
            t = timeline(2.6-at)
            x = felt(n,1.7,.36)[:len(t)]
            put(b,at,x*arch(t,.097,.62),.62-at*.093,.17*(k-1.5))
        save('piano'+str(k),b,-19.6,.65,2.31,fade=.31)
    # The missing object and its return complete one phrase between them.
    for name,d,notes,level in [
        ('find',1.4,[(0,69),(.28,74),(.57,76)],-19.8),
        ('home',2.2,[(0,72),(.41,69),(.92,67),(1.28,65)],-17.45),
        ('right',.9,[(0,53),(.127,60)],-24.3)]:
        b = blank(d)
        for i,(at,n) in enumerate(notes):
            t = timeline(d-at)
            put(b,at,felt(n,d-at,.34)[:len(t)]*arch(t,.092,(d-at)*.66),
                .61 if i==0 else .46,-.23+.15*i)
            ring(b,at,d-at,.183,pitch(n+12),[(1,1),(2.003,.24),(3.017,.06)],.157,.27,2.9)
        if name=='home':
            rub(b,0,2.18,.62,WOOL,.13,.31,.19)
            put(b,.026,bow(50,2.1,'viola',.55),.67,-.22)
            put(b,.19,bow(57,1.94,'glass',.63),.53,.28)
        if name=='right':
            ring(b,.106,.735,.087,pitch(72),[(1,.23),(2,.58),(3,.76),(4,.64),(5,.36)],.138,.17,2.5)
            rub(b,0,.65,.16,WOOL,-.26,.29,.13)
        if name=='find':
            rub(b,0,1.28,.36,LINEN,-.23,.48,.24)
        save(name,b,level,.38,1.35,fade=d*.19)
    b = blank(1.6)
    t = timeline(1.6)
    for i,(a,z) in enumerate([(221,205),(223,234),(111,98)]):
        p = phase(a+(z-a)*smooth(t/1.35)+.48*wander(t,3))
        put(b,0,(np.sin(p)+.28*np.sin(2*p)+.16*np.sin(3*p))*arch(t,.64,.91),
            .19,[-.37,.37,0][i])
    # In the forbidden gesture, the piano inhales as its tuning comes apart.
    reverse = felt(70,.15,.37)[::-1]
    put(b,0,reverse*arch(t,.57,.41),.27,-.19)
    rub(b,0,1.6,.57,[(384,125,.86),(1173,253,.48),(2200,621,.29)],.15,.48,.21)
    save('wrong',b,-18.65,.43,1.78,fade=.29)


def fire(name):
    loop = name=='hearth'
    d = 6 if loop else 1.2
    b = blank(d)
    t = timeline(d)
    for i,p in enumerate([-.61,.6,0]):
        f = noise(t,(120,67,.72),(370,193,.61),(984,440,.29),(2764,1095,.153))
        put(b,0,f*(1+.23*np.sin(TAU*t*(3+i)/d+i)),.103,p)
    # Quiet resin cracks. Both the excitation and reflections cross the seam.
    for _ in range(int(d*11)):
        at = U(0,d)
        p = U(-.72,.72)
        g = U(.19,.78)**1.5
        for j in range(rng.integers(1,4)):
            hit(b,at+j*.017,g/(1+j),STONE,U(.57,1.77),U(.038,.104),.006,.92,p,loop)
    if not loop:
        rub(b,0,1.14,1.32,[(176,95,1),(418,176,.66),(1120,583,.42)],.07,.41,.27)
        b *= arch(t,.09,.47)[:,None]
    save(name,b,-24.8 if loop else -21.6,.22,.92,loop,fade=.16)


def window():
    b = blank(8)
    air(b,.55,[(.2,1,.74),(2.71,.69,1),(5.76,1.04,.86)],True)
    t = timeline(8)
    for at,d,pan in [(-.87,2.5,-.68),(1.41,2.36,.43),(4.17,2.91,-.26)]:
        rub(b,at,d,.54,LINEN,pan,.46,.18,True)
        rub(b,at+.46,d*.65,.72,[(455,167,1),(1266,515,.57)],-pan,.36,.23,True)
    for c,p in [(394,-.5),(613,.4)]:
        put(b,0,noise(t,(c,13,1))*(1+.73*np.sin(3*TAU*t/8+p)),.062,p)
    save('wind',b,-24.6,.24,.92,True)


def radio():
    # Four bars of a 120 bpm parlour waltz, heard through cloth and static.
    b = blank(6)
    for j,(bass,a,c) in enumerate([(50,53,57),(43,53,58),(45,52,61),(50,53,57)]):
        at = 1.5*j
        put(b,at,felt(bass,.39,.5),.83,0,True)
        for off in (.51,1.018):
            for n in (a,c):
                put(b,at+off,felt(n,.125,.65),.37,0,True)
            rub(b,at+off-.02,.19,.39,LINEN,.06,.22,.27,True)
    for at,n,d in [(0,69,.62),(.52,74,.4),(.81,76,.32),(1.03,77,.52),
                   (1.5,74,.76),(2.19,70,.37),(2.51,67,.53),(3,64,.43),
                   (3.4,67,.24),(3.57,69,.49),(4,73,.57),(4.51,74,1.15),(5.58,65,.46)]:
        put(b,at,bow(n,d,'viola',.077),.86,0,True)
    t = timeline(6)
    # Cyclic wow and the narrow pass band of a small paper cone.
    a = b[:,0]
    idx = np.arange(len(a))+26*np.sin(TAU*t/3)+3*np.sin(TAU*t*19/6)
    a = np.interp(idx,np.arange(len(a)),a,period=len(a))
    f = np.fft.rfftfreq(len(a),1/SR)
    h = smooth((f-163)/320)*np.exp(-(f/2110)**2)*(1+.46*np.exp(-((f-1040)/290)**2))
    a = np.fft.irfft(np.fft.rfft(np.tanh(a*1.6))*h)
    b.fill(0)
    put(b,0,a/rms(a)*(.65+.24*np.sin(t*TAU/6)+.18*np.sin(t*TAU/3+2)))
    for p in (-.5,.5):
        put(b,0,noise(t,(733,510,1),(1935,923,.66),(3420,1560,.42)),.12,p)
    for _ in range(35):
        rub(b,U(0,6),U(.024,.15),U(.17,.51),GRIT,.13,.17,.56,True)
    save('radio',b,-23.6,.34,1.35,True)


def main():
    start = time.perf_counter()
    OUT.mkdir(parents=True,exist_ok=True)
    steps()
    furniture()
    mechanisms()
    cold_rooms()
    signs()
    fire('fire')
    fire('hearth')
    window()
    radio()
    print('Effects ready',round(time.perf_counter()-start,2),flush=True)
    info = {}
    for name,(bpm,m,bars) in SCORE.items():
        music(name)
        info[name] = dict(bpm=bpm,beats_per_bar=m,bars=bars,seconds=bars*m*60/bpm)
        print(name,round(time.perf_counter()-start,2),flush=True)
    (OUT/'music.json').write_text(json.dumps(info,indent=2)+'\n')


if __name__=='__main__':
    main()
