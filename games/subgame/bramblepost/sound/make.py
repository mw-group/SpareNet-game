#!/opt/homebrew/bin/python3
"""Bramblepost. All instruments, rooms, weather and Foley are synthesized here."""
import sys, wave, math, json, subprocess, re, time
from pathlib import Path
import numpy as np

SR = 44100
TAU = 2 * np.pi
SEED = 710231
rng = np.random.default_rng(SEED)
u = rng.uniform
F = np.float32
FFMPEG = '/opt/homebrew/bin/ffmpeg'
OUT = Path(sys.argv[1] if __name__ == '__main__' and len(sys.argv)>1 else 'out')

def hz(n):
    return 440*2**((n-69)/12)

def db(d):
    return 10**(d/20)

def ticks(d):
    return np.arange(round(d*SR),dtype=F)/F(SR)

def line(t, *xy):
    return np.interp(t, xy[::2],xy[1::2]).astype(F)

def cycle(x):
    return np.sin(TAU*x)

def phase(freq):
    return (np.cumsum(freq,dtype='d')/SR).astype(F)

def fade(t, a=.002, r=.02):
    return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/r)

def noise(t, center, width, slope=2, loop=False):
    # A band of coloured air. Use the actual DFT period for looping wind.
    n = len(t) if loop else 1<<(len(t)-1).bit_length()
    f = np.arange(n//2+1,dtype=F)*(SR/n)
    w = np.minimum(f/center,1/np.maximum(f/center,.00001))
    w = w**slope / (1+((f-center)/width)**2)
    z = rng.standard_normal(n,dtype=F)
    y = np.fft.irfft(np.fft.rfft(z)*w,n=n)[:len(t)]
    return y/(np.std(y)+1e-9)

def panmix(out, x, s, v=1, p=0, wrap=False):
    # Power pan. Event times can precede the downbeat.
    k = round(s*SR)
    if wrap:
        k %= len(out)
    elif k < 0:
        x = x[-k:]
        k = 0
    if k>=len(out) or not len(x):
        return
    p = np.clip(p,-.97,.97)
    j = min(len(x),len(out)-k)
    for c, l in enumerate((np.sqrt(1-p),np.sqrt(1+p))):
        y = x*(v*l)
        out[k:k+j,c] += y[:j]
        if wrap and j<len(x):
            out[:len(x)-j,c] += y[j:]

def space(x, seconds, level, early=.024, circular=False):
    # Diffuse field plus sparse reflections. The low and middle registers
    # have a longer reverberation time than the sound of bow or hammer.
    dry = x.mean(axis=1)
    t = ticks(seconds)
    n = len(x)+len(t)
    n = min(a*2**math.ceil(math.log2(n/a)) for a in [1,3,5,7,9,11,13,15])
    spectrum = np.fft.rfft(dry,n)
    for c in range(2):
        ir = np.zeros_like(t)
        for f,b,d,g in [(380,430,1,.53),(1450,1500,.76,.65),(5000,4500,.43,.42)]:
            ir += g*noise(t,f,b,1)*np.exp(-6.9*t/(seconds*d))
        ir *= np.clip((t-early)/.035,0,1)
        ir /= np.linalg.norm(ir)
        for a in [.003,.012,.019,.033,.047,.064]:
            ir[int(SR*(early+a+u(-.002,.002)))] += u(.17,.37)*rng.choice([-1,1])
        y = np.fft.irfft(spectrum*np.fft.rfft(ir,n),n)
        x[:,c] += level*y[:len(x)]
        if circular:
            x[:len(t),c] += level*y[len(x):len(x)+len(t)]

def measure(x):
    log = subprocess.run([FFMPEG,'-hide_banner','-nostats','-f','f32le','-ar',str(SR),
                          '-ac','2','-i','pipe:0','-af','ebur128=peak=true:framelog=verbose',
                          '-f','null','-'],input=x.astype('<f4',copy=False).tobytes(),
                         stderr=subprocess.PIPE,check=True).stderr.decode()
    return float(re.findall(r'I:\s*([-\d.]+) LUFS',log)[-1]),float(re.findall(r'Peak:\s*([-\d.]+) dBFS',log)[-1])

def write(name,x):
    dither = rng.random(x.shape,dtype=F)-rng.random(x.shape,dtype=F)
    pcm = np.rint(x*32767+dither).clip(-32767,32767).astype('<i2')
    with wave.open(str(OUT/(name+'.wav')),'wb') as f:
        f.setparams((2,2,SR,0,'NONE','none'))
        f.writeframes(pcm.tobytes())

def ceiling(x):
    # A soft knee leaves small sounds and their attacks untouched.
    a = np.abs(x)
    m = a>.575
    x[m] = np.sign(x[m])*(.575+.191*np.tanh((a[m]-.575)/.191))

def weather(d):
    x = np.zeros((round(SR*d),2),F)
    t = ticks(d)
    for f,b,g,p,k in [(245,250,1,0,1),(485,470,.55,-.8,2),(655,510,.42,.87,3),
                      (1450,970,.19,-.69,4),(2400,1800,.1,.76,5),(128,90,.42,0,2)]:
        swell = 1+.18*cycle(t*(max(1,round(d*.19)+k-2)/d)+u())+.11*cycle(t*(k/d)+u())
        panmix(x,noise(t,f,b,1.4,True)*swell,0,g,p)
    return x

# Sustained instruments. Relative strengths of the fundamental and overtones,
# air or bow band, attack, release, vibrato in cents.
PIPES = {
 'reed': ([1,.20,.48,.105,.21,.057,.084,.04,.047,.021,.016],1550,.057,.143,10),
 'flute':([1,.34,.13,.059,.027,.018],2240,.074,.17,15),
 'horn': ([.84,1,.69,.42,.25,.135,.072,.053,.034,.027,.014],1180,.057,.19,7),
 'box':  ([1,.48,.28,.26,.13,.074,.064,.042,.022],1720,.086,.126,5),
 'bow':  ([1,.65,.51,.37,.27,.25,.15,.13,.12,.093,.073,.056,.039,.038,.029,.022],2350,.13,.19,17),
 'silk': ([1,.55,.32,.25,.195,.12,.098,.079,.058,.04,.029,.018],1720,.41,.53,12)
}

def pipe(kind,m,d,v=1,bend=0):
    spec,air,att,rel,vib = PIPES[kind]
    f = hz(m)
    a = min(att*u(.78,1.16),d*.38)
    r = min(rel,d*.57+.034)
    t = ticks(d+r)
    speed = u(4.65,5.8)
    vibrato = cycle(speed*t+.06*cycle(t*1.87)+u())
    drift = 2.7*cycle(1.63*t+u())+1.9*cycle(t*3.5+u())
    cents = drift+vibrato*vib*np.clip((t-a)*3,0,1)+(-u(9,30)+bend)*np.exp(-t/(a*.57))
    ph = phase(f*(1+cents*.00057762))
    env = np.minimum(t/a,1)**.78 * np.clip((d+r-t)/r,0,1)**1.6
    env *= 1-.09*cycle(.76*t+u())+.025*vibrato
    if kind=='silk':
        env *= .72+.32*cycle(t/(2*d))
    if kind in ('bow','horn','box'):
        env *= .79+.23*np.exp(-((t-a)/(.14+a))**2)
    # A little pressure change within a breath. The tip of a bowed
    # note is rosiny, the end has fewer upper partials.
    arch = cycle(.5*t/(d+r))
    env *= (.89+.16*arch)
    shine = np.minimum(t/(a*1.2),1)*(.6+.4*v)+.08*vibrato
    shine *= .81+.26*arch
    if kind in ('bow','silk'):
        shine += .29*np.exp(-t/(a*.57))
    if kind in ('reed','flute'):
        shine *= 1+.09*cycle(2.36*t+.15*vibrato)
    y = np.zeros_like(t)
    for h,amp in enumerate(spec,1):
        if h*f>10200: break
        # Body resonances are stationary while the strings change pitch.
        if kind in ('bow','silk'):
            amp *= .66+.62*np.exp(-((h*f-530)/192)**2)+.56*np.exp(-((h*f-2370)/590)**2)
        z = cycle(h*ph+u())*(amp*u(.9,1.1))
        if h>1: z *= .29+.71*shine
        if h>4: z *= shine
        y += z
    amt = {'flute':.081,'silk':.022,'bow':.046,'horn':.024,'reed':.036,'box':.026}[kind]
    y += noise(t,air,air*.85,1)*amt*(.69+2*np.exp(-t/(a*1.14)))
    if kind in ('bow','silk'):
        # Bridge motion modulates the hiss of the bow at the string period.
        y += noise(t,3940,2700,1)*(.016 if kind=='silk' else .035)*(1+.49*cycle(ph))
    if kind=='flute':
        y += .044*noise(t,4160,2150,1)*(.72+np.exp(-t/.096))
    return y*env/(sum(s*s for s in spec)**.5)

# Struck and plucked voices. Each partial has its own tuning, decay and
# soundboard response. A detuned companion string blooms late in the note.
PLUCK = { # decay, stiffness, harmonic rolloff, attack, strike noise
 'felt':(1.49,.00024,1.52,.009,.083),'harp':(1.04,.00009,1.37,.004,.068),
 'lute':(.58,.00016,1.16,.0039,.109),'pizz':(.274,.00021,1.18,.005,.144),
 'oak':(.22,0,1,.003,.119),'glass':(1.31,0,1,.007,.032)}
def pluck(kind,m,d,v=1):
    decay,stiff,slope,a,hammer = PLUCK[kind]
    f=hz(m)
    decay *= u(.94,1.05)*(330/f)**.26
    t = ticks(min(decay*5,d+.44))
    y = np.zeros_like(t)
    point = u(.145,.245)
    modes = {'oak':[(1,1),(2.94,.44),(4.22,.27),(6.31,.14),(8.07,.067)],
             'glass':[(1,1),(2.003,.32),(3.014,.12),(4.18,.09),(6.74,.061),(9.2,.047)]}
    hs = modes.get(kind,[(h*(1+stiff*h*h)**.5,
              math.sin(math.pi*point*h)/math.sin(math.pi*point)/h**slope) for h in range(1,18)])
    for i,(ratio,amp) in enumerate(hs):
        freq=f*ratio
        if freq>10900: break
        fall=(1+.54*i+.064*i*i)/decay
        part=t[:int(SR*9/fall)]
        ph = freq*part+u()
        s=cycle(ph)
        if kind in ('felt','harp','glass') and i<4:
            s = .74*s+.26*cycle(ph+freq*u(.0008,.0021)*part)
        y[:len(part)] += s*(amp*u(.93,1.07)*(v**(.3 if i else 0)))*np.exp(-part*fall)
    n = min(len(y),round(.093*SR))
    y[:n] += hammer*noise(t[:n],min(3300,820+f*2),1300,1)*np.exp(-t[:n]*65)
    if kind in ('harp','lute','felt'):
        # A very short, non-pitched soundboard response follows the hammer.
        # Two modes just above the finger noise keep the attack on a phone.
        root={'harp':353,'lute':407,'felt':286}[kind]
        z=t[:int(.145*SR)]
        for ratio,amp in [(1,.103),(1.76,.071),(4.79,.049),(8.33,.033)]:
            y[:len(z)] += amp*cycle(root*ratio*z+.17)*np.exp(-z*(44+ratio*8))
        y[:n] += hammer*.55*noise(t[:n],3920,2600,1.4)*np.exp(-t[:n]*83)
    return y*fade(t,a,min(len(t)/SR*.45,.42 if kind!='pizz' else .13))

def bronze(f,d,small=False):
    t=ticks(d)
    y=np.zeros_like(t)
    for rat,g,life in [(.5,.36,.37),(1,1,.3),(1.194,.44,.21),(1.506,.22,.22),
                       (2.002,.62,.21),(2.516,.19,.14),(2.994,.24,.099),(3.97,.105,.061),
                       (4.83,.12,.051),(5.44,.082,.035),(6.79,.062,.029),(8.1,.049,.023)]:
        if small and rat in (1.194,2.516): g *= .32
        if not small and f<275:
            # The nominal and twelfth imply the missing low strike pitch.
            g *= .77 if rat<1.48 else 1.63
        phi = t*f*rat+u()
        y += (cycle(phi)+.47*cycle(phi+u(.32,1.6)*t))*g*np.exp(-t/(d*life))
    y += .21*noise(t,1740,1700,1)*np.exp(-t*36)
    return y*fade(t,.0027,d*.27)

def drum(kind):
    f,h,d,n,band = {'skin':(104,91,.36,.23,710),'heel':(148,94,.21,.33,1250),
                     'rim':(435,48,.12,.57,2100),'brush':(305,10,.134,2.3,4400),
                     'seed':(590,10,.087,2.8,6100)}[kind]
    t = ticks(d)
    ph = phase(f*u(.965,1.035)+h*np.exp(-t*65))
    body = (cycle(ph)+.43*cycle(1.54*ph)+.21*cycle(2.19*ph))*np.exp(-5*t/d)
    dust = noise(t,band,band,1.2)*np.exp(-t/d*(4 if n>1 else 12))
    return (body+dust*n)*fade(t,.002 if n<1 else .011,.024)/max(1,n)

# The written pitches use MIDI note numbers. Times in the score are beats.
class Score:
    def __init__(self,name,tempo,meter,bars,room,wet,wind=0):
        self.name=name
        self.b=60/tempo
        self.m=meter
        self.bars=bars
        self.d=bars*meter*60/tempo
        self.x=np.zeros((round(self.d*SR),2),F)
        self.room,self.wet,self.wind=room,wet,wind
        self.meta=dict(tempo=tempo,beats_per_bar=meter,bars=bars,seconds=self.d)

    def add(self,y,beat,g,p):
        panmix(self.x,y,beat*self.b,g,p,True)

    def play(self,k,b,m,l,g,p=0,bend=0):
        d=l*self.b
        s=b+u(-.012,.012)/self.b
        g *= u(.92,1.055)
        m += u(-.028,.028)
        if k=='choir':
            for offset,pos in [(-.062,-.56),(.054,.49),(0,.04)]:
                self.add(pipe('silk',m+offset,d),s+u(-.043,.043),g*.56,p+pos)
        elif k=='bell':
            self.add(bronze(hz(m),d,True),s,g*.61,p)
        elif k in PIPES:
            self.add(pipe(k,m,d,min(1.2,g*2),bend),s,g,p)
        else:
            self.add(pluck(k,m,d,min(1.15,g*2)),s,g,p)

    def tune(self,k,beat,notes,g,p,shift=0,gate=.9):
        # Pitch:length[:accent], zero = breath. Slurred pairs and short
        # pickups receive different pressure from held melody notes.
        words=notes.split()
        prev=None
        for ix,word in enumerate(words):
            args = list(map(float,word.split(':')))
            n,l = args[:2]
            if n:
                accent = args[2] if len(args)>2 else (1 if l>=.66 else .84)
                bend=0
                if k in PIPES:
                    if prev is not None:
                        bend=max(-36,min(48,(prev-n)*8))
                    # Lean into the middle of each phrase, release before air.
                    ends=ix+1==len(words) or words[ix+1].startswith('0:')
                    accent *= .89 if ends else 1+.078*math.sin(beat*math.pi/2)
                    if prev is None and k in ('flute','reed','horn'):
                        breath=ticks(.118)
                        breath_air=noise(breath,1520,1300,1)*fade(breath,.078,.039)
                        self.add(breath_air,beat-.083/self.b,g*.038,p)
                self.play(k,beat,n+shift,l*gate,g*accent,p,bend)
            prev=n or None
            beat += l

    def bed(self,b,ch,l,g,k='choir'):
        for j,n in enumerate(ch):
            self.play(k,b+.047*j,n,l-.051*j,g*(1-.075*j),-.19+j*.138)

    def beat(self,k,b,g,p=0):
        self.add(drum(k),b+u(-.016,.016),g*u(.89,1.06),p)

    def finish(self):
        space(self.x,self.room,self.wet,circular=True)
        if self.wind:
            # Several unevenly phased gusts, each periodic at the loop length.
            for i,(f,g,p) in enumerate([(204,1,-.12),(417,.66,.74),(750,.35,-.77),(1730,.14,.54)]):
                t=ticks(self.d)
                gust=1+.27*cycle(t*(5+i)/self.d+u())+.2*cycle(t*(12+i)/self.d+u())
                self.add(noise(t,f,f,1.12,True)*gust,0,self.wind*g,p)
        if self.name=='ruin':
            # Keep the long, independent gallery tails from dominating the
            # direct bell in headphones and vanishing on a single speaker.
            mid=self.x.mean(axis=1,keepdims=True)
            side=self.x-mid
            scale=min(1.,.68*np.sqrt(np.mean(mid*mid)/np.mean(side*side)))
            self.x=mid+scale*side
        if self.name=='fight':
            # Leave a shallow dip for breaking wax and bending branches.
            freqs=np.fft.rfftfreq(len(self.x),1/SR)
            eq=(1-.29*np.exp(-.5*((freqs-2870)/1070)**2)).astype(F)
            for ch in range(2):
                self.x[:,ch]=np.fft.irfft(np.fft.rfft(self.x[:,ch])*eq,len(self.x))
        self.x *= .45/np.max(np.abs(self.x))
        loud,pk=measure(self.x)
        self.x *= db(-18-loud)
        ceiling(self.x)
        write(self.name,self.x)
        print(self.name, 'pre-knee peak',round(pk-loud-18,2),flush=True)
        return self.meta

# Open voicings, bass first. Suspensions often keep the preceding
# letter of the tune hanging over the change of harmony.
CH={
'D':(38,57,62,66,76),'D3':(42,57,62,66,69),'D5':(45,54,62,64,69),
'D9':(38,54,61,64,69),'G':(43,55,62,66,71),'G6':(43,59,62,64,69),
'G2':(43,57,62,67,71),'B':(35,54,59,62,69),'B7':(35,57,62,66,73),
'E':(40,55,59,62,66),'E6':(40,55,61,64,71),'A':(33,57,61,64,69),
'As':(33,55,62,64,69),'A3':(37,57,61,64,71),'F':(42,54,61,64,69),
'C':(36,55,59,64,67),'C2':(36,55,60,62,67),'Ds':(38,55,62,64,69),
'Bm':(35,54,59,62,66),'Em':(40,55,59,64,67),'Am':(33,55,60,64,69),
'G3':(35,55,59,62,67),'Fs':(42,57,59,61,66),'Gb':(43,55,59,62,67)
}
CALL='69:.5 74:1.5 78:.5 76:1.5 71:.75 73:.25 69:2 0:1'
REPLY='66:.5 67:.5 69:1.5 74:.5 73:1 71:.5 69:.5 66:1 64:2'
def title():
    q=Score('title',84,4,24,3.1,.31,.011)
    changes='D G D3 As B G E A D G B A3 G D3 E As B G D3 E G As D Ds'.split()
    for i,c in enumerate(changes):
        b=i*4
        root,*h=CH[c]
        q.play('felt',b,root,3.8,.39,-.14)
        if 1<=i<22:
            q.bed(b-.14,h[:3],4.13,.13 if i<8 else .21)
        if i<8 or i>19:
            ix=[(0,0),(.93,1),(1.5,3),(2.55,2)] if i%2==0 else [(.45,1),(1,2),(2.5,0),(3,1)]
        else:
            ix=[(0,0),(.5,1),(1.5,2),(2,3),(2.5,1),(3.5,2)] if i%3 else [(0,1),(.5,2),(1,3),(2,2),(3,0)]
        for j,(t,n) in enumerate(ix):
            q.play('harp',b+t,h[n],2,.28*(1-.082*j),.29)
        if i in (7,15,19,21):
            q.play('felt',b+3,root+7,1,.28,-.22)
    q.tune('horn',3.5,CALL,.55,-.13)
    q.tune('reed',11.5,REPLY,.43,.12)
    q.tune('flute',20,'0:1 74:1 78:.5 81:1 83:.5 81:1.5 78:.5 76:1 74:1 73:2.5 0:1',.42,-.28)
    q.tune('bow',23,'59:1 62:3 61:.5 59:.5 57:3 0:1',.27,.22)
    q.tune('flute',31.5,CALL,.62,-.07)
    q.tune('flute',39.5,'69:.5 71:1.5 74:.5 81:1.5 78:.5 76:2 73:1 0:.5',.59,-.07)
    q.tune('horn',32,'54:2.5 57:1 59:3 0:1.5 62:2 66:2 64:3',.31,.2)
    q.tune('bow',47.5,'74:.5 79:1.5 78:.5 76:1 74:.5 71:.5 69:2 66:1 0:.5 69:.5 71:1 73:1 74:1.5 78:.5 76:3',.56,-.18)
    q.tune('reed',48,'59:2 62:2 61:2 57:1 0:1 55:2 59:1 57:3',.3,.25)
    q.tune('horn',63.5,'69:.5 74:1.5 78:.5 81:2 83:1 81:.5 78:.5 76:1 74:1 69:1.5 66:.5 69:1 74:1 71:3',.66,-.1)
    q.tune('flute',68,'0:1 86:1 85:1 81:1 78:3 0:1 79:1 78:.5 76:2.5',.32,.29)
    q.tune('felt',79.5,'69:.5 74:1.5 78:.5 76:1.5 71:.75 73:.25 69:1 64:1 69:1 74:4',.65,-.12)
    # Let the first breath and the last cadence belong to the same hill.
    q.play('glass',88,86,6,.17,.32)
    q.play('harp',95.39,57,2,.119,.28)
    q.play('harp',95.72,64,1.5,.109,.32)
    q.play('flute',20.84,73,.159,.22,-.28)
    q.play('bow',51.27,73,.18,.235,-.18)
    return q.finish()

def meadow():
    q=Score('meadow',70,4,32,3.8,.39,.034)
    # No clock underneath the walk. The chords come in little islands.
    for b,c,l in [(1,'G',6),(8,'D3',5),(14,'E',5),(20,'D5',4),
                  (33,'B',6),(40,'G6',7),(49,'D',6),(59,'A',3),
                  (69,'C',5),(75,'G3',5),(81,'G2',6),(88,'D3',5),
                  (94,'E6',5),(101,'As',6),(111,'D',7),(121,'G6',4)]:
        r,*h=CH[c]
        q.play('felt',b,r+12,l,.29,-.24)
        if b not in (20,59,121):
            q.bed(b+.22,h[:2],l,.112)
        for j,n in enumerate(h):
            if (b+2*j)%5!=0:
                q.play('felt' if j<2 else 'harp',b+[0,.69,1.64,3.25][j],n,3,.24-.025*j,.24)
    q.play('harp',48.74,69,1.8,.143,.34)
    q.play('harp',49.13,74,2.3,.137,.39)
    q.tune('flute',5.5,'69:.5 74:2 78:.5 76:2.5 0:2 71:1.5 69:2',.33,-.16)
    q.tune('harp',22,'66:.5 69:.5 74:2 0:3 76:.5 81:2',.26,.31)
    q.tune('reed',34,'54:1.5 57:.5 62:2 61:.5 59:2 0:2 55:1 59:1.5 62:.5 64:2',.31,-.19)
    q.tune('flute',49.5,'78:1 81:.5 83:1.5 81:2 0:1 78:.5 74:1.5 76:2',.26,.28)
    q.tune('glass',65,'81:3 0:1 79:2 0:2 76:2',.105,-.31)
    q.tune('horn',75,'62:2 67:1 71:1 69:3 0:2 64:1 62:3',.265,-.2)
    q.tune('felt',87.5,CALL,.37,.16)
    q.tune('flute',98,'71:.5 73:.5 74:2 76:2 0:1 69:1.5 73:.5 74:3',.29,-.27)
    q.tune('harp',113,'62:1 69:.5 76:1.5 78:2 0:4 74:.5 71:1 69:2',.28,.34)
    return q.finish()

def night():
    q=Score('night',64,4,24,3.9,.37,.014)
    changes='B G D3 F B E G As D D9 G G6 E B G A3 B F G D3 E As D Fs'.split()
    for i,c in enumerate(changes):
        r,*h=CH[c]
        b=i*4
        q.play('felt',b,r+12,3.97,.365,-.18)
        if i%4!=3:
            q.bed(b,[r,h[1]],3.92,.132)
        q.play('felt',b+.15,h[0],3,.21,-.22)
        if i%4!=2:
            q.play('harp',b+1.48,h[2],2.4,.185,.28)
            q.play('harp',b+2+(.5 if i%3 else 1),h[1],2,.143,.13)
        if i in (0,3,5,10,13,17,18,22):
            q.play('glass',b+(.5 if i%2 else 1),h[1]+24,3,.08,.43)
    # A high, very soft second player answers only the longest rests.
    for b,n in [(13.56,73),(14.13,78),(44.74,83),(45.56,81),(92.39,73),(93.2,78)]:
        q.play('harp',b,n,2,.108,.4)
    q.tune('reed',1.5,'57:.5 62:1.5 66:.5 64:2 59:1 57:2.5 0:1 54:1 57:1 61:2',.405,-.09)
    q.tune('felt',16,'71:1.5 74:.5 78:2 76:2 71:1 69:1 67:1.5 66:.5 62:2 64:3',.47,.14)
    q.tune('flute',31.5,'69:.5 74:2 78:1 76:2 73:1 69:2 0:1 71:2 74:1 76:2 74:1 71:1',.285,-.21)
    q.tune('bow',34,'54:2 57:3 0:1 59:3 55:1 57:3',.188,.22)
    q.tune('reed',48,'55:1.5 59:.5 62:1.5 64:.5 66:2 62:1 0:1 59:1 57:1 55:2 52:2',.374,-.13)
    q.tune('glass',63.5,CALL,.222,.19)
    q.tune('felt',72,'67:1 71:1 74:2 69:1.5 66:.5 62:2 64:2.5 66:.5 67:1 69:2 64:2 62:4',.43,-.06)
    q.tune('reed',81,'59:2 55:1 57:3 0:1 54:3',.24,.18)
    return q.finish()

def village():
    q=Score('village',90,3,40,1.64,.215,.005)
    changes=('G D3 E D5 G D3 As D G D3 E B G A D D '
             'E A D B G D3 E A B F G D3 E A D D '
             'G D3 E B G A D As').split()
    for i,c in enumerate(changes):
        b=i*3
        r,*h=CH[c]
        q.play('pizz',b,r,1.36,.65,-.14)
        if i%4 in [1,2]:
            q.play('pizz',b+2,45 if c=='D3' else r+7,.73,.36,-.1)
        for j in range(2):
            if (i+j)%7==0 or (i in (15,31,39) and j):continue
            for o,n in enumerate(h[j:j+3]):
                q.play('lute',b+j+1+o*.027,n,.67,.204-.032*j,.34)
        if 8<=i<16 or 24<=i<38:
            q.beat('brush',b+1.51,.145,.41)
            q.beat('rim',b+2,.128,-.33)
        if i%4==3:
            q.play('oak',b+2,h[0]+12,.76,.21,-.45)
            q.play('oak',b+2.5,h[1]+12,.5,.165,-.39)
        if 16<=i<24 or 32<=i<39:
            q.bed(b,h[:2],2.36,.138,'box')
    dance='69:.5 74:1 78:.5 76:1 74:.5 69:1.5 66:.5 69:1 71:1 67:.5 64:.5 67:.5 71:.5 69:2 0:.5'
    answer='69:.5 71:1.5 74:.5 79:1 78:1 74:1 69:1 76:1.5 73:.5 69:.5 73:.5 74:2 0:.5'
    wink='66:.5 67:1 71:.5 74:.5 76:.5 74:.5 73:1 69:1 66:1 64:.5 67:.5 71:1 69:1 66:2 0:.5'
    q.tune('reed',-.5,dance+ ' '+answer,.52,-.09,gate=.8)
    q.play('reed',11.36,67,.12,.26,-.09)
    q.play('flute',35.32,71,.16,.237,.11)
    q.play('bow',83.33,66,.14,.24,-.11)
    q.tune('flute',23.5,wink+' '+answer,.46,.11,gate=.83)
    q.tune('box',24,'59:2 55:1 57:2 54:1 55:2 59:1 62:2 0:1 59:2 62:1 61:2 57:1 54:3',.245,-.21)
    q.tune('box',47.5,'71:.5 76:1.5 79:.5 78:1 76:1 73:1 69:1 74:1 73:.5 74:.5 78:1 71:2 0:.5',.5,-.15)
    q.tune('reed',59.5,'62:.5 67:1.5 66:.5 64:1 62:1 57:1 54:1 55:1.5 59:.5 62:1 61:2 0:.5',.48,.17)
    q.tune('bow',71.5,'66:.5 71:1 74:1 78:1 81:1.5 78:.5 76:1 79:1 78:.5 76:.5 74:1 69:2 0:.5 '+answer,.48,-.11)
    q.tune('flute',95.5,dance+' '+answer,.47,.13,gate=.78)
    q.tune('reed',96,'59:1.5 62:.5 64:1 62:1 57:2 59:1 55:1 52:1 54:2 0:1 55:1 59:1 62:1 64:2 61:1 62:2',.32,-.16)
    return q.finish()

def fight():
    q=Score('fight',144,4,48,1.32,.177)
    changes=('Bm G D3 A B E G As B G D A3 E B G A '
             'E G D3 B E G As A B F G D3 E B G A '
             'D G B A3 G D3 E A B G D3 E G As B Fs').split()
    for i,c in enumerate(changes):
        r,*h=CH[c]
        b=i*4
        thin=16<=i<20 or 40<=i<44
        fill=i%8==7
        rhythm=[0,1.5,3] if i%4<2 else [0,1,2.5,3.5]
        if thin: rhythm=[0,2.5]
        for j,t in enumerate(rhythm):
            alt={'D3':45,'A3':40}.get(c,r+7)
            q.play('pizz',b+t,[r,alt,r+12,alt][j],.84,.61 if j==0 else .48,-.15)
            q.beat('skin' if j==0 or t==2.5 else 'heel',b+t,.49 if j==0 else .31)
            if not thin:
                for n in h[:2]:
                    q.play('bow',b+t,n,.49,.273,.26)
        if not thin:
            for t in ([1,3] if i%2 else [1.5,3]):
                q.beat('rim',b+t,.17,-.22)
            for j in range(4):
                q.beat('brush' if j%2 else 'seed',b+j+.53,.096 if j%2 else .061,.38)
        if fill:
            for j in range(4):
                q.beat('heel' if j%2 else 'rim',b+3+j*.25,.15+.048*j,-.28+j*.12)
        seq=([0,1,2,1,3,2,0,1],[0,2,1,3,2,0,1,2],[1,2,3,1,2,1,0,2])[i%3]
        for j,n in enumerate(seq):
            if (thin and j%2) or (not fill and j in (0,5)):continue
            q.play('lute',b+j*.5,h[n],.63,.32 if j%3==0 else .24,-.37)
        if i in (7,15,23,31,39,47):
            q.play('horn',b+2,h[1],1.55,.33,.11)
    a='69:.5 74:1 78:.5 76:.75 74:.25 71:1 0:.5 67:.5 71:.5 74:.5 76:1 74:.5'
    b='69:.5 66:.5 69:.5 74:1 78:.5 81:1 78:.5 76:1.5 73:.5 69:1 0:.5'
    c='66:.5 71:1 74:.5 78:1 76:.5 74:.5 71:.5 67:1 71:.5 74:1 76:.5 79:.5'
    d='78:.5 74:1 71:.5 67:.5 71:.5 74:1 73:.5 69:1 76:.5 73:.5 69:1 0:.5'
    e='71:.5 76:1.5 79:.5 78:.5 76:1 74:.5 71:1 67:.5 71:.5 74:1 0:.5'
    for i,k,tune,shift in [(0,'bow',a,-12),(2,'reed',b,-12),(4,'bow',c,0),(6,'reed',d,0),
        (8,'flute',a,0),(10,'flute',b,0),(12,'bow',e,0),(14,'bow',d,0),
        (16,'reed',e,-12),(18,'reed',b,-12),(20,'flute',e,0),(22,'horn',d,-12),
        (24,'bow',c,0),(26,'flute',d,0),(28,'bow',e,0),(30,'reed',d,0),
        (36,'flute',c,0),(38,'bow',d,0),(40,'reed',a,-12),(42,'bow',b,-12),
        (44,'horn',d,-12),(46,'bow',c,0)]:
        q.tune(k,i*4-.5,tune,.49,-.07 if k in ['bow','horn'] else .09,shift,.83)
    q.tune('horn',127.5,CALL+' '+REPLY,.5,-.09)
    for i in (8,26,32,36):
        q.tune('bow',i*4,'54:1.5 57:1.5 62:1 59:3',.273,.28)
    return q.finish()

def ruin():
    q=Score('ruin',60,5,18,5,.51,.026)
    changes='E D5 C G3 Am E D As E F G C2 Em G D3 E6 As Ds'.split()
    for i,c in enumerate(changes):
        b=i*5
        r,*h=CH[c]
        if i not in (4,7,11,15):
            q.bed(b,[r,h[0]],4.9,.15)
        q.play('felt',b+.08,r+12,4,.36,-.18)
        # Two stone galleries answer the same knuckle tap.
        for j,t in enumerate([.5,2,3] if i%3 else [.5,1,3.5]):
            if (i+j)%5==1:continue
            n=h[[1,2,0][j]]
            q.play('oak',b+t,n,1,.268,-.4)
            q.play('oak',b+t+.685,n,1,.083,.58)
            q.play('glass',b+t+.04,n+12,2,.098,.25)
        if i in (0,3,7,10,12,16):
            q.play('bell',b+1,h[0]-12,5.8,.195,.27)
    q.tune('flute',7,'69:.5 74:1.5 76:2 0:1 79:1 76:.5 74:2',.277,-.13)
    q.tune('reed',21,'60:1 64:1 67:1.5 69:.5 71:2 66:1 64:2',.3,.2)
    q.tune('glass',32.5,CALL,.275,-.24)
    q.tune('horn',42,'59:1.5 62:.5 66:2 61:1 57:1 0:1 59:2 62:1 67:1 64:3',.286,-.21)
    q.tune('flute',61,'71:.5 76:1.5 79:.5 78:1.5 74:2 0:1 71:.5 69:2 66:1 64:2',.27,.12)
    q.tune('felt',74.5,CALL,.39,-.15)
    q.play('bell',87,50,6,.208,-.16)
    return q.finish()

def music():
    scores={}
    for i,compose in enumerate([title,meadow,night,village,fight,ruin]):
        rng.bit_generator.state=np.random.default_rng(SEED+i).bit_generator.state
        scores[compose.__name__]=compose()
    (OUT/'music.json').write_text(json.dumps(scores,indent=2)+'\n')

# Effects. Use the loudest tenth of a second for matching short gestures.
# This also measures a single footfall without diluting it in zero padding.
def strength(x):
    n=1<<(len(x)+1023).bit_length()
    f=np.arange(n//2+1,dtype=F)*SR/n
    k=f*f/(f*f+38**2)*np.sqrt(1+1.51/(1+(1600/(f+.001))**4))
    y=np.fft.irfft(np.fft.rfft(x.T,n)*k,n)[:,:len(x)]
    energy=np.cumsum(np.r_[0.,np.sum(y*y,axis=0)],dtype='d')
    w=min(len(x),4410)
    return 10*np.log10(np.max(energy[w:]-energy[:-w])/w+1e-16)-.691

class FX:
    def __init__(self,name,d,level):
        self.x=np.zeros((round(d*SR),2),F)
        self.name,self.d,self.level=name,d,level

    def add(self,s,y,g,p=0):
        panmix(self.x,y,s,g,p)

    def band(self,s,d,f,g,a=.002,p=0,width=.78,shape=3,rough=0):
        t=ticks(d)
        env = fade(t,min(a,.75*d),min(.24*d,.039))*np.exp(-np.maximum(0,t-a)*shape/d)
        if rough:
            env *= np.maximum(0,1+rough*noise(t,u(59,147),110,1))
        self.add(s,noise(t,f,width*f,1.13)*env,g,p)

    def mode(self,s,d,f,g,a=.0014,p=0,fall=5,bend=0,rate=48):
        t=ticks(d)
        ph=t*f if bend==0 else phase(f*(1+bend*np.exp(-rate*t)))
        self.add(s,cycle(ph+u())*fade(t,a,d*.23)*np.exp(-fall*t/d),g,p)

    def knock(self,s,f,g,d=.105,p=0,hard=.55):
        for h,v,r in [(1,1,1),(1.64,.58,.8),(2.39,.37,.59),(3.73,.21,.45),(5.24,.14,.31)]:
            self.mode(s,d*r,f*h*u(.977,1.023),v*g,p=p,bend=.14)
        self.band(s,.043,f*3.7,g*hard,.0007,p,shape=6)

    def grain(self,s,d,count,f,g,p=0,wide=.19,size=.014):
        # Intermittent friction at a changing contact point.
        for _ in range(count):
            z=u()
            self.band(s+z*d,size*u(.5,1.8),f*u(.59,1.63),g*u(.3,1)*(1-.71*z),
                      .00083,p+u(-wide,wide),.59,3.9)

    def rush(self,s,d,f,g,p=0,up=False,sharp=.6):
        # Moving spectral centre, Doppler bend and a travelling pressure front.
        t=ticks(d)
        x=t/d
        sign=1 if up else -1
        path=1/(1+np.exp(-9*(x-.44)))
        env=line(x,0,0,.13,.16,.39,1,.54,.83,.76,.22,1,0)**sharp
        m=path if up else 1-path
        y=noise(t,f*.57,f*.49,1)*(1-m)+noise(t,f*1.62,f*1.3,1)*m
        y += .31*noise(t,f*3,f*2,1)+.245*cycle(phase(f*(.33+.64*m)))
        self.add(s,y*env*fade(t,.003,.009),g,p*(path*2-1)*sign)

    def brush(self,s,d,g,p=0,f=2100):
        self.band(s,d,f,g,.2*d,p,.87,2.8,.51)
        self.band(s+.012,d*.67,.42*f,.68*g,.23*d,p-.12,.95,2,.42)
        self.grain(s,d*.8,int(13+d*49),f*1.49,g*.66,p)

    def twig(self,s,g,f=460,p=0):
        self.knock(s,f,g,.074,p,.69)
        self.band(s,.046,3250,.53*g,.0006,p,.91,5.3,.38)
        self.grain(s+.004,.029,6,4200,.46*g,p,size=.008)

    def note(self,k,s,n,d,g,p=0,bend=0):
        if k in PIPES:
            y=pipe(k,n,d,1,bend)
        else:
            y=pluck(k,n,d,1)
        self.add(s,y,g,p)

    def save(self,room=0,wet=.19):
        if room: space(self.x,room,wet,.012)
        if self.name!='air':
            t=ticks(self.d)
            self.x *= fade(t,.00065,min(.075,.136*self.d))[:,None]
        self.x *= db(self.level-strength(self.x))
        ceiling(self.x)
        write(self.name,self.x)

def boots():
    a=FX('tap',.12,-27.7)
    a.knock(0,479,.63,.053)
    a.brush(.002,.077,.16,.05,2790)
    a.mode(.011,.094,843,.21)
    a.save()
    for stone in (False,True):
        for i in range(4):
            a=FX('step-'+('stone' if stone else 'grass')+str(i+1),.12 if stone else .14,
                 (-27.1 if stone else -27.65)+[0,-.6,.27,-.32][i])
            f=[149,157,142,153][i]* (1.29 if stone else 1)
            p=[-.06,.057,-.052,.064][i]
            lag=u(.018,.032)
            a.knock(0,f,.56 if stone else .71,.095,p,.237)
            a.band(.001,.088,374 if stone else 268,.46 if stone else .51,.007,p,rough=.25)
            a.knock(lag,f*u(1.2,1.38),.49,.077,p,.31)
            if stone:
                a.knock(.003,u(415,471),.61,.088,p,.31)
                a.mode(lag+.001,.083,u(940,1040),.134,.0017,p)
                a.band(lag,.066,1860,.16,.002,p)
            else:
                a.brush(.003,.124,.25,p,1460)
                a.grain(lag,.071,21,3020,.131,p,size=.011)
            a.save()
    for i in range(2):
        p=(-1)**i*.23
        a=FX('jump'+str(i+1),.2,-25.1)
        a.knock(0,187+i*12,.56,.068)
        a.rush(0,.199,632,.47,p,True)
        a.brush(.013,.13,.15,p)
        for h,g in [(1,.22),(2,.13),(3,.052)]:
            a.mode(.017,.164,(393-28*i)*h,g,.047,p,1.2,-.43,13)
        a.save()
        a=FX('land'+str(i+1),.2,-24)
        for j,s in enumerate([0,.043+i*.012]):
            a.knock(s,126+17*j+6*i,1-.165*j,.132,(-1)**j*.18,.34)
            a.band(s,.138,343,.48,.005,(-1)**j*.16,rough=.24)
        a.brush(.01,.176,.258,p,1760)
        a.save()
    a=FX('thump',.4,-20.3)
    for s,f in [(0,104),(.029,132)]:
        a.knock(s,f,1,.187,.11 if s else -.12)
    a.mode(.003,.31,69,1.07,.009,0,4,.94,29)
    a.band(.007,.31,175,.59,.014,rough=.23)
    a.knock(.015,338,.83,.147,-.12,.29)
    a.band(.018,.186,577,.57,.009,rough=.29)
    a.brush(.037,.347,.29,-.09,1150)
    a.knock(.148,527,.16,.09,.25)
    a.save(.44,.13)
    for i in range(3):
        a=FX('grip'+str(i+1),.14,-26.6)
        a.brush(0,.1,.38,0,1370)
        s=.018+.005*i
        a.knock(s,278+21*i,.64,.083,0,.31)
        a.grain(s,.059,12,2500,.33)
        a.band(s+.022,.067,646,.21,.008,.11,.25,2.9,.29)
        a.save()

def kite():
    a=FX('open',.45,-21.8)
    a.brush(0,.159,.43,0,2070)
    a.rush(.006,.432,629,.53,.81,True)
    for s,f,p in [(.034,334,-.33),(.074,227,.43),(.093,123,0)]:
        a.knock(s,f,1.17,.155,p)
        a.band(s,.147,2530,.32,.001,p,rough=.48)
    for s,n,p in [(.08,69,-.2),(.135,74,.23),(.196,78,.32)]:
        a.note('harp',s,n,.22,.32,p)
    a.save(.46,.17)
    a=FX('fold',.25,-24)
    a.rush(0,.233,890,.58,-.58)
    for j in range(4):
        a.brush(j*.045,.084,.27,.3-.17*j,3010-j*537)
    a.knock(.173,372,.87,.072)
    a.save()
    a=FX('air',4,-29.7)
    a.x=weather(4)
    # Widen the two turbulent streams while keeping the central draft.
    a.x += 1.14*(a.x-a.x.mean(axis=1,keepdims=True))
    a.save()
    for i in range(3):
        big=i==0
        d=.6 if big else .3
        a=FX('splash' if big else 'stroke'+str(i),d,-20.5 if big else -24.5)
        a.band(0,d*.89,223 if big else 352,.83,.027,rough=.4)
        a.mode(0,d*.42,89 if big else 155,1,.009,0,4,1.31,42)
        a.rush(.007,d*.89,695,.47,.58*(-1)**i,True)
        for p in [-.59,.59]:
            a.band(.009,d*.86,1870,.29,d*.18,p,rough=.48)
            a.grain(.027,d*.79,63 if big else 24,3640,.29,p,size=.026)
        # Bubbles shrink as they surface, with a rapidly rising resonance.
        for _ in range(53 if big else 22):
            z=u()
            f=210*2**(u(.14,3.52)+.86*z)
            a.mode(.006+z*d*.83,u(.026,.1),f,(380/f)**.3*u(.1,.37),.002,
                   u(-.69,.69),3.85,-u(.21,.62),u(31,77))
        a.save()

def blade():
    for big,count in [(False,3),(True,2)]:
        for i in range(count):
            p=(-1)**i*.76
            d=.32 if big else .18
            a=FX(('great' if big else 'swing')+str(i+1),d,-22.5 if big else -25.1)
            f=(426 if big else 809)*[1,.88,1.16][i]
            a.rush(0,d*.964,f,1,p,False,1.31)
            a.rush(.009,d*.77,f*2.42,.47,p,False,1.65)
            a.band(0,.047,1453,.23,.003,p*.15)
            a.mode(d*.23,d*.71,1.22*f,.19,.022,-p*.3,3.3,.76,23)
            if not big:
                a.band(.022,.132,3580+155*i,.267 if i!=1 else .38,.043,p*.43,.29,2.8)
            if big:
                a.rush(.05,.264,254,.87,p)
                a.band(.014,.151,308,.42,.033,rough=.36)
            a.save()
    for big,count in [(False,4),(True,2)]:
        for i in range(count):
            p=(-1)**i*.16
            d=.4 if big else .2
            a=FX(('smash' if big else 'hit')+str(i+1),d,-18.6 if big else -22.9)
            f=(133 if big else 224)*[1,.91,1.11,.963][i]
            a.knock(0,f,1.36,.173 if big else .108,0,.58)
            a.twig(.002,.91,f*2.27,p)
            a.mode(.006,d*.65,f*.75,.84,.004,0,4.7,1.12,81)
            for j in range(5 if big else 2):
                a.twig(.012+j*u(.011,.021),.59/(1+.26*j),u(387,796),u(-.39,.39))
            a.brush(.024,d*.83,.33,p,2390)
            a.mode(.003,.105,u(2160,2470),.204,.002,-p)
            if big:
                a.band(.008,.237,174,.76,.01)
                a.band(.019,.189,578,.66,.007,rough=.53)
                a.knock(.042,156,1.03,.187,-p)
                a.grain(.053,.292,29,1740,.61,-p,.53,.024)
            a.save(.39,.134)
    for i in range(2):
        a=FX('bark'+str(i+1),.22,-21.6)
        a.knock(0,298+i*18,1,.126)
        a.knock(.048,407+i*21,.57,.078,-.17)
        a.mode(.026,.158,2592+i*82,.43,.003,.11,2.5,.12,25)
        a.band(.042,.114,2910,.205,.003,-.16,.39,3.2,.23)
        # A stopped, inharmonic rebound falls away from the cutting edge.
        for k,g in [(1,.77),(1.58,.44),(2.72,.31),(4.3,.13)]:
            a.mode(.002,.206,(649+i*44)*k,g,.001,0,3,.43,35)
        a.save()
    a=FX('crack',.6,-18)
    for j,s in enumerate([0,.028,.052,.13,.149,.197,.261,.33]):
        a.twig(s,1.13 if j in (0,3,4) else .67,284+j*48,u(-.46,.46))
    a.knock(.135,141,1.83,.25)
    a.band(.143,.324,284,1.02,.007,rough=.64)
    a.brush(.16,.416,.43,.25,2690)
    a.note('glass',.19,76,.37,.39,-.33)
    a.note('glass',.278,83,.25,.32,.34)
    a.save(.48)
    for i in range(2):
        a=FX('fall'+str(i+1),.6,-21)
        for j in range(8):
            a.twig(j*.03*u(.81,1.14),1/(1+j*.29),u(176,470),u(-.51,.51))
        a.rush(.002,.459,557,.36,.55)
        a.brush(.023,.472,.36,-.23,1920)
        for j in range(4):
            a.brush(.224+j*.085,.092,.22-j*.029,.22,3150)
        a.note('flute',.163,74-i*2,.288,.193,.23,-68)
        a.save(.57)
    a=FX('full',.35,-23)
    a.brush(0,.087,.19,0,2570)
    for s,n,p in [(0,81,-.19),(.068,88,.18)]:
        a.note('glass',s,n,.25,.51,p)
    a.save(.36)

def creak(a,s,d,f0,f1,g,p=0,old=False):
    # Slipping fibres interrupt a continuously bending wooden resonance.
    t=ticks(d)
    x=t/d
    slips=phase((13 if old else 29)*(1+1.41*x+.15*noise(t,33,32,1)))
    freq=(f0+(f1-f0)*x**1.31)*(1+.032*cycle(slips)+.017*noise(t,31,28,1))
    ph=phase(freq)
    y=np.zeros_like(t)
    for k,h in enumerate([.66,1,.27,.41,.18,.31,.11,.12,.09,.048,.057,.04],1):
        y+=h*cycle(ph*k+u())*(.83+.16*cycle(slips*.37+u()))
    y+=noise(t,1040 if old else 1910,1300,1)*.26
    y*=(.19+.81*(.5+.5*cycle(slips))**2)*fade(t,.016,.03)
    a.add(s,y,g,p)
    a.grain(s,d*.93,int(39*d),1200,g*.63,p,size=.023)

def warnings():
    for i in range(2):
        a=FX('notice'+str(i+1),.35,-21.7)
        a.twig(0,.83,537)
        creak(a,.006,.139,271+26*i,487+33*i,.86)
        a.knock(.161,674,.55,.065)
        creak(a,.17,.167,437+i*23,237+i*21,.91)
        a.save(.36,.136)
        a=FX('wind'+str(i+1),.4,-20.2)
        a.knock(0,406+i*22,.81,.057)
        a.knock(.068,542+i*23,.69,.06)
        a.brush(0,.311,.183,0,1590)
        creak(a,.052,.332,216+19*i,555+24*i,.94)
        a.rush(.139,.252,1360,.31,.28,True)
        a.save()
    a=FX('groan',.8,-20)
    a.twig(0,.77,181)
    creak(a,0,.773,87,183,.98,0,True)
    creak(a,.12,.623,137,278,.54,.18,True)
    for j in range(9):
        a.knock(.068+j*.076,143+19*j,.54,.085,-.18)
    a.band(.051,.729,478,.21,.52,rough=.69)
    a.band(.013,.772,2390,.193,.368,0,.23,1.2,.67)
    for j in range(7):
        a.mode(.082+j*.093,.101,1770+96*j,.23,.005,.09,2.73,-.12,40)
    a.save(.51,.146)
    a=FX('slam',.5,-18.8)
    for j in range(2):
        p=.23*(-1)**j
        a.knock(j*.041,97+j*24,1.4,.279,p)
        a.band(j*.041,.371,177,.61,.004,p,rough=.28)
        a.knock(j*.041+.004,347+46*j,.95,.139,p,.47)
        a.band(j*.041,.227,592,.63,.005,p,rough=.45)
        a.band(j*.041,.19,970,.53,.004,p,rough=.51)
    a.mode(0,.45,63,1.26,.003,0,4.1,1.1,39)
    a.grain(.016,.387,38,1350,.51,0,.58,.035)
    a.save(.55,.21)
    for i in range(2):
        a=FX('dodge'+str(i+1),.25,-24.8)
        p=(-1)**i*.69
        a.brush(0,.208,.34,-p*.42,1560)
        a.rush(.002,.224,487+i*57,.62,p)
        a.knock(.093,178+i*22,.83,.122)
        a.brush(.12,.129,.32,p*.57,2470)
        a.save()
    a=FX('fine',.8,-20.6)
    a.rush(0,.238,1040,.72,.89)
    a.rush(.053,.733,475,.28,-.86,True)
    for j,f in enumerate([587.33,881,1174.66,1760,2353]):
        a.mode(.028+j*.041,.766-j*.046,f,.46/(1+j*.42),.025+j*.027,
               (-1)**j*.56,1.7,.074,24)
    a.save(.76,.32)
    for i in range(2):
        a=FX('hurt'+str(i+1),.3,-19.6)
        a.twig(0,1.14,751+52*i)
        a.twig(.022,.83,569)
        a.knock(.012,163,1.27,.138)
        for h,g in [(1,.83),(1.064,.58),(2.36,.29),(3,.14)]:
            a.mode(.013,.261,(308+14*i)*h,g,.004,0,3.7,1.22,16)
        a.grain(.028,.18,14,4230,.32)
        # The thin fracture rings above the descending seal fragments.
        a.mode(.015,.176,3320+129*i,.366,.002,-.1,2.48,.15,31)
        a.save()
    a=FX('down',1.4,-18.9)
    for j in range(3):
        a.twig(j*.097,1-.17*j,699-136*j)
    a.knock(.326,121,1.18,.29)
    a.brush(.246,.76,.27,.19,1240)
    for s,n in [(0,74),(.185,69),(.398,66),(.681,59)]:
        a.note('felt',s,n,.84,.74,-.14)
    a.note('bow',.32,54,.79,.43,.21)
    a.save(1.25,.31)

def landmarks():
    for i in range(2):
        a=FX('horn'+str(i+1),1,-19.6)
        a.band(0,.138,1460,.102,.012)
        for s,n,d,g in [(0,69,.131+i*.018,.78),(.146+i*.018,74,.152,.95),
                        (.314+i*.022,78,.492-i*.021,1)]:
            a.note('horn',s,n,d,g,0,-48 if n==69 else -25)
            a.note('horn',s+.073,n-.068,d,.133,.47,-36)
        a.save(.98,.263)
    for i,n in enumerate([50,57,62]):
        a=FX('bell'+str(i+1),2.6,-18.7)
        a.knock(0,hz(n),.884,.158)
        t=ticks(2.59)
        wobble=cycle(t*(.71+.035*i))
        a.add(0,bronze(hz(n),2.59)*(.86+.14*wobble),.91,.29*wobble)
        a.add(.037,bronze(hz(n)*.9981,2.36),.27,-.38)
        a.save(1.82,.31)
    a=FX('gate',2.4,-18.4)
    a.knock(0,128,1.12,.268)
    a.knock(.143,204,.87,.168,-.31)
    a.band(.151,1.99,117,.82,.19,0,.79,.41,.26)
    a.band(.169,1.91,475,.74,.16,0,.93,.69,.49)
    for j in range(19):
        s=.19+.094*j
        a.knock(s,u(83,142),u(.31,.69),.192,u(-.38,.38))
        a.grain(s,.099,10,1210,.39,u(-.46,.46),size=.037)
    a.mode(1.938,.42,73,1.34,.006,0,4.6,1.57,34)
    a.knock(1.94,156,1.52,.326)
    a.brush(1.961,.412,.39,.27,1100)
    a.save(1.14,.24)
    a=FX('chest',.9,-21)
    a.knock(0,677,.92,.127)
    for j in range(3):
        a.mode(.031,.251,971*(1,1.542,2.673)[j],.44/(1+j))
    a.knock(.128,218,1.21,.158)
    creak(a,.185,.37,182,311,.43,-.25,True)
    a.knock(.542,247,.81,.197,.18)
    a.note('harp',.476,69,.41,.55)
    a.note('glass',.639,76,.29,.413,.27)
    a.save(.82)

def post():
    # Letters resolve the horn's suspended E. In the camp the same notes
    # open out an octave higher, like petals catching the light in sequence.
    a=FX('find',1.6,-18.7)
    a.knock(0,533,.49,.071)
    for j,n in enumerate([62,66,69,74,78,81,86]):
        s=[0,.078,.153,.232,.374,.515,.759][j]
        a.note('harp',s,n,1,.76,.38*cycle(j*.36))
        a.note('glass',s+.013,n+12,.79,.244,-.23)
    a.note('horn',.506,69,.596,.344,.18)
    a.save(1.13,.225)
    a=FX('letter',1.8,-18.2)
    a.band(0,.054,2350,.113,.002,-.1)
    a.brush(0,.321,.199,-.13,1850)
    a.knock(.029,386,.51,.089)
    for j,n in enumerate([50,57,62,66,71]):
        a.note('felt',.057+j*.038,n,1.53,.36,.36-j*.156)
    for s,n,d in [(.094,69,.17),(.274,74,.334),(.62,78,.158),(.78,76,.263),(1.067,74,.55)]:
        a.note('reed',s,n,d,.499,-.07)
        a.note('harp',s,n,d+.19,.31,.24)
    a.note('bow',.51,57,.97,.203,-.27)
    a.note('glass',1.08,86,.66,.146,.33)
    a.save(1.4,.3)
    for i in range(2):
        a=FX('stamp'+str(i+1),.3,-25)
        a.knock(0,375+27*i,.83,.08)
        a.brush(.007,.104,.28,.16,3210)
        a.note('oak',.011,78+i,.18,.64)
        a.note('harp',.077+i*.01,85+i,.21,.38,.16)
        a.save(.32,.13)
        a=FX('bird'+str(i+1),.5,-23.9)
        for j in range(4):
            s=j*(.105+i*.007)
            a.brush(s,.096,.47-j*.061,(-1)**j*.39,2370+257*j)
            a.band(s,.08,680+j*126,.37,.025,rough=.21)
        a.mode(.236,.137,1390+i*125,.194,.018,.31,1.96,-.46,26)
        a.mode(.353,.106,1720+i*103,.14,.013,.47,2.3,-.36,29)
        a.save(.47,.11)
    a=FX('catch',.7,-21.2)
    a.brush(0,.286,.39,-.19,2610)
    a.brush(.082,.183,.42,.26,1680)
    a.knock(.178,430,.98,.109)
    for j,n in enumerate([81,78,74]):
        a.note('harp',.191+.093*j,n,.43,.63,.24-.24*j)
    a.save(.59)
    a=FX('rest',1.4,-20)
    for j,n in enumerate([62,69,74]):
        a.knock(j*.182,353+j*46,.5,.098)
        a.note('felt',j*.182,n,1,.62,-.16+j*.18)
    a.rush(.017,1.287,479,.146,.74,True)
    a.note('flute',.288,66,.752,.31,.27)
    a.note('reed',.34,57,.759,.23,-.29)
    a.save(.94,.27)
    a=FX('healed',2.6,-17.8)
    a.twig(0,.98,336)
    a.knock(.025,142,1.09,.257)
    for j in range(9):
        a.twig(.054+j*.046,.46/(1+j*.34),u(286,672),u(-.67,.67))
    a.rush(.036,1.962,671,.28,.84,True)
    a.brush(.14,.872,.17,.39,2350)
    for j,n in enumerate([43,55,59,62,66,69]):
        a.note('silk',.106+j*.061,n,1.808,.336,-.46+.17*j)
    for j,n in enumerate([57,62,66,64,71,69,74,78,76,81,86]):
        s=.257+j*.13
        a.note('harp',s,n,.97,.56,.56*cycle(j*.269))
        a.note('glass',s+.014,n+12,.831,.163,-.41*cycle(j*.269))
    a.note('horn',1.18,62,.996,.36,-.093)
    a.save(1.95,.35)
    a=FX('sharp',.7,-21)
    a.band(0,.323,3290,.48,.039,rough=.68)
    a.rush(.005,.383,1340,.38,.58,True)
    for h,g in [(1,.6),(2.71,.31),(4.195,.15),(5.43,.081)]:
        a.mode(.224,.466,1117*h,g,.0017,0,3.21,-.047,29)
    a.save(.55)
    a=FX('page',.2,-26.7)
    a.brush(0,.169,.48,-.18,2280)
    a.band(.029,.116,687,.41,.029,.14,rough=.47)
    a.brush(.092,.104,.27,.27,3310)
    a.save()
    for i in range(3):
        a=FX('talk'+str(i+1),.09,-28.25)
        a.knock(0,[597,634,568][i],.57,.063,0,.19)
        a.band(.002,.073,1790,.15,.009,rough=.37)
        a.save()

def effects():
    for i,render in enumerate([boots,kite,blade,warnings,landmarks,post]):
        rng.bit_generator.state=np.random.default_rng(SEED+100+i).bit_generator.state
        render()

if __name__=='__main__':
    start=time.perf_counter()
    OUT.mkdir(parents=True,exist_ok=True)
    effects()
    music()
    print('Finished in %.2f seconds' % (time.perf_counter()-start))
