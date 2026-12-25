# python3 sound-make.py : computes the sounds of a small town that is always moving: bricks, wood, far bells, and sand.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(603); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy()
    if k: x[len(x)-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x=x.copy(); u=np.linspace(0,np.pi/2,k); x[:k]=x[:k]*np.sin(u)+x[-k:]*np.cos(u); return x[:-k]
def at(x,y,s): a=int(R*s); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]; return x
def brick(f=900,d=.03,s=.16): t=T(s); return (band(N(t),f*.6,f*2.2)*1.4+np.sin(2*np.pi*f*t)*.5+np.sin(2*np.pi*f*1.73*t)*.3)*np.exp(-t/d)*(1-np.exp(-t/.0008))
def wood(f=300,d=.05,s=.3): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k)) for k,a in ((1,1),(2.4,.5),(4.1,.25)))+band(N(t),300,1800)*np.exp(-t/.012)*.6
def bell(f,s=2.,d=.8): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k**.6)) for k,a in ((1,1),(2.01,.5),(2.76,.32),(5.4,.12)))*(1-np.exp(-t/.002))
def lute(f,s=1.4,d=.35): t=T(s); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k**.9))/k**1.25 for k in range(1,8))*(1-np.exp(-t/.0025))
Z=lambda s:np.zeros(int(R*s))
save('tap',brick(1300,.012,.07),.2); x=Z(.4); at(x,brick(900),0); at(x,brick(700),.13); save('undo',x,.2); x=Z(.36); at(x,wood(170,.05),0); at(x,wood(150,.05),.12); save('no',x,.22)
x=Z(.8); [at(x,brick(800+rng.random()*300),i*.11) for i in range(4)]; at(x,wood(230,.09),.5); save('build',x,.3)
t=T(.6); x=band(N(t),200,1600)*np.exp(-t/.09); at(x,band(N(T(.3)),1500,5000)*np.exp(-T(.3)/.07)*.6,.2); save('plant',x,.24)
x=Z(1.); at(x,wood(200,.08),0); [at(x,brick(600+rng.random()*600,.025),.14+i*.07+rng.random()*.02) for i in range(9)]; save('down',x,.3,.1)
x=Z(.5); [at(x,brick(700+rng.random()*500,.02),i*.08) for i in range(4)]; save('bricks',x,.22)
x=Z(1.6); at(x,lute(330),0); at(x,lute(247),.2); at(x,lute(196,1.2,.5),.4); save('sunset',x,.26,.2); save('coin',bell(1568,.4,.1)*.7+np.pad(bell(2093,.3,.07),(int(.1*R),0))[:int(.4*R)]*.5,.16)
t=T(2.4); e=np.sin(np.pi*t/2.4)**1.6; x=band(N(t),60,420)*e*1.5+band(N(t),900,3200)*e**2*.35*(1+.3*np.sin(2*np.pi*1.3*t))+np.sin(2*np.pi*(52+6*np.sin(2*np.pi*.4*t))*t)*e*.5; save('dune',x,.4,.2)
x=Z(2.); at(x,lute(220,1.6,.5),0); at(x,lute(207.6,1.6,.6),.32); save('lost',x,.26,.3)
t=T(1.4); x=band(N(t),250,1400)*(np.abs(np.sin(2*np.pi*2.1*t))**3)*np.exp(-t/.7)*1.2; at(x,lute(277,1.,.4)*.6,.1); save('flag',x,.24,.2)
x=Z(2.2); [at(x,bell(880+rng.random()*260,.9,.25)*(.6+rng.random()*.4),i*.16+rng.random()*.05) for i in range(10)]; save('bells',x,.17,.4)
x=Z(3.2); [at(x,lute(f,1.8,.5),i*.16) for i,f in enumerate((294,370,440,587,554,587,740))]; at(x,sum(lute(f,1.8,.7) for f in (147,294,440))*.7,1.25); save('won',x,.32,.4)
x=Z(2.2); [at(x,lute(f,1.4,.45),i*.3) for i,f in enumerate((294,277,220))]; save('short',x,.26,.3)
x=Z(.9); [at(x,bell(1300+rng.random()*900,.3,.06),i*.06) for i in range(8)]; save('coins',x,.2,.1)
# The town at work: single strokes on wood and brick far away, a lute that thinks, a camel bell now and then.
S=26; t=T(S+2); x=band(N(t),150,700)*(.5+.5*np.sin(2*np.pi*t/9))*.16
for i in range(34): at(x,(brick(500+rng.random()*300,.02) if i%3 else wood(210+rng.random()*60,.05))*.16*rng.random(),rng.random()*(S+1))
for a,f in ((.5,147),(1.3,220),(2.1,294),(2.9,311),(3.7,294),(7.,147),(7.8,233),(8.6,220),(12.,131),(12.8,196),(13.6,262),(14.4,294),(18.,147),(18.8,220),(19.6,311),(20.4,294),(21.2,220)): at(x,lute(f,2.6,.6)*.55,a)
for a in (5.2,10.6,16.3,24.): at(x,bell(1040,1.5,.4)*.12,a); at(x,bell(980,1.5,.4)*.09,a+.4)
save('town',loop(x,2),.2,0); t=T(9); save('hush',loop(band(N(t),90,520)*(.6+.4*np.sin(2*np.pi*t/8)),1),.14,0)
