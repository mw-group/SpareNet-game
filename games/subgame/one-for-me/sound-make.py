# python3 sound-make.py : computes the sounds of the sweet shop. Two loops, a small guitar and a whistle: day in D at 100, dusk in G at 76 steps a minute.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(15); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(R*s))
def save(n,x,peak,fade=.02,loop=False):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def string(n,s=1.6,bright=.5):
    p=R/hz(n); m=int(p); y=np.zeros(int(R*s)); buf=band(np.tile(rng.normal(size=m),3),60,1200+3800*bright)[m:2*m]; buf-=buf.mean(); d=.5
    for i in range(0,len(y),m):
        k=min(m,len(y)-i); y[i:i+k]=buf[:k]; buf=.996*((1-d)*buf+d*np.roll(buf,1))
    return y/(np.abs(y).max()+1e-9)*np.minimum(1,T(s)/.002)[:len(y)]
def whistle(n,s,frm=None):
    t=T(s+.08); f=hz(n)*np.ones(len(t)); 
    if frm: f=hz(n)+(hz(frm)-hz(n))*np.exp(-t/.035)
    f*=1+.006*np.sin(2*np.pi*5.4*t)*np.minimum(1,t/.35); ph=2*np.pi*np.cumsum(f)/R; x=np.sin(ph)+.06*np.sin(2*ph)+.05*band(rng.normal(size=len(t)),hz(n)*.7,hz(n)*1.6)
    return x*np.minimum(1,t/.05)*np.minimum(1,(s+.08-t)/.08)
def bar(n,s=.7,d=.22): t=T(s); f=hz(n); return (np.sin(2*np.pi*f*t)*np.exp(-t/d)+.32*np.sin(2*np.pi*f*3.93*t)*np.exp(-t/(d*.25))+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t/.012))*np.minimum(1,t/.0015)
def song(name,bpm,chords,tunes,bars,sw):
    B=60/bpm; L=int(R*bars*4*B); x=np.zeros(L)
    def put(y,b,v): i=(int(b*B*R)+np.arange(len(y)))%L; np.add.at(x,i,y*v)
    for k,c in enumerate(chords):
        put(string(c[0],1.8,.25),k*4,.75); put(string(c[0]+7,1.2,.25),k*4+2,.5)
        for q,(b,i) in enumerate(((.5+sw,1),(1,2),(1.5+sw,3),(2.5+sw,2),(3,3),(3.5+sw,1))): put(string(c[i],1.0,.5),k*4+b,.3)
    last=None
    for b,n,s in tunes: put(whistle(n,s*B,last if last and abs(last-n)<6 else None),b,.2); last=n
    n=int(R*.5); ir=band(rng.normal(size=n),300,4000)*np.exp(-np.arange(n)/R/.1); ir/=np.sqrt((ir**2).sum()); k=np.zeros(L); k[:n]=ir; x+=.17*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(k),L); save(name,x,.6,loop=True)
D=(50,62,66,69);G=(43,62,67,71);A=(45,61,64,69);Bm=(47,62,66,71);Em=(40,59,64,67);C=(48,60,64,67);Am=(45,60,64,69);D7=(50,60,66,69)
song('day',100,[D,G,D,A,Bm,G,A,D],[(0,78,.9),(1,81,.45),(1.5,78,.45),(2,74,1.6),(4,79,.9),(5,83,.45),(5.5,81,.45),(6,79,1.5),(8,78,.45),(8.5,79,.45),(9,81,.9),(10,86,1.5),(12,85,.45),(12.5,83,.45),(13,81,2.2),(16,83,.9),(17,81,.45),(17.5,78,.45),(18,74,1.6),(20,76,.45),(20.5,78,.45),(21,79,.9),(22,83,1.3),(24,81,.9),(25,79,.45),(25.5,76,.45),(26,73,1.4),(28,74,2.8)],8,.06)
song('dusk',76,[G,Em,C,D7,G,Am],[(0,79,1.8),(2,74,.9),(3,76,.9),(4,79,2.6),(8,76,.9),(9,79,.9),(10,84,1.8),(12,83,.9),(13,81,.9),(14,78,1.6),(16,79,.9),(17,83,.9),(18,86,1.7),(20,84,.9),(21,81,.9),(22,78,1.4)],6,0)
t=T(.32); g=np.zeros(len(t))
for a,v in ((0,1),(.045,.7),(.085,.8),(.15,.4),(.2,.3)): i=int(a*R); y=band(N(.05),900,5200)*np.exp(-T(.05)/.009); g[i:i+len(y)]+=y*v
save('crunch',g,.5); t=T(.12); save('land',bar(84,.18,.05),.34); save('chime',bar(72,.8,.26),.5); save('tap',bar(76,.16,.04),.32); save('move',bar(88,.09,.02),.18)
def seq(ns,gap,d,s,f=bar):
    z=np.zeros(int(R*(gap*len(ns)+s)))
    for i,m in enumerate(ns): y=f(m,s,d); a=int(R*gap*i); z[a:a+len(y)]+=y[:len(z)-a]
    return z
save('nope',seq([57,54],.1,.07,.25),.35); save('oops',seq([69,66,62,57],.16,.18,.6),.42); save('star',seq([74,78,81,86],.06,.24,.9),.45); save('gold',seq([74,78,81,86,90,93,98],.075,.4,1.5),.5); save('give',seq([62,69,74,78,81],.09,.3,1.1),.45); save('tie',np.concatenate([band(N(.22),1500,6500)*np.sin(np.pi*T(.22)/.22)**2*.5,seq([74,81],.09,.2,.6)]),.45)
t=T(.2); save('bag',band(N(.2),1800,7000)*np.exp(-((t-.05)/.04)**2),.16); t=T(.4); save('paper',band(N(.4),1500,7000)*(np.sin(2*np.pi*7*t)**4)*np.exp(-t/.2),.32); t=T(.25); save('chalk',band(N(.25),2200,5200)*(np.sin(2*np.pi*4*t)**2),.22)
t=T(.6); f=300+500*t/.6; save('tea',band(N(.6),400,2600)*.25*np.sin(np.pi*t/.6)+np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*t/.6)*.3,.35)
z=np.zeros(int(R*.8))
for a in np.sort(rng.random(26))*.65: y=bar(int(rng.integers(86,100)),.1,.02); i=int(a*R); z[i:i+len(y)]+=y[:len(z)-i]*(.3+.7*rng.random())
save('shake',z,.4); r=np.zeros(int(R*1.1)); t=T(.42)
for a in (0,.55): i=int(a*R); y=(np.sin(2*np.pi*1180*t)+np.sin(2*np.pi*1480*t))*(.6+.4*np.sin(2*np.pi*22*t))*np.minimum(1,t/.01)*np.exp(-t/.4); r[i:i+len(y)]+=y[:len(r)-i]
save('phone',r,.22)
