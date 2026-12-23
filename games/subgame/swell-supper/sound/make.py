"""Swell Supper | The Last Boat Home. Run with Python 3 and NumPy."""
import json
import sys
import wave
from pathlib import Path
from functools import lru_cache
import numpy as np

SR = 44100
TAU = 2*np.pi
SEED = 721037
rng = np.random.default_rng(SEED)
sin, exp, F = np.sin, np.exp, np.float32
OUT = Path(sys.argv[1] if len(sys.argv)>1 else "out")


def time(d):
    return np.arange(round(d*SR), dtype=F)/SR


def hz(m):
    return 440*2**((m-69)/12)


def fade(t, a=.001, r=.01):
    return np.minimum(t/a,1)*np.minimum((t[-1]-t)/r,1)


def noise(d, center, width):
    # Gaussian band of turbulence or friction, with independent phases.
    n = round(d*SR)
    f = np.fft.rfftfreq(n,1/SR)
    z = np.fft.rfft(rng.standard_normal(n, dtype=F))
    z *= exp(-.5*((f-center)/width)**2) * np.minimum(f/90,1)
    v = np.fft.irfft(z,n).astype(F)
    return v/(np.std(v)+1e-7)


def air(d,c,w,decay,attack=.001):
    t = time(d)
    return noise(d,c,w)*fade(t,attack,min(.015,d*.25))*exp(-t/decay)


def modes(d,f,ratios,weights,tau,attack=.0007,drop=0):
    t = time(d)
    phase = TAU*f*(t+drop*.008*(1-exp(-t/.008)))
    v = np.zeros_like(t)
    for k,a,h in zip(ratios,weights,np.broadcast_to(tau,len(weights))):
        if f*k < 17200:
            v += a*sin(phase*k)*exp(-t/h)
    return v*fade(t,attack,min(.016,d*.27))


def bend(d,a,b,decay,power=1,attack=.002,reed=0):
    t = time(d)
    p = TAU*(a*t+(b-a)*d*(t/d)**(1+power)/(1+power))
    return (sin(p)+reed*(sin(2*p)+.44*sin(3*p)))*exp(-t/decay)*fade(t,attack,min(.03,d*.3))


def wood(f,d=.105):
    return modes(d,f,[1,1.52,2.32,3.95,6.23,9.1],[1,.58,.43,.32,.26,.16],
                 np.array([.21,.14,.12,.09,.07,.04])*d,.0004,.085)+air(d,1950,1320,.007,.0004)*.25


def china(f,d=.23):
    return modes(d,f,[1,1.106,1.735,2.71,3.82,5.63],[.84,.31,.62,.3,.17,.071],
                 np.array([.31,.21,.26,.16,.12,.12])*d)+air(d,3390,2100,.004)*.2


def bell(m,d=.5):
    return modes(d,hz(m),[1,2.003,3.01,4.18,6.31,8.65],[1,.36,.135,.12,.068,.055],
                 np.array([.31,.196,.22,.12,.084,.062])*d,.002)


class Mix:
    def __init__(self,secs,loop=False):
        self.x=np.zeros((round(secs*SR),2),F)
        self.loop=loop
        self.d=secs

    def add(self,s,v,amp=1,p=0):
        i=round(s*SR)
        n=len(self.x)
        g=amp*np.sqrt(np.array([1-p,1+p],F)*.5)
        if self.loop:
            i%=n
        elif i<0:
            v=v[-i:]
            i=0
        if i>=n or not len(v):
            return
        j=min(n-i,len(v))
        self.x[i:i+j]+=v[:j,None]*g
        if self.loop and j<len(v):
            self.x[:len(v)-j]+=v[j:,None]*g

    def space(self,amount,length):
        # The reflective bulkhead and the diffuse tail share a mono send.
        x=self.x
        m=(x[:,0]+x[:,1])*.707
        t=time(length)
        h=2**int(np.ceil(np.log2(len(t)*2)))
        block=h-len(t)
        ir=np.zeros((h,2),F)
        for j in range(2):
            v=noise(length,1100,2400)*exp(-t*6.2/length)*np.clip((t-.009)/.025,0,1)
            v*=.66/np.linalg.norm(v)
            for k,w in enumerate([.38,-.29,.28,.24,-.18,.17,.16]):
                v[round(SR*(.006+k*.0051+rng.uniform(0,.003)))]+=w
            ir[:len(v),j]=v*amount
        H=np.fft.rfft(ir,axis=0)
        for i in range(0,len(x),block):
            y=np.fft.irfft(np.fft.rfft(m[i:i+block],h)[:,None]*H,axis=0)
            j=min(len(x)-i,h)
            x[i:i+j]+=y[:j]
            if self.loop and j<h:
                rest=min(len(x),h-j)
                x[:rest]+=y[j:j+rest]

    def save(self,name,level,room=.107,length=.18):
        if room:
            self.space(room,length)
        x=self.x
        if not self.loop:
            n=round(SR*min(.045,.2*self.d))
            x[-n:]*=np.linspace(1,0,n,dtype=F)[:,None]**1.45
            x[:8]*=np.linspace(0,1,8,dtype=F)[:,None]
            # Remove the net impulse of short, asymmetric knocks without
            # moving either endpoint off zero.
            window=fade(time(self.d),.007,.018)
            x-=window[:,None]*(x.sum(axis=0,dtype=float)/window.sum())
        else:
            x-=x.mean(axis=0,dtype=float)
        x*=10**((level-loud(x))/20)
        # A rounded knee preserves headroom for the reconstruction filter.
        for j in range(2):
            a=np.abs(x)
            mask=a>.52
            x[mask]=np.sign(x[mask])*(.52+.244*np.tanh((a[mask]-.52)/.244))
            if j==0 and mask.any():
                x*=min(1.25,10**((level-loud(x))/20))
        with wave.open(str(OUT/(name+".wav")),"wb") as w:
            w.setparams((2,2,SR,0,"NONE","NONE"))
            w.writeframes(np.rint(x*32767).astype('<i2').tobytes())


