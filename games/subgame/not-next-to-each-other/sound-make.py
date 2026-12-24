# python3 sound-make.py : computes the sounds of the little theatre: a crowd out of many small voices, an orchestra tuning, three ditties.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(16); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(R*s))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def voice(f0,s,syl):
    t=T(s); f=f0*(1+.12*np.sin(2*np.pi*syl*.37*t+rng.random()*6)+.05*np.sin(2*np.pi*syl*t)); ph=np.cumsum(f)/R; saw=2*(ph%1)-1; a=350+rng.random()*400; b=1100+rng.random()*900
    y=band(saw,a*.7,a*1.3)*1.4+band(saw,b*.8,b*1.2)*.6; e=np.maximum(0,np.sin(np.pi*syl*t+rng.random()*3))**1.2; return y*e*np.minimum(1,t/.05)*np.minimum(1,(s-t)/.08)
def bell(n,s,d,g=((1,1),(2.76,.4),(5.4,.2))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.6)) for h,v in g)*np.minimum(1,t/.002)
def clar(n,s): t=T(s+.05); f=hz(n)*(1+.005*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.3)); ph=2*np.pi*np.cumsum(f)/R; return sum(g*np.sin(h*ph) for h,g in ((1,1),(3,.4),(5,.18),(7,.07)))*np.minimum(1,t/.025)*np.minimum(1,(s+.05-t)/.05)
def tuba(n,s): t=T(s); ph=2*np.pi*hz(n)*t; return sum(g*np.sin(h*ph) for h,g in ((1,1),(2,.6),(3,.35),(4,.15)))*np.minimum(1,t/.02)*np.exp(-t/(s*.6))*np.minimum(1,(s-t)/.03)
def fid(n,s): t=T(s+.04); f=hz(n)*(1+.006*np.sin(2*np.pi*6*t)*np.minimum(1,t/.25)); ph=np.cumsum(f)/R; return band(2*(ph%1)-1,300,4200)*np.minimum(1,t/.05)*np.minimum(1,(s+.04-t)/.06)
def add(x,y,at,v,wrap=False):
    i=int(at*R)+np.arange(len(y)); 
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
S=12; x=np.zeros(int(R*S))
for k in range(150): add(x,voice(rng.choice([105,125,140,190,215,240])*(.9+.2*rng.random()),.7+rng.random()*1.6,4+rng.random()*2.5),rng.random()*S,.3+.7*rng.random()**2,True)
x=band(x,150,2200,2); save('crowd',x,.5,loop=True,slow=2)
S=10; x=np.zeros(int(R*S)); 
for at,n,s,v in ((0,69,3.5,.5),(1.5,57,4,.5),(3,76,2.5,.3),(4.5,62,3.5,.4),(6,69,3,.45),(7.5,81,1.6,.2),(8.3,55,3,.4)): add(x,fid(n,s),at,v,True)
for at,ns in ((2.2,(74,76,78,79,81)),(5.4,(67,69,71,72)),(8.8,(81,79,78,76,74))): [add(x,clar(n,.12),at+.13*i,.22,True) for i,n in enumerate(ns)]
save('tuning',band(x,120,3500,8),.4,loop=True,slow=2)
def ditty(name,bpm,bass,mel,beats,loop=False):
    B=60/bpm; x=np.zeros(int(R*(beats*B+(0 if loop else .5))))
    for b,n in bass: add(x,tuba(n,B*.9),b*B,.55,loop); [add(x,bell(n+q,.25,.05),(b+.5)*B,.18,loop) for q in (24,28 if n%12 in (0,5,7) else 27,31)]
    for b,n,s,w in mel: add(x,(clar if w else fid)(n,s*B),b*B,.3 if w else .22,loop)
    save(name,band(x,40,7000,4) if name=="hall" else x,.55,.05,loop,2 if name=="hall" else 1)
