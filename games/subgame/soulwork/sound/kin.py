#!/opt/homebrew/bin/python3
"""Lighter Than the Dead / The Dropfields. Render with Python and NumPy alone."""
import json
import math
import sys
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = math.tau
rng = np.random.default_rng(741219)
u = rng.uniform
out = Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
BPM, METER, BARS = 70, 7, 8
BEAT = 60 / BPM
SECONDS = BEAT * METER * BARS
N = lambda seconds: round(seconds * SR)
db = lambda d: 10 ** (d / 20)
rms = lambda x: np.sqrt(np.mean(x*x)+1e-24)
unit = lambda x: x / rms(x)
def ramp(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)

def clock(d):
    return np.arange(N(d)) / SR

def shape(t, *values):
    return np.interp(t, *np.array(values).reshape(-1,2).T)

def wander(t, speed):
    p = np.arange(0, t[-1] + 2/speed, 1/speed)
    return np.interp(t, p, rng.standard_normal(len(p)))

class Stage:
    def __init__(self, d, loop=False):
        self.d, self.loop = d, loop
        self.x = np.zeros((N(d),2))

    def add(self, at, signal, gain=1, pan=0):
        # Equal power, with a common centre even in the fastest passes.
        start = N(at)
        if self.loop:
            start %= len(self.x)
        l = max(0,-start)
        h = min(len(signal),len(self.x)-start)
        if h > l:
            a = signal[l:h]*gain
            p = pan if np.isscalar(pan) else pan[l:h]
            if a.ndim == 2:
                self.x[start+l:start+h] += a
            else:
                self.x[start+l:start+h,0] += a*np.sqrt(1-p)
                self.x[start+l:start+h,1] += a*np.sqrt(1+p)
        if self.loop and h < len(signal):
            self.add(0, signal[h:], gain, pan if np.isscalar(pan) else pan[h:])

# Impulse responses. Each entry is frequency, displacement, decay time
# to 1/e. The short, irregular high modes are the contact surface.
bodies = {
'panel': [(82,.72,.081),(139,1,.064),(211,.74,.058),(327,.8,.042),(457,.61,.034),(735,.53,.031),(932,.29,.023),(1370,.48,.015),(2160,.25,.011),(3810,.2,.007)],
'post': [(135,.8,.051),(264,.85,.04),(389,1,.036),(632,.62,.034),(954,.7,.023),(1468,.52,.021),(1870,.33,.013),(2800,.21,.017),(4960,.18,.007)],
'floor': [(61,1,.103),(97,.86,.071),(146,.87,.072),(206,.56,.046),(288,.47,.053),(423,.61,.036),(641,.51,.03),(873,.28,.016),(1220,.28,.014),(1910,.19,.015)],
'table': [(121,.69,.071),(192,1,.051),(292,.66,.063),(416,.73,.042),(551,.56,.044),(769,.44,.03),(1174,.38,.021),(1547,.31,.021),(2201,.24,.011),(3249,.18,.009)],
'knuckle': [(237,.65,.034),(372,1,.032),(509,.81,.021),(840,.77,.023),(1130,.41,.012),(1725,.33,.009),(2392,.22,.008)],
'palm': [(94,.53,.033),(181,.71,.032),(325,.72,.021),(573,.68,.013),(960,.65,.01),(1350,.55,.008),(2050,.56,.005),(3250,.28,.004)],
'boot': [(83,.81,.055),(142,1,.051),(207,.88,.033),(351,.72,.029),(525,.43,.019),(827,.39,.012),(1315,.19,.007)],
'cup': [(298,.81,.032),(568,.5,.024),(886,.46,.035),(1335,1,.089),(1461,.46,.063),(2390,.43,.046),(3330,.22,.037),(4964,.18,.018)],
'ring': [(509,.65,.021),(831,.67,.018),(1270,.49,.019),(2165,1,.054),(2271,.35,.042),(3515,.54,.033),(5509,.24,.022)],
'tin': [(352,.81,.05),(574,1,.109),(590,.46,.091),(1076,.49,.064),(1635,.68,.092),(2590,.53,.042),(3650,.33,.037),(4713,.22,.027)],
'hanger': [(461,.63,.023),(759,.54,.032),(1090,1,.034),(1617,.88,.03),(2210,.44,.052),(3366,.33,.032),(4520,.19,.037)],
'button': [(732,.74,.012),(1236,1,.017),(1860,.78,.012),(2924,.65,.012),(3834,.38,.009),(5801,.36,.006)],
'beam': [(39,1,.19),(56,.91,.176),(74,.61,.149),(109,.76,.12),(154,.7,.086),(212,.6,.071),(326,.59,.064),(452,.44,.047),(617,.43,.043),(883,.32,.028),(1132,.33,.025),(1841,.18,.016)]
}
def fftsize(n):
    return 1 << int(n-1).bit_length()