@lru_cache(None)
def weighting(n):
    # BS.1770 shelf and high pass at 44.1 kHz.
    z=np.exp(-2j*np.pi*np.fft.rfftfreq(n))
    k=(1.53084123-2.650979995*z+1.16907908*z*z)/(1-1.66365511*z+.712595429*z*z)
    k*=(1-2*z+z*z)/(1-1.98916967*z+.98919904*z*z)
    return (2*abs(k)**2/n).astype(F)


def loud(x):
    n=65536
    e=0.
    for j in range(0,len(x),n):
        z=np.fft.rfft(x[j:j+n],n,axis=0)
        e+=float(np.sum((z.real**2+z.imag**2)*weighting(n)[:,None]))
    return -0.691+10*np.log10(max(e/len(x),1e-14))


# Instruments. All the vibrating strings have a short settling bend.
@lru_cache(400)
def pluck(m,kind,variant):
    f=hz(m)
    bass=kind=='bass'
    d=1.48 if bass else 1.03
    t=time(d)
    phase=TAU*f*(t+.00044*(1-exp(-t/.016)))
    v=np.zeros_like(t)
    pick=[.199,.23,.164][variant]
    for i in range(1,16 if bass else 12):
        w=sin(np.pi*i*pick)/i**1.09
        if bass:
            w*=1+.57*exp(-((i*f-185)/80)**2)
        tau=(.54 if bass else .34)/(1+.18*(i-1))
        v+=w*sin(i*phase*(1+.000038*i*i))*exp(-t/tau)
    v*=fade(t,.003 if bass else .0018,.12)
    v+=air(d,f*3,560,.018)*.067+air(d,2470,1200,.011)*.029
    v+=.136*modes(d,113 if bass else 207,[1,1.55,2.58],[1,.65,.45],.044,.002)
    return v


def string(m,kind,gate):
    v=pluck(m,kind,int(rng.integers(3)))
    i=min(len(v),round(SR*gate))
    j=min(len(v),i+round(.072*SR))
    y=v[:j].copy()
    y[i:]*=np.linspace(1,0,j-i,dtype=F)**2
    return y


def sing(m,d,kind,scoop=0):
    # Breath, reed and lip transients move separately from the pitch.
    f=hz(m)
    hum=kind=='hum'
    reed=kind=='box'
    r=.123 if hum else .072
    t=time(d+r)
    ph=rng.uniform(0,TAU)
    vib=(.009 if hum else .004)*np.minimum(t*4,1)*sin(TAU*rng.uniform(4.7,5.6)*t+ph)
    delta=TAU*f/SR*(1+vib+(.058*scoop-.018)*exp(-t/.033)+.002*sin(19*t+ph))
    phase=np.cumsum(delta,dtype=np.float64).astype(F)
    y=np.zeros_like(t)
    for i in range(1,13):
        u=f*i
        if hum:
            a=(.92*exp(-((u-320)/228)**2)+.146*exp(-((u-980)/300)**2)
               +.053*exp(-((u-2380)/480)**2)+.15/i**1.7)
        elif reed:
            a=(1+.53*exp(-((u-1430)/535)**2))/i**1.32
        else:
            a=(1 if i%2 else .19)*exp(-u/4800)/i**.96
        env=1-exp(-t*(130 if reed else 77)/np.sqrt(i))
        y+=a*env*sin(i*phase+.15*i*i)
        if reed and i<=5:
            y+=.32*a*env*sin(i*(phase+t*TAU*1.21)+.29*i)
    breath=noise(d+r,1150 if hum else 2260,840)
    y+=.023*breath*(.42+exp(-t/.048)*1.64)
    if hum:
        # The lips open a little through the longer notes.
        open_lips=np.sin(np.pi*t/(d+r))**2
        y+=open_lips*(.083*sin(2*phase+.2)+.042*sin(4*phase)+.013*breath)
    amp=(.86+.14*sin(np.pi*t/(d+r))+.031*sin(32*t+ph))
    y*=amp*np.minimum(1,t/(.041 if hum else .013))*np.clip((d+r-t)/r,0,1)**1.6
    return y


def key(m,d,kind):
    if kind=='lamp':
        return bell(m,d+.38)
    if kind=='marimba':
        return modes(d+.12,hz(m),[1,3.99,9.71],[1,.18,.069],[.207,.044,.026],.002,.013)
    return string(m,'mandolin',d)


