# python3 sound-make.py : computes the sounds of a sled in the snow: paws on hard and soft snow, a fire, dogs, a calm night.
import numpy as np, wave, os
R=22000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(615); T=lambda s:np.arange(int(R*s))/R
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

def bark(f=420,s=.22,r=1.):
    t=T(s); p=2*np.pi*np.cumsum(f*(1+.55*np.sin(np.pi*np.minimum(1,t/(s*.8)))))/R; v=sum(np.sin(p*k)/k**.9 for k in range(1,8)); return (v*.5+band(N(t),500,2600)*.6)*np.sin(np.pi*np.minimum(1,t/s))**.6*np.exp(-t/(s*.55))*r
def howl(f,s): t=T(s); q=f*(1+.32*np.sin(np.pi*np.minimum(1,t/s))**1.3); p=2*np.pi*np.cumsum(q)/R; return (np.sin(p)+.35*np.sin(2*p)+.12*np.sin(3*p))*np.minimum(1,t/.15)*np.minimum(1,(s-t)/.4)
def bell(f,s=.5): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/d) for k,a,d in ((1,.5,.16),(2.7,.3,.09),(4.9,.12,.05)))
t=T(.1); save('tap',wood(520,.03,.1)*.7,.12); x=Z(.4); at(x,wood(170,.05),0); at(x,wood(145,.05),.13); save('no',x,.17); x=Z(.34); at(x,bark(400,.24),.02); save('bark',x,.24,.05)
x=Z(1.5); t=T(1.5); x+=band(N(t),500,3000)*np.exp(-t/.35)*.5; at(x,wood(120,.08),0); save('go',x,.24,.3); t=T(1.6); x=band(N(t),350,2400)*np.minimum(1,t/.05)*np.exp(-t/.5)*(1+.4*np.sin(2*np.pi*13*t)); save('stop',x,.24,.3)
x=Z(.45); [at(x,drop(520+90*i,.2,.05),i*.09) for i in range(4)]; save('soup',x,.15,.05); x=Z(.5); at(x,band(N(T(.06)),2500,6500)*np.exp(-T(.06)/.012),0); at(x,pluck(1046,.4,.1)*.4,.05); save('paw',x,.16,.1); x=Z(.9); at(x,pluck(392,.8,.25),0); at(x,pluck(587.3,.7,.3),.14); save('lead',x,.2,.2)
x=Z(1.9); [at(x,pluck(f,1.4,.6),i*.22) for i,f in enumerate((440,349.2,293.7))]; save('sleep',x,.17,.4); x=Z(1.3); t=T(.5); at(x,band(N(t),700,4000)*(.5+.5*np.sin(2*np.pi*15*t))*np.sin(np.pi*t/.5)*.5,0); at(x,bark(470,.18,.7),.62); at(x,bark(380,.2,.6),.95); save('up',x,.22,.1); x=Z(.5); at(x,pluck(880,.4,.08)*.5,0); at(x,bark(560,.16,.8),.16); save('call',x,.2,.05)
x=Z(.7); t=T(.18); [at(x,np.sin(2*np.pi*np.cumsum(900+500*np.sin(np.pi*t/.18))/R)*np.sin(np.pi*t/.18),i*.26) for i in range(2)]; save('fox',x,.09,.1); x=Z(2.4); [at(x,bell(1500+(i%3)*180)*(.3+.7*np.sin(np.pi*(i+1)/13)),i*.18) for i in range(12)]; save('pass',x,.12,.2); x=Z(1.2); at(x,howl(520,.9)*.6,0); save('sit',x[::1],.14,.2)
x=Z(2.2); [at(x,bark(330+rng.random()*300,.2,.5+.5*rng.random()),.05+i*.21+rng.random()*.08) for i in range(9)]; [at(x,band(N(T(.05)),900,3200)*np.exp(-T(.05)/.012)*.8,.5+k*.17+rng.random()*.03) for k in range(9)]; save('arrive',x,.24,.2)
x=Z(3.); [at(x,pluck(f,2.2,.8),i*.2) for i,f in enumerate((293.7,440,587.3,740))]; at(x,howl(440,1.6)*.16,1.); save('won',x,.24,.5); x=Z(2.4); [at(x,pluck(f,1.7,.7),i*.36) for i,f in enumerate((440,392,293.7))]; save('late',x,.18,.4); x=Z(.7); at(x,bell(1760,.6),0); at(x,bell(2349,.5),.09); save('coin',x,.13,.1)
def steps(S,lo,hi,d,n,amp):
    x=Z(S); L=S-1.
    for i in range(int(n*L)):
        a=(i/n+rng.random()*.03); y=band(N(T(.12)),lo,hi)*np.exp(-T(.12)/d)*(.35+.65*rng.random())*amp; at(x,y,a); 
        if a+L<S: at(x,y,a+L)
    return x
S=7; t=T(S); x=steps(S,1400,6000,.012,15,1.)+band(N(t),1800,5200)*.09; save('hard',loop(x,1),.2,0); x=steps(S,220,1100,.05,11,1.)+band(N(t),200,900)*.4; save('soft',loop(x,1),.22,0)
S=9; t=T(S); x=band(N(t),80,420)*.35*(1+.4*np.sin(2*np.pi*t/3.1)); [at(x,band(N(T(.03)),900,5200)*np.exp(-T(.03)/.005)*(.3+rng.random()),rng.random()*(S-.1)) for i in range(70)]; save('fire',loop(x,1),.2,0)
S=11; t=T(S); g=.55+.45*np.sin(2*np.pi*t/5.+1)*np.sin(2*np.pi*t/3.3); x=band(N(t),160,620)*g; save('wind',loop(x,2),.16,0)
S=18; t=T(S); x=Z(S)
for i,(a,b,c) in enumerate(((146.8,220,293.7),(130.8,196,329.6),(116.5,174.6,293.7),(130.8,220,349.2))):
    for f,v in ((a,.5),(b,.32),(c,.2)): y=np.sin(2*np.pi*f*T(6.)+.3*np.sin(2*np.pi*.4*T(6.)))+.2*np.sin(4*np.pi*f*T(6.)); e=np.minimum(1,T(6.)/1.8)*np.minimum(1,(6.-T(6.))/1.8); at(x,y*e*v,i*4.)
for a,f in ((2.2,587.3),(3.4,659.3),(6.6,523.3),(9.8,440),(11.,587.3),(14.3,698.5),(15.2,659.3)): at(x,pluck(f,2.4,.9)*.22,a)
save('night',loop(x,2),.17,0)