ditty('hall',104,[(b,n) for b,n in enumerate([48,55,48,55,53,48,50,55,48,55,45,52,50,55,48,43]*1)]+[(16+b,n) for b,n in enumerate([53,48,52,55,50,57,55,43,48,55,45,52,50,55,48,48])],[(0,76,.5,1),(.5,79,.5,1),(1,84,1,1),(2,83,.5,1),(2.5,81,.5,1),(3,79,1,1),(4,81,.5,1),(4.5,77,.5,1),(5,76,1,1),(6,74,1.7,1),(8,76,.5,1),(8.5,79,.5,1),(9,84,1,1),(10,86,.5,1),(10.5,84,.5,1),(11,81,1,1),(12,79,.5,1),(12.5,77,.5,1),(13,74,.5,1),(13.5,71,.5,1),(14,72,1.7,1),(16,81,1.5,0),(17.5,79,.5,0),(18,76,1.8,0),(20,77,1.5,0),(21.5,76,.5,0),(22,74,1.8,0),(24,76,.5,1),(24.5,79,.5,1),(25,84,1,1),(26,81,.5,1),(26.5,84,.5,1),(27,86,1,1),(28,79,.5,1),(28.5,77,.5,1),(29,74,1,1),(30,72,1.7,1)],32,True)
ditty('play0',132,[(b,[48,55,53,55][b%4]) for b in range(16)],[(0,72,.5,1),(.5,76,.5,1),(1,79,.5,1),(1.5,76,.5,1),(2,81,1,1),(3,79,1,1),(4,77,.5,1),(4.5,76,.5,1),(5,74,.5,1),(5.5,77,.5,1),(6,76,1.6,1),(8,72,.5,1),(8.5,76,.5,1),(9,79,.5,1),(9.5,84,.5,1),(10,83,1,1),(11,81,1,1),(12,79,.5,1),(12.5,74,.5,1),(13,76,.5,1),(13.5,71,.5,1),(14,72,1.8,1)],16)
ditty('play1',88,[(b,[45,52,50,52][b%4]) for b in range(12)],[(0,69,1.4,0),(1.5,72,.5,0),(2,76,1.8,0),(4,74,1.4,0),(5.5,72,.5,0),(6,71,1.8,0),(8,72,.9,0),(9,69,.9,0),(10,68,.9,0),(11,69,1.2,0)],12)
ditty('play2',156,[(b,[43,50,47,50][b%4]) for b in range(18)],[(b*1.5,n,.9,b%2==0) for b,n in enumerate([79,83,86,83,81,84,88,86,83,86,91,79])],18)
t=T(.3); save('sit',np.sin(2*np.pi*(95-40*t)*t)*np.exp(-t/.06)+band(N(.3),200,1500)*np.exp(-t/.03)*.6,.5); save('bench',np.sin(2*np.pi*150*t)*np.exp(-t/.05)+band(N(.3),500,2500)*np.exp(-t/.02)*.5,.4)
t=T(.12); save('step',band(N(.12),200,1200)*np.exp(-t/.02),.3); save('tap',bell(74,.15,.04),.32); save('move',bell(86,.09,.02),.18); save('chalk',band(N(.22),2200,5200)*np.sin(2*np.pi*9*T(.22))**2,.22)
def seq(ns,gap,s,d): 
    z=np.zeros(int(R*(gap*len(ns)+s))); [add(z,bell(n,s,d),i*gap,1) for i,n in enumerate(ns)]; return z
save('nope',seq([55,52],.1,.25,.07),.35); save('coin',seq([86,91],.06,.4,.1),.35); save('fix',seq([60,64,67,72,76],.08,1,.25),.45); save('star',seq([76,79,84,88],.06,.9,.22),.45)
x=np.zeros(int(R*1.5)); [add(x,voice(f,s,6),a,1) for a,f,s in ((0,215,.7),(.25,140,.6),(.45,250,.8),(.7,190,.7),(.85,125,.6))]; save('chat',x,.5); x=np.zeros(int(R*1.6)); [add(x,voice(f,.8,5),a,1-a*.4) for a,f in ((0,200),(.4,235),(.75,150))]; save('leave',x*np.linspace(1,.2,len(x)),.35)
x=np.zeros(int(R*.35)); add(x,voice(190,.33,7),0,1); save('say',x,.4)
t=T(2.4); save('gong',sum(g*np.sin(2*np.pi*f*t+.3*np.sin(2*np.pi*3*t))*np.exp(-t/d) for f,g,d in ((98,1,.9),(147,.6,.7),(211,.5,.6),(322,.3,.4),(530,.18,.25)))*np.minimum(1,t/.01),.5); t=T(1.5); save('curtain',band(N(1.5),300,2600)*np.sin(np.pi*t/1.5)**1.5*(1+.3*np.sin(2*np.pi*14*t)),.32)
def claps(s,rate,peak,name,ooh=False):
    x=np.zeros(int(R*s)); c=[band(N(.05),700+300*k,2600+500*k)*np.exp(-T(.05)/.008) for k in range(6)]
    for _ in range(int(s*rate)): a=rng.random()*(s-.1); add(x,c[rng.integers(6)],a,(.4+rng.random())*min(1,a/.25)*min(1,(s-a)/1.2))
    if ooh: [add(x,voice(f,1.1,1),.1+.1*i,.5) for i,f in enumerate((220,277,330,392))]
    save(name,x,peak)
claps(2.6,160,.45,'applause'); claps(3.4,330,.5,'cheer',True)
x=np.zeros(int(R*1.3)); [add(x,voice(f,1.1,.9)*np.linspace(1,.5,int(R*1.1)),.05*i,1) for i,f in enumerate((170,140,215))]; save('sigh',x,.35)