@lru_cache(200)
def filt(n, f, width):
    freq = np.arange(n//2+1)*(SR/n)
    # A soft band with width in octaves.
    return np.exp(-.5*(np.log2(np.maximum(1,freq)/f)/width)**2) * ramp((16000-freq)/5000)

def band(t,f,w=.72):
    n = fftsize(len(t))
    a = np.fft.rfft(rng.standard_normal(n))
    return unit(np.fft.irfft(a*filt(n,round(f),w))[:len(t)])

def hit(s,at,k='post',g=1,p=0,q=1,life=1,hard=1):
    modes = bodies[k]
    t = clock(max(.035, modes[0][2]*life*5.7, max(m[2] for m in modes)*life*5.2))
    x = np.zeros_like(t)
    for f,a,z in modes:
        f *= q*u(.985,1.015)
        if f>12600:
            continue
        z *= life*u(.89,1.11)
        tt=t[:N(6*z)]
        amp = a*u(.76,1.21)*hard**min(1.45,f/1200)
        # A yielding surface briefly detunes under the initial pressure.
        x[:len(tt)] += amp*np.sin((TAU*f)*tt*(1+.019*np.exp(-tt/.009))+u(-1.2,1.2))*np.exp(-tt/z)
    tt=t[:N(.049)]
    x[:len(tt)] += (1.34*band(tt,980*q,.96)+.74*band(tt,3470*q,.73)*hard)*np.exp(-tt/(.007*life))*hard
    x *= ramp(t/(.0012/hard))*ramp((t[-1]-t)/.009)
    s.add(at,x,g/rms(x[:N(.024)]),p)

def weight(s,at,g,q=1,p=0):
    # Broad ground pulse under the contacts, with a little overload in the earth.
    t=clock(.62/q)
    a=t*q
    x=.91*np.sin(TAU*(46*a-.36*np.exp(-a/.009))) + .53*np.sin(TAU*71*a)+.6*band(t,93*q,.69)
    x=np.tanh(x)*ramp(t/.004)*np.exp(-a/.125)*ramp((a[-1]-a)/.09)
    s.add(at,x,g/rms(x[:N(.05)]),p)

# Starting and finishing formants for each motion. The two ends are driven
# independently so that changes of gesture also change the grain.
textures={
 'wool': [(306,.84,1),(1030,.69,.69),(3100,.66,.32)],
 'silk': [(560,.7,.53),(1660,.64,.85),(4100,.75,.48)],
 'straw': [(650,.78,.43),(2350,.63,.75),(5500,.55,.56)],
 'dust': [(186,.93,.91),(772,.95,.47),(3060,.88,.24)],
 'board': [(119,.54,1),(317,.43,.72),(593,.34,.67),(1072,.57,.37)],
 'scrape': [(218,.67,.74),(491,.45,.95),(1230,.68,.76),(2640,.79,.44)],
 'air': [(174,.73,.84),(391,.57,1),(867,.7,.49)],
 'fast': [(341,.72,.78),(741,.58,1),(1572,.54,.65),(3415,.69,.3)],
 'lung': [(375,.43,.5),(684,.26,1),(1205,.3,.62),(2193,.47,.35),(4320,.7,.24)],
 'lips': [(532,.38,.46),(942,.27,.91),(1691,.21,.85),(2850,.34,.4),(5403,.6,.22)],
 'throat': [(251,.57,.88),(496,.31,.94),(933,.28,.65),(2120,.53,.38)]
}

def texture(t,kind,q):
    return unit(sum(a*band(t,f*q,w) for f,w,a in textures[kind]))

def move(s,at,d,k,g,p=0,to=None,end=None,q=1,form=None):
    t=clock(d)
    h=t/d
    x=texture(t,k,q)
    if end:
        x=x*np.sqrt(1-h)+texture(t,end,q)*np.sqrt(h)
    if to is not None:
        p=p+(to-p)*ramp(h)
    if form is None:
        form=(0,.16,.16,.85,.54,1,.79,.63,1,0)
    # Grain is correlated on the scale of individual folds.
    x *= np.clip(1+.17*wander(t,23)+.084*wander(t,120),.24,1.6)
    x *= shape(h,*form)*ramp(t/.003)*ramp((d-t)/.004)
    s.add(at,x,g,p)

def strain(s,at,d,g,p=0,k='panel',rate=80,finish=145,q=1,form=None):
    # A joint moves by fits and starts. Drive the resonant wood with the
    # actual releases, including missed slips and little aftershocks.
    t=clock(d)
    progress=t/d
    speed=(rate+(finish-rate)*progress)*np.exp(.18*wander(t,9)+.06*wander(t,37))
    where=np.flatnonzero(np.diff(np.floor(np.cumsum(speed)/SR+.95)))
    impulses=np.zeros_like(t)
    impulses[where]=u(.22,1.5,len(where))**1.5
    impulses[0]=.64
    impulses+=rng.standard_normal(len(t))*.024
    tail=t[:N(.112)]
    ir=np.zeros_like(tail)
    for f,a,z in bodies[k]:
        phase=TAU*f*q*u(.98,1.02)*tail
        ir+=a*np.sin(phase+u(-1,1))*np.exp(-tail/min(.023,z*.49))
    ir+=band(tail,2180*q)*np.exp(-tail/.004)*.51
    ir*=ramp(tail/.0007)
    n=fftsize(len(t)+len(ir))
    y=np.fft.irfft(np.fft.rfft(impulses,n)*np.fft.rfft(ir,n))[:len(t)]
    if form is None:
        form=(0,.35,.2,.94,.41,.65,.74,1,1,0)
    y=unit(np.tanh(unit(y)*.64))*shape(progress,*form)*ramp(t/.002)*ramp((d-t)/.006)
    s.add(at,y,g,p)

def scatter(s,at,d,n,g,kinds=('button','post','ring'),p=0,width=.46,q=1,fade=.5):
    for h in np.sort(rng.random(n)):
        k=rng.choice(kinds)
        hit(s,at+h*d,k,g*u(.35,1.05)*(1-h*fade),np.clip(p+u(-width,width),-.91,.91),
            q*u(.78,1.3),u(.42,.95),u(.72,1.14))

def grain(s,at,d,g,p=0,k='straw',n=28):
    # Individual stalks or bristles catching.
    for h in rng.random(n):
        t=clock(u(.007,.042))
        y=band(t,u(1250,4750),.55)*ramp(t/.0015)*np.exp(-5*t/t[-1])*ramp((t[-1]-t)/.003)
        s.add(at+d*h,y,g*u(.2,1.35)*(.47+.53*np.sin(h*math.pi)),np.clip(p+u(-.26,.26),-.9,.9))
    move(s,at,d,k,.44*g,p)

def breath(s,at,d,g,p=0,inhale=True,q=1):
    if inhale:
        move(s,at,d,'lung',g,p,end='lips',q=q,form=(0,.13,.06,.46,.23,.95,.31,.69,.63,1,.85,.8,.96,.31,1,0))
        move(s,at+.04*d,d*.84,'throat',.41*g,p,q=q*.93)
    else:
        move(s,at,d,'lips',g,p,end='throat',q=q,form=(0,.39,.11,1,.38,.73,.69,.36,1,0))

RISE=(0,.08,.33,.23,.62,.48,.86,.81,1,1.22)
PASS=(0,.11,.29,.36,.52,.69,.69,1,.8,.56,1,0)
def rush(s,at,g,k='air',end='fast',q=1,p=.28):
    move(s,at,s.d-at,k,g,-p,p,end,q,RISE)

# BS.1770 response at 44.1 kHz, with optional 300 Hz Butterworth high pass.
@lru_cache(28)
def meter_curve(n,phone):
    z=np.exp((-2j*np.pi/n)*np.arange(n//2+1))
    a=(1.53084123005-2.65097999515*z+1.16907907992*z*z)/(1-1.66365511326*z+.71259542807*z*z)
    a*=(1-2*z+z*z)/(1-1.98916967363*z+.98919903579*z*z)
    if phone:
        k=np.tan(np.pi*300/SR)
        a*=(1-z)**2/((1-z)**2+math.sqrt(2)*k*(1-z*z)+k*k*(1+z)**2)
    return a

def loud(x,phone=False):
    n=fftsize(len(x)+N(.05))
    a=meter_curve(n,phone)
    y=sum(np.fft.irfft(np.fft.rfft(c,n)*a)[:len(x)]**2 for c in x.T)
    step=N(.1)
    e=np.pad(y,(0,max(0,step*4-len(y))))
    ez=e[:len(e)//step*step].reshape(-1,step).mean(axis=1)
    w=np.convolve(ez,[.25]*4,'valid')
    w=w[w>1.172e-7]
    return -.691+10*np.log10(np.mean(w[w>=np.mean(w)*.1]))

def control(x,cap):
    # A stereo-linked short lookahead for very tall transients followed
    # by a continuous soft knee. No compression of tails or noise floor.
    if abs(x).max()<.8*cap:
        return x
    step=88
    peaks=np.pad(abs(x).max(axis=1),(0,(-len(x))%step)).reshape(-1,step).max(axis=1)
    need=np.maximum(0,1-1.10*cap/np.maximum(1e-9,peaks))
    a=np.pad(need,(10,10))
    hold=np.maximum.reduce([a[i:i+len(need)]*(1 if 8<=i<=12 else .8**(abs(i-10)-2)) for i in range(21)])
    x=x*(1-np.interp(np.arange(len(x))/step-.5,np.arange(len(hold)),hold))[:,None]
    v=abs(x)
    return np.sign(x)*(np.minimum(v,.7*cap)+.3*cap*np.tanh(np.maximum(0,v-.7*cap)/(.3*cap)))

def focus(x,time):
    # Preserve broad attacks. Match the energy of the central 20 ms to
    # the loudest such window, without turning up isolated sample spikes.
    t=np.arange(len(x))/SR
    i=N(time or .01)
    w=N(.01)
    e=np.cumsum(np.r_[0,np.mean(x*x,axis=1)])
    z=np.sqrt(np.maximum(0,e[2*w:]-e[:-2*w]))
    gain=np.clip(1.14*z.max()/z[i-w],1.14,1.9)
    return x*(1+(gain-1)*np.exp(-((t-i/SR)/.023)**2))[:,None]

def anchor(x,time):
    # Bring a nearby natural crest onto the animation frame. Limit
    # competing transients using an envelope with a short lookahead.
    i=N(time or .01)
    w=N(.008)
    j=i-w+abs(x[i-w:i+w]).max(axis=1).argmax()
    pos=np.arange(len(x))
    if time:
        indices=pos+(j-i)*ramp(1-abs(pos-i)/N(.058))
        x=np.column_stack([np.interp(indices,pos,c) for c in x.T])
        j=i
    h=abs(x[j]).max()
    limit=h*(.922+.078*np.exp(-((pos-j)/N(.012))**2))
    need=np.maximum(0,1-limit/np.maximum(1e-9,abs(x).max(axis=1)))
    # Lower the entire neighbourhood of any excessive peak.
    step=44
    a=np.pad(need,(0,(-len(x))%step)).reshape(-1,step).max(axis=1)
    a=np.pad(a,(8,8))
    m=len(a)-16
    gain=np.maximum.reduce([a[i:i+m]*min(1,((9-abs(i-8))/8)**1.6) for i in range(17)])
    correction=np.interp(pos/step-.5,np.arange(m),gain)
    correction*=ramp(abs(pos-j)/N(.0015))
    return x*(1-correction)[:,None]

def save(name,x):
    pcm=np.clip(np.rint(x*32768),-32767,32767).astype('<i2')
    with wave.open(str(out/(name+'.wav')),'wb') as file:
        file.setparams((2,2,SR,0,'NONE','NONE'))
        file.writeframes(pcm.tobytes())
    return pcm/32768.

def finish(s,name,target=-25,peak=None,warn=False,cut=False,music=False):
    x=s.x
    if not music:
        t=clock(s.d)
        x*= (ramp(t/.00075)*ramp((s.d-t-.00003)/(.003 if cut else .016)))[:,None]
        if cut:
            # A last surge, ending just before the separate contact asset.
            early=rms(x[:-N(.084)])
            last=rms(x[-N(.045):])
            x*= (1+max(.32,2.06*early/last-1)*ramp((t-s.d+.108)/.104))[:,None]
        if peak is not None:
            if peak==0 and s.d>1:
                # Make space for the initial crack above the body resonance.
                x*= (1-.26*ramp((t-.014)/.014)*ramp((.24-t)/.07))[:,None]
            x=focus(x,peak)
    x=x*db(target-loud(x,warn))
    for attempt in range(3):
        x=control(x,.742)
        if peak is not None:
            x=anchor(x,peak)
        gain=db(target-loud(x,warn))
        if gain*abs(x).max()<=.76 or music or attempt==2:
            break
        x*=gain
    if peak==0 and s.d>1:
        # Do not let a delayed shutter or the cupboard behind the legs
        # outweigh the ground contact, even on a 20 ms averaging meter.
        e=np.cumsum(np.r_[0,np.mean(x*x,axis=1)])
        w=N(.02)
        power=np.sqrt(np.maximum(0,(e[w:]-e[:-w])/w))
        first=max(power[:N(.015)])
        level=np.interp(t,np.arange(len(power))/SR+.01,power)
        reduction=np.maximum(0,1-first*.83/np.maximum(level,1e-8))
        x*=(1-reduction*ramp((t-.018)/.01))[:,None]
    x*=min(db(target-loud(x,warn)),.759/np.max(abs(x)))
    return save(name,x)

def intake(s,d):
    # The little catch of air between the teeth passes into a wide, open
    # mouth. Moving noise resonances only, no pitched laryngeal source.
    t=clock(d)
    h=t/d
    def turbulent(freq,width):
        # A resonator in quadrature with independent turbulent modulators.
        phase=TAU*np.cumsum(freq)/SR
        return np.cos(phase)*band(t,width,1.05)+np.sin(phase)*band(t,width,1.05)
    opening=shape(h,0,0,.16,.48,.23,.32,.51,.87,.83,1,1,.79)
    air=turbulent(410+449*opening,68)+.79*turbulent(2130-888*opening,112)
    air+=.35*turbulent(3191-351*opening,195)
    a=shape(h,0,0,.072,.57,.146,.92,.234,.24,.38,.77,.71,1,.89,.85,1,0)
    s.add(0,air*a*ramp((d-t)/.018)*(.77+.073*wander(t,42)),1.17)

def hinge(s,at,d,p,q):
    # Stick-slip at the pin. The metal modes wander together under load.
    t=clock(d)
    h=t/d
    a=shape(h,0,.74,.17,1,.32,.92,.39,.98,.78,.76,1,.69)
    speed=q*a*np.clip(1+.022*wander(t,24)+.018*wander(t,137),.77,1.2)
    phase=TAU*np.cumsum(speed)/SR
    x=sum(g*np.sin(phase*f) for f,g in ((1,1),(1.976,.5),(3.013,.31),(4.17,.17)))
    x*=.6+.23*wander(t,63)+.11*wander(t,196)
    x*=shape(h,0,0,.11,.74,.27,1,.33,.19,.46,.62,.7,.76,1,0)*ramp((d-t)/.026)
    s.add(at,x,.64,p)

def details(s,name):
    # Keep the ornamentation independent of the main sequence of takes.
    state=rng.bit_generator.state
    if name=='catch-opens':
        intake(s,.541)
    elif name=='ring-winds':
        for p in SEATS:
            move(s,.007,.157,'scrape',.66,p*2,p,q=.74,form=PASS)
            hit(s,.171+abs(p)*.036,'floor',.86,p,1.4+p,.6)
            hit(s,.386+abs(p)*.044,'boot',.56,p,.97+p,.73,.84)
    elif name=='shut-opens':
        hinge(s,.035,.443,-.5,832)
        hinge(s,.152,.409,.5,566)
        latch(s,.016,.62,.11)
    elif name=='house-rises':
        # A slowly accelerating judder, arrested just before the drop.
        for j in range(13):
            at=.097+.971*(1-(1-j/13)**1.62)
            hit(s,at,'floor',.77+.055*j,.39*(-1)**j,.87+.069*j,.78,.84)
        strain(s,.421,.704,.72,.12,'beam',19,72,1.57,(0,.1,.41,.62,.93,1,1,0))
    elif name=='house-door':
        hit(s,0,'tin',.94,-.29,.79,1.52,.82)
        hit(s,.08,'ring',.81,-.33,.71,.91)
        hinge(s,.216,.396,.42,404)
        hit(s,.709,'panel',1.16,.47,1.07)
    elif name=='house-leans':
        for i in range(9):
            hit(s,.294+.028*i,'cup',.57+.063*i,.57-.14*i,.84+.026*i,.69)
    elif name=='rummage-throws':
        hit(s,.447,'button',1.23,.31,1.17,.81)
        move(s,.423,.066,'fast',.97,-.31,.41,'silk',1.41,(0,.1,.38,1,.52,.36,1,0))
    rng.bit_generator.state=state

def cue(s,name,peak=None):
    details(s,name)
    return finish(s,name,-21.8,peak,True,peak is None)

def hang(s,at,g,p,q=1):
    hit(s,at,'hanger',g,p,q,.86,.79)
    hit(s,at+u(.023,.046),'post',.65*g,p,q*1.77,.49,.65)

def latch(s,at,g,p):
    hit(s,at,'ring',.62*g,p,.69,.53)
    hit(s,at+.038,'post',g,p,1.1,.68)
    hit(s,at+.073,'panel',g*.77,p,1.31,.63)

def shut():
    for i in (1,2):
        s=Stage(.9)
        p=(-1)**i*.28
        move(s,0,.61,'wool',.86,p,-p,'silk',.79)
        move(s,.21,.66,'wool',.75,-p,p,q=.82)
        strain(s,.06,.37,.31,p,'post',51,26)
        hang(s,.33+i*.074,.39,-p,.74)
        hit(s,.72,'panel',.5,-p,1.05,.58,.53)
        finish(s,f'shut-near{i}',-33)
    for i in (1,2,3):
        s=Stage(.5)
        p=(-1)**i*.32
        for j,at in enumerate([0,u(.14,.209)]):
            hit(s,at,'post',1 if not j else .73,p, .81+u(-.1,.09))
            hit(s,at+.006,'panel',.78,p*.5,u(.92,1.13),.82,.74)
            move(s,at,.14,'dust',.23,p)
            p=-p
        move(s,.072,.406,'wool',.28,p,-p)
        hang(s,u(.26,.32),.28,-p,u(.82,1))
        finish(s,f'shut-walks{i}',-26.4)
    s=Stage(1.1)
    for at,p in [(0,-.52),(.093,.52)]:
        hit(s,at,'post',.77,p,1.26)
        strain(s,at+.018,.59,.41,p,'post',64,183,1.16)
        move(s,at,.67,'board',.56,0,p,'air')
    breath(s,.54,.36,.63,q=.81)
    rush(s,.805,1.08,'wool','fast')
    cue(s,'shut-opens')
    s=Stage(.7)
    latch(s,0,.69,-.49)
    strain(s,.025,.24,.42,-.49,'post',155,75)
    move(s,.223,.342,'board',.88,-.64,.24,'fast',1.08,RISE)
    hit(s,.539,'panel',2.19,.14,1.18,.82,1.35)
    hit(s,.542,'palm',1.35,0,1.03,.78,1.23)
    hit(s,.573,'post',.51,.21)
    cue(s,'shut-slams',.55)
    s=Stage(1.25)
    strain(s,0,.47,.62,-.16,'floor',42,19,1.3)
    move(s,.014,.64,'wool',.62,.43,-.36,'scrape')
    for j,at in enumerate([.219,.281,.326,.35,.368,.416]):
        hang(s,at,u(.49,.83),.33-j*.124,u(.74,1.03))
    hit(s,.515,'panel',1.54,-.18,.82)
    hit(s,.553,'boot',.59,-.28)
    strain(s,.67,.18,.22,.26,'panel',25,14)
    rush(s,.876,1.23,'board','air',1.35)
    cue(s,'shut-leans')
    s=Stage(1.4)
    weight(s,0,1.2)
    for at,p in [(0,-.18),(.012,.25),(.059,-.41),(.105,.47)]:
        hit(s,at,'panel',1.18 if at<.02 else .79,p,u(.8,1.09),1.45)
    move(s,0,.47,'dust',.53)
    for at,g in [(.242,.64),(.399,.47),(.635,.28),(.748,.17),(.973,.11)]:
        hit(s,at,'table',g,u(-.3,.36),.86,1,.64)
        move(s,at,.28,'wool',g*.27)
    finish(s,'shut-falls',-17,0)
    s=Stage(1)
    for at,p in [(0,.49),(.069,-.49)]:
        hit(s,at,'panel',.86,p,1.3)
        strain(s,at,.24,.35,p,'post',99,219)
        move(s,at+.127,.52,'board',.55,p,-p,'fast',1.11,PASS)
        move(s,at*.48+.424,.515,'air',.98,-p,p,'board',1.49,(0,0,.32,.54,.51,1,.77,.29,1,0))
    hang(s,.799,.36,.29)
    cue(s,'shut-whirls',.7)
    s=Stage(.5)
    for at,p in [(0,.56),(.096,-.56)]:
        move(s,at,.208,'air',.47,p,0,'board',1.14,RISE)
        hit(s,at+.189,'panel',1,p*.4,1.19,.67,.78)
    latch(s,.349,.49,-.1)
    finish(s,'shut-closes',-25)
    s=Stage(2.4)
    latch(s,0,.69,0)
    for at,p in [(.015,-.55),(.176,.55)]:
        strain(s,at,.94,.52,p,'post',107,21,1.06)
        move(s,at,1.04,'board',.27,0,p)
        hit(s,at+.921,'panel',.45,p,1.13)
    for j,at in enumerate([.79,1.183,1.54,1.86,2.157]):
        p=(-1)**j*.33
        hang(s,at,.88*.72**j,p)
        hang(s,at+.052,.51*.68**j,p+.078,.78)
        move(s,at-.08,.22,'wool',.11*.73**j,-p,p)
    finish(s,'shut-dies',-21.5)

def catch():
    for i in (1,2):
        s=Stage(1)
        p=(-1)**i*.46
        for at,pan in [(0,p),(u(.217,.36),-p)]:
            grain(s,at,.57,1,pan,n=45)
            move(s,at,.61,'wool',.73,pan,.45*pan,'straw',.8)
            hit(s,at+.39,'palm',.23,pan,.71,.65,.51)
        finish(s,f'catch-near{i}',-33)
    s=Stage(.9)
    grain(s,0,.089,.92,n=17)
    for p in [-.47,.47]:
        move(s,.173,.494,'straw',.68,p,.19*p,'wool',.85)
        grain(s,.227,.36,.68,p,n=19)
    breath(s,.426,.288,.85)
    finish(s,'catch-listens',-27)
    s=Stage(1)
    breath(s,0,.604,.91,q=1.11)
    for p in [-.64,.64]:
        grain(s,0,.177,.38,.72*p,n=16)
        move(s,.049,.513,'wool',.59,0,p,'silk')
        strain(s,.392,.124,.29,p,'boot',137,62,1.62)
    rush(s,.733,1.48,'air','wool',1.18)
    breath(s,.797,.209,.47,inhale=False)
    cue(s,'catch-opens')
    s=Stage(1)
    hit(s,0,'palm',1.3,0,.76,1.54,.66)
    move(s,0,.92,'wool',.99,-.35,.23,'silk',.79)
    for at,p in [(.108,-.34),(.319,.36),(.536,-.15)]:
        strain(s,at,.386,.59,p,'boot',49,161,1.45)
        hit(s,at+.123,'post',.54,p,1.04,.6,.73)
    breath(s,.335,.654,.55,.07,False)
    finish(s,'catch-holds',-22)
    s=Stage(1.6)
    for p in [-.48,.48]:
        move(s,0,.155,'wool',.34,p,0,'air',1.1,RISE)
    for at,g in [(.139,1.21),(.147,.85),(.169,.41)]:
        hit(s,at,'palm',g,0,u(.68,1.04),1,.87)
    move(s,.166,.24,'wool',.13)
    finish(s,'catch-misses',-25.8)
    s=Stage(.8)
    move(s,0,.315,'silk',.83,0,-.57,'wool')
    strain(s,.073,.328,.51,-.41,'boot',38,166,1.95)
    strain(s,.23,.164,.32,-.57,'knuckle',147,63,1.15)
    move(s,.374,.426,'air',1.33,-.76,.63,'fast',.94,(0,.04,.38,.33,.7,.67,.82,1,.94,.53,1,0))
    grain(s,.56,.216,1.11,.17,n=63)
    cue(s,'catch-sweep',.72)
    s=Stage(2.2)
    breath(s,0,1.28,.56,inhale=False,q=.84)
    move(s,.023,.91,'wool',.73,.24,-.26)
    hit(s,.526,'boot',1,-.21,.79,1.34,.54)
    hit(s,.683,'boot',.74,.18,.98,1.13,.69)
    move(s,.728,.676,'dust',.35)
    for at,p in [(1.394,-.51),(1.781,.49)]:
        move(s,at-.44,.51,'wool',.43,0,p,'silk')
        hit(s,at,'palm',.81,p,.74,1.14,.78)
        grain(s,at,.31,.57,p,n=18)
    finish(s,'catch-dies',-22.7)

def bounce(s,at,g,k,p,q,gap=.14,n=5):
    for j in range(n):
        hit(s,at,k,g*.61**j,p,q,.94-.07*j)
        at+=gap*.645**j
        p+=.052

def rummage():
    odd=['button','hanger','tin','post']
    for i in range(4):
        s=Stage(.9)
        k=odd[i]
        p=(-1)**i*.37
        move(s,0,.28,'scrape',.61,p,0,q=1.25)
        strain(s,.016,.17,.4,p,'post',26,68,1.48)
        hit(s,.138,'post',.94,p,1.25)
        scatter(s,.036,.35,17,.69,odd,p*.6)
        for at in [.348,u(.462,.532)]:
            scatter(s,at,.085,6,.92,[k,'button'],p=-p,width=.16)
        move(s,.524,.203,'silk',.39,-p,p)
        bounce(s,u(.668,.713),.95,k,p,u(.79,1.08),.08,3)
        finish(s,f'rummage{i+1}',-27.6)
    for i in range(3):
        s=Stage(.4)
        p=(-1)**i*.27
        for at in [0,u(.113,.162)]:
            hit(s,at,'boot',1,p,u(1.44,1.81),.73,.91)
            move(s,at,.112,'dust',.38,p,q=1.44)
            scatter(s,at+.038,.141,7,.37,odd,-p,.25,1.08)
            p=-p
        finish(s,f'rummage-runs{i+1}',-27.1)
    s=Stage(.85)
    move(s,0,.184,'wool',.44,-.34)
    scatter(s,.018,.139,9,.61,odd,-.26)
    hit(s,.155,'post',.89,-.29,1.44,.63)
    move(s,.252,.203,'silk',.71,-.29,.47,'fast',1.21,RISE)
    hit(s,.448,'hanger',1.28,.39,1.18,.51)
    hit(s,.452,'palm',.82,.44,1.36)
    for j in range(6):
        at=[.451,.533,.612,.685,.746,.8][j]
        move(s,at,.084,'silk',.38+.105*j,.51-j*.09,end='fast',q=1.34-.084*j)
    rush(s,.454,.92,'fast','air',1.16,-.31)
    cue(s,'rummage-throws')
    for i,k in enumerate(['boot','table','tin','post']):
        s=Stage(.5)
        hit(s,0,k,1.61,0,[1.02,1.6,1.14,1.73][i],1,.99)
        move(s,0,.14,'dust',.39)
        if i==0:
            hit(s,.046,k,.89,.16,1.25,.79,.67)
            hit(s,.168,k,.49,.24,1.03,.8,.7)
            move(s,.105,.27,'scrape',.24,0,.26)
        elif i==1:
            scatter(s,.003,.112,16,.51,['button'])
            scatter(s,.121,.284,17,.3,['button'],fade=.84)
        elif i==2:
            bounce(s,.148,.75,k,.09,1.13,.102,5)
        else:
            grain(s,.014,.19,.89,n=43)
            bounce(s,.082,.7,k,.25,1.59,.132,4)
            grain(s,.18,.207,.31,.19,n=28)
        finish(s,f'rummage-lands{i+1}',-23.7,0)
    s=Stage(.7)
    strain(s,0,.275,.59,-.24,'post',41,143,1.47)
    scatter(s,.116,.123,10,.52,odd,-.34)
    move(s,.216,.484,'wool',.94,-.61,.65,'fast',1.13,(0,0,.46,.4,.84,1,1,0))
    for j in range(6):
        scatter(s,.28+.056*j,.052,6,.28+.105*j,odd,-.52+.17*j,.2)
    hit(s,.616,'table',1.43,.4,1.32,.68)
    cue(s,'rummage-swing',.62)
    s=Stage(1.8)
    hit(s,0,'palm',1.28)
    strain(s,0,.093,.77,.02,'post',178,56,1.44)
    for i in range(12):
        bounce(s,u(.046,.399),u(.49,1.17),odd[i%4],u(-.73,.57),u(.73,1.48),u(.073,.24))
    scatter(s,.22,.71,29,.58,['button','ring'],fade=.94)
    move(s,.858,.313,'wool',.4)
    hit(s,1.077,'boot',.72,0,1.34)
    for at,p in [(1.26,-.29),(1.56,.28)]:
        move(s,at-.05,.133,'scrape',.19,p)
        hit(s,at,'button',.77,p,1.04)
        hit(s,at+.033,'table',.38,p,1.58,.48)
    finish(s,'rummage-spills',-20.5)
    s=Stage(1.6)
    scatter(s,0,.097,6,.4,odd)
    move(s,0,.126,'wool',.48)
    hit(s,.294,'tin',1,.12,1.47,.88,.92)
    hit(s,.464,'tin',.44,.21,1.46,.72,.73)
    for j,(at,d) in enumerate([(.522,.478),(1,.333)]):
        move(s,at,d,'scrape',.19-.046*j,.21,-.27,q=1.49)
        for h in np.linspace(0,1,15,endpoint=False):
            hit(s,at+h*d,'ring',(.105+.204*h**4)*(.76**j),.29*np.cos(TAU*h),.81,.42,.7)
    hit(s,1.337,'tin',.24,.12,1.46,.41,.71)
    finish(s,'rummage-dies',-24)

SEATS=[-.35,-.22,-.09,.085,.225,.35]
def place(s,at,i,p,g,foot=False):
    # The same object colours the stamp: crockery, signet, a loose heel.
    q=[.76,.94,1.12,1.24,1.02,1.73][i]
    hit(s,at,'floor' if foot else 'table',g*[.9,.84,.56,.55,.5,.61][i],p,q,
        [.99,.63,.83,.76,.66,.67][i],.87)
    if foot:
        hit(s,at,'boot',.78*g,p,q,.91,.89)
        move(s,at,.108,'dust',.22*g,p,q=q)
    if i==0:
        hit(s,at+.004,'knuckle',g,p,.78,1.34,.71)
        strain(s,at+.031,.155,.13*g,p,'floor',31,17,1.28)
    elif i==1:
        for delay in [0,.004,.009,.014]:
            hit(s,at+delay,'palm',.63*g,p,1.13,.77,1.23)
        move(s,at,.059,'silk',.49*g,p,q=.78)
    elif i==2:
        hit(s,at+.002,'cup',.96*g,p,1.02,1.15)
        hit(s,at+.019,'cup',.38*g,p,1.019,.75)
    elif i==3:
        hit(s,at,'ring',1.12*g,p,1.12,.95,1.2)
        hit(s,at+.012,'knuckle',.66*g,p,1.16,.9)
    elif i==4:
        hit(s,at,'knuckle',.74*g,p,1.06,.72,.68)
        hit(s,at+.067,'knuckle',.54*g,p,.97,.84,.81)
        hit(s,at+.068,'table',.37*g,p,1.04,.7,.79)
    else:
        hit(s,at,'palm',.71*g,p,2.03,.59,1.13)
        hit(s,at+.005,'post',.85*g,p,2.46,.82,1.04)
        move(s,at+.019,.096,'silk',.32*g,p,q=1.17)

def family():
    knocks=[]
    for i,p in enumerate(SEATS):
        s=Stage(.4)
        place(s,0,i,p,1)
        # Through a partition: direct contact, the muffled board in sympathy.
        hit(s,.006,'panel',.31,p*.53,1.31,.81,.54)
        n=fftsize(len(s.x)+N(.01))
        f=np.fft.rfftfreq(n,1/SR)
        s.x=np.fft.irfft(np.fft.rfft(s.x,n,axis=0)/np.sqrt(1+(f[:,None]/2330)**6),axis=0)[:len(s.x)]
        knocks.append(finish(s,'count-'+str(i+1),[-27,-27.5,-27.1,-27.6,-29,-29.2][i]))
        s=Stage(.35)
        place(s,0,i,p,1,True)
        finish(s,'tread-'+str(i+1),[-21,-21,-21.6,-21.8,-22.9,-23.2][i],0)
    s=Stage(.5)
    strain(s,0,.178,.52,.23,'table',35,24,.91)
    move(s,.018,.281,'scrape',.27,.24,q=.72)
    hit(s,.239,'post',.29,.21,.82,.52,.42)
    finish(s,'count-missing',-37.5)
    return knocks

def pack(s,at,d,g,n=21,p=0):
    scatter(s,at,d,n,g,['post','post','panel','floor'],p,.69,q=.87,fade=.48)

def china(s,at,d,g,p=0,n=9):
    scatter(s,at,d,n,g,['cup','cup','tin','hanger'],p,.53,.92,.72)

def doorway(s,at,g):
    latch(s,at,1.33*g,-.28)
    hit(s,at+.107,'tin',.4*g,-.26,.76,.6)
    hit(s,at+.134,'panel',1.05*g,-.04,.93,1.23)
    strain(s,at+.128,.57,.69*g,.39,'table',163,72,1.19)
    move(s,at+.128,.613,'board',.62*g,-.49,.62,'air')
    hit(s,at+.68,'post',.79*g,.54,1.05)

def heavy(s,at,g=1,q=1):
    weight(s,at,g*1.3,q)
    hit(s,at,'beam',1.83*g,.05,q,1.25)
    hit(s,at+.004,'panel',1.2*g,-.19,q,1.19,1.19)
    hit(s,at+.01,'floor',1.12*g,.23,q,1.44)
    move(s,at,.59,'dust',.53*g,q=.86,form=(0,.6,.075,1,.34,.55,1,0))

def house():
    for i in range(3):
        s=Stage(.7)
        pack(s,0,.249,.64,24)
        hit(s,0,'post',.74,(-1)**i*.34,u(.69,.89))
        heavy(s,u(.037,.103),.82,u(1.04,1.27))
        strain(s,.094,.36,.29,-.21,'panel',65,29)
        china(s,u(.174,.223),.327,.32,n=15)
        finish(s,f'house-walks{i+1}',-24.8)
    s=Stage(1.25)
    strain(s,0,.86,.63,-.37,'beam',26,97,1.31)
    move(s,0,.59,'scrape',.41,.63,-.46,'board')
    for j in range(4):
        china(s,.151+j*.081,.161,.48+j*.094,.39-j*.26,7)
    hit(s,.497,'beam',1.41,-.41,1.12)
    strain(s,.504,.31,.61,.23,'post',101,197,.85)
    for at in [.848,.971,1.057,1.12,1.168,1.21]:
        pack(s,at,.049,(at-.43)*1.15,6)
    rush(s,.817,1.11,'board','fast',.88)
    cue(s,'house-leans')
    s=Stage(.7)
    move(s,0,.7,'board',.87,-.35,.38,'air',1.1,(0,.33,.44,1,.74,.52,1,0))
    for j,at in enumerate([0,.15,.279,.41,.509]):
        g=[.53,.77,1.46,.75,.47][j]
        hit(s,at,'beam',g*1.26,(-1)**j*.22,u(.87,1.25))
        pack(s,at,.055,g*.66,13)
        china(s,at+.043,.142,g*.35,n=6)
    weight(s,.272,1.16)
    finish(s,'house-rushes',-22.3,.3,True)
    s=Stage(.85)
    hit(s,0,'table',1.23,-.34)
    for j in range(3):
        at=j*.135
        pack(s,at,.092,.86,10,-.42+j*.28)
        move(s,at,.128,'scrape',.53,-.47+j*.26)
    strain(s,.313,.228,.52,.17,'post',81,32,.96)
    hit(s,.505,'post',.64,.22,1.33)
    rush(s,.608,1.22,'air','scrape',.84)
    cue(s,'house-lifts')
    for i in (1,2):
        s=Stage(1.1)
        heavy(s,0,1.44,u(.96,1.14))
        pack(s,0,.064,1.02,27)
        for j,at in enumerate([u(.117,.148),u(.247,.292),u(.376,.471)]):
            hit(s,at,'panel',1.19*.61**j,(-1)**(i+j)*.46,u(.89,1.28))
            pack(s,at,.079,.61*.67**j,6)
        china(s,.185,.566,.46,n=13)
        finish(s,f'house-stamps{i}',-17.6,0)
    s=Stage(1.3)
    doorway(s,0,1)
    for j in range(6):
        p=(-1)**j*(.3+.061*j)
        move(s,.661+.053*j,.382,'wool',.39,p,p*.21,'silk',u(.73,1.14),RISE)
    rush(s,.886,1.09,'wool','fast',1.21)
    cue(s,'house-door')
    s=Stage(1.5)
    hit(s,0,'beam',1.17,.13,1.23)
    for i,k in enumerate(['beam','floor','panel','post']):
        strain(s,i*.211,.611,.57+i*.074,(-1)**i*.49,k,27+19*i,69+41*i,.98,
               (0,.21,.42,.93,.78,1,1,0))
        hit(s,.109+.26*i,'post',.55,(-1)**i*.44,.82+i*.23)
    move(s,.021,1.18,'board',.36,0,0,'scrape',.76)
    china(s,.88,.236,.29,.1,5)
    rush(s,1.238,1.42,'air','board',1.19)
    cue(s,'house-rises')
    s=Stage(2)
    heavy(s,0,2.1,.85)
    pack(s,0,.076,1.31,34)
    hit(s,.013,'post',1.91,.26,.79,1.62)
    weight(s,.072,.91,.81)
    for j,at in enumerate([.097,.162,.261,.413,.593]):
        hit(s,at,'beam',1.19*.88**j,(-1)**j*.51,u(.89,1.24),1.35)
        pack(s,at,.159,.68*.8**j,9)
    china(s,.138,.91,.91,n=37)
    china(s,1.04,.577,.28,n=9)
    move(s,.077,1.856,'dust',.97,-.25,.27,'straw',.67,(0,.58,.17,1,.34,.38,.63,.23,1,0))
    finish(s,'house-sits',-15.2,0)
    s=Stage(1.6)
    strain(s,0,.203,.62,.41,'post',73,179)
    scatter(s,.084,.167,14,.87,['post','knuckle'],.3,.29,q=1.4,fade=-.54)
    hit(s,.217,'panel',2.17,.33,.86,1.44,1.43)
    hit(s,.239,'beam',1.88,.33,.84)
    move(s,.214,.163,'scrape',.97,.34,end='silk',form=(0,1,.21,.71,1,0))
    strain(s,.279,.494,.57,.22,'beam',61,16)
    weight(s,.529,1.6,.91,.32)
    move(s,.399,.584,'board',.7,-.52,.63,'scrape')
    china(s,.482,.58,.75,.29,25)
    doorway(s,.825,.94)
    finish(s,'house-leg',-16.7)
    s=Stage(1.8)
    hit(s,0,'boot',1.69)
    pack(s,0,.08,.66,9)
    move(s,0,.41,'wool',.71,-.26,.21)
    strain(s,.294,.427,.59,-.33,'post',49,124,.82)
    hit(s,.618,'table',.84,-.29)
    move(s,.657,.39,'scrape',.62,-.34,.12,'board')
    hit(s,1.025,'panel',1.61,.14)
    latch(s,1.056,.76,.2)
    for at in [1.324,1.567]:
        hit(s,at,'palm',1.11,.18)
        hit(s,at+.003,'panel',.72,.2,1.22,.66,.61)
    finish(s,'house-builds',-20.9)
    s=Stage(3.3)
    for j,(at,d,p) in enumerate([(0,.47,.13),(.41,.364,-.64),(.854,.38,.65),(1.342,.305,-.48),(1.838,.3,.49),(2.171,.429,-.22)]):
        k=['beam','panel','panel','table','post','beam'][j]
        strain(s,at,d,.59,0,k,83,31)
        move(s,at,d,'scrape',.61,0,p,'air',.86,PASS)
        hit(s,at+d,k,1.37,p,u(.84,1.12))
        if j in (3,4):
            china(s,at+.074,d,.63,p,11)
        if j==5:
            heavy(s,2.6,1.34)
    t=clock(s.d)
    s.x*=(ramp((2.819-t)/.129)*(.88+.3*ramp((t-2.48)/.122)))[:,None]
    finish(s,'house-opens',-17.4)

def ring():
    s=Stage(.95)
    for i,p in enumerate(SEATS):
        a=i*.019
        move(s,a,.364,'silk',.36,p*2,0,'wool',u(.84,1.08))
        hit(s,a+.133,'boot',.69,p*1.43,1+.129*i,.63)
        breath(s,a+.243,.193,.24,p,True,.84+.079*i)
    rush(s,.671,1.38,'silk','air',1.33,.61)
    cue(s,'ring-winds')
    for i in (1,2):
        s=Stage(.8)
        p=(-1)**i*.79
        move(s,0,.79,'fast',1.1,p,-p,'wool',1,(0,.25,.22,1,.33,.83,.59,.58,1,0))
        for j in range(6):
            a=[0,.084,.187,.277,.386,.51][j]
            pan=p*(1-.4*j)
            place(s,a,j,pan,[.44,.64,1.19,.61,.53,.34][j],True)
            move(s,a,.243,'wool',.34,pan,pan*.61,'silk')
            grain(s,a,.16,.39,pan,n=9)
        cue(s,f'ring-swings{i}',.2)
    s=Stage(1.15)
    for i,p in enumerate(SEATS):
        move(s,i*.012,.345,'wool',.47,0,p*2,'silk')
        strain(s,.13+.019*i,.16,.23,p,'boot',41,111,1.34)
    for j,at in enumerate([.37,.569,.736,.872,.982,1.063,1.112]):
        for i in range(3):
            n=(j*3+i)%6
            p=SEATS[n]*(2.3-.31*j)*(-1)**i
            place(s,at+u(0,.029),n,p,.21+j*.091,True)
    rush(s,.711,1.43,'air','wool',1.16)
    cue(s,'ring-closes')
    s=Stage(.8)
    strain(s,0,.304,.72,-.39,'post',87,219,1.48,(0,.4,.51,.83,.93,1,1,0))
    move(s,0,.291,'wool',.41,-.43)
    hit(s,.307,'palm',1.35,-.49,1.39,.59,1.36)
    for i in range(6):
        p=-.63+.24*i
        move(s,.318+.048*i,.166,'silk',.39+.061*i,p,p+.17,'fast')
    rush(s,.378,1.31,'wool','fast',1.24,.74)
    cue(s,'ring-lets-go')
    s=Stage(1.4)
    strain(s,0,.39,.59,-.24,'post',116,39,1.41)
    for j,at in enumerate([0,.111,.196,.24,.283,.305,.33]):
        hit(s,at,'knuckle',.59+j*.105,-.39+.079*j,1.45,.43,1.36)
        grain(s,at,.067,.44,n=12)
    for i,at in enumerate([.369,.435,.512,.688,.773,.918]):
        place(s,at,i,SEATS[i]*1.88,.79,True)
        move(s,at,.19,'scrape',.39,SEATS[i])
    move(s,1,.379,'wool',.36,.41,0)
    move(s,1.071,.31,'silk',.32,-.34,0)
    finish(s,'ring-breaks',-20.4)

def ending(knocks):
    s=Stage(9)
    for i,(at,p) in enumerate(zip([0,.447,.948,1.513,2.064,2.654],SEATS)):
        move(s,at,.531,'wool',.51,p*1.5,p)
        move(s,at+.046,.282,'scrape',.34,p)
        strain(s,at+.084,.291,.44,p,'post',51,24,.78+.095*i)
        hit(s,at+.322,'floor',.71,p,.91+.089*i,.81,.73)
        hit(s,at+.387,'table',.41,p,1+.095*i,.67,.61)
    s.x*=db(-27-loud(s.x[:N(3.6)]))
    s.x*=ramp(clock(9)/.001)[:,None]
    for i,x in enumerate(knocks):
        # Preserve the exact performances. Both peak and energy fall away.
        gain=min(.92,db(-28.1-i*2.22-loud(x)))
        if i:
            gain=min(gain,last*.86/abs(x).max())
        last=abs(x).max()*gain
        s.add(4+i*.6,x,gain)
    save('house-ends',s.x)

# "Six at supper". Each row is one bar, including both inversions of D minor.
# Bass, upper chord for the moving voices, melody (beat, length, MIDI key).
# The fifth up, the half step over it, then the long walk back down.
score=[
 (38,[50,53,57,62],[(0,1.27,50),(1.48,.46,57),(2,1.1,58),(3.18,.74,57),(4,1.08,53),(5.23,.66,52)]),
 (34,[46,53,57,62],[(0,1.73,50),(1.96,.68,53),(2.73,.93,57),(3.94,.87,53),(4.94,.91,50)]),
 (31,[43,50,53,58],[(0,1.22,50),(1.46,.46,55),(2,1.09,57),(3.16,.75,55),(4,1.11,53),(5.23,.63,50)]),
 (33,[45,52,55,61],[(0,1.55,49),(1.71,.27,50),(2,1.66,52),(3.94,.42,46),(4.49,.48,45),(5,1,49)]),
 (41,[45,50,57,62],[(0,1.23,50),(1.45,.49,57),(2,1.13,58),(3.16,.76,57),(4,.87,62),(4.99,.89,65)]),
 (39,[46,51,55,62],[(0,1.37,63),(1.47,.41,62),(2,1.6,58),(3.8,.9,55),(4.89,1,53)]),
 (31,[43,50,55,58],[(0,1.28,50),(1.49,.46,57),(2,.88,58),(3,.44,62),(3.48,.49,60),(4,.91,58),(5,.82,55)]),
 (33,[45,52,55,61],[(0,1.23,52),(1.44,.46,57),(2,.95,58),(3.04,.69,57),(3.89,.48,52),(4.48,.5,50),(5,1,49)])
]

def hz(note):
    return 440*2**((note-69)/12)

# Body colour and the little moving formants of the reed and bowed strings.
@lru_cache(128)
def harmonics(note,kind):
    f=hz(note)
    if kind=='reed':
        peaks=[(380,.64,.95),(850,.34,.83),(1650,.31,.44),(2550,.24,.22)]
    else:
        peaks=[(191,.4,1.1),(291,.21,.97),(493,.29,1.21),(915,.39,.72),(1860,.31,.5),(2640,.22,.6)]
    weights=[]
    for m in range(1, min(31,int(5800/f))):
        color=.22+sum(a*math.exp(-.5*(math.log2(m*f/c)/w)**2) for c,w,a in peaks)
        if kind=='reed':
            color*=.48 if m%2==0 else 1
        weights.append(color/(m**.93))
    return weights

def sing(s,at,d,note,g,p,kind='bow',previous=None):
    # The bow changes direction between notes. A shallow slide only on
    # connected changes; vibrato arrives after the finger settles.
    reed=kind=='reed'
    attack=min(.092 if reed else .069,d*.31)
    rel=.111 if reed else .089
    t=clock(d+rel)
    h=t/d
    vibrato=(3 if reed else 12)*ramp((t-.045)/.26)*np.sin(TAU*(u(4.48,5.13)*t+.021*wander(t,4))+u(0,TAU))
    cents=vibrato+2.3*wander(t,11)+1.5*wander(t,43)+(-5 if reed else 1)
    cents-=u(9,23)*np.exp(-t/.033)
    if previous is not None and not reed:
        cents+=np.clip(previous-note,-3,3)*64*ramp((.084-t)/.085)
    phi=(TAU*hz(note)/SR)*np.cumsum(2**(cents/1200))
    body=np.zeros_like(t)
    edge=np.zeros_like(t)
    b=u(0,TAU)
    for j,w in enumerate(harmonics(note,kind),1):
        part=body if j<=3 else edge
        part+=w*u(.88,1.1)*np.sin(j*(phi+b)+u(-.65,.65))
    brightness=(.76+.34*np.exp(-((t-.093)/.088)**2)+.09*wander(t,16))
    y=unit(body+brightness*edge)
    y+=band(t,1060 if reed else 2010,.94)*(.034+.098*np.exp(-t/.059))
    env=ramp(t/attack)*ramp((d+rel-t)/(rel+.049))
    env*=np.clip(.79+.21*np.sin(np.pi*h)+.052*wander(t,7),.54,1.21)
    s.add(at,env*y,g,p)

def string(s,at,note,g,p,decay=.34,felt=False):
    # Struck or stopped strings. Two independently stretched unisons
    # on the felt instrument, a pluck-position notch on the bass.
    f=hz(note)
    t=clock(min(3.24,decay*6))
    y=np.zeros_like(t)
    pos=u(.138,.209)
    for j in range(1,15):
        if f*j>6600:
            break
        z=decay/(1+.13*(j-1)**1.16)
        tt=t[:N(5*z)]
        phi=TAU*f*j*(1+(.000126 if felt else .000045)*j*j)**.5*tt
        partial=np.sin(phi)
        if felt:
            partial+=.79*np.sin(phi*1.00183+.16)
        w=(1 if felt else np.sin(math.pi*pos*j))*j**(-1.24 if felt else -1.49)
        y[:len(tt)]+=w*np.exp(-tt/z)*partial
    y/=rms(y[:N(.076)])
    y+=band(t,1150 if felt else 640,.91)*.34*np.exp(-t/.015)
    y*=ramp(t/(.005 if felt else .008))*ramp((t[-1]-t)/.037)
    s.add(at,y,g,p)

def sole(s,at,g,p,high=False):
    # Peg against a board, low drum played with the heel of the hand.
    hit(s,at,'floor' if not high else 'table',g*.79,p,.86 if not high else .94,.93,.63)
    if high:
        hit(s,at+.006,'knuckle',.45*g,p,1.08,.96,.63)
    else:
        t=clock(.65)
        a=t+.022*(1-np.exp(-t/.029))
        y=sum(w*np.sin(TAU*freq*a)*np.exp(-t/z) for w,freq,z in [(1.6,54,.156),(.83,86,.12),(.61,116,.103),(.44,164,.081)])
        s.add(at,y*ramp(t/.003)*ramp((t[-1]-t)/.065),g,p)

def compose():
    # These performances are shared sample for sample during a crossfade.
    common=Stage(SECONDS,True)
    walk=Stage(SECONDS,True)
    turn=Stage(SECONDS,True)
    for b,(root,chord,mel) in enumerate(score):
        def beat(a):
            return (METER*b+a)*BEAT
        v=[.91,.89,.98,.88,1.06,1.04,1.08,1.01][b]
        prev=None
        for j,(a,d,m) in enumerate(mel):
            attack=beat(a)+u(.011,.033)
            g=v*[1,.84,1.09,.91,.94,.83,.74][j]
            sing(common,attack,d*BEAT,m,.86*g,-.07,'bow',prev)
            if b in [0,1,4,5,6] or j<3:
                sing(walk,attack+.025,d*BEAT,m,.39*g,.26,'reed')
            if j in [0,2,4] or b>=4:
                string(turn,attack-.016,m+12,.55*g,.27*np.sin(1.8*a),.31,True)
            if b>=4 and j in [0,2,3,4]:
                sing(turn,attack+.037,d*.69*BEAT,m+12,.24*g,.19,'reed')
            prev=m
        # A held inner part, then a contrary reply to the tune.
        sing(common,beat(-.036),2.73*BEAT,chord[1]-12,.4*v,.22)
        sing(common,beat(3.07),2.75*BEAT,chord[0],.43*v,-.27,'reed')
        for a,key,level in [(0,root,1.86),(2,root,1.33),(4,chord[1]-12,1.39),(5.52,root,.94)]:
            string(common,beat(a),key,level*v,.016,.51 if not a else .36)
        for a,level in [(0,1.26),(2,.94),(4,1.13)]:
            sole(common,beat(a),v*level,-.09)
        # Two short steps and a long one. The pickup crosses the loop point.
        for a,level in [(1.055,.52),(3.04,.61),(5.055,.55),(6.06,.49)]:
            sole(walk,beat(a)+u(-.012,.012),v*level,.31,True)
            hit(walk,beat(a+.06),'panel',.39*level,-.32,1.22,.89,.62)
        for j in [0,1,2]:
            a=.68+j*2
            string(walk,beat(a),chord[(j+b)%3],.63*v,-.39,.218,True)
            string(walk,beat(a+.043),chord[3],.42*v,.32,.23,True)
        if b in [2,3,5,6,7]:
            for a in [1.52,3.55,5.42,6.53]:
                hit(walk,beat(a),'post',.26,-.39,1.21,.65,.61)
        string(walk,beat(6),root,1.56,.03,.68)
        string(walk,beat(6.59),chord[1]-12,.91,-.21,.49)
        sing(walk,beat(5.93),1.16*BEAT,chord[2],.47,.29,'reed')
        move(walk,beat(6.33),.61,'wool',.128,.28,-.23,'board',.84,RISE)
        # Each seat has a weight. The figure rotates around the held tune.
        for j,p in enumerate(SEATS):
            place(turn,beat(j)+.012,j,p,.48 if j%2 else .34,True)
            if j%2:
                string(turn,beat(j),chord[0],.91,p,.236)
        count=[9,10,12,12,14,15,16,18][b]
        for j in range(count):
            a=j*6/count
            pos=.55*math.sin(TAU*a/3-.61)
            note=chord[[0,1,2,3,2,1][j%6]]
            g=(1.11 if j%3==0 else .79)*v
            string(turn,beat(a)+.009,note,g,pos,.35-.019*b,True)
            if j%3==2:
                hit(turn,beat(a),'knuckle',g*.34,-pos,1.15,.79,.71)
        for a in [0,2,4]:
            move(turn,beat(a+.1),1.56,'wool',.095,-.57,.57,'scrape',.77,PASS)
    # In the last four turns a low bowed answer starts anticipating
    # the next seat. These short upbows are confined to the second mix.
    for b,line in enumerate([[45,50,53,50],[46,51,55,51],[50,46,43,46],[45,46,45,40]],4):
        for j,note in enumerate(line):
            at=(METER*b+[.77,2.31,3.74,5.22][j])*BEAT
            sing(turn,at,.43-.049*(b-4),note,.41,.34*(-1)**j)
    for i,s in enumerate([walk,turn],1):
        s.x+=common.x
        if i==2:
            # Leave exactly a full beat of digital silence per circuit.
            t=np.arange(len(s.x))%N(7*BEAT)/SR
            s.x*=(ramp((6*BEAT-t)/.097)*ramp(t/.008))[:,None]
        finish(s,f'house{i}',-18,music=True)
    data={f'house{i}':dict(bpm=BPM,beats_per_bar=METER,bars=BARS,seconds=SECONDS) for i in (1,2)}
    (out/'music.json').write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    out.mkdir(parents=True,exist_ok=True)
    shut()
    catch()
    rummage()
    knocks=family()
    house()
    ring()
    ending(knocks)
    compose()