def play(b,at,m,gate,vol,kind,p=0,scoop=0):
    if kind in ('hum','box','pipe'):
        v=sing(m,gate,kind,scoop)
        if kind=='box':
            b.add(at-.003,wood(545,.066),vol*.058,p)
    else:
        v=key(m,gate,kind)
    b.add(at,v,vol,p)

#    bass, answering bass, small movable guitar voicing
CHORD = {
 'F': (41,48,[57,60,65,69]), 'F6':(41,48,[57,62,65,69]),
 'F/A':(45,48,[57,60,65,69]), 'C/E':(40,43,[55,60,64,67]),
 'F/C':(48,43,[57,60,65,69]), 'Am':(45,40,[55,60,64,69]),
 'Bb':(46,41,[58,62,65,69]), 'Bb6':(46,41,[55,58,62,65]),
 'Bbm':(46,41,[55,58,61,65]), 'Gm':(43,50,[58,62,65,67]),
 'Dm':(38,45,[57,60,62,65]), 'D7':(38,45,[54,60,62,69]),
 'C':(36,43,[55,60,64,67]), 'C7':(36,43,[55,58,60,64]),
 'C9':(36,43,[58,62,64,67]), 'G7':(43,38,[55,59,62,65]),
 'A7':(45,40,[55,61,64,69]), 'F7':(41,48,[57,60,63,65]),
}
# Each group of eight is one bar. Dashes sustain and dots leave air.
SCALE=dict(zip('vw0123456789xyzqbe',[60,62,64,65,67,69,70,72,74,76,77,79,81,82,73,66,71,75]))
A=("F C/E Dm Am Bb F/A Gm C9",
   "1-356-53 2--0-23. 6-531--w 0---..35 4-642-14 3--51--. 2-431-2. 0---..v0")
A2=("F C/E Dm F7 Bb Bbm F/C C7",
    "1-356-53 2---.320 w-135-63 5---.5e6 8-648-64 5--42-1. 3-512-31 2-0-..v0")
B=("Bb Am Gm C7 Am D7 Gm C9",
   "6--58-64 5--37-53 4-21w-12 0---.345 7--67-85 6-3q3-6. 4-216-42 5---..35")
C=("Dm A7 Dm F7 Bb G7 Gm C7",
   "6--531-w 0-3z0--- w-135-68 5-43.35. 4--68-64 3-2b2--. 6-425-42 0---..v0")
TAG=("Bb Bbm F C9","4-64.218 8-5-4-2. 3-561--- .2-0..v0")
INTRO=("F6 Am Bb6 C9","1--.3--. 5---..3. 6--.5-4. 2---..v0")
BREAK=("Dm Am Bb C7","w-135-.. 3---.50. 4-246-.. 5---..35")
FINAL=("F C/E Dm F7 Bb Bbm F C9",
       "1-356-53 2--0-235 6-531--- .35-8-e5 6-428-64 5--42-1. 3-561--- .2-0..v0")
# In the fast refrain the long notes turn into little repeated pushes.
RUN=("F C/E Dm Am Bb F/A Gm C9",
     "1-356653 2-20.235 6-531-1w 0--0.035 4-642214 3-351--- 2-431-24 0--0..v0")
# phrase, lead, answer, intensity, change of register for the lead
SCORES={
 'lobby':(80,.628,[(INTRO,'lamp','mandolin',.35,0),(A,'hum','pipe',.58,-12),
                    (FINAL,'box','hum',.65,0)]),
 'cook':(120,.586,[(A,'pipe','marimba',.77,0),(A2,'mandolin','box',.83,0),
                   (B,'box','mandolin',.82,0),(BREAK,'marimba','pipe',.5,0),
                   (C,'pipe','lamp',.75,0),(FINAL,'box','marimba',.88,0)]),
 'late':(144,.552,[(RUN,'box','marimba',.92,0),(B,'pipe','mandolin',.93,0),
                   (C,'mandolin','box',.97,0),(A2,'box','pipe',1.,0),
                   (TAG,'marimba','box',.96,0)])}
LEVEL={'hum':.19,'pipe':.224,'box':.17,'lamp':.288,'marimba':.277,'mandolin':.429}


