# python3 sound-make.py : computes the sounds of a night at the hut: paper, hooves, a knock at the door, and water far below.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(604); T=lambda s:np.arange(int(R*s))/R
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
def hoof(q=1): return wood(210*q,.022,.12)+band(N(T(.12)),200,900)*np.exp(-T(.12)/.02)*.8
t=T(.09); save('tap',band(N(t),900,3800)*np.exp(-t/.014),.16); x=Z(.4); at(x,wood(150,.05),0); at(x,wood(135,.05),.13); save('no',x,.2)
x=Z(1.7); [at(x,hoof(1+.08*(i%3))*(1-i/15),i*.115+(i%3)*.022) for i in range(13)]; save('ride',x,.3,.2); x=Z(1.); [at(x,hoof(1-.05*(i%2))*(.4+i*.15),i*.19) for i in range(4)]; at(x,band(N(T(.25)),250,900)*np.exp(-T(.25)/.08)*.4,.72); save('home',x,.22,.1)
x=Z(1.1); at(x,wood(240,.06),0); at(x,wood(250,.06),.17); t=T(.5); at(x,band(N(t),1200,4200)*np.sin(np.pi*t/.5)**2*.35,.5); save('knock',x,.3,.1)
def quack(f): t=T(.17); return band(np.sign(np.sin(2*np.pi*(f*t-120*t*t))),500,1900)*np.sin(np.pi*t/.17)**.7
x=Z(.8); at(x,quack(330),0); at(x,quack(300)*.8,.24); save('duck',x,.16,.05); x=Z(2.); at(x,pluck(587),0); at(x,pluck(880),.13); at(x,band(N(T(.3)),1500,5000)*np.exp(-T(.3)/.05)*.3,0); save('lamp',x,.24,.3)
t=T(2.4); x=band(N(t),120,900)*np.minimum(1,t/.4)*np.exp(-np.maximum(0,t-.5)/.7)*1.3; at(x,wood(120,.16,.6),0); at(x,wood(95,.2,.6),.2); save('gate',x,.34,.3)
x=Z(4.); at(x,flute(440,1.1)*.8,0); at(x,flute(587,1.),.9); at(x,flute(659,1.9),1.7); at(x,band(N(T(4.)),1800,4500)*np.sin(np.pi*T(4.)/4)*.05,0); save('dawn',x,.2,.4)
x=Z(3.4); [at(x,pluck(f,2.,.6),i*.17) for i,f in enumerate((293.7,440,587.3,659.3,880))]; t=T(1.1); f=np.interp(t,[0,.2,.45,.8,1.1],[520,700,860,820,480]); at(x,band(np.sign(np.sin(2*np.pi*np.cumsum(f)/R)),500,2600)*np.interp(t,[0,.05,.2,.24,.4,1.,1.1],[0,.5,.4,.15,.6,.4,0])*.16,1.5); save('won',x,.28,.4)
x=Z(2.2); [at(x,pluck(f,1.6,.5),i*.32) for i,f in enumerate((440,392,293.7))]; save('short',x,.24,.3); x=Z(.9); [at(x,pluck(1300+rng.random()*700,.3,.05),i*.065) for i in range(7)]; save('coins',x,.18,.1); x=Z(1.8); [at(x,pluck(f,1.4,.4),i*.11) for i,f in enumerate((587,740,880,1175))]; save('gift',x,.2,.3)
# The night: rain that has nearly stopped, a pen on paper, single low notes with much room between them.
S=25.5; t=T(S+2); x=band(N(t),900,3600)*.045*(1+.4*np.sin(2*np.pi*t/14)); x+=band(N(t),80,260)*.1
for i in range(60): at(x,drop(900+rng.random()*1100,.3,.03)*.06*rng.random(),rng.random()*(S+1))
for a in (4.,11.6,19.4,25.): t2=T(1.2); at(x,band(N(t2),1800,5200)*(np.abs(np.sin(2*np.pi*3.1*t2))**2)*np.sin(np.pi*t2/1.2)*.1,a)
for a,f in ((.6,146.8),(2.2,220),(3.1,293.7),(7.4,130.8),(9.,196),(9.9,293.7),(14.6,146.8),(16.2,220),(17.1,349.2),(18.,293.7),(22.,110),(23.6,220)): at(x,pluck(f,3.,.9)*.42,a)
save('night',loop(x,2),.2,0)
t=T(11); x=band(N(t),60,420)*(1+.3*np.sin(2*np.pi*t/5))+band(N(t),400,1500)*.3*(1+.5*np.sin(2*np.pi*t/3.3+1))+sum(np.sin(2*np.pi*f*t)*.12 for f in (73.4,110)); save('rise',loop(x,1),.24,0)
