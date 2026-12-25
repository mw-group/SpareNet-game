# python3 sound-make.py : computes the sounds of a floe: water, frost, felt, a small fire, a calm sea.
import numpy as np, wave, os
R=19000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(619); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy()
    if k: x[len(x)-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x=x.copy(); u=np.linspace(0,np.pi/2,k); x[:k]=x[:k]*np.sin(u)+x[-k:]*np.cos(u); return x[:-k]
def at(x,y,s): a=int(R*s); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]; return x
def wood(f=300,d=.05,s=.3): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k)) for k,a in ((1,1),(2.4,.5),(4.1,.25)))+band(N(t),300,1800)*np.exp(-t/.012)*.6
def drop(f,s=.5,d=.09): t=T(s); return np.sin(2*np.pi*(f*t+f*.5*(1-np.exp(-t*22))/22*-1))*np.exp(-t/d)*(1-np.exp(-t/.002))
def pluck(f,s=1.6,d=.4): t=T(s); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k))/k**1.5 for k in range(1,7))*(1-np.exp(-t/.003))
def flute(f,s): t=T(s); e=np.minimum(1,t/.12)*np.minimum(1,(s-t)/.25); v=1+.004*np.sin(2*np.pi*4.6*t)*np.minimum(1,t/.5); p=2*np.pi*f*np.cumsum(v)/R; return (np.sin(p)+.28*np.sin(2*p)+.1*np.sin(3*p)+band(N(t),f*.8,f*3)*.12)*e
Z=lambda s:np.zeros(int(R*s))


