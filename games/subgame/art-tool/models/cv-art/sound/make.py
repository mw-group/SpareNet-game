#!/opt/homebrew/bin/python3
"""Cold Vault • original score and Foley. All time arguments are seconds unless marked."""
import json
import sys
import time
import wave
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 728195
rng = np.random.default_rng(SEED)
u = lambda a,b: rng.uniform(a,b)
n = lambda s: round(SR*s)
T = lambda s: np.arange(n(s))/SR
hz = lambda m: 440 * 2**((m-69)/12)
def noise(s, low, high, slope=2, humps=()):
    """Random pressure field with arbitrary broad or narrow resonances."""
    size = n(s)
    m = max(1024, 1 << (size-1).bit_length())
    # For continuous beds, draw the random field on the loop's own Fourier grid.
    if s in (4,6,16): m=size
    f = np.fft.rfftfreq(m, 1/SR)
    g = 1/np.sqrt((1+(low/(f+1e-6))**(2*slope))*(1+(f/high)**(2*slope)))
    for center,width,boost in humps:
        g *= 1+boost/(1+((f-center)/width)**2)
    v = np.fft.irfft(np.fft.rfft(rng.standard_normal(m))*g)[:size]
    return v / (np.std(v)+1e-10)

def env(t, decay, attack=.0004):
    return -np.expm1(-t/attack)*np.exp(-t/decay)

def burst(d,lo,hi,attack=.0004,peaks=(),slope=2):
    s = d*6+attack*2
    return noise(s,lo,hi,slope,peaks)*env(T(s),d,attack)

def modes(f,d,ratios=(1,1.61,2.76,4.15),weights=(1,.56,.42,.24),a=.00035,bend=0):
    t=T(6*d)
    x=np.zeros_like(t)
    phase=TAU*f*(t+bend*.009*(-np.expm1(-t/.009)))
    for r,w in zip(ratios,weights):
        if f*r<13500:
            x+=w*np.sin(phase*r+u(-.5,.5))*env(t,d/(r**.5),a)
    return x

def thump(f,d,bend=1.4,a=.001):
    return modes(f,d,(1,1.97,2.93),(1,.32,.17),a,bend)

def fade(x,d=.01):
    k=min(len(x),max(2,n(d)))
    x[-k:]*=(.5+.5*np.cos(np.linspace(0,np.pi,k))).reshape((k,)+(1,)*(x.ndim-1))
    return x

class Mix:
    def __init__(self,s,loop=False):
        self.x=np.zeros((n(s),2))
        self.s=s
        self.loop=loop
    def add(self,at,v,g=1,p=0):
        i=n(at)
        if v.ndim==1: v=v[:,None]
        if self.loop: i%=len(self.x)
        if i<0: v=v[-i:]; i=0
        gains=g*np.sqrt([1-p,1+p])
        while len(v) and i<len(self.x):
            take=min(len(self.x)-i,len(v))
            self.x[i:i+take]+=v[:take]*gains
            if not self.loop: break
            i=0
            v=v[take:]
    def room(self,size=1,wet=.14):
        dry=self.x.mean(1)
        for t,p,a in ((.006,-.42,1),(.011,.57,.74),(.019,.15,-.52),(.032,-.68,.45),(.049,.73,.27),(.073,-.16,.21)):
            self.add(t*size,dry,wet*a,p)
    def finish(self,release=.018):
        if not self.loop:
            k=min(len(self.x),n(.00018))
            self.x[:k]*=np.linspace(0,1,k)[:,None]
            fade(self.x,release)
        return self.x

def spectral(x,lo,hi,order=3,wrap=False):
    length=len(x) if wrap else 1<<(len(x)+511).bit_length()
    f=np.fft.rfftfreq(length,1/SR)
    gain=((1+(lo/(f+1e-6))**4)*(1+(f/hi)**(2*order)))**(-.5)
    return np.fft.irfft(np.fft.rfft(x,length)*gain,length)[:len(x)]

