#!/opt/homebrew/bin/python3
"""Lighter Than the Dead | original score and procedural foley. No input files."""
from pathlib import Path
import wave, sys, json, zlib, time
import numpy as np

SR = 44100
OUT = Path(sys.argv[1]) if len(sys.argv)>1 else Path('out')
SEED = 19670913
pi = np.pi
sin, exp, sqrt = np.sin, np.exp, np.sqrt
rng = np.random.default_rng(SEED)

def seed(label):
    global rng
    rng = np.random.default_rng(SEED + zlib.crc32(label.encode()))

def u(a,b):
    return rng.uniform(a,b)

def frames(d):
    return round(SR*d)

def clock(d):
    return np.arange(frames(d),dtype='f') / SR

def curve(t,*pairs):
    return np.interp(t,pairs[::2],pairs[1::2]).astype('f')

def flutter(t,rate):
    return np.interp(t*rate,np.arange(int(t[-1]*rate)+2),
                     rng.standard_normal(int(t[-1]*rate)+2)).astype('f')

def rise(t,d):
    return np.minimum(1,np.maximum(0,t/d))

def window(t,a,r):
    return rise(t,a)*rise(t[-1]-t,r)

def phase(f):
    return (np.cumsum(f,dtype='d')*(2*pi/SR)).astype('f')

