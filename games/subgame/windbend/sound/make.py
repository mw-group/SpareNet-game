"""Windbend / original score and Foley. Run with Python 3 and NumPy."""
import json, sys, wave, time
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = np.pi * 2
rng = np.random.default_rng(873421)
U = lambda lo, hi: rng.uniform(lo, hi)
def nframes(sec):
    return round(sec * SR)

def clock(sec):
    return np.arange(nframes(sec)) / SR

def hz(m):
    return 440 * 2 ** ((m-69)/12)

def osc(f, t, p=0):
    return np.sin(TAU*f*t+p)

def phase(f):
    return np.cumsum(f)*(TAU/SR)

def rms(x):
    return np.sqrt(np.mean(x*x)+1e-24)

def unit(x):
    return x/rms(x)

def curve(t, *points):
    return np.interp(t, points[::2], points[1::2])

def ramp(x):
    return np.sin(1.57079633*np.clip(x,0,1))**2

def env(t, attack=.003, decay=.12, end=.025):
    return ramp((t+.00001)/attack)*np.exp(-t/decay)*ramp((t[-1]-t)/end)

def random_path(t, rate, periodic=False):
    k = max(3,round(len(t)*rate/SR))
    a = rng.standard_normal(k+1)
    if periodic: a[-1]=a[0]
    return np.interp(t, np.linspace(0,len(t)/SR,k+1),a)

# Spectral slopes and resonant sound boxes. The entire noise record is periodic.
def band(f, lo, hi):
    return (1+(lo/(f+.01))**4)**(-.5)*(1+(f/hi)**6)**(-.5)

def bump(f, mid, width):
    return 1/(1+((f-mid)/width)**2)

def noise(t, lo, hi, *res):
    f=np.fft.rfftfreq(len(t),1/SR)
    g=band(f,lo,hi)
    if res:
        g*=sum(a*bump(f,c,w) for c,w,a in res)
    return unit(np.fft.irfft(np.fft.rfft(rng.standard_normal(len(t)))*g,len(t)))

def field(t,lo,hi,width=.45,*res):
    mid=noise(t,lo,hi,*res)
    side=noise(t,lo,hi,*res)*width
    return np.array([mid-side,mid+side]).T

def place(x, pan):
    return x[:,None]*np.stack([np.sqrt(1-pan),np.sqrt(1+pan)],axis=-1)

def add(out, when, x, amp=1, pan=0, wrap=False):
    i=nframes(when)
    if x.ndim==1: x=place(x,pan)
    if wrap:
        i%=len(out)
        if i+len(x)>len(out):
            k=len(out)-i
            out[:len(x)-k]+=x[k:]*amp
            x=x[:k]
    k=min(len(out)-i,len(x))
    if k>0: out[i:i+k]+=x[:k]*amp

def blank(sec):
    return np.zeros((nframes(sec),2))

def room(x, length=.76, size=1, loop=False):
    # Independent velvet tails and mirrored early reflections with crossfeed.
    t=clock(length)
    n=len(x) if loop else 1<<((len(x)+len(t)-1).bit_length())
    out=np.empty_like(x)
    for c in range(2):
        h=noise(t,240,5400)*np.exp(-7*t/length)*ramp((t-.019*size)/.032)
        h*=.73/np.linalg.norm(h)
        for i,a in enumerate([.48,-.35,.29,.24,-.19]):
            h[nframes(size*(.009+i*.006+U(0,.005)))]+=a
        sig=.74*x[:,c]+.26*x[:,1-c]
        out[:,c]=np.fft.irfft(np.fft.rfft(sig,n)*np.fft.rfft(h,n),n)[:len(x)]
    return out

