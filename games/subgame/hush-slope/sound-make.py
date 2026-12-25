# python3 sound-make.py : computes the sounds of a hill in the snow: steps, a whistle, a strip that slides away, and a fire.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(605); T=lambda s:np.arange(int(R*s))/R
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
def crunch(s,lo,hi,d,q=1):
    t=T(s); x=band(N(t),lo,hi)*np.exp(-t/d)*(1-np.exp(-t/.006)); g=np.repeat(rng.random(int(s*160)+2),R//160+1)[:len(t)]; return x*(.35+g)*q
t=T(.07); save('tap',band(N(t),700,3000)*np.exp(-t/.011),.14); x=Z(.4); at(x,wood(150,.05),0); at(x,wood(135,.05),.13); save('no',x,.18)
x=Z(.3); at(x,crunch(.24,260,2600,.06),0); at(x,crunch(.16,500,3800,.04,.6),.06); save('step',x,.2,.05); x=Z(.26); at(x,crunch(.2,1400,6000,.05),0); save('thin',x,.13,.05)
x=Z(.2); at(x,wood(210,.02,.1),0); at(x,crunch(.12,900,4000,.02,.6),.01); save('rock',x,.17,.03); x=Z(.7); at(x,crunch(.5,200,1500,.14),0); at(x,crunch(.3,900,3000,.08,.5),.2); save('lift',x,.2,.1)
x=Z(1.9); [at(x,pluck(f,1.5,.45)*.7,i*.12) for i,f in enumerate((392,493.9,587.3))]; [at(x,wood(700+rng.random()*900,.008,.05)*.4,.2+rng.random()*1.3) for _ in range(12)]; save('home',x,.24,.3)
t=T(1.1); e=np.minimum(1,t/.03)*np.interp(t,[0,.45,.6,1.1],[1,.9,.12,0]); f=np.interp(t,[0,.06,.4,1.1],[2100,2500,2480,2300]); x=np.sin(2*np.pi*np.cumsum(f)/R)*e+band(N(t),2000,5000)*e*.12; y=Z(2.); at(y,x,0); at(y,x*.2,.42); at(y,x*.08,.85); save('whistle',y,.15,.3)
t=T(3.); env=np.interp(t,[0,.5,1.4,2.2,3.],[0,1,.8,.25,0]); x=band(N(t),60,500)*env+band(N(t),500,2600)*env*.28*(1+.4*np.sin(2*np.pi*t/.9)); save('slide',x,.32,.3)
x=Z(.6); at(x,wood(180,.06,.4),0); at(x,crunch(.3,300,2000,.07,.8),.03); save('pole',x,.26,.1); x=Z(3.4); [at(x,pluck(f,2.4,.7),i*.2) for i,f in enumerate((293.7,392,493.9,587.3,784))]; at(x,flute(587,1.6)*.4,1.2); save('won',x,.27,.4)
x=Z(2.6); [at(x,pluck(f,1.9,.6),i*.4) for i,f in enumerate((392,329.6,246.9))]; save('dark',x,.22,.4); x=Z(.9); [at(x,pluck(1100+rng.random()*600,.3,.05),i*.07) for i in range(6)]; save('coins',x,.16,.1)
# The hill: wind so low that steps are heard in it, now and then one far note.
S=22; t=T(S+2); x=band(N(t),120,700)*.1*(1+.55*np.sin(2*np.pi*t/14))+band(N(t),900,2600)*.02*(1+.8*np.sin(2*np.pi*t/7+1))
for a,f in ((1.5,196),(5.2,293.7),(10.4,246.9),(14.8,196),(18.1,392)): at(x,flute(f,3.)*.085,a); at(x,flute(f,2.6)*.03,a+1.1)
save('hush',loop(x,2),.17,0)
S=18; t=T(S+2); x=band(N(t),90,600)*.08*(1+.3*np.sin(2*np.pi*t/5))
for i in range(120): at(x,wood(600+rng.random()*1800,.005,.05)*(.04+.12*rng.random()**2),rng.random()*(S+1.5))
for a,f in ((.8,196),(2.,246.9),(3.2,293.7),(6.8,164.8),(8.,246.9),(11.6,146.8),(12.8,220),(14.,293.7),(16.6,246.9)): at(x,pluck(f,3.,.9)*.16,a)
save('fire',loop(x,2),.2,0)
