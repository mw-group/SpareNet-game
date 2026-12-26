#!/opt/homebrew/bin/python3
"""Lighter Than the Dead / The Pillar. Offline score and foley, from equations only."""
from pathlib import Path
import json
import sys
import time
import wave

import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 372045
rng = np.random.default_rng(SEED)
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
BPM, METER, BARS = 60, 4, 12
LENGTH = BARS * METER * 60 / BPM
pieces = ('ruler1', 'ruler2')


def frames(d):
    return round(SR * d)


def axis(d):
    return np.arange(frames(d)) / SR


def rms(x):
    return np.sqrt(np.mean(x*x) + 1.e-22)


def unit(x):
    return x / rms(x)


def ramp(x):
    # Both ends are tangent to silence.
    q = np.clip(x, 0., 1.)
    return q*q*(3 - 2*q)


def env(t, attack=.005, tail=.01):
    return ramp(t/attack)*ramp((t[-1]-t)/tail)


def curve(t, *v):
    return np.interp(t/t[-1], v[0::2], v[1::2])


def drift(t, interval):
    n = max(2, round(t[-1]/interval)+1)
    return np.interp(t, np.linspace(0, t[-1], n), rng.standard_normal(n))


def sine(f, t, phase=0):
    if np.isscalar(f):
        return np.sin(TAU*f*t + phase)
    return np.sin((TAU/SR)*np.cumsum(f) + phase)


def band(f, lo, hi):
    return ((1+(lo/(f+.01))**6)*(1+(f/hi)**8))**-.5


def air(t, lo=130, hi=2000, modes=()):
    """A band of turbulent air, optionally passed through several cavities."""
    n = len(t)
    f = np.fft.rfftfreq(n, 1/SR)
    h = band(f, lo, hi)
    for fc, width, gain in modes:
        h *= 1 + gain/(1+((f-fc)/width)**2)
    h[0] = 0
    return unit(np.fft.irfft(h*np.fft.rfft(rng.standard_normal(n)), n))


def add(dst, at, x, gain=1., loop=False):
    i = frames(at)
    m = min(len(dst)-i, len(x))
    if m > 0:
        dst[i:i+m] += x[:m]*gain
    if loop and len(x)>m:
        dst[:len(x)-m] += x[m:]*gain


def sum_at(d, *events):
    x = np.zeros(frames(d))
    for e in events:
        add(x, *e)
    return x


def change_band(x, lo, hi, cyclic=False):
    n = len(x) if cyclic else len(x)+SR//5
    f = np.fft.rfftfreq(n, 1/SR)
    return np.fft.irfft(np.fft.rfft(x, n)*band(f, lo, hi), n)[:len(x)]


def convolve(x, y, loop=False):
    n = len(x) if loop else 1 << (len(x)+len(y)-2).bit_length()
    return np.fft.irfft(np.fft.rfft(x, n)*np.fft.rfft(y, n), n)[:len(x)]


def gallery(music=False):
    """One cross-section of the well. Near stone, far wall, then the shaft."""
    g = np.random.default_rng(8113)
    t = axis(3.85 if music else 1.58)
    irs = []
    for side in (-1, 1):
        h = np.zeros_like(t)
        # The first distinct answer travels about sixty metres.
        for delay, gain, width in [(.027,.17,.001), (.058,.14,.003),
                                   (.183,.43,.009), (.219,.27,.012),
                                   (.317,.19,.015), (.456,.21,.023), (.72,.12,.046)]:
            center = delay + side*width*.24
            for j in range(17):
                k = frames(center + width*g.normal()*.36)
                h[k] += gain*(.77 if not j else g.normal()*.16)
        late = g.normal(size=len(t))*ramp((t-.08)/.17)*env(t,.02,.22)
        decay = .83 if music else .34
        h += late*np.exp(-t/decay)*(.009 if music else .011)
        f = np.fft.rfftfreq(len(t), 1/SR)
        h = np.fft.irfft(np.fft.rfft(h)*band(f,96,4200), len(t))
        irs.append(h)
    return irs


WELL = gallery()
HALL = gallery(True)


def space(x, wet, pan=0):
    # Set the return level against the full source, even on short gestures.
    pair = []
    for side, h in zip((-1,1), WELL):
        y = convolve(x, h)
        pair.append(x*(1+side*pan) + wet*y)
    return np.stack(pair)


def k_response(f):
    # Squared BS.1770 shelf and high-pass frequency response, bilinear transform.
    z = np.exp((-2j*np.pi/SR)*f)
    def stage(freq, q, v, m, highpass=False):
        k = np.tan(np.pi*freq/SR)
        base = (1-z)**2
        den = base + (k/q)*(1-z*z) + k*k*(1+z)**2
        num = base*(1+k/q+k*k) if highpass else v*base + m*k/q*(1-z*z) + k*k*(1+z)**2
        return abs(num/den)**2
    return stage(1681.97445,.70717524,1.5848647,1.25872)*stage(38.13547,.500327,1,1,True)


