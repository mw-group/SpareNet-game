"""The Last Night of Tallow Hollow. Run with Python 3 and NumPy."""
import time
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = 2*np.pi
OUT = Path("out")
SEED = 31415926
rng = np.random.default_rng(SEED)


def u(a=0., b=1.):
    return rng.uniform(a, b)


def hz(m):
    return 440*2**((m-69)/12)


def clock(seconds):
    return np.arange(round(seconds*SR))/SR


def curve(t, *pairs):
    return np.interp(t, pairs[::2], pairs[1::2])


def ramp(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def env(t, attack, decay, release=.015):
    return ramp(t/attack)*np.exp(-t/decay)*ramp((t[-1]-t)/release)


def unit(x, window=None):
    a = x if window is None else x[:int(SR*window)]
    return x / (np.sqrt(np.mean(a*a))+1e-12)


def add(dest, when, sound, gain=1.):
    i = round(when*SR)
    n = min(len(sound), len(dest)-i)
    if n > 0:
        dest[i:i+n] += gain*sound[:n]


def fftsize(n):
    return 1 << (int(n)-1).bit_length()


def band(f, lo, hi, order=3):
    return (1+(lo/np.maximum(f,.01))**(2*order))**-.5 * (1+(f/hi)**(2*order))**-.5


def filter_audio(x, lo=25, hi=9000, peaks=(), order=3):
    # Gaussian body modes above the broad soundboard response.
    n = fftsize(len(x)+2048)
    f = np.fft.rfftfreq(n, 1/SR)
    h = band(f, lo, hi, order)
    if peaks:
        h *= 1+sum(g*np.exp(-.5*((f-c)/w)**2) for c,w,g in peaks)
    return np.fft.irfft(np.fft.rfft(x,n)*h,n)[:len(x)]


def noise(t, lo, hi, peaks=(), order=3):
    return unit(filter_audio(rng.standard_normal(len(t)),lo,hi,peaks,order))


def modes(t, freqs, decay, amps=None, attack=.0006, bend=0, rate=.03):
    # An impulse acting on a collection of damped modes, with optional tension loss.
    warped = t + bend*rate*(1-np.exp(-t/rate)) if bend else t
    y = np.zeros_like(t)
    if amps is None:
        amps = np.arange(1,len(freqs)+1)**-.72
    for f,d,g in zip(freqs,np.broadcast_to(decay,len(freqs)),amps):
        y += g*np.sin(TAU*f*warped+u(-.6,.6))*np.exp(-t/d)
    return y*ramp(t/attack)*ramp((t[-1]-t)/.012)


def impulse(length, scale, side):
    # Sparse arrivals from timber and stone, then an increasingly dense diffuse field.
    t = clock(length)
    h = np.zeros_like(t)
    for i,delay in enumerate([.013,.021,.029,.036,.047,.057,.071,.083,.106,.131,.158]):
        j = round((delay*scale+u(-.003,.003))*SR)
        h[j] += (-1)**(i+side)*u(.28,.54)*np.exp(-delay*14)
    h = filter_audio(h,85,5600)
    tail = np.zeros_like(t)
    for lo,hi,rt,level in [(70,490,.94,1.),(340,2200,.73,.74),(1700,6200,.37,.32)]:
        tail += noise(t,lo,hi)*level*np.exp(-6.91*t/(rt*length))
    tail *= ramp((t-.022*scale)/(.054*scale))*ramp((t[-1]-t)/.05)
    h += tail*(.91/np.linalg.norm(tail))
    return h/np.linalg.norm(h)


class Room:
    def __init__(self, length, scale):
        self.ir = [impulse(length,scale,s) for s in (0,1)]

    def wet(self, src, loop=False):
        n = len(src)
        size = fftsize(n+len(self.ir[0])-1)
        spec = np.fft.rfft(src,size)
        ans = np.empty((2,n))
        for c,h in enumerate(self.ir):
            a = np.fft.irfft(spec*np.fft.rfft(h,size),size)
            ans[c] = a[:n]
            if loop:
                ans[c,:len(h)-1] += a[n:n+len(h)-1]
        return ans


def db(x):
    return 20*np.log10(np.maximum(x,1.e-12))


def k_weight(f):
    # BS.1770 shelf and RLB high pass, via the bilinear transform at 44.1 kHz.
    z = np.exp(-1j*(TAU/SR)*f)
    k = np.tan(np.pi*1681.974450955533/SR)
    q = .7071752369554196
    v = 10**(3.999843853973347/20)
    a, b = (1-z)**2, (1+z)**2
    s = 1-z*z
    shelf = (v*a+v**.4996667741545416*k/q*s+k*k*b)/(a+k/q*s+k*k*b)
    k = np.tan(np.pi*38.13547087602444/SR)
    q = .5003270373238773
    return shelf*a*(1+k/q+k*k)/(a+k/q*s+k*k*b)


def loudness(x):
    n = fftsize(x.shape[1]+4096)
    h = k_weight(np.fft.rfftfreq(n,1/SR))
    energy = sum(np.fft.irfft(np.fft.rfft(c,n)*h,n)[:x.shape[1]]**2 for c in x)
    step = SR//10
    e = energy[:len(energy)//step*step].reshape(-1,step).mean(1)
    blocks = np.convolve(e,np.ones(4)/4,'valid')
    blocks = blocks[blocks>10**((-70+.691)/10)]
    if not blocks.size:
        return -np.inf
    return -.691+10*np.log10(np.mean(blocks[blocks>blocks.mean()/10]))


def truepeak(x, loop=False):
    # Four phases of a Kaiser-windowed sinc interpolator, including original samples.
    pk = np.max(np.abs(x))
    a = np.arange(-23,25)
    for frac in (.25,.5,.75):
        h = np.sinc(a-frac)*np.kaiser(len(a),9)
        for c in x:
            y = np.correlate(np.pad(c,(23,24),mode='wrap' if loop else 'constant'),h/h.sum(),'valid')
            pk = max(pk,np.max(np.abs(y)))
    return pk


def master(x, loop):
    n = x.shape[1]
    # Filtering with periodic handles keeps even the slow bass continuous across the seam.
    for c in x:
        y = np.pad(c,8192,mode='wrap' if loop else 'constant')
        c[:] = filter_audio(y,29 if loop else 34,8100,order=5)[8192:-8192]
        if loop:
            c -= c.mean()
        else:
            fade = ramp(clock(n/SR)/.00065)*ramp(clock(n/SR)[::-1]/.065)
            c -= (c*fade).sum()/fade.sum()
            c *= fade
    return x


def write(name, x, target=-2., loop=False):
    x = master(x,loop)
    if loop:
        # Move the cut at most a few milliseconds without changing any samples.
        slopes = np.max(abs(np.diff(x[:,:385],axis=1)),axis=0)
        x = np.roll(x,-1-int(np.argmin(slopes)),axis=1)
        x *= 10**((-18-loudness(x))/20)
        # Stereo-linked gain control with circular lookahead and a slow recovery.
        step = 49
        level = np.max(np.abs(x.reshape(2,-1,step)),axis=(0,2))
        gain = np.maximum(0,db(level)+1.95)
        pad = np.pad(gain,210,mode='wrap')
        g = np.maximum.reduce([np.roll(pad,i)*(1-i/175 if i>0 else 1+i/18)
                               for i in range(-18,176,3)])
        g = np.maximum(g,pad)
        gain = np.convolve(g,np.ones(9)/9,'same')[210:-210]
        x *= 10**(-np.interp(np.arange(x.shape[1])/step,np.arange(len(gain)),gain,period=len(gain))/20)
        x *= 10**(min(-18-loudness(x),-1.5-db(truepeak(x,True)))/20)
    else:
        x *= 10**(target/20)/truepeak(x)
    assert np.max(np.abs(x)) < .9
    pcm = np.rint(x.T*32768).astype('<i2')
    with wave.open(str(OUT/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','NONE'))
        f.writeframes(pcm.tobytes())
    print('%6.2fs  %s' % (time.monotonic()-start,name),flush=True)


def path(t,f,drift,vib,rate,delay):
    # Accumulate instantaneous frequency, avoiding phase resets at pitch changes.
    cents = np.interp(t,np.arange(0,t[-1]+.16,.15),
                      rng.normal(0,drift,len(np.arange(0,t[-1]+.16,.15))))
    cents += vib*ramp(t/delay)*np.sin(TAU*rate*t+.45*np.sin(7*t)+u(0,6))
    return np.cumsum(f/SR*np.exp2(cents/1200))


@lru_cache(None)
def bow_tables(note,seat):
    # Periodic Helmholtz-like slip, filtered by the bridge and the wooden body.
    k = np.arange(1,min(90,int(10600/hz(note))))
    f = k*hz(note)
    h = np.ones_like(f)*.48
    for center,width,g in [(107,22,.7),(181,36,.8),(277,45,1.4),(462,84,1.2),
                           (700,115,.8),(1350,290,.49),(2450,440,.57)]:
        h += g*np.exp(-.5*((f-center*(1+.016*seat))/width)**2)
    h *= (1-.44*np.cos(TAU*k*(.094+.016*seat)))/k**.92
    spec = np.zeros(1025,complex)
    spec[k] = h*np.exp(1j*(.3*np.sin(k*2.33+seat)+.0009*k*k))
    soft = np.fft.irfft(spec*np.exp(-np.arange(1025)*hz(note)/1870))
    firm = np.fft.irfft(spec)
    scale = np.std(soft)
    return tuple(np.r_[w,w[0]]/scale for w in (soft,firm))


def bow(note,dur,seat,short):
    rel = .115 if short else .54
    t = clock(dur+rel)
    a,b = bow_tables(note,seat)
    p = path(t,hz(note)*2**((seat*5.8+u(-2,2))/1200),2.3, u(6,14),u(4.4,5.65),.41)
    p = (p+u())*2048
    i = p.astype(int)
    frac = p-i
    i %= 2048
    pressure = (.24+.52*np.exp(-t/.065)) if short else (.26+.14*np.sin(4*t+seat)+.2*ramp(t/.64))
    y = (a[i]+frac*(a[i+1]-a[i]))*(1-pressure)+(b[i]+frac*(b[i+1]-b[i]))*pressure
    hair = noise(t,820,4900,[(1800,450,1.4)])
    y += hair*(.067+(.25 if short else .09)*np.exp(-t/.044))
    if short:
        return y*env(t,.013,.65*dur,.15)
    shape = ramp(t/min(dur*.55,u(.32,.63)))*ramp((t[-1]-t)/rel)
    return y*shape*(.88+.105*np.sin(4.5*t+seat)+.067*np.sin(9*t+u(0,5)))


def felt(note, dur, force):
    t = clock(dur+1.65)
    f = hz(note)
    y = np.zeros_like(t)
    for k in range(1,min(15,1+int(9100/f))):
        partial = f*k*np.sqrt(1+.00021*k*k)
        amp = (1+.38*np.sin(1.4*k))*np.exp(-partial/(1590+950*force))/k**.83
        # Coupled courses beat more slowly in the bass. Upper strings lose energy first.
        p = TAU*partial*t
        voice = np.sin(p)+.71*np.sin(p*1.00135+.16*k)
        if k <= 3:
            voice += .39*np.sin(p*.9989+.24)
        y += amp*voice*np.exp(-t*(.75+.54*k+.00047*f))
    y *= .18+.82*np.exp(-np.maximum(t-dur,0)/.17)
    y += .22*noise(t,230,3240)*np.exp(-t/.017)+.17*modes(t,[171,293,443],.063)
    return unit(y,.18)*ramp(t/.004)*ramp((t[-1]-t)/.23)


def flute(note,dur):
    t = clock(dur+.32)
    p = TAU*path(t,hz(note),4,13,5,.48)-.68*(1-np.exp(-t/.038))
    air = noise(t,630,5100,[(hz(note)*2,130,1.6),(2700,390,.8)])
    puff = np.exp(-t/.09)
    y = np.sin(p)+(.25+.12*np.sin(6*t))*np.sin(2*p+.45)+.13*np.sin(3*p+1.2)
    y += .045*np.sin(4*p+.8)+air*(.112+.23*puff)
    return y*1.28*ramp(t/.132)*ramp((t[-1]-t)/.36)*(.97+.068*np.sin(31*t)+.11*np.sin(5*t))


def bronze(note,length):
    t = clock(length)
    f = hz(note)
    y = np.zeros_like(t)
    # Hum, prime, tierce, quint and nominals, split by a slightly oval casting.
    for r,g,dec in [(.502,.51,3.3),(1,.91,2.35),(1.194,.53,1.76),(1.503,.21,1.39),
                    (2.006,.64,1.83),(2.515,.29,.9),(2.72,.34,.54),(3.03,.31,.72),
                    (3.78,.23,.48),(4.16,.24,.38),(5.43,.18,.27),(6.66,.13,.16),
                    (7.52,.12,.11),(9.09,.079,.087),(11.67,.06,.051)]:
        p = TAU*f*r*t
        y += g*(np.sin(p)+.69*np.sin(p+TAU*t*u(.31,2.1)*np.sqrt(r)))*np.exp(-t/dec)
    y += .39*noise(t,180,3900)*np.exp(-t/.024)
    return unit(y,.35)*ramp(t/.007)*ramp((t[-1]-t)/.72)


def drum(f,deep=True):
    t = clock(1.34 if deep else .72)
    y = modes(t,f*np.array([1,1.49,1.99,2.38,2.92,3.67,4.76]),
              np.array([.259,.164,.135,.088,.118,.049,.066])*(1 if deep else .59),
              [1,.55,.32,.28,.18,.14,.09],.003,.39,.032)
    y += noise(t,65,320)*env(t,.002,.092)*.41
    y += noise(t,350,2050 if deep else 4100)*env(t,.0015,.018)*(.32 if deep else .6)
    return unit(y,.12)


# Each row is bass, tenor, alto, upper line. The bass moves under held common tones.
ROAD = [
 (38,45,53,64),(34,46,53,62),(33,48,53,60),(33,49,52,58),
 (38,45,53,57),(36,43,52,58),(34,41,50,57),(33,40,49,55),
 (31,43,50,58),(34,41,50,57),(36,43,51,55),(33,40,49,58),
 (34,41,50,57),(29,41,48,55),(31,43,50,53),(33,40,49,52),
 (38,45,53,64),(34,46,53,62),(31,43,50,58),(33,40,49,55)]
THEME = [(0,74,1.2),(1.5,69,.39),(2,70,1.25),(3.5,65,.43),(4,64,1.45)]
ANSWER = [(5.75,62,.9),(7,65,.46),(8,69,1.7),(10,72,.64),(11,67,.73),
          (12.5,65,.84),(14,64,1.05)]


class Score:
    def __init__(self,bars,bpm):
        self.beat = 60/bpm
        self.n = round(4*bars*self.beat*SR)
        self.dry = np.zeros((2,self.n))
        self.send = np.zeros(self.n)

    def play(self,at,sound,level,pan,depth,jitter=.016):
        i = round(SR*(at*self.beat+u(-jitter,jitter)))%self.n
        v = sound*(level*u(.91,1.08))
        # Split both direct sound and send when a player sustains into bar one.
        for j,a in ((i,v[:self.n-i]),(0,v[self.n-i:])):
            if not len(a):
                continue
            self.dry[0,j:j+len(a)] += a*np.sqrt(1-pan)
            self.dry[1,j:j+len(a)] += a*np.sqrt(1+pan)
            self.send[j:j+len(a)] += depth*a

    def strings(self,at,note,beats,gain,pan,short=False):
        for chair in ((-1,1) if short else (-1,0,1)):
            self.play(at,bow(note,beats*self.beat,chair,short),gain*(.68 if short else .52),
                      pan+chair*.19,.26 if short else .39,.008 if short else .032)

    def phrase(self,at,notes,gain,wind=False,transpose=0):
        for pos,n,d in notes:
            dur = d*self.beat
            v = gain*(1 if d>.85 else .73)*u(.89,1.1)
            wavelet = flute(n+transpose,dur) if wind else felt(n+transpose,dur,v)
            self.play(at+pos,wavelet,v,.32 if wind else -.27,.55 if wind else .44,.026)

    def finish(self,name):
        room = Room(3.85 if name=='music' else 2.65,1.29)
        reverb = room.wet(self.send,True)
        reverb *= .57*unit_scale(self.send)/unit_scale(reverb)
        print(name, 'room / direct dB',round(db(unit_scale(reverb)/unit_scale(self.dry)),2))
        write(name,self.dry+reverb,loop=True)


def unit_scale(x):
    return np.sqrt(np.mean(x*x))


def walk():
    s = Score(20,72)
    for bar,row in enumerate(ROAD):
        at = 4*bar
        weight = [.79,.94,1.08,.47,.96][bar//4]
        for j,(note,level,pan) in enumerate(zip(row,[.53,.36,.31,.226],[-.09,.31,-.43,.14])):
            if j==3 and 12<=bar<=15:
                continue
            s.strings(at-.22+j*.054,note,4.03,weight*level,pan)
        if bar not in (3,7,12,13,15,19):
            s.play(at,drum(54),weight*.52,0,.29)
        if 7<=bar<=11 or bar==18:
            s.play(at+2.54,drum(79,False),.31,-.18,.33)
        if bar not in (12,15):
            s.phrase(at,[(.07,row[0]+12,2.4),(2.47,row[2]+5 if bar==0 else row[1]+12,1.14)],.36*weight)
    s.phrase(.48,THEME+ANSWER,.99)
    s.phrase(8.45,[(0,65,2.2),(2.5,64,1.45),(4,62,1.7),(6,61,1.13)],.41,True)
    s.phrase(16.27,THEME+[(6,67,.74),(7,70,.48),(8,69,2.14),(11,65,.45),
                           (12,64,1.7),(14,61,1.25)],.69,True)
    s.phrase(17,[(0,57,1.2),(1.5,62,.84),(3,60,1.21),(5.5,55,.86),(7,53,1.52),
                 (10,57,.7),(11,58,.82),(13,57,.88)],.72)
    s.phrase(32.31,[(0,79,1),(1,74,.53),(1.76,75,.72),(3,70,.61),(4,69,1.37),
                     (5.5,65,.81),(6.5,69,.63),(7,70,.73),(8,72,1.2),(9.5,67,.41),
                     (10,68,1.14),(11.5,63,.44),(12,64,1.33),(14,61,.95)],.92)
    s.phrase(34,[(0,58,2),(3,62,1.75),(5,65,1.4),(7,63,1.9),(10,61,2.4)],.53,True)
    s.phrase(48.51,[(0,74,1.5),(2,69,.8),(4,70,2.4),(7.6,65,1.83),(10,64,1.65),(13.5,61,1)],.6)
    s.phrase(64.44,THEME+[(6,62,.72),(7,65,.47),(8,67,1.6),(10,70,.65),
                         (11,69,.69),(12,64,1.35),(14,61,1.08)],1.02)
    s.phrase(64.42,THEME+[(6,65,1.68),(8,62,2.35),(11,65,.75),(12,64,2.73)],.52,True,-12)
    for beat,n,g in [(6.7,50,.25),(31.9,55,.26),(48,50,.33),(78.5,57,.26)]:
        s.play(beat,bronze(n,9),g,.49,.92)
    s.finish('music')


def fight():
    s = Score(24,128)
    for bar,row in enumerate(ROAD[:12]+ROAD[4:12]+ROAD[-4:]):
        at = bar*4
        bass,ten,alto,top = row
        weight = [1,.94,1.1,.71,1.06,1.17][bar//4]
        line = [bass+12,ten,bass+12,alto,ten,bass+12,ten,alto]
        if bar%2:
            line[5:] = [alto,top,ten]
        for i,note in enumerate(line):
            if (bar in (7,15,23) and i>=6) or (12<=bar<15 and i in (1,4,5)):
                continue
            accent = i in (0,3,6)
            s.strings(at+.5*i,note,.49 if accent else .31,weight*(.92 if accent else .59),-.28,True)
        s.strings(at-.14,bass,3.83,.57*weight,.04)
        s.strings(at+.85,alto,2.92,.29*weight,.42)
        for pos,v in [(0,1.25),(1.51,.79),(3,1.02)]:
            if 12<=bar<15 and pos>0:
                continue
            s.play(at+pos,drum(u(49,57)),weight*v,0,.24,.008)
        for pos in ([1,2.52,3.5] if bar%4!=3 else [1,2,2.5,3.25,3.52,3.76]):
            s.play(at+pos,drum(u(85,115),False),weight*u(.47,.83),u(.17,.38),.34,.009)
        if bar>=4 and bar!=15:
            s.strings(at+1.53,top,.45,.54,.45,True)
            s.strings(at+3,alto+12,.5,.47,.47,True)
    for at in [0,16,64,80]:
        s.phrase(at+.03,THEME+ANSWER,.94 if at<80 else 1.1,at==16)
    for at in (32,48):
        s.phrase(at+.1,[(p*.81,n+5,d*.76) for p,n,d in THEME]+
                 [(5,74,.62),(6,70,1.34),(8,72,1.5),(10,67,1),(11,63,.5),(12,64,2.3)],.88,at==32)
    for at in [7.5,31.5,63.5,87.5]:
        s.play(at,bronze(50,5.2),.41,.3,.74)
    s.finish('battle')


class Effect:
    def __init__(self,length):
        self.x = np.zeros((2,round(SR*length)))

    def put(self,at,y,g=1.,pan=0.):
        for ch,side in enumerate([-1,1]):
            add(self.x[ch],at+max(0,-side*pan*.00048),y,g*np.sqrt(1+side*pan))

    def save(self,name,pk=-2.,wet=.21,space='lane',echo=0.):
        dry = self.x.mean(0)
        if echo:
            # Reflected copies of the report lose treble with distance. Side streets
            # return later, quieter and less distinctly than the opposite house.
            for d,p,g,h in [(.076,-.64,.26,3840),(.129,.76,.2,2950),(.221,-.35,.13,2160),
                            (.36,.59,.085,1870),(.563,-.7,.049,1240),(.864,.41,.027,950)]:
                reflection = filter_audio(dry,65,h)
                self.put(d,reflection,g*echo,p)
                self.put(d+u(.006,.017),reflection,-g*.46*echo,p*.81)
        # A unit-energy, coloured impulse can boost bass by more than 12 dB.
        # Set the diffuse return in relation to the source after convolution.
        tail = rooms[space].wet(self.x.mean(0))
        self.x += 1.36*wet*tail*unit_scale(dry)/unit_scale(tail)
        write(name,self.x,pk)


def blast(shotgun=False):
    a = Effect(2.17 if shotgun else 1.93)
    t = clock(.93)
    scale = .83 if shotgun else 1
    # Primer, supersonic snap, gas jet and low pressure wave.
    jet = noise(t,410,6150)*env(t,.00042,.011/scale)
    jet += .85*noise(t,180,2410)*env(t,.001,.031/scale)
    jet += .56*noise(t,75,840)*env(t,.002,.079/scale)
    wavefront = modes(t,scale*np.array([84,119,166,273,402]),
                      [.075,.055,.043,.026,.012],[1,.69,.44,.32,.28],.001,.85,.009)
    report = np.tanh(1.23*jet+.89*wavefront)+.8*wavefront
    a.put(.001,report)
    a.put(.0011,noise(t,1350,7400)*env(t,.00032,.0038),1.45)
    if shotgun:
        for d in [.004,.014,.024]:
            a.put(d,noise(t,90,1500)*env(t,.002,.054),.29,u(-.42,.42))
        a.put(.01,noise(t,44,170)*env(t,.006,.138),.31)
    # Limit only the direct pressure spike, keeping the reflections uncompressed.
    if shotgun:
        # Push the gas front ahead of the lower, slower second pressure maximum.
        a.x *= 1 + 1.43*np.exp(-clock(a.x.shape[1]/SR)/.009)
    a.x[:] = 2.06*np.tanh(a.x/2.06)
    a.put(.047,metal(590,.044),.127,.18)
    a.save('shotgun' if shotgun else 'pistol',-1.65,.36,'hills',1.04)


def metal(f,d):
    t = clock(d*4+.04)
    y = modes(t,np.array([1,1.73,2.59,3.7,5.26])*f,
              d*np.array([.61,1,.55,.71,.41]),[.71,.48,.36,.29,.24],.0004)
    y += .9*noise(t,640,6800)*env(t,.00024,.0045)
    return y


def reload_gun():
    a = Effect(2.34)
    for time,f,v,p in [(.018,780,.64,-.11),(.117,445,.88,-.18),(.32,932,.62,.13),
                       (.53,1230,.48,.19),(.722,1120,.36,.12),(.931,1160,.43,.08),
                       (1.27,541,.72,-.13),(1.53,365,1,-.07),(1.776,658,.71,.13)]:
        a.put(time,metal(f,u(.022,.052)),v,p)
        a.put(time+u(.011,.027),metal(f*.71,.023),v*.49,p)
        t = clock(.18)
        a.put(time+.003,modes(t,[192,317,491],.024),v*.51,p)
    t = clock(.4)
    for i in range(7):
        a.put(1.068+.019*i+.002*i*i,metal(995+u(-50,50),.009),.24,-.21)
    for at in [.07,.46,1.03,1.55]:
        a.put(at,noise(t,220,2600)*env(t,.052,.098),.143,u(-.28,.28))
    a.save('reload',-5,.19,'wood')


def splinter(scale):
    t = clock(.116)
    freqs = np.array([493,867,1282,2313,3092])*scale
    return (modes(t,freqs,[.014,.008,.012,.005,.003],[.66,.58,.42,.38,.26],.00028,-.16,.003)
            +noise(t,610,5140)*env(t,.00035,.008)*.89)


def fracture(a,at,span,g):
    for i in range(18):
        d = 0 if i==0 else u()**1.7
        a.put(at+span*d,splinter(u(.68,1.69)),g*(1 if i==0 else u(.19,.63)*(1-.63*d)),u(-.39,.39))
    t = clock(.47)
    a.put(at,noise(t,169,1290)*env(t,.003,.053),.59*g)
    a.put(at+.001,modes(t,[112,183,334,476],[.073,.043,.055,.021],
                        [1,.66,.47,.31],.002,.39,.013),g*.90)


def wax():
    a = Effect(.92)
    fracture(a,.003,.153,1.)
    for i in range(9):
        a.put(u(.141,.41),splinter(u(1.08,1.91)),u(.032,.117),u(-.52,.52))
    a.save('hit-wax',-3,.19)
    a = Effect(3.67)
    fracture(a,.018,.44,.86)
    fracture(a,.452,.33,.54)
    t = clock(2.18)
    # The shell gives way. Successively lower bands of friction move down the body.
    for i,center in enumerate([840,571,358,219,121]):
        y = noise(t,.62*center,center*1.4)*env(t,.123,.304)
        a.put(.24+i*.157,y,.356,u(-.28,.28))
    a.put(1.04,drum(69),.47)
    a.put(1.105,noise(t,79,680)*env(t,.024,.135),.54)
    for i in range(64):
        pos = u()**1.41
        f = u(205,810)*(1-.22*pos)
        d = u(.008,.032)
        t = clock(6*d)
        # A collapsing air cavity rises in pitch as its radius shrinks.
        pop = modes(t,[f,1.87*f,2.56*f],[d,.73*d,.44*d],[1,.36,.23],.0019,-.44,.012)
        pop += noise(t,670,3600)*env(t,.001,.005)*.33
        a.put(1.09+2.11*pos,pop,(1-.69*pos)*u(.097,.43),u(-.59,.59))
    a.save('melt',-3,.24)


def voice(high):
    a = Effect(3.07 if high else 3.63)
    t = clock(2.4 if high else 2.98)
    dur = t[-1]
    z = t/dur
    pitch = curve(z,0,.77,.15,.96,.36,1.08,.52,1,.7,.95,.85,.79,1,.72)
    if high:
        pitch = curve(z,0,.87,.18,1.07,.34,1.02,.52,.85,.62,.83,.79,.94,1,.71)
    p = path(t,(156 if high else 98)*pitch,9,21,4.35,.42)
    phase = p%1
    # Glottal flow builds gradually, then snaps shut. Differentiate for lip radiation.
    flow = ramp(phase/.46)*(1-ramp((phase-.46)/.184))
    source = unit(np.gradient(flow))*(1+.24*np.sin(np.pi*p)+.092*np.sin(23*t))
    air = noise(t,139,4410)
    source += air*(.154+.39*phase**4+.38*z**6)
    source += .14*noise(t,55,152)*(1-ramp(z/.17)+ramp((z-.74)/.25))
    # Moving mouth from rounded oo to open aw/eh and back, preserving shared phase.
    def vowel(resonances):
        params = [(f*(1.12 if high else 1),w,g) for f,w,g in zip(
            resonances,[64,91,142,210],[13,9.8,6.4,3.2])]
        return unit(filter_audio(source,115,3660,params))
    opening = curve(z,0,0,.21,.24,.38,.84,.47,1,.58,.81,.77,.27,.94,.11,1,0)
    y = vowel([324,811,2127,3160])*(1-opening)+vowel(
        [588,1470 if high else 962,2440,3350])*opening
    y *= curve(z,0,0,.086,.22,.185,.74,.37,1,.54,.78,.64,.49,.74,.71,.93,.18,1,0)
    y += .158*air*(env(t,.068,.21)+env(t[::-1],.152,.24))
    if high:
        # The higher voice catches and tries to start a second breath.
        y *= curve(z,0,1,.37,1,.56,.21,.64,.47,.77,1.12,1,1)
    a.put(.01,y,.76,-.08 if high else .09)
    a.put(.043,filter_audio(y,120,1130),.173,.43 if high else -.39)
    a.save('moan2' if high else 'moan1',-6,.33)


def foot(wood,i):
    a = Effect(.83 if wood else .68)
    shift = [1.02,.903,1.125,.96][i]
    pan = .127*(-1)**i
    t = clock(.44)
    for at,g,k in [(.009,1.,1),([.096,.121,.082,.105][i],.41 if wood else .53,1.27)]:
        # Heel strike followed by transfer of weight to the ball of the foot.
        impact = noise(t,65,410)*env(t,.004,.04)
        a.put(at,impact,g*.54,pan)
        a.put(at,noise(t,330,1760)*env(t,.001,.013),g*.38,pan)
        if wood:
            plank = modes(t,np.array([124,183,294,404,652,932])*shift,
                       [.068,.082,.053,.044,.028,.016],[.86,.69,.51,.37,.29,.18],.002,.073,.009)
            a.put(at,plank,g,pan)
        else:
            floor = modes(t,np.array([141,307,631,1035,1923])*shift*k,
                       [.031,.023,.015,.011,.009],[.84,.63,.51,.42,.32],.001)
            a.put(at,floor,g,pan)
            a.put(at,noise(t,1400,5400)*env(t,.001,.023),.64*g,pan)
    if wood:
        for j in range(6):
            a.put(.12+j*.011+u(0,.003),splinter(.57*shift),.089,pan)
    else:
        for j in range(19):
            a.put(u(.061,.248),splinter(u(1.2,2)),u(.028,.12),pan+u(-.28,.28))
    a.put(.024,noise(t,610,3520)*env(t,.076,.063),.45 if wood else .51,pan)
    a.save('step-%s%d'%('wood' if wood else 'stone',i+1),(-10.6 if wood else -8.1)+u(-.6,.6),
           .176 if wood else .217,'wood' if wood else 'lane')


def door():
    a = Effect(3.03)
    a.put(.008,metal(391,.074),.67,-.16)
    a.put(.133,metal(279,.092),.52,-.19)
    t = clock(1.82)
    # Spring under imposed hinge motion. Stick to the pivot up to a variable
    # static friction threshold, then unload to a lower sliding friction.
    speed = curve(t,0,0,.12,.18,.41,1,.55,.53,.76,.28,.92,.025,
                  1.06,.18,1.34,.86,1.52,.94,1.79,.04,1.82,0)
    speed *= 1+.13*np.sin(21*t)+.036*np.sin(61*t)
    travel = np.cumsum(speed*163/SR)
    force = np.zeros_like(t)
    last = 0
    while last<len(t)-1:
        limit = u(.93,1.065)
        j = np.searchsorted(travel,travel[last]+limit)
        if j==len(t):
            break
        force[j] = limit*u(.8,1.2)
        last = j
    # Every slip excites hinge and panel resonances, including the stuttering stops.
    hinge = modes(clock(.095),[274,421,763,1173,1681,2423],
                  [.014,.009,.019,.024,.016,.009],[.27,.32,.52,.54,.31,.14],.00012)
    size = fftsize(len(force)+len(hinge))
    creak = np.fft.irfft(np.fft.rfft(force,size)*np.fft.rfft(hinge,size),size)[:len(t)]
    creak += noise(t,230,2320)*.139*speed
    creak *= ramp(t/.04)*ramp((t[-1]-t)/.06)
    a.put(.156,creak,.49,.21)
    t = clock(.74)
    a.put(1.971,modes(t,[77,127,189,262,393],[.142,.098,.082,.051,.049],
                       [1,.85,.61,.57,.39],.003),1.08)
    a.put(1.967,noise(t,92,1870)*env(t,.002,.061),.71)
    a.put(2.021,metal(452,.045),.54,.19)
    a.put(2.099,metal(300,.038),.28,.19)
    a.save('door',-3,.32,'wood')


def steam():
    a = Effect(3.59)
    t = clock(3.05)
    a.put(.018,metal(625,.067),.56,-.12)
    for p in (-.22,.22):
        hiss = noise(t,1150,6380,[(2310,422,1.2),(4020,640,.51)])
        y = hiss*(.75+.17*noise(t,3,19)) + .43*noise(t,290,1340)
        y += noise(t,105,546)*(.74*np.exp(-t/.16)+.14)
        y *= curve(t,0,0,.034,1,.28,.65,.64,.75,1.37,.48,1.56,.61,2.3,.23,3,0)
        a.put(.114,y,.34,p)
    a.put(.103,noise(t,230,1530)*env(t,.006,.107),.47)
    # Keep a coherent core in the hiss when downmixed to a single speaker.
    a.x[:] = .67*a.x + .33*a.x.mean(0)
    a.save('steam',-8,.2)


def explosion():
    a = Effect(4.49)
    t = clock(3.32)
    a.put(.001,noise(t,340,4680)*env(t,.0007,.038),1.56)
    a.put(.003,modes(t,[43,66,93,162,246],[.31,.27,.15,.104,.087],
                     [1,.76,.62,.38,.26],.004,1.28,.034),1.57)
    for p in (-.51,.51):
        for i,(lo,hi,d) in enumerate([(178,1453,.146),(73,478,.248),(36,124,.51)]):
            a.put(.005+i*.014,noise(t,lo,hi)*env(t,.006+i*.022,d),.84,p)
    for i in range(42):
        pos = u()
        a.put(.21+pos**2*1.98,splinter(u(.46,1.25)),.24*(1-pos*.72),u(-.87,.87))
    t = clock(4.49)
    a.x[:] = 2.9*np.tanh(a.x/2.9)*(.61+.98*np.exp(-t/.047))
    a.save('explosion',-1.6,.38,'hills',.73)


def pickup():
    a = Effect(1.65)
    a.put(.006,metal(860,.032),.22)
    for at,n,v,p in [(.013,69,.74,-.19),(.1,74,.59,.18),(.219,77,.48,.27)]:
        t = clock(1.32)
        a.put(at,modes(t,hz(n)*np.array([1,2.007,2.83,4.17,5.44]),
                       [.276,.183,.097,.08,.044],[1,.56,.28,.21,.12],.003),v,p)
        a.put(at,noise(t,730,3800)*env(t,.001,.021),.094,p)
    a.save('pickup',-6,.31)


def effects():
    global rooms
    rooms = dict(lane=Room(1.48,1.13),wood=Room(.85,.57),hills=Room(2.97,1.54))
    blast()
    blast(True)
    reload_gun()
    wax()
    voice(False)
    voice(True)
    for wood in (True,False):
        for i in range(4):
            foot(wood,i)
    door()
    steam()
    explosion()
    pickup()
    a = Effect(10.8)
    a.put(.018,bronze(50,10.42),1.,-.16)
    a.put(.014,metal(279,.073),.38,-.11)
    a.save('bell',-3,.52,'hills',.61)


if __name__ == '__main__':
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    for i,render in enumerate((walk,fight,effects)):
        rng = np.random.default_rng(SEED+i)
        render()