def band(name):
    bpm,swing,parts=SCORES[name]
    slow=name=='lobby'
    fast=name=='late'
    beat=60/bpm
    plan=[]
    for (harmony,melody),lead,reply,energy,shift in parts:
        for j,(ch,line) in enumerate(zip(harmony.split(),melody.split(),strict=True)):
            assert len(line)==8,line
            plan.append((ch,line,lead,reply,energy,shift,j))
    n=len(plan)
    mix=Mix(n*beat*4,True)
    rand=rng.uniform
    def grid(i):
        whole,frac=divmod(i,2)
        return whole+swing*frac if frac<=1 else whole+swing+(frac-1)*(1-swing)
    for bar,(ch,line,lead,reply,energy,shift,j) in enumerate(plan):
        root,fifth,notes=CHORD[ch]
        after=CHORD[plan[(bar+1)%n][0]][0]
        intro=bar<4 and slow
        last=j%4==3
        stop=fast and bar in (7,23)
        def pos(i):
            return beat*(4*bar+grid(i))+rand(-.006,.006)
        # Give the singer breath, let the fretted instruments ring.
        prev=None
        for i,c in enumerate(line):
            if c in '.-':
                continue
            k=i+1
            while k<8 and line[k]=='-':
                k+=1
            m=SCALE[c]+shift
            a=pos(i)+(.014 if slow else -.003)
            length=(grid(k)-grid(i))*beat
            # Pull the tune ahead of the rhythm section on the second answer.
            if i==0 and j in (2,6) and not slow and plan[bar-1][1][-1]=='.':
                a-=.225*beat
                length+=.225*beat
            gate=length*(.94 if lead=='hum' else (.69 if k==i+1 else .85))
            accent=(1.09 if i==0 else .91 if i%2 else 1)*rand(.95,1.06)
            vol=LEVEL[lead]*accent*(.93+energy*.11)
            if lead=='marimba' and not fast:
                vol*=1.19
            if lead in ('pipe','box') and j in (1,4,6) and i==0 and k>=2 and not slow:
                play(mix,a-.055,m-2,.041,vol*.59,lead,-.11,.12)
            # A second player harmonizes the long notes on the final dash.
            if fast and bar>=24 and k>=i+2 and m>=67 and j%2==0:
                third=max((p for p in notes if p<m-1),default=m-5)
                play(mix,a+.015,third,gate*.86,.109,'pipe',.31)
            scoop=0 if prev is None else np.clip((prev-m)*.35,-1.4,1.4)
            play(mix,a,m,gate,vol,lead,-.11,scoop)
            if k-i>=2 and (lead=='mandolin' or (fast and j>=4) or lead=='hum'):
                color='lamp' if lead=='hum' else 'marimba'
                play(mix,a+.015,m+(12 if lead=='hum' else 0),gate,.082,color,.28)
            prev=m
        # Replies at the ends of sentences, sometimes in contrary motion.
        if (j%2 or intro or (fast and j>=4)) and not stop:
            shape=([2,1,0] if j%4==1 else [0,1,2]) if not intro else [0,2,1]
            pattern=[3,4,5] if last else [4,5,6]
            if j%4==3 and not intro:
                pattern=[1,3,4]
            for idx,(i,k) in enumerate(zip(pattern,shape)):
                m=notes[k]+(12 if reply in ('lamp','marimba') else 0)
                play(mix,pos(i)+.011,m,beat*(.68 if idx==2 else .33),
                     LEVEL[reply]*(.41 if i<4 else .54),reply,.39)
        # Bass may anticipate the next root with a chromatic approach tone.
        walking=(j%4 in (2,3) and energy>.6) or (fast and j%2)
        steps=[(0,root,1.39,1),(4,fifth,1.04,.82)]
        if walking:
            dest=after+(-1 if after>=fifth else 1)
            steps=[(0,root,.8,1),(2,notes[1]-12,.68,.75),(4,fifth,.69,.88),(6,dest,.77,.74)]
        elif not slow and j in (0,5):
            steps.append((7,after+(-1 if after>root else 1),.31,.61))
        if stop:
            steps=[(0,root,.69,1),(7,after-1,.33,.8)]
        for i,m,g,a in steps:
            mix.add(pos(i),string(m,'bass',g*beat),.334*a*rand(.96,1.04),-.021)
        # Guitar thumb and fingers. Upstrokes run across the strings in reverse.
        if slow:
            rhythm=[(0,0),(1,1),(2,2),(3,3),(5,1),(6,2),(7,1)]
            for i,k in rhythm:
                mix.add(pos(i),string(notes[k],'guitar',beat*1.32),.16 if i%2 else .205,-.42)
        else:
            rhythm=[(2,.42,1),(6,.38,.96)]
            if j%4 in (0,2):
                rhythm.insert(1,(3,.24,.52))
            if fast or j%4==1:
                rhythm.insert(0,(1,.25,.58))
            if energy<.6:
                rhythm=[(0,1.55,.81),(5,.82,.78)]
            if stop:
                rhythm=[(0,.52,1.06)]
            for i,g,a in rhythm:
                s=pos(i)+.009
                for k,m in enumerate(notes if i%2==0 else notes[1:][::-1]):
                    mix.add(s+.008*k,string(m,'guitar',beat*g),.145*a*rand(.87,1.1),-.42)
                mix.add(s,air(.095,2180,1420,.024),a*.016,-.42)
        if stop:
            mix.add(pos(0),wood(238,.172),.172)
            for i,f in zip((4,4.5,5),(615,804,986)):
                mix.add(pos(i),wood(f,.113),.087,.25)
            mix.add(pos(5),air(.253,3250,1420,.071,.042),.036,-.38)
        elif not intro:
            # Board, wire brush, spoons and a heel tapping the deck.
            for i in (0,4):
                mix.add(pos(i),bend(.24,141,78,.072,.29,reed=.23),.189*energy,-.025)
            for i in (2,6):
                s=pos(i)+.012
                mix.add(s,wood(rand(314,355)),.078*energy*(.86 if i==6 else 1),.16)
                mix.add(s-.026,air(.16,2450,1460,.036,.031),.074*energy,.27)
            for i in range(8):
                if (slow and i%2==0) or (j==7 and i>4):
                    continue
                s=pos(i)
                mix.add(s,air(.129,5100,2330,.031,.013),
                        (.025 if i%2 else .013)*energy*rand(.76,1.24),.43)
                if fast and i in (1,5) and j%4==2:
                    mix.add(s+.064,wood(637,.083),.053,-.23)
                if i in (3,7) and (j%2==0 or fast):
                    mix.add(s,china(1190 if i==3 else 940,.119),.031*energy,-.31)
            if last:
                for k,i in enumerate([5,6,6.5,7,7.5] if fast else [5,6,7]):
                    mix.add(pos(i),wood(571-72*k),.068*energy*(1-k*.064),.12*k-.2)
            if j==0:
                mix.add(pos(0),air(.79,4250,2300,.225,.022),.024,.48)
    mix.save(name,-18,.235 if slow else .184,.83 if slow else .61)
    return dict(bpm=bpm,beats_per_bar=4,bars=n,seconds=4*n*beat)