# BS.1770 K weighting at 44100 Hz, applied as a magnitude response.
@lru_cache(4)
def kcurve(n):
    z=np.exp(-1j*TAU*np.arange(n//2+1)/n)
    a=(1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    b=(1-2*z+z*z)/(1-1.98916967363*z+.98919903579*z*z)
    return abs(a*b)

def level(x, music):
    n=len(x)
    p=np.zeros(n)
    for ch in x.T:
        k=np.fft.irfft(np.fft.rfft(ch)*kcurve(n),n)
        p+=k*k
    if music:
        power=p.mean()
    else:
        w=nframes(.32)
        s=np.cumsum(np.pad(p,(1,max(0,w-n))))
        power=np.max(s[w:]-s[:-w])/w
    return 10*np.log10(power+1e-20)-.691

def write(name, x, target, music=False, loop=False):
    if not (loop or music):
        x*=ramp((len(x)-1-np.arange(len(x)))/nframes(.018))[:,None]
        x[:20]*=ramp(np.arange(20)/20)[:,None]
    if not music:
        # Remove net displacement without introducing an edge at either end.
        w=1 if loop else ramp(clock(len(x)/SR)/.013)*ramp(clock(len(x)/SR)[::-1]/.025)
        x-=np.asarray(w).reshape(-1,1)*x.mean(axis=0)/np.mean(w)
    gain=10**((target-level(x,music))/20)
    x*=gain
    # Gentle, linked soft knee. Leave headroom for intersample peaks.
    if np.max(abs(x))>.52:
        for _ in range(2):
            m=np.maximum(np.max(abs(x),axis=1),.52)
            y=x*((.52+.246*np.tanh((m-.52)/.246))/m)[:,None]
            x*=10**((target-level(y,music))/20)
        x=y
    d=rng.random(x.shape)-rng.random(x.shape)
    x=np.rint(32767*x+d).astype('<i2')
    with wave.open(str(dest/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE',''))
        w.writeframes(x.tobytes())

# The crank completes two revolutions per cycle. Each cylinder excites a
# different pipe. All timing and pressure errors repeat only at the buffer wrap.
def motor():
    t=clock(2)
    n=len(t)
    f=np.fft.rfftfreq(n,1/SR)
    cycle=40
    body=np.zeros(n)
    crank=cycle*t+.009*random_path(t,14,True)
    for cylinder,offset in enumerate([0,.375]):
        a=np.arange(cycle*2)
        u=(a+offset)*SR/cycle
        u+=rng.normal(0,3,len(u))-np.interp(u,np.arange(n),crank-cycle*t)*SR/cycle
        j=np.floor(u).astype(int)
        pulse=np.zeros(n)
        force=rng.normal([1,.87][cylinder],.065,len(u))
        for i in range(2):
            pulse[(j+i)%n]=force*(1-abs(u-j-i))
        # Comb reflections, combustion pressure rise, and exhaust radiation.
        fc=1-.055*cylinder
        pipe=band(f,58,1300)*(.22+1.65*bump(f,108*fc,70)+
              1.06*bump(f,251*fc,85)+.58*bump(f,486*fc,105)+.25*bump(f,865,180))
        pipe=pipe*(1-.46*np.exp(-1j*TAU*f*.0028/fc))/(1+1j*f/540)
        body+=np.fft.irfft(np.fft.rfft(pulse)*pipe)
    gas=(.7+.34*np.cos(TAU*crank*2)+.17*np.sin(TAU*crank*5))
    body=unit(np.tanh(.61*unit(body)))
    air=gas*noise(t,100,1400,(253,145,1),(680,230,.65),(1160,340,.24))
    valves=(.6+.4*np.sin(TAU*crank*2))*noise(t,700,3200)
    drive=np.sin(TAU*(crank*13+.036*random_path(t,21,True)))
    x=body+.31*air+.071*valves+.076*drive+.088*noise(t,75,340)
    # Intake at the airbox remains audible when transposed down on a phone.
    x+=.34*gas*noise(t,535,1500,(765,198,1),(1040,185,.52))
    # Light cam rattle at each intake stroke, with independent valve jitter.
    tick=(.5+.5*np.cos(TAU*(crank*2+.024*random_path(t,140,True))))**5
    x+=.24*tick*noise(t,648,2010)
    x+=.126*np.sin(TAU*crank*16+.83*np.sin(TAU*crank*3))
    return place(x,0)+field(t,210,1800,.84)*.048

def grains(t,density,mode):
    # Tiny independent stone impacts, water ticks or aggregate slipping.
    n=len(t)
    y=np.zeros((n,2))
    for _ in range(round(density*n/SR)):
        dur=U(.004,.023)
        q=clock(dur)
        freq=U(500,3100)
        if mode=='rain':
            freq=U(700,4600)
            a=np.sin(TAU*freq*(q+q*q*17))*env(q,.00013,dur*.18,.002)
        else:
            a=(osc(freq,q)+.57*osc(freq*1.64,q)+.37*rng.standard_normal(len(q)))
            a*=env(q,.0002,dur*.21,.002)
        add(y,U(0,n/SR),a,U(.12,1)**2,U(-.9,.9),True)
    return unit(y)

def surfaces():
    write('engine',motor(),-25.5,loop=True)
    t=clock(4)
    wind=field(t,69,430,.35)*(.94+.089*random_path(t,7,True))[:,None]
    wind+=field(t,290,2350,.61)*(.49+.046*random_path(t,11,True))[:,None]
    wind+=field(t,1200,7100,.71)*.149
    write('wind',wind,-28,loop=True)
    t=clock(2)
    rub=field(t,180,2600,.32,(438,179,.76),(902,246,1),(1810,330,.38))
    for f in [615,934,1220]:
        # Flexing tread excites several drifting, noisy modes.
        freq=f*(1+.06*random_path(t,23,True)+.14*random_path(t,470,True))
        p=phase(freq)
        p-=(p[-1]-TAU*round(p[-1]/TAU))*t/2
        rub+=place(np.sin(p)*(.4+.19*random_path(t,34,True)),U(-.25,.25))
    rub*= (1+.133*random_path(t,61,True))[:,None]
    rub+=field(t,1550,5300,.52)*.24
    write('tyre',rub,-26.5,loop=True)
    t=clock(2.5)
    gravel=field(t,93,640,.32)*(.9+.2*random_path(t,42,True))[:,None]
    gravel+=grains(t,1020,'stones')*.54+field(t,520,3800,.54)*.49
    write('gravel',gravel,-26,loop=True)
    t=clock(4)
    rain=field(t,360,8500,.75)*.53+field(t,140,1550,.58)*.56
    rain+=grains(t,445,'rain')*.46+grains(t,2400,'rain')*.24
    write('rain',rain,-29,loop=True)

# Small resonant objects. Relative modal frequencies need not be harmonic.
def knock(sec,f,material):
    t=clock(sec)
    ratios,decay,cut={
        'alloy':([1,1.48,2.91,4.15,5.41],.041,7100),
        'wood':([1,1.58,2.16,3.93,4.36],.058,3100),
        'spring':([1,1.19,2.47,3.77,6.18],.074,2800),
        'case':([1,1.87,3.18,4.67,7.1],.025,4100)
    }[material]
    x=0
    for i,r in enumerate(ratios):
        x+=osc(f*r,t,U(-.7,.7))*env(t,.00043,decay*U(.77,1.22)/(1+.26*i),.009)/(1+i*.45)
    x+=noise(t,300,cut)*env(t,.00023,decay*.28,.008)*.74
    return x

def thump(sec,base,decay):
    t=clock(sec)
    return np.sin(TAU*base*(t+.021*(1-np.exp(-t/.012))))*env(t,.001,decay)

def sweep(sec, start, end, peak, width=.38):
    # A travelling resonance through three air bands.
    t=clock(sec)
    a=t/sec
    x=blank(sec)
    for j in range(4):
        r=j/3
        f=start*(end/start)**r
        v=np.exp(-((a-r)/width)**2)*ramp(a/peak)*ramp((1-a)/(1-peak))
        x+=field(t,f*.32,min(f*2.7,12500),.51,(f,.42*f,1))*v[:,None]
    return x

def chime(sec,m,kind=0):
    t=clock(sec)
    f=hz(m)
    d=[.145,.31,.56][kind]
    p=TAU*f*(t-.00013*(1-np.exp(-t/.004)))
    x=np.sin(p+.62*np.exp(-t/.05)*np.sin(p*2.003))+.23*np.sin(2*p+.2)
    x+=.29*np.sin(3.011*p)*np.exp(-t/.079)+.16*np.sin(4.19*p)*np.exp(-t/.031)
    x+=.18*np.sin(p*.501)
    return x*env(t,.002,d,min(sec*.3,.15))

def cheer(sec):
    # Formant-filtered group vowels, individual rising calls and applause.
    t=clock(sec)
    x=field(t,320,3700,.75,(610,240,1),(1320,360,.8),(2480,420,.36))*.25
    for i in range(29):
        f0=U(180,405)
        a=U(0,.39)
        b=U(.84,sec)
        f=f0*(1+.41*ramp((t-a)/.46)-.21*ramp((t-a-.5)/.72)+.028*random_path(t,16))
        p=phase(f)
        v=0
        for h in range(1,10):
            v+=np.sin(p*h)*(.08+bump(f*h,640,135)+.71*bump(f*h,1140,180))/np.sqrt(h)
        add(x,0,v*ramp((t-a)/.27)*ramp((b-t)/.44),.24,U(-.93,.93))
    for i in range(107):
        q=clock(.083)
        add(x,U(.21,sec),noise(q,710,5300)*env(q,.0008,.014),U(.12,.4),U(-.9,.9))
    return x*(ramp(t/.18)*ramp((sec-t)/.84))[:,None]

def events():
    def finish(name,x,db=-25,send=.12):
        if send: x+=send*room(x,.43,.64)
        write(name,x,db)
    x=blank(.12)
    add(x,0,knock(.106,585,'wood'))
    add(x,.009,chime(.108,83),.52)
    finish('tap',x,-29,.04)
    x=blank(.18)
    add(x,0,knock(.1,491,'alloy'),.63,-.12)
    add(x,.034,knock(.14,191,'case'),1.24,.09)
    add(x,.038,thump(.14,113,.032))
    add(x,.065,knock(.094,850,'alloy'),.25)
    finish('gear',x,-27,.04)

    # Intake, release, and a thin pitched edge on the boost.
    t=clock(.8)
    x=sweep(.8,218,2420,.19)
    # Two quick edges of rushing fabric lead into a broader trail.
    add(x,.012,sweep(.174,780,3900,.19),.36)
    add(x,.092,sweep(.49,1100,4600,.3),.26)
    x+=sweep(.8,1340,180,.27)*.49
    # A bright intake chirp locks to the top of the chord, then dissolves.
    flare=phase(890+587*ramp(t/.081)+3*osc(9,t))
    add(x,0,(np.sin(flare)+.22*np.sin(2*flare))*env(t,.033,.072,.08),2.04)
    add(x,.078,chime(.38,90),.96,.22)
    add(x,0,knock(.16,221,'spring'),.5)
    add(x,.042,thump(.45,78,.143),1.31)
    p=phase(156+234*ramp(t/.32)+80*ramp(t/.76))
    add(x,0,(np.sin(p)+.52*np.sin(2*p)+.24*np.sin(p*4))*env(t,.052,.25,.32),1.31)
    for i,m in enumerate([69,76,81]):
        add(x,.056+i*.042,chime(.54,m,1),.53,(i-1)*.4)
    finish('burst',x,-22.5,.15)

    t=clock(.6)
    x=sweep(.6,3100,118,.18)*.71
    add(x,0,noise(t,1700,6200)*env(t,.001,.042),.36)
    # A hollow, stationary fifth remains as the buffeting dies away.
    add(x,.062,chime(.53,62,1),.42)
    add(x,.094,chime(.49,69,1),.31)
    add(x,0,noise(t,250,1640)*env(t,.006,.085),.47)
    p=phase(412-240*ramp(t/.38))
    add(x,0,(np.sin(p)+.31*np.sin(p*3))*env(t,.065,.31,.18),.93)
    finish('draft',x,-26.5)
    t=clock(.5)
    x=sweep(.5,410,3400,.38)
    add(x,0,knock(.17,144,'spring'),.94)
    add(x,.012,knock(.115,656,'case'),.81)
    p=phase(315+346*ramp(t/.34))
    add(x,0,(np.sin(p)+.25*np.sin(p*2))*env(t,.023,.16,.13),.74)
    finish('jump',x,-25,.19)
    x=sweep(.6,1480,240,.27)
    add(x,0,knock(.16,395,'spring'),.28)
    add(x,.19,sweep(.41,354,2600,.39),.96)
    t=clock(.6)
    x*=np.stack([1+.52*osc(1.66,t),1-.52*osc(1.66,t)],axis=1)
    for i,m in enumerate([81,76,78,85]):
        add(x,.023+i*.099,chime(.27,m),.51,.49*np.cos(i))
    add(x,.226,chime(.24,90),.93,-.17)
    finish('stunt',x,-23.6)

    for i in (1,2):
        x=blank(.45)
        for a,v in [(0,1),(.058+.019*i,.81),(.193,.19)]:
            add(x,a,thump(.24,71+U(0,16),.064),1.8*v)
            add(x,a,knock(.24,U(168,221),'spring'),1.23*v,U(-.18,.18))
            t=clock(.22)
            add(x,a,noise(t,160,1360)*env(t,.0014,.056),.6*v)
        # Stop on the damper, followed by a much quieter top-out on rebound.
        q=clock(.123)
        chatter=noise(q,610,3500,(1320+i*115,248,1))
        add(x,.003,chatter*env(q,.001,.016),1.64)
        add(x,.104,knock(.17,522+i*38,'case'),.68)
        add(x,.115,sweep(.32,1080,238,.29),.33)
        finish('land'+str(i),x,-23.4,.08)
        x=blank(.3)
        add(x,0,knock(.23,326+36*i,'case'),1.12)
        add(x,.021*i,knock(.21,674-62*i,'alloy'),.56,-.23)
        add(x,.008,sweep(.26,1620,517,.24),.47)
        finish('touch'+str(i),x,-24.5)
        x=blank(.5)
        add(x,0,sweep(.47,1190,377,.16),.73)
        for j in range(7):
            a=j*(.05+.007*i)+U(0,.018) if j else 0
            add(x,a,knock(.15,U(180,303),'wood'),1.55*(1-a*1.7),U(-.26,.26))
        finish('wall'+str(i),x,-21.4)
        t=clock(.5)
        x=sweep(.5,846,156,.36)
        add(x,0,chime(.18,69),.31)
        p=phase((469+38*i)*(1-.46*ramp((t-.065)/.24)))
        add(x,0,(np.sin(p)+.23*np.sin(p*2))*env(t,.024,.18,.12),.47)
        for j,m in enumerate(([76,81],[74,78])[i-1]):
            add(x,.046+.09*j,chime(.32,m),.62)
            if j==1:
                q=clock(.17)
                # A short upper partial keeps the pass distinct in mono.
                add(x,.134,osc(hz(m+12),q)*env(q,.005,.054),1.19)
        travel=np.sqrt(np.stack((.38+2.48*t,1.62-2.48*t),axis=1))
        x*=travel if i==1 else travel[:,::-1]
        finish('pass'+str(i),x,-25.2)

    x=blank(1.2)
    add(x,0,knock(.3,156,'alloy'),1.6)
    add(x,0,thump(.34,72,.105),2.1)
    add(x,.026,sweep(1.05,2940,192,.12),.88)
    for j,a in enumerate([.083,.214,.307,.529,.686,.785,.86]):
        add(x,a,knock(.23,U(192,523),'alloy' if j%2 else 'case'),1.41-.15*j,U(-.6,.6))
    t=clock(.87)
    p=phase(580*np.exp(-2.02*t)*(1+.072*osc(8,t)))
    add(x,.04,(np.sin(p)+.36*np.sin(2*p))*env(t,.023,.39,.21),.96)
    finish('crash',x,-18.8,.21)
    x=blank(.7)
    add(x,0,knock(.22,197,'spring'))
    add(x,.02,sweep(.51,151,971,.47),.37)
    for j,m in enumerate([62,66,69,74]):
        add(x,j*.074,chime(.47,m,1),.8,(j-1.5)*.13)
    finish('up',x,-22.3,.19)

    # The start lights share an A. Destination signals quote the score.
    for name,sec,db,notes in [
        ('count',.5,-21.6,[(0,69),(.003,76)]),
        ('go',1.2,-18.9,[(0,81),(0,74),(.082,78),(.164,81),(.165,86)]),
        ('join',.6,-23.6,[(0,66),(.119,71),(.174,76)]),
        ('lap',.9,-21.9,[(0,81),(.117,78),(.232,74),(.24,69)]),
        ('last',1.8,-19.7,[(0,69),(.161,69),(.32,76),(.47,78),(.78,81),(.78,74),(.79,86)]),
        ('done',2,-20.6,[(0,69),(.21,74),(.34,76),(.56,71),(.81,66),(.82,69),(.83,74)]),
        ('win',3,-17.9,[(0,69),(.18,74),(.31,76),(.46,78),(.74,76),(.91,71),
                         (1.12,74),(1.3,78),(1.49,81),(1.5,74),(1.51,86)])]:
        x=blank(sec)
        long=sec>1.4
        for j,(a,m) in enumerate(notes):
            length=min(sec-a,1.4 if long else .76)
            add(x,a,chime(length,m,2 if long else int(name!='count')),1,U(-.24,.24))
            if long or name=='go':
                add(x,a,chime(length,m-12,1),.64,-.18)
        add(x,0,knock(.14,410 if name=='count' else 287,'wood'),.48)
        if name=='done':
            for j,m in enumerate([50,57,59,66]):
                add(x,.79+j*.023,voice('nylon',m,.77,.74),.59,.29-.14*j)
        if name in ('win','go','last'):
            add(x,0,thump(.36,88,.094),1.37)
            add(x,0,sweep(.75,2800,510,.092),.41)
        if name=='last':
            for a in [.155,.31,.76]: add(x,a,knock(.23,230,'alloy'),.67)
        if name=='win':
            x+=cheer(3)*1.07
            # A broader, sustained response under the crowd's last chord.
            for j,m in enumerate([50,57,66,69]):
                add(x,1.48+.017*j,voice('reed',m,.78,.6),.52,-.54+j*.36)
            add(x,1.47,thump(.42,85,.17),1.31)
        finish(name,x,db,.27 if long else .131)

# Score ---------------------------------------------------------------------
# All voices are made here, including the drum shells, skin, wire and cymbals.
def voice(kind,m,hold,vel):
    release={'pad':.65,'flute':.18,'steel':.32,'reed':.22,'ep':.35,
             'glass':.74,'nylon':.22,'palm':.084,'bass':.052,'pulse':.12}[kind]
    t=clock(hold+release)
    f=hz(m)*2**(U(-3,3)/1200)
    tail=ramp((hold+release-t)/release)*np.exp(-np.maximum(t-hold,0)*2/release)
    p=TAU*f*t
    if kind=='pad':
        slow=osc(U(.18,.49),t,U(0,6))
        x=np.zeros_like(t)
        for i in [-1,1]:
            q=p*(1+i*.0038)+.42*slow+i*.29*osc(U(.3,.84),t)+U(0,6)
            x+=np.sin(q+.29*np.sin(q*2))+.27*np.sin(2*q)+.109*np.sin(4*q)
        x*=ramp(t/.22)*(.83+.15*slow)
    elif kind=='bass':
        q=p+.31*(1-np.exp(-t/.012))
        a=np.exp(-t/.126)
        x=np.sin(q+.31*a*np.sin(2*q))+.46*np.sin(2*q+.08)+(.21+.22*a)*np.sin(3*q)
        x+=a*vel*(.16*np.sin(5*q)+.12*np.sin(7*q)+.072*np.sin(9*q))
        x=np.tanh(1.24*x)*np.exp(-t/1.16)*ramp(t/.0035)
    elif kind in ('nylon','palm','steel'):
        solo=kind=='steel'
        d={'nylon':.51,'palm':.129,'steel':1.45}[kind]
        pick=U(.14,.26)
        q=p-TAU*f*(.00049 if solo else -.000087)*(1-np.exp(-t/.024))
        q+=.39*ramp(t/.22)*osc(U(4.7,5.4),t)
        x=0
        for k in range(1,min(14,1+int(10200/f))):
            a=np.sin(np.pi*k*pick)/k**(1.31-.24*vel)
            a*=1+.36*bump(k*f,725,203)+.21*bump(k*f,2150,315)
            x+=a*np.sin(k*q*np.sqrt(1+.000041*k*k))*np.exp(-t*(1+.63*(k-1))/d)
        if solo:
            x=np.tanh(x*1.73)+.17*np.sin(q*1.005+.43)*np.exp(-t/1.1)
        x=x*ramp(t/(.005 if solo else .0016))+.113*noise(t,520,4100)*env(t,.001,.009)
    elif kind in ('ep','glass','pulse'):
        d={'ep':1.18,'glass':.65,'pulse':.274}[kind]
        ratio={'ep':1.001,'glass':3.005,'pulse':2}[kind]
        mod=vel*(.15+1.53*np.exp(-t/(d*.25)))
        x=np.sin(p+mod*np.sin(ratio*p))+.19*np.sin(2.002*p)
        if kind=='glass':
            x+=.32*np.sin(p*4.028)*np.exp(-t/.094)+.22*np.sin(1.006*p)
        if kind=='ep':
            x+=.155*np.sin(p*6.93)*np.exp(-t/.063)
        if kind=='pulse':
            x+=.31*np.sin(p*1.007+.18)+.29*np.sin(p*2.003)
        x*=np.exp(-t/d)*ramp(t/.0032)
    else:
        flute=kind=='flute'
        q=p-TAU*f*.00042*(1-np.exp(-t/.022))
        q+=.43*ramp(t/.18)*osc(U(4.5,5.25),t)+.045*random_path(t,32)
        x=np.sin(q+(.12 if flute else .38)*np.sin(2*q))
        x+=(.205 if flute else .4)*np.sin(2*q)+.13*np.sin(3*q)
        x+=.18*np.sin(q*1.004+.34)+.104*np.sin(q*.5)
        x*=ramp(t/(.029 if flute else .012))*(.79+.21*np.exp(-t/.22))
        x+=noise(t,840,5650)*ramp(t/.008)*(.031+.17*np.exp(-t/.039))*(1 if flute else .35)
    return x*tail*vel

@lru_cache(None)
def drum(name,variant):
    if name=='kick':
        t=clock(.46)
        x=thump(.46,53+variant*.48,.109)+.34*thump(.46,107,.046)
        x=np.tanh(1.38*x)+.23*noise(t,350,3500)*env(t,.00032,.007)
    elif name=='brush':
        t=clock(.29)
        x=noise(t,820,5900)*env(t,.007,.072)
        x+=.39*knock(.29,258,'wood')
    elif name=='snap':
        t=clock(.27)
        x=noise(t,830,4400)*env(t,.0006,.049)
        for delay in [.008,.013,.024]:
            x+=noise(t,720,3700)*env(np.maximum(0,t-delay),.0007,.014)
        x+=.54*knock(.27,325,'case')
    elif name in ('snare','rim'):
        t=clock(.36)
        x=knock(.36,198+variant*4,'wood')*.73
        if name=='rim':
            x+=knock(.36,473,'case')*.6
        else:
            x+=thump(.36,183,.047)*.61
            x+=noise(t,510,7600,(1100,430,.66),(3500,1620,1))*env(t,.0006,.065)*.84
            for a in [.011,.019,.032]:
                x+=noise(t,640,4400)*env(np.maximum(t-a,0),.00063,.023)*.36
    elif name=='tom':
        x=thump(.38,112+variant*29,.094)+.27*knock(.38,318,'spring')
    else:
        d={'hat':.026,'open':.117,'wash':.51,'sand':.048,'bell':.078}[name]
        t=clock(d*6)
        if name=='sand':
            x=noise(t,2900,10900)*env(t,.021,d)*(1+.25*random_path(t,120))
        else:
            x=noise(t,5260,12500)
            for k in range(7):
                x+=.21*osc(U(3820,10810),t,U(0,6))
            if name=='bell': x+=.65*osc(1834,t)+.42*osc(2974,t)
            x*=env(t,.0015,d)
    return x/np.sqrt(np.sum(x*x)/4410)

# Voicings are written from the third/fifth up with an independent bass.
# The open ninth and sixth are common tones between the four locations.
chords={
 'G':(43,50, [59,62,66,69]), 'D':(38,45,[57,62,64,66]),
 'F':(42,45,[57,62,66,71]), 'B':(35,42,[54,57,62,66]),
 'A':(45,52,[59,62,64,69]), 'V':(45,52,[55,59,61,64]),
 'E':(40,47,[55,59,62,66]), 'C':(37,45,[57,61,64,71]),
 'S':(42,49,[57,61,64,68]), 'L':(38,45,[57,61,64,66]),
 'M':(37,44,[56,59,64,68]), 'N':(37,45,[57,61,64,69]), 'T':(35,42,[54,57,61,66]),
 'Y':(40,47,[56,59,62,66]), 'H':(45,52,[56,61,64,71]),
 'P':(43,50,[57,62,67,71]), 'R':(40,47,[57,59,62,66])
}

# Each melodic cell takes two measures. Start, MIDI pitch, length in beats.
# The recurring gesture is a fourth, two steps up, and a fall through the sixth.
tunes={
'a':[(0,69,.64),(.75,74,.85),(1.75,76,.38),(2.25,78,1.36),(3.75,76,.57),
     (4.5,71,.83),(5.5,69,1.58),(7.5,66,.37)],
'b':[(0,69,.44),(.75,71,1.3),(2.25,74,.57),(3,73,.55),(3.75,69,1.15),(5.25,64,1.57)],
'c':[(0,69,.66),(.75,74,.84),(1.75,76,.32),(2.25,78,1.25),(3.75,81,.85),
     (4.75,78,.58),(5.5,76,.81),(6.5,74,1.29)],
'd':[(.25,71,.85),(1.25,69,.55),(2,66,1.49),(3.75,64,.93),(5,62,1.91)],
'e':[(.5,71,.43),(1,74,.69),(1.75,78,1.33),(3.5,76,.41),(4,73,1.49),(5.75,69,1.68)],
'f':[(0,66,1.24),(1.5,69,.74),(2.5,71,.42),(3,74,1.49),(4.75,71,.58),(5.5,69,1.15)],
'g':[(.75,76,.42),(1.25,78,.41),(1.75,81,1.74),(3.75,78,.52),(4.5,76,1.61),(6.5,73,.95)],
'h':[(0,74,1.36),(1.75,71,.61),(2.5,69,1.37),(4,66,.94),(5.25,64,.71),(6,69,1.69)],
'i':[(0,78,1.2),(1.5,76,.56),(2.25,74,1.4),(4,69,.45),(4.75,71,.48),(5.5,74,1.02),(6.75,76,.69)],
'j':[(0,71,1.55),(2,66,.87),(3,69,.45),(3.75,71,1.17),(5,73,.68),(5.75,76,1.76)],
'k':[(.5,69,1.19),(2.25,66,.67),(3,64,.36),(3.5,62,1.94)],
'l':[(0,78,.38),(.5,81,.4),(1.25,83,1.34),(3,81,.64),(4,78,.47),(4.75,76,.57),(5.5,74,1.71)],
'm':[(0,69,.61),(.75,73,.8),(1.75,76,.34),(2.25,78,1.27),(3.75,76,.54),(4.5,71,.81),(5.5,69,1.4)],
'n':[(.5,68,.42),(1,69,.6),(2,73,.95),(3.25,71,.39),(4,68,1.01),(5.5,64,1.31)],
'o':[(0,76,.63),(1,73,.33),(1.5,71,1.35),(3,68,.68),(4,69,1.98),(6.25,66,.94)],
'p':[(.75,73,.71),(1.75,76,.48),(2.5,78,.87),(3.75,80,.47),(4.5,76,1.6),(6.5,71,.73)],
'q':[(0,81,1.38),(1.75,80,.5),(2.5,76,1.17),(4,73,1.27),(5.5,71,.42),(6,69,1.5)],
'r':[(.5,66,.44),(1.25,69,.57),(2,73,1.65),(4.25,71,.48),(5,68,.53),(5.75,66,1.53)],
'-':[]
}
# Harmony, two-bar phrases, energy (0 to 3), solo instrument.
scores={
'garage':(96,[
 ('GDBA','ab',1,'nylon'),('GEFA','ch',2,'nylon'),
 ('BEGC','fk',1,'ep'),('GEAA','jh',2,'reed'),
 ('GDBA','ac',2,'nylon'),('EGDA','dk',1,'nylon')]),
'sun':(128,[
 ('GDBA','ab',2,'steel'),('GFEA','ch',3,'steel'),
 ('BGDA','ij',2,'reed'),('BGEC','fg',3,'reed'),
 ('GDBA','ac',3,'steel'),('GFEA','ih',3,'steel'),
 ('BEGC','-k',0,'nylon'),('BEPA','fj',1,'reed'),
 ('GDBA','ab',3,'steel'),('GFEA','cl',3,'steel'),
 ('BGDV','ig',3,'reed'),('EGDA','dh',2,'steel')]),
'mist':(144,[
 ('BE','-',0,'flute'),('BGEA','ij',2,'flute'),('BGEA','fh',2,'glass'),
 ('GBDA','ab',3,'flute'),('GFEA','ch',3,'flute'),
 ('EBGP','-k',1,'glass'),('EBFA','fj',2,'glass'),
 ('BGEV','ie',3,'flute'),('BGEA','fh',3,'reed'),
 ('EGBA','jl',2,'flute'),('GBDA','ab',3,'flute'),
 ('GFEA','ci',3,'flute'),('BGDV','fg',3,'glass'),('EBGA','dk',1,'flute')]),
'night':(140,[
 ('SLMY','r-',1,'pulse'),('SLMY','mn',2,'reed'),('SLTR','po',3,'reed'),
 ('LHSY','qr',2,'pulse'),('LNTY','en',3,'pulse'),
 ('BSLR','-o',1,'ep'),('TSMY','rp',2,'steel'),
 ('SLMY','mn',3,'reed'),('SLTR','pq',3,'reed'),
 ('LHSY','ar',2,'steel'),('LNTY','en',3,'steel'),
 ('SLNR','mq',3,'reed'),('SLTR','ro',1,'pulse')])
}

class Band:
    def __init__(self,title):
        self.name=title
        bpm,self.chart=scores[title]
        bars=sum(len(part[0]) for part in self.chart)
        self.beat=60/bpm
        self.sec=bars*4*60/bpm
        self.info=dict(bpm=bpm,beats_per_bar=4,bars=bars,seconds=self.sec)
        self.kicks=[]
        self.bus={key:blank(self.sec) for key in ['kit','low','pad','chords','lead','reply']}
        self.swing=dict(garage=.051,sun=.012,mist=.018,night=.039)[title]

    def note(self,key,at,kind,m,d,v=1,pan=0):
        t=(at+self.swing*(abs(at%1-.5)<.01))*self.beat+U(-.005,.005)
        x=voice(kind,m,d*self.beat,v*U(.93,1.05))
        add(self.bus[key],t,x,1,pan,True)

    def hit(self,at,kind,v,pan=0,variant=None):
        when=self.beat*(at+self.swing*(abs(at%1-.5)<.01))+U(-.005,.005)
        if kind=='kick':
            when=at*self.beat
            self.kicks.append(when)
        if variant is None: variant=int(rng.integers(4))
        add(self.bus['kit'],when,drum(kind,variant),v*U(.9,1.06),pan,True)

    def rhythm(self,b,i,e,ending,change):
        g,s,m,n=[self.name==k for k in scores]
        if not e:
            if i%2==0: self.hit(b,'kick',.63)
            if ending:
                for j in range(4): self.hit(b+3+.25*j,'rim',.12+.048*j)
            return
        kicks=([0,1.5,2.75] if i%2 else [0,1.75,2.5]) if g else (
              [0,1,2,3] if s else
              ([0,1.75,2.5] if i%2 else [0,2.5,3.75]) if m else
              ([0,.75,2,2.75] if i%2 else [0,1.5,2.25]))
        if e==1: kicks=kicks[::2] if not s else [0,2]
        for j in kicks:
            if ending and change and j>=3: continue
            weight=.82 if g or m else 1
            self.hit(b+j,'kick',weight*(1 if j==0 else (.67 if j%1 else .9)))
        for j in [1,3]:
            head='rim' if e==1 else ('brush' if g else 'snap' if n else 'snare')
            self.hit(b+j+.013,head,.49 if g else .69,.06)
            if g and j==3: self.hit(b+j+.032,'rim',.22,-.38)
            if m and e>1: self.hit(b+j-.044,'brush',.163,-.37)
            if e==3 and (s or n): self.hit(b+j+.029,'rim',.19,-.23)
        if (m or n) and e>1:
            self.hit(b+1.75,'snare',.14,-.15)
            if i%2: self.hit(b+3.5,'rim',.21,.28)
        for j in range(8):
            if ending and change and j>=6: continue
            if j%2==0 and e==1: continue
            op=j%2 and ((s and e>=2) or (j==5 and e==3))
            self.hit(b+j*.5,'sand' if g else 'open' if op else 'hat',
                     (.104 if j%2 else .054)*(.86+e*.063),.31)
            if (m or e==3) and j in (0,3,4,6,7):
                self.hit(b+j*.5+.25,'sand' if s or g else 'hat',.049,-.41)
        if s and e>=2:
            for j in [.24,1.5,2.24,3.5]: self.hit(b+j,'sand',.074,-.4)
        if n and i%2==1: self.hit(b+2.75,'bell',.078,-.42)
        if ending and (change or e==3):
            for j in range(3 if change else 2):
                self.hit(b+3.25+.25*j,'tom' if change else 'rim',.29+.081*j,.31-.25*j,2-j)
        if i==0 and e>=2: self.hit(b,'wash',.32,-.31)

    def backing(self,b,i,e,key,nxt):
        g,s,m,n=[self.name==k for k in scores]
        root,fifth,ch=chords[key]
        to=chords[nxt][0]
        walk=to+(2 if to%12 in (2,4,7,9) else -2)
        if e==0: line=[(0,root,2.84)]
        elif g: line=[(0,root,1.36),(1.75,fifth,.53),(2.5,root+12,.63),(3.5,walk,.36)]
        elif s: line=[(0,root,.82),(1,root,.39),(1.5,root+12,.36),(2,root,.75),
                      (3,fifth,.39),(3.5,walk if i%2 else root+12,.39)]
        elif m: line=[(0,root,1.27),(1.5,root+12,.64),(2.5,root,1.18)]
        else: line=[(0,root,.58),(.75,root,.49),(1.5,root+12,.37),(2.25,root,.61),
                    (3.25,fifth if i%2 else root+12,.41)]
        for a,p,d in line:
            if e==1 and a>2.8: continue
            self.note('low',b+a,'bass',p,d,.99 if a==0 else .8)
        if e!=1 or i%2==0:
            for j,p in enumerate(ch):
                self.note('pad',b-.11,'pad',p,3.79,.79 if e>1 else .94,(-1)**j*.46)
        if g:
            for a,d in [(0,1.31),(1.75,.46),(2.75,.93)] if i%2==0 else [(.5,.78),(2,1.25)]:
                for j,p in enumerate(ch):
                    self.note('chords',b+a+.018*j,'ep',p,d,.83 if a==0 else .68,-.29+.12*j)
        if g and e==2:
            for a in [.75,2.5,3.25]:
                self.note('chords',b+a,'palm',ch[(i+int(2*a))%4],.18,.58,.54)
        if s:
            for idx,a in enumerate([0,.75,1.5,2.5,3,3.5] if e>=2 else [0,1.5,3]):
                down=idx%2==0
                for j,p in enumerate(ch if down else ch[::-1][:3]):
                    self.note('chords',b+a+.016*j,'nylon' if down and e>0 else 'palm',p,
                              .54 if down else .22,.77 if down else .61,-.4 if down else .46)
        if m:
            if e==1 and i%2:
                for j,k in enumerate([0,1,2,3,2,1]):
                    self.note('chords',b+2+j/3,'glass',ch[k]+12,.24,.46,.54-j*.19)
            for j,k in enumerate(([0,1,3,2,1,2,3,2] if i%2==0 else [1,2,3,2,0,1,2,1])):
                if (j==5 or j==1) and e<3: continue
                self.note('chords',b+j*.5,'glass',ch[k],.31,.79 if j%3==0 else .48,.48*(-1)**j)
        if n:
            if e==3:
                for j,k in enumerate([0,1,2,1,3,2]):
                    self.note('chords',b+[.25,.75,1.5,2,2.75,3.5][j],'palm',
                              ch[k]+12,.17,.65,.52*(-1)**j)
            for a in ([.5,1.75,2.5,3.5] if i%2 else [.5,1.25,2.5,3.25]):
                for j,p in enumerate(ch[1:] if a==.5 else ch[:3]):
                    self.note('chords',b+a+.01*j,'pulse',p,.23,.64 if a==.5 else .49,-.33+.23*j)

    def arrange(self):
        b=0
        for block,(keys,phrases,e,solo) in enumerate(self.chart):
            following=self.chart[(block+1)%len(self.chart)]
            change=following[2]!=e or block%2==1
            for i,key in enumerate(keys):
                time0=b+i*4
                self.rhythm(time0,i,e,i==len(keys)-1,change)
                self.backing(time0,i,e,key,(keys+following[0])[i+1])
                # Replies fit in the gaps left by the main instrument.
                if (i%2 and (i==3 or block%3!=1)) or phrases[i//2]=='-':
                    part=dict(garage='glass',sun='ep',mist='nylon',night='glass')[self.name]
                    ch=chords[key][2]
                    slots=[(2.59,0),(3.04,1),(3.53,3)] if block%2 else [(2.75,2),(3.5,1)]
                    if phrases[i//2]=='-': slots=[(.5,0),(1.25,2),(2,3),(3,1)]
                    for j,k in slots:
                        self.note('reply',time0+j,part,ch[k]+(12 if part!='glass' or self.name=='night' else 0),.43,.66,.39)
            for j,cell in enumerate(phrases):
                for a,p,d in tunes[cell]:
                    at=b+j*8+a
                    v=.82+.12*(d>.72)+.075*(a==0)
                    # Compensate for the reed's sustained power and the short
                    # life of a pluck. Use the long notes to shape the phrase.
                    scale=dict(nylon=1.28,ep=.89,reed=.67,steel=.95,glass=1.06,flute=.83,pulse=1.13)[solo]
                    self.note('lead',at,solo,p,d,v*scale,-.065)
                    if block>=len(self.chart)-4 and d>1.12 and e>=2:
                        chord=chords[keys[2*j+int(a/4)]][2]
                        lower=max(q for q in range(p-12,p-2) if any((q-k)%12==0 for k in chord))
                        self.note('reply',at+.067,'flute' if self.name=='sun' else 'ep',
                                  lower,d*.83,.31,-.45)
                    if e==3 and (d>=1 or a==0):
                        self.note('lead',at+.018,'ep' if solo!='steel' else 'nylon',p-12,d*.86,.39,.15)
            # Pickup into each reprise. Different registers keep the answers
            # separate from the hook while the drums carry the bar line.
            if (self.name,block) in {('sun',7),('garage',3),('mist',9),('night',6)}:
                steps={'garage':[62,64,66], 'sun':[66,69,76],
                       'mist':[78,76,71], 'night':[68,71,73]}[self.name]
                for j,p in enumerate(steps):
                    self.note('reply',b+14.5+.5*j,'nylon' if self.name=='garage' else 'glass',
                              p,.37,.48+.1*j,-.33)
            if change and following[2]>=2:
                t=clock(self.beat*2)
                lift=field(t,1200,9900,.6)*(ramp(t/(2*self.beat))**2*ramp((t[-1]-t)/.012))[:,None]
                add(self.bus['kit'],(b+len(keys)*4-2)*self.beat,lift,.19,wrap=True)
            b+=len(keys)*4

    def mix(self):
        # Set relative stem weights before sharing the rooms.
        bass=self.bus['low']
        duck=np.ones(len(bass))
        t=clock(.21)
        dip=1-.35*env(t,.002,.067)
        for when in self.kicks:
            start=nframes(when)
            duck[start:start+len(t)]*=dip[:len(duck)-start]
        g,s,m,n=[self.name==k for k in scores]
        targets=dict(kit=-25 if g else -23.45,low=-29 if g else -28.15,
                     pad=-33 if m else -35,chords=-29 if g else -30,
                     lead=-25.3,reply=-36)
        dry=blank(self.sec)
        wet=blank(self.sec)
        for name,x in self.bus.items():
            x*=10**((targets[name]-level(x,True))/20)
            if name in ('low','pad','chords'): x*=duck[:,None]
            dry+=x
            wet+=x*dict(kit=.097,low=.017,pad=.24,chords=.17,lead=.26,reply=.31)[name]
        # Dotted eighth echoes travel across the road. All time effects fold
        # over the bar line, including the diffuse tail of the final note.
        lead=self.bus['lead']+.51*self.bus['reply']
        for i in range(1,4):
            echo=np.roll(lead[:,::-1],nframes(.75*i*self.beat),axis=0)
            echo*=((.18 if g else .26)*.44**(i-1))
            echo[:,i%2]*=.46
            dry+=echo
            wet+=echo*.42
        dry+=room(wet,1.87 if m else 1.21,1.31 if m else 1,True)
        f=np.fft.rfftfreq(len(dry),1/SR)
        eq=band(f,42,15500)*(1-.17*bump(f,214,105)+.13*bump(f,1760,760))
        # Width is carried mostly by the room, strings and offbeats.
        side=(dry[:,0]-dry[:,1])*.32
        dry[:,0]+=side
        dry[:,1]-=side
        for ch in dry.T:
            ch[:]=np.fft.irfft(np.fft.rfft(ch)*eq,len(ch))
        return dry

def main():
    global dest
    dest=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    dest.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    surfaces()
    events()
    print('Effects %.2fs'%(time.monotonic()-start),flush=True)
    info={}
    for name in scores:
        group=Band(name)
        group.arrange()
        write(name,group.mix(),-18,True)
        info[name]=group.info
        del group
        print(name,'%.2fs elapsed'%(time.monotonic()-start),flush=True)
    (dest/'music.json').write_text(json.dumps(info,indent=2)+'\n')

if __name__=='__main__':
    main()
