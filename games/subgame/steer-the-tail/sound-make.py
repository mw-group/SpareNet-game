# python3 sound-make.py : computes the sounds of a tin fire engine: a bell, a small motor, tin against a wall, a street that is glad.
import numpy as np, wave, os
R=26000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(612); T=lambda s:np.arange(int(R*s))/R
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
def tin(f,s=.5,q=1):
    t=T(s); return sum(np.sin(2*np.pi*f*k*t+k)*a*np.exp(-t/d) for k,a,d in ((1,.5,.12),(2.76,.32,.07),(5.4,.2,.04),(8.9,.1,.02)))*q
def ring(f,s=1.6):
    t=T(s); return sum(np.sin(2*np.pi*f*k*t)*a*np.exp(-t/d) for k,a,d in ((1,.5,.7),(2,.28,.5),(3.01,.2,.3),(4.2,.12,.18)))
t=T(.09); save('tap',tin(760,.09)*.6+band(N(t),1500,5000)*np.exp(-t/.008)*.3,.13); x=Z(.4); at(x,wood(160,.05),0); at(x,wood(140,.05),.13); save('no',x,.18)
x=Z(2.4); [at(x,ring(1046 if i%2==0 else 1046,1.3)*(.9-.08*i),i*.17) for i in range(6)]; save('bell',x,.2,.4)
x=Z(.9); at(x,wood(95,.09,.5),0); at(x,tin(330,.6),.004); at(x,tin(470,.4,.4),.05); save('thud',x,.3,.1)
x=Z(1.3); [at(x,band(N(T(.05)),900,3200)*np.exp(-T(.05)/.012)*(.4+.6*rng.random()),.03+k*.19+j*.013+rng.random()*.02) for k in range(5) for j in range(4)]; save('clap',x,.17,.1)
x=Z(1.7); [at(x,tin(520+i*38,.22,.5),i*.1) for i in range(12)]; save('ladder',x,.18,.1)
x=Z(2.8); [at(x,pluck(f,1.9,.5),i*.15) for i,f in enumerate((392,523.3,659.3,784))]; at(x,ring(1568,1.3)*.2,.62); save('won',x,.26,.3); x=Z(2.2); [at(x,pluck(f,1.6,.6),i*.34) for i,f in enumerate((440,392,329.6))]; save('late',x,.2,.3)
t=T(.2); save('pen',band(N(t),1800,5200)*np.sin(np.pi*np.minimum(1,t/.2))*.6+tin(980,.2,.15),.12,.03); x=Z(1.2); at(x,ring(784,1.)*.5,0); at(x,ring(1174.7,1.)*.5,.14); save('lesson',x,.18,.2); x=Z(1.4); at(x,tin(1300,.2,.3),0); at(x,ring(988,1.2)*.4,.05); save('lamp',x,.16,.2)
# The motor: a soft low putter, a second long, joined at its ends.
S=2; t=T(S); x=Z(S)
for k in range(1,9): x+=np.sin(2*np.pi*46*k*t+k*k)*.5/k**1.25
x*=.72+.28*np.cos(2*np.pi*23*t)**2; save('engine',x,.2,0)
# The street far off: a little air, tin birds, a hammer somewhere; no melody.
S=20; t=T(S+2); x=band(N(t),140,900)*.05*(1+.4*np.sin(2*np.pi*t/9))
for a in (1.2,4.9,8.8,13.6,17.7): [at(x,tin(2100+rng.random()*700,.12,.10),a+j*.16+rng.random()*.05) for j in range(3)]
for a in (3.1,3.5,3.9,11.2,11.6,12.,12.4): at(x,wood(300,.03,.2)*.16,a)
save('town',loop(x,2),.1,0)
S=16; t=T(S+2); x=band(N(t),90,500)*.04
for i in range(8): b=i*2.; at(x,pluck((196,220,246.9,220,174.6,196,220,261.6)[i],1.8,.8)*.16,b); at(x,pluck((392,440,493.9,523.3,349.2,392,440,523.3)[i],1.4,.5)*.09,b+.5); at(x,pluck((493.9,523.3,587.3,659.3,440,493.9,587.3,659.3)[i],1.4,.5)*.08,b+1.); at(x,tin(1500,.1,.05),b+1.5)
save('garage',loop(x,2),.17,0)