def splash(b,start,length,scale,gain,p=0,count=36):
    # The little bubbles are shorter and pitched higher than the large ones.
    for _ in range(count):
        k=rng.random()
        f=scale*2**rng.uniform(-.7,2.2)
        dur=min(.139,62/f)
        part=bend(dur,f*.81,f*1.49,dur*.235,.61,.0015,.11)
        b.add(start+k*length,part,gain*(1-k*.74)*rng.uniform(.21,1),p+rng.uniform(-.21,.21))


def foam(b,s,d,g,p=0):
    t=time(d)
    b.add(s,(noise(d,1300,760)+.44*noise(d,3900,1750))*
          (sin(np.pi*t/d)**2),g,p)
    splash(b,s,d*.78,1410,g*.77,p,19)


def crackle(b,s,d,density,g,fall=0):
    for _ in range(round(density*d)):
        r=rng.random()
        f=rng.uniform(1700,6300)
        v=air(rng.uniform(.004,.022),f,1780,rng.uniform(.001,.004),.00024)
        b.add(s+r*d,v,g*rng.uniform(.1,1)*(1-r*fall),rng.uniform(-.56,.56))


def kitchen():
    rand=rng.uniform
    b=Mix(.12)
    b.add(0,wood(629,.076),.57)
    b.add(.006,bend(.095,709,926,.033,.45,reed=.24),.57)
    b.add(.024,china(1862,.085),.16)
    b.save('tap',-25)
    for i,r in enumerate([1,.933,1.067],1):
        b=Mix(.14)
        b.add(0,air(.09,1320,820,.024,.007),.23)
        b.add(.004,bend(.117,323*r,780*r,.037,.73,.005,.34),.83)
        b.add(.009,wood(437*r,.061),.34)
        b.add(.031,air(.083,3150,1870,.016),.068)
        b.save('take'+str(i),-25.5)
        b=Mix(.16)
        b.add(0,wood(245*r,.134),.56)
        b.add(.002,bend(.13,319*r,164*r,.043,.44,.002,.38),.93)
        b.add(.014,air(.082,825,621,.021),.19)
        b.add(rand(.036,.051),wood(500*r,.082),.182)
        b.add(.005,china(872*r,.113),.168)
        b.save('put'+str(i),-25)
    for i,r in enumerate([1,.952],1):
        b=Mix(.2)
        b.add(0,air(.085,1620,720,.036,.005),.25)
        b.add(.003,china(1216*r,.185),.63,-.11)
        b.add(.023*i,china(1543*r,.15),.36,.11)
        b.add(.036,wood(436,.098),.18)
        b.save('plate'+str(i),-23.6)
        b=Mix(.25)
        b.add(0,bend(.138,390*r,240*r,.039,.52,reed=.29),.9)
        b.add(.002,air(.094,1220,904,.021),.2)
        b.add(.011,china(1150*r,.154),.29)
        b.add(.039,bell(72,.176),.56,-.1)
        b.add(.098+.009*i,bell(77,.136),.47,.1)
        b.save('onto'+str(i),-23.3)

    for i,f in enumerate([388,348,373,409],1):
        b=Mix(.12)
        # Fibre tearing, the edge arriving at the board, then a fleeting ring.
        impact=rand(.011,.021)
        b.add(0,air(.058,2990,1640,.015,.004),.34)
        for j in range(5):
            b.add(rand(.002,impact),air(.014,rand(1600,4300),1380,.0021,.0004),.21)
        b.add(impact,wood(f*1.47,.097),.84)
        b.add(impact+.001,wood(f*.76,.083),.33)
        b.add(impact+.001,china(2120*i**.051,.074),.17)
        b.save('chop'+str(i),-25.5,.061)
    b=Mix(.35)
    b.add(0,wood(387),.87)
    b.add(.027,air(.154,2770,1510,.055,.031),.18)
    for j,m in enumerate([72,76,81]):
        b.add(.039+j*.064,bell(m,.183),.54,.155*(j-1))
        b.add(.034+j*.064,wood(535+120*j,.096),.26)
    b.save('cut',-21)
    for i in range(1,4):
        b=Mix(.2)
        t=time(.2)
        envelope=fade(t,.035,.075)*(1+.16*sin(260*t+i)+.12*sin(495*t+i))
        b.add(0,(noise(.2,880,445)+.49*noise(.2,3370,1520))*envelope,.25)
        x=sin(t*16+i*.66)**2
        b.add(0,noise(.2,1640+i*116,196)*envelope*x,.36,.18)
        splash(b,.001,.159,1280,.116,0,26)
        b.add(.013,china(1090,.181),.073)
        b.save('scrub'+str(i),-25.9,.057)
    b=Mix(.4)
    foam(b,0,.11,.088)
    b.add(0,china(1197,.266),.36)
    for j,m in enumerate([81,89,93]):
        b.add([.018,.096,.142][j],bell(m,.29),[.6,.62,.33][j],.22*j-.18)
    b.save('clean',-21.3,.164)
    for pot in (False,True):
        d=.5 if pot else .35
        b=Mix(d)
        b.add(0,china(836 if pot else 1360,.185),.24 if pot else .36)
        b.add(.003,bend(.225,345 if pot else 233,110,.078,.29,reed=.34),.89)
        b.add(.018,air(.19,509,313,.069,.008),.28)
        foam(b,.014,.241,.116)
        splash(b,0,d-.09,539 if pot else 380,.293,0,51)
        if pot:
            for j,s in enumerate([.116,.174,.223,.265,.298]):
                b.add(s,china(rand(821,842),.192),.55*.81**j,(-1)**j*.14)
                b.add(s,wood(311,.084),.24*.7**j)
        b.save('boil' if pot else 'dunk',-21.9)
    b=Mix(.7)
    b.add(0,wood(269,.147),.71)
    b.add(.005,china(582,.267),.4)
    b.add(.009,air(.684,3420,1790,.236,.037),.226,.21)
    b.add(.017,air(.671,1410,850,.184,.033),.199,-.21)
    crackle(b,.018,.64,346,.384,.87)
    b.save('fry',-22.2)

    # The beds are stationary random fields. Grains crossing the splice
    # wrap just like notes, and the underlying noise is periodic by construction.
    for pot in (True,False):
        b=Mix(4,True)
        for p in (-.46,.46):
            if pot:
                b.add(0,noise(4,415,228)+.47*noise(4,1100,530)+.12*noise(4,2800,1400),.121,p)
            else:
                b.add(0,noise(4,3840,2040)+.62*noise(4,1530,750),.143,p)
        if pot:
            for _ in range(670):
                f=rand(290,1120)
                b.add(rand(0,4),bend(.105,.86*f,1.31*f,.024,.62,.004,.093),
                      rand(.035,.189),rand(-.52,.52))
        else:
            crackle(b,0,4,462,.244)
        b.save('pot' if pot else 'pan',-32 if pot else -33,.069)

    b=Mix(.35)
    b.add(0,air(.165,980,690,.061,.016),.26)
    for t,g,f in [(0,.6,351),(.103,1,226),(.198,.65,325),(.254,.27,329)]:
        b.add(t,wood(f,.122),g)
        b.add(t+.002,china(f*2.66,.157),.24*g)
    b.save('bin',-22.9)
    b=Mix(.4)
    b.add(0,air(.273,850,540,.121,.056),.129)
    b.add(0,wood(282),.56)
    b.add(.095,china(1201,.272),.27)
    b.add(.155,wood(257),.69)
    b.add(.171,china(1054,.195),.27)
    b.save('back',-24)
    b=Mix(.15)
    for a,f in [(0,378),(.069,312)]:
        b.add(a,wood(f,.073),.65)
        b.add(a,bend(.079,f*1.14,f*.85,.029,reed=.33),.71)
    b.save('no',-23.5)


