# python3 sound-make.py : computes every sound of the island: breath, burps, bubbling, the bang, soft lava, waves, fourteen residents, a day and a night tune.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(812); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=True):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def note(n,s,d,g=((1,1),(2,.3),(3,.12))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.5)) for h,v in g)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def reed(n,s,b=.7): t=T(s); ph=2*np.pi*hz(n)*t+.12*np.sin(2*np.pi*5*t); return sum(np.sin(ph*k)*b**k for k in range(1,9))*np.minimum(1,t/.03)*np.minimum(1,(s-t)/.05)
def knock(f,d,s=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-.2*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
def whis(n,s,bend=.05,v=5.5):
    t=T(s); f=hz(n)*(1-bend*np.exp(-t/.035))*(1+.006*np.sin(2*np.pi*v*t)); ph=2*np.pi*np.cumsum(f)/R; return (np.sin(ph)+.12*np.sin(2*ph))*np.minimum(1,t/.018)*np.exp(-t/(s*.42))*np.minimum(1,(s-t)/.04)
def puff(lo,hi,s,p=1): t=T(s); return band(N(s),lo,hi)*np.sin(np.pi*(t/s)**p)**2
def soft(x): n=int(.6*R); y=x[:-n].copy(); y[:n]=y[:n]*np.linspace(0,1,n)**.5+x[-n:]*np.linspace(1,0,n)**.5; return y
z=lambda s:np.zeros(int(round(R*s)))
SOFT=((1,1),(2,.18),(3,.05)); FELT=((1,1),(2,.32),(3,.1),(4,.04))
def slide(a,b,s,d=.12): t=T(s); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/s))/R)*np.exp(-t/d)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def seq(s,l,v=.8,g=SOFT,d=.4,L=.9):
    x=z(s)
    for at,n in l: add(x,note(n,L,d,g),at,v,False)
    return x
def thud(f,s=.4,d=.09): return knock(f,d,s)+.5*band(N(s),60,900)*np.exp(-T(s)/.03)
def clap(): t=T(.16); e=sum(np.where(t>q,np.exp(-(t-q)/.012),0) for q in (0,.011,.021)); return band(N(.16),700,3600)*(e+.35*np.exp(-t/.05))
def mix(s,*parts):
    x=z(s)
    for at,y,v in parts: add(x,y,at,v,False)
    return x
def vowel(f0,f1,s,form,d=.5):
    # a small throat: a buzzing tone through three soft peaks
    t=T(s); f=f0*(f1/f0)**(t/s)*(1+.02*np.sin(2*np.pi*19*t)); ph=2*np.pi*np.cumsum(f)/R; x=sum(np.sin(ph*k)/k for k in range(1,14)); y=sum(band(x,c*.82,c*1.18,6)*v for c,v in form); return y*np.minimum(1,t/.03)*np.minimum(1,(s-t)/.08)*np.exp(-t/d)
