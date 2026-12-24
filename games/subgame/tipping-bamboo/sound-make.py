# python3 sound-make.py : computes the sounds of the garden. The knock of the bamboo and the bowls are the play itself, so they are made here:
# the bowls have to be tuned exactly, and the knock has to begin at the first sample.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=0.01):
    x=x-x.mean() if len(x)>R*5 else x; k=int(R*fade)
    if fade: x[-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4); return np.fft.irfft(f,len(x))
def ring(t,f,d,a): return a*np.sin(2*np.pi*f*t)*np.exp(-t/d)
def room(x,s=0.9,wet=0.16):
    n=int(R*s); ir=rng.normal(size=n)*np.exp(-np.arange(n)/R/(s/5)); ir=band(ir,200,3800); ir/=np.sqrt((ir**2).sum()); L=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L); return np.concatenate([x,np.zeros(n)])+y*wet
def knock(f,seed):
    t=T(.5); r=np.random.default_rng(seed); x=band(r.normal(size=len(t)),300,2600)*np.exp(-t/.0035)*1.3
    for q,d,a in [(1,.055,1),(2.05,.032,.5),(2.9,.02,.32),(4.6,.011,.2)]: x+=ring(t,f*q*(1+.004*r.normal()),d,a)
    x+=ring(t,f*.5,.05,.35); x[:20]*=np.linspace(0,1,20); return room(x,.7,.2)
for i,f in enumerate([392,408,380]): save(f'knock{i+1}',knock(f,20+i),.8)
# A stone bowl with water in it: a warm tone, a second one just beside it, a soft splash at its start.
t=T(4.2); x=np.zeros(len(t))
for q,d,a in [(1,1.5,1),(1.0035,1.3,.55),(2.01,.7,.32),(2.76,.42,.2),(4.07,.2,.12),(5.4,.1,.07)]: x+=ring(t,523.25*q,d,a)
x*=1-np.exp(-t/.004); s=band(rng.normal(size=len(t)),700,5200)*np.exp(-t/.05)*.5; save('bowl',room(x+s,1.6,.22),.75,.4)
def drop(f0,f1,d,seed):
    t=T(.22); f=f0+(f1-f0)*(1-np.exp(-t/.03)); x=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t/d)*(1-np.exp(-t/.0015)); return room(x,.4,.1)
for i,(a,b) in enumerate([(700,1250),(820,1500),(620,1100)]): save(f'drip{i+1}',drop(a,b,.028,i),.4)
for i in range(2):
    t=T(.8); x=band(rng.normal(size=len(t)),500,4200)*(t/.05)*np.exp(-t/.11)
    for k in range(16): a=rng.uniform(0,.45); g=drop(rng.uniform(500,1300),rng.uniform(1000,2300),.02,k)*rng.uniform(.05,.2); p=int(a*R); m=min(len(g),len(x)-p); x[p:p+m]+=g[:m]
    save(f'pour{i+1}',room(x,.5,.12),.4)
def wood(f,d,p,n): t=T(.16); x=ring(t,f,d,1)+ring(t,f*2.3,d*.5,.4)+band(rng.normal(size=len(t)),400,2500)*np.exp(-t/.004); x[:16]*=np.linspace(0,1,16); save(n,x,p)
wood(330,.03,.5,'tap'); wood(520,.014,.3,'move'); wood(240,.045,.6,'place'); wood(440,.03,.45,'lift')
t=T(.3); x=np.concatenate([ring(t,220,.035,1),ring(t,185,.05,1)]); save('nope',x,.4)
t=T(3.6); x=np.zeros(len(t))
for i,q in enumerate([1,1.1225,1.4983,2,2.2449]):
    p=int(i*.17*R); u=t[:len(t)-p]; x[p:]+=(ring(u,523.25*q,.9,1)+ring(u,523.25*q*2.01,.4,.25))*(1-np.exp(-u/.006))
save('solved',room(x,1.6,.25),.6,.4)
t=T(1.6); x=band(rng.normal(size=len(t)),1200,6000)*np.sin(np.pi*np.minimum(1,t/1.6))**2; save('grow',room(x,.6,.2),.28,.1)
# Loops: the tail is laid over the beginning so that no seam is heard.
def loop(n,x,c,peak): c=int(c*R); k=np.linspace(0,1,c); y=x[:-c].copy(); y[:c]=y[:c]*np.sqrt(k)+x[-c:]*np.sqrt(1-k); save(n,y,peak,0)
R=22050; S=25; n=R*S; t=np.arange(n)/R
def slow(f,seed): r=np.random.default_rng(seed); m=int(S*f)+3; return np.interp(t,np.arange(m)/f,r.uniform(0,1,m))
brook=band(rng.normal(size=n),350,1700)*(.6+.4*slow(3,1))*.5+band(rng.normal(size=n),900,3200)*slow(7,2)**2*.35
wind=band(rng.normal(size=n),120,620)*slow(.3,3)**2*.9
day=brook+wind
def chirp(x,at,f,k,a):
    for i in range(k):
        d=.075+.02*rng.uniform(); m=int(d*R); u=np.arange(m)/R; q=f*(1+.16*np.sin(np.pi*u/d)-.05*i); g=np.sin(2*np.pi*np.cumsum(q)/R)*np.sin(np.pi*u/d)**2*a; p=int((at+i*.13)*R); x[p:p+m]+=g[:max(0,len(x)-p)]
for at,f,k,a in [(2.4,3100,3,.16),(7.8,2500,2,.1),(8.6,2600,4,.08),(13.1,3500,5,.09),(18.2,3000,3,.14),(20.6,2450,2,.08)]: chirp(day,at,f,k,a)
loop('day',day,2,.42)
night=brook*.45+wind*.4
for f,sp,a,ph in [(4150,2.3,.1,0),(3680,1.7,.085,.4),(4600,3.1,.04,.9)]:
    e=np.clip(np.sin(2*np.pi*(t*sp/2.5+ph)),0,1)**.6*(.5+.5*np.sin(2*np.pi*t*31))*(slow(.5,int(f))*.8+.2); night+=np.sin(2*np.pi*f*t)*e*a
loop('night',night,2,.36)
