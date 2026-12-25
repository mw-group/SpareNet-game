# python3 sound-make.py : computes the sounds of a warm indoor rink. Good ice is one long smooth breath, rough ice a dry rustle.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(609); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy()
    if k: x[len(x)-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x=x.copy(); u=np.linspace(0,np.pi/2,k); x[:k]=x[:k]*np.sin(u)+x[-k:]*np.cos(u); return x[:-k]
def at(x,y,s): a=int(R*s); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]; return x
def bell(f,s,d): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k**.7)) for k,a in ((1,1),(2.01,.5),(2.76,.35),(5.4,.12)))
def soft(f,s,d): t=T(s); return (np.sin(2*np.pi*f*t)+.2*np.sin(4*np.pi*f*t)*np.exp(-t/(d*.4)))*np.exp(-t/d)*(1-np.exp(-t/.012))
t=T(.08); save('tap',np.sin(2*np.pi*(520-1600*t)*t)*np.exp(-t/.016)+.25*band(N(t),800,4000)*np.exp(-t/.006),.24)
x=np.zeros(int(R*.9)); at(x,bell(1180,.6,.22),0); at(x,bell(1180,.7,.26)*.9,.13); save('bell',x,.3)
t=T(.42); x=np.sin(2*np.pi*(120-90*t)*t)*np.exp(-t/.07)+.5*band(N(t),200,1500)*np.exp(-t/.05); at(x,band(N(T(.2)),1500,5000)*np.sin(np.pi*T(.2)/.2)**2*.4,.16); save('bump',x,.4)
t=T(.5); f=260+140*np.minimum(t/.2,1)-300*np.maximum(t-.2,0); x=np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*np.minimum(t/.24,1))*.35+band(N(t),900,5200)*np.exp(-np.maximum(t-.24,0)/.06)*(t>.24)*.9; save('sneeze',x,.28)
t=T(2.5); x=band(N(t),250,1300)*(.6+.4*np.sin(2*np.pi*(5+3*t)*t))+.35*np.sin(2*np.pi*(180+70*t)*t); save('fill',x*np.sin(np.pi*np.minimum(t/.3,.5)),.2,.2)
x=np.zeros(int(R*.7)); at(x,soft(523,.5,.14),0); at(x,soft(784,.6,.2),.11); save('full',x,.24)
t=T(1.0); x=band(N(t),90,700)*np.sin(np.pi*t)**2+.7*np.sin(2*np.pi*88*t)*np.exp(-np.maximum(t-.7,0)/.08)*(t>.7); save('door',x,.34)
x=np.zeros(int(R*3))
for i,f in enumerate((349,440,523,698,880)): at(x,soft(f,1.6,.45),i*.15); at(x,soft(f/2,1.6,.5)*.4,i*.15)
c=np.zeros(int(R*2.4))
for i in range(260): u=T(.02); at(c,band(N(u),900,4200)*np.exp(-u/.004),rng.random()**1.4*2.2)
at(x,c*.14*np.linspace(1,.1,len(c)),.5); save('win',x,.34,.4)
x=np.zeros(int(R*1.9))
for i,f in enumerate((392,349,294)): at(x,soft(f,1.3,.4),i*.26)
save('over',x,.26,.3)
x=np.zeros(int(R*.3)); at(x,band(N(T(.05)),1500,6000)*np.exp(-T(.05)/.012),0); at(x,soft(1040,.2,.05)*.5,.03); save('coin',x,.2)
x=np.zeros(int(R*.7)); 
for i in range(4): at(x,band(N(T(.05)),500,3000)*np.exp(-T(.05)/.01),i*.07)
at(x,soft(660,.4,.12),.32); save('buy',x,.28)
t=T(.7); save('chalk',band(N(t),1400,4600)*np.sin(np.pi*t/.7)**.7*(1+.5*np.sin(2*np.pi*23*t)),.13,.05)
x=np.zeros(int(R*.36))
for i in range(3): u=T(.11); f=190+rng.random()*60; at(x,(np.sin(2*np.pi*f*u)+.5*np.sin(4*np.pi*f*u))*np.sin(np.pi*u/.11),i*.1)
save('murmur',x,.14)
x=np.zeros(int(R*1.2)); at(x,soft(587,.9,.3),0); at(x,soft(740,1.0,.35),.14); save('pair',x,.22,.1)
t=T(7); x=band(N(t),500,1900)*(.75+.25*np.sin(2*np.pi*t/3.0))+.12*np.sin(2*np.pi*660*t)*(.5+.5*np.sin(2*np.pi*t/6)); save('glide',loop(x,1),.12,0)
t=T(5.6); x=band(N(t),1700,6500)*(.25+.75*np.clip(np.sin(2*np.pi*2.5*t),0,1)**2); save('scrape',loop(x,.8),.13,0)
t=T(4.5); x=sum(a*np.sin(2*np.pi*58*k*t+k) for k,a in ((1,1),(2,.6),(3,.25),(4,.12)))*(1+.12*np.sin(2*np.pi*4*t))+.5*band(N(t),60,260); save('hum',loop(x,.5),.22,0)
t=T(5); x=band(N(t),350,1500)*(.8+.2*np.sin(2*np.pi*t/2)); save('cloth',loop(x,1),.14,0)
# The hall: a warm crowd far away, a door, and soft low notes a long way apart.
S=22; t=T(S+2); x=band(N(t),140,620)*(.7+.3*np.sin(2*np.pi*t/5.5))*.55
for k in range(70): u=T(.14); f=170+rng.random()*170; at(x,(np.sin(2*np.pi*f*u)+.4*np.sin(4*np.pi*f*u))*np.sin(np.pi*u/.14)**2*.09,rng.random()*(S+1.7))
for a,f in ((.5,175),(3.6,220),(6.4,262),(9,196),(11.8,233),(14.6,294),(17.4,220),(20,175)): at(x,soft(f,3.4,1)*.8,a); at(x,soft(f*1.5,3,.8)*.3,a+.35)
save('hall',loop(x,2),.17,0)