def groan(d,f):
    # Stick and slip under tension, with several resonances in the timbers.
    t=time(d)
    pulse=sin(TAU*(17*t+17*t*t/d)+.6*sin(78*t))
    fric=(.35+.65*((pulse+1)*.5)**3)
    theta=TAU*f*(.87*t+.127*t*t/d+.00083*sin(t*31)+.00019*sin(t*127))
    v=sin(theta)+.52*sin(2*theta+.27)+.25*sin(3*theta)+.118*sin(5*theta)
    return fade(t,.124,.24)*(v*fric+.33*noise(d,450,211)*fric)


def deck():
    rand=rng.uniform
    for i,side in enumerate([-1,1],1):
        b=Mix(2.6)
        t=time(2.6)
        for p in [-1,1]:
            swell=exp(-((t-1.26-.335*p)/.734)**2)
            b.add(0,noise(2.6,246,149)*swell,.232,p*.55*side)
            b.add(0,noise(2.6,1270,891)*swell**1.32,.139,p*.55*side)
        b.add(0,wood(164,.273),.51,side*-.2)
        # Two hanging pans swing into one another as the deck comes up.
        for s,f in [(.068,916),(.404,1268),(.91,912)]:
            b.add(s,china(f,.514),.577,side*(s-.46))
            b.add(s+.048,china(f*1.012,.391),.194,side*(s-.35))
        b.add(.01,groan(1.414,147+i*6),.406,side*-.225)
        b.add(.495,groan(1.075,251-i*19),.26,side*.17)
        b.add(.239,groan(1.184,432-i*17),.183,side*.09)
        # A higher strand of the creak survives the loss of bass on a phone.
        b.add(.113,groan(.701,775-i*26),.172,side*-.15)
        b.add(.638,groan(.884,938-i*31)[::-1],.119,side*.26)
        b.add(1.24,groan(1.22,121+i*4)[::-1],.322,side*.33)
        s=.049
        for j in range(29):
            f=rand(236,258)*(1+.24*sin(2*j/29))
            b.add(s,wood(f,.149),.096+rand(.03,.14),side*(j/31-.49))
            s+=rand(.037,.092)*(1+.43*np.cos(TAU*j/29))
        for j,s in enumerate([.36,.68,1.12,1.32,1.73,2.17]):
            f=[540,810,678,1093,811,542][j]+rand(-22,22)
            for delay,g in [(0,.37),(.032,.145)]:
                b.add(s+delay,china(f,.361),g,side*(j-2)*.183)
        splash(b,.915,1.486,548,.109,.278*side,78)
        b.save('lean'+str(i),-18.9,.19,.45)
    for i in range(1,4):
        b=Mix(.35)
        t=time(.32)
        p=(-1)**i
        b.add(0,wood(342+i*12,.083),.27,-.18*p)
        b.add(0,noise(.32,846,461)*fade(t,.073,.131),.138,-.18*p)
        b.add(.017,noise(.32,1944,719)*fade(t,.135,.107),.077,.21*p)
        u=TAU*(774+i*57)*(t+.019*sin(13*t-1.3))
        # A narrow squeak at the leading edge gives way to a softer glide.
        b.add(0,(sin(u)+(.37+.64*exp(-t/.108))*sin(u*2.02))*fade(t,.053,.189),.267)
        b.add(.263,china(761,.08),.128,.23*p)
        b.save('slip'+str(i),-23.3)
    b=Mix(.7)
    b.add(0,air(.315,1550,870,.113,.033),.124)
    b.add(0,bend(.321,827,192,.251,1.1,.008,.24),.358)
    for s,f,g in [(.294,183,1),(.441,263,.469),(.536,258,.228)]:
        b.add(s,wood(f,.172),g)
        b.add(s,air(.126,662,371,.03),.44*g)
        b.add(s,bend(.124,f*1.35,f*.69,.043,.56,reed=.32),.81*g)
    b.save('fall',-20)
    b=Mix(.6)
    b.add(0,air(.109,1762,899,.038),.215)
    b.add(.007,wood(374),.82)
    b.add(.012,bend(.143,203,546,.078,.54,reed=.21),.57)
    for t,m in [(.077,65),(.152,72),(.232,81)]:
        play(b,t,m,.17,.49,'marimba',.095)
        b.add(t+.009,bell(m+12,.292),.155)
    b.save('catch',-18.8,.163)
    for i,r in enumerate([1,.916],1):
        b=Mix(.6)
        t=time(.499)
        b.add(0,(noise(.499,182,90)+.284*noise(.499,651,435))*
              fade(t,.044,.106)*(.77+.32*sin(74*t)),.21)
        for j,s in enumerate([0,.039,.083,.131,.186,.253,.337,.444]):
            f=r*rand(183,224)
            p=(j-3)*.106*(-1)**i
            b.add(s,wood(f,.137),.4 if j<7 else 1.19,p)
            b.add(s+.006,wood(f*2.58,.119),.339,p)
            if j in (0,4,7):
                b.add(s,china(714*r,.153),.148,p)
        b.save('roll'+str(i),-22)