def noise(t,lo,hi):
    # A band of pressure fluctuations, normalized before the envelope.
    n=len(t)
    f=np.arange(n//2+1,dtype='f')*(SR/n)
    q=(1+(lo/(f+.01))**4)**(-.5) / np.sqrt(1+(f/hi)**6)
    q[0]=0
    y=np.fft.irfft(np.fft.rfft(rng.standard_normal(n,dtype='f'))*q,n)
    return y/max(1e-8,np.std(y))

def sweep(t,f,g,bw=.56):
    # Heterodyne independent quadratures of a narrow band into moving wind.
    p=phase(f*(g/f)**(t/t[-1]))
    b=min(f,g)*bw
    return noise(t,2,b)*sin(p)+noise(t,2,b)*np.cos(p)

def size(n):
    m=1
    while m<n:
        m*=2
    return min(s for s in (m,m*3//4,m*5//8,m*9//16,m*7//8) if s>=n)

def hall(rt):
    # Diffuse returns with shorter high-frequency decay and sparse first arrivals.
    t=clock(rt*.91)
    pred=min(.036,rt*.045)
    impulse=np.zeros_like(t)
    for lo,hi,decay,g in [(45,510,1,.89),(390,2350,.74,.69),(2100,8700,.43,.34)]:
        env=exp(-6.908*t/(rt*decay))*rise(t,2*pred)*window(t,.001,.02)
        h=noise(t,lo,hi)*env
        impulse+=h*g / sqrt(np.sum(h*h)*SR/(2*(hi-lo)))
    impulse[:frames(pred)]=0
    for x in (.72,1.19,1.55,2.1,2.93,3.4,4.65):
        i=frames(pred*x*u(.93,1.07))
        impulse[i:i+5]+=rng.choice([-1,1])*.37/np.sqrt(x)*np.array([.07,.23,.4,.23,.07])
    return impulse

def kfilter(x):
    # ITU-R BS.1770 prefilter and RLB weighting on the discrete frequency grid.
    n=len(x)
    z=np.exp(np.arange(n//2+1)*(-2j*pi/n))
    a=(1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.71259543*z*z)
    a*=(1-z)**2/(1-1.98916967*z+.98919904*z*z)
    return np.fft.irfft(np.fft.rfft(x)*a.astype('complex64'),n)

def level(x,music):
    # Integrated gating for music, strongest 400 ms for individual cues.
    n=x.shape[1]
    power=sum(kfilter(ch)**2 for ch in x)
    cum=np.cumsum(power,dtype='d')
    w=min(n-1,frames(.4))
    p=(cum[w::4410]-cum[:-w:4410])/w
    if music:
        p=p[p>p.mean()*.1]
        value=p.mean()
    else:
        value=max(p.max(),(cum[-1]-cum[-w-1])/w)
    return -.691+10*np.log10(value+1e-20)

def limit(x):
    # Stereo-linked interpolated peak envelope, also across a loop seam.
    block=441
    n=x.shape[1]
    m=np.max(abs(x),axis=0)
    p=np.maximum.reduceat(m,np.arange(0,n,block))
    if p.max()<.742:
        return
    g=np.minimum(1,.742/np.maximum(p,.0001))
    safe=np.minimum(g,np.roll(g,1))
    for i in range(1,13):
        safe=np.minimum(safe,1-(1-np.roll(g,i+1))*np.exp(-i*.27))
    safe=np.minimum(safe,.48+.52*np.roll(g,-1))
    x*=np.interp(np.arange(n)/block,np.arange(len(g)+1),np.r_[safe,safe[0]]).astype('f')

class Scene:
    def __init__(self,name,d,loop=False):
        self.name,self.d,self.loop=name,d,loop
        seed(name)
        self.x=np.zeros((2,frames(d)),dtype='f')

    def add(self,start,y,g=1,p=0):
        n=self.x.shape[1]
        i=frames(start)
        if self.loop:
            i%=n
        elif i<0:
            y=y[-i:]
            i=0
        while len(y)>0 and i<n:
            m=min(len(y),n-i)
            self.x[0,i:i+m]+=y[:m]*(g*sqrt(1-p))
            self.x[1,i:i+m]+=y[:m]*(g*sqrt(1+p))
            if not self.loop:
                break
            y=y[m:]
            i=0

    def save(self,target,rt=.57,wet=.13,width=.82,music=False,bass_db=0,
             phone=False,warning=False,crest=None):
        x=self.x
        n=x.shape[1]
        if wet:
            l=size(n+frames(rt))
            src=np.fft.rfft(x.mean(axis=0),l)
            for ch in x:
                ret=np.fft.irfft(src*np.fft.rfft(hall(rt),l),l)
                ch+=ret[:n]*wet
                if self.loop:
                    end=min(n,l-n)
                    ch[:end]+=ret[n:n+end]*wet
        mid=x.mean(axis=0)
        x*=width
        x+=mid*(1-width)
        f=np.arange(n//2+1,dtype='f')*SR/n
        band=1/sqrt(1+(29/(f+.001))**6+(f/14900)**10)
        # Keep the original sub-bass under the added debris and timber.
        if bass_db:
            band*=1+(10**(bass_db/20)-1)/(1+(f/147)**6)
        for ch in x:
            ch[:]=np.fft.irfft(np.fft.rfft(ch)*band,n)
        if crest is not None:
            # Place the nearest turbulent pressure maximum on the animation key.
            peak=np.argmax(abs(x.mean(axis=0)))
            index=np.arange(n)
            src=np.interp(index,[0,frames(crest),n-1],[0,peak,n-1])
            for ch in x:
                ch[:]=np.interp(src,index,ch)
        if not self.loop:
            k=frames(.007 if warning or 'windup' in self.name else min(.07,self.d*.06))
            x[:,-k:]*=np.linspace(1,0,k,dtype='f')**1.6
            x[:,:24]*=np.linspace(0,1,24,dtype='f')
        # Drawn envelopes already specify absolute dry levels.
        if target is not None:
            if phone:
                high=np.fft.irfft(np.fft.rfft(x.mean(axis=0))*(f>=300),n)
                energy=np.cumsum(np.r_[0.,high**2],dtype='d')
                w=frames(.1)
                measured=10*np.log10(np.max(energy[w:]-energy[:-w])/w)
            else:
                measured=level(x,music)
            x*=10**((target-measured)/20)
        limit(x)
        if music:
            x*=10**((target-level(x,True))/20)
            limit(x)
        pcm=np.rint(x.T*32767 + rng.random((n,2),dtype='f')-
                    rng.random((n,2),dtype='f')).astype('<i2')
        with wave.open(str(OUT/(self.name+'.wav')),'wb') as out:
            out.setparams((2,2,SR,0,'NONE',''))
            out.writeframes(pcm.tobytes())

# Material resonances. Relative modal frequency, initial amplitude, ring time.
modes={
 'lead': [(1,1,.66),(1.47,.56,.47),(2.18,.68,.6),(3.38,.45,.42),(4.71,.35,.28),(7.31,.21,.17),(10.2,.16,.12),(15.81,.13,.1)],
 'rock': [(1,.9,.58),(1.31,.68,.44),(2.51,.62,.36),(3.11,.74,.39),(4.17,.5,.28),(6.6,.37,.27),(9.2,.34,.23),(13,.21,.18)],
 'iron': [(1,.85,.85),(1.057,.54,.8),(1.91,.45,.6),(2.69,.74,.7),(4.17,.48,.62),(5.89,.26,.35),(8.02,.27,.26),(12.7,.18,.25)],
 'oak': [(1,1,.61),(1.98,.44,.29),(2.72,.71,.43),(4.93,.46,.37),(7.61,.36,.19),(10.4,.23,.14),(14.6,.15,.1)],
 'pan': [(1,.75,1),(1.018,.5,.86),(1.62,.34,.6),(2.74,.57,.57),(4.27,.29,.38),(6.82,.21,.32),(9.1,.13,.19)]
}

def hit(s,at,mat,f,d,g,p=0,soft=0):
    t=clock(d)
    x=np.zeros_like(t)
    f*=u(.969,1.031)
    for r,a,l in modes[mat]:
        hz=f*r*u(.992,1.008)
        if hz>13500:
            continue
        x+=a/(1+soft*r*.16)*sin(2*pi*hz*t+u(-.7,.7))*exp(-5.4*t/(l*d))
    thud=noise(t,65,min(3900,f*8))
    x+=.64*thud*exp(-16*t/d)
    x+=noise(t,900,8400)*(.44/(1+soft*3))*exp(-t/min(.008,d*.077))
    s.add(at,x*window(t,.00055+.004*soft,d*.15),g,p)

def boom(s,at,f,d,g,p=0):
    t=clock(d)
    a=phase(f*(1+.9*exp(-33*t)+.23*exp(-6*t)))
    x=sin(a)+.49*sin(2.06*a)+.29*sin(3.93*a)+.17*sin(5.47*a)
    x+=noise(t,44,170)*.58 + noise(t,190,760)*.36*exp(-7*t/d)
    s.add(at,np.tanh(x*1.38)*exp(-4.5*t/d)*window(t,.004,.05),g,p)

def air(s,at,d,g,lo,hi,a=.25,p=0,end=None):
    t=clock(d)
    y=noise(t,lo,hi) if end is None else sweep(t,lo,end,.48)
    amp=sin(pi*.5*rise(t,d*a))*sin(pi*.5*rise(t[-1]-t,d*(1-a)))**1.6
    s.add(at,y*amp*(1+.12*flutter(t,27)+.09*flutter(t,66)),g,p)

# Score. A suspended fifth, a semitone further up, then three steps home.
# Chords are listed low to high. The final dominant changes suspension at beat 3.
changes=[
 (38,45,53,57,62,64), (34,41,50,57,62,65), (31,43,50,58,62,69),
 (33,45,53,57,62,65), (34,41,50,57,62,65), (33,41,48,55,60,65),
 (31,43,50,58,62,64), (33,40,52,57,62,64), (38,45,53,57,62,65),
 (40,43,48,55,60,64), (34,41,50,57,62,65), (33,40,52,58,62,64),
 (38,45,53,57,62,64), (36,43,52,55,60,64), (34,41,50,57,62,65),
 (33,40,50,57,62,64)]
def chord(i,b):
    if i in (7,11) and b>=2:
        return (33,40,52,57,61,64)
    return changes[i]

# (beat offset, MIDI pitch, bowed length, emphasis)
# The first two statements have identical stress and rhythm over different
# bass notes. The third reaches past B flat. Leave the last bar unanswered.
call=[
    [(0,62,1.33,.86),(1.5,69,1.36,.98),(3,70,2.22,.94)],
    [(1.5,65,.87,.84),(2.5,64,1.29,.76)],
    [(0,62,2.57,.84)], []]
song=call+call+[
    [(0,62,.88,.83),(1,69,1.18,.98),(2.25,70,.61,.84),(3,72,1.68,.98)],
    [(.84,67,.97,.91),(2,64,1.78,.84)],
    [(0,65,1.69,.88),(1.75,64,.67,.73),(2.5,62,1.93,.83)],
    [(.58,58,.72,.72),(1.5,57,2.11,.62)]]+call

music_info={}
def midi(n):
    return 440*2**((n-69)/12)

# Each instrument has a spectral slope, air noise, and body resonances in Hz.
colors={
 'gut': (1.21,.066,[(470,120,1.28),(970,230,.83),(2190,410,.85)]),
 'viol': (1.08,.072,[(294,85,.9),(510,130,.72),(1330,260,.86),(2680,550,1.45)]),
 'reed': (1.13,.062,[(390,94,1.21),(1170,225,1.12),(1790,320,.46)]),
 'hum': (1.53,.035,[(310,85,1.7),(860,125,.67),(1820,190,.23)]),
 'horn': (1.36,.046,[(290,96,1.62),(515,115,1.24),(1080,210,.61)])
}

def voice(s,at,n,d,g,pan,kind='gut',detune=0,attack=None,bend=0):
    slope,hiss,body=colors[kind]
    freq=midi(n+detune)
    a=attack or min(.27,d*.28)
    r=min(.51,.29*d)
    t=clock(d+r)
    # Irregular vibrato grows out of a slightly scooped, noisy bow attack.
    vib=u(4.25,5.45)
    cents=(flutter(t,4)*3+flutter(t,24)*.77+u(-3,3)
           +sin(2*pi*vib*t+.35*flutter(t,3))*rise(t,.47)*u(6,16)
           +(bend+u(-17,2))*exp(-t/.078))
    pos=np.cumsum(freq*(1+cents*.0005776),dtype='d')*(4096/SR)
    idx=pos.astype('i')
    frac=(pos-idx).astype('f')
    idx&=4095
    k=np.arange(1,int(10500/freq)+1)
    hz=k*freq
    spectrum=.48+sum(gain*exp(-.5*((hz-center*u(.965,1.035))/bw)**2)
                     for center,bw,gain in body)
    if kind=='reed':
        spectrum[1::2]*=.61
        spectrum[2:6]*=1.27
    h=spectrum*k**(-slope)*rng.uniform(.88,1.12,len(k))
    h[0]=max(.9,h[0])
    h/=sqrt(np.sum(h*h))
    h=h*np.exp(1j*rng.uniform(-1.6,1.6,len(k)))
    def osc(amp):
        table=np.fft.irfft(np.r_[0,h*amp],4096)*2048
        table=np.r_[table,table[0]].astype('f')
        return table[idx]*(1-frac)+table[idx+1]*frac
    dark=1/(1+(hz/850)**2)
    swell=(.75+.23*sin(2.89*t/d+u(-.88,.5))+.041*flutter(t,5))
    x=osc(dark)+osc(1-dark)*(.78*swell+.47*exp(-t/.093)+.08*flutter(t,13))
    grain=noise(t,980,5900) if kind in ('viol','gut') else noise(t,320,2250)
    x+=grain*hiss*(.64+exp(-t/.09)+.16*flutter(t,38))
    env=window(t,a,r)**1.35*swell*(1+.016*flutter(t,43))
    s.add(at,x*env,g,pan)

def felt(s,at,n,d,g,pan):
    # Two soft strings and a wooden key return, with stretched upper partials.
    t=clock(d)
    f=midi(n)
    y=np.zeros_like(t)
    for k,a in enumerate([1,.51,.26,.105,.07,.054,.024,.02,.013],1):
        p=2*pi*f*k*sqrt(1+.00019*k*k)*t
        y+=a*(sin(p)+.74*sin(p*u(.9983,.9995)+.14))*exp(-(4+.59*k)*t/d)
    y+=noise(t,140,1340)*exp(-t/.047)*.35
    s.add(at,y*window(t,.008,.18),g*.63,pan)
    hit(s,at,'oak',f*.49,.15,g*.12,pan,1)

def tune(s,beat,bars,kind,volume):
    for i in range(bars):
        for b,n,d,g in song[i]:
            g*=.86 if i>=12 else .95 if 4<=i<8 else 1
            if kind=='viol' and i in (2,6):
                g*=.83
            at=(4*i+b)*beat+u(-.023,.024)
            voice(s,at,n,d*beat,g*volume,-.115,kind,attack=min(.115,d*.15),
                  bend=-58 if n==70 else (-34 if n==69 else -6))
            if kind=='viol':
                voice(s,at+.026,n,d*.98,g*.37,.33,'reed',.039,.14)
            elif d>1.18:
                felt(s,at+.015,n-12,3.72,g*.21,.26)

def still(s,beat,lamp):
    if lamp:
        # A private, incomplete recollection. Leave whole bars for the fire.
        for bar,phrase in [(0,call[0]),(4,call[1]),(5,call[2]),
                           (8,[(0,62,1.29,.72),(1.5,69,1.66,.77)]),
                           (10,[(0,65,.86,.69),(1,64,.84,.64),(2,62,1.65,.63)])]:
            for b,n,d,g in phrase:
                t=(bar*4+b)*beat
                voice(s,t,n-12,d*beat,g*.84,-.09,'hum',attack=.21,bend=-29)
                air(s,t-.27,.32,.017,430,1510,.65,-.12)
        for k,n in [(0,50),(3,53),(17.5,46),(20,50),(32,50),(40,46),(42,50)]:
            felt(s,k*beat,n,4.42,.34 if n<51 else .25,.19)
        voice(s,20*beat,57,2.78,.091,.31,'gut',attack=1.14)
        return
    tune(s,beat,16,'reed',1.08)
    for i,c in enumerate(changes):
        at=i*4*beat
        if i not in (3,7,13,15):
            voice(s,at-.12,c[0],beat*3.86,.34,.08,'gut',attack=.56)
            felt(s,at,c[1],5.6,.33,-.29)
        if i not in (3,15):
            voice(s,at+beat*.37,c[2],beat*3.21,.23,-.46,'hum',attack=.73)
        if i in (1,4,6,8,9,10,11,13,14):
            voice(s,at+.37,c[3],beat*3.48,.194,.56,'viol',attack=.95)
        if i in (0,4,8,12):
            hit(s,at,'iron',73.4,5.5,.098,-.14,1.7)
            air(s,at-.91,4.8,.023,61,274,.38,.32)
    for k,n,d in [(12,53,1.5),(13.65,52,1.27),(15,50,.78),
                  (29.5,49,1.66),(34,57,1.8),(36,55,2.56),(39,52,.79),
                  (45,52,1),(46,49,1.31),(58,45,3.67)]:
        voice(s,k*beat,n,d*beat,.37,.31,'gut',bend=-24)
    for k,n in [(16,53),(23.5,55),(30,52),(43,57),(49,53),(60,50)]:
        felt(s,k*beat,n,5,.33,.44)

def fight(s,j):
    # The quarter never moves. Lead gives way to running bows, then to air.
    if j==3:
        tune(s,1,12,'viol',.91)
    for i in range(12):
        c=changes[i]
        start=i*4
        power=[1,.82,.86,.7,1,.87,1,1.08,1.13,.97,1,.88][i]
        if j==3 and i in (3,7,11):
            # Let the answering bows carry the phrase over the empty bars.
            power*=1.46
        if j<3:
            voice(s,start-.05,c[0],3.91,.54 if j==1 else .33,0,'horn',attack=.25)
            voice(s,start+.025,c[1],3.42,.29 if j==1 else .19,.36,'gut',-.04,.27)
            for b in ([0,2] if j==1 else [0,1.5,2,3.25]):
                t=start+b+(.082 if j==1 and b==2 else 0)
                g=(1 if b==0 else .82 if b==2 else .48)*power
                f=midi(c[0])
                boom(s,t,44 if j==1 else 61,1.78 if j==1 else 1.05,g*.87)
                hit(s,t+.019,'oak',f*1.49,.71,g*.46,-.21,.84)
                hit(s,t+.047,'lead',f*2.01,.93,g*.27,.18,.95)
                voice(s,t-.038,c[0]+12,.96 if j==1 else .5,g*.48,-.28,'gut',attack=.1)
                if j==1:
                    # The second foot is late. Bow hair drags over the bridge
                    # before the downbeat, the body settling well after it.
                    air(s,t-.54,.62,.076*g,174,1290,.79,.18)
                    hit(s,t,'oak',243,.88,.51*g,-.16,.46)
                    hit(s,t+.079,'lead',375,.72,.32*g,.19,.78)
                    voice(s,t+.037,chord(i,b)[2]+12,1.14,.43*g,.21,'gut',
                          attack=.052,bend=-51)
                else:
                    air(s,t-.21,.26,.039*g,191,1260,.77,.18)
            # Broken fragments, always turning downward before the tune can emerge.
            for b,k,d in [(0,4,1.76),(2.14,3 if i%2 else 2,1.53)]:
                voice(s,start+b,chord(i,b)[k],d,(.37 if j==1 else .28)*power,-.17,'reed')
            if i%2==1:
                when=2 if i in (7,11) else 1.22
                voice(s,start+when,chord(i,when)[4],3.84-when,.26,.48,'viol',attack=.52)
        else:
            voice(s,start,c[2]+12,3.68,.28,.41,'hum',attack=.47)
            voice(s,start-.06,c[3],1.83 if i==11 else 3.8,.26,-.49,'gut',attack=.37)
            air(s,start-.43,2.52,.044,500,2100,.41,.61)
            for b,k in [(.25,3),(1.75,2),(3.25,4)]:
                felt(s,start+b,chord(i,b)[k]+12,1.27,.24,.43)
        if j>1:
            # Unequal groups of eight bows. At the end, a second desk answers
            # between strokes and rises through the open fifths.
            figures=((2,3,4,3,2,5,4,3),(3,4,5,2,3,4,2,4),(4,2,3,5,4,3,2,3))
            for m,k in enumerate(figures[(i//2+i//5)%3]):
                b=m*.5
                c1=chord(i,b)
                accent=1 if m in (0,3,6) else .61
                n=c1[k]+(12 if j==3 and k<4 else 0)
                t=start+b+u(-.012,.012)
                g=(.49 if j==3 else .67)*accent*power
                voice(s,t,n,.29 if m%3==0 else .207,g,-.53,'viol',attack=.032)
                if j==2:
                    # Bow changes cut through the pedal on speakers, with
                    # an octave double on the accents of the 3+3+2 grouping.
                    if m in (0,3,6):
                        voice(s,t+.017,n+12,.199,g*.48,.42,'gut',attack=.026)
                    hit(s,t,'oak',239,.27,g*.49,.4,.34)
                    air(s,t-.023,.117,g*.124,530,3870,.21,.22)
                if j==3 or (i in (3,6,7,10,11) and m>=4):
                    n2=c1[[3,4,2,5,4,2,3,4][m]]+(12 if j==3 else 0)
                    voice(s,t+.246,n2,.158,g*(.96 if j==3 else .54),.56,'gut',attack=.028)
        if i in (3,7,11):
            air(s,start+2.39,1.85,.073,270 if j==3 else 92,1360,.77,.22)

    # A second singer takes the spaces between statements. Keep the answer
    # in the same register when the supporting floor disappears.
    answer=[(8.64,58,1.29),(10.05,57,.8),(11,55,.86),(12,57,1.34),
            (13.48,62,1.16),(14.75,65,1.04),(22.84,60,1.08),
            (23.98,58,1.33),(25.54,55,1.49),(27.23,58,.66),
            (28.01,57,1.57),(30,61,1.38),(45.79,64,.93),(46.81,61,.86)]
    for b,n,d in answer:
        volume=(.55 if 8<b<16 else .36) if j==3 else .26
        if j==3 and (12<=b<16 or 28<=b<32 or b>=44):
            volume*=1.28
        voice(s,b,n+12,d,volume,.26,'gut' if j==3 else 'hum',attack=.14)
    if j!=3:
        # The bowed upper notes are the scrape of the lead dragging behind.
        for i,c in enumerate(changes[:12]):
            for b,k in [(0,2),(2,3)]:
                n=chord(i,b)[k]
                voice(s,4*i+b+.18,n+12,1.33,.22 if j==1 else .17,-.41,'viol',attack=.36)
        # Carry some of the low ensemble on the phone through a saturated
        # bridge resonance, while keeping the pedal on full-range systems.
        for x in s.x:
            f=np.fft.rfftfreq(len(x),1/SR)
            edge=np.fft.rfft(np.tanh(1.8*x))
            x+=np.fft.irfft(edge*.23/(1+(310/(f+.01))**4))
            x[:]=np.fft.irfft(np.fft.rfft(x)*(.79+.45/(1+(290/(f+.01))**4)))

def score():
    for name,bars,bpm,rt,wet in [('title',16,51.2,5.4,.53),('lamp',12,48,3.1,.31),
                    ('boss1',12,60,3.7,.36),('boss2',12,60,3.7,.35),('boss3',12,60,4.1,.41)]:
        sec=bars*240/bpm
        music_info[name]=dict(bpm=bpm,beats_per_bar=4,bars=bars,seconds=sec)
        s=Scene(name,sec,True)
        if name.startswith('boss'):
            fight(s,int(name[-1]))
        else:
            still(s,60/bpm,name=='lamp')
        s.save(-22 if name=='lamp' else -18,rt,wet,music=True)
        print(name,flush=True)
    (OUT/'music.json').write_text(json.dumps(music_info,indent=2)+'\n')

# Foley. Rubbing surfaces release in short, irregular groups of slips.
def rub(s,at,d,g,f,p=0,speed=45,tilt=1.33,rough=.53,attack=.17):
    t=clock(d)
    stress=np.clip(.86+.25*flutter(t,8)+.21*flutter(t,28),.05,1.5)
    hz=f*tilt**(t/d)*(1+.028*flutter(t,17)+.01*flutter(t,78))
    slip=np.maximum(4,speed*(.58+.57*stress+.24*flutter(t,20)))
    pulses=phase(slip)
    tooth=(.5+.5*sin(pulses))**4
    osc=phase(hz)
    body=sin(osc)+.54*sin(2.079*osc)+.32*sin(3.41*osc)+.23*sin(5.22*osc)
    grit=noise(t,f*.6,f*3.6)+.35*noise(t,1300,5600)
    x=body*(1-rough*.8)+grit*rough
    y=x*(.16+tooth*.96)*stress*window(t,d*attack,d*.22)
    s.add(at,y,g,p)

def cloth(s,at,d,g,p=0):
    t=clock(d)
    bunch=np.clip(.75+.31*flutter(t,24)+.2*flutter(t,113),.08,1.6)
    y=(noise(t,270,1160)+.53*noise(t,1410,4200)+.14*noise(t,3500,8100))
    s.add(at,y*bunch*window(t,d*.27,d*.47),g,p)

def bits(s,at,d,g,mat='rock',f=530,count=8,p=0):
    for _ in range(count):
        k=u(0,1)
        hit(s,at+d*k,mat,f*u(.54,1.8),u(.038,.146),g*u(.46,1)*(1-.68*k),
            np.clip(p+u(-.4,.4),-.87,.87),.18)

def panpair(s,at,d,g,f=710,p=0):
    for k,w in [(0,1),(.28,.72),(.49,.41),(.64,.24),(.75,.12)]:
        hit(s,at+d*k,'pan',f*(1.19 if w in (.72,.24) else 1),
            d*(.49-.39*k),g*w,p,.32)
    rub(s,at,d*.74,g*.23,339,p,25,.73,.61)

def throat(s,at,d,g,f,contour,p=0,shape=1,grain=.18):
    # A nonverbal glottal source. Time since each closure excites mobile
    # damped formants. Jitter, missing closures and leakage age the voice.
    t=clock(d)
    v=t/d
    y=curve(v,*contour)
    rate=f*y*np.clip(1+.031*flutter(t,9)+.016*flutter(t,85)+
                      .025*sin(t*32+flutter(t,4)),.7,1.4)
    ph=np.cumsum(rate/SR,dtype='d')
    age=(np.remainder(ph,1)/rate).astype('f')
    open_mouth=np.clip(.44+.29*flutter(t,3.5)+.16*sin(14*v),0,1)
    form=np.zeros_like(t)
    for center,shift,width,a in [(305,335,79,1),(935,257,126,.48),
                                  (2090,-280,185,.23),(2870,60,215,.11)]:
        hz=(center+shift*open_mouth)*shape
        form+=a*sin(2*pi*hz*age)*exp(-pi*width*age)*rise(age,.00083)
    base=sin(2*pi*ph).astype('f')+.31*sin(pi*ph).astype('f')
    y=form*(.88+.22*flutter(t,57))+.21*base+grain*noise(t,210,1450)
    y*=np.clip(.76+.23*flutter(t,5)+.09*flutter(t,21),.1,1.2)
    s.add(at,y*window(t,min(.12,d*.2),d*.3),g,p)

# Stressed surfaces transmit the load sideways. Short brittle breaks precede
# the spray of chips. The granular skid lives longer than the initial break.
def fracture(s,at,d,g,wood=False):
    mat='oak' if wood else 'rock'
    for k in range(3 if wood else 5):
        t=at+d*.021*k*u(.7,1.25)
        side=u(-.52,.52)
        a=g*(1-.13*k)
        hit(s,t,mat,u(315,540) if wood else u(430,770),d*u(.28,.53),a,side,.31)
        air(s,t,d*u(.042,.15),a*.53,860,3380 if wood else 5300,.042,side)
    bits(s,at+.012,.69*d,.34*g,mat,660,15 if wood else 24)
    t=clock(d)
    scatter=np.maximum(0,.71+.23*flutter(t,39)+.19*flutter(t,175))
    y=noise(t,340,1190)+.41*noise(t,1260,4750)*exp(-2*t/d)
    s.add(at,y*scatter*window(t,.019,.09)*exp(-3.21*t/d),g*.81)

def plates(s,at,d,g):
    # Three broad plates jam in succession. Their edges keep sliding.
    for i,dt in enumerate([0,u(.045,.066),u(.112,.158)]):
        p=(-.24,.21,.08)[i]
        a=g*(1-.17*i)
        hit(s,at+dt,'lead',u(310,435),.53*d,a,p,.28)
        hit(s,at+dt+.006,'lead',u(546,687),.32*d,a*.56,p,.6)
        rub(s,at+dt+.007,d*(.86-.15*i),a*.64,u(365,480),p,64,.56,.81,.048)
    rub(s,at+.034,d*.93,g*.44,688,-.12,34,.55,.73,.14)

def swallowed(s,delay,span,count,g):
    # Loose weights catch up with the body, then with one another.
    # Muffle this whole layer, including the little contact transients.
    mass=Scene(s.name+' inside',span+.32)
    for k in range(count):
        u1=rng.beta(1.4,3.8) if k%4 else rng.beta(3,2.5)
        pos=u(-.46,.46)
        f=u(241,653)*(1-.25*u1)
        hit(mass,span*u1,'lead',f,u(.117,.34),u(.36,1)*(1-.69*u1),pos,.63)
    n=mass.x.shape[1]
    f=np.fft.rfftfreq(n,1/SR)
    shell=1/sqrt(1+(f/1260)**6+(306/(f+.01))**6)
    y=np.fft.irfft(np.fft.rfft(mass.x)*shell,n)
    y=np.tanh(y*(.51/np.std(y[:,:frames(span*.58)])))
    y*=window(clock(span+.32),.014,.16)
    i=frames(delay)
    s.x[:,i:]+=g*y[:,:s.x.shape[1]-i]


def places():
    for name,level_db,bands in [
       ('pit',-34,[(38,117,.81),(123,273,.26),(354,511,.35),(670,977,.137)]),
       ('gate',-30.8,[(78,225,.69),(249,573,.47),(892,1450,.35),(1620,3500,.16)]),
       ('hall',-31.3,[(53,139,.85),(181,319,.59),(357,578,.419),(835,1730,.129)]),
       ('cliff',-28.6,[(38,201,.94),(245,825,.87),(688,2030,.44),(2200,5150,.14)])]:
        s=Scene('air-'+name,10,True)
        t=clock(10)
        for i,(lo,hi,g) in enumerate(bands):
            # Integer modulation cycles keep both wind and amplitude periodic.
            amp=1+sum(u(.024,.068)*sin(2*pi*k*t/10+u(0,6.28)) for k in (1,2,3,5,8,13))
            if name=='cliff':
                amp*=1+.11*sin(2*pi*t/10-i*1.24)+.081*sin(6*pi*t/10+i*.83)
            for p,w in [(0,1),(-.72,.21),(.72,.21)]:
                s.add(0,noise(t,lo,hi)*amp,g*w,p)
        if name=='hall':
            # Early reflections from the stone walls, quiet timber torsion.
            for delay,amount in [(.027,.27),(.046,-.19),(.071,.12)]:
                s.x+=amount*np.roll(s.x,frames(delay),axis=1)
            for k in range(29):
                rub(s,u(0,10),u(.7,2.4),.184,u(163,284),u(-.4,.4),19,1.08,.49)
            for k in range(12):
                cloth(s,u(0,10),u(.7,1.7),.035)
        if name=='gate':
            for k in range(32):
                cloth(s,u(0,10),u(.52,1.48),.106,u(-.3,.3))
                rub(s,u(0,10),u(.8,2.1),.12,u(556,889),.15,32,1.16,.71)
            s.add(0,noise(t,1150,2380)*(.16+.065*sin(2*pi*t*.3)))
        if name=='cliff':
            for k in range(6):
                air(s,k*1.67,u(3.7,5.9),.24,u(372,612),0,.56,(-1)**k*.65,u(864,1420))
        if name=='pit':
            air(s,1,8.88,.136,472,809,.61)
        s.save(level_db,wet=0,width=.83 if name=='cliff' else .45)
    for i in range(3):
        s=Scene('far-chain'+str(i+1),5)
        f=[74,59,66][i]
        air(s,0,.32,.066,124,580,.046)
        air(s,0,4.83,.35,39,305,.38)
        rub(s,0,2.6,.63,f*1.77,-.19,19,.63,.46)
        for k in range(3):
            at=.19+k*.51+u(-.12,.12)
            hit(s,at,'iron',f*u(.94,1.21),3.41,.65-k*.15,.17*k-.18,2.6)
            boom(s,at+.094,43,2.83,.53-k*.09)
        # A rasp takes a moment to travel the length of the link. A second,
        # diffuse set of modes answers from well beyond the far wall.
        rub(s,.11,2.55,.45,f*6,.14,13,.77,.58,.34)
        for k in range(3):
            at=.26+.48*k
            hit(s,at,'iron',f*(6.7-.62*k),3.8,.46-.089*k,-.17,.95)
            air(s,at+.21,3.23,.12-.021*k,337,967,.23,.23)
        air(s,.31,4.34,.19,382,843,.32)
        air(s,.18,3.43,.17,456,1320,.27,-.24)
        s.save(-22.9,4.5,1.18,.53)
    for i in range(2):
        s=Scene('far-fall'+str(i+1),3.5)
        air(s,0,1.39,.059,837,0,.055,-.24,356)
        at=2.08+i*.19
        boom(s,at,67,1.27,.72,.12)
        hit(s,at,'rock',161,.95,.54,.14,2)
        air(s,at,1.21,.24,130,720,.14)
        s.save(-28,2.21,.94)
    for i in range(4):
        s=Scene('far-rope'+str(i+1),1.6)
        rub(s,0,1.31,.64,u(128,210),-.1,u(18,38),u(.67,1.58),.42)
        for j in range(4):
            rub(s,u(.04,1.14),u(.11,.42),.23,u(245,431),.14,26,.77,.59)
        s.save(-29,1.7,.6)
    for i in range(3):
        s=Scene('paper'+str(i+1),1)
        cloth(s,0,.9,.25,-.09)
        for j in range(8):
            t=u(0,.77)
            air(s,t,u(.043,.217),u(.14,.47),1540,7900,.09,t-.42)
            rub(s,t,.121,.18,1100,.13,75,.83,.94)
        s.save(-30,1.24,.27)
        s=Scene('scale-small'+str(i+1),1.4)
        rub(s,0,.51,.39,414,0,31,1.31,.4)
        panpair(s,.24,1.12,.75,[615,707,538][i])
        s.save(-27,1.5,.42)

def world():
    s=Scene('scale-moves',9)
    boom(s,0,41,2.24,1.7)
    hit(s,0,'rock',94,1.33,1.13,0,.62)
    hit(s,.061,'iron',154,2.55,.61,.23,.59)
    bits(s,.085,.77,.23,'rock',355,19)
    # The axle speeds up under load. Staggered cables pull from either side.
    t=clock(7)
    speed=curve(t,0,.13,.7,.28,2,.66,4.9,1,6.7,.61,7,.3)
    p=phase(30+23*speed+flutter(t,1.8))
    y=.46*sin(p)+.26*sin(2.12*p)+.18*sin(3.06*p)+.13*sin(5.13*p)
    y+=.33*noise(t,53,226)+.12*noise(t,245,910)
    s.add(0,y*speed*window(t,.12,.011))
    for j in range(4):
        rub(s,.42+j*.37,6.58-j*.37,.34,71+39*j,.32*(-1)**j,15+j*3,1.46,.41,.45)
    catches=[1.32,2.34,3.28,4.12,4.84,5.47,5.98,6.45]
    for j,at in enumerate(catches):
        f=112-j*5
        side=(-1)**j*.48
        rub(s,at-.32,.38,.35,245,side,24,.71,.63)
        hit(s,at,'iron',f,1.49,.68,side,.71)
        hit(s,at+.043,'lead',f*1.94,.61,.36,side,.61)
        boom(s,at+.019,53,1.01,.72,side)
    boom(s,7,43,2,2.67)
    hit(s,7,'lead',88,1.61,2.13,0,.21)
    hit(s,7.012,'oak',194,.84,.9,.19,.42)
    hit(s,7.053,'iron',72,1.89,.88,-.22,.96)
    air(s,7,1.85,.24,172,1067,.1)
    bits(s,7.2,1.15,.11,'rock',397,26)
    # A stressed flange transmits the turn even through a small speaker.
    rub(s,.43,6.57,.205,339,-.07,27,1.53,.53,.51)
    hit(s,0,'iron',327,.87,.53,-.1,.47)
    hit(s,7,'lead',372,.84,1.09,0,.61)
    air(s,7,.81,.35,331,1670,.11)
    # Teeth on the axle pass faster and then brake. Two broad, beating
    # metal resonances are driven by the same train of teeth.
    turns=phase(1.3+4.7*speed)
    pressure=(.28+.72*(.5+.5*sin(turns))**3)*speed*window(t,.6,.053)
    for base,p in [(351,-.26),(516,.26)]:
        drift=phase(base*(.89+.31*speed+.008*flutter(t,6)))
        y=sin(drift)+.46*sin(1.039*drift)+.31*sin(2.69*drift)
        s.add(0,pressure*(y+.91*noise(t,419,1540)),.205,p)
    for j,at in enumerate(catches):
        side=(-1)**j*.52
        hz=504-21*j
        hit(s,at,'iron',hz,1.84,.81,side,.49)
        hit(s,at+.124-.006*j,'iron',hz*1.48,.98,.56,-side,.41)
        rub(s,at-.18,.29,.62,594,side,41,.61,.68,.62)
    for at,g in [(0,1),(7,1.54)]:
        for j,freq in enumerate([401,584,355,774]):
            hit(s,at+.031*j,'iron',freq,1.63,g*(.93-.13*j),(-1)**j*.41,.38)
        air(s,at,1.11,.49*g,329,1340,.041)
        rub(s,at+.038,.74,.85*g,417,.09,19,.53,.73,.04)
    # The brake grips, then the housing shudders while the axle is still.
    air(s,7.026,.53,1.14,410,1220,.14)
    boom(s,7.101,48,1.78,1.51)
    s.save(-9.45,2.81,.49)

def safe():
    s=Scene('lamp-near',6,True)
    t=clock(6)
    y=noise(t,95,380)+.47*noise(t,441,1360)+.17*noise(t,1900,4800)
    s.add(0,y*(.79+.14*noise(t,2,12)))
    for i in range(116):
        at=u(0,6)
        air(s,at,u(.011,.085),u(.12,.72),460,4700,.12,u(-.42,.42))
        if i%4==0:
            hit(s,at,'oak',u(515,1100),.044,u(.22,.57),u(-.32,.32),.4)
    # Tiny gas pockets open in the wick in irregular, close pairs.
    for _ in range(15):
        at=u(0,6)
        for delta,g in [(0,u(1.34,2.47)),(u(.014,.045),u(.58,1.11))]:
            air(s,at+delta,u(.012,.035),g,1170,5160,.075,u(-.32,.32))
            hit(s,at+delta,'oak',u(380,650),.047,g*.57,0,.24)
    s.save(-28,.48,.08)
    s=Scene('lamp-lit',2.2)
    rub(s,0,.17,.38,970,0,92,.74,.82)
    air(s,.056,1.44,.31,163,1123,.15)
    air(s,.083,.42,.14,1350,4980,.09)
    panpair(s,.38,1.76,.56,589)
    s.save(-20,1.45,.33)
    for wake in (False,True):
        s=Scene('wake' if wake else 'rest',2.4 if wake else 1.8)
        cloth(s,0,1.28,.25)
        hit(s,.21,'lead',111,.43,.51,-.28,.92)
        if wake:
            air(s,0,1.1,.29,370,0,.55,0,1190)
            throat(s,.12,.85,.27,116,[0,.73,.62,1.08,1,.74],grain=.41)
            rub(s,.54,.63,.34,270,.21,43,.67,.89)
            panpair(s,.81,1.5,.52,589)
        else:
            hit(s,.42,'oak',178,.52,.74,.32,.5)
            hit(s,.47,'iron',246,.79,.31,.23,.65)
            air(s,.53,1.22,.19,940,0,.25,0,302)
            throat(s,.51,1,.21,87,[0,1.16,1,.74],grain=.46)
        s.save(-22,1.1,.24)

def load():
    for i in range(3):
        s=Scene('weight'+str(i+1),.9)
        air(s,0,.38,.25,610,0,.68,0,182)
        cloth(s,0,.59,.13)
        at=u(.225,.289)
        hit(s,at,'lead',u(123,146),.52,.88,0,.68)
        boom(s,at,73,.55,.81)
        rub(s,at+.04,.39,.21,143,.14,28,.79,.44)
        hit(s,at+.009,'lead',u(373,437),.42,.64,-.13,.71)
        hit(s,at+.062,'lead',u(466,596),.26,.36,.14,.93)
        cloth(s,at,.45,.18)
        rub(s,at+.026,.48,.35,445,.1,31,.57,.82,.07)
        air(s,at,.35,.29,370,960,.17)
        s.save(-20.9,.79,.17)
    for i in range(2):
        s=Scene('weight-left'+str(i+1),1.6)
        rub(s,0,.4,.42,247,0,43,.53,.67)
        for k in range(7):
            at=.2+k*.078*u(.86,1.21)
            hit(s,at,'lead',u(85,232),.64,1-.117*k,u(-.36,.36),.57)
        boom(s,.21,52,.84,.93)
        air(s,.29,1.26,.114,315,0,.32,0,1110)
        s.save(-19,1.6,.33)
    s=Scene('weight-back',1.5)
    bits(s,0,.42,.36,'lead',235,12)
    air(s,0,.91,.25,174,0,.66,0,590)
    hit(s,.63,'lead',111,.71,.82,0,.42)
    boom(s,.63,61,.86,.86)
    panpair(s,.69,.8,.21,587)
    s.save(-18,1.25,.29)
    s=Scene('grow',1.6)
    hit(s,0,'lead',135,.68,.62,0,.53)
    rub(s,0,1.26,.35,239,0,37,.39,.61)
    air(s,.14,1.45,.18,95,526,.51)
    throat(s,.24,1.34,.5,92,[0,.69,.55,1,1,1.19],grain=.08)
    boom(s,.91,69,.69,.63)
    s.save(-18.6,1.6,.33)
    s=Scene('found',1)
    cloth(s,0,.52,.21)
    rub(s,0,.36,.29,493,-.22,64,.76,.86)
    hit(s,.28,'oak',327,.34,.46,.13,.47)
    hit(s,.35,'pan',438,.64,.34,.1,.82)
    s.save(-23,1.1,.27)

def passage():
    s=Scene('door',2.6)
    rub(s,0,.32,.36,97,0,25,.82,.49)
    hit(s,0,'oak',141,.28,.31,0,1)
    hit(s,.3,'oak',84,.93,1.15)
    boom(s,.3,67,.8,.84)
    hit(s,.329,'iron',232,.66,.43,.19,.59)
    rub(s,.34,2.2,.52,193,-.2,31,.55,.31)
    rub(s,.37,2.04,.39,83,.3,18,1.33,.67)
    bits(s,.42,1.02,.11,'oak',461,11)
    s.save(-18,1.71,.29)
    for i in range(2):
        s=Scene('door-shut'+str(i+1),.6)
        hit(s,0,'oak',u(105,126),.49,.91)
        hit(s,.064,'iron',254,.43,.47,.17,.24)
        hit(s,.142,'oak',168,.34,.57,-.15)
        bits(s,.07,.124,.2,'iron',401,5)
        s.save(-21,.86,.19)
    s=Scene('bar',1.4)
    rub(s,0,.54,.46,179,0,29,2.31,.59)
    hit(s,.32,'iron',190,.62,.55,-.25,.48)
    hit(s,.49,'oak',142,.42,.47)
    hit(s,.74,'oak',93,.64,1.1,.32)
    boom(s,.74,63,.65,.87)
    hit(s,.88,'iron',288,.49,.51,.23)
    hit(s,1.02,'oak',146,.31,.3,.21)
    s.save(-17,1.16,.28)
    s=Scene('lift',8,True)
    s.add(0,noise(clock(8),51,227),.215)
    for i in range(16):
        at=i*.5+u(-.033,.033)
        hit(s,at,'oak',u(82,114),.65,u(.32,.52),.12,.86)
        rub(s,at-.24,.73,.41,u(86,117),-.21,18,u(.73,1.29),.57)
        rub(s,at,.59,.26,u(216,269),.19,50,.78,.7)
        bits(s,at,.41,.095,'oak',308,3)
    s.save(-25,1.93,.32)
    s=Scene('lift-stop',.9)
    boom(s,0,57,.88,.95)
    hit(s,0,'oak',88,.83,1.04)
    hit(s,.087,'iron',166,.69,.41,.31,.41)
    hit(s,.17,'oak',117,.48,.38,-.18)
    rub(s,.1,.64,.33,186,0,19,.53,.6)
    fracture(s,.008,.54,.54,True)
    hit(s,.081,'oak',421,.54,.63,.17,.57)
    rub(s,.125,.68,.55,370,-.17,21,.71,.56)
    rub(s,.29,.53,.41,512,.28,34,1.12,.74)
    hit(s,.031,'oak',535,.57,.68,-.14,.42)
    air(s,.052,.5,.37,412,1140,.21)
    s.save(-16.8,1.3,.26,bass_db=1.1)
    s=Scene('too-light',1.3)
    hit(s,0,'oak',173,.46,.7,0,.34)
    rub(s,0,.38,.53,263,0,23,.54,.41)
    rub(s,.63,.36,.58,167,.13,27,2.24,.37)
    hit(s,.81,'iron',332,.47,.49,-.14,.42)
    hit(s,.942,'pan',487,.35,.41)
    s.save(-20,1.08,.22)
    s=Scene('too-heavy',1.2)
    hit(s,0,'oak',95,.46,.65,0,.39)
    rub(s,0,1.14,.72,114,-.16,18,2.33,.33)
    rub(s,.16,.98,.49,229,.16,29,2.21,.57)
    for at in (.46,.71,.83,.905,.97):
        hit(s,at,'oak',u(266,414),.17,.52)
        air(s,at,.083,.24,1370,5690,.04)
    s.save(-18.2,1.1,.24)
    s=Scene('mist',2)
    for p in [-.69,0,.69]:
        air(s,0,1.79,.17,280,0,.57,p,1900)
        air(s,.11,1.89,.24,690,0,.61,-p,82)
    cloth(s,.11,1.48,.18)
    boom(s,1.32,54,.66,.53)
    s.save(-20,1.14,.33)

def tied():
    for i in range(3):
        s=Scene('tied-near'+str(i+1),1.2)
        cloth(s,0,1.13,.26,u(-.31,.31))
        air(s,0,1.06,.21,460,0,.42,0,942)
        at=u(.37,.76)
        rub(s,at,.32,.29,468,.19,93,.7,.85)
        bits(s,at,.18,.157,'rock',534,5)
        s.save(-30,1.12,.27)
        s=Scene('tied-stone'+str(i+1),.45)
        for at,f,p in [(0,285,-.26),(u(.076,.128),214,.26)]:
            hit(s,at,'rock',f,.313,.88,p)
            bits(s,at,.09,.17,'rock',618,6,p)
            hit(s,at+.021,'rock',111,.25,.42,p,.9)
        s.save(-20.6,.65,.16)
    for i in range(2):
        s=Scene('tied-windup'+str(i+1),.7)
        air(s,0,.7,.49,u(704,821),0,.91,0,u(2040,2460))
        cloth(s,0,.58,.15,-.12)
        air(s,.025,.67,.28,1360,3610,.84)
        rub(s,.43,.27,.26,714,-.12,51,1.29,.82,.68)
        rub(s,.29,.41,.53,429,.1,47,1.97,.48,.52)
        air(s,.14,.56,.16,1440,3670,.75)
        s.save(-23,.84,.17)
        s=Scene('tied-dies'+str(i+1),1.8)
        rub(s,0,.126,.63,744,-.17,76,1.6,.8)
        hit(s,.024,'oak',517,.16,.62)
        hit(s,.19,'rock',231,.45,.72,.18)
        hit(s,.33,'rock',244,.36,.38,.13)
        air(s,.04,1.72,.23,415,0,.23,-.13,2430)
        throat(s,.09,1.5,.52,u(150,187),[0,.95,.28,.84,1,1.8],shape=1.17,grain=.35)
        s.save(-21.8,2.2,.38)

def collapse(s,at,g,n=5):
    for k in range(n):
        t=at+.096*k*u(.85,1.08)
        hit(s,t,'lead',u(82,169),.66,g*(1-.79*k/n),u(-.33,.33),.37)
        bits(s,t,.13,.16*g,'rock',430,4)
    boom(s,at,56,.83,g)

def laden():
    for i in range(4):
        s=Scene('laden-step'+str(i+1),.5)
        hit(s,0,'rock',u(92,123),.43,.92,0,.58)
        boom(s,0,u(59,72),.47,.78)
        hit(s,u(.053,.092),'lead',u(149,188),.38,.52,.1,.45)
        rub(s,.057,.39,.28,162,-.15,32,.64,.72)
        bits(s,.025,.2,.14,'rock',493,5)
        fracture(s,.006,.33,.29)
        hit(s,u(.066,.086),'lead',u(373,487),.28,.45,.16,.61)
        rub(s,.08,.39,.37,483,-.17,46,.57,.82)
        air(s,.012,.32,.34,414,1400,.17)
        s.save(-21.8,.89,.19,bass_db=1.1)
    for i in range(2):
        s=Scene('laden-windup'+str(i+1),1)
        hit(s,0,'lead',136,.57,.45)
        rub(s,0,.97,.48,117,.19,28,1.86,.49,.39)
        for t in (.1,.35,.67):
            hit(s,t,'lead',u(185,256),.33,.34,-.18,.4)
        air(s,.037,.77,.24,225,745,.64)
        cloth(s,.04,.57,.13)
        rub(s,.16,.84,.46,244,-.13,22,1.52,.58,.59)
        for at in (.32,.64,.83):
            hit(s,at,'lead',u(307,397),.34,.31,.1,.54)
        air(s,.68,.32,.24,352,917,.89)
        air(s,.51,.49,.36,86,491,.945)
        rub(s,.755,.245,.41,212,.03,36,1.85,.36,.67)
        s.save(-19,.79,.18)
        s=Scene('laden-blow'+str(i+1),.8)
        boom(s,0,u(47,57),.79,1.32)
        hit(s,0,'rock',101,.76,1.13,-.12,.19)
        hit(s,.024,'lead',159,.67,.85,.19,.34)
        bits(s,.033,.46,.24,'rock',483,23)
        air(s,0,.64,.27,85,724,.09)
        fracture(s,.002,.59,.81)
        plates(s,.018,.74,1.24)
        air(s,.033,.61,.44,431,1760,.18)
        boom(s,.082,63,.68,.79)
        s.save(-14,1.3,.29)
        s=Scene('laden-topple'+str(i+1),1.6)
        for at in (0,u(.22,.32)):
            hit(s,at,'rock',111,.4,.48,.18,.53)
        rub(s,.08,.63,.48,226,-.18,26,.44,.53)
        throat(s,.12,.57,.57,83,[0,1.36,1,.76])
        collapse(s,.7,1.06,4)
        rub(s,.16,.54,.32,532,.23,47,.67,.76,.56)
        fracture(s,.7,.71,.57)
        plates(s,.725,.83,.93)
        boom(s,.745,62,.82,1.14)
        s.save(-15.7,1.5,.32,bass_db=1.4)
        s=Scene('laden-dies'+str(i+1),2.2)
        rub(s,0,.76,.38,154,0,17,.56,.41)
        throat(s,0,1.22,.63,u(73,89),[0,1.18,.38,1.07,1,.57],grain=.24)
        collapse(s,.42,.94,9)
        hit(s,1.56,'lead',128,.58,.43,.18,.59)
        s.save(-19.3,1.9,.36)

def hook():
    for i in range(2):
        s=Scene('hook-windup'+str(i+1),.9)
        rub(s,0,.89,.17,352,-.1,38,1.58,.49)
        axle=u(283,332)
        for k,(at,d) in enumerate([(0,.36),(.31,.28),(.55,.208),(.728,.172)]):
            p=(-1)**k*.36
            air(s,at,d,.32+k*.051,407+47*k,0,.81 if k==3 else .52,p,u(997,1319))
            hit(s,at+.38*d,'iron',axle+9*k,d*.89,.47,p,.34)
            rub(s,at+.14*d,.75*d,.14,1240,p,87,.68,.66)
        s.save(-23.2,.97,.21)
        s=Scene('hook-throw'+str(i+1),.7)
        hit(s,0,'iron',u(476,539),.61,.51,-.31)
        air(s,0,.56,.51,1880,0,.24,.32,317)
        rub(s,.14,.49,.46,854,.34,88,.53,.77)
        s.save(-24.5,1.27,.27)
        s=Scene('hook-dies'+str(i+1),1.5)
        cloth(s,0,.71,.21)
        boom(s,0,83,.62,.82)
        hit(s,.042,'oak',123,.42,.51)
        for t,p in [(u(.27,.44),-.37),(u(.73,.86),.37)]:
            hit(s,t,'iron',u(224,321),.62,.71,p)
            hit(s,t+.113,'iron',467,.34,.24,p)
            rub(s,t+.02,.35,.31,403,p,52,.64,.78)
        s.save(-20.5,1.62,.31)
    s=Scene('hook-caught',.9)
    hit(s,0,'iron',381,.52,.85)
    hit(s,.029,'lead',134,.47,.71)
    rub(s,.073,.81,.64,275,.11,87,.49,.84)
    cloth(s,.16,.73,.31)
    bits(s,.17,.56,.17,'rock',459,16)
    s.save(-18.2,.8,.15)
    for i in range(4):
        s=Scene('notice'+str(i+1),.6)
        # A collar turns. The intake catches abruptly and leaks away.
        p=(-1)**i*.25
        cloth(s,0,.33,.21,-p)
        rub(s,0,.21,.23,315,0,37,1.49,.84)
        at=[.099,.059,.13,.076][i]
        air(s,.016,.17+at,.28,484,0,.75,p,u(1007,1516))
        air(s,at,.36,.19,490,1850,.16,p)
        rub(s,at+.041,.16,.19,u(229,337),p,26,.71,.76)
        cloth(s,at+.08,.36,.09,p)
        s.save(-20.6,1.03,.25)

def old_man(s,i):
    # One current of breath. Short clusters have their own stress and pitch
    # resets, but keep the same larynx through the rests between syllables.
    phrases=[
        [(0,.23,.58,91),(.16,.35,1,106),(.46,.21,.59,94),(.60,.36,.74,86),
         (1.14,.23,.48,88),(1.30,.39,.86,99),(1.61,.48,.55,79)],
        [(0,.34,.8,94),(.27,.31,.61,84),(.71,.18,.47,87),(.82,.31,.97,103),
         (1.07,.22,.6,95),(1.22,.24,.57,88),(1.4,.45,.78,91),(1.77,.33,.4,76)],
        [(0,.18,.44,86),(.12,.29,.91,98),(.34,.24,.65,92),(.52,.37,.8,85),
         (.83,.34,.49,79),(1.34,.39,.89,101),(1.66,.41,.64,88)],
        [(0,.29,.65,85),(.22,.42,1,101),(.59,.25,.47,88),(1,.32,.66,96),
         (1.25,.18,.49,92),(1.36,.36,.86,101),(1.66,.46,.58,87)]][i]
    t=clock(2.2)
    env=np.zeros_like(t)
    breath=np.zeros_like(t)
    contour=[]
    for at,d,g,f in phrases:
        v=(t-at)/d
        env+=g*curve(v,0,0,.16,.46,.31,.97,.5,1,.74,.64,1,0)
        breath+=g*curve(v,-.12,0,.08,1,.29,.32,.58,.46,.88,.74,1.19,0)
        contour.extend([at+.15*d,f*.94,at+.41*d,f*1.03,at+.79*d,f*.955])
    rate=curve(t,*contour)*(1+.022*flutter(t,11)+.026*flutter(t,95))
    cycles=np.cumsum(rate,dtype='d')/SR
    age=(cycles%1).astype('f')
    # Rounded glottal pulse. Unsteady closure and turbulent leakage replace
    # regular vibrato. Broad fixed cavities behind closed lips obscure vowels.
    opening=np.clip(.63+.077*flutter(t,17)+.042*flutter(t,73),.46,.81)
    pulse=sin(2*pi*np.minimum(1,age/opening))*(.4+age/opening)
    amp=np.clip(.76+.21*flutter(t,46)+.12*flutter(t,96),.09,1.16)
    src=pulse*amp*env + noise(t,120,1650)*(.21*breath+.047*env)
    src*=window(t,.022,.12)
    f=np.fft.rfftfreq(len(t),1/SR)
    wall=(.54+.98*exp(-.5*((f-315)/96)**2)+1.46*exp(-.5*((f-572)/154)**2))
    wall/=sqrt(1+(f/916)**6)
    s.add(0,np.fft.irfft(np.fft.rfft(src)*wall)*window(t,.008,.06))
    air(s,0,2.19,.037,155,704,.29)
    air(s,[.89,.51,1.09,.79][i],.31,.089,260,980,.59)


def farewell(s):
    inflections=[
        [0,.94,.19,1.21,.46,1.11,.77,.87,1,.92],
        [0,.86,.4,1.09,.73,1.17,1,.95],
        [0,1.17,.37,1.06,.53,.87,.72,.98,1,.81]]
    segments=[(0,1.21,83,1),(.85,1.34,106,.71),(1.84,1.52,147,.38)]
    for j,(at,d,f,g) in enumerate(segments):
        contour=inflections[j]
        throat(s,at,d,g,f,contour,shape=.81+j*.14,grain=.095)
        throat(s,at+.031,d,g*.37,f*.507,contour,shape=.68+j*.11,grain=.12)
        air(s,at,d,g*.071,127,667,.41)
    air(s,0,3.5,.107,227,0,.45,.14,2210)

def roll(s,at,d,g,f,p):
    # Contact intervals shorten, then merge as the weight rocks to a stop.
    for k,b in enumerate((0,.28,.47,.61,.72,.805,.87,.92)):
        hit(s,at+d*b,'lead',f,d*(.35-.025*k),g*.68**k,p,.36)
    rub(s,at+.23*d,d*.76,g*.21,f*1.31,p,21,.84,.8)

def gate():
    for i in range(4):
        s=Scene('gate-voice'+str(i+1),2.2)
        old_man(s,i)
        s.save(-22.9,2.19,.31)
    for i in range(3):
        s=Scene('gate-step'+str(i+1),.9)
        boom(s,0,u(38,48),.89,1.22)
        hit(s,0,'oak',76,.76,.8,0,.71)
        hit(s,.043,'rock',u(95,124),.68,.74,.17,.46)
        hit(s,u(.13,.19),'lead',146,.56,.46,-.23,.64)
        bits(s,.13,.56,.12,'rock',347,13)
        air(s,0,.87,.22,55,314,.19)
        rub(s,.028,.41,.28,284,0,49,.67,.72)
        hit(s,.047,'lead',341,.35,.32,.08,.42)
        air(s,0,.37,.61,654,0,.09,0,259)
        rub(s,.048,.62,.54,413,.2,21,.71,.57,.07)
        hit(s,.038,'oak',382,.55,.55,.08,.76)
        swallowed(s,u(.115,.147),.54,61,1.34)
        boom(s,.122,u(48,57),.77,1.22)
        s.save(-20.6,2.32,.4)
        s=Scene('gate-spill'+str(i+1),2.4)
        hit(s,0,'lead',93,.61,.92)
        rub(s,0,.48,.41,149,0,45,.67,.67)
        for k in range(16):
            t=u(.064,1.18)
            f=u(83,329)
            roll(s,t,u(.41,1.03),u(.31,.67)*(1-t*.46),f,u(-.63,.63))
        roll(s,1.71,.63,.39,307,-.32)
        s.save(-18,1.8,.27)
        s=Scene('gate-drift'+str(i+1),1.6)
        side=[-.4,.34,-.23][i]
        air(s,0,1.49,.21,u(134,223),0,.33,side,491)
        air(s,.115,1.47,.29,629,0,.48,-side,u(142,209))
        cloth(s,.12,1.22,.129,-side)
        air(s,.21,1.35,.137,814,0,.41,side,1410)
        throat(s,.09,1.21,.21,138,[0,.82,.41,1.25,1,.78],grain=.37)
        s.save(-26,2.13,.45)
    for i in range(2):
        s=Scene('gate-slam'+str(i+1),1.4)
        boom(s,0,u(39,45),1.37,1.88)
        hit(s,0,'rock',84,1.1,1.46,0,.24)
        hit(s,.035,'lead',123,1.04,1.06,.23,.45)
        boom(s,.073,61,1.1,.87,-.19)
        hit(s,.096,'oak',98,.78,.82,-.28,.58)
        bits(s,.09,.86,.35,'rock',452,37)
        air(s,0,1.37,.5,58,352,.105)
        air(s,.021,.83,.24,251,1561,.067)
        # Soft compression first. The far edge of the floor springs up,
        # breaking in two directions before the load inside tumbles down.
        air(s,0,.42,.96,768,0,.07,0,204)
        fracture(s,.032,.84,.92)
        fracture(s,.097,.68,.63,True)
        boom(s,.208,42,1.18,1.19)
        air(s,.155,1.17,.52,351,1500,.12)
        rub(s,.30,.99,.68,403,-.28,19,.72,.64)
        swallowed(s,u(.157,.183),.97,206,2.96)
        air(s,.177,.29,.84,397,1230,.34)
        s.save(-11.1,2.56,.48)
        swipe(i+1)
    s=Scene('gate-dies',5)
    farewell(s)
    roll(s,3.6,1.31,.94,257,.17)
    s.save(-17.6,2.35,.36)

# Attack cues. A moving turbulent band can be made narrow enough for a
# cavity or wide enough for cloth, without turning a glide into a pure tone.
def cavity(t,hz,width):
    ph=phase(hz*(1+.013*flutter(t,19)+.007*flutter(t,57)))
    return noise(t,2,width)*sin(ph)+noise(t,2,width)*np.cos(ph)

def warn(s,*points,target=-19.22):
    # Set the gesture in the audible mids. Average across several cycles of
    # flutter, leaving the individual fibres, slips and closures intact.
    t=clock(s.d)
    f=np.fft.rfftfreq(len(t),1/SR)
    mid=np.fft.irfft(np.fft.rfft(s.x.mean(0))*(f>=300),len(t))
    e=np.cumsum(np.r_[0.,mid**2],dtype='d')
    a=np.arange(0,len(t)+441,441)
    lo=np.maximum(0,a-1323)
    hi=np.minimum(len(t),a+1323)
    power=(e[hi]-e[lo])/(hi-lo)
    gain=(power+.06*power.mean())**(-.43)
    s.x*=np.interp(t,a/SR,gain)*curve(t,*points)*rise(t,.006)
    # The blow is a separate event. Let the air run right to the handoff.
    s.save(target,.61,.105,phone=True,warning=True)

def gulp():
    s=Scene('gulp-windup',1.1)
    t=clock(s.d)
    # A constriction giving way twice. The small front cavity opens onto
    # a much larger one. The ragged valve slows as the mouth opens.
    bore=curve(t,0,1540,.066,1250,.155,755,.2,946,.31,623,.55,543,.7,668,1.1,358)
    valve=phase(38*exp(-3*t)+12+3*flutter(t,14))
    suck=(.22+.78*(.5+.5*sin(valve))**.65)*(1+.18*flutter(t,44))
    s.add(0,(cavity(t,bore,94)+.47*cavity(t,bore*1.34+815,168))*suck)
    s.add(0,(.45*cavity(t,bore*.32,76)+.32*noise(t,66,246))*(.42+t))
    s.add(0,noise(t,580,2520)*(.09+.19*t)*(1+.28*flutter(t,36)))
    # Loose paper and grit are sucked past both ears, then swallowed up.
    for i in range(13):
        at=u(.07,.935)
        d=u(.047,.156)
        q=clock(d)
        x=sweep(q,u(860,1600),u(2600,3800),.46)
        s.add(at,x*window(q,d*.91,.007)*(1+.41*flutter(q,93)),.098,(-1)**i*u(.4,.8))
    warn(s,0,.36,.08,.63,.169,.41,.25,.59,.34,.18,.53,.42,.67,.29,
         .89,.52,1,.77,1.1,1.17)

def draw(s,*points,crest=None,width=.82,trim=0):
    # Control the sustained sound, leaving the brief catches of the weave
    # alone. Points specify time and mono RMS in dBFS above 300 Hz.
    t=clock(s.d)
    f=np.fft.rfftfreq(len(t),1/SR)
    mid=np.fft.irfft(np.fft.rfft(s.x.mean(0))*(f>=300),len(t))
    e=np.cumsum(np.r_[0.,mid**2],dtype='d')
    a=np.arange(0,len(t)+1,441)
    lo,hi=np.maximum(0,a-882),np.minimum(len(t),a+882)
    power=(e[hi]-e[lo])/(hi-lo)
    gain=1/sqrt(power+.008*power.mean())
    s.x*=np.interp(t,a/SR,gain)*10**((curve(t,*points)+trim)/20)*rise(t,.004)
    s.save(None,.56,.082,width,warning=crest is None,crest=crest)

def swipe(i):
    s=Scene('gate-swipe'+str(i),.8)
    t=clock(s.d)
    # A heavy pressure wave held below the cloth. Air separates from the
    # leading edge and folds back down in pitch as the hand goes by.
    f=curve(t,0,476,.17,718,.26,1040,.28,1120,.33,647,.51,385,.8,246)*u(.96,1.04)
    body=cavity(t,139+.084*f,86)+.39*noise(t,62,339)
    wake=cavity(t,f,226)+.46*cavity(t,f*1.86,343)+.19*noise(t,960,2890)
    # A fold on the forearm catches the air before the pressure maximum.
    wake+=cavity(t,2.28*f+740,324)*(.53-.32*rise(t,.27))*(1+.18*flutter(t,48))
    hem=cavity(t,3460-2800*np.minimum(t,.21),267)
    wake+=hem*curve(t,0,.84,.070,.84,.14,.17,.21,0)
    y=.86*body+wake*(.87+.13*flutter(t,32))
    pan=curve(t,0,-.54,.20,-.33,.26,0,.30,0,.42,.48,.8,.55)*(-1)**i
    s.x[0]=y*sqrt(1-pan)
    s.x[1]=y*sqrt(1+pan)
    # Bring the room to centre too as the hand crosses the listener.
    width=.82*rise(abs(t-.28)-.012,.022)
    draw(s,0,-27,.09,-25,.16,-23.3,.217,-22.6,.253,-21,.27,-18,
         .28,-14,.29,-18,.32,-21,.44,-26,.61,-33,.8,-51,crest=.28,width=width,trim=(i-1)*1.22)

def swoop(i):
    s=Scene('swoop-windup'+str(i),.75)
    t=clock(s.d)
    # Two stretching seams part in pitch over a widening rush of air.
    strain=curve(t,0,1340,.08,1640,.15,1680,.29,1990,.56,2190,.75,2560)*u(.98,1.02)
    for side in (-1,1):
        hz=strain*(1+side*(.024+.104*t))
        x=cavity(t,hz,98)+.48*cavity(t,hz*1.49,174)
        x*=.76+.22*sin(phase(59+48*t+13*flutter(t,28)))
        s.add(0,x,.72,.38*side)
    s.add(0,cavity(t,strain*.49,256)*(.21+.63*t))
    s.add(0,noise(t,720,2840)*(.112+.34*t)+noise(t,129,596)*(.17+.79*t))
    rub(s,0,.24,.32,383,.22,79,2,.62,.035)
    draw(s,0,-21,.045,-18.6,.12,-20.4,.22,-20,.31,-21,.48,-19.6,
         .63,-18.6,.702,-17.1,.75,-13.8)

def drop():
    s=Scene('drop-windup',1.4)
    t=clock(s.d)
    # The hems lift first. A thinner upper fold peels away from the body.
    lift=curve(t,0,486,.07,752,.155,1360,.26,2460,.51,3080)
    hem=curve(t,0,2020,.14,2980,.29,3620,.55,2920)
    up=cavity(t,lift,124)+.47*cavity(t,lift*.68,151)+.22*noise(t,315,1690)
    up+=cavity(t,hem,371)*(.97-.64*rise(t,.31))*(1+.16*flutter(t,60))
    s.add(0,up*(t<.62))
    s.add(0,cavity(t,lift*.28,88)*(t<.62),.59,-.27)
    cloth(s,.029,.39,.26,.36)
    # Air below the falling body deepens while the outer stream brightens.
    fall=curve(t,.7,2120,.92,1740,1.18,878,1.4,367)
    down=cavity(t,fall,239)+.57*cavity(t,fall*.59,182)
    edge=cavity(t,2250+1460*(t-.85),519)*(.43+.51*rise(t-.85,.55))
    s.add(0,(down+edge+.21*noise(t,410,2500)+.66*noise(t,52,331))*(t>.62))
    draw(s,0,-21,.06,-20,.21,-18.6,.34,-20,.48,-26,.53,-34,.555,-90,.811,-90,.836,-36,
         .85,-29,.947,-24,1.13,-21.5,1.27,-19,1.35,-16.8,1.4,-12.9)

def billow():
    s=Scene('billow-windup',.8)
    t=clock(s.d)
    # Air fills the two halves of the canopy out of phase. The rim tightens
    # before the deeper membrane takes over, keeping a body in the mono sum.
    skin=curve(t,0,323,.19,374,.28,363,.54,406,.8,449)
    for side in (-1,1):
        f=skin*(1+.031*side+.027*flutter(t,17))
        rim=cavity(t,3.68*f,109)*(1.1-.64*t)+.59*cavity(t,7.2*f,298)
        x=cavity(t,f,41)+rim+.77*cavity(t,.44*f,54)
        s.add(0,x*(.68+.27*sin(phase(7+5*t)+side*1.12)),.8,.84*side)
    s.add(0,noise(t,105,491)*.32+noise(t,720,1840)*.089)
    for at in (.032,.18,.315,.51,.63):
        air(s,at,.16,.27,700,0,.29,u(-.6,.6),298)
    s.add(0,noise(t,319,1010)*rise(t-.65,.15)**2,.66)
    draw(s,0,-22,.06,-20.8,.153,-18.8,.233,-22,.335,-21,.49,-19.7,
         .6,-20,.72,-18,.8,-14.1,width=.98)

def snatch(i):
    last=i==0
    s=Scene('slap-last' if last else 'slap-windup'+str(i),.8 if last else .45)
    t=clock(s.d)
    side=u(.26,.56)*(-1)**i
    folds=.78+.16*flutter(t,93)+.09*flutter(t,199)
    if last:
        # A longer double tug pulls a low seam tight almost immediately.
        # Two neighbouring cloth modes beat gently through the held stretch.
        f=curve(t,0,546,.06,724,.104,674,.19,911,.35,1027,.46,998,.63,1022,.8,1385)
        pull=cavity(t,f*4.2,372)+.58*cavity(t,f*2.82,247)
        s.add(0,pull*folds*curve(t,0,2.23,.06,.66,.13,1.25,.26,.33,.57,.19,.8,.60),1,side)
        held=cavity(t,f,74)+.74*cavity(t,f*.56,37)+.32*cavity(t,f*1.51,89)
        s.add(0,held*(.82+.15*flutter(t,33)),.96,-side)
        s.add(0,cavity(t,1.93*f,105)*window(t,.32,.14),.31,side)
        for r in (.54,.553):
            bend=phase(f*r*(1+.011*flutter(t,27)))
            s.add(0,(sin(bend)+.43*sin(2.08*bend))*window(t,.25,.18),.45)
        rub(s,.09,.584,.53,317,-side,34,1.53,.42,.08)
        draw(s,0,-19,.03,-16.4,.089,-21.3,.161,-17.2,.286,-19,.348,-19.6,
             .445,-22.3,.584,-22,.66,-19.8,.732,-17.8,.8,-13.8)
    else:
        # Broad, shifting folds instead of a continuous high noise floor.
        k=u(.116,.145)
        f=curve(t,0,2730,.03,3330,.078,2590,k,3580,.22,2770,.34,3020,.45,3690)*u(.96,1.04)
        shear=cavity(t,f,424)+.57*cavity(t,f*1.19,455)
        flap=cavity(t,f*.36,191)+.55*noise(t,145,743)
        s.add(0,shear*folds,.84,side)
        s.add(0,flap*curve(t,0,.34,.04,.41,.08,.61,k,.44,.22,.77,.35,.75,.45,.69),.85,-side)
        rub(s,.05,.322,.42,u(570,675),-side,97,.61,.89,.12)
        draw(s,0,-18.8,.029,-16.1,.071,-20.1,k,-16.7,k+.047,-19.1,
             .265,-19,.315,-18.5,.396,-17.2,.45,-13.5)

def palm(i):
    s=Scene('slap'+str(i),.4)
    t=clock(s.d)
    p=.53*(-1)**i
    # A broad moving pressure front with a wake separating off each edge.
    f=curve(t,0,1770,.079,1510,.12,1080,.24,479,.4,295)*u(.96,1.06)
    front=cavity(t,f,411)+.57*noise(t,136,825)+.33*noise(t,1680,4220)
    front*=curve(t,0,.13,.065,.52,.092,.76,.1,1.42,.109,.71,.136,.48,.26,.27,.4,0)
    s.add(0,front*rise(t,.005)*(1-rise(t-.068,.077)),1,-p)
    s.add(0,front*rise(t-.068,.077),1,p)
    air(s,.109,.266,.31,620,0,.27,p,209)
    cloth(s,.125,.253,.235,p)
    s.save(-19.19,.69,.13,phone=True,crest=.1)

def reap(i):
    s=Scene('reap-windup'+str(i),.5)
    t=clock(s.d)
    # One continuous draw. Rasp drives the two close iron modes, with a
    # brighter scrape moving along the length of the hook.
    steel=u(881,913)
    tooth=phase(77+81*t+17*flutter(t,49))
    contact=.22+.78*(.5+.5*sin(tooth))**2
    for ratio,g in [(1,1),(1.057,.87),(1.91,.7),(2.69,.47),(4.17,.34)]:
        f=steel*ratio
        ring=cavity(t,f*(1+.011*t),17+5*ratio)
        s.add(0,ring*(.37+.63*contact),g,u(-.31,.31))
    s.add(0,(sweep(t,596,2510,.49)+.45*noise(t,1900,5700))*contact,.77)
    rub(s,0,.489,.84,212,.14,64,1.49,.55,.14)
    warn(s,0,.27,.04,.49,.095,.57,.176,.32,.262,.54,.357,.45,.455,.91,.5,1.18)

def knees(i):
    s=Scene('heave-knees'+str(i),.4)
    t=clock(s.d)
    # Overlapping plates travel down together and bind. Leave the final
    # impact to the later attack, with only the grind of lead here.
    load=curve(t,0,829,.09,683,.23,489,.4,332)
    for k in range(5):
        f=(load+32*k)*u(.98,1.015)
        lock=.13+.87*(.5+.5*sin(phase(23+8*t+4*flutter(t,18))+.33*k))**3
        metal=cavity(t,f,33)+.63*cavity(t,f*4.71,65)+.81*cavity(t,f*.23,31)
        s.add(0,metal*lock,.53,u(-.32,.32))
    s.add(0,noise(t,130,695)*.32+.18*noise(t,1100,2820))
    for j in range(5):
        hit(s,.041+j*.012,'lead',u(136,208),.25,.45,u(-.31,.31),.68)
    warn(s,0,.28,.061,.68,.112,.61,.148,.16,.224,.43,.29,.53,.4,1.26)

def drag(i):
    s=Scene('tied-drag'+str(i),.45)
    t=clock(s.d)
    # The orbit tightens. The same patch of rough stone catches on every
    # turn. The rope pulls steadily underneath the intermittent grit.
    path=phase(u(3.9,4.4)+24*t)
    bite=(.5+.5*sin(path))**2
    grit=cavity(t,2420-950*t,338)+.36*noise(t,2140,5520)
    grit*=.66+.34*np.tanh(flutter(t,288))
    for side in (-1,1):
        s.add(0,grit*(.5+.47*side*np.cos(path)),1,.61*side)
    rub(s,0,.45,.29,367,-.22,82,1.92,.54,.092)
    s.add(0,cavity(t,543+988*t,93)*(.22+.16*t)+noise(t,309,845)*.21)
    s.x[:]=np.tanh(.83*s.x)*(.35+.65*bite)
    warn(s,0,.39,.066,.71,.145,.35,.262,.51,.36,.54,.45,1.27)

def projectile(i):
    s=Scene('thrown-lead'+str(i),.6)
    t=clock(.31)
    side=.56*(-1)**i
    pitch=curve(t,0,584,.124,533,.178,351,.31,277)
    spin=phase(u(24,29)*(1-.92*t))
    lump=(cavity(t,pitch,49)+.52*cavity(t,pitch*2.18,79)+.37*noise(t,240,1140))
    lump*=(.14+.86*rise(t,.126))*window(t,.006,.17)*(.61+.37*sin(spin))
    s.add(0,lump*(1-rise(t-.06,.14)),.8,-side)
    s.add(0,lump*rise(t-.06,.14),.8,side)
    at=u(.279,.289)
    hit(s,at,'rock',286,.27,1.04,side,.21)
    hit(s,at+.006,'lead',143,.29,1.13,side,.47)
    boom(s,at,81,.265,.68,side)
    bits(s,at+.014,.151,.45,'rock',695,12,side)
    hit(s,at+.107,'lead',172,.16,.42,side,.39)
    s.save(-19.28,.81,.19,phone=True)

def attacks():
    gulp()
    drop()
    billow()
    snatch(0)
    for i in (1,2,3):
        snatch(i)
        palm(i)
    for i in (1,2):
        swoop(i)
        reap(i)
        knees(i)
        drag(i)
        projectile(i)

# Under load, separate the sound of the strained material from the motion
# of the loose weights. Keep the centre channel readable on a single speaker.
def stamp(i):
    s=Scene('stamp-windup'+str(i),.65)
    t=clock(s.d)
    side=(-1)**i*.62
    # The sole peels off in two attempts. The sealed space under it opens
    # downwards in pitch, then vents through a fringe of breaking grit.
    seal=curve(t,0,565,.069,419,.12,493,.2,318,.27,190)*u(.984,1.016)
    peel=.31+.69*(.5+.5*sin(phase(33-26*t+4*flutter(t,21))))**2
    tear=cavity(t,seal,34)+.48*cavity(t,seal*.37,31)+.73*cavity(t,2290-496*t,83)
    s.add(0,tear*peel*(1-rise(t-.17,.105)),1,-side)
    bits(s,.114,.09,.091,'rock',600,11,-side)
    air(s,.134,.142,.21,450,1750,.53,-side)
    # Lead moves across the hips in a single long rough slide.
    travel=rise(t-.217,.398)
    rattle=phase(18+49*travel+5*flutter(t,28))
    plate=curve(t,.2,707,.353,569,.496,622,.65,469)
    grind=cavity(t,plate,55)+.53*cavity(t,plate*2.18,84)+.77*cavity(t,plate*.19,34)
    grind=(grind*(.65+.32*sin(rattle))+.2*noise(t,149,804))*rise(t-.182,.09)
    s.add(0,grind*(1-travel),1,-side)
    s.add(0,grind*travel,1,side)
    for at in np.linspace(.264,.566,10):
        hit(s,at+u(-.016,.016),'lead',u(138,210),.17,.26,side*(at-.4)*4,.69)
    warn(s,0,.41,.046,.76,.098,.135,.15,.82,.193,.62,.246,.12,
         .344,.48,.45,.4,.545,.56,.599,.79,.65,1.32)

def belly():
    s=Scene('belly-windup',1.3)
    t=clock(s.d)
    # A column of strain, all on the centre line. The roar and the much
    # finer vibration of hundreds of weights both climb, stall and turn.
    height=curve(t,0,0,.26,.205,.71,.72,.96,1,1.063,1,1.18,.71,1.3,.08)
    chest=404+523*height**1.38
    pull=phase(29+17*height+4*flutter(t,13))
    load=.36+.64*(.5+.5*sin(pull))**1.7
    s.add(0,(cavity(t,chest,32)+.98*cavity(t,chest*.234,28))*load)
    s.add(0,cavity(t,2780+1010*height,111)*(.52-.29*height)*(.83+.17*flutter(t,77)))
    throat(s,0,1.22,.68,60,[0,.84,.33,1.2,.8,1.62,1,1.51],shape=.77,grain=.09)
    for _ in range(102):
        at=u(.012,.974)
        hit(s,at,'lead',u(105,235)*(1+.51*at),u(.09,.27),u(.038,.134),0,.61)
    s.add(0,(noise(t,59,503)+.59*cavity(t,chest*1.45,135))*rise(t-1.067,.23),.87)
    warn(s,0,.39,.072,.57,.16,.48,.252,.57,.46,.37,.79,.62,.952,.79,
         1.016,.23,1.087,.22,1.176,.52,1.3,1.23)

def spew():
    s=Scene('spew-windup',1.3)
    t=clock(s.d)
    # A constricted passage. Each lump rings briefly in the same throat,
    # and the space between them contracts until they roll continuously.
    pressure=rise(t,1.3)**1.52
    bore=664+561*pressure
    grain=.84+.16*flutter(t,68)
    wall=(cavity(t,bore,32)+.69*cavity(t,1830+459*pressure,68))*grain
    # A dry scrape at the bottleneck precedes each of the muted knocks.
    edge=cavity(t,2580+620*pressure,107)*(.67+.33*flutter(t,117))
    s.add(0,noise(t,61,294)*.48+cavity(t,121+58*t,33)*.46)
    s.add(0,edge*(.22-.07*pressure))
    s.add(0,wall*(.085+.44*pressure**4))
    at=.019
    while at<1.23:
        gap=.036+.116*(1-at/1.3)**1.32
        age=np.maximum(0,t-at)
        roll=rise(age,.005)*exp(-age/(.016+.048*gap))
        s.add(0,wall*roll,2.55)
        s.add(0,edge*exp(-((t-at+.009)/.014)**2),1.68)
        hit(s,at,'lead',u(191,227)*(1+.43*at),.138,.52,0,.52)
        at+=gap*u(.959,1.044)
    s.add(0,cavity(t,384+117*t,29)*rise(t-.41,.8),.26)
    warn(s,0,.39,.029,.79,.086,.25,.142,.39,.175,.94,.25,.23,.33,.34,
         .391,.58,.56,.36,.87,.46,1.072,.57,1.2,.68,1.3,1.35,target=-19.34)

def shove(i):
    s=Scene('shove-windup'+str(i),.45)
    t=clock(s.d)
    # A short tucked elbow. One dry contact between the two plate rims,
    # followed by their much lower, muffled vibration under pressure.
    at=u(.089,.098)
    bend=curve(t,0,548,.094,511,.21,538,.341,425,.45,400)*u(.99,1.01)
    lock=cavity(t,bend,27)+.69*cavity(t,bend*.29,31)
    s.add(0,lock*(.71+.22*flutter(t,55))+.16*noise(t,182,790))
    edge=cavity(t,2790-312*t,83)+.54*cavity(t,1467+77*t,52)
    s.add(0,edge*(.84+.24*flutter(t,104))*(1-.68*rise(t-.102,.13)),1,.26*(-1)**i)
    hit(s,at,'lead',358,.136,1.49,.09,.12)
    hit(s,at+.001,'lead',643,.096,.94,-.16,.09)
    cloth(s,.104,.286,.14)
    warn(s,0,.34,.039,.47,.069,.17,at,.85,at+.016,.77,.151,.17,.206,.31,
         .312,.48,.38,.74,.45,1.25,target=-19.34)

def rake(i):
    s=Scene('rake-windup'+str(i),.36)
    t=clock(s.d)
    # The point skips back over the grain. When it snags, the stone
    # goes quiet and the flexing shank takes over the sound.
    side=.33*(-1)**i
    scratch=curve(t,0,3540,.054,3210,.1,3370,.205,2650,.36,2360)*u(.976,1.022)
    skip=phase(137-207*t+29*flutter(t,92))
    burr=(.21+.79*(.5+.5*sin(skip))**2)*(.83+.24*flutter(t,440))
    tip=cavity(t,scratch,117)+.21*noise(t,2300,4870)
    s.add(0,tip*burr*(1-.9*rise(t-.18,.069)),1,side)
    flex=curve(t,0,1360,.202,1290,.255,1285,.36,1485)*u(.987,1.013)
    shank=cavity(t,flex,39)+.63*cavity(t,flex*1.057,27)+.74*cavity(t,flex*.38,44)
    s.add(0,shank*(.19+.46*rise(t-.211,.086))*(.66+.61*burr),1,-side)
    s.add(0,noise(t,125,409)*(.28+.72*burr),.26,-side)
    bits(s,.009,.182,.063,'rock',871,13,side)
    hit(s,.222+u(-.006,.006),'iron',486,.127,.32,side,.23)
    warn(s,0,.32,.026,.68,.057,.19,.097,.57,.155,.39,.199,.6,
         .235,.32,.278,.6,.36,1.24,target=-19.32)

def close_attacks():
    stamp(1)
    stamp(2)
    belly()
    spew()
    shove(1)
    shove(2)
    for i in (1,2,3):
        rake(i)

if __name__=='__main__':
    started=time.monotonic()
    OUT.mkdir(parents=True,exist_ok=True)
    for render in (score,places,world,safe,load,passage,tied,laden,hook,gate,attacks,close_attacks):
        render()
        print(f'{render.__name__} done at {time.monotonic()-started:.2f}s',flush=True)
