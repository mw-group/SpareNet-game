# python3 sound-make.py : computes the sounds of clay bowls, rice, soft heavy feet and an early morning.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(602); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy()
    if k: x[len(x)-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x=x.copy(); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def at(x,y,s): a=int(R*s); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]; return x
def clink(f,s=.35,d=.07): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k**.6)) for k,a in ((1,1),(2.32,.5),(3.9,.22)))+.5*band(N(t),900,5000)*np.exp(-t/.004)
def voice(f0,f1,s,dark=1.0): t=T(s); f=f0+(f1-f0)*np.sin(np.pi*t/s/2); ph=2*np.pi*np.cumsum(f)/R; return sum(a*np.sin(k*ph) for k,a in ((1,1),(2,.45/dark),(3,.2/dark),(4,.08/dark)))*np.sin(np.pi*t/s)**.6
def soft(f,s,d): t=T(s); return (np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*2*f*t)*np.exp(-t/(d*.4)))*np.exp(-t/d)*(1-np.exp(-t/.012))
t=T(.09); save('tap',np.sin(2*np.pi*(240-600*t)*t)*np.exp(-t/.022)+.3*band(N(t),200,1500)*np.exp(-t/.01),.26)
save('bowl',clink(620),.24); save('back',clink(470,.3,.05),.18)
t=T(.42); save('cloth',band(N(t),400,4200)*np.sin(np.pi*np.minimum(t/.3,1))**1.2*(1+1.4*np.exp(-((t-.2)/.03)**2)),.3)
x=np.zeros(int(R*.62)); at(x,voice(300,360,.2),0); at(x,voice(380,520,.34),.2); save('win',x,.22,.04)
x=np.zeros(int(R*.6)); at(x,voice(330,250,.5,1.6),0); save('aw',x,.17,.05)
t=T(.9); x=band(N(t)*(rng.random(len(t))<.05),900,6000)*np.sin(np.pi*t/.9)**.6; save('pour',x,.24)
t=T(.34); save('step',np.sin(2*np.pi*(78-60*t)*t)*np.exp(-t/.075)+.35*band(N(t),60,420)*np.exp(-t/.06),.5)
t=T(.5); x=band(N(t),120,900)*np.sin(np.pi*t/.5)**2; at(x,voice(120,150,.36,2)*1.2,.1); save('lift',x,.34)
t=T(.5); save('drop',np.sin(2*np.pi*(110-90*t)*t)*np.exp(-t/.09)+.5*band(N(t),150,1400)*np.exp(-t/.05)+.35*np.sin(2*np.pi*640*t)*np.exp(-np.maximum(t-.16,0)/.03)*(t>.16),.46)
save('hum',voice(105,125,.5,1.2),.3,.05); t=T(1.5); save('snore',(band(N(t),90,520)*np.sin(np.pi*np.minimum(t/.8,1))**2+.6*np.sin(2*np.pi*70*t)*np.sin(np.pi*np.minimum(t/.8,1))**2),.2,.2)
x=np.zeros(int(R*3.2))
for i,f in enumerate((262,330,392,524,660)): at(x,soft(f,1.6,.5),i*.17)
for i in range(16): at(x,clink(500+rng.random()*300,.2,.03)*.35,.9+i*.09+rng.random()*.04)
save('built',x,.34,.4); x=np.zeros(int(R*2.2))
for i,f in enumerate((330,294,247)): at(x,soft(f,1.5,.5),i*.3)
save('over',x,.26,.3); x=np.zeros(int(R*.7))
for i in range(9): at(x,clink(1500+rng.random()*900,.12,.016)*.5,i*.05+rng.random()*.02)
save('grain',x,.18); t=T(2.4); save('snow',band(N(t),300,1600)*np.sin(np.pi*t/2.4)**2,.13,.2)
x=np.zeros(int(R*.4))
for i in range(3): at(x,voice(300+rng.random()*70,350,.11),i*.11)
save('talk',x,.13)
# An early morning: far birds, a low warm breath, single soft notes a long way apart.
S=24; t=T(S+2); x=band(N(t),80,300)*.5
for k in range(26):
    a=rng.random()*S; f=2100+rng.random()*900
    for j in range(rng.integers(2,5)): u=T(.09); at(x,np.sin(2*np.pi*(f+500*np.sin(np.pi*u/.09))*u)*np.sin(np.pi*u/.09)**2*.16,min(S+1.8,a+j*.13))
for a,f in ((1,196),(4.2,247),(7.1,294),(10,220),(13.2,262),(16.1,330),(19,247),(21.5,196)): at(x,soft(f,3.6,1.1)*.9,a); at(x,soft(f*1.5,3,.8)*.3,a+.5)
save('morning',loop(x,2),.17,0)
t=T(15); x=band(N(t),120,620)*(.65+.35*np.sin(2*np.pi*t/7.5)); save('wind',loop(x,1.5),.12,0)