def coin(b,s,f,g,p):
    for t,k,a in [(0,1,1),(.042,1.091,.56),(.073,1,.25)]:
        b.add(s+t,modes(.208,f*k,[1,1.47,2.63,3.41],[1,.52,.22,.106],
                        [.064,.052,.037,.03]),g*a,p)


def calls():
    # Ready: two long, overlapping bell strikes, a fifth apart.
    b=Mix(.6)
    for t,m in [(0,79),(.171,86)]:
        b.add(t,wood(701,.064),.28)
        b.add(t,bell(m,.423),.71)
        b.add(t+.008,china(hz(m)*1.999,.273),.141)
        play(b,t,m-12,.129,.31,'box')
    b.save('done',-17.8,.16)
    # The kettle catches its breath twice and bends up further each time.
    b=Mix(.8)
    b.add(0,air(.795,3000,1510,.36,.04),.084)
    for j,s in enumerate([0,.187,.384]):
        d=.175 if j<2 else .373
        f=[569,569,634][j]
        b.add(s,bend(d,f,f*1.39,d*1.3,.76,.022,.35),.392)
        b.add(s,air(d,f*2,121,d*.53,.027),.103)
        b.add(s,china(756,.129),.191)
    b.save('smoke',-16.9)
    b=Mix(.7)
    b.add(0,air(.298,633,470,.108,.009),.278)
    crackle(b,0,.391,192,.205,.81)
    b.add(0,wood(266,.183),.578)
    for t,m,g in [(.028,58,.119),(.169,54,.135),(.339,47,.266)]:
        play(b,t,m,g,.249,'box',-.08,.9)
        # The top reed droops, ending in a loose, sputtering raspberry.
        f=hz(m+12)
        v=bend(g+.07,f*1.05,f*.77,g,.67,reed=.58)
        b.add(t,v*(.81+.19*sin(TAU*31*time(g+.07))),.569)
        b.add(t+.014,china(2.14*f,.106),.33)
    b.add(.459,wood(310),.42,.208)
    b.add(.467,china(1478,.212),.566,.208)
    b.add(.542,china(1454,.124),.236,.208)
    b.save('burnt',-17.8)
    b=Mix(.7)
    b.add(0,air(.216,3610,1720,.071,.027),.203)
    for _ in range(24):
        b.add(rng.uniform(0,.146),air(.022,2187,1520,.004),rng.uniform(.05,.246))
    b.add(.114,wood(421),.92)
    b.add(.146,wood(582),.51)
    b.add(.176,bell(84,.5),.59)
    b.add(.181,china(1584,.413),.152)
    b.save('order',-20.2,.145)
    for i in (1,2):
        b=Mix(.9)
        b.add(0,wood(311,.153),.56)
        b.add(.008,air(.212,1390,914,.076,.018),.119)
        b.add(.043,china(1079,.192),.221)
        for j,m in enumerate([65,69,72,74,77 if i==1 else 81]):
            s=[.016,.118,.184,.275,.429][j]
            b.add(s,bell(m+12,.375),.277,.21)
            play(b,s,m,.119 if j<4 else .265,.331,'box',-.14)
            b.add(s,string(m-12,'mandolin',.31),.49,-.28)
        for k,m in enumerate([53,57,60,65]):
            b.add(.415+.013*k,string(m,'guitar',.46),.384,.19)
        for k,s in enumerate([.432,.56,.646]):
            coin(b,s+.01*(i-1),rng.uniform(1990,2760),.194,.25*(-1)**k)
        b.save('serve'+str(i),-16.9,.177,.34)
    b=Mix(.8)
    b.add(0,air(.642,1640,594,.271,.096),.148)
    b.add(0,wood(362),.351)
    b.add(.012,bend(.639,511,337,.424,1.1,.056,.15),.359)
    play(b,.024,60,.269,.313,'hum',-.17)
    play(b,.331,57,.311,.285,'hum',-.17,.52)
    # The slip of paper is unpinned after the sigh.
    b.add(.489,air(.242,2940,1080,.063,.018),.133,.21)
    b.add(.553,wood(464,.09),.226,.21)
    b.save('missed',-20.3,.187,.38)
    b=Mix(.3)
    b.add(0,wood(321,.192),.78)
    b.add(.005,bell(72,.293),.66)
    b.add(.009,china(1292,.203),.194)
    b.save('count',-19.7)
    b=Mix(.9)
    b.add(0,wood(426),.84)
    b.add(.026,air(.531,638,449,.186,.043),.209)
    b.add(.029,air(.374,2786,1500,.123,.024),.12)
    for j,m in enumerate([60,65,69,72]):
        s=[.02,.139,.258,.389][j]
        play(b,s,m,.1 if j<3 else .359,.493,'box')
        b.add(s,string(m-12,'bass',.371),.51)
        b.add(s,bell(m+12,.408),.263)
    b.save('start',-16.8,.16,.41)
    # A single award for games pitching it at runtime, plus the full staircase.
    for i,m in enumerate([77,77,81,84]):
        b=Mix(.6)
        b.add(0,bell(m,.577),.77)
        b.add(.003,string(m-12,'mandolin',.515),.263)
        upper=[7,12,15 if i==2 else 16,19] if i else [4,7,12,16]
        for j,k in enumerate(upper):
            b.add(.036+j*.06,bell(m+k,.269),.231-.028*j,.32*(-1)**j)
        b.save('star'+(str(i) if i else ''),-17.3,.221,.42)