def blob(f,s=.12,up=1.9): t=T(s); return np.sin(2*np.pi*np.cumsum(f*(1+(up-1)*(t/s)**2))/R)*np.exp(-t/(s*.34))*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
O=((420,1),(780,.6),(2300,.1)); A=((640,1),(1080,.6),(2500,.14))
save('burp1',mix(.75,(0,vowel(150,96,.55,O,.4),1),(.02,puff(200,900,.4),.25)),.42); save('burp2',mix(.6,(0,vowel(190,130,.4,O,.3),1),(.3,blob(300),.3)),.4); save('burp3',mix(.95,(0,vowel(130,82,.42,O,.4),1),(.36,vowel(170,110,.5,A,.35),.8)),.42)
save('bubble1',mix(1.7,*[(.09*i+.03*(i%3),blob(170+37*((i*5)%7),.17),.8-.03*i) for i in range(15)],(0,vowel(110,84,.9,O,.6),.45)),.42); save('bubble2',mix(1.9,*[(.1*i+.04*(i%2),blob(140+31*((i*4)%9),.19),.8-.03*i) for i in range(16)],(0,vowel(98,76,1.1,O,.7),.45)),.42)
save('bang',mix(2,(0,knock(74,.32,1.4),1),(0,puff(60,700,.9,.35),.7),(.02,vowel(120,210,.35,A,.3),.35),(.3,puff(300,1600,1.3,.6),.16)),.62); save('splash',mix(1.5,(0,thud(120,.4,.1),.7),(.02,puff(500,4200,1.2,.32),1),*[(.35+.13*i,blob(380+90*((i*3)%5),.12),.25) for i in range(6)]),.44); save('thud',mix(.8,(0,thud(92,.5,.13),1),(.08,puff(150,900,.6,.5),.35)),.5)
save('plop',blob(240,.14,1.6),.3); save('sigh',mix(1.3,(0,puff(350,2100,1.2,.5),1),(.05,vowel(260,170,.9,A,.55),.16)),.26); save('breath',puff(700,2800,1.1,1.6),.16); save('hop',slide(280,520,.2,.09),.22); save('tick',knock(620,.014,.06),.2); save('zone',mix(.5,(0,note(72,.45,.2,FELT),1),(.05,note(79,.4,.2,FELT),.7)),.28)
save('come',seq(1.9,((0,67),(.13,71),(.26,74),(.42,79),(.62,83)),g=FELT,d=.5,L=1.2),.42); save('pair',seq(1.5,((0,76),(.12,79),(.3,76),(.42,81)),g=SOFT,d=.4,L=1),.36); save('lost',seq(1.1,((0,67),(.18,65),(.36,62)),g=FELT,d=.3,L=.7),.3); save('full',mix(3.2,(0,seq(2.8,((0,67),(.2,71),(.4,74),(.6,79),(1,78),(1.2,79),(1.4,83),(1.8,86)),g=FELT,d=.7,L=1),1),(.6,note(55,2,.9,FELT),.7),(1.8,note(59,1.3,.9,FELT),.6)),.48,fade=.3)
save('bell',mix(1.4,(0,note(84,1.3,.5,((1,1),(2.7,.35),(5.1,.1))),1),(.22,note(84,1.1,.5,((1,1),(2.7,.35),(5.1,.1))),.8)),.28); save('bite',mix(.7,(0,puff(400,3000,.6,.4),1),(.1,knock(260,.04,.2),.4)),.28); save('dig',mix(.6,(0,puff(900,3800,.16),.7),(.14,thud(170,.25,.05),.8),(.3,tick(800,2600,.02,.1),.5)),.34); save('lamp',note(88,.8,.4,SOFT),.26); save('page',puff(900,4200,.2,.6),.16); save('tap',knock(480,.02,.09)+.2*tick(900,2800,.006,.09),.28); save('move',tick(700,2400,.01,.05)+.5*knock(640,.012,.05),.17); save('nope',mix(.3,(0,knock(230,.04,.14),1),(.12,knock(195,.05,.16),1)),.28)
# The residents, each by one small noise of their own.
save('r0',mix(.5,*[(.09*i,tick(1500,5200,.008,.05),1) for i in (0,1,3,4)]),.26); save('r1',mix(.8,(0,puff(300,1500,.35),.6),(.3,puff(300,1500,.4),.8)),.24); t=T(.6); save('r2',reed(62,.6,.72)*(1+.6*np.sin(2*np.pi*9*t))*np.exp(-t/.5),.24); save('r3',mix(1,*[(.1*i,blob(420+60*(i%3),.12),.6) for i in range(5)],(.2,vowel(230,170,.7,A,.5),.35)),.28); save('r4',mix(.9,(0,knock(210,.05,.25),1),(.2,knock(180,.05,.25),.8),(.4,puff(300,1800,.45),.3)),.3)
save('r5',mix(.7,(0,puff(1500,5200,.18),1),(.24,puff(1700,5600,.22),.9)),.18); save('r6',mix(1.9,(0,reed(41,1.4,.5),.8),(0,note(41,1.8,.9,SOFT),.6)),.3); save('r7',seq(1.2,((0,91),(.12,96),(.3,93)),d=.35,L=.8),.22); save('r8',mix(.6,(0,puff(600,2600,.2),.6),(.2,blob(200,.2,1.5),1)),.32); t=T(.22); q=lambda a:slide(2500*a,1700*a,.12,.06); save('r9',mix(.8,(0,q(1),1),(.14,q(1.1),.8),(.26,q(.94),1),(.42,q(1.06),.7)),.18)
save('r10',mix(.9,(0,puff(400,2400,.8,1.3),.8),(.3,slide(500,900,.4,.2),.25)),.24); b=((1,1),(2.76,.4),(5.4,.15)); save('r11',mix(1.6,*[(.24*i,note(79,1.1,.4,b),.8) for i in range(3)]),.3); save('r12',mix(.8,*[(.13*i,puff(1800,5600,.12),.7) for i in range(4)]),.16); save('r13',note(55,2.6,1.1,((1,1),(2.0,.4),(2.98,.25),(4.2,.1))),.32,fade=.4)
# Waves come and go every four seconds.
s=8.6; t=T(s); w=band(N(s),120,1500)*(.35+.65*np.sin(np.pi*((t/4.0)%1))**2)+.35*band(N(s),1200,5000)*np.sin(np.pi*((t/4.0+.3)%1))**4; save('sea',soft(w),.3,loop=True,slow=2)
def bar(n,s,v=1): return v*note(n,s,.42,((1,1),(3.9,.16),(9.2,.03)))
def tune(name,beat,chords,mel,v,pad=.05,dark=False):
    s=beat*3*len(chords); x=z(s)
    for i,(root,*c) in enumerate(chords):
        o=i*3*beat; add(x,note(root,beat*3,1.2,SOFT),o,.55)
        for k in (1,2):
            for n in c: add(x,bar(n,1),o+k*beat,.13 if dark else .2)
        for n in c: add(x,band(reed(n,beat*3.2,.4),100,900),o,pad)
    for at,n in mel: add(x,(note(n,1.6,.7,SOFT) if dark else bar(n,1.2)),at*beat,.5)
    save(name,x,v,loop=True,slow=2)
tune('day',.46,((43,59,62),(48,60,64),(43,59,62),(50,60,66),(40,59,64),(48,60,64),(50,60,66),(43,59,62)),((0,74),(1,79),(2,78),(3,76),(5,72),(6,74),(7,71),(8,67),(9,69),(11,72),(12,71),(13,76),(14,79),(15,76),(16,72),(17,76),(18,74),(19,72),(20,69),(21,71),(22,67)),.26)
tune('night',.62,((43,58,62),(41,57,60),(39,58,62),(38,57,62),(43,58,62),(48,60,63),(38,54,60),(43,58,62)),((0,74),(2,70),(4,72),(6,70),(8,67),(9,69),(12,74),(13,75),(15,72),(18,69),(20,66),(21,67)),.22,pad=.07,dark=True)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB', len(os.listdir(out)))
