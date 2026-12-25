# python3 sound-make.py : computes the sounds of a building site by the sea: iron, rope, wrench, tea, waves, a slow light.
import numpy as np, wave, os
R=19000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(620); T=lambda s:np.arange(int(R*s))/R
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
def bell(f,s=.5,d=.2): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d*b)) for k,a,b in ((1,.5,1),(2.7,.24,.45),(4.9,.1,.25)))
def iron(f,s=.5): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/d) for k,a,d in ((1,.5,.16),(1.47,.4,.1),(2.09,.3,.08),(3.3,.16,.04)))+band(N(t),900,5000)*np.exp(-t/.006)*.7
def voice(f,g,s,open_=1.): # a call without a word: a throat with two bands
    t=T(s); f0=f+(g-f)*t/s; p=2*np.pi*np.cumsum(f0*(1+.012*np.sin(2*np.pi*5*t)))/R; x=sum(np.sin(p*k)/k for k in range(1,12)); e=np.minimum(1,t/.04)*np.minimum(1,(s-t)/.12); return (band(x,350*open_,900*open_)+.4*band(x,1000,1700)*open_)*e
save('tap',wood(520,.02,.1),.12); x=Z(.4); at(x,felt(150,.12),0); at(x,felt(128,.14),.14); save('no',x,.18); x=Z(.6); at(x,iron(420,.4),0); at(x,iron(610,.3)*.5,.09); save('hook',x,.18,.1)
x=Z(.6); at(x,iron(230,.5),0); at(x,felt(90,.2)*.8,.01); save('bolt',x,.24,.1); x=Z(.09); at(x,wood(900,.01,.08),0); save('ratchet',x,.12)
x=Z(1.4); [at(x,bell(f,1.1,.5),a) for a,f in ((0,440),(.12,659.3))]; save('still',x,.18,.4); save('full',bell(880,.5,.22),.13,.1); x=Z(.5); at(x,felt(95,.3),0); at(x,wood(180,.05)*.5,.03); save('set',x,.24,.1)
x=Z(1.6); at(x,felt(90,.3)*.7,0); [at(x,pluck(f,1.2,.4),.12+i*.11) for i,f in enumerate((392,493.9,587.3))]; save('done',x,.22,.4); x=Z(.8); t=T(.5); at(x,band(N(t),700,3600)*np.exp(-t/.08)*.4,0); [at(x,drop(700-i*60,.2,.05)*.6,.05+i*.08) for i in range(5)]; save('spill',x,.17,.1)
x=Z(.4); at(x,felt(80,.25),0); at(x,iron(180,.2)*.3,0); save('bump',x,.2,.05)
x=Z(1.); t=T(.9); f=1500+500*np.sin(np.pi*np.minimum(1,t/.5))**2; at(x,(np.sin(2*np.pi*np.cumsum(f)/R)+band(N(t),1400,2600)*.25)*np.minimum(1,t/.05)*np.minimum(1,(.9-t)/.2),0); save('whistle',x,.09,.1)
t=T(1.8); e=np.minimum(1,t/.15)*np.minimum(1,(1.8-t)/.5); save('horn',band(sum(np.sin(2*np.pi*f*k*t)/k for f in (146.8,220) for k in range(1,8)),80,900)*e,.16,.2)
x=Z(.8); [at(x,bell(f,.5,.16),i*.1) for i,f in enumerate((988,1318.5))]; save('buy',x,.15,.1); x=Z(3.); [at(x,pluck(f,2.,.8),i*.17) for i,f in enumerate((293.7,392,493.9,587.3,784))]; at(x,felt(75,.4),0); save('storey',x,.25,.5); x=Z(2.2); [at(x,bell(f,1.4,.5),i*.16) for i,f in enumerate((587.3,740,880,1174.7))]; save('pot',x,.17,.5)
x=Z(1.4); at(x,iron(140,.9),0); at(x,felt(60,.5),0); at(x,iron(210,.5)*.6,.35); save('lever',x,.26,.3); x=Z(7.)
for i,f in enumerate((146.8,220,293.7,370,440,587.3)): t=T(6.-i*.4); at(x,np.sin(2*np.pi*f*t+.25*np.sin(2*np.pi*.5*t))*np.minimum(1,t/1.4)*np.minimum(1,(t[-1]-t)/2.4)/(1+i*.35),i*.4)
save('light',x,.24,.8)
save('hey',voice(190,230,.32,1.15),.16,.05); save('hoo',voice(200,140,.5,.7),.16,.08); save('ho',voice(210,180,.22,.9),.18,.05)
S=11; t=T(S); g=.5+.5*np.sin(2*np.pi*t/5.); save('sea',loop(band(N(t),120,520)*(.35+.65*g)+band(N(t),900,2600)*.12*g**2,1),.18,0)
S=8; t=T(S); g=.6+.4*np.sin(2*np.pi*t/3.5)*np.sin(2*np.pi*t/2.3+1); save('gale',loop(band(N(t),200,1100)*g,1),.18,0)
S=5; t=T(S); save('creak',loop(band(np.sign(np.sin(2*np.pi*46*t+3*np.sin(2*np.pi*.8*t)))*(.6+.4*np.sin(2*np.pi*7*t)),260,900)+band(N(t),200,700)*.4,1),.16,0)
S=4; t=T(S); save('motor',loop(band(sum(np.sin(2*np.pi*55*k*t)/k for k in range(1,9)),50,420)+band(N(t),100,500)*.3,1),.16,0)
S=18; t=T(S); x=Z(S)
for i,(a,b,c) in enumerate(((98,196,246.9),(130.8,196,329.6),(110,220,261.6),(146.8,220,293.7))):
    for f,v in ((a,.5),(b,.3),(c,.18)): e=np.minimum(1,T(6.)/1.8)*np.minimum(1,(6.-T(6.))/1.8); at(x,(np.sin(2*np.pi*f*T(6.)+.3*np.sin(2*np.pi*.4*T(6.)))+.2*np.sin(4*np.pi*f*T(6.)))*e*v,i*4.)
for a,f in ((.8,587.3),(1.8,493.9),(3.2,392),(5.2,659.3),(6.4,587.3),(9.,523.3),(10.2,440),(12.4,587.3),(13.4,740),(15.4,659.3)): at(x,pluck(f,2.2,.7)*.24,a)
save('calm',loop(x,2),.17,0)
