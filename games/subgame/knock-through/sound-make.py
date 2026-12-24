# python3 sound-make.py : computes the sounds of the inn: plaster and bricks, coins, sea and rain, a plucked song of the evening.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(17); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(R*s))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v,wrap=False):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def bell(n,s,d,g=((1,1),(2.76,.4),(5.4,.2))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.6)) for h,v in g)*np.minimum(1,t/.002)
def pluck(n,s,bright=.5):
    p=int(R/hz(n)); d=band(np.tile(rng.uniform(-1,1,p),3),60,1200+4500*bright)[p:2*p]; y=np.empty(int(R*s))
    for i in range(0,len(y),p): k=min(p,len(y)-i); y[i:i+k]=d[:k]; d=.994*(.5*d+.5*np.roll(d,1))
    return y*np.minimum(1,np.arange(len(y))/30)*np.minimum(1,(len(y)-np.arange(len(y)))/400)
def knock(f,d,s=.25): t=T(s); return np.sin(2*np.pi*f*t*(1-.15*t/s))*np.exp(-t/d)
def seq(ns,step,s,d):
    x=np.zeros(int(R*(len(ns)*step+s)))
    for i,n in enumerate(ns): add(x,bell(n,s,d),i*step,1)
    return x
def song():
    B=60/84; x=np.zeros(int(R*32*B)); mel=[(0,69,2),(2,72,1),(3,74,1),(4,76,3),(7,74,1),(8,72,1.5),(9.5,69,.5),(10,67,2),(12,69,3.5),(16,76,1.5),(17.5,79,.5),(18,76,1),(19,74,1),(20,72,2),(22,74,1),(23,69,1),(24,67,1.5),(25.5,64,.5),(26,67,1),(27,69,1),(28,69,3.5)]
    for b,n,s in mel: add(x,pluck(n,s*B+.6,.7),b*B,.8,True)
    for b in range(0,32,2):
        r=[45,45,41,43,45,45,40,45,45,48,41,43,40,43,45,45][b//2]; add(x,pluck(r,1.6,.2),b*B,.7,True)
        for q,w in ((12,.5),(19,1),(24,1.5)): add(x,pluck(r+q,1,.35),(b+w)*B,.28,True)
    return x
save('song',song(),.5,loop=True,slow=2)
t=T(8); save('waves',band(N(8),120,2600,2)*(.35+.65*np.sin(np.pi*t/4)**4)+band(N(8),60,400,2)*1.2*(.6+.4*np.cos(np.pi*t/4)),.45,loop=True,slow=2)
x=band(N(5),700,5000,3)*.5
for _ in range(90): add(x,bell(80+rng.integers(0,14),.09,.02),rng.random()*5,.18*rng.random(),True)
save('rain',x,.35,loop=True,slow=2)
save('tap',knock(520,.02,.1)+band(N(.1),900,3500)*np.exp(-T(.1)/.008)*.3,.35); save('move',knock(760,.012,.07),.18); save('nope',seq([52,50],.1,.22,.07),.35)
x=np.zeros(int(R*.4)); add(x,knock(170,.05,.3),0,1); add(x,band(N(.12),1200,6000)*np.exp(-T(.12)/.012),0,1.1); add(x,band(N(.06),2000,7000)*np.exp(-T(.06)/.006),.09,.5); save('crack',x,.7)
x=np.zeros(int(R*1.3))
for i in range(26): add(x,knock(90+rng.random()*220,.03+rng.random()*.03,.2)+band(N(.2),300,3800)*np.exp(-T(.2)/.03)*.7,.02+(i/26)**1.5*.75,1-.028*i)
x+=band(N(1.3),300,5200,2)*np.exp(-T(1.3)/.28)*np.minimum(1,T(1.3)/.04)*.8; save('crumble',x,.65,.3)
x=np.zeros(int(R*.9))
for a in (0,.24): add(x,band(N(.2),1500,5200)*np.sin(np.pi*T(.2)/.2)**2,a,.7)
for a in (.52,.66): add(x,knock(300,.03,.15),a,.9)
save('trowel',x,.45); save('bell',seq([88,91],.12,.9,.3),.3); x=np.zeros(int(R*.7))
for i in range(3): add(x,knock(130,.03,.12),i*.12,.7)
add(x,bell(76,.4,.12),.32,.5); save('come',x,.4); save('coin',seq([88,93,96],.055,.35,.09),.35)
def run(ns,step,s,b,extra=0):
    x=np.zeros(int(R*(len(ns)*step+s+extra)))
    for i,n in enumerate(ns): add(x,pluck(n,s,b),i*step,1)
    return x
save('lamps',run((69,64,60,57),.13,1.2,.3),.4,.3); save('morning',run((57,64,69,72),.1,.9,.6),.38,.3); tt=T(.6); save('page',band(N(.6),900,6000)*np.sin(np.pi*np.minimum(1,tt/.5))**2*(1+.5*np.sin(60*tt)),.35)
save('gift',seq([72,76,79,84,88],.09,1.1,.3),.4,.2); x=run((57,64,69,72,76,81,84,88),.12,1.6,.7,.3); add(x,bell(93,1.4,.5),.95,.5); save('cheer',x,.5,.4); save('short',run((64,62,57),.2,1,.3),.4,.3)
x=np.zeros(int(R*2.2))
for i in range(3): add(x,knock(190,.05,.3)+band(N(.3),200,1500)*np.exp(-T(.3)/.02)*.4,i*.62,1)
save('knocks',x,.5)