def kpower(x):
    # BS.1770 prefilter and RLB coefficients at 44.1 kHz, evaluated in blocks.
    length=65536
    z=np.exp(-1j*TAU*np.arange(length//2+1)/length)
    h=(1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.663655114*z+.712595428*z*z)
    h*=(1-z)**2/(1-1.98916967*z+.989199036*z*z)
    power=np.zeros(len(x))
    for i in range(0,len(x),length-1024):
        a=x[max(0,i-1024):i+length-1024]
        skip=0 if i==0 else 1024
        y=np.fft.irfft(np.fft.rfft(a,length,axis=0)*h[:,None],axis=0)[skip:len(a)]
        power[i:i+len(y)]=(y*y).sum(1)
    return power

def level(x,music=False):
    pw=kpower(x)
    window=n(.4 if music else .10)
    hop=n(.10 if music else .005)
    cs=np.r_[0,np.cumsum(np.pad(pw,(0,max(0,window-len(pw)))))]
    v=(cs[window::hop]-cs[:-window:hop])/window
    if music:
        v=v[v>1e-7]
        v=v[v>v.mean()*.1].mean()
    else: v=max(v)
    return -.691+10*np.log10(v+1e-14)

def save(path,x,target,music=False,loop=False,weapon=False):
    # Calibrate sustained material by integrated level and impacts by their loudest 100 ms.
    for j in range(2):
        x[:,j]=spectral(x[:,j],27,14500 if music else 12500,5,loop)
    x*=10**((target-level(x,music))/20)
    if music:
        # Soft knee at the top of the dynamic range. Keep stereo image on loud transients.
        pk=np.max(abs(x),axis=1)
        knee=.54
        top=knee+.21*np.tanh((pk-knee)/.21)
        x*=np.where(pk>knee,top/(pk+1e-12),1)[:,None]
        x*=10**((-18-level(x,True))/20)
    else:
        ceiling=10**(min(-2.7,-3+(target+12)*.46)/20)
        if weapon:
            # Keep the muzzle transient compact in a full-auto stream.
            ceiling*=.64
            x=ceiling*np.tanh(x*(1.24/ceiling))
        else:
            x=ceiling*np.tanh(x*(1.10/ceiling))
    if not loop:
        fade(x,.001)
        x[:6]*=np.linspace(0,1,6)[:,None]
    data=np.rint(x*32767).astype('<i2')
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(data.tobytes())

# A hard stop excites a short broadband impulse and several independent metal modes.
def clack(b,t,f,g,p=0,d=.014,bright=1):
    f*=u(.954,1.05)
    b.add(t,burst(.003,1300,7400),g*.68*bright,p)
    b.add(t,modes(f,d,(1,2.12,2.87,4.51),(1,.52,.43,.32)),g*.72,p)
    b.add(t+.001,burst(d*.68,f*.35,f*1.75),g*.47,p)
    b.add(t+.0006,thump(min(380,f*.38),d*.45,.52),g*.52,p)

def rub(b,t,s,f,g,p=0,up=1):
    # Moving contact patch. Scattered grains make the drag uneven.
    v=T(s)
    a=np.sin(np.pi*v/s)**.72
    m=(.77+.23*noise(s,8,65))
    for i in (0,1):
        tilt=(v/s if i==up else 1-v/s)
        b.add(t,noise(s,f*.48*(1+i),f*(1.6+2*i))*tilt*a*m,g,p)
    for _ in range(int(110*s)):
        j=u(.03,.95)
        b.add(t+j*s,burst(u(.001,.006),f,3*f),g*u(.12,.48),p)

def cloth(b,t,s,g,p=0):
    rub(b,t,s,470,g,p)
    rub(b,t+.012,s*.74,1820,g*.36,p,0)

# muzzle bore, pressure decay, crack band, crack strength, action time,
# action frequency, room send, reverberation time factor, nonlinear drive, target
guns={
'carbine':(149,.032,3680,.90,.053,1260,.39,.105,1.32,-19),
'bandit':(110,.048,1830,1.05,.067,736,.48,.129,2.25,-18.4),
'scoped':(178,.028,4900,.83,.046,1710,.25,.085,1.18,-19),
'bullpup':(138,.029,2440,.96,.037,914,.32,.089,1.65,-19),
'smgp':(215,.022,3130,.65,.036,1600,.25,.075,1.15,-20.5),
'smgb':(240,.026,4300,1.0,.026,2100,.3,.084,1.85,-20.5),
'pump':(83,.074,1420,.85,.09,481,.55,.196,1.6,-17.9),
'auto':(107,.046,2180,1.07,.062,912,.44,.151,1.74,-18.6),
'heavy':(66,.091,2240,1.1,.117,540,.75,.235,2.2,-17.2),
'light':(158,.036,5730,1.32,.078,1390,.50,.17,1.29,-18.9),
'belt':(125,.039,1570,.82,.052,680,.34,.092,2.48,-19.3),
'duty':(190,.032,2540,.88,.048,1120,.36,.104,1.27,-19.5),
'hand':(92,.059,3180,1.27,.087,771,.59,.174,2.1,-18),
'old':(267,.027,2040,.72,.062,1917,.32,.097,1.47,-20),
}
def shot(b,k,i):
    f,d,h,a,dt,bolt,room,rt,drive,db=guns[k]
    f*=u(.964,1.04); h*=u(.935,1.075); d*=u(.94,1.06)
    for j in range(3 if k=='bullpup' else 1):
        t=j*.073
        # The pressure wave, turbulent gas jet and supersonic fracture precede the receiver.
        dry=Mix(.67)
        dry.add(0,burst(.0055,1450,9100,.00016,[(h,h*.23,2)]),a*1.45)
        dry.add(.0005,burst(d*.47,h*.32,h*1.4,.0005),.72*a)
        dry.add(.001,thump(f,d*.71,1.65),1.8)
        dry.add(.0017,burst(d,f*.56,4.1*f,.0014,[(f*1.88,f*.27,1.4)]),1.14)
        dry.add(.002,burst(d*.67,410,1550,.0006),.7)
        if k in ('pump','auto'):
            for i in range(6):
                dry.add(u(.001,.019),burst(.013,320,u(1850,5200)),.51)
        if k in ('light','scoped','carbine'):
            dry.add(.0035,burst(.0021,2900,10200,.00014),1.32)
        if k in ('bandit','belt','hand'):
            dry.add(.009,burst(.024,530,1260,.001),1.26)
        # Receiver and barrel resonances are specific to the weapon, with narrow
        # tolerances between successive rounds. Vary closure timing independently.
        bore,ring,life,weight={
          'carbine':(628,1677,.017,.59), 'bandit':(342,721,.031,.89),
          'scoped':(831,2735,.012,.63), 'bullpup':(475,1230,.021,.72),
          'smgp':(438,914,.011,.87), 'smgb':(1250,2920,.019,.92),
          'pump':(238,395,.043,.65), 'auto':(486,1310,.024,.82),
          'heavy':(129,287,.048,.93), 'light':(733,1820,.014,.82),
          'belt':(296,561,.023,.94), 'duty':(517,1160,.016,.81),
          'hand':(225,493,.036,.82), 'old':(703,986,.029,.92)
        }[k]
        wavefront=np.tanh(dry.x[:,0]*drive*.72)*.81
        b.add(t+.002,modes(bore*u(.975,1.025),life,(1,1.63,2.35),(1,.59,.33),.0006,.24),weight)
        b.add(t+.004,burst(life*.81,ring*.71,ring*1.24,.001,[(ring,ring*.061,2.9)]),weight*.53)
        if k=='smgb':
            for lag in (.018,.033,.046):
                clack(b,t+lag,1940,.41,.19,.009)
        if k=='smgp': wavefront=spectral(wavefront,90,3290)
        if k=='auto': clack(b,t+.043,853,.62,.13,.012)
        if k=='belt': clack(b,t+.031,554,.81,.19,.012)
        if k=='scoped': wavefront*=np.exp(-T(.67)/.031)
        if k=='light':
            b.add(t+.007,burst(.007,3680,7310),.88)
            b.add(t+.094,burst(.027,960,2930),.21,-.47)
        b.add(t,wavefront)
        b.add(t+.002,thump(.69*f,d*1.42,.62),.69)
        # Wall and ground reflections at different angles. The far cliffs lose high end.
        reflected=spectral(wavefront,70,2600)
        for lag,pan,vol in ((.009,.46,.76),(.017,-.56,.72),(.032,.65,.48),(.049,-.35,.36),(.079,.19,.29)):
            b.add(t+lag*u(.93,1.07),reflected,room*vol,pan)
        for p in [-.77,.77,0]:
            b.add(t+.012,burst(rt,65,760,.029),room*.245,p)
            b.add(t+.018,burst(rt*.66,600,2940,.021),room*.109,p)
        if b.s>1:
            for lag,pan,vol in ((.148,-.62,.46),(.263,.47,.41),(.46,-.24,.24),(.635,.6,.12)):
                weight=vol*room*(1.25 if k=='heavy' else .68)
                b.add(lag+u(-.009,.009),spectral(wavefront,64,1200),weight,pan)
                b.add(lag,burst(rt*.53,55,450,.016),weight*.72,pan)
        if k!='pump':
            clack(b,t+dt*u(.92,1.06),bolt,.28,.18)
            clack(b,t+dt*1.41,bolt*.6,.17,.14)
        if k in ('belt','smgb','old'):
            for q in range(3):
                clack(b,t+dt*1.16+.012*q,bolt*u(.9,1.4),.16,.29,.022)
    # Mechanical formants are broad. They should identify a gun even when the
    # fundamental cannot be reproduced. Preserve the common room underneath.
    tags={
        'carbine':(1630,.31,4), 'bandit':(691,.26,6.5), 'scoped':(2770,.32,4),
        'bullpup':(1220,.29,4), 'smgp':(470,.32,4), 'smgb':(2510,.34,4),
        'pump':(460,.31,5), 'auto':(1163,.23,6.5), 'heavy':(338,.26,5.5),
        'light':(4420,.28,4), 'belt':(1270,.24,6.5), 'duty':(804,.28,4.5),
        'hand':(1900,.29,5.5), 'old':(646,.23,4)
    }
    freq,width,boost=tags[k]
    if k=='belt':
        # A separate feed pawl strikes the top cover on the return stroke.
        clack(b,.058,1290,1.06,.16,.017)
        b.add(.061,burst(.013,603,1920),.62,.2)
    if k=='heavy':
        # A canyon slap precedes the longer roll.
        b.add(.063,wavefront,.46,-.43)
        b.add(.066,burst(.082,179,739),.66,.18)
        b.add(.21,burst(.27,72,567,.029),.29,.33)
    if k=='hand':
        b.add(.021,burst(.011,1620,3610),.88)
        b.add(.023,thump(164,.036,.86),.93)
    if k=='auto':
        b.add(.053,burst(.012,520,1670),1.05,.12)
        clack(b,.069,1242,.71,.19,.014)
    if k=='duty':
        clack(b,.048,941,.75,.13,.016)
    if k=='pump':
        b.add(.014,burst(.042,342,830,.008),.69)
    if k=='bandit':
        b.add(.012,burst(.042,418,945,.002),.63)
    freq*=u(.98,1.02)
    faxis=np.fft.rfftfreq(len(b.x),1/SR)
    scale=10**((boost*np.exp(-.5*(np.log((faxis+1)/freq)/width)**2)-1.8*faxis**4/(4900.**4+faxis**4))/20)
    b.x=np.fft.irfft(np.fft.rfft(b.x,axis=0)*scale[:,None],axis=0)
    return db

def gear(b,k,i):
    r=u(.92,1.07)
    # Release, drag, seat. Times are fixed to the action, not the render length.
    if k=='far-shot':
        f=[85,131,104,167][i]
        b.add(0,thump(f,.064,1,.002),1.4)
        b.add(0,burst(.056,85,520,.002,slope=4),1.2)
        for t,p,a in ((.026,-.6,.6),(.058,.53,.47),(.16,-.42,.28),(.28,.38,.21)):
            b.add(t,burst(.115,49,390,.018,slope=4),a,p)
        return -24
    if k=='empty':
        clack(b,0,1260,1,0,.006)
        clack(b,.034,807,.77,0,.006)
        b.add(.003,modes(3126,.009),.21)
        return -21
    if k=='case':
        f=u(2730,3650)
        for t,g in ((0,1),(u(.093,.124),.58),(u(.16,.195),.31),(.238,.17),(.29,.09)):
            b.add(t,modes(f*u(.972,1.028),.034,(1,1.47,2.34),(1,.63,.26)),g,.22)
            b.add(t,burst(.004,2010,7500),.59*g,.23)
        return -33
    if k in ('aim','draw'):
        cloth(b,0,b.s*.83,1,.11)
        clack(b,0,416,.25,.1)
        clack(b,b.s*.64,754,.69,.06,.009,.6)
        if k=='draw': clack(b,.072*r,1490,.47,-.11)
        return -33 if k=='aim' else -24
    actions={
      'mag-out':[(0,1250,1),(.035,592,.6),(.179,920,.39)],
      'mag-in':[(0,637,.47),(.153,374,1.32),(.179,1720,.96),(.242,570,.28)],
      'bolt':[(0,1770,.66),(.087,781,.68),(.177,490,1.19),(.188,2060,.72)],
      'bolt-hand':[(0,498,.8),(.066,1380,.84),(.242,646,1),(.287,2670,.29),(.544,410,1.25),(.692,718,1)],
      'pump-hand':[(0,482,.66),(.122,322,1.14),(.152,897,.59),(.284,427,1.3),(.315,1310,.72)],
      'shell':[(0,1482,.57),(.12,649,.81),(.168,1810,.58)],
      'lid':[(0,810,1),(.235,320,.67),(.56,492,.77),(.938,256,1.44),(.986,1118,.75)],
    }
    drags={
      'mag-out':[(.034,.18,1240,.41,0)],
      'mag-in':[(.004,.154,760,.37,1)],
      'bolt':[(.003,.085,1590,.39,0),(.105,.077,2020,.54,1)],
      'bolt-hand':[(.062,.18,1173,.39,0),(.35,.2,873,.49,1),(.567,.111,1460,.24,0)],
      'pump-hand':[(0,.126,850,.56,0),(.174,.118,719,.67,1)],
      'shell':[(0,.145,1900,.31,1)],
      'lid':[(.024,.23,674,.19,1),(.42,.21,1370,.37,0),(.752,.194,593,.28,0)]}
    for t,f,g in actions[k]: clack(b,t*r,f,g,u(-.16,.16),.018)
    for t,s,f,g,up in drags[k]: rub(b,t*r,s*r,f,g,.1,up)
    if k=='lid':
        for j in range(10): clack(b,.407+j*.029,1260*u(.75,1.55),u(.18,.42),.2)
    if k=='shell': b.add(.171*r,modes(870,.029,bend=-.24),.28)
    if k=='mag-in': b.add(.154*r,thump(154,.034),1.03)
    return -21 if k in ('lid','pump-hand','bolt','bolt-hand') else -23

def grit(b,t,s,g,count,base=1800):
    for j in range(count):
        x=u(0,1)
        f=base*u(.58,1.9)
        b.add(t+x*s,burst(u(.0014,.005),f*.48,f*2),g*u(.17,1)*(1-.69*x),u(-.45,.45))

def glass(b,g):
    b.add(0,burst(.038,980,8910),g)
    for j in range(48):
        f=u(1010,5260)
        t=u(0,1)**2*.61
        p=u(-.69,.69)
        b.add(t,modes(f,u(.012,.063),(1,1.53,2.63),(1,.55,.28)),g*u(.12,.6)*np.exp(-2*t),p)
        b.add(t,burst(.011,2500,10850),g*.18,p)

def swipe(b,s,g,f=650,side=1):
    t=T(s)
    for j in range(3):
        a=np.exp(-((t/s-.21-.23*j)/.23)**2)
        b.add(0,noise(s,f*.45,f*(4.2-j*1.28))*a*np.sin(np.pi*t/s)**.45,g,side*(j-1)*.39)

def impact(b,k,i):
    r=u(.928,1.078)
    if k=='hit':
        b.add(0,burst(.011,580,2450,.00021),1.2)
        b.add(.004,thump(344*r,.016,1.3),1.46)
        b.add(.012*r,burst(.006,1690,4790),.73)
        grit(b,.002,.033,.43,7)
        return -18.5
    if k=='hit-helmet':
        b.add(0,modes(1870*r,.048,(1,1.439,2.39,3.16),(1,.63,.43,.36),bend=.094),1.2)
        b.add(0,burst(.009,1920,7200),1)
        b.add(.003,thump(533,.016),.81)
        return -19
    if k=='hurt':
        b.add(0,burst(.043,69,490,.001,slope=4),.96)
        b.add(0,thump(94*r,.061,.96),1.6)
        b.add(.005,burst(.019,347,935),.33)
        b.add(.059*r,thump(134,.039,.32),.64)
        return -17.3
    if k=='out':
        clack(b,0,515,1,0,.026,.55)
        clack(b,.088,308,.96,0,.027,.24)
        b.add(.09,thump(105,.063,.36),1.04)
        b.add(.003,burst(.038,420,1580),.4)
        return -19
    if k=='low':
        for t,g in ((0,1),(1.189,.92)):
            for dt,f,a in ((0,69,1),(.218,91,.66)):
                b.add(t+dt,thump(f,.078,.36,.013),a*g)
                b.add(t+dt,burst(.069,55,205,.011,slope=4),.25*a*g)
                # Conducted chest and cloth components survive a small speaker.
                b.add(t+dt,burst(.039,234,512,.01,slope=4),.19*a*g)
                b.add(t+dt+.009,modes(f*4.7,.028,(1,1.46),(1,.28),.005,.18),.26*a*g)
        return -29
    if k in ('knife','throw'):
        swipe(b,u(.201,.29),1,735 if k=='knife' else 319,(-1)**i)
        if k=='knife': b.add(.025,modes(2200*r,.048,a=.016,bend=.63),.094)
        else: cloth(b,0,.21,.39)
        return -23
    if k=='knife-hit':
        b.add(0,thump(145*r,.048,1.3),1.51)
        b.add(0,burst(.032,270,1200),1)
        rub(b,.024,.18,934,.44)
        grit(b,0,.102,.52,16,1102)
        return -20
    if k=='knife-wall':
        clack(b,0,1430,1,0,.046)
        rub(b,.012,.156*r,1920,.41,0,0)
        b.add(.003,modes(2731*r,.04,bend=.34),.42)
        return -21
    if k=='whiz':
        s=.217; t=T(s)
        side=(-1)**i
        speed=u(14,24)
        for j in range(3):
            v=.029*j+.009
            a=np.exp(-((t-v)/(.018+j*.018))**2)
            b.add(0,a*noise(s,580,6400/(j+1)),.78,side*(.36+.21*j))
        b.add(0,np.sin(TAU*1850*r*np.log1p(speed*t)/speed)*env(t,.031,.003),.65,.64*side)
        b.add(.011,burst(.003,1310,7950),1,.48*side)
        return -22
    mat=k[7:]
    if mat=='glass':
        glass(b,1)
        return -19
    if mat=='sand':
        b.add(0,burst(.021,190,860),1)
        b.add(0,burst(.045,1250,5840,.004),.54)
        grit(b,.004,.176,.69,38)
        return -24
    b.add(0,burst(.007,780,7030),1.3)
    if mat=='metal':
        b.add(.001,modes(702*r,.081,(1,1.69,2.27,3.92,6.1),(1,.78,.71,.48,.28),bend=.052),.95)
        b.add(.005,modes(2407*u(.82,1.19),.042,bend=.39),.48)
        b.add(.002,burst(.032,240,1450),.48)
        return -22
    if mat=='wood':
        b.add(.001,modes(295*r,.03,(1,1.66,3.62),(1,.82,.49),bend=.35),1.5)
        for j in range(6): b.add(u(.006,.093),burst(.007,610,2940),u(.32,.76))
        return -22
    b.add(.001,burst(.024,305,1680),1)
    grit(b,.011,.24,.78,21)
    for t in [u(.042,.102),u(.113,.25)]:
        b.add(t,burst(.01,620,3800),.25,u(-.43,.43))
    return -23.5

def movement(b,k,i):
    f=u(.91,1.073)
    stride=(.95 if i%2 else 1.05)*u(.91,1.13)
    p=u(-.08,.08)
    if k in ('crouch','jump'):
        cloth(b,0,.165,1,p)
        if k=='jump':
            clack(b,.029,1562,.49,p)
            clack(b,.097,807,.38,p)
            b.add(0,burst(.04,112,470),.66)
        return -31 if k=='crouch' else -24
    if k in ('fall','land'):
        cloth(b,0,b.s*.8,.37)
        for j,t in enumerate([0,.072,.21,.327,.48] if k=='fall' else [0,.045,.133]):
            t*=stride
            g=1.1 if j<2 else .51
            b.add(t,thump((81 if k=='fall' else 106)*u(.86,1.27),.054,.78,.002),g*1.3,p)
            b.add(t,burst(.038,130,680,.002),g,p)
            clack(b,t+.036*f,u(480,1290),g*.36,u(-.3,.3))
            grit(b,t+.002,.114,g*.48,9)
        return -19.5 if k=='fall' else -21
    mat=k[5:] if k.startswith('step') else 'rung'
    # Heel compression and a second, broader transfer to the toe.
    toe=u(.056,.076)*stride
    if mat=='tile': toe*=.67
    if mat=='concrete': toe*=1.17
    soft=mat=='sand'
    for t,g in ((0,1),(toe,u(.52,.84))):
        b.add(t,thump((115 if t==0 else 147)*f,.027,.76,.003),g*(.84 if soft else 1.32),p)
        b.add(t,burst(.024,132,538,.003),g*.73,p)
        if mat=='concrete':
            b.add(t,burst(.019,430,1070,.0015),g*.73,p)
            grit(b,t,.079,g*.38,8)
        if mat in ('metal','rung'):
            pitch=(421 if mat=='metal' else 615)*f
            if mat=='metal':
                # A second strip of the grid flexes at the opposite end of the tread.
                b.add(t+.007,modes(676*f,.043,(1,1.49,2.16),(1,.62,.33),.0016),g*.61,-p)
            b.add(t,modes(pitch,.057,(1,1.73,3.18,5.19),(1,.71,.47,.29),.001),g*1.18,p)
            b.add(t,burst(.013,630,3530),g*.51,p)
            clack(b,t+.019*stride,1430,g*.23,p)
        if mat=='tile':
            b.add(t,burst(.008,1480,4410),g*.93,p)
            b.add(t,modes(1390*f,.018,(1,1.41,2.52),(1,.54,.32)),g*.88,p)
    if soft:
        rub(b,0,.178*stride,1170,.74,p,0)
        grit(b,0,.166,.69,42,2110)
        b.add(0,burst(.06,672,3641,.012),.48)
    else:
        rub(b,toe*.59,.087,717 if mat!='tile' else 1280,.19,p)
    if mat=='tile': b.room(.74,.29)
    return -23.4 if mat=='rung' else -24
def fire(b,t,s,g,loop):
    a=1 if loop else env(T(s),.41,.018)
    for p in (-.63,.63):
        b.add(t,noise(s,57,346)*(.76+.24*noise(s,2,18))*a,g,p)
        b.add(t,noise(s,450,3660)*a,g*.22,p)
    for _ in range(int(s*34)):
        j=u(0,s)
        b.add(t+j,burst(u(.002,.021),710,u(1820,5910)),g*u(.11,1.02)*(1 if loop else 1-j/s),u(-.72,.72))

def grenade(b,k,i):
    if k=='ring':
        clack(b,0,1130,.93)
        rub(b,.015,.103,1770,.36)
        for t in (.104,.148,.206): b.add(t,modes(2481,.042),.49)
        return -21
    if k=='bounce':
        clack(b,0,692,.85,0,.041)
        b.add(.002,thump(u(238,278),.035,.48),1.2)
        clack(b,u(.037,.058),2060,.41,0,.026)
        return -20
    if k=='blast':
        b.add(0,burst(.026,860,6000),1.18)
        b.add(.001,burst(.101,149,1500),1.5)
        b.add(.002,thump(u(54,64),.182,2.38),2.06)
        for p in (-.74,.74,0):
            b.add(.012,burst(.24,35,292,.023),1.08,p)
            b.add(.019,burst(.26,260,2280,.027),.36,p)
        for t,g in ((.081,.88),(.15,.81),(.274,.49),(.418,.29),(.643,.16)):
            b.add(t*u(.94,1.06),burst(.182,42,693,.009),g,u(-.58,.58))
        grit(b,.097,1.57,.36,81)
        return -11.5
    if k=='stun':
        b.add(0,burst(.019,435,5100),1.32)
        b.add(0,thump(153,.051,1.23),1.56)
        for p in (-.43,.43):
            b.add(.016,burst(.39,63,327,.024,slope=4),.48,p)
            b.add(.09,burst(.48,165,539,.17,slope=4),.16,p)
            b.add(1.02,noise(1.16,318,2640)*np.sin(np.pi*T(1.16)/1.16)**2,.028,p)
        return -12.8
    if k=='smoke':
        clack(b,0,587,1)
        b.add(.015,burst(.081,150,1380),1.1)
        t=T(2.97)
        for p in [-.39,.39]:
            b.add(.028,noise(2.97,1150,6280)*env(t,1.58,.051)*(1+.09*noise(2.97,3,26))*np.minimum(1,(2.97-t)*1.45),.39,p)
            b.add(.018,burst(.49,283,1150,.11),.27,p)
        return -22
    if k=='bottle':
        glass(b,1)
        b.add(.062,burst(.184,85,952,.02),1.19)
        fire(b,.081,1.1,.57,False)
        return -17.3
    fire(b,0,4,1,True)
    return -26

def motor(b,stop):
    # Periodic speed modulation spreads the bit harmonics. The clutch slips under load.
    s=1.09 if stop else b.s
    t=T(s)
    if stop:
        turns=92*.41*(-np.expm1(-t/.41))
        a=np.minimum(1,(s-t)*2.2)
    else:
        turns=92*t+.35*np.sin(TAU*t*5/6)+.047*np.sin(TAU*t*43/6)
        a=1+.123*np.sin(TAU*t*7/6)+.071*np.sin(TAU*t*2)
    q=TAU*turns
    v=sum(np.sin(j*q+u(0,TAU))*g for j,g in ((1,.37),(2,.63),(3,.59),(5,.29),(8,.16),(13,.16),(19,.071)))
    b.add(0,np.tanh(v*1.56)*a,.81)
    for p in (-.38,.38):
        b.add(0,noise(s,295,2890,2,[(641,110,1.8),(1681,74,1.4)])*(.79+.24*np.sin(q/4))*a,.35,p)
        b.add(0,noise(s,1540,4850)*(.54+.22*noise(s,2,17))*a,.28,p)
    for j in range(int(s*15)):
        pos=u(0,s)
        b.add(pos,burst(.016,740,2850),u(.09,.42)*(1-pos/s if stop else 1))

def objective(b,k,i):
    if k=='drill-run':
        motor(b,False)
        return -23.5
    if k=='drill-off':
        motor(b,True)
        clack(b,0,784,1.15)
        clack(b,.691,452,1)
        clack(b,.84,347,.72)
        return -17
    if k=='drill-beat':
        clack(b,0,763,1,0,.024,.52)
        b.add(.002,thump(184,.033,.47),1.57)
        b.add(.009,modes(1132,.025),.56)
        return -21
    if k=='drill-set':
        for t,f,g in [(0,237,1.3),(.081,578,.61),(.371,812,.96),(.524,368,1.2),(.954,235,1.5),(1.187,1160,.71)]:
            clack(b,t,f,g,.06,.046)
            b.add(t,thump(f*.37,.068,.47),g*.88)
        rub(b,.037,.29,520,.53)
        for j in range(9): clack(b,.662+.031*j,1530,.33)
        b.add(.951,modes(131,.12),1)
        return -15.5
    if k=='vault':
        for t,f,g in ((0,187,1.4),(.157,231,1.16),(.389,123,1.54),(.551,331,.87),(2.605,167,1.16),(2.747,360,.56)):
            clack(b,t,f,g,0,.092,.64)
            b.add(t,thump(f*.43,.161,.84),g*1.52)
            b.add(t,burst(.11,104,1060),g*.78)
        rub(b,.042,.34,951,.69)
        t=T(2.21)
        a=np.sin(np.pi*t/2.21)**.64
        q=TAU*(131*t+5*np.sin(7*t)+.17*np.sin(43*t))
        b.add(.41,a*np.tanh(1.67*np.sin(q)+np.sin(q*2.024)+.4*np.sin(q*4.22)),.61)
        b.add(.422,noise(2.21,54,478)*a,.82)
        rub(b,.42,2.17,819,.34)
        b.room(3,.31)
        return -11.6
    # The interface is a pocket-sized version of the locks and tags in the station.
    patterns={
       'buy':[(0,848,1),(.071,1690,.66),(.088,1130,.69)],
       'no':[(0,491,1),(.069,387,.87)],
       'tap':[(0,813,1),(.019,1239,.32)],
       'move':[(0,684,.89)],
       'round':[(0,332,1),(.146,814,1.17),(.317,443,1.1)],
       'hurry':[(0,613,.92),(.128,687,.84),(.239,811,1)],
       'join':[(0,994,.61),(.096,1375,.74)],
       'voice-mark':[(0,1724,.93),(.045,2150,.41)]
    }
    for t,f,g in patterns[k]:
        clack(b,t,f,g,0,.007 if k in ('move','tap','no') else .018,.39)
        if k in ('round','hurry'):
            b.add(t,thump(f*.26,.085,.56),1.21*g)
            b.add(t,modes(f,.074),g*.44)
        if k in ('buy','join','voice-mark'):
            b.add(t,modes(f*1.49,.039),g*.49)
    if k=='round': b.add(.31,burst(.153,56,779,.006),1.12)
    if k=='no': rub(b,0,.124,443,.46)
    return dict(buy=-24,no=-22,tap=-28,move=-32,round=-16,hurry=-17,join=-26,**{'voice-mark':-22})[k]

def air(b,k,i):
    s=b.s; t=T(s)
    # All slow oscillators close exactly at the loop period. Noise uses independent fields.
    for p in (-.87,.87,0):
        gust=.8+.25*np.sin(TAU*3*t/s+u(0,6))+.13*np.cos(TAU*7*t/s+u(0,6))
        b.add(0,noise(s,48,227)*gust,.52,p)
        if k=='air-canyon':
            b.add(0,noise(s,210,1040,2,[(428,44,2.1)])*gust**2,.41,p)
            b.add(0,noise(s,980,4480)*gust**3,.083,p)
            for j in range(3):
                b.add(u(0,s),burst(.65,596,2240,.39,[(823,49,1.8)]),.16,p)
        elif k=='air-lab':
            b.add(0,noise(s,344,3100)*gust,.134,p)
            b.add(0,np.sin(TAU*(119.875+p/.87*.125)*t+.14*np.sin(TAU*t*.5))*gust,.28,p)
            b.add(0,noise(s,470,745,2,[(598,12,5)])*gust,.094,p)
            for j in range(4):
                b.add(u(0,s),modes(u(253,437),.41,a=.02),.17,p)
                b.add(u(0,s),burst(.126,1370,3750,.018),.087,p)
        else:
            b.add(0,noise(s,78,744,3,[(152,11,5),(309,26,2)])*gust,.73,p)
            b.add(0,noise(s,639,2130)*gust,.16,p)
            b.add(0,np.sin(TAU*76*t+.14*np.sin(TAU*2*t))*(.86+.14*np.sin(TAU*8*t)),.46,p)
            for j in range(4):
                b.add(u(0,s),modes(u(513,780),.21,a=.004,bend=-.59),.23,p)
    return -39

# One entry per family. The independent inventory in check.py catches omissions here.
def effects(folder):
    def group(fn,s,count,names):
        global rng
        for name in names.split():
            for i in range(count):
                key=name+(str(i+1) if count>1 else '')
                # Each name owns a stable random stream, independent of render order.
                rng=np.random.default_rng([SEED,*key.encode('ascii')])
                lp=name in ('low','burn','drill-run') or name.startswith('air-')
                b=Mix(s,lp)
                target=fn(b,name,i)
                if fn not in (air,shot) and name not in ('hit','hurt','hit-helmet','empty','low','move','tap'):
                    b.room(u(.78,1.4),.125)
                save(folder/(key+'.wav'),b.finish(min(.09,s*.17)),target,loop=lp,weapon=fn is shot)
    for k in guns: group(shot,1.4 if k in ('pump','auto','heavy','light','hand') else .8,3,k)
    for fn,entries in [
     (gear,[(1,4,'far-shot'),(.12,1,'empty'),(.3,3,'mag-out shell draw'),(.35,3,'mag-in'),(.4,3,'bolt'),(.8,2,'bolt-hand'),(.45,2,'pump-hand'),(1.2,1,'lid'),(.15,1,'aim'),(.4,5,'case')]),
     (impact,[(.3,3,'knife hurt strike-wood'),(.35,2,'knife-hit'),(.3,2,'knife-wall hit-helmet'),(.15,2,'hit'),(.45,1,'out'),(2.4,1,'low'),(.4,4,'strike-concrete'),(.5,4,'strike-metal'),(.8,2,'strike-glass'),(.25,3,'strike-sand'),(.25,4,'whiz'),(.3,2,'throw')]),
     (movement,[(.25,6,'step-concrete step-sand step-tile'),(.3,6,'step-metal'),(.2,2,'jump crouch'),(.35,3,'land'),(.3,3,'ladder'),(.8,3,'fall')]),
     (grenade,[(.35,1,'ring'),(.25,3,'bounce'),(2.4,2,'blast'),(3,1,'smoke'),(2.2,1,'stun'),(1.2,1,'bottle'),(4,1,'burn')]),
     (objective,[(1.6,1,'drill-set'),(6,1,'drill-run'),(.2,1,'drill-beat no'),(1.4,1,'drill-off'),(3.5,1,'vault'),(.3,1,'buy'),(.08,1,'tap'),(.06,1,'move'),(1.2,1,'round'),(.8,1,'hurry'),(.4,1,'join'),(.25,1,'voice-mark')]),
     (air,[(16,1,'air-canyon air-lab air-turbine')])]:
        for s,count,names in entries: group(fn,s,count,names)

# Score • "Last Light at the Assay Office"
# Chord symbols refer to these voicings, including the bass an octave below the left hand.
voicings={
 'D':(38,50,57,60,65,76), 'd':(38,50,57,62,65,69),
 'B':(34,50,53,57,62,72), 'G':(31,46,53,57,62,67),
 'A':(33,49,55,58,64,69), 'a':(33,52,57,62,67,69),
 'F':(29,48,53,57,64,69), 'C':(36,48,55,57,62,64),
 'E':(40,52,55,58,62,67), 'H':(35,50,55,59,62,69),
 'M':(38,50,57,62,66,76), 'R':(38,50,57,62,66,69),
 'X':(37,49,52,57,64,67), 'T':(41,53,57,60,62,69),
 'P':(39,51,55,58,62,67)}
charts={
 'home':(72,'DBGA DBFC GBdA BCaA DBTG BGaA'),
 'buy':(96,'ddBa dCGa BGEA'),
 'drill':(120,'ddBP ddGA BBGC dPGA dBEA'),
 'police':(96,'dH aR'),
 'robbers':(96,'dB Ad'),
 'win':(96,'DBFC BHaM'),
 'lose':(90,'DBGX ad')}
loops=('home','buy','drill')

def wire(m,length,kind,velocity):
    # Coupled strings with stiffness, pick position, beating and frequency-dependent damping.
    f=hz(m)*u(.9987,1.0013)
    bass=kind=='bass'; felt=kind=='felt'; mute=kind=='mute'
    d=(1.16 if felt else .92 if bass else .21 if mute else .85)*(220/f)**.19
    release=.078 if mute else .24 if bass else .69
    t=T(min(length+release,d*6))
    pos=u(.145,.181) if not felt else .124
    y=np.zeros_like(t)
    maxh=10 if felt or bass else 16
    stiffness=.00016 if felt else .000047
    pitch=t+(.00068 if not felt else .00015)*(-np.expm1(-t/.042))
    if not (felt or bass or mute):
        pitch+=.000117*np.sin(TAU*4.77*t)*np.minimum(t/.39,1)
    phi=TAU*f*pitch
    for j in range(1,min(maxh+1,int(11600/f)+1)):
        # Successive partials die faster, especially at the felt hammers.
        color=(velocity**.34)*(.76 if felt else 1)
        g=np.sin(np.pi*j*pos)/j**(1.26 if felt else 1.09)*color**((j-1)*.35)
        if bass and j==1: g*=1.55
        if j>1 and not bass: g*=1.04
        decay=d/(1+(.19 if felt else .132)*(j-1))
        q=j*np.sqrt(1+stiffness*j*j)*phi
        v=np.sin(q)
        if j<=4 and not bass:
            v=v+.47*np.sin(q*1.00223+.18)+.29*np.sin(q*.99846)
        y+=v*g*np.exp(-t/decay)
    a=.006 if felt else .0018
    y*=(-np.expm1(-t/a))*np.exp(-np.maximum(t-length,0)*5.4/release)
    return fade(y,.023)

def bow(m,length):
    # Separate players in a section drift around the pitch. Soft bow changes keep long notes alive.
    t=T(length+.68)
    y=np.zeros_like(t)
    f=hz(m)
    for off in (-.0036,.0021):
        ph=TAU*f*((1+off)*t+.000135*np.sin(TAU*u(4.3,5.3)*t+u(0,6))+.00064*np.sin(TAU*u(.33,.67)*t))
        v=sum(np.sin(ph*j+u(-.34,.34))*g for j,g in enumerate([0,1,.47,.31,.19,.14,.091,.056]) if j)
        y+=v*(.8+.17*np.sin(TAU*u(.31,.54)*t+u(0,6)))
    y+=.093*noise(len(t)/SR,327,2350,2,[(f*2,87,3)])
    a=np.minimum(1,t/u(.29,.63))**1.45*np.minimum(1,(length+.68-t)/.81)**1.6
    return y*a

def reverb(x,seconds,loop):
    # Two diffuse reflection fields with a short pre-delay and dark late energy.
    size=1<<(len(x)+n(seconds)-1).bit_length()
    y=np.zeros_like(x)
    for i in range(2):
        ir=burst(seconds/6.5,115,3140,.034)+.66*burst(seconds/6.5,165,880,.034)
        ir=fade(ir/np.linalg.norm(ir),.08)
        direct=.68*x[:,i]+.32*x[:,1-i]
        z=np.fft.irfft(np.fft.rfft(direct,size)*np.fft.rfft(ir,size))
        y[:,i]=z[:len(x)]
        remaining=min(len(x),len(ir)-1)
        if loop: y[:remaining,i]+=z[len(x):len(x)+remaining]
    y=np.roll(y,n(.026),axis=0)
    if not loop: y[:n(.026)]=0
    return y

class Score:
    def __init__(self,title):
        self.title=title
        self.bpm,chart=charts[title]
        self.chords=chart.replace(' ','')
        self.q=60/self.bpm
        self.seconds=len(self.chords)*4*self.q
        self.loop=title in loops
        self.dry,self.send,self.lead=[Mix(self.seconds,self.loop) for _ in range(3)]
    def note(self,at,m,d,g,kind='lead',p=0):
        t=at*self.q
        dur=d*self.q
        if kind=='bow':
            self.send.add(t,bow(m,dur),g,p)
            return
        dest=self.lead if kind=='lead' else self.dry if kind in ('bass','mute') else self.send
        dest.add(t,wire(m,dur,kind,g),g,p)
        # Pick, finger and the short wooden cavity under the bridge.
        f=hz(m)
        dull=kind in ('felt','bass')
        dest.add(t,burst(.015 if dull else .009,294,965 if dull else 3360,.0017),g*(.099 if dull else .157),p)
        dest.add(t,modes(161 if dull else 239,.044,(1,1.54,2.53),(1,.69,.41),.002),g*.115,p)
        if kind=='lead' and d>1:
            dest.add(t+.012,burst(.037,1480,4910,.004),g*.022,p)
    def line(self,bar,events,g=1,kind='lead',p=-.095):
        for at,m,d,v in events:
            self.note(4*bar+at,m,d,g*v,kind,p)
    def chord(self,bar,at,d,g,indices=(1,2,3,4),spread=.032):
        for j,i in enumerate(indices):
            self.note(4*bar+at+j*spread,self.c[i],d,g*u(.83,1.03),'felt',(.17 if i%2 else -.23))
    def pad(self,bar,g,d=3.86,parts=(1,3,4)):
        for i,p in zip(parts,(-.51,.53,.16)):
            self.note(4*bar,self.c[i],d,g*u(.82,1.06),'bow',p)
    def percussion(self,at,voice,g):
        b=self.dry
        t=max(0,at*self.q+u(-.006,.006))
        g*=u(.89,1.07)
        if voice=='frame':
            b.add(t,thump(u(64,68),.096,1.64,.002),g*1.5)
            b.add(t,modes(137,.073,(1,1.55,2.19),(1,.61,.34),.002,.56),g*.52,.13)
            b.add(t,burst(.019,263,1760,.001),g*.41,-.075)
        elif voice=='rim':
            self.send.add(t,modes(405,.039,(1,1.78,2.54),(1,.67,.43),bend=.14),g*.83,.24)
            b.add(t,burst(.016,1087,4685),g,.23)
            b.add(t+.014,burst(.039,443,2745,.003),g*.42,-.26)
        elif voice=='brush':
            b.add(t,burst(.037,2330,6900,.009),g,.36)
            grit(b,t,.085,g*.47,6,3213)
        elif voice=='skin':
            self.send.add(t,thump(113,.11,.68,.003),g,-.32)
            self.send.add(t,burst(.06,157,937,.003),g*.47,-.38)
        elif voice=='keys':
            clack(self.send,t,1247,g,-.37,.026,.69)
            clack(self.send,t+.038,861,g*.47,-.34)
    def swell(self,bar,beats,g):
        s=beats*self.q
        for p in (-.59,.59):
            a=np.sin(np.pi*.5*T(s)/s)**3
            self.send.add((bar*4-beats)*self.q,fade(noise(s,209,2320)*a,.051),g,p)
            self.send.add(bar*4*self.q,burst(.39,432,4120,.014),g*.76,p)
    def render(self):
        dry=self.dry.x
        lead=self.lead.x
        bus=self.send.x
        for lag,g,p in ((.75,.197,.58),(1.5,.115,-.61),(2.25,.064,.36)):
            echo=Mix(self.seconds,self.loop)
            echo.add(lag*self.q,lead.mean(1),g,p)
            bus+=echo.x
        bus+=lead
        wet=reverb(bus+.11*dry,2.34 if self.title in ('home','lose','win') else 1.46,self.loop)
        x=bus+dry+wet*(.23 if self.title not in ('buy','drill') else .124)
        x=np.tanh(x*.285)
        return x if self.loop else fade(x,.74)

# The canyon call leans from the fifth up a semitone before falling through the third.
call=[(0,62,1.31,.93),(1.5,69,.41,.78),(2,70,1.36,1),(3.5,65,1.14,.82),(5,64,2.17,.81)]
reply=[(0,62,.92,.83),(1.5,57,.46,.61),(2,60,1.44,.78),(3.75,58,.69,.71),(4.5,57,1.42,.83),(6.5,61,.82,.6)]
rise=[(0,65,1.18,.87),(1.5,72,.46,.75),(2,74,1.27,1),(3.5,69,1.27,.83),(5,67,1.79,.74),(7,64,.69,.57)]
def home(s):
    for b,symbol in enumerate(s.chords):
        s.c=c=voicings[symbol]
        at=b*4
        energy=[.74,1,1.12,.79,1.19,.68][b//4]
        s.note(at,c[0],3.41,.94*energy,'bass')
        s.chord(b,.018,2.92,.31*energy,(1,2,3) if b%2==0 else (1,3,4))
        if b not in (0,12,14,23):
            s.pad(b,.117*energy,parts=(1,2,4) if b%3 else (2,3,5))
        if b%2==1 or 8<=b<20:
            s.note(at+2.54,c[4],1.16,.36,'felt',.29)
            s.note(at+3.48,c[2],.67,.26,'mute',.27)
        if 4<=b<12 or 16<=b<22:
            for pos,g in [(0,.51),(2.52,.37)]: s.percussion(at+pos,'frame',g)
            if b%2: s.percussion(at+3.25,'skin',.33)
            s.percussion(at+1.52,'brush',.12)
            s.percussion(at+3.51,'brush',.096)
            if b>=8:
                s.percussion(at+2,'rim',.205)
                s.note(at+1.5,c[0]+12,.58,.47,'mute',-.13)
                s.note(at+3.49,voicings[s.chords[b+1]][0]+12,.41,.39,'bass')
        if b in (3,7,11,15,19): s.swell(b+1,1.73,.064)
    s.line(0,call)
    s.line(2,reply,.87)
    s.line(4,call[:4]+[(5,62,1.95,.86),(7,60,.56,.55)])
    s.line(6,rise,.96)
    s.line(8,[(0,70,1.35,.92),(1.48,69,.39,.63),(2,67,1.74,.86),(4.5,65,.95,.81),(5.5,62,1.68,.85)])
    s.line(10,[(0,57,1.11,.78),(1.5,64,.41,.68),(2,65,1.41,.93),(3.5,62,1.11,.79),(5,61,1.86,.84)])
    s.line(12,[(0,74,1.63,.78),(2,72,1.27,.69),(3.5,69,2,.75),(6,67,1.64,.64)],.81,'felt',.21)
    s.line(14,[(0,64,1.7,.81),(2,62,1.55,.79),(4,61,2.9,.71)],.76)
    s.line(16,call,1.11)
    s.line(16,[(.05,50,1.3,.63),(1.56,57,.42,.61),(2.04,58,1.4,.69),(3.52,53,1.19,.62),(5.05,52,1.87,.51)],.74,'felt',.21)
    s.line(18,rise)
    # In the last refrain a higher bowed answer enters as the pick decays.
    s.line(16,[(2.59,74,1.69,.74),(5.48,72,1.64,.68),(7.51,69,1.17,.63),
               (10.52,69,1.45,.69),(13.18,67,1.78,.67)],.159,'bow',.41)
    s.line(20,[(0,74,1.25,.92),(1.5,69,.38,.67),(2,70,1.42,.82),(3.5,65,1.36,.71),(5,62,1.8,.76)])
    s.line(22,[(0,57,1.61,.68),(2.5,62,1.31,.57),(4,61,1.48,.57),(6.51,57,.59,.43)],.76)
def pressure(s):
    drilling=s.title=='drill'
    for b,symbol in enumerate(s.chords):
        s.c=c=voicings[symbol]
        at=b*4
        density=(b//4)%3 if not drilling else [1,2,0,2,2][b//4]
        s.note(at,c[0],1.25,.63,'bass')
        s.note(at+2.5,c[0],.91,.49,'bass')
        s.pad(b,.107 if drilling else .084,parts=(1,2,3))
        # Answer the low pulse in the gaps, and vary the subdivision on each return.
        if drilling and b in (2,6,10,14,18):
            s.line(b,[(.51,c[4],.62,.65),(2.01,c[3],.97,.72),(3.51,c[2],1.19,.59)],.44,'felt',.24)
        if not drilling and b in (2,3,7,9,11):
            s.note(at+3.75,c[2],.23,.36,'mute',-.24)
        if not drilling: s.chord(b,.02,1.9,.21,(2,3,4))
        s.percussion(at,'frame',.44)
        s.percussion(at+2.51,'frame',.32)
        if density:
            s.percussion(at+1.5,'skin',.29)
            s.percussion(at+3.5,'frame',.23)
        if not drilling:
            s.percussion(at+1,'keys',.15)
            s.percussion(at+3,'rim',.19)
            for j in range(2+density*2):
                s.percussion(at+.5+j*.5,'brush',.073 if j%2==0 else .039)
        for j in range(8):
            if j in (0,5) or j%2 and not density: continue
            degree=[1,2,1,3,1,2,1,2][j]
            amp=(.53 if j in (2,4,6) else .32)*u(.88,1.1)
            s.note(at+j*.5+u(-.008,.009),c[degree],.38,amp,'mute',-.16 if j%2 else .13)
            if density==2 and j in (3,7):
                s.note(at+j*.5+.25,c[1],.21,.26,'mute',.17)
        if b%4==3:
            s.swell(b+1,1.43,.026 if drilling else .046)
            s.percussion(at+3.72,'skin',.22)
    if drilling:
        for b in (0,4,12,16):
            s.line(b,[(t,m-12,d,v) for t,m,d,v in call],.74,'felt')
        s.line(8,[(0,58,2,.59),(3,57,1.92,.63),(6,53,1.25,.55),(8,55,2,.68),(12,52,2,.64)],.79,'felt')
    else:
        s.line(0,call,.62)
        s.line(4,[(t,m-12,d,v) for t,m,d,v in call],.83)
        s.line(6,reply,.63,'felt')
        s.line(8,call[:4]+[(5,62,1.5,.78)],.74)
        s.line(10,[(0,58,.68,.87),(1.5,57,.58,.79),(3,55,.68,.87),(4,52,1,.8),(6,49,1.35,.73)],.63)

def finale(s):
    k=s.title
    last=len(s.chords)-1
    for b,symbol in enumerate(s.chords):
        s.c=c=voicings[symbol]
        at=b*4
        quiet=k=='lose'
        s.chord(b,0,2 if b==last else 3.37,.31 if quiet else .44,(1,2,3,4),.059 if quiet else .023)
        s.note(at,c[0],1.73 if b==last else 2.76,.78 if quiet else 1,'bass')
        s.pad(b,.126 if quiet else .177,1.42 if b==last else 3.61,(2,3,4))
        if b==last:
            if not quiet: s.percussion(at,'frame',.79)
            continue
        if quiet:
            if b in (1,3): s.note(at+2.55,c[3],1.31,.44,'felt',-.19)
            continue
        s.percussion(at,'frame',.64)
        if k=='robbers':
            for pos in (.67,1.67,2.67,3.67): s.percussion(at+pos,'brush',.135)
            for pos,j in ((1.67,2),(2,1),(3.67,3)): s.note(at+pos,c[j],.39,.61,'mute',.24)
            s.percussion(at+2,'rim',.37)
            s.note(at+2,c[0]+7,.89,.84,'bass')
        else:
            s.percussion(at+2,'skin',.49)
            s.percussion(at+2.5,'frame',.42)
            if k=='win' or b<2:
                s.percussion(at+1,'rim',.24)
                s.percussion(at+3,'rim',.28)
                s.percussion(at+3.53,'brush',.14)
                s.chord(b,2.53,1.13,.24,(2,3,4))
        if b==last-1 or (k=='win' and b==3): s.swell(b+1,1.84,.089)
    if k=='police':
        s.line(0,[(0,62,1.31,.97),(1.5,69,.41,.81),(2,70,1.33,.93),(3.5,67,1.28,.87),(5,66,1.93,.81),
                  (7.5,64,1.22,.74),(9,62,1.2,.79),(10.5,61,1,.71),(12,62,1.9,1)])
    if k=='robbers':
        s.line(0,[(0,62,.62,.87),(.68,65,.25,.53),(1.66,69,.26,.73),(2,70,.61,1),(2.67,69,.27,.76),(3.67,65,1.22,.84),
                  (5,64,.61,.69),(5.68,62,.86,.79),(7.68,58,.26,.62),(8,57,.68,.88),(9.67,61,.31,.71),
                  (10,64,.63,.78),(10.69,67,.3,.62),(11.67,69,.28,.91),(12,74,.86,1),(13.66,62,.45,.7)])
    if k=='win':
        s.line(0,call,1.04)
        s.line(2,rise)
        s.line(4,[(0,74,1.29,1),(1.5,72,.36,.7),(2,70,1.34,.9),(3.5,69,1.25,.83),(5,67,1.91,.88),
                  (7.5,64,1.24,.69),(9,69,1.21,.89),(10.5,73,1.19,.77),(12,74,1.62,1)])
        s.line(6,[(0,57,1.78,.75),(2.5,61,1.1,.73),(4,62,1.91,.93)],.87,'felt',.18)
    if k=='lose':
        s.line(0,call,.91,'felt')
        s.line(2,[(0,62,1.48,.91),(2,58,1.3,.76),(3.5,57,1.11,.76),(5,52,2.31,.77)],.87)
        s.line(4,[(0,57,1.21,.71),(1.5,64,.42,.66),(2,65,1.32,.78),(3.5,64,.48,.56),(4,62,1.66,.87)],.83,'felt')

def music(folder):
    global rng
    meta={}
    (folder/'music').mkdir(exist_ok=True)
    for i,title in enumerate(charts):
        rng=np.random.default_rng(SEED+10+i)
        s=Score(title)
        (home if title=='home' else pressure if title in ('buy','drill') else finale)(s)
        x=s.render()
        save(folder/'music'/(title+'.wav'),x,-18,True,s.loop)
        meta[title]=dict(bpm=s.bpm,beats_per_bar=4,bars=len(s.chords),seconds=s.seconds,loop=s.loop,file='music/'+title+'.wav')
        print('Scored',title,flush=True)
    (folder/'music.json').write_text(json.dumps(meta,indent=2)+'\n')

if __name__=='__main__':
    start=time.monotonic()
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(exist_ok=True,parents=True)
    effects(folder)
    music(folder)
    print('Rendered in %.2f s'%(time.monotonic()-start))
