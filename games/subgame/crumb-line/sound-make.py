# python3 sound-make.py : computes the sounds of a lazy afternoon on a blanket: cloth, paper, crumbs, tiny feet.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(601); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy()
    if k: x[len(x)-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x=x.copy(); u=np.linspace(0,np.pi/2,k); x[:k]=x[:k]*np.sin(u)+x[-k:]*np.cos(u); return x[:-k]
def at(x,y,s): a=int(R*s); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]; return x
def pluck(f,s=.9,d=.22): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/(d/k**.8)) for k,a in ((1,1),(2,.4),(3,.18),(4,.06)))*(1-np.exp(-t/.003))
def voice(f0,f1,s): t=T(s); f=f0+(f1-f0)*t/s; ph=2*np.pi*np.cumsum(f)/R; return (np.sin(ph)+.4*np.sin(2*ph)+.15*np.sin(3*ph))*np.sin(np.pi*t/s)**.7
def tick(f,d=.004,s=.03): t=T(s); return band(N(t),f*.5,f*2)*np.exp(-t/d)
save('tap',at(tick(1800,.008,.09),pluck(420,.08,.02)*.6,0),.24)
t=T(.8); save('spread',band(N(t),250,2600)*np.sin(np.pi*t/.8)**1.4*(1+.6*np.sin(2*np.pi*9*t)),.26,.1)
t=T(1.6); save('rub',loop(band(N(t),500,2600)*(.55+.45*np.sin(2*np.pi*5*t)**2),.35),.24,0)
t=T(1.6); save('ink',loop(band(N(t),900,3000)*(.7+.3*np.sin(2*np.pi*3.3*t))*.6+.12*np.sin(2*np.pi*310*t)*(.5+.5*np.sin(2*np.pi*4*t)),.35),.16,0)
t=T(1.2); x=band(N(t),400,2200)*np.exp(-t/.1)*.8
for i in range(9): u=T(.1); f=380+rng.random()*420; at(x,np.sin(2*np.pi*(f+900*u)*u)*np.exp(-u/.025)*.5,.12+i*.11)
save('dip',x,.26); t=T(.35); save('leaf',band(N(t),1200,5200)*np.exp(-t/.08)*(1+np.sin(2*np.pi*31*t)),.2)
x=np.zeros(int(R*.16)); [at(x,tick(2600+i*500),i*.035) for i in range(3)]; save('crumb',x,.2)
x=np.zeros(int(R*.3)); at(x,voice(430,620,.1),0); at(x,voice(560,760,.12),.11); save('fed',x,.13)
x=np.zeros(int(R*1.0)); [at(x,pluck(f,.7,.16),i*.1) for i,f in enumerate((523,659,784))]; save('full',x,.24,.05)
x=np.zeros(int(R*1.0)); [at(x,voice(620+60*np.sin(i*2),560,.075)*(1-.06*i),i*.1) for i in range(9)]; save('giggle',x,.13)
x=np.zeros(int(R*1.1)); [at(x,pluck(f,.8,.2),i*.17) for i,f in enumerate((294,294,349))]; save('road',x,.24,.05)
t=T(.5); x=band(N(t),900,4200)*np.sin(np.pi*np.minimum(t/.34,1))**2; at(x,pluck(880,.3,.1)*.5,.18); save('page',x,.22)
save('slow',voice(420,190,.5),.16); save('quick',voice(210,430,.4),.16)
x=np.zeros(int(R*1.4)); at(x,pluck(330,1.2,.3),0); at(x,pluck(311,1.0,.3),.34); save('few',x,.24,.1)
t=T(2.2); x=band(N(t),900,5200)*np.sin(np.pi*t/2.2)**.8*.7
for i in range(110): at(x,tick(3000+rng.random()*2500,.005)*.8,rng.random()*2.1)
save('rain',x,.2,.1)
x=np.zeros(int(R*1.6)); [at(x,pluck(f,.9,.2),i*.13) for i,f in enumerate((294,349,440,349,440,587))]; save('rush',x,.26,.1)
x=np.zeros(int(R*2)); [at(x,pluck(f,1.5,.4),i*.22) for i,f in enumerate((220,277,330,415))]; save('queen',x,.28,.2)
x=np.zeros(int(R*.36)); [at(x,voice(220+rng.random()*70,240,.1),i*.1) for i in range(3)]; save('murmur',x,.13)
x=np.zeros(int(R*2.8)); [at(x,pluck(f,1.6,.4),i*.14) for i,f in enumerate((349,440,523,698,523,698,880))]; at(x,sum(pluck(f,1.6,.6) for f in (349,440,523))*.6,1.05); save('win',x,.32,.4)
x=np.zeros(int(R*2)); [at(x,pluck(f,1.2,.35),i*.28) for i,f in enumerate((392,370,294))]; save('lose',x,.26,.3)
x=np.zeros(int(R*.6)); [at(x,tick(1500+i*300,.01)*1.5,i*.06) for i in range(4)]; at(x,pluck(784,.35,.12),.24); save('buy',x,.26)
# Many tiny feet in one beat: heard when a trail has become a road.
S=2.4; x=np.zeros(int(R*S))
for b in range(16):
    for i in range(7): at(x,tick(1500+rng.random()*1800,.003,.016)*(1 if b%2 else .6),(b*.15+rng.random()*.03)%(S-.02))
save('march',x,.2,0)
t=T(9); save('wind',loop(band(N(t),180,900)*(.55+.45*np.sin(2*np.pi*t/8)),1),.12,0)
# A lazy afternoon: crickets far off, a breath of leaves, single plucked notes with a lot of room between them.
S=24; t=T(S+2); x=band(N(t),300,1200)*(.6+.4*np.sin(2*np.pi*t/6.5))*.3
c=np.sin(2*np.pi*3900*t)*(np.sin(2*np.pi*17*t)>0)*np.clip(np.sin(2*np.pi*t/3.1),0,1)**2; x+=band(c,2500,6000)*.12
for a,f in ((.4,220),(1.6,277),(2.8,330),(6,294),(7.2,370),(10.4,247),(11.6,294),(12.8,370),(16,330),(17.2,277),(20,220),(21.2,330)): at(x,pluck(f,2.6,.55)*.9,a)
save('noon',loop(x,2),.17,0)
