# python3 sound-make.py : computes the sounds of the water side. The walk is in F at 96 steps a minute, eight bars, plucked strings and a clarinet.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(14); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(R*s))
def save(n,x,peak,fade=.02,loop=False):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def pluck(n,s=1.1,d=.35): t=T(s); f=hz(n); return sum(g*np.sin(2*np.pi*f*h*t*(1+.0002*h*h))*np.exp(-t/(d/h**.8)) for h,g in ((1,1),(2,.55),(3,.3),(4,.16),(5,.08)))*(1-np.exp(-t/.002))+band(rng.normal(size=len(t)),800,4000)*np.exp(-t/.004)*.12
def clar(n,s):
    t=T(s+.06); f=hz(n)*(1+.004*np.sin(2*np.pi*5*t)*np.minimum(1,t/.3)); ph=2*np.pi*np.cumsum(f)/R; x=sum(g*np.sin(h*ph) for h,g in ((1,1),(3,.38),(5,.16),(7,.06),(2,.04))); return x*np.minimum(1,t/.035)*np.minimum(1,(s+.06-t)/.06)
B=60/96; L=int(R*32*B); x=np.zeros(L)
def put(y,b,v): i=(int(b*B*R)+np.arange(len(y)))%L; np.add.at(x,i,y*v)
CH=[(41,57,60,65),(41,57,60,65),(46,58,62,65),(41,57,60,65),(43,58,62,67),(48,58,60,64),(41,57,60,65),(48,58,60,64)]
for k,c in enumerate(CH):
    put(pluck(c[0],1.2,.5),k*4,.9); put(pluck(c[0]+7 if k%2==0 else c[0]-5,1,.45),k*4+2,.7)
    for b in (1,3): [put(pluck(n,.6,.16),k*4+b+.02*i,.32) for i,n in enumerate(c[1:])]
for b,n,s in ((0,72,.9),(1,69,.45),(1.5,72,.45),(2,77,1.4),(4,76,.45),(4.5,74,.45),(5,72,.9),(6,69,1.6),(8,70,.9),(9,74,.45),(9.5,77,.45),(10,79,1.2),(11.5,77,.4),(12,72,2.4),(16,74,.9),(17,70,.45),(17.5,74,.45),(18,79,1.4),(20,77,.45),(20.5,76,.45),(21,74,.45),(21.5,72,.45),(22,76,1.6),(24,77,.45),(24.5,76,.45),(25,77,.45),(25.5,81,.45),(26,77,1.3),(28,72,.45),(28.5,74,.45),(29,76,.45),(29.5,74,.45),(30,72,1.2)): put(clar(n-5+5,s*B),b,.42)
n=int(R*.6); ir=band(rng.normal(size=n),200,3500)*np.exp(-np.arange(n)/R/.12); ir/=np.sqrt((ir**2).sum()); k=np.zeros(L); k[:n]=ir; x+=.16*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(k),L); save('walk',x,.6,loop=True)
S=6; n=int(R*S); t=np.arange(n)/n; w=band(rng.normal(size=n),250,1300,3); w/=w.std(); w*=1+.5*np.sin(2*np.pi*2*t)*np.sin(2*np.pi*3*t+1); save('water',w,.25,loop=True)
def quack(f0,s,p):
    t=T(s); f=f0*(1+.25*np.exp(-t/.03)-.18*t/s); ph=np.cumsum(f)/R; saw=2*(ph%1)-1; y=band(saw,700,1500)*1.5+band(saw,2200,3200)*.7+band(saw,150,500)*.25; return y*np.minimum(1,t/.008)*np.minimum(1,(s-t)/.05)*(1+.25*np.sin(2*np.pi*48*t))
save('quack',quack(520,.17,1),.5); save('mother',np.concatenate([quack(255,.2,1),np.zeros(int(R*.05)),quack(235,.26,1)]),.55)
t=T(.09); save('pat',band(N(.09),250,1600)*np.exp(-t/.013)+.5*np.sin(2*np.pi*170*t)*np.exp(-t/.02),.4)
def bell(ns,gap,d,s): 
    z=np.zeros(int(R*(gap*len(ns)+s)))
    for i,m in enumerate(ns): y=pluck(m,s,d); a=int(R*gap*i); z[a:a+len(y)]+=y[:len(z)-a]
    return z
save('tap',pluck(72,.2,.05),.35); save('move',pluck(79,.1,.03),.22); save('nope',bell([55,52],.09,.08,.25),.35); save('lift',bell([67,72],.05,.06,.2),.3); save('drop',bell([72,65],.05,.07,.2)+0,.35)
save('learn',bell([72,77],.07,.16,.5),.45); save('star',bell([77,81,84,89],.06,.25,.9),.5); save('fish',bell([84,89],.05,.08,.3),.3); save('buy',bell([65,69,72,77],.07,.2,.7),.45); save('done',bell([65,69,72,77,81,84],.11,.35,1.3),.5)
t=T(.4); save('basket',band(N(.4),700,2600)*(np.maximum(0,np.sin(2*np.pi*13*t))**3)*np.exp(-t/.16),.35); t=T(.35); save('page',band(N(.35),1500,6000)*np.exp(-((t-.1)/.06)**2),.25)
t=T(.6); save('splash',band(N(.6),400,3200)*np.exp(-t/.12)*(1-np.exp(-t/.01)),.45)
t=T(2.6); r=band(N(2.6),1200,6500)*.5
for a in rng.random(150)*2.5: i=int(a*R); y=np.sin(2*np.pi*(900+rng.random()*1500)*T(.02))*np.exp(-T(.02)/.005); r[i:i+len(y)]+=y[:len(r)-i]*1.6
save('rain',r*np.minimum(1,t/.4)*np.minimum(1,(2.6-t)/.9),.4)
