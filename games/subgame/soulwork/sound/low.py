#!/opt/homebrew/bin/python3
"""Lighter Than the Dead / the two lower regions. All sources synthesized here."""
import sys, wave, time
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 741093
rng = np.random.default_rng(SEED)
def n(s): return int(round(SR*s))
def times(d): return np.arange(n(d))/SR
def db(v): return 10.**(v/20.)
def rms(x): return np.sqrt(np.mean(x*x)+1e-18)
def unit(x): return x/rms(x)
def u(a=0.,b=1.): return rng.uniform(a,b)

def line(t, points):
    return np.interp(t,*zip(*points))

def ease(a):
    a = np.clip(a,0,1)
    return a*a*(3-2*a)

def window(t, rise, fall):
    return ease(t/max(.0001,rise))*ease((len(t)/SR-t)/max(.0001,fall))

def envelope(t, values):
    return np.interp(t,np.arange(len(values))*len(t)/(SR*(len(values)-1)),values)

def smooth(y, length):
    m = max(1, n(length)//2)
    c = np.cumsum(np.pad(y,(m+1,m),mode='edge'))
    return (c[2*m+1:]-c[:-2*m-1])/(2*m)

def filt(x, high=0, low=0, order=3):
    f = np.fft.rfftfreq(len(x),1/SR)
    h = np.ones_like(f)
    if high: h /= np.sqrt(1+(high/np.maximum(f,.01))**(2*order))
    if low: h /= np.sqrt(1+(f/low)**(2*order))
    return np.fft.irfft(h*np.fft.rfft(x),len(x))

# Gaussian bands expressed as centre, standard deviation (Hz) and rms contribution.
# Sparse excitation yields individual contacts among the continuous fibres.
def colour(t,bands,scale=1.,density=0):
    N=len(t)
    size=((N+881)//882)*882
    f=np.fft.rfftfreq(size,1/SR)/scale
    h=np.zeros_like(f)
    for c,w,g in bands:
        a,b=np.searchsorted(f,[c-4*w,c+4*w])
        h[a:b]+=g/np.sqrt(w)*np.exp(-.25*((f[a:b]-c)/w)**2)
    h *= np.minimum(1,f/43)**2
    if density:
        x=np.zeros(size)
        count=max(3,int(size*density/SR))
        x[rng.integers(0,size,count)]=rng.normal(size=count)
        z=np.fft.rfft(x)
    else:
        z=rng.standard_normal(len(f))+1j*rng.standard_normal(len(f))
    return unit(np.fft.irfft(z*h,size)[:N])

# Resample a fresh strip of material under a moving point of contact.
def strip(t, bands, speeds, density=0):
    at=np.cumsum(envelope(t,speeds))
    src=colour(np.empty(int(at[-1])+4),bands,density=density)
    return np.interp(at,np.arange(len(src)),src)

def ripple(t, rate, depth):
    grid=np.arange(0,t[-1]+2/rate,1/rate)
    return 1+depth*np.interp(t,grid,rng.uniform(-1,1,len(grid)))

# A contact excites a set of inharmonic, slightly split modes. Each mode
# group has its own e-folding time. Lead dies within a few oscillations.
#               centre / decay in ms / amplitude
modes={
 'lead':[(84,42,1),(177,28,.76),(376,23,.8),(585,16,.53),(986,9,.28),(1740,5,.15)],
 'skin':[(119,31,.78),(232,24,.64),(445,22,.83),(725,13,.44),(1204,8,.25)],
 'block':[(65,83,1),(134,56,.76),(263,45,.6),(404,40,.79),(690,28,.64),(1106,16,.44),(1930,9,.35),(3090,5,.14)],
 'flint':[(346,27,.6),(671,25,.8),(1113,20,.62),(1840,13,.58),(2820,10,.47),(4450,5,.26)],
 'cloth':[(78,65,.94),(141,49,1),(245,38,.84),(384,31,.8),(573,22,.51),(799,11,.28)],
 'sole':[(98,48,.8),(173,41,.82),(302,30,.74),(487,26,.72),(678,20,.47),(1236,13,.34),(1912,6,.16)],
 'wood':[(108,103,.9),(203,78,.86),(366,58,.82),(513,52,.56),(842,39,.46),(1507,19,.3),(2406,9,.12)],
 'iron':[(152,138,.72),(329,115,.55),(566,162,.7),(953,85,.75),(1491,118,.52),(2255,63,.46),(3945,45,.27)],
 'china':[(236,77,.7),(481,180,.82),(872,109,.64),(1389,155,.37),(2310,70,.21)],
 'pin':[(396,28,.63),(902,31,.77),(1328,35,.61),(2156,18,.55),(3198,12,.3)]
}

def strike(mat,scale=1,stretch=1):
    bank=modes[mat]
    t=times(max(.04, .005*max(m[1] for m in bank)*stretch))
    x=np.zeros_like(t)
    hard=mat in ('iron','pin','flint','china')
    bend={'cloth':.31,'skin':.25,'lead':.14,'sole':.14,'block':.07}.get(mat,.018)
    clock=t+bend*.014*(1-np.exp(-t/.014))
    for c,dec,g in bank:
        s=min(len(t),n(.005*dec*stretch))
        f=c*scale*u(.957,1.043)
        spread=.012 if hard else .066
        angle=TAU*f*clock[:s]
        pair=(np.sin(angle+u(-1.4,1.4))+.69*np.sin(angle*(1+u(.5,1.5)*spread)+u(-1.8,1.8)))
        x[:s]+=g*u(.81,1.16)*pair*np.exp(-times(s/SR)/(.001*dec*stretch))
    click=colour(t,[(c,c*.28,g) for c,_,g in bank],scale)
    x += (1.55 if hard else 2.05)*click*np.exp(-t/(.011 if hard else .022)/stretch)
    x *= window(t,.00038 if hard else .0014,.006)
    return x/rms(x[:n(.016)])

# Spectral fingerprints of surfaces and flexible layers.
rock=[(124,51,.76),(253,68,.62),(478,110,.89),(858,202,.66),(1590,382,.46),(2736,498,.18)]
grit=[(492,141,.45),(914,213,.62),(1546,277,.75),(2550,491,.61),(4015,576,.24)]
wool=[(163,72,.64),(333,112,.73),(554,167,.79),(940,254,.47),(1417,306,.22)]
weave=[(480,134,.53),(763,151,.72),(1263,325,.77),(2126,381,.38),(3368,522,.1)]
hide=[(167,42,.52),(352,46,.88),(579,57,.75),(977,127,.37),(1476,175,.33)]
mass=[(83,32,.93),(164,54,.85),(310,77,.55),(465,89,.84),(760,152,.31)]
seal=[(161,33,.54),(291,43,.65),(514,52,.8),(779,73,.57),(1177,141,.32)]
plank=[(102,23,.83),(213,26,.76),(353,24,.78),(537,35,.59),(819,67,.4),(1334,174,.28)]
metal=[(89,12,1),(181,19,.79),(303,13,.67),(505,23,.57),(829,38,.41),(1457,46,.32)]

class Scene:
    def __init__(self,d):
        self.x=np.zeros((n(d),2))
        self.d=d

    def put(self,at,x,g=1,p=0):
        a=n(at)
        l=min(len(x),len(self.x)-a)
        if l<=0: return
        if np.ndim(p): p=p[:l]
        y=g*x[:l]
        self.x[a:a+l,0]+=y*np.sqrt(1-p)
        self.x[a:a+l,1]+=y*np.sqrt(1+p)

    def hit(self,at,mat,g=1,s=1,p=0,r=1):
        self.put(at,strike(mat,s,r),g,p)

    def rub(self,at,d,band,g,env=(.25,1,.25),speed=(1,1),p=0,grain=0,edge=.009):
        t=times(d)
        x=strip(t,band,speed,grain)
        x*=window(t,min(edge,d*.21),min(edge*2,d*.24))*envelope(t,env)
        if isinstance(p,tuple): p=envelope(t,p)
        self.put(at,x*ripple(t,36,.27)*ripple(t,87,.19),g,p)

    def chip(self,at,d,count,g,s=1,p=0,mat='flint'):
        # A scattering of chips, biased toward the start, bouncing once.
        for j in range(count):
            a=u()**1.6
            f=s*u(.78,1.35)
            pos=np.clip(p+u(-.37,.37),-.9,.9)
            amp=g*u(.28,1)*(1-.74*a)
            bit=strike(mat,f,u(.25,.62))
            self.put(at+a*d,bit,amp,pos)
            if u()<.41: self.put(at+a*d+u(.017,.06),bit,.34*amp,pos)

    def fracture(self,at,d,rate,acc,g,p=0):
        # One raised arris catches on irregular grains of the road. The
        # faster it travels, the closer together these short releases get.
        local=np.random.default_rng(SEED+n(d))
        t=times(d)
        dt=0
        x=np.zeros_like(t)
        while dt<d:
            speed=1+(acc-1)*dt/d
            j=n(dt)
            z=t[:min(n(.022),len(t)-j)]
            f=local.uniform(890,1560)*speed**.19
            shape=np.sin(TAU*f*z)+.76*np.sin(TAU*f*1.78*z)+.47*np.sin(TAU*f*2.49*z)
            x[j:j+len(z)]+=shape*np.exp(-z/.0037)*local.uniform(.6,1.3)
            dt+=local.uniform(.84,1.16)/(rate*speed)
        if isinstance(p,tuple): p=envelope(t,p)
        self.put(at,x*window(t,.0004,.004),g,p)

    def stone(self,at,d,g,p=0,v=1,acc=1):
        # Interlocking edges break free in clusters as the pressure changes.
        t=times(d)
        speed=(v*.83,v,v*acc)
        track=strip(t,rock,speed)
        dust=strip(t,grit,speed,560)
        pulses=np.zeros(len(t))
        a=0
        while a<d:
            step=u(.013,.051)/(1+(acc-1)*a/d)
            j=n(a)
            l=min(n(step*1.55),len(t)-j)
            pulses[j:j+l]+=u(.42,1.24)*np.exp(-np.arange(l)/(step*.53*SR))
            a+=step
        drive=(.31+pulses)*window(t,.002,min(.042,d*.2))*envelope(t,[.82,1,.86,.7])
        if isinstance(p,tuple): p=envelope(t,p)
        self.put(at,(track+.43*dust)*drive,g,p)
        self.put(at,strip(t,mass,(.75,.65))*drive,.59*g,0)

    def taut(self,at,d,g,p=0,v=1,wood=False):
        # A loaded strap, or a flexing beam. Irregular stick / slip motion
        # excites the resonances of the fibres, separately from the rubbing.
        t=times(d)
        y=np.zeros_like(t)
        a=0
        while a<d:
            q=a/d
            step=(.009+.024*(1-q)**1.4)*u(.65,1.4)/v
            if wood: step*=1.75
            j=n(a)
            l=min(n(.046),len(t)-j)
            z=np.arange(l)/SR
            f=(337 if wood else 588)*v*(.76+.38*q)*u(.93,1.07)
            pulse=np.sin(TAU*f*z)+.67*np.sin(TAU*1.64*f*z)+.38*np.sin(TAU*2.85*f*z)
            y[j:j+l]+=pulse*np.exp(-z/(.012 if wood else .006))*u(.36,1.25)
            a+=step
        bed=strip(t,plank if wood else hide,(v*.92,v,v*.95,v*1.09),380)
        x=(.7*bed+.69*unit(y))*ripple(t,13,.56)*window(t,.008,d*.18)
        if isinstance(p,tuple): p=envelope(t,p)
        self.put(at,x*envelope(t,[.49,1,.74,.92,.47]),g,p)

    def fold(self,at,d,g,p=0,v=1):
        # Layers of heavy cloth have different weave densities.
        self.rub(at,d,wool,g,[.27,.62,1,.85,.38,.05],(.75*v,v,1.15*v,.79*v),p)
        self.rub(at+d*.09,d*.84,weave,g*.42,[.25,.95,.48,.89,.12],(v,1.11*v,v*.81),p,880)

    def lead(self,at,d,g,p=0,v=1,lift=False):
        # Shear between two dense layers, then a changing pocket of pressure.
        t=times(d)
        a=(.76,.83,1,1.17,1.31) if lift else (1.24,.93,.82,.69,.64)
        bend=np.array(a)*v
        y=strip(t,mass,bend)
        z=strip(t,seal,bend[::-1]*.84,410)
        curve=[.32,.59,.74,.91,1,.29] if lift else [.63,1,.81,.68,.37,.08]
        x=(y+.64*z)*envelope(t,curve)*window(t,.004,min(.035,.17*d))
        x*=ripple(t,26,.33)
        if isinstance(p,tuple): p=envelope(t,p)
        self.put(at,x,g,p)

# Closed Fourier periods, including the modulation and the width of the
# diffuse field. There is no duplicated crossfade at the loop seam.
def air(name,d):
    t=times(d)
    def drift(hz):
        f=np.arange(1,max(3,int(hz*d)+1))
        z=np.zeros(len(t)//2+1,complex)
        z[f]=rng.normal(size=len(f))+1j*rng.normal(size=len(f))
        return np.tanh(unit(np.fft.irfft(z)))
    out=np.zeros((len(t),2))
    def layer(bands,g,width,rate=.4,depth=.21,density=0):
        def field():
            return colour(t,bands,density=density)*(1+depth*drift(rate))
        mid=g*field()
        side=g*width*field()
        out[:,0]+=mid+side
        out[:,1]+=mid-side
    if name=='air-foundry':
        layer([(42,7,1),(79,6,.7),(127,12,.46),(204,16,.31)],1,.16)
        layer([(321,14,.74),(387,11,.71),(467,21,.54),(622,25,.36),(917,37,.15)],.79,.54)
        layer([(247,48,.68),(491,92,1),(843,106,.4)],.39,.47,.85,.17)
    elif name=='air-outside':
        layer([(116,36,.74),(207,45,1),(294,57,.6)],.74,.32,.32,.32)
        layer([(401,73,1),(623,97,.84),(874,132,.58),(1320,201,.26)],1,.76,.34,.3)
        layer([(336,22,.66),(521,33,.87),(711,41,.72)],.37,.62,.28,.42)
    elif name=='air-leadway':
        layer([(81,27,.81),(151,39,1),(218,52,.6)],1,.09,.5,.12)
        layer([(347,64,1),(458,69,.84),(655,102,.3)],.93,.18,.72,.13)
        layer([(206,41,1),(430,81,.81),(686,133,.42)],.21,.23,1.1,.21,270)
    elif name=='air-press':
        layer([(47,12,.92),(86,22,1),(168,42,.65),(236,51,.38)],1,.26)
        layer([(342,57,.87),(466,52,.74),(612,101,.63),(840,175,.22)],.85,.52,.47)
        layer([(105,9,1),(191,8,.81),(380,15,.76),(564,16,.51)],.26,.58,.5,.61,105)
    elif name=='air-porch':
        layer([(91,18,.78),(157,21,1),(252,28,.69)],.87,.18,.48)
        layer([(333,25,1),(408,32,.84),(547,41,.75),(795,76,.53),(1102,141,.21)],.83,.3)
        layer(plank,.34,.33,1.1,.48,154)
    else:
        layer(mass,.72,.24,.72,.31)
        layer([(155,49,.7),(384,87,1),(552,103,.9),(734,134,.4)],.75,.41,1.28,.47,317)
        for v in [.81,1,1.15]:
            layer([(c*v,w*v,g) for c,w,g in seal],.29,.45,3,.64,124)
    if name in ('air-press','air-porch','lead-runs'):
        out+=strain_field(name,t)
    return out

def strain_field(name,t):
    # Many contacts share each long, slow change of pressure. A local clock
    # keeps them irregular. Wrap every tail, including the decay of the wood.
    local=np.random.default_rng(SEED+len(name)+ord(name[-1]))
    flow=name=='lead-runs'
    close=name=='air-porch'
    rate=41 if flow else 15 if close else 8
    d=len(t)/SR
    sound=np.zeros((len(t),2))
    for _ in range(7):
        a=local.uniform(0,.1)
        centre=local.uniform(.86,1.15)*(1.08 if close else .84)
        count=local.integers(3,10) if flow else local.integers(2,5)
        offset=local.uniform(0,TAU)
        pan=local.uniform(-.62,.62)
        while a<d:
            load=.5+.5*np.cos(TAU*count*a/d+offset)
            speed=centre*(1+.17*load)*local.uniform(.92,1.08)
            z=times(.083 if flow else .187)
            w=z+.006*(1-np.exp(-z/.016)) if flow else z
            x=np.zeros_like(z)
            modes_here=((185,.014),(463,.011),(784,.008)) if flow else ((151,.039),(378,.027),(591,.019))
            for f,tau in modes_here:
                x+=np.exp(-z/tau)*np.sin(TAU*speed*f*w+local.uniform(0,TAU))
            x*=window(z,.003,.009)*local.uniform(.44,1)*(.22+.78*load)
            indices=(n(a)+np.arange(len(z)))%len(t)
            sound[indices,0]+=x*(1-pan)
            sound[indices,1]+=x*(1+pan)
            a+=local.uniform(.63,1.37)/(rate*(.71+.64*load))
    return unit(sound)*(.46 if flow else .25 if close else .19)

def foundry():
    for name,level in [('air-foundry',-34),('air-outside',-35),('air-leadway',-35),
                       ('lead-runs',-31.5),('air-press',-33),('air-porch',-34)]:
        save(name,air(name,8 if name=='lead-runs' else 12),level,loop=True)

    for i,(v,lag) in enumerate([(1,.088),(.87,.125),(1.11,.075),(.94,.102)],1):
        a=Scene(1.6)
        a.hit(0,'skin',.69,v*1.09)
        a.lead(0,.19,.54,0,v)
        a.hit(lag,'lead',1.04,v*.87)
        a.rub(lag,.35,mass,.31,[.85,1,.29,.08,0],(v,.68*v,.66*v))
        a.hit(lag+.057,'skin',.34,v*.95,.13)
        save('lead-drips'+str(i),a.x,-28.4,'well')
    for i,(v,lag) in enumerate([(1,.204),(.9,.231),(1.08,.185)],1):
        a=Scene(.45)
        a.hit(0,'sole',.75,.79*v)
        a.lead(0,lag,.89,0,v)
        a.hit(.042,'lead',.61,.76*v)
        a.lead(lag,.42-lag,.87,.08,v*1.12,True)
        a.hit(.373+u(-.02,.01),'skin',.73,1.41*v)
        save('lead-step'+str(i),a.x,-25.2,'near')
    a=Scene(.9)
    for p,at in [(-.68,0),(.61,.074)]:
        a.lead(at,.66,.73,(p,p*.4,0),.83,True)
    a.taut(.26,.43,.28,0,.86)
    for at,v in [(.52,1.06),(.642,.96),(.702,.67)]:
        a.hit(at,'skin',.7,v)
    a.hit(.717,'lead',1.31,.8)
    save('lead-clings',a.x,-22.6,'near')
    for i,v in enumerate([1.04,.91],1):
        a=Scene(.9)
        a.hit(0,'flint',.78,1.04*v,-.1,.59)
        a.chip(0,.16,15,.52,1.18*v)
        a.rub(.012,.162,grit,.27,[.56,1,.71,.31],(1.24,.84),(-.39,.35),220)
        for at,p in [(.238+u(0,.04),-.35),(.447+u(-.04,.04),.36)]:
            a.hit(at,'lead',1.38,v*u(.81,1.01),p)
            a.hit(at+.015,'block',.48,v,p,.69)
            a.chip(at,.29,6,.46,v,p,'lead')
        save('lead-cracks'+str(i),a.x,-22.8,'shaft')

    a=Scene(3)
    a.rub(0,3,metal,.63,[.05,.18,.27,.38,.51,.71,1],(.99,.95,.84,.69),0,252)
    a.taut(.27,2.73,.23,(.18,0),.58,True)
    for i in range(6):
        at=i*.5
        p=.12*(-1)**i
        v=1.29-.117*i
        # One pawl strikes six different links. It stays recognisable as
        # the effective mass behind the point of contact grows.
        link=strike('iron',v,.87)
        if i==0: pawl=link
        resampled=np.interp(np.arange(len(pawl))*v/1.29,np.arange(len(pawl)),pawl)
        a.put(at,(.86*resampled+.38*link)*window(times(len(link)/SR),.0002,.09),2.14+.06*i,p)
        a.hit(at+.008+i*.001,'pin',.78,v,-p)
        a.hit(at+.005,'block',.55+.18*i,v*.82,0,1.26)
        a.rub(at,.29,metal,.29+i*.04,[.85,1,.51,.1],(v,.74*v),p,200)
    # Match the low part of each catch to the increasing suspended load.
    for i,part in enumerate(np.split(a.x,6)):
        t=times(.5)
        bass=np.stack([filt(x,low=265) for x in part.T],axis=1)
        weight=.69*db(1.40*i)/rms(bass[:n(.055)])
        part+=bass*(weight-1)*window(t,.001,.411)[:,None]
        part*=(1+.48*ease((.019-t)/.01))[:,None]
    save('bucket-pull',a.x,-21,'shaft')
    a=Scene(1.8)
    a.hit(0,'lead',3.44,1.03,0,1.59)
    a.hit(.006,'block',2.15,.92,-.11,1.66)
    a.hit(.017,'skin',1.17,1.23,.17,1.6)
    a.rub(0,1.38,mass,1.76,[1,.84,.68,.53,.37,.23,.11,.03,0],(1.2,1,.82,.68))
    for p in [-.58,.58]:
        a.lead(.012,.87,1.13,p,1.18)
    for i in range(12):
        a.hit(.041+.046*i,'lead',.68-.047*i,u(.74,1.2),u(-.65,.65),1.32)
    save('bucket-pours',a.x,-15,'shaft')
    a=Scene(1.4)
    a.lead(0,1.24,.76,0,.87,True)
    for i,at in enumerate([0,.287,.519,.713,.872,.996,1.09,1.157,1.201]):
        a.hit(at,'skin',.76+i*.064,.68+.082*i,(-1)**i*(.51-.06*i),1.36-i*.1)
        a.lead(at,.18-i*.012,.57,0,.86+i*.055,True)
    a.hit(1.25,'pin',.71,.93,0,.47)
    a.hit(1.26,'lead',1.18,.84,0,.52)
    save('bucket-sets',a.x,-20,'near')
    a=Scene(1.2)
    for at,g,p in [(0,1.8,-.18),(.154,1.27,.23)]:
        a.hit(at,'flint',g,1,p,1.08)
        a.hit(at+.003,'block',g,.97,p)
        a.chip(at,.11,9,.59,1.12,p)
    a.chip(.241,.53,22,.78,.94,0,'lead')
    for at in [.25,.328,.437,.59,.683]:
        a.hit(at,'lead',u(.61,1.17),u(.67,1.13),u(-.52,.52))
    a.fold(.735,.433,.38,-.1)
    a.hit(.938,'sole',.38,.81)
    save('cast-breaks',a.x,-16.7,'shaft')
    shelves()
    a=Scene(.8)
    a.rub(0,.709,rock,.44,[.28,.55,.88,1,.78,.2],(.7,.9,1.26),(-.66,.61),383)
    for j in range(53):
        q=u()
        a.hit(.675*q,'lead',(.19+.3*q)*u(.5,1.32),u(1.4,2.56),q*1.2-.6,u(.32,.57))
    a.hit(.684,'lead',1.04,1.24,.58,.69)
    save('coins-swept',a.x,-23,'near')

def shelves():
    # The dog leaves a collar fastening, the road a short roll of grit.
    # Use the very same strikes in the worn casting, and the same die for all bars.
    starts=[0,.374,.927,1.307,1.948,2.596]
    a=Scene(3.2)
    b=Scene(3.2)
    die=strike('lead',.97,1.18)
    for j,at in enumerate(starts):
        b.put(at,die)
        a.hit(at,'lead',.75,[1.22,1.01,1.11,1.37,.88,.76][j],.06*(j-2.5))
    a.hit(0,'pin',.62,1.01,-.21)
    a.hit(.069,'lead',.61,1.42,-.19)
    a.hit(.391,'pin',.41,.79,.14)
    a.hit(.455,'pin',.23,1.31,.16)
    a.hit(.927,'china',.39,.86,0,.58)
    a.hit(.952,'lead',.53,1.17)
    a.taut(1.31,.146,.23,.13,1.22)
    a.hit(1.395,'pin',.4,1.24,.13,.72)
    a.hit(1.95,'wood',.56,.91,-.17,.72)
    a.rub(1.953,.27,plank,.3,[1,.78,.84,.24],(.98,.76),(-.18,.06),203)
    a.stone(2.602,.331,.28,(-.2,.28),.78)
    a.hit(2.805,'lead',.31,.76,.21)
    save('shelf-1',a.x,-27,'shaft')
    worn=np.stack([filt(x,low=1160) for x in a.x.T],axis=1)
    save('shelf-3',.52*worn+.48*b.x,-27,'shaft')
    save('shelf-5',b.x,-27,'shaft')

def pan():
    for i,v in enumerate([.85,1,.77],1):
        a=Scene(3)
        a.rub(0,2.94,plank,.72,[.39,.58,.81,.9,1,.92,.67,.3,0],(v,v*1.11,v*.84,v*.79),0,185,.005)
        a.taut(.053,2.75,.48,u(-.2,.2),v,True)
        a.rub(0,2.91,mass,.43,[.23,.68,.87,.75,.51,.2,0],(.71,.57),0,0,.004)
        save('press-far'+str(i),a.x,-29.5,'below')
    a=Scene(1.6)
    a.hit(0,'wood',.87,1.07,-.08,1.56)
    a.hit(.005,'china',.77,1.27,.08,1.29)
    a.hit(.074,'china',.25,1.3,.08,.84)
    a.rub(.074,.234,plank,.14,[.81,1,.3],(.87,.64))
    save('below-lives1',a.x,-28,'below')
    a=Scene(1.6)
    a.hit(0,'wood',.62,.85)
    a.rub(.008,.874,plank,.57,[.51,1,.43,.9,.26],(.7,1.16,1,.83),(-.17,.26),181)
    a.taut(.14,.66,.31,.12,1.27,True)
    a.hit(.845,'wood',.93,.93,.25)
    a.hit(.891,'wood',.54,.93,-.12)
    save('below-lives2',a.x,-28,'below')
    a=Scene(1.6)
    a.hit(0,'pin',.64,.81)
    a.rub(0,.679,metal,.21,[.31,.87,.63,1,.29],(.87,1.23),0,236)
    for at in [.088,.211,.308,.386,.451,.517,.601]:
        a.hit(at,'pin',u(.26,.48),.89,.08,.57)
    a.hit(.651,'china',.39,1.11,0,1.36)
    a.hit(.66,'wood',.61,1.29,0,.59)
    save('below-lives3',a.x,-28,'below')
    a=Scene(2.6)
    a.hit(0,'block',.59,.8)
    for p,v in [(-.48,.75),(.49,.89)]:
        a.stone(0,2.24,.58,p,v,.82)
        a.rub(.01,2.27,grit,.14,[.41,.72,1,.71,.92,.33],(.82,.73),p,211)
    a.rub(0,2.47,mass,.71,[.18,.86,.92,.93,.96,.81,.08],(.81,.65))
    a.hit(2.231,'block',.77,.73,0,1.31)
    save('street-sinks',a.x,-20.4,'street')

def paving():
    a=Scene(.8)
    for t in [0,.4]:
        a.hit(t,'block',1,.86)
        a.stone(t,.227,1,0,.96)
        a.rub(t,.4,grit,.36,[.74,.84,.63,.42,.28],(.86,.77),(-.2,.17),293)
    a.stone(.61,.207,.98,0,.93,1.18)
    a.fracture(.031,.34,45,.54,.27,(-.32,.25))
    a.fracture(.404,.36,45,.54,.28,(.25,-.32))
    warn('pave-trembles',a,[(0,2),(.031,2),(.086,-4),(.16,-2),(.31,-5),(.37,-3),
                            (.4,2.7),(.45,2.7),(.57,-3),(.635,-1),(.76,7),(.8,9)])
    a=Scene(1)
    a.hit(0,'block',1.84,.81,0,1.5)
    a.stone(0,.48,1.05,0,1.32,.68)
    a.chip(.024,.68,32,.62,1.01)
    a.rub(.04,.8,grit,.41,[1,.59,.38,.25,.11],(1.29,.77),(-.46,.47),461)
    save('pave-heaves',a.x,-19.1,'street')
    a=Scene(1.6)
    for at,g,d in [(0,1,.44),(.513,.72,.32),(.964,.46,.24)]:
        a.stone(at,d,g,0,.84)
        a.hit(at,'block',g,.88)
        a.hit(at+d*.82,'block',g*.79,.71)
    a.hit(1.313,'block',.71,.72)
    save('pave-pinned',a.x,-22.8,'street')
    a=Scene(1.2)
    a.stone(0,.943,.88,(-.16,.13),.72,1.36)
    a.rub(0,1.216,rock,.31,[.64,.92,.78,.82,.54,.92],(.85,.95,.72,.86),0,310)
    a.chip(.68,.26,9,.32,.76)
    a.taut(.837,.2,.24,0,.73,True)
    a.rub(.981,.24,mass,.96,[.29,.79,1,1],(.73,1.49))
    a.rub(1,.225,grit,.51,[.09,.57,1],(.71,1.29),(.08,-.08),711)
    warn('pave-raises',a,[(0,1),(.06,0),(.195,-4),(.324,2),(.467,-3),(.637,1),(.836,3),
                          (.889,1),(.91,-4.5),(.994,-4.5),(1.056,-1),(1.162,7),(1.2,9)])
    a=Scene(1.1)
    a.hit(0,'block',2.04,.88,0,1.83)
    a.hit(.003,'flint',1.05,.7,0,1.57)
    a.hit(.008,'block',1.3,1.24,.16,1.22)
    for p in [-.58,.58]:
        a.rub(0,.326,rock,1.08,[1,.69,.47,.24,.04],(1.12,.86,.69),p,0,.001)
    a.rub(0,.59,mass,1.19,[1,.72,.49,.22,.07,0],(1.28,.71,.52),0,0,.002)
    save('pave-slams',a.x,-15,'street')
    a=Scene(.75)
    a.stone(0,.778,.91,(-.56,-.32,.09,.62),.94,1.53)
    a.rub(0,.775,grit,.46,[.51,.69,1],(.87,1,1.43),(-.57,.54),723)
    a.fracture(0,.759,11,6,1.06,(-.51,-.09,.59))
    warn('pave-turns',a,[(0,1),(.055,0),(.167,-5),(.247,1),(.319,-4),(.411,2),(.475,-3),
                         (.54,3),(.598,-2),(.635,4),(.675,0),(.724,7),(.75,9)])
    a=Scene(.6)
    a.hit(0,'flint',1.51,.86,-.15,1.42)
    a.hit(.004,'block',1.26,1.22)
    a.stone(0,.213,.86,(-.4,.46),1.41,.72)
    a.chip(.045,.27,9,.26,1.13,.33)
    save('pave-edge',a.x,-21,'street')
    a=Scene(.9)
    a.stone(0,.613,.59,0,.86,.81)
    a.rub(0,.681,mass,.37,[.38,.77,.96,1,.18],(.84,.71))
    a.hit(.619,'block',1.32,1.02)
    a.hit(.636,'flint',.53,.72,0,.63)
    save('pave-lies',a.x,-24,'street')
    for i,v in enumerate([.94,1.09],1):
        a=Scene(.5)
        a.hit(0,'sole',1,.82*v)
        a.hit(.037,'block',.66,.76*v)
        a.stone(.09*v,.24,.46,.12,v)
        a.hit(.26*v,'block',.44,1.03*v)
        save('pave-walks'+str(i),a.x,-25,'street')
    a=Scene(1.8)
    a.stone(0,1.21,.58,(.31,.15,0),.82,.77)
    a.hit(.357,'block',.73,.91)
    a.rub(.46,.88,mass,.66,[.19,.47,.87,1],(.91,.62))
    a.hit(1.24,'block',1.71,.72,0,1.54)
    a.hit(1.277,'block',.93,1.07)
    a.chip(1.273,.36,11,.29,.81)
    save('pave-dies',a.x,-19.8,'street')

def turns():
    a=Scene(.8)
    a.fold(0,.308,.66,-.14,1.09)
    a.taut(0,.294,.78,.18,1.24)
    a.hit(.1,'sole',1.35,1.18)
    a.hit(.106,'pin',.82,1.06)
    a.fold(.158,.675,.86,(.2,0),.91)
    for at in [.288,.505,.658]:
        a.hit(at,'sole',1.26,1.06)
        a.fold(at,.18,.51,.16)
    warn('turn-hitches',a,[(0,1),(.062,-3),(.1,4),(.124,4),(.214,-5),(.293,2),(.409,-4),
                           (.507,3),(.59,-3),(.659,4),(.694,1),(.774,8),(.8,9)])
    a=Scene(.6)
    a.hit(0,'cloth',1.64,.98,0,1.23)
    a.hit(.006,'sole',.99,.84)
    a.fold(0,.26,.64,.08)
    a.hit(.103,'cloth',1.24,1.07,.16)
    a.hit(.138,'sole',.42,1.06)
    save('turn-bumps',a.x,-21.4,'street')
    a=Scene(.9)
    a.rub(0,.94,wool,.87,[.84,.65,.73,.95,1,1],(.84,1,1.39),(-.47,.51,-.61,.62,-.45))
    a.rub(0,.935,weave,.51,[.56,.87,.5,.92,.47,1],(.81,.91,1.13),(-.31,.58,-.43,.46,-.49),913)
    for at,p in [(0,-.22),(.076,.19)]:
        a.rub(at,.237,hide,.37,[.67,1,.34],(.78,1.16),p,315)
    # The lifted hems move back and forth across the listener. Leave the
    # centre intact in a mono sum, with the circular motion in the sides.
    t=times(a.d)
    sweep=.88*np.sin(TAU*(1.16*t+1.56*t*t)-1.29)
    mid=a.x.mean(axis=1)
    a.x[:,0]=.57*a.x[:,0]+.43*mid*(1-sweep)
    a.x[:,1]=.57*a.x[:,1]+.43*mid*(1+sweep)
    warn('turn-lifts',a,[(0,1),(.09,-1),(.208,-5),(.361,2),(.49,-4),(.61,3),(.703,-2),
                         (.77,4),(.815,1),(.873,7),(.9,9)])
    a=Scene(.7)
    a.rub(0,.61,wool,.94,[.39,1,.78,.51,.25,.08],(1.26,1,.68),(-.64,-.04,.55,.71))
    a.hit(.096,'sole',1.57,.87,-.21,1.21)
    a.hit(.185,'sole',1.04,.79,.23)
    a.fold(.153,.481,.39,.51,.75)
    save('turn-sweeps',a.x,-21,'street')
    a=Scene(3)
    a.fold(0,.52,.49,0,.89)
    a.hit(.36,'cloth',.87,.82)
    a.hit(.443,'sole',.55,.86)
    a.taut(.501,.383,.28,.16,.83)
    a.fold(.71,.49,.29,.12)
    for at,p in [(1,-.16),(1.055,.07),(1.29,.24),(1.56,.03),(1.78,-.27)]:
        a.hit(at,'sole',.77 if at<1.1 else .59,u(.96,1.18),p)
        a.fold(at,.209,.19,p)
    a.fold(1.86,.47,.42,-.23,.81)
    a.hit(2.112,'cloth',.66,.91,-.19)
    a.hit(2.3,'sole',.86,.97)
    a.taut(2.306,.57,.33,(.28,0),1.06)
    a.fold(2.295,.704,.56,(-.3,0),.96)
    a.hit(2.889,'cloth',.74,1.13,0,.69)
    save('turn-changes',a.x,-23,'street')
    a=Scene(.9)
    a.taut(0,.548,.92,0,.72)
    a.rub(0,.927,hide,.49,[.73,.97,.58,.27,.11],(1,.81,.63),0,317)
    a.hit(.439,'cloth',.82,.84)
    for p in [-.39,.39]:
        a.rub(.427,.51,wool,.83,[.23,.47,.74,1],(1.04,.89,.71),p)
    warn('turn-sags',a,[(0,1),(.083,-1),(.244,-5),(.398,2),(.458,3),(.55,-5),(.603,-4),
                        (.716,1),(.851,7),(.9,9)])
    a=Scene(.9)
    a.hit(0,'cloth',2.25,.83,-.22,1.61)
    a.hit(.003,'cloth',1.87,1.11,.25,1.39)
    a.hit(.004,'block',1.11,.88)
    a.rub(0,.48,wool,.91,[1,.81,.44,.16,.07,0],(.93,.69),0,0,.002)
    save('turn-lands',a.x,-18.9,'street')
    for i,v in enumerate([1.06,.92,.99],1):
        a=Scene(.6)
        a.hit(0,'sole',1,.88*v)
        a.hit(.042*v,'cloth',.68,.93*v)
        a.fold(.018,.327,.32,-.08,v)
        a.rub(.236*v,.236,rock,.21,[.32,1,.48,.12],(.98,.74),.17,303)
        a.hit(.258*v,'sole',.27,1.29*v,.14,.7)
        save('turn-walks'+str(i),a.x,-25.4,'street')
    for i,v in enumerate([1.06,.92],1):
        a=Scene(1.6)
        a.fold(0,.48,.48,.13,v)
        a.taut(.07,.39,.34,-.12,v)
        a.hit(.294*v,'cloth',.79,v)
        a.fold(.513*v,.91,.46,(-.46,.37),v*.91)
        a.fold(.877,.59,.29,(.31,-.27),v)
        save('turn-near'+str(i),a.x,-27,'near')
    a=Scene(2.2)
    a.fold(0,.7,.47,0,.94)
    a.hit(.332,'cloth',1.11,.83,-.16)
    a.hit(.491,'sole',.78,.78,.16)
    a.taut(.486,.51,.24,0,.92)
    for at,p,v in [(.78,-.37,.94),(1.204,.37,.81)]:
        a.fold(at,.854,.47,(0,p),v)
        a.hit(at+.419,'cloth',.93,v,p,1.48)
        a.hit(at+.518,'sole',.36,v,p)
    save('turn-dies',a.x,-21.5,'street')

def sunk():
    for i,v in enumerate([.93,1.05,.86],1):
        a=Scene(1.2)
        a.rub(0,1.15,mass,.56,[.24,.43,.65,.68,.93,.47,.11],(.61,.74,.95),0,119)
        for at,g in [(0,.31),(.22*v,.49),(.49*v,.73)]:
            a.lead(at,.58,g,(-.21,.12),v,True)
        a.hit(.88*v,'skin',.52,v)
        save('sunk-moves'+str(i),a.x,-24.7,'street')
    a=Scene(.6)
    a.rub(0,.622,seal,.58,[.61,.68,.79,.84,1],(.72,.91,1.24),0,280)
    a.lead(0,.643,.62,0,1.11,True)
    pts=[]
    # Five fingers on each hand. The two arcs meet at the ankle.
    for i,at in enumerate([0,.102,.193,.273,.344,.406,.46,.506,.544,.575]):
        p=(-1)**i*(.43-.037*i)
        a.hit(at,'skin',1.53,1.17+.12*(i%5),p,.63)
        a.hit(at+.002,'pin',.46,.86,p,.38)
        height=2+.24*i-1.35*np.sin(np.pi*i/9)
        pts.extend([(at,height),(at+.008,height),(at+.021,height-7)])
    warn('sunk-rises',a,pts[:-2]+[(.594,9),(.6,9)])
    a=Scene(.5)
    for at,p in [(0,-.31),(.015,.31)]:
        a.hit(at,'skin',1.32,.92,p,1.22)
        a.hit(at+.004,'lead',1.08,1.14,p)
        a.lead(at,.281,.56,p,1.17)
    a.hit(.141,'skin',.44,.72)
    save('sunk-grabs',a.x,-21.2,'near')
    a=Scene(.8)
    a.lead(0,.651,.78,0,1.03)
    a.rub(.066,.601,seal,.61,[.42,.63,.69,.92,1],(1.28,.98,.69))
    a.hit(.594,'lead',1.13,.81)
    a.hit(.639,'skin',.61,.87)
    save('sunk-pulls',a.x,-23,'near')
    a=Scene(1.4)
    a.lead(0,.74,.68,(0,.29),.89,True)
    a.hit(.702,'skin',.87,1.25,.28)
    a.hit(.9,'lead',1.51,.84,.29)
    a.hit(.908,'block',.97,1.06,.33)
    a.lead(.92,.241,.51,.31,.91)
    a.hit(1.139,'skin',.51,.99,.4)
    a.hit(1.227,'lead',.38,1.28,.25)
    save('sunk-hauled',a.x,-20.4,'street')
    a=Scene(1.3)
    for at,p in [(0,-.28),(.131,.28)]:
        a.hit(at,'skin',.92,1.1,p)
        a.lead(at,.52,.51,p,.94,True)
    a.lead(.448,.777,.78,0,.89)
    a.hit(.742,'lead',.82,.74)
    save('sunk-dies',a.x,-22.5,'street')

# First returns, then a diffuse tail. The well answers down its length,
# the paving transmits a smaller, low-passed room. No external responses.
rooms={
 'well':(.39,1.48,1650,[.031,.052,.111,.178,.267,.391]),
 'shaft':(.27,.97,2190,[.019,.037,.079,.124,.173]),
 'below':(.34,.89,1080,[.012,.019,.046,.081]),
 'street':(.21,.66,2460,[.014,.026,.055,.091]),
 'near':(.117,.29,1900,[.008,.017,.029,.041])}
responses={}
def room(x,key):
    gain,rt,cut,taps=rooms[key]
    if key=='below':
        x=np.stack([filt(y,52,1450,2) for y in x.T],axis=1)
    dry=x.mean(axis=1)
    if key not in responses:
        hs=[]
        t=times(rt)
        for side in range(2):
            h=rng.normal(size=len(t))*np.exp(-6.91*t/rt)*ease((t-taps[0])/.033)
            h/=np.linalg.norm(h)
            for k,at in enumerate(taps):
                h[n(at*u(.92,1.08))]+=(-1)**(side+k)*.67*.85**k
            hs.append(filt(h,65,cut))
        responses[key]=hs
    size=1<<(len(dry)+n(rt)).bit_length()
    source=np.fft.rfft(dry,size)
    wet=np.stack([np.fft.irfft(source*np.fft.rfft(h,size),size)[:len(dry)] for h in responses[key]],axis=1)
    return x+wet*gain*rms(x)/rms(wet)

# BS.1770 K weighting at 44.1 kHz. Compute integrated level from overlapping
# 400 ms blocks, with both the absolute and the relative gate.
def loudness(x):
    size=1<<(len(x)+1024).bit_length()
    z=np.exp(-1j*TAU*np.arange(size//2+1)/size)
    h=(1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.712595428073*z*z)
    h*=(1-2*z+z*z)/(1-1.98916967363*z+.989199035787*z*z)
    y=np.fft.irfft(np.fft.rfft(x.T,size)*h,size)[:,:len(x)]
    power=np.cumsum(np.r_[0,np.sum(y*y,axis=0)])[::n(.1)]
    e=(power[4:]-power[:-4])/n(.4)
    e=e[e>10**(-6.9309)]
    return -.691+10*np.log10(np.mean(e[e>np.mean(e)*.1]))

def saturate(x):
    k=.54
    return np.sign(x)*(np.minimum(abs(x),k)+.236*np.tanh(np.maximum(0,abs(x)-k)/.236))

def master(x,target):
    y=x*db(target-loudness(x))
    for i in range(4):
        if np.max(np.abs(y))<.54: break
        z=saturate(y)
        err=target-loudness(z)
        if abs(err)<.06: return z
        y*=db(err)
    return saturate(y)

def warn(name,a,points):
    # Control the centre image as heard through a small loudspeaker.
    # The local detector leaves grain and the individual contacts intact.
    t=times(a.d)
    x=room(a.x,'near')
    ph=filt(x.mean(axis=1),300)
    level=np.sqrt(smooth(smooth(ph*ph,.027),.013)+.0001)
    dyn=line(t,points)
    y=x*(db(dyn)/level)[:,None]
    # Preserve the low contact in the centre without letting it mask the
    # fast changes of texture above it.
    y-=.24*np.stack([filt(ch,low=246) for ch in y.T],axis=1)
    y*=window(t,.00042,.0014)[:,None]
    left=a.d-t
    if name!='sunk-rises':
        # Shape the last grain into the cut. Shorter time constants here
        # keep a single scratch from masking the approach of the strike.
        pressure=filt(y.mean(axis=1),300)
        fine=np.sqrt(smooth(pressure**2,.012)+.001)
        coarse=np.sqrt(smooth(pressure**2,.048)+.001)
        y*=((coarse/fine)**(.67*ease((.144-left)/.087)))[:,None]
    # Keep the distinguishing accent on each tell clear of the weave
    # and grit. The times mark the crest and trough of one action.
    beats={
        'pave-trembles':(.411,.325),'pave-raises':(.830,.930),
        'pave-turns':(.247,.168),'turn-hitches':(.101,.212),
        'turn-lifts':(.360,.211),'turn-sags':(.444,.240),
        'sunk-rises':(.102,.018)}
    crest,trough=beats[name]
    span=.035
    center=crest+span/2
    at=trough+span/2
    phone=filt(y.mean(axis=1),300,order=6)
    measured=20*np.log10(rms(phone[n(crest):n(crest+span)])/rms(phone[n(trough):n(trough+span)]))
    diff=np.clip(7.45-measured,-3.5,3.5)
    bump=lambda k:ease((.051-abs(t-k))/.035)
    y*=db(.5*diff*(bump(center)-bump(at)))[:,None]
    # Leave a last short crest just before the sub-2 ms release.
    y*=db(2.25*ease((.024-left)/.019))[:,None]
    for _ in range(4):
        mono=y.mean(axis=1)
        f=np.fft.rfftfreq(len(t),1/SR)
        band=np.fft.irfft(np.fft.rfft(mono)*(f>=300),len(t))
        start=rms(band[:n(.1)])
        gain=7.47-20*np.log10(rms(band[-n(.1):])/start)
        tip=8.93-20*np.log10(rms(band[-n(.032):])/start)
        y*=db(line(left,[(0,tip),(.026,tip),(.055,1.35*gain-.35*tip),
                         (.104,1.35*gain-.35*tip),(.173,0)]))[:,None]
    y*=db(-24.55)/start
    # Match the opening force across all seven warnings.
    phone=np.stack([filt(ch,300,order=2) for ch in y.T],axis=1)
    trim=np.clip(-21.2-loudness(phone),-1.24,.35)
    save(name,y,loudness(y)+trim,warning=True)

files=[]
def save(name,x,target,space=None,loop=False,warning=False):
    if space: x=room(x,space)
    if not loop and not warning:
        t=np.arange(len(x))/SR
        x=x*window(t,.00042,.026)[:,None]
        # The first compression front precedes the dead mass behind it.
        front={'bucket-pours':.035,'turn-lands':.012,'pave-slams':.013,'pave-edge':.012}
        if name in front:
            x*=(1+.47*ease((front[name]*1.6-t)/front[name]))[:,None]
    y=master(x,target)
    # Independent triangular dither at the conversion to signed PCM.
    dither=rng.random(y.shape)-rng.random(y.shape)
    pcm=np.rint(y*32768+dither).astype('<i2')
    if not loop: pcm[[0,-1]]=0
    with wave.open(str(folder/(name+'.wav')),'wb') as h:
        h.setparams((2,2,SR,0,'NONE','not compressed'))
        h.writeframes(pcm.tobytes())
    files.append(name)

if __name__=='__main__':
    start=time.perf_counter()
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'out')
    folder.mkdir(parents=True,exist_ok=True)
    foundry()
    pan()
    paving()
    turns()
    sunk()
    (folder/'music.json').write_text('{}\n',encoding='utf-8')
    print('Rendered %d effects in %.2f s' % (len(files),time.perf_counter()-start))