def felt(f=190,s=.14): t=T(s); return (np.sin(2*np.pi*f*t*(1-.25*t/s))*.7+band(N(t),120,700)*.8)*np.exp(-t/(s*.3))
def bell(f,s=.5): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/d) for k,a,d in ((1,.5,.2),(2.7,.24,.09),(4.9,.1,.05)))
def crack(f,s=.3): t=T(s); return band(N(t),1800,7000)*np.exp(-t/.008)*.9+sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/d)*a for k,a,d in ((1,.5,.1),(1.51,.35,.07),(2.76,.2,.04)))
def gull(f,s): t=T(s); q=f*(1+.28*np.sin(np.pi*t/s)); return (np.sin(2*np.pi*np.cumsum(q)/R)+.4*np.sin(4*np.pi*np.cumsum(q)/R))*np.sin(np.pi*t/s)**1.4
save('tap',felt(240,.1),.13); x=Z(.4); at(x,felt(150,.12),0); at(x,felt(128,.14),.14); save('no',x,.18); x=Z(.2); at(x,wood(620,.03,.12)*.6,0); at(x,felt(260,.1)*.5,.004); save('stone',x,.17)
x=Z(.6); t=T(.5); at(x,band(N(t),500,3400)*np.minimum(1,t/.03)*np.exp(-t/.11)*.6,0); [at(x,drop(500+rng.random()*500,.18,.05)*.6,.05+i*.07) for i in range(4)]; save('splash',x,.2,.1)
x=Z(.6); at(x,crack(1180,.4),0); at(x,crack(1760,.3)*.5,.045); at(x,felt(110,.2)*.5,0); save('freeze',x,.24,.1)
x=Z(1.6); t=T(1.5); at(x,band(N(t),150,900)*np.sin(np.pi*t/1.5)**2*.6,0); [at(x,drop(420-i*35,.3,.09)*.5,.3+i*.16) for i in range(6)]; save('sink',x,.18,.3)
x=Z(.4); at(x,felt(130,.22),.02); at(x,band(N(T(.12)),200,1200)*np.exp(-T(.12)/.03)*.5,0); save('move',x,.24,.05); x=Z(1.2); [at(x,wood(300+i*30,.05),i*.2) for i in range(3)]; at(x,pluck(523.3,.7,.25)*.7,.6); at(x,pluck(784,.6,.25)*.7,.72); save('build',x,.24,.2)
x=Z(1.); at(x,drop(620,.2,.05),0); [at(x,pluck(f,.7,.22),.1+i*.09) for i,f in enumerate((587.3,740,880))]; save('find',x,.2,.2); x=Z(.4); at(x,drop(560,.2,.05),0); at(x,drop(760,.15,.04)*.7,.08); save('fish',x,.17,.05); x=Z(.35); at(x,wood(330,.06),0); at(x,wood(250,.05)*.6,.09); save('wood',x,.17,.05)
t=T(2.6); save('storm',band(N(t),180,900)*np.sin(np.pi*t/2.6)**1.5,.24,.3); x=Z(1.8); [at(x,pluck(f,1.4,.6),i*.24) for i,f in enumerate((440,370,293.7))]; save('night',x,.16,.4); x=Z(1.8); [at(x,pluck(f,1.4,.5),i*.2) for i,f in enumerate((293.7,370,440,587.3))]; save('dawn',x,.17,.4)
x=Z(1.8); [at(x,bell(560+40*(i%2),.5),i*.23) for i in range(6)]; save('pot',x,.2,.3); x=Z(1.2)
for i in range(3): t=T(.24); at(x,np.sin(2*np.pi*np.cumsum(230+70*np.sin(np.pi*t/.24))/R)*np.sin(np.pi*t/.24)*(1+.6*np.sin(2*np.pi*38*t)),i*.32)
save('seal',x,.18,.2); x=Z(1.); at(x,gull(1250,.34),0); at(x,gull(1050,.4),.42); save('bird',x,.1,.2)
x=Z(2.8); [at(x,pluck(f,2.,.8),i*.18) for i,f in enumerate((293.7,370,440,587.3,740))]; save('won',x,.24,.5); x=Z(2.4); [at(x,pluck(f,1.7,.7),i*.34) for i,f in enumerate((440,370,293.7))]; save('late',x,.18,.4)
x=Z(4.2); [at(x,pluck(f,2.6,1.),i*.24) for i,f in enumerate((293.7,440,370,587.3,740,880))]; at(x,felt(80,.4),0); [at(x,gull(1100+i*120,.4)*.12,2.+i*.5) for i in range(3)]; save('home',x,.26,.8)
S=11; t=T(S); g=.5+.5*np.sin(2*np.pi*t/5.); x=band(N(t),120,520)*(.35+.65*g)+band(N(t),900,2600)*.12*g**2; save('sea',loop(x,1),.18,0)
x=Z(10); [at(x,gull(980+rng.random()*420,.3+rng.random()*.25)*(.3+.7*rng.random()),a) for a in (.8,1.3,3.2,3.7,5.9,7.4,8.)]; save('gulls',loop(x,1),.07,0)
S=9; t=T(S); g=.6+.4*np.sin(2*np.pi*t/4.)*np.sin(2*np.pi*t/2.7+1); save('gale',loop(band(N(t),200,1100)*g,1),.2,0)
S=8; t=T(S); x=band(N(t),80,420)*.35*(1+.4*np.sin(2*np.pi*t/3.5)); [at(x,band(N(T(.03)),900,5200)*np.exp(-T(.03)/.005)*(.3+rng.random()),rng.random()*(S-.1)) for i in range(60)]; save('fire',loop(x,1),.18,0)
x=Z(9)
for i in range(26):
    a=rng.random()*8.2; f=(150,190,290,120)[i%4]*(1+rng.random()*.2); t=T(.16+rng.random()*.14); n=len(t); y=sum(np.sin(2*np.pi*f*k*t)/k*(1 if k in (1,2,4) else .4) for k in range(1,7))*np.sin(np.pi*np.arange(n)/n); at(x,band(y,150,1100)*.8,a)
[at(x,bell(1500+rng.random()*900,.2)*.25,rng.random()*8.4) for i in range(8)]; save('table',loop(x,1),.12,0)
S=18; t=T(S); x=Z(S)
for i,(a,b,c) in enumerate(((146.8,220,370),(123.5,185,293.7),(98,196,293.7),(110,220,329.6))):
    for f,v in ((a,.5),(b,.3),(c,.18)): e=np.minimum(1,T(6.)/1.8)*np.minimum(1,(6.-T(6.))/1.8); at(x,(np.sin(2*np.pi*f*T(6.)+.3*np.sin(2*np.pi*.4*T(6.)))+.2*np.sin(4*np.pi*f*T(6.)))*e*v,i*4.)
for a,f in ((1.6,740),(2.4,659.3),(3.4,587.3),(6.,740),(7.2,493.9),(9.8,587.3),(10.6,659.3),(11.6,440),(14.2,554.4),(15.2,659.3)): at(x,pluck(f,2.2,.7)*.24,a)
save('calm',loop(x,2),.17,0)
