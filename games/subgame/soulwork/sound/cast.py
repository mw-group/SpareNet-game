#!/opt/homebrew/bin/python3
"""Lighter Than the Dead • V. Cold Foundry. Run with Python 3 and NumPy."""
from pathlib import Path
import sys
import wave
import numpy as np

SR = 44100
TAU = 2*np.pi
rng = np.random.default_rng(735901)
U = rng.uniform
out = Path(sys.argv[1] if len(sys.argv)>1 else 'out')
nframes = lambda d: round(d*SR)
db = lambda d: 10**(d/20)


def curve(x, y):
    """Evenly spaced breakpoints, in normalized time."""
    if np.isscalar(y):
        return y
    return np.interp(x, np.linspace(0, 1, len(y)), y)


def ramp(x):
    return .5-.5*np.cos(np.pi*np.clip(x, 0, 1))


def edges(t, attack, release):
    return ramp(t/attack)*ramp((t[-1]-t)/release)


def unit(x):
    return x/(np.mean(x*x)**.5+1e-12)


def band(d, freq, width):
    """Radiation of a cluster of modes. Width is fractional, at half power."""
    n = nframes(d)
    f = np.fft.rfftfreq(n, 1/SR)
    w = np.exp(-1.38*((f-freq)/(freq*width))**2) * np.minimum(f/60, 1)
    return unit(np.fft.irfft(np.fft.rfft(rng.normal(size=n))*w,n))


def spectrum(n, phone=False):
    """Squared BS.1770 K-weighting at 44100 Hz, for block power metering."""
    f = np.fft.rfftfreq(n,1/SR)
    z = np.exp(-1j*TAU*f/SR)
    h = (1.5308412300503476-2.650979995154729*z+1.1690790799215869*z*z)/(
        1-1.6636551132560204*z+.7125954280732254*z*z)
    h *= (1-2*z+z*z)/(1-1.9891696736297957*z+.9891990357870394*z*z)
    if phone:
        h *= (1+(300/np.maximum(1,f))**4)**-.5
    return abs(h)**2


def power(a, phone=False):
    n = 1 << (len(a)+1023).bit_length()
    w = spectrum(n,phone)**.5
    return np.sum(np.fft.irfft(np.fft.rfft(a,n,axis=0)*w[:,None],n,axis=0)[:len(a)]**2,axis=1)