def curtain():
    for win in [True,False]:
        b=Mix(3 if win else 2)
        if win:
            melody=[(0,65,.27),(.298,69,.14),(.475,72,.131),(.616,74,.356),
                    (1.053,72,.161),(1.259,69,.148),(1.49,67,.228),(1.847,77,.661)]
            harmony=[(0,'F',.542),(.612,'Bb',.491),(1.24,'C9',.48),(1.837,'F6',1.1)]
        else:
            melody=[(0,72,.277),(.357,69,.242),(.675,67,.361),(1.205,65,.488)]
            harmony=[(0,'F/A',.481),(.65,'Bbm',.432),(1.201,'F6',.758)]
        for i,(s,m,d) in enumerate(melody):
            play(b,s,m,d,.359,'box' if win else 'pipe',-.147)
            play(b,s+.009,m-12,d,.291,'hum',.249,-.32)
            b.add(s,bell(m+(12 if win else 0),d+.25),.183)
        for s,ch,g in harmony:
            root,_,notes=CHORD[ch]
            b.add(s,string(root,'bass',g),.699)
            b.add(s,wood(312),.21)
            for k,m in enumerate(notes):
                b.add(s+.018*k,string(m,'guitar',g),.386,-.34)
        if win:
            b.add(1.845,air(.938,4231,2193,.236,.022),.104,.25)
            for i,m in enumerate([69,72,77,81,84]):
                b.add(1.922+.082*i,bell(m,.624),.266,.22)
        else:
            b.add(1.473,wood(482,.151),.319)
            b.add(1.584,bell(81,.28),.171)
        b.save('win' if win else 'end',-16.2 if win else -18.4,.239,.57)


if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for fun in [kitchen,deck,calls,curtain]:
        fun()
    meta={}
    for name in SCORES:
        print('Scoring',name,flush=True)
        meta[name]=band(name)
    (OUT/'music.json').write_text(json.dumps(meta,indent=2)+'\n')