def power(x, phone):
    # EBU overlapping windows. Phase-free offline approximation for mix gain.
    n = x.shape[-1]
    f = np.fft.rfftfreq(n, 1/SR)
    k = np.sqrt(k_response(f))
    if phone:
        k *= (1+(300/(f+.001))**4)**-.5
        x = np.mean(x,axis=0,keepdims=True)*np.sqrt(2)
    e = sum(np.fft.irfft(np.fft.rfft(ch)*k, n)**2 for ch in x)
    blocks = e[:n//4410*4410].reshape(-1,4410).mean(axis=1)
    b = np.convolve(blocks, np.ones(4)/4, mode='valid')
    return np.mean(b[b>.1*b.mean()])*10**(-.691/10)


def write(name, x, level, wet=.56, phone=False, loop=False, tail=.045, pan=0, peak_at=None):
    if x.ndim == 1:
        x = space(x, wet, pan)
    if not loop:
        n = frames(tail)
        x[:,-n:] *= ramp(np.linspace(1,0,n))
        x[:,:15] *= ramp(np.linspace(0,1,15))
    x *= 10**(level/20)/np.sqrt(power(x,phone))
    if name in pieces:
        # Leave room for equal-power transitions even on coincident downbeats.
        tips = np.clip(x,-.41,.41)
        x = tips+.123*np.tanh((x-tips)/.123)
    # Brief look-ahead, shared by the two ears. Spread the work over a few
    # milliseconds of a sharp impact instead of flattening the contact point.
    if not loop and np.max(abs(x))>.73:
        n = x.shape[1]
        peak = np.max(abs(x),axis=0)
        block = 130
        trace = np.pad(peak,(0,(-n)%block)).reshape(-1,block).max(axis=1)
        reduce = np.maximum(0,1-.655/(trace+1e-8))
        gain = np.maximum.reduce([np.interp(np.arange(n),
            block*(np.arange(len(trace))+.5+j),reduce*weight)
            for j,weight in [(-2,.25),(-1,.78),(0,1),(1,.94),(2,.67),(3,.39),(4,.18)]])
        x *= 1-gain
        x *= 10**(level/20)/np.sqrt(power(x, phone))
    # Round off only the tips of unusually sharp contact transients.
    if np.max(abs(x)) > .63:
        for _ in range(2):
            x = np.clip(x,-.60,.60) + .164*np.tanh((x-np.clip(x,-.60,.60))/.164)
            x *= min(1.015, 10**(level/20)/np.sqrt(power(x, phone)))
    if peak_at is not None:
        # Shift the contact, absorbing the slack gradually in the preparation
        # and the tail. The waveform around the crest stays sample-for-sample.
        target = frames(peak_at)
        delta = np.argmax(np.max(abs(x),axis=0))-target
        n = np.arange(x.shape[1])
        take = n+delta*ramp((target-abs(n-target))/(target*.76))*ramp((n[-1]-n)/3760)
        x = np.stack([np.interp(take,n,ch) for ch in x])
    with wave.open(str(OUT/(name+'.wav')), 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', ''))
        w.writeframes(np.rint(x.T*32767).astype('<i2').tobytes())


def ready(name, x, wet=.41, level=-21.65):
    write(name, x, level, wet, phone=True, tail=.002)


# Material modes are (frequency ratio, velocity, relative decay time).
wood = [(1,1,1),(1.61,.56,.67),(2.73,.42,.8),(4.17,.31,.53),
        (5.48,.28,.37),(7.72,.16,.31),(10.3,.15,.18)]
iron = [(1,.81,1),(2.06,.87,.8),(3.31,.43,.5),(5.41,.34,.47),
        (6.79,.22,.31),(9.77,.14,.37),(12.4,.09,.27)]
stone = [(1,1,.95),(1.24,.7,.84),(1.85,.46,1),(2.42,.6,.7),
         (3.1,.37,.65),(4.39,.39,.46),(6.8,.31,.4),(9.5,.24,.26),(13.7,.16,.3)]
hide = [(1,1,1),(1.55,.43,.54),(2.10,.26,.65),(2.34,.21,.4),(2.93,.14,.38),
        (3.6,.18,.4),(4.21,.1,.3),(6.4,.08,.17)]


def knock(f, decay=.075, mat=wood, hard=.5, bend=.027):
    """An excited solid, including the short, lossy deformation at contact."""
    t = axis(min(2.6,decay*5+.024))
    start = .00034+.00125*(1-hard)
    flex = t + bend*.022*(1-np.exp(-t/.022))
    x = np.zeros_like(t)
    for r,a,tau in mat:
        if f*r > 14300:
            break
        x += a*(hard+.5)**min(1,(r-1)/4)*sine(f*r,flex,rng.uniform(-1,1))*np.exp(-t/(decay*tau))
    click = air(t, max(90,f*.56), 880+6600*hard, [(f*1.54,f*.46,2.6)])
    x += (.68+hard*.68)*click*np.exp(-t/(.005+.023*(1-hard)))
    x *= env(t,start,.018)
    return x / np.max(abs(x))


def rub(d, low, high, speed=1., grit=1., attack=.025, release=.04):
    """Stick/slip friction, with a coarse weave and sparse breaking fibres."""
    t = axis(d)
    base = air(t,low,high,[(low*1.28,low*.31,3),(low*2.76,low*.39,1.7)])
    fine = air(t, high*.52, min(10000,high*2.9))
    g = np.zeros_like(t)
    loc = rng.integers(0,len(t),round(270*d*speed))
    np.add.at(g,loc, rng.lognormal(-.3,.9,len(loc)))
    grains = np.minimum(4,convolve(g,np.exp(-axis(.016)/.0024)))
    weave = (1+.23*drift(t,.035/speed)+.14*drift(t,.007/speed))
    x = base*weave*(.79+grit*grains*.27) + fine*(.135+grit*grains*.35)
    return unit(x)*env(t,attack,release)


def strain(d, f, end, rate, material=wood):
    """Loaded beams emit groups of tiny jerks as their friction limit changes."""
    t = axis(d)
    r = rate*np.exp(.32*drift(t,.055))*(.5+t/d)
    theta = np.cumsum(r)/SR
    pulse = np.exp(-np.remainder(theta,1)*6)
    amp = np.maximum(.12,.66+.29*drift(t,.047))*(.19+pulse)
    hz = np.linspace(f,end,len(t))*(1+.018*drift(t,.024))
    x = sum(a*sine(hz*k,t,rng.uniform(0,TAU)) for k,a,_ in material[:6])
    x += .68*air(t,f*.7,f*5)
    return unit(x*amp)*env(t,.013,.025)


def edge(d, f, end, mat=iron):
    t = axis(d)
    hz = np.linspace(f,end,len(t))
    return unit(sum(a*sine(hz*k,t,rng.random()*TAU) for k,a,_ in mat[:5]))


def windpipe(d, a, b, voiced=0., pitch=96, thin=.0):
    """Flow noise across a moving constriction, with optional vocal-fold buzz."""
    t = axis(d)
    c = np.linspace(0.,1.,len(t))
    c = ramp(c)
    sound = np.zeros_like(t)
    for fc,m in [(a,1-c),(b,c)]:
        sound += m*air(t,fc*.42,min(8000,fc*3.7),[(fc,fc*.24,4),(fc*2.2,fc*.28,2.5)])
    flutter = .85+.1*drift(t,.032)+.052*drift(t,.006)
    if thin:
        sound += thin*sine(np.linspace(a,b,len(t))*(1+.008*drift(t,.028)),t)
    if voiced:
        freq = pitch*(1.18-.31*c+.019*drift(t,.015))
        glottis = sum(sine(freq*k,t)*(.21+np.exp(-((k*pitch-510)/240)**2)
                       +.45*np.exp(-((k*pitch-1180)/210)**2))/k**.61 for k in range(1,20))
        sound += voiced*unit(glottis)
    return unit(sound*flutter)*env(t,.017,.018)


def sweep(d, at, width, lo, hi):
    t = axis(d)
    e = np.exp(-abs((t-at)/width)**1.63)
    return env(t,.009,.015)*e*(air(t,lo,hi)+.37*air(t,hi*.75,hi*2.4)*e)


def hum(t, weights):
    return sum(w*sine(110*(j+1),t,.53*j) for j,w in enumerate(weights))


def beds():
    t = axis(10.)
    for name, w, level in [('needle',[1,.31,.38,.22,.145,.092,.044,.038],-34.5),
                           ('tower',[1,.62,.295,.114,.068,.031,.017,.009],-34.)]:
        x = hum(t,w)
        write(name,np.stack([x,x]),level,loop=True)
    for name, lo, hi, modes, level in [
        ('air-shaft',40,570,[(73,16,4.4),(142,31,2),(327,43,1.4)],-35),
        ('air-stairs',170,1550,[(247,45,3),(520,51,1.7),(1040,84,1)],-38)]:
        # Periodic random spectra. There is no edit point in these winds.
        mid = air(t,lo,hi,modes)+.085*air(t,hi*.78,hi*2)
        side = .09*air(t,lo*2,hi)
        write(name,np.stack([mid+side,mid-side]),level,loop=True)


def distant(name, x, level=-31, cutoff=1510, wet=1.74):
    write(name,change_band(x,47,cutoff),level,wet,tail=.22)


def world():
    # Peg, casement, water pail, and a landing on a communal stair.
    x = sum_at(3,(0,rub(.86,233,1950,.65),.07),(.48,sweep(1.4,.48,.35,160,1200),.08),
               (.89,knock(536,.05,wood,.78)),(1.02,rub(.39,280,1230),.11),
               (1.32,rub(.88,150,1540),.046))
    distant('above1',x,-32,1840)
    x = sum_at(3,(0,strain(.76,380,256,26,iron),.055),(.18,sweep(.75,.46,.22,130,560),.04),
               (.77,knock(148,.112,wood,.3)),(.796,knock(312,.05),.64),
               (1.19,knock(468,.034,iron),.42),(1.241,knock(650,.04),.23))
    distant('above2',x)
    x = sum_at(3,(0,rub(.42,180,1520),.035),(.36,knock(122,.09,wood,.24)),
               (.38,knock(372,.123,iron),.45),(.45,sweep(.92,.27,.23,260,1030),.083),
               (.89,knock(476,.055,iron),.28))
    for i in range(42):
        a = rng.uniform(.4,1.33)
        add(x,a,knock(rng.uniform(330,1150),.021,hide,.12,-.34),.14*(1.5-a))
    distant('above3',x,-31,1700)
    x = np.zeros(frames(3))
    for i in range(7):
        for j in range(4):
            a = max(0,1.43-(3-j)*(.445+.018*i)+rng.normal()*(.14 if j<3 else .022))
            add(x,a,knock(rng.uniform(93,205),.071,stone,.26),.75 if j<3 else 1)
            add(x,a+.037,rub(.12,180,1090),.044)
    distant('above4',x,-30,1160)
    for i in range(2):
        t = axis(4)
        m = 1.18+.29*i
        x = .12*sweep(4,m,.68,37,134)+.042*sweep(4,m+.05,.6,262,675)
        add(x,0,strain(m+.24,82+i*17,48,13),.055)
        add(x,m,knock(51+i*9,.49,stone,.16,.36))
        add(x,m+.042,knock(196+i*26,.28,iron,.29),.44)
        add(x,m+.08,air(t,30,150)*np.exp(-t/.58)*ramp(t/.017),.12)
        distant('below'+str(i+1),x,-24.3,750,1.46)
    for i,(f,r) in enumerate([(236,38),(172,21),(286,26)],1):
        t = axis(1.6)
        x = strain(1.6,f,f*.69,r)*curve(t,0,.16,.24,.81,.33,.37,.53,.64,.67,.03,1,0)
        add(x,.17,strain(.96,f*.62,f*.75,r*.58),.42)
        add(x,.47+.08*i,knock(f*.74,.102),1.54)
        write('props-creak'+str(i),x,-29,.94,tail=.18)
    plumb()


def plumb():
    t = axis(5)
    x = sum_at(5,(0,knock(661,.055,iron,.64),.37),(.021,knock(294,.067),.21))
    # The spool gains speed while the guide eye recedes. Each floor returns less.
    u = axis(4.)
    cord = rub(4.,361,2720,1.8,.43,.006,.062)
    cord *= .76+.24*sine(13+u*32,u)
    x[:len(u)] += cord*.049*np.exp(-u*.78)
    for j in range(1,19):
        a = 3.9*np.sqrt((j-.87)/18)
        gain = .079*np.exp(-.126*j)
        add(x,a-.12,sweep(.24,.12,.061,226,1330),gain)
        add(x,a,knock(409,.045,wood,.47),gain*1.49)
    # One hard contact and the loaded stone cup. Leave a clear gap before four.
    add(x,4,knock(880,.105,iron,.87,0),.57)
    add(x,4,knock(330,.071,stone,.55,0),.49)
    v = axis(1)
    add(x,4,hum(v,[.34,.4,.62,.5,.11,.14])*env(v,.002,.18)*np.exp(-v/.244),.139)
    write('plumb-falls',x,-20.7,.95,tail=.112)


def foot(f, heavy=1.):
    return sum_at(.49,(0,knock(f,.074,stone,.22,.19),heavy),
                  (.014,knock(f*2.21,.039,wood,.38),.54),
                  (.022,rub(.123,260,1640,1.37),.083))


def leaner():
    for i in range(2):
        t = axis(1.2)
        x = rub(1.2,135+i*27,971,.57,1.47)*curve(t,0,.2,.3,.71,.54,.23,.72,.9,1,.08)
        add(x,.18+.09*i,strain(.67,119,92+i*17,21),.35)
        add(x,.06,windpipe(.98,504,319,.43),.21)
        write(f'lean-near{i+1}',x,-30,.43,tail=.18)
    t = axis(1.05)
    x = sum_at(1.05,(0,rub(.37,182,1360),.084),(.213,foot(98),.84),
               (.321,rub(.79,266,1770,.72,1.75),.22),
               (.43,windpipe(.72,416,764,.95,81),.185))
    x *= curve(t,0,.42,.29,.58,.38,.31,.83,.74,1,1.36)
    # The foot and the inhalation are two distinct events before the final push.
    x *= curve(t,0,1,.19,.74,.21,1.64,.285,1.31,.341,.25,.47,.35,.62,1.24,.71,.48,1,1)
    ready('lean-sets',x)
    t = axis(1.2)
    x = np.zeros_like(t)
    for j in range(6):
        a = .017+j*.2+.01*(j%2)
        add(x,a,foot(rng.uniform(82,125)),.98-.2*(j%2),True)
        if not j%2:
            add(x,a+.023,windpipe(.308,614,327,.73,97),.114,True)
    # Wrap reflections along with the feet.
    write('lean-rush',np.stack([x+.42*convolve(x,h,True) for h in WELL]),-24,loop=True)
    x = sum_at(1.4,(0,knock(79,.138,stone,.39,.25),1.28),(.002,knock(226,.064,stone,.58),.87),
               (.031,windpipe(.66,688,319,1.13,88),.102),
               (.18,rub(1.01,160,1190,.8,1.5),.067),(.89,foot(96),.32))
    write('lean-wall',x,-19.8,.72,tail=.14)
    x = sum_at(.9,(0,rub(.389,193,1750,.95),.107),(.296,windpipe(.46,360,634,1.44,108),.13),
               (.461,sweep(.42,.214,.106,122,1191),.117),
               (.698,knock(102,.062,hide,.32,.32),1.65),(.701,knock(325,.04,wood),.94))
    write('lean-shove',x,-21.8,.37,phone=True,peak_at=.7)
    x = sum_at(.75,(0,strain(.358,252,339,15),.064),(.265,sweep(.47,.33,.085,250,2800),.14),
               (.619,knock(188,.064,wood,.58),1.42),(.62,knock(478,.031,stone,.67),.76))
    for a,f in [(0,393),(.126,459),(.224,424),(.293,595)]:
        add(x,a,knock(f,.023,wood,.58),.48)
    write('lean-turns',x,-21.7,.32,phone=True,tail=.028,peak_at=.62)
    t = axis(2.2)
    x = sum_at(2.2,(0,foot(111)),(.202,foot(92)),(.362,rub(.173,160,1430),.12),
               (.36,windpipe(1.58,543,265,1.27,102),.175),(.431,sweep(1.74,.37,.49,63,872),.061))
    x *= np.exp(-np.maximum(t-.57,0)*2.71)
    write('lean-over',x,-24,.99,tail=.36)
    x = sum_at(1.8,(0,rub(.48,189,1067),.102),(.09,windpipe(.79,533,288,.78,96),.062),
               (.45,sweep(.58,.31,.137,122,732),.09),
               (.819,knock(86,.156,stone,.27,.19),1.33),
               (.86,knock(137,.088,wood,.24)),(.93,rub(.39,124,870),.07))
    write('lean-dies',x,-21.3,.83,tail=.24)


def chip(x, at, n, gain):
    for _ in range(n):
        dt = rng.uniform(.021,.43)
        f = rng.uniform(681,2520)
        add(x,at+dt,knock(f,.017,stone,.74),gain*np.exp(-dt*3))
        add(x,at+dt*1.52,knock(f,.012,stone,.64),gain*.33*np.exp(-dt*3))


def chisel(f, hard=.73):
    return sum_at(.63,(0,knock(f,.093,iron,hard,.007)),
                  (.001,knock(f*.59,.042,stone,hard),.61))


def recarver():
    for i in range(2):
        x = np.zeros(frames(2))
        for a,g in [(0,.7),(.225+.041*i,.79),(.551-.029*i,.97)]:
            add(x,a,chisel(935+rng.normal()*29),g)
        add(x,.823,windpipe(.416,1380,984),.062)
        add(x,1.256,strain(.327,347-i*63,193,42),.036)
        distant(f'carve-near{i+1}',x,-28,3480,1.4)
    t = axis(.85)
    x = rub(.85,662,3910,1.82,1.24,.004,.004)
    x += .58*edge(.85,1137,984)*(.61+.21*drift(t,.012))
    x *= curve(t,0,.21,.32,.48,.88,1,1,.89)
    add(x,0,chisel(944),1.27)
    ready('carve-line',x,.52,-22.5)
    t = axis(.55)
    x = sum_at(.55,(0,knock(1081,.046,iron,.71),.71),(.052,windpipe(.314,1344,746),.11),
               (.25,rub(.36,495,2610,1.35,.43),.12))
    x *= curve(t,0,.81,.27,.89,.49,.23,.62,.27,1,.95)
    x += .132*edge(.55,784,866)*curve(t,0,0,.42,.03,.7,.26,1,1.4)
    ready('carve-lifts',x,.28,-22.4)
    for i in range(2):
        x = sum_at(.9,(0,chisel(861+i*54,.86),1.28),
                   (.002,knock(239+i*28,.112,stone,.68)),(.003,chisel(1467-i*87),.61))
        chip(x,0,17,.24)
        write(f'carve-strikes{i+1}',x,-20.7,.7,tail=.11)
    x = sum_at(1.5,(0,knock(504,.04,wood,.91)),(.007,rub(.086,488,3820,1.6),.151),
               (.068,sweep(.28,.19,.106,138,910),.084),
               (.35,foot(92),1.56),(.351,chisel(1092)),(.386,knock(305,.109,iron)),
               (.42,rub(.696,357,1970,1.6),.078),(.93,knock(267,.045,wood),.48))
    chip(x,.35,7,.148)
    write('carve-rope',x,-21,.68,tail=.176,peak_at=.35)
    x = sum_at(1.8,(0,rub(.16,370,1470),.062),(.082,sweep(.28,.129,.094,273,1401),.054),
               (.363,chisel(1127)),(.367,knock(596,.25,iron,.39,0),.55),
               (.97,strain(.196,827,594,27,iron),.023),
               (1.167,knock(759,.094,iron,.82),.87),(1.279,chisel(789),.46),
               (1.342,chisel(844),.25),(1.381,chisel(817),.128))
    write('carve-dies',x,-22,.85,tail=.147)


def throat(d, f, step, vowel, fall=False):
    """Lip reed and a throat in series. Formants stay put as the reed changes."""
    t = axis(d)
    u = t/d
    join = ramp((u-.428)/.069)
    if fall:
        hz = f*(1-.49*ramp(u))
        amp = (1-u)**1.4
    else:
        hz = f*(1-step*join)
        amp = curve(t,0,.42,.11,1,.398,.84,.453,.55,.52,.98,.85,.79,1,.32)
    hz *= 1-.041*np.exp(-t/.029)+.0019*drift(t,.017)
    x = np.zeros_like(t)
    for k in range(1,26):
        p = hz*k
        oral = np.exp(-((p-vowel*(1-.13*join))/187)**2)
        brass = np.exp(-((p-1280)/390)**2)
        lip = (.27+oral+.42*brass)/(k**.54)
        x += lip*sine(hz*k,t,-.24*k)*amp**(1+k*.09)
    x += .072*air(t,503,2890)*amp + .22*windpipe(d,823,397)*(.33 if not fall else 1-u)
    return x*env(t,.036,.123)


def caller():
    for i in range(2):
        t = axis(1.6)
        x = windpipe(1.6,678-i*61,786,.0,thin=.27)
        x += .52*air(t,110,1040,[(341-i*17,14,9),(681,21,9)])
        x *= curve(t,0,.16,.38+.13*i,.91,.73,.52,1,.09)
        write(f'call-near{i+1}',x,-29,.94,tail=.193)
    t = axis(1.6)
    # A continuously narrowing stream with a hollow, whistling resonance.
    x = windpipe(1.6,554,1910,thin=.08)
    # Moving band of noise made by modulating the two quadratures with
    # independent turbulent fluctuations. No stable electronic glissando.
    theta = TAU/SR*np.cumsum(513+1190*(t/1.6)**1.53)
    x += .76*(np.sin(theta)*drift(t,.007)+np.cos(theta)*drift(t,.009))
    x *= curve(t,0,.18,.48,.46,.81,.76,.978,1.19,1,1.31)
    add(x,1.547,air(axis(.063),780,2140)*ramp(axis(.063)/.045),1.36)
    ready('call-breath',x,.53)
    for i,(f,v,cut,wet) in enumerate([(181,697,4900,.59),(168,643,1820,1.19),
                                         (192,523,1280,1.95),(157,544,950,3.28)]):
        x = sum_at(1.8,(0,throat(1.46-i*.07,f,.073+i*.004,v)))
        distant('call-'+str(i+1),x,-20.3-3.7*i,cut,wet)
    x = sum_at(.6,(0,knock(521,.035,iron,.45),.65),(0,windpipe(.47,1820,367,thin=.53),.14),
               (.082,knock(174,.065,hide,.33,.58),.48))
    write('call-cut',x,-24,.45,tail=.121)
    x = sum_at(1.8,(0,throat(1.65,162,0,591,True)),(.015,windpipe(1.48,830,274),.17),
               (1.26,knock(193,.083,iron,.26),.77))
    write('call-dies',x,-22.5,.86,tail=.23)


def straightener():
    for i in range(2):
        x = sum_at(.8,(0,foot(109+i*6)),(.024,knock(217+i*7,.063,wood,.38),.63),
                   (.027,knock(534-i*18,.097,iron,.68),.47))
        write(f'ruler-steps{i+1}',x,-27,.66,tail=.11)
    t = axis(1.)
    x = rub(1,113,1580,.84,1.78,.007,.005)
    x += .61*edge(1,212,203)*(.8+.29*drift(t,.028))
    x += .41*strain(1,511,484,73,iron)
    x *= curve(t,0,.54,.41,.82,.81,1,1,.73)
    add(x,0,knock(156,.13,iron),3)
    ready('ruler-line',x,.73,-22.3)
    t = axis(.6)
    x = edge(.6,582,407,iron)*(.065+.97*(t/.6)**2)
    x += .23*edge(.6,297,206,wood)
    x += .17*strain(.6,362,305,44)
    add(x,0,knock(426,.07,wood,.36),.92)
    ready('ruler-hangs',x,.64)
    for i in range(2):
        x = sum_at(1.4,(0,knock(72+i*6,.197,stone,.58,.05),1.14),
                   (0,knock(186-i*11,.148,wood,.75),1.18),
                   (.001,knock(327+i*12,.224,iron,.71,.006),.79),
                   (.002,knock(812-i*47,.078,stone,.84),.59))
        u = axis(.31)
        add(x,0,air(u,183,4160)*env(u,.001,.018)*np.exp(-u/.034),.21)
        write(f'ruler-falls{i+1}',x,-19.1,.72,tail=.17)
    t = axis(1.)
    x = sum_at(1,(0,sweep(.49,.24,.162,183,1560),.142),
               (.405,knock(668,.057,iron,.67),.73),(.496,knock(344,.048,wood),.49),
               (.704,sweep(.39,.339,.194,329,1850),.298))
    x += .084*edge(1,328,330)*curve(t,0,0,.37,.61,.46,.58,.54,0,.68,0,1,1.36)
    ready('ruler-levels',x,.35)
    for i in range(2):
        t = axis(.8)
        x = sweep(.8,.15,.101,176+52*i,1970+i*283)
        x += edge(.8,817+42*i,244)*.48*np.exp(-((t-.15)/.092)**2)
        x *= ramp((.347-t)/.02)
        add(x,.148,knock(358,.037,iron,.2,.21),2.71)
        add(x,.342,knock(237,.052,wood,.39),1.54)
        write(f'ruler-sweeps{i+1}',x,-21.5,.53,tail=.123,peak_at=.15)
    t = axis(.75)
    x = rub(.75,346,2031,1.71,.56,.004,.004)*(.017+.045*t)
    for j in range(13):
        a = .746*(1-(1-j/12)**1.69)
        notch = knock(1217+rng.uniform(-27,27),.019,wood,.69)
        add(x,a,notch*np.exp(-np.arange(len(notch))/(SR*.015)),.47+.073*j)
    ready('ruler-points',x,.32)
    t = axis(.9)
    x = strain(.96,155,94,19)[:len(t)]*.72+strain(.97,314,226,37)[:len(t)]*.49
    x += rub(.97,181,1030,.71)[:len(t)]*.24
    x = change_band(x,181,1140)
    x *= curve(t,0,.08,.21,.21,.32,.74,.39,.10,.53,.16,.66,.99,.77,.19,.85,.51,.96,1.12,1,1.19)
    for a in [.06,.38,.62,.79,.866]:
        add(x,a,knock(232-a*67,.042,wood,.49),.53+a*.77)
    ready('ruler-braces',x,.46)
    x = sum_at(1,(0,knock(69,.161,hide,.37,.29),1.42),(.001,knock(141,.104,wood,.52),1.13),
               (.003,knock(302,.076,stone,.78),.91),(.036,rub(.234,130,1285,1.1),.093),
               (.075,windpipe(.35,431,292,.81),.057))
    write('ruler-presses',x,-19.6,.76,tail=.142)
    for i in range(2):
        x = np.zeros(frames(1.2))
        for j,a in enumerate(([0,.105,.182,.269,.463,.541,.61,.862,.927],[0,.081,.159,.367,.457,.53,.611,.809,.889,.963])[i]):
            f = rng.uniform(374,528)
            add(x,a,knock(f,.018,hide,.58,.69),rng.uniform(.63,.93))
            add(x,a+.007,knock(f*2.71,.009,wood,.41,.36),.34)
            add(x,a+.004,windpipe(.058,716,347,.63,79),.048)
        write(f'ruler-counts{i+1}',x,-25.4,.32,tail=.119)
    t = axis(3)
    x = .022*strain(3,107,214,15)*ramp((2.6-t)/.28)
    for j,a in enumerate([0,.754,1.36,1.838,2.19,2.435,2.6]):
        f = 136*2**(j/5)
        add(x,a,knock(f,.092,wood,.58),.86+.055*j)
        add(x,a+.005,knock(f*2.41,.076,iron,.69),.53)
    u = axis(.4)
    add(x,2.6,hum(u,[.41,.66,.47,.31,.126,.12])*env(u,.023,.128),.24)
    write('ruler-straight',x,-18.8,.63,tail=.096)
    t = axis(6)
    x = sum_at(6,(0,rub(.57,257,1320,1.3),.123),(.074,knock(243,.137,wood,.36)),
               (.115,knock(555,.174,iron,.43,0),.56))
    u = axis(2.8)
    dust = rub(2.8,407,3920,1.29,.95)*curve(u,0,.18,.19,.86,.36,.61,.66,.22,1,0)
    add(x,.19,dust,.103)
    for _ in range(164):
        a = .31+rng.exponential(.52)
        if a < 2.64:
            add(x,a,knock(rng.uniform(481,1726),.012,stone,.39),rng.uniform(.016,.084)*np.exp(-a))
    x += .237*hum(t,[1,.49,.39,.25,.144,.091,.018,.027])*ramp((t-.173)/.72)*ramp((6-t)/4.84)
    write('ruler-dies',x,-18.4,.81,tail=.51)


# THE REVISED ZERO. Scale degrees from A, with a pure E and an open fourth.
# The C and F are low-integer minor colours against the hanging string.
ratios = (1,9/8,6/5,4/3,3/2,8/5,16/9)


def tune(degree):
    octave, i = divmod(degree,7)
    return 110 * 2.**octave * ratios[i]


def desk(kind, freq, length, force, clear, lock=None):
    """One player. An opening attack, a sounding length and a free release.
    Energy changes the spectrum as well as the level of each partial."""
    bowed = kind in ('bow','viol','bass')
    plucked = kind == 'wire'
    atk,rel = {'horn':(.083,.176),'bow':(.061,.132),'viol':(.114,.213),
               'bass':(.029,.104),'wire':(.003,.21),'pipe':(.108,.198)}[kind]
    atk = min(atk*rng.uniform(.86,1.11),length*.29)
    t = axis(length+rel)
    u = t/length
    e = ramp(t/atk)*ramp((length+rel-t)/rel)
    bow = np.maximum(.28,1+.04*drift(t,.069)+.021*drift(t,.012))
    if plucked:
        e *= np.exp(-u*2.15)
    elif kind in ('bass','bow'):
        e *= .68+.45*np.exp(-t/.116)+.09*np.sin(u*np.pi)
        e *= 1-.24*ramp((u-.52)/.5)
    else:
        e *= curve(t,0,.81,.12,.92,.33,.84,.65,1.04,.9,.86,1,.74)
    # A stable core, with bow slip confined to the outside desks.
    start_phase = rng.uniform(0,TAU)
    phase = TAU*freq*t + (start_phase if lock is None else lock)
    if kind in ('viol','bow'):
        phase += .28*np.sin(TAU*t*rng.uniform(4.38,5.2)+rng.random()*TAU)*ramp(t/.27)
        phase += .071*drift(t,.031)
    if kind == 'horn':
        phase += .38*np.exp(-t/.031)
    if plucked:
        phase += .29*ramp(t/.031)
    opening = np.clip(e*bow*force,0,1.33)
    x = np.zeros_like(t)
    count = min(26,int(8700/freq))
    for k in range(1,count+1):
        hz = k*freq
        if bowed:
            # Bridge and body resonances, partly suppressed even harmonics.
            v = (.82 if k%2==0 else 1.)*k**-.98
            v *= (.66+.8*np.exp(-((hz-267)/144)**2)+.41*np.exp(-((hz-522)/152)**2)
                  +.59*np.exp(-((hz-2290)/560)**2))
            v *= rng.uniform(.82,1.18)/(1+(hz/3920)**2)
        elif kind=='horn':
            v = k**-.82*(.56+.91*np.exp(-((hz-511)/330)**2)+.48*np.exp(-((hz-1080)/285)**2))
            v /= 1+(hz/(1650 if clear else 1340))**3
        elif plucked:
            v = np.sin(k*.69)*k**-.96/(1+(hz/2350)**2)
        else:
            v = (.41 if k%2==0 else 1.)/k**1.49
        offset = rng.uniform(-1.45,1.45) if bowed else -.31*k
        if bowed and lock is not None:
            offset = .51*offset-.31*k
        osc = np.sin(k*phase+offset)
        if k>1:
            osc *= (.26+.74*opening)**min(2.85,(k-1)*(.15 if bowed else .36))
        if plucked:
            osc *= np.exp(-t*k*.48)
        x += v*osc
    x = unit(x)
    if bowed:
        x += air(t,411,3090,[(996,166,2.8)])*(.049+.16*np.exp(-t/.053))
    else:
        x += air(t,320,2300)*(.028+.097*np.exp(-t/.073))
    x *= e*bow
    if plucked:
        add(x,0,knock(freq*1.48,.027,wood,.53),.46)
    return x


# Relative onsets, degree, sounding length and bow/breath pressure.
cantus = [
 [(0,7,1.39,1), (1.5,11,.41,1.08), (2,10,1.36,.96), (3.5,9,.4,.83)],
 [(0,8,2.21,.89), (2.5,6,.41,.7), (3,7,.84,.88)],
 [(0,10,.85,.91), (1,12,1.36,1.09), (2.5,11,.37,.82), (3,10,.83,.82)],
 [(0,8,1.39,.87), (1.5,11,1.85,.97)],
 [(0,7,1.38,.9), (1.5,11,.4,1.03), (2,10,1.32,.94), (3.5,9,.42,.87)],
 [(0,13,1.79,1.12), (2,11,.82,.96), (3,9,.72,.88)],
 [(0,12,1.36,1.03), (1.5,11,.41,.89), (2,10,.87,.92), (3,7,.76,.79)],
 [(0,8,.89,.85), (1,10,1.31,.96), (2.5,8,.84,.79)],
 [(0,7,1.38,1.13), (1.5,11,.42,1.13), (2,10,1.36,1.04), (3.5,9,.39,.93)],
 [(0,8,1.41,.94), (1.5,10,.41,1), (2,13,1.78,1.14)],
 [(0,12,1.36,1.04), (1.5,11,.42,.93), (2,10,1.36,.88), (3.5,9,.38,.83)],
 [(0,8,1.37,.97), (1.5,7,.43,.9), (2,8,1.33,.81)]
]

# Root, open fifth, inner part. The inner line answers the long notes.
harmony = [(-7,-3,2),(-8,-4,1),(-4,0,5),(-3,1,6),
           (-9,-5,0),(-5,-1,4),(-4,0,5),(-3,1,3),
           (-7,-3,2),(-8,-4,1),(-4,0,5),(-3,1,4)]
answer = [
 [(2.75,4,.64),(3.5,5,.37)],
 [(0,6,1.43),(1.5,3,.41),(2,1,1.49)],
 [(1.5,0,.89),(2.5,2,.39),(3,3,.84)],
 [(0,4,1.31),(2.5,6,.42),(3,5,.42),(3.5,4,.39)],
 [(0,2,1.71),(2,0,1.82)],[(0,-1,1.34),(1.5,2,1.29),(3,4,.8)],
 [(0,3,1.81),(2,5,1.73)],[(0,4,1.21),(1.5,6,.37),(2,4,1.48)],
 [(0,14,1.42),(1.5,11,1.32),(3,12,.85)],
 [(0,13,1.57),(2,10,.77),(3,8,.86)],
 [(0,7,1.75),(2,5,1.67)],[(0,4,2.34),(2.5,6,.39),(3,4,.62)]
]


def score(clear):
    # Reset for a shared performance, including bow attacks and drum strokes.
    global rng
    rng = np.random.default_rng(62873)
    ratio = 1. if clear else 1.01
    dry = np.zeros((2,frames(LENGTH)))
    send = np.zeros_like(dry)
    def place(at,x,gain,pan,depth):
        for side in (0,1):
            amp = gain*np.sqrt(1+(2*side-1)*pan)
            add(dry[side],at,x,amp,True)
            add(send[side],at,x,amp*depth,True)

    def note(at,kind,degree,duration,gain,force,pan,depth=.72,lock=None):
        voice = desk(kind,tune(degree)*ratio,duration,force,clear,lock)
        place(at,voice,gain*force,pan,depth)

    # The sustained reference is a bowed string under the changing basses.
    # Make periodic notes, not a truncated drone at the altered tuning.
    for j in range(6):
        note(8*j,'pipe',0,8.08,.29,.86,.02,.52)
    for bar,(root,fifth,third) in enumerate(harmony):
        start = bar*4
        weight = [1,.84,.93,.85,.96,1.04,.98,.86,1.08,1.12,1.05,.93][bar]
        for pos,key,d,v in cantus[bar]:
            a = start+pos
            # Let the viol arrive a little late, still in phase at the root.
            ph = a*2.71
            note(a,'horn',key,d,.681 if clear else .596,v,-.09,.62,ph)
            note(a+.013,'viol',key,d*.99,.199 if clear else .254,v,.36,.93,
                 ph+.013*TAU*tune(key)*ratio+.43)
            if bar in (2,3,6,8,9,10,11):
                note(a+.007,'bow',key-7,d*.96,.314,v,-.34)
        for pos,key,d in answer[bar]:
            note(start+pos,'viol',key,d,.366,.94,.47,1.08)
            if bar>=4:
                note(start+pos+.016,'pipe',key+7,d,.137 if clear else .092,.89,-.52,1.1)
        # A slow changing chord behind the antiphony.
        note(start,'viol',third,3.69,.216,.83,-.53,1.14)
        note(start+.018,'bow',fifth+7,2.74,.187,.91,.39,.98)
        note(start,'bass',root,1.64,1.07,weight,.04,.57)
        note(start+2,'bass',root,1.32,.88,weight,-.05,.61)
        # Measured, offset against the drum like the heel and toe of a step.
        march = [(0,root+7,.63,1),(.75,fifth+7,.16,.56),(1,fifth,.35,.9),
                 (1.5,root+7,.29,.73),(2,root+7,.54,1),(2.75,fifth,.18,.64),
                 (3,fifth+7,.4,.79),(3.5,fifth,.31,.85)]
        if bar in (3,7,11):
            march = march[:5]+[(3,root+7,.29,.7)]
        for pos,key,d,v in march:
            note(start+pos,'bow',key,d,.444,v*weight,-.3,.66)
            if pos in (0,1.5,2.75,3.5):
                note(start+pos,'wire',key+7,.87,.355,v,.37,.92)
        # Skin heads, muffled side drum and a single oak heel.
        for pos,v in [(0,1.0),(2,.76),(3.5,.49)]:
            if bar in (3,7,11) and pos==3.5:
                continue
            at = start+pos
            place(at,knock(55*ratio,.32,hide,.16,.48),4.58*weight*v,0,.88)
            place(at+.013,knock(110*ratio,.134,hide,.29,.31),2.13*v,-.1,.76)
        for pos,v in [(1,.63),(3,.72)]:
            at = start+pos
            place(at,knock(165*ratio,.093,wood,.38),1.21*v,.23,.91)
            t = axis(.48)
            snares = air(t,313,3230,[(726,128,2.1)])*env(t,.003,.056)*np.exp(-t/.081)
            place(at+.005,snares,.373*v,-.24,.82)
        if bar in (2,5,8,9,10):
            for pos in (3.5,3.75):
                place(start+pos,knock(220*ratio,.059,hide,.3),.86,.21,.69)
        if bar in (3,7,11):
            # A shadow of the next entrance during the breath.
            place(start+3.21,sweep(.99,.753,.287,130,1078),.178,.17,1.33)
            note(start+3.5,'wire',4,1.12,.276,.78,.44,.92)
    for side in (0,1):
        ret = convolve(.78*send[side]+.22*send[1-side],HALL[side],True)
        dry[side] += (.56 if clear else .71)*ret
        dry[side] = change_band(dry[side],32,10200,True)
    return dry


def main():
    started = time.perf_counter()
    OUT.mkdir(exist_ok=True,parents=True)
    beds()
    world()
    leaner()
    recarver()
    caller()
    straightener()
    for name in pieces:
        write(name,score(name=='ruler2'),-18,loop=True)
    meta = {key:dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=LENGTH) for key in pieces}
    (OUT/'music.json').write_text(json.dumps(meta,indent=2)+'\n')
    print('Rendered The Pillar in %.2f seconds.'%(time.perf_counter()-started))


if __name__ == '__main__':
    main()