def loud(a):
    p = power(a)
    size = SR//10
    if len(p)<size*4:
        p = np.pad(p,(0,size*4-len(p)))
    p = p[:len(p)//size*size].reshape(-1,size).mean(1)
    e = np.convolve(p,np.ones(4)/4,'valid')
    e = e[e>1.17e-7]
    return -.691+10*np.log10(e[e>=e.mean()*.1].mean())


def follow(a):
    # Measure the warning in the centre as well as at the stereo edges.
    p = power(a,True)*.4+power(a.mean(axis=1,keepdims=True), True)*1.2
    i = np.arange(0,len(a),SR//100)
    j,k = np.maximum(i-1160,0),np.minimum(i+1160,len(a))
    q = np.r_[0,p.cumsum()]
    lv = -.691+10*np.log10((q[k]-q[j])/(k-j)+1e-15)
    shape = np.interp(i/len(a),[0,.17,.58,.82,1],[.1,-.2,-.65,.1,1.25])
    gain = -18.82+shape-lv
    gain = np.convolve(np.pad(gain,2,mode='edge'),[.05,.2,.5,.2,.05],'valid')
    return a*db(np.interp(np.arange(len(a)),i,gain))[:,None]


def ride(a, movement):
    """Set the centre-channel friction bed before applying the scored gestures."""
    # Raised cosine metering keeps the gain continuous, including around
    # short rib contacts. Use the same gain for both channels.
    step = nframes(.001)
    for width in (25,15,11,9):
        p = power(a.mean(axis=1,keepdims=True),True)
        i = np.arange(0,len(p),step)
        w = np.hanning(width)
        e = np.add.reduceat(p,i)/np.diff(np.r_[i,len(p)])
        mean = np.convolve(np.pad(e,width//2,mode='reflect'),w/w.sum(),'valid')
        level = 10*np.log10(mean+1e-14)-.691
        gain = np.interp(np.arange(len(a)),i+step/2,-23.8-level)
        a *= db(gain)[:,None]
    # Offset the energy lost to the tiny de-click taper at the cut.
    t = (len(a)-np.arange(len(a)))/SR
    return a*db(movement+4.4*ramp(1-t/.0018))[:,None]


def master(a, target, loop, name, movement):
    # Short direct and reflected paths only. No diffuse reverb tail.
    b = a.copy()
    for dt,amp in [(.0067,.105),(.0108,-.072),(.0152,.058),(.0231,.04),(.037,-.022),(.049,.014)]:
        for ch in range(2):
            k = nframes(dt*(1+ch*.081))
            b[k:,ch] += a[:-k,1-ch]*amp
            if loop:
                b[:k,ch] += a[-k:,1-ch]*amp
    n = len(b)
    m = n if loop else 1 << (n+4095).bit_length()
    f = np.fft.rfftfreq(m,1/SR)
    w = (1+(31/np.maximum(f,.01))**6)**-.5 * np.exp(-(f/12600)**6)
    # Heavier surfaces absorb upper partials fastest. Leave space for
    # the next telegraph, particularly above the short legs and blade bite.
    if name in ('mis-hit-low','mis-hit-high') or name.startswith('trim-cuts'):
        cutoff = 2100 if name=='mis-hit-low' else 3150 if name=='mis-hit-high' else 5870
        w /= np.sqrt(1+(f/cutoff)**4)
    b = np.fft.irfft(np.fft.rfft(b,m,axis=0)*w[:,None],m,axis=0)[:n]
    if loop:
        # Suppress the sub-millisecond pre-response of the distance filter
        # identically at all sixteen strokes, including the wrap.
        t = np.arange(nframes(.65))/SR
        b *= np.tile(edges(t,.0017,.055),16)[:,None]
    else:
        release = .00016 if movement is not None else .0025 if target is None else .009
        b *= edges(np.arange(n)/SR,.00032,release)[:,None]
    if movement is not None:
        a = ride(b,movement)
    elif target is None:
        a = follow(b)
    elif name=='mis-heart':
        # Keep the hum present even on one small speaker.
        mono = b.mean(axis=1,keepdims=True)
        phone = -.691+10*np.log10(power(mono,True).mean())
        a = b*db(target-phone)
    else:
        a = b*db(target-loud(b))
    # Let the contact through ahead of the body. A shared gain preserves
    # stereo placement. Smooth the gain over 3 ms before the soft knee.
    ceiling = .744
    quick = ('strike-high','strike-low','strike-alone','trim-cuts')
    wide = ('ladle-strikes','strike-ring','mis-hit-low','mis-hit-high')
    if name.startswith(quick+wide):
        d = .009 if name.startswith(quick) else .018
        ceiling = .79-.204*ramp((np.arange(n)/SR-.45*d)/(.55*d))
    for _ in range(7):
        pk = abs(a).max(1)/ceiling
        if pk.max()<.48:
            return a
        stride = 33
        env = np.maximum.reduceat(pk,np.arange(0,n,stride))
        hold = np.lib.stride_tricks.sliding_window_view(np.pad(env,(2,1),mode="edge"),4).max(1)
        env = np.interp(np.arange(n),np.arange(len(env))*stride,hold)
        scale = (1+(.68*env)**4)**(-.25)
        y = a*(scale/(1+(pk*scale)**6)**(1/6))[:,None]
        if target is None or name=='mis-heart':
            return y
        err = target-loud(y)
        if abs(err)<.035:
            break
        a *= db(1.22*err)
    return y


# Ratios, relative velocity, decay times in seconds, and pitch of the first mode.
# The last few modes of lead lose energy before the main compression is over.
MATERIAL = {
    'lead': (157, [(1,1,.040),(1.61,.79,.029),(2.84,.7,.022),(3.67,.49,.018),
                   (5.26,.53,.016),(7.15,.32,.009),(9.53,.24,.008),(15.3,.18,.004)]),
    'haft': (366, [(1,.87,.036),(1.54,.43,.018),(2.67,.73,.022),(4.98,.4,.017),
                  (6.39,.32,.011),(9.92,.24,.007)]),
    'iron': (1174.66, [(1,1,.062),(1.017,.38,.049),(1.93,.51,.032),(2.64,.38,.024),
                       (3.83,.25,.021),(5.26,.16,.013)]),
    'bowl': (440, [(1,1,.086),(1.036,.55,.078),(1.81,.74,.064),(2.97,.51,.038),
                   (3.08,.34,.032),(4.45,.37,.045),(6.57,.26,.024),(8.16,.18,.026)]),
    'blade': (1568, [(1,.73,.034),(1.23,.33,.018),(1.71,.62,.031),(2.58,.39,.017),
                     (3.49,.32,.013),(4.72,.15,.011)]),
    'rib': (764, [(1,.8,.020),(1.65,.65,.015),(2.6,.5,.009),(4.64,.36,.006),
                  (6.34,.3,.006),(8.04,.15,.0035)]),
    'stone': (94, [(1,1,.069),(1.28,.69,.056),(2.03,.48,.044),(3.72,.44,.029),
                   (4.86,.31,.022),(7.6,.25,.018),(11.06,.21,.009)]),
}


class Sound:
    def __init__(self, name, duration, target=None, loop=False):
        self.name,self.target,self.loop = name,target,loop
        self.a = np.zeros((nframes(duration),2))
        self.movement = None

    def swell(self, *points):
        """Time in seconds and dB above the bed. Last point leads into contact."""
        t = np.arange(len(self.a))/SR
        self.movement = np.interp(t,*zip(*points))

    def accent(self, at, duration, lift, attack, release):
        t = np.arange(len(self.a))/SR-at
        self.movement += lift*ramp(t/attack)*ramp((duration-t)/release)

    def put(self, at, x, pan):
        i = nframes(at)
        p = curve(np.linspace(0,1,len(x)),pan)
        y = x[:,None]*np.column_stack((1-p*.8,1+p*.8))
        if self.loop:
            j = min(len(x),len(self.a)-i)
            self.a[:len(x)-j] += y[j:]
        j = min(len(x),len(self.a)-i)
        if j>0:
            self.a[i:i+j] += y[:j]

    def hit(self, at, mat, vol=1, pitch=1, pan=0, damp=1, grit=.36):
        base,modes = MATERIAL[mat]
        d = max(.028,5.6*modes[0][2]*damp)
        t = np.arange(nframes(d))/SR
        hard = mat in ('iron','bowl','blade')
        x = np.zeros_like(t)
        # The first millimetre of contact compresses, then the pitch relaxes.
        clock = t+(.018 if hard else .17)*.008*(1-np.exp(-t/.008))
        for ratio,gain,tau in modes:
            f = base*ratio*pitch*U(.998,1.002)
            if f>14000:
                continue
            k = nframes(tau*damp*5.5)
            x[:k] += gain*U(.84,1.14)*np.exp(-t[:k]/(tau*damp))*np.sin(
                TAU*f*clock[:k]+U(-1.5,1.5))
        # Non-resonant crushing and edge crack, correlated with the contact.
        for f,tau,amount in [(base*1.63,.024,1.16),(base*4.1,.011,1.14),(3560,.0035,.94)]:
            freq = min(6900,f*pitch)
            dt = tau*damp
            l = min(d,dt*5)
            z = band(l,freq,1.23)
            x[:len(z)] += grit*amount*z*np.exp(-t[:len(z)]/dt)
        self.put(at,vol*x*edges(t,U(.00025,.00081),.004),pan)

    def weight(self, at, vol=1, size=1, pan=0):
        self.hit(at,'lead',vol,1/size,pan,1.12*size,.64)
        self.hit(at+.0014,'stone',vol*.76,1/size,pan,1.15*size,.54)
        self.hit(at+.0037,'lead',vol*.53,1.46/size,-pan*.5,.75*size,.82)
        # Flex below the block, audible on headphones.
        t = np.arange(nframes(.49))/SR
        self.put(at,vol*edges(t,.002,.045)*np.exp(-t/(.077*size))*
                 np.sin(TAU*(56*t+ .39*(1-np.exp(-t/.011)))/size),pan)

    def rub(self, at, d, vol, freq, bands, rate=0, pan=0, edge=.004, uneven=.38, rush=.45):
        """Friction or flow through moving formants. Drive resonances with a
        jittered train of slips or with continuous irregular pressure."""
        n = nframes(d)
        t = np.arange(n)/SR
        u = t/d
        if np.isscalar(rate) and rate==0:
            x = rng.normal(size=n)
        else:
            speed = curve(u,rate)
            v = np.cumsum(speed/SR*(1+uneven*curve(u,rng.normal(size=max(4,round(d*86))))))
            slips = np.flatnonzero(np.diff(np.floor(v+.84))>0)+1
            # Continuous contact under the slips keeps the tension audible.
            floor = .14
            if self.movement is not None:
                floor = .58+rush*ramp((at+t-len(self.a)/SR+.135)/.115)
            x = rng.normal(size=n)*floor
            x[slips] += U(.52,1.48,len(slips))*np.sqrt(n/max(len(slips),1))
        # 75 percent overlap. Widths are relative to each resonance.
        block,hop = 2048,512
        p = np.arange(-block+hop,n,hop)
        pos = np.clip((p+block//2)/n,0,1)
        w = np.hanning(block)**.5
        f = np.fft.rfftfreq(block,1/SR)
        b = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(
            np.pad(x,(block-hop,block)),block)[::hop][:len(p)]*w)
        fc = curve(pos,freq)*curve(pos,U(.976,1.024,max(3,int(d*35))))
        z = f[None,:]/fc[:,None]
        h = np.zeros_like(z)
        for ratio, width, gain in bands:
            h += gain/(1+((z/ratio-1)/width)**2)
        h *= np.minimum(f/180,1)**2 * np.exp(-(f/8250)**4)
        frames = np.fft.irfft(b*h/np.sqrt(np.mean(h*h,axis=1,keepdims=True)))*w
        y = np.zeros(n+2*block)
        for idx,k in enumerate(p):
            y[k+block:k+2*block] += frames[idx]
        y = y[block:block+n]*.5
        # A warning carries right up to contact. Only taper the last few
        # samples of a moving surface that runs to the cut.
        cut = self.movement is not None and nframes(at)+n >= len(self.a)-1
        self.put(at, curve(u,vol)*edges(t,edge,.00018 if cut else edge)*y,pan)

    def couple(self, material, pitch, amount, decay, span=None):
        """Drive a second object with the actual contact waveform. Keep the
        resonance local to the gesture, even when it precedes a separate hit."""
        base, modes = MATERIAL[material]
        start,end = (0,len(self.a)) if span is None else tuple(map(nframes,span))
        src = self.a[start:end]
        n = len(src)
        t = np.arange(nframes(5*modes[0][2]*decay))/SR
        ir = np.zeros(len(t))
        for ratio,gain,tau in modes:
            ir += gain*np.exp(-t/(decay*tau))*np.sin(TAU*base*pitch*ratio*t)
        m = 1 << (n+len(t)).bit_length()
        y = np.fft.irfft(np.fft.rfft(src,m,axis=0)*np.fft.rfft(ir,m)[:,None],m,axis=0)[:n]
        # Normalize the amount of energy returned to the vibrating surface.
        y *= amount*np.sqrt(np.mean(src*src)/np.mean(y*y))
        src += edges(np.arange(n)/SR,.001,.003)[:,None]*y

    def save(self):
        b = master(self.a,self.target,self.loop,self.name,self.movement)
        # Dither active samples only. Leave intentional silence black.
        d = (rng.random(b.shape)-rng.random(b.shape))*np.minimum(1,abs(b)*32768)
        with wave.open(str(out/(self.name+'.wav')),'wb') as file:
            file.setparams((2,2,SR,0,'NONE','not compressed'))
            file.writeframes(np.rint(b*32768+d).astype('<i2').tobytes())


# Frequency ratio, half width, and coupling of each contact surface.
OAK = [(1,.105,1),(1.64,.13,.65),(2.87,.11,.55),(4.75,.18,.24)]
MASS = [(1,.38,1),(2.14,.26,.61),(3.38,.31,.36),(5.1,.17,.17)]
RIM = [(1,.065,1),(1.81,.055,.65),(2.97,.084,.47),(4.45,.07,.29)]
EDGE = [(1,.14,.61),(1.72,.085,1),(2.65,.09,.47),(3.58,.12,.38)]
BOW = [(1,.21,1),(1.49,.14,.69),(2.38,.19,.36)]
ROD = [(1,.08,1),(1.68,.086,.73),(2.63,.14,.51),(3.61,.09,.29)]


def hammer(s, at, high, vol=1, far=False):
    ratio = 1 if high else .75
    p = -.19 if high else .19
    s.weight(at,vol*(.82 if high else 1),.89 if high else 1.15,p)
    s.hit(at+.0004,'haft',vol*.85,1.2*ratio,p,.9,.74)
    s.hit(at+.001,'iron',vol*((1.35 if high else .85) if far else (.76 if high else .62)),ratio,p,1 if far else .75,.4)
    s.hit(at+.006,'lead',vol*.52,2.8*ratio,p,1.03,.87)
    # The same block answers both heads.
    s.rub(at,.19,[vol*.86,vol*.38,vol*.08,0],[305,223,178],MASS,pan=p,edge=.003)


def fall(s, at, d, high):
    if high:
        # One tight accelerating edge, lightly crossed by the iron eye.
        s.rub(at,d,[.65,.78,1,1.8,2.5],[982,1035,1220,1620,2130],BOW,
              pan=[-.34,-.29,-.08],edge=.0014)
        s.rub(at,d,[.45,.35,.12,.4],[1150,1190,1220],ROD,[153,205,377],-.22)
        s.rub(at,d,[.26,.45,.95],[550,385,236],MASS,pan=-.16)
    else:
        # Heavy haft twists twice against the socket as it accelerates.
        s.rub(at,d,[.91,.62,1.1,.81,1.8,2.6],[490,427,445,534,785],MASS,
              pan=[.37,.26,.03],edge=.0014)
        s.rub(at,d,[.62,.85,.22,.71,.46,.26],[720,586,456],OAK,[44,69,121,285],.22)
        for i in (0,.37):
            s.hit(at+i*d,'haft',.95,1.36,.2,.82)


def strikers():
    for i in (1,2):
        s = Sound('strike-lifts'+str(i),.55)
        for j in (0,1):
            p = (.24 if j else -.24)
            dt = U(.009,.02)*j
            s.hit(dt,'iron',1.26,1-j*.25,p,.76)
            s.hit(dt,'lead',1.3,1.5,p,.63,.72)
            s.rub(dt,.46,[.86,.37,.63,.72,.26],[397,442,660,722],OAK,
                  [54,105,74,183],[0,p],uneven=.6)
            s.rub(.03,.52,[.22,.32,.46,.22,.17],(1210-308*j)*np.array([1,1.12,1.16,1.16]),
                  ROD,pan=p)
            s.hit(.434+dt,'haft',.83,1.21-j*.22,p,.81)
        s.couple("haft",1.51,.46,.56)
        s.save()
        for high in (True, False):
            s = Sound(('strike-high' if high else 'strike-low')+str(i),.6,-18)
            hammer(s,0,high)
            s.save()

    for high in (True,False):
        s = Sound('strike-falls-'+('high' if high else 'low'),.35)
        s.swell((0,0),(.13,.35),(.23,1.65),(.287,4.1),(.35,8.65))
        fall(s,0,.35,high)
        s.save()
    s = Sound('strike-both',1.30)
    s.swell((0,0),(.42,1.1),(.75,3.15),(.77,0),(1,0),(1.16,2.4),(1.3,8.4))
    for j,p in enumerate((-.44,.44)):
        s.hit(.009*j,'iron',.95,1-j*.25,p,.93)
        s.rub(0,.84,[.75,.48,.6,.45,.24,.17],[332,453,489,644,807],OAK,
              [42,75,87,105,153],[p,p*1.22,.11*p])
        s.rub(.30,.71,[.28,.54,.35,.38,.34],[875+271*j,1010+238*j,1050+166*j],
              ROD,pan=[p,.07*p])
        fall(s,1,.35,j==0)
    s.couple('haft',1.01,.57,.68,(0,.68))
    s.couple('iron',.96,.61,.30,(.605,.956))
    s.save()
    s = Sound('strike-ring',1.1,-16)
    hammer(s,0,True,.89)
    hammer(s,.003,False,1.14)
    s.weight(.004,1.5,1.41)
    # Compression travels in both directions under the stone.
    for p in (-1,1):
        s.rub(.003,.77,[1.57,1,.62,.48,.29,.12,0],[491,409,328,208,107],
              MASS,[301,169,132,75],[0,p*.35,p*.85],.006)
        s.rub(.01,1.04,[1.23,.8,.59,.26,.09,0],[118,76,62,40],MASS,pan=.22*p)
        for j in range(8):
            f = (j+1)/9
            s.hit(.043+f**1.7*.51+U(0,.018),'lead',.56*(1-f),U(1.9,3.6),p*f,1.45)
    s.save()
    s = Sound('strike-amiss',1.2,-18.8)
    s.weight(0,1,1.28)
    s.hit(.006,'haft',.6,.77)
    for at,vol in [(.233,.5),(.318,.28),(.433,.36),(.472,.12)]:
        s.hit(at,'iron',vol,.744,.31,.56)
        s.hit(at,'stone',vol*1.3,1.52,.31,.51)
    s.rub(.26,.21,[0,.23,.06],[642,381],OAK,67,.25)
    # Leave a full rest on the expected answer, even after stone reflections.
    s.a *= ramp((.59-np.arange(len(s.a))/SR)/.075)[:,None]
    s.save()
    s = Sound('strike-alone',.9,-18.5)
    hammer(s,0,True)
    s.rub(.67,.14,[0,.087,.052,0],[517,438,365],OAK,[118,57,35],-.17)
    s.hit(.743,'haft',.067,.92,-.21,.7)
    s.save()
    for i in (1,2):
        s = Sound('strike-dies'+str(i),1.6,-17.8)
        p = .33*(-1)**i
        s.hit(0,'iron',.84,1 if i==1 else .75,p,1.1)
        s.weight(0,.57,.86,p)
        at = U(.203,.272)
        for j in (0,.083,.134):
            s.hit(at+j,'haft',.68*np.exp(-j*14),1.04,p*.4,1,.57)
        s.rub(.37,.63,[0,.085,.21,.5],[466,360,254,153],MASS,[33,45,110],[p,0])
        s.weight(.96+.074*(i-1),1.37,1.37,-.13)
        s.weight(1.114+.052*(i-1),.46,.97,-.3)
        s.save()
    s = Sound('strike-far',10.4,-32,True)
    for j in range(16):
        hammer(s,.65*j,j%2==0,U(.94,1.05),True)
    # Circular filtering preserves the exact 16-beat period.
    f = np.fft.rfftfreq(len(s.a),1/SR)
    s.a = np.fft.irfft(np.fft.rfft(s.a,axis=0)/(1+(f[:,None]/1180)**4),axis=0)
    s.save()


def skin(s, at, vol):
    # A front runs along the freezing sheet and makes little facets.
    for t in [0,.021,.034,.078,.112,.127]:
        s.hit(at+t,'lead',vol*U(.38,1),U(3.2,5.2),U(-.27,.27),.38,.72)


def drop(s, at, vol, pan, pitch=1):
    s.hit(at,'lead',vol,1.95*pitch,pan,.81,.22)
    s.rub(at,.119,[.88*vol,.49*vol,0],[581*pitch,307*pitch,187*pitch],MASS,pan=pan)
    s.hit(at+.003,'bowl',vol*.29,pitch,pan,.47,.12)


def sheet(s, at, vol, d):
    s.weight(at,vol,1.05)
    s.rub(at,d,[vol*1.05,vol*.82,vol*.61,vol*.34,vol*.28,0],[403,315,215,182],
          MASS,pan=[-.23,.4],edge=.003)
    for j in range(28):
        pos = j/28
        s.hit(at+pos*d*.9,'lead',vol*(1-pos)*U(.19,.56),
              U(.9,1.69),pos*.65-.26,U(.56,1.04),.55)
    skin(s,at+d*.92,vol*.21)


def ladler():
    s = Sound('ladle-back',1.1)
    s.swell((0,0),(.7,0),(.89,2.45),(1.1,7.0))
    s.hit(0,'bowl',1.98,1,.14,.98)
    s.rub(0,1.1,[.74,.56,.76,.83,1.27,1.52],[447,492,626,765,969,1250],[(1,.19,1),(1.82,.116,.62),(2.95,.14,.39)],
          pan=[.1,.38,-.17])
    s.rub(0,1.05,[.67,.72,.84,.96,.83,.29],[440,466,511,584,709],RIM,
          [122,175,210,345],.18,uneven=.69)
    s.rub(.83,.27,[.1,.83,1.47],[1004,1230,1570],BOW,pan=[.34,0])
    s.couple('bowl',1,.78,.40,(0,.79))
    s.save()
    s = Sound('ladle-pours',1.2,-18.1)
    sheet(s,0,1,.89)
    s.save()
    s = Sound('ladle-over',.8)
    s.swell((0,0),(.29,0),(.55,2.6),(.8,7.55))
    s.hit(0,'haft',1.56,1.21,-.17,.96)
    s.hit(.019,'bowl',1,1,-.14,1.26)
    s.rub(0,.59,[.7,.44,.29,.31,.41],[905,807,600,692,837],RIM,[66,88,55],[-.29,.18])
    s.hit(.25,'haft',3.4,1.44,.06,.76)
    s.rub(.233,.567,[.21,.54,.34,.77,1.12],[403,515,660,521,377],OAK,
          [75,51,73,196],.1)
    s.rub(.537,.263,[.23,.65,1.37],[750,948,1460],RIM,pan=[.24,0])
    s.couple('bowl',.997,.65,.49,(0,.5))
    s.accent(.25,.031,8.34,.001,.004)
    s.save()
    s = Sound('ladle-strikes',.8,-18)
    s.weight(0,1,1.14)
    s.hit(.001,'bowl',1.34,.994,.02,.85,.62)
    s.hit(.009,'haft',.58,.88,.1,.92)
    s.rub(.004,.19,[.62,.24,0],[651,433],RIM)
    s.save()
    s = Sound('ladle-fills',1.6,-21)
    s.hit(0,'bowl',.81,1,.08,1.35)
    s.rub(0,.66,[.24,.59,.53,.19],[854,613,430,230],RIM,[152,126,98,62],.08)
    s.rub(.276,1.04,[.06,.39,.5,.32,.17,.52],[377,240,179,138,218],MASS)
    s.rub(1.19,.199,[0,.46,.77,0],[284,527,413],RIM)
    s.hit(1.30,'haft',.67,.85,.17)
    s.hit(1.305,'bowl',.75,.94,.14,.68)
    drop(s,1.473,.93,-.12)
    s.save()
    for i in range(1,4):
        s = Sound('ladle-walks'+str(i),.45,-25)
        p = (-1)**i*.14
        s.weight(0,1,U(.83,1.03),p)
        s.rub(0,.131,[.37,.29,0],[823,355],OAK,143,p)
        at = [.116,.086,.132][i-1]
        s.hit(at,'bowl',U(.54,.73),U(.985,1.015),-p,1.02)
        s.hit(at,'haft',.39,.77,-p)
        s.save()
    for i in (1,2):
        s = Sound('ladle-near'+str(i),1.4,-29)
        p = .16*(-1)**i
        s.hit(0,'haft',.22,.88,p)
        s.rub(0,.45,[.14,.21,.03],[388,474],OAK,71,p)
        s.rub(.28,.58,[.03,.17,.22,.05],[383,456,577],RIM,pan=[p,0])
        drop(s,.955+i*.073,.83,-p,U(.94,1.05))
        s.save()
    s = Sound('ladle-dies',1.7,-18)
    s.weight(0,.72,.89,.24)
    s.hit(0,'bowl',.92,1,.32,1.39)
    s.rub(.058,.62,[.15,.33,.29,.11],[481,523,436,385],RIM,[45,78,118,52],[.32,-.26])
    for i,t in enumerate([.118,.267,.386,.478,.549,.594,.629]):
        s.hit(t,'bowl',.34-i*.034,1.01,.32-.1*i,.74)
    sheet(s,.614,.86,.90)
    s.save()


def leg(s, at, vol, pan, pitch=1):
    s.hit(at,'lead',vol,2.25*pitch,pan,.74,.45)
    s.hit(at+.002,'haft',vol*.64,1.59*pitch,pan,.58,.57)


def joint(s, at, d, vol, pitch=1, pan=0, contour=None):
    # A sticking mortise under load. Two edges stick at different rates.
    low,high = contour or ([361,423,602,573,746,814],[542,581,681,734])
    s.rub(at,d,vol,np.array(low)*pitch,OAK,
          [48,71,96,68,119,156],pan,uneven=.245)
    s.rub(at,d,.48*np.asarray(vol),np.array(high)*pitch,OAK,
          [83,109,96,154,188],pan,uneven=.44)


def rib(s, at, vol, pitch, pan):
    s.hit(at,'rib',vol,pitch,pan,.78,.55)
    s.hit(at+.0022,'lead',vol*.51,pitch*3.08,pan,.61,.55)


def rock(s, at, vol, pitch, pan):
    for i,t in enumerate([0,.128,.218,.281,.327,.357,.379,.395]):
        s.hit(at+t,'lead',vol*.78**i,pitch,pan+.08*(-1)**i,.45,.45)
    s.rub(at,.403,[vol*.23,vol*.14,0],[374,309],OAK,[22,54,107],pan)


def miscast():
    s = Sound('mis-low',.85)
    s.swell((0,0),(.65,0),(.747,2.8),(.85,9.1))
    for t in [.009,.048,.103,.164,.206,.275,.346]:
        leg(s,t,1.64,U(-.24,.24),U(.76,1.23))
        s.accent(t,.033,4.32,.002,.012)
    s.rub(0,.399,[.57,.87,.62,.25],[302,391,314],OAK,[79,138,55],[-.19,.12])
    s.rub(.332,.371,[.1,.44,.41,.42,.21],[560,572,575],[(1,.064,1),(1.42,.08,.49),(2.5,.06,.21)],pan=.06)
    s.rub(.65,.20,[.61,1,1.48],[461,770,1240],MASS,[76,188,369],pan=[.22,-.09])
    s.couple('lead',2.16,.55,.48,(0,.41))
    s.save()
    s = Sound('mis-snaps',.50)
    s.swell((0,0),(.15,.65),(.35,3),(.46,5.2),(.5,7.65))
    for p,t in [(-.27,0),(.29,.027)]:
        leg(s,t,1.48,p,1+p)
        s.rub(t,.31,[.76,.44,.58,.17],[489,853,962],OAK,
              [92,187,59],[0,p],uneven=.53)
        leg(s,.255+t,.91,p,1.07-p)
        s.rub(.278,.222,[.29,.57,1.14],[1224,901,619],OAK,[57,137,241],[p,0],rush=1.75)
    s.save()
    s = Sound('mis-high',1.25)
    s.swell((0,0),(1,0),(1.12,2.7),(1.25,9.5))
    # The mortise jams and releases four times. Each slip moves the
    # resonances into a higher register before the frame tips.
    u = np.linspace(0,.88,177)
    pitch = np.interp(u,[0,.1,.18,.35,.43,.58,.66,.78,.86],
                       [320,305,401,443,562,627,780,895,1024])
    for at in [.1,.35,.58,.78]:
        s.accent(at-.005,.084,6.53,.009,.01)
        pitch += 55*np.sin((u-at)*82)*np.exp(-((u-at-.03)/.038)**2)
    joint(s,0,.88,[.9,.71,1.2,.86,.54],1,-.21,(pitch,pitch*1.39))
    joint(s,.14,.71,[.43,.69,.83,.5],.84,.22,(pitch[28:171],pitch[28:171]*1.31))
    s.rub(.71,.33,[.12,.32,.54,.12],[732,861,856,762],OAK,100)
    s.rub(.866,.384,[.27,.42,.89,1.46],[862,790,503,339],MASS,[111,113,171,330])
    s.rub(1.05,.2,[.09,.62,.91],[1107,1282,1390],OAK)
    s.couple('haft',1.53,.61,.55,(0,.88))
    s.save()
    s = Sound('mis-lifts',.9)
    s.swell((0,0),(.25,1.6),(.45,4),(.49,0),(.68,0),(.9,8.2))
    # A single long upright drags free through a tight socket.
    s.hit(0,'stone',2.1,1.83,-.13,.66)
    s.rub(0,.46,[1,.64,.52,.21],[280,347,504,737],MASS,[38,61,84],-.14)
    s.rub(.002,.52,[.41,.57,.46,.12],[487,524,635],OAK,[26,38,79],-.16,uneven=.16)
    leg(s,.398,1.89,-.11,.85)
    s.couple('lead',2.2,.87,.7,(0,.44))
    joint(s,.403,.309,[.31,.71,.62],.92,-.12,([514,681,694,694],[627,808,821,819]))
    s.rub(.679,.221,[.41,.86,1.43],[966,771,485],OAK,[154,125,62],-.07)
    s.save()
    s = Sound('mis-long',.95)
    s.swell((0,0),(.886,0),(.95,9.3))
    s.rub(0,.95,[.31,.42,.4,.48,.61,.93],[836,790,861,904,1061],ROD,
          pan=[-.31,.36])
    for i,t in enumerate([.052,.253,.425,.57,.69,.786,.86]):
        rib(s,t,2.17,1+i*.053,-.36+i*.12)
        s.accent(t,.022,8.16,.001,.004)
    s.rub(.78,.17,[.14,.42,1.42],[1100,1427,1989],BOW,pan=[.35,-.14])
    s.save()
    s = Sound('mis-folds',.75)
    s.swell((0,0),(.60,0),(.75,8.65))
    s.rub(0,.42,[.56,.42,.29,.17],[1421,1113,773],ROD,[118,71,41],[.32,0])
    for i,t in enumerate([.1,.25,.4]):
        rib(s,t,2.52,1.36-i*.18,.36-i*.18)
        s.accent(t,.022,8.16,.001,.004)
    s.rub(.24,.51,[.14,.38,.39,.41,.3],[717,763,784,771],ROD,pan=-.04)
    s.rub(.57,.18,[.1,.52,1.41],[650,1130,2130],EDGE,pan=[0,-.37])
    s.save()
    s = Sound('mis-hit-low',.6,-18.3)
    s.weight(0,1.1,1.09)
    for i,t in enumerate([0,.004,.008,.012,.023,.034,.047,.065]):
        leg(s,t,.92*.88**i,U(-.34,.34),U(.73,1.36))
    s.save()
    s = Sound('mis-hit-high',.9,-17)
    for i,p in enumerate([-.35,.28,.37,-.25]):
        s.weight(i*.003,.78,1.15+i*.09,p)
        s.hit(.003*i,'lead',.9,2.1+i*.39,p,.87,.98)
    s.rub(.002,.233,[1.14,.43,.26,0],[511,372,237],MASS,pan=[-.38,.35])
    s.hit(.156,'lead',.71,2.36,.28,1.13,.63)
    s.hit(.198,'lead',.26,2.36,.24,.85)
    s.save()
    s = Sound('mis-hit-long',.5,-19.1)
    for i,t in enumerate([0,.027,.051,.072,.099,.136,.181]):
        amp = [.22,.39,.64,1.95,.61,.42,.26][i]
        s.rub(t,.126,[0,amp*.85,amp,amp*.54,amp*.32,amp*.18,amp*.11,0],[1526-i*67,1277-i*39,581],BOW,
              pan=[-.43,.44],edge=.003)
    s.rub(.022,.39,[.15,.89,.39,.14,0],[449,285,156],MASS)
    u = np.arange(len(s.a))/SR
    s.a *= (.65+.56*np.exp(-((u-.10)/.016)**2))[:,None]
    s.save()
    s = Sound('mis-scatters',1.30,-17.2)
    s.weight(0,1.18,1.04)
    for i,t in enumerate(np.sort(U(.005,.638,25))):
        p = U(-.54,.54)
        s.hit(t,'lead',U(.38,.89)*(1-t),U(.88,4.1),p,U(.45,1.14),.61)
        if i%4==0:
            rib(s,t+.035,.44,U(.72,1.29),p)
    rock(s,.695,.49,2.84,.36)
    s.save()
    s = Sound('mis-heart',2.4,-29)
    # Lock the upper partials to the block. No detuning or slow beating.
    t = np.arange(nframes(2.4))/SR
    env = edges(t,.05,.384)
    for multiple,amp,p in [(1,.77,0),(2,.58,-.12),(3,.84,.07),(4,.54,0),(5,.24,0)]:
        s.put(0,env*amp*np.sin(TAU*multiple*146.83*t+U(0,6)),p)
    s.rub(0,2.4,[.029,.036,.034,.032,0],295,OAK,pan=.06,edge=.05)
    for t in [2.004,2.062,2.175,2.209,2.286,2.325]:
        s.hit(t,'lead',.46,U(2.2,4),U(-.5,.5),.64)
    s.save()
    for i in (1,2):
        s = Sound('mis-gathers'+str(i),.9,-21.5)
        for j,t in enumerate(np.r_[0,np.sort(U(.029,.621,19))]):
            p = U(-.58,.58)*(1-t)
            s.hit(t,'lead',U(.35,.76),U(1.99,4.55),p,U(.41,.81),.43)
        joint(s,.414,.316,[.04,.26,.18],U(.84,1.08))
        s.weight(.71,.81,.79)
        s.save()
        s = Sound('mis-steps-low'+str(i),.4,-25.7)
        for j,t in enumerate([[0,.040,.082],[0,.028,.057,.106]][i-1]):
            leg(s,t,U(.6,1),U(-.24,.24),U(.74,1.27))
        s.hit(.006,'stone',.91,1.22)
        s.save()
        s = Sound('mis-steps-high'+str(i),.5,-25)
        s.weight(0,1,U(.87,1.09))
        t = .123+.047*(i-1)
        joint(s,.04,t+.035,[.07,.26,.04],.82)
        s.hit(t,'lead',.64,2.11,.1)
        s.save()
        s = Sound('mis-steps-long'+str(i),.45,-25.8)
        p = .21*(-1)**i
        t = U(.18,.29)
        s.rub(0,t,[.43,.69,.46,.11],[557,751,842],ROD,[115,58,40],[p,0])
        rib(s,t,.98,U(.88,1.14),0)
        s.save()
        s = Sound('mis-near'+str(i),1.8,-29)
        p = .22*(-1)**i
        s.hit(0,'lead',.42,2.8,p,.71)
        joint(s,.024,.575+i*.091,[.05,.21,.18,.08,.02],1.16,p)
        t = .952+i*.109
        s.rub(t-.219,.23,[0,.31,.09],[820,604,528],OAK,47,p)
        s.hit(t,'lead',.93,2.36,p,.83)
        s.hit(t+.046,'lead',.48,3.16,p,.53)
        s.save()
    s = Sound('mis-dies',2.2,-18.2)
    s.weight(0,.93,.92)
    for i,t in enumerate([.06,.12,.144,.201,.32,.417,.489,.624,.795,.827,1.006,1.261]):
        s.hit(t,'lead',U(.47,.84),U(.84,3.56),U(-.37,.37),U(.61,1.3),.47)
    rock(s,1.467,.57,2.08,.03)
    s.hit(1.909,'lead',.51,1.87,0,.98,.28)
    s.save()


def snip(s, at, vol=1, pan=0, loaded=True):
    f = U(.965,1.034)
    s.hit(at,'blade',vol,f,pan,.81,.65)
    s.hit(at+.0027,'blade',vol*.84,1.07*f,pan,.68,.61)
    s.rub(at,.083,np.array([.95,.59,.27,.09,0])*vol,[2078,1549,1027],EDGE,
          [345,183,94],pan,.00067)
    if loaded:
        s.hit(at+.0006,'lead',vol*1.34,f*2.38,pan,.94,.94)
        s.hit(at+.005,'haft',vol*.98,f*1.41,pan,.76,.61)
        s.rub(at,.131,np.array([1.27,.59,.22,.09,0])*vol,[1023,619,372],OAK,212,pan,.001)


def trimmer():
    for i in (1,2):
        s = Sound('trim-opens'+str(i),.62)
        s.swell((0,0),(.62,7.15))
        for j,p in enumerate([-.29,.29]):
            dt = j*U(.012,.032)
            s.hit(dt,'blade',.94,.83+.085*j,p,.71)
            s.rub(dt,.62-dt,[.47,.78,.52,.69,.47,.45],[812,1055,1250,1462,1650],
                  EDGE,[172,266,188,415,301],[0,p],uneven=.86)
            s.rub(dt,.62-dt,[.54,.33,.28,.21,.19],[614,802,1045],ROD,
                  [85,134,221],p)
        s.couple('blade',1,.38,.36)
        s.save()
    for i in (1,2,3):
        s = Sound('trim-cuts'+str(i),.35,-18)
        snip(s,0,1,U(-.11,.11))
        s.save()
        s = Sound('trim-circles'+str(i),.7,-27)
        for j,t in enumerate([[0,.238],[0,.142,.369],[0,.32,.463]][i-1]):
            snip(s,t,U(.49,.86),.32*(-1)**i*(1-j),False)
        s.save()
    s = Sound('trim-shield',.6,-17.8)
    snip(s,0)
    s.hit(0,'haft',1.74,.71,.19,1.63,.71)
    s.hit(.014,'iron',.79,1.14,.12,1.12)
    s.rub(.027,.222,[.21,.77,.66,.09],[813,1072,658],OAK,[65,109,145],[0,.35])
    for j in range(9):
        s.hit(.061+U(0,.142),'haft',U(.19,.53),U(1.15,2.05),.26,.56,.79)
    s.hit(.27,'iron',.39,1.23,.34,.87)
    s.save()
    s = Sound('trim-lead',.8,-19.4)
    snip(s,0,.75)
    s.weight(.301,1.04,.96)
    for t,p in [(.339,-.22),(.359,.24)]:
        s.hit(t,'lead',.76,2.25,p,.79,.62)
    s.save()
    s = Sound('trim-sweeps',2.4,-25.5)
    s.hit(0,'lead',.76,2.02,-.2)
    s.hit(.137,'lead',.7,1.85,.12)
    for i,t in enumerate([.313,.476,.594,.707,.888,1.122,1.237,1.417]):
        s.hit(t,'blade',U(.34,.54),U(1.21,1.39),-.31+i*.08,.33,.63)
        s.hit(t+.003,'lead',.3,3.67,-.31+i*.08,.4)
    s.rub(1.81,.437,[.04,.27,.38,.17,0],[483,729,542],MASS,[190,473,188],[-.38,.38])
    s.save()
    for i in (1,2):
        s = Sound('trim-near'+str(i),1.3,-29)
        p = .19*(-1)**i
        s.rub(0,.807+i*.062,[.13,.29,.21,.27,.09],[804,1024,1264],EDGE,
              [133,95,233,179],[p,-p])
        snip(s,.90+i*.072,.69,-p,False)
        s.save()
    s = Sound('trim-dies',1.4,-21)
    s.hit(0,'blade',.63,1,-.25)
    s.hit(.043,'lead',.91,1.55,.17,.83)
    s.weight(.231,.71,.71)
    s.hit(.338,'blade',.59,.97,.23,.89)
    s.hit(.432,'blade',.27,1.09,.18,.65)
    s.rub(.765,.24,[0,.16,.08],[874,1181],EDGE,73,.15)
    snip(s,1.032,.49,.16,False)
    s.save()


if __name__ == '__main__':
    out.mkdir(exist_ok=True,parents=True)
    strikers()
    ladler()
    miscast()
    trimmer()
    (out/'music.json').write_text('{}\n',encoding='utf-8')
