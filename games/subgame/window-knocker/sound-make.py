# python3 sound-make.py : computes the sounds of the street. Six parts of four bars at 108 beats fit together: brush, pan, foot, horn, goose, disc.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(18); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(R*s))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v,wrap=False):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def bell(n,s,d,g=((1,1),(2.76,.4),(5.4,.2))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.6)) for h,v in g)*np.minimum(1,t/.002)
def knock(f,d,s=.25): t=T(s); return np.sin(2*np.pi*f*t*(1-.15*t/s))*np.exp(-t/d)
def horn(n,s,mute=.5):
    t=T(s); f=hz(n)*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.2)); ph=2*np.pi*np.cumsum(f)/R; a=np.minimum(1,t/.025)*np.minimum(1,(s-t)/.05)
    x=sum(np.sin(ph*k)*np.exp(-k*mute)*(1-np.exp(-t*30/k)) for k in range(1,12)); return band(x,350,3200,2)*a
def goose(s,f):
    t=T(s); p=f*(1+.25*np.exp(-t/.03)-.25*t/s); ph=np.cumsum(p)/R; x=(ph%1<.22)*2.-1; return band(x-x.mean(),500,2600,3)*np.minimum(1,t/.01)*np.minimum(1,(s-t)/.04)
def pan(s=.35,d=.09): t=T(s); return sum(v*np.sin(2*np.pi*f*t+f)*np.exp(-t/(d*q)) for f,v,q in ((620,1,1),(1093,.8,.9),(1721,.6,.7),(2480,.5,.5),(3390,.35,.4)))*np.minimum(1,t/.001)
B=60/108; L=16*B; blank=lambda:np.zeros(int(round(R*L)))
x=blank()
for i in range(32):
    for q,v in ((0,1),(.25,.5)): add(x,band(N(.09),2600,8000)*np.sin(np.pi*T(.09)/.09)**2,(i*.5+q)*B,v*(1 if i%2 else .65),True)
save('p-brush',x,.4,loop=True)
x=blank()
for b in (1,3,5,7,9,11,13,14.5,15): add(x,pan(),b*B,1,True)
for b in (3.5,7.5,11.5): add(x,pan(.2,.04),b*B,.45,True)
save('p-pan',x,.4,loop=True)
x=blank()
for b in range(16):
    n=[36,43,36,43,41,48,41,36,43,38,43,47,36,43,36,43][b]; add(x,knock(80,.07,.3)*.9,b*B,1,True); t=T(.42); add(x,np.sin(2*np.pi*hz(n+12)*t)*np.exp(-t/.16)*np.minimum(1,t/.005),b*B,.9,True)
save('p-foot',band(x,30,4000),.5,loop=True,slow=2)
x=blank()
for b,n,s in [(0,72,.45),(.5,72,.3),(1,76,.45),(1.5,79,.9),(3,76,.6),(4,77,.45),(4.5,77,.3),(5,81,.45),(5.5,79,1.2),(8,74,.45),(8.5,74,.3),(9,77,.45),(9.5,79,.9),(11,77,.6),(12,76,.45),(12.5,74,.3),(13,71,.45),(13.5,72,1.4)]: add(x,horn(n,s*B/ .62 *.9),b*B,1,True)
save('p-horn',x,.42,loop=True,slow=2)
x=blank()
for b,f,v in ((2.5,300,1),(6.5,330,.9),(6.75,300,.7),(10.5,300,1),(14.5,340,.9),(15.25,280,.9)): add(x,goose(.2,f),b*B,v,True)
save('p-goose',x,.32,loop=True)
x=blank()
for b in range(16):
    ch=[(60,64,67),(60,64,67),(65,69,72),(60,64,67),(62,65,71),(62,65,71),(60,64,67),(60,64,67)][b//2]
    for q,o in ((.5,0),):
        t=T(.24)
        for n in ch: add(x,(np.sin(2*np.pi*hz(n)*t)+.4*np.sin(4*np.pi*hz(n)*t))*np.exp(-t/.09)*np.minimum(1,t/.004),(b+q)*B,.5,True)
x=band(x+.02*rng.normal(size=len(x)),300,2600,2); save('p-disc',x,.36,loop=True,slow=2)
for i,(f,d,v,g) in enumerate(((1250,.016,.5,0),(420,.03,.9,0),(760,.022,.6,0),(1500,.03,.45,88),(1100,.03,.4,91))):
    y=knock(f,d,.22)+band(N(.22),900,5000)*np.exp(-T(.22)/.006)*v+knock(f*.38,.03,.22)*.6
    if g: y=y+bell(g,.22,.07)*.5
    save(f'knock{i}',y,.42)
def seq(ns,step,s,d):
    x=np.zeros(int(R*(len(ns)*step+s)))
    for i,n in enumerate(ns): add(x,bell(n,s,d),i*step,1)
    return x
save('tap',knock(520,.02,.1)+band(N(.1),900,3500)*np.exp(-T(.1)/.008)*.3,.35); save('move',knock(760,.012,.07),.18); save('nope',seq([52,50],.1,.22,.07),.35)
t=T(.34); w=np.sin(2*np.pi*np.cumsum(260+520*np.minimum(1,t/.16))/R)*np.exp(-t/.12); x=np.zeros(int(R*.45)); add(x,w,0,.8); add(x,bell(84,.35,.12),.12,.4); save('wake',x,.4)
x=np.zeros(int(R*.7)); add(x,pan(.5,.16),0,.8); add(x,horn(67,.3,.3),.03,.7); add(x,horn(72,.32,.3),.25,.8); save('wake-l',x,.5)
save('chime',seq([91,95,98],.11,.8,.35),.26)
x=np.zeros(int(R*1.7))
for i in range(3):
    t=T(.46); f=430+170*np.sin(np.pi*t/.46)**.7; ph=2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*13*t)))/R; add(x,band(sum(np.sin(ph*k)/k**.8 for k in range(1,9)),500,3300,2)*np.sin(np.pi*t/.46)**.6,i*.52,1-.12*i)
save('cry',x,.4)
x=np.zeros(int(R*2.6))
for i in range(2): add(x,bell(55,2,.9,((1,.8),(2,.7),(2.4,.5),(3,.35),(4.2,.2),(5.4,.12))),i*.6,1)
save('bell',x,.5,.4)
x=np.zeros(int(R*3.6))
for b,n,s in ((0,72,.4),(.5,76,.4),(1,79,.4),(1.5,84,.9),(2.5,81,.45),(3,83,.45),(3.5,84,1.8)): add(x,horn(n,s*B+.1,.35),b*B,.8); add(x,horn(n-5 if n not in(83,) else 79,s*B+.1,.5),b*B,.4)
for b in (0,1,2,3): add(x,knock(80,.08,.3),b*B,.9); add(x,pan(.3,.08),(b+.5)*B,.4)
add(x,pan(.8,.3),3.5*B,.7); add(x,goose(.22,300),4.6*B,.45); save('win',x,.5,.3)
save('coin',seq([88,93,96],.055,.35,.09),.32); t=T(.7); f=2300+90*np.sign(np.sin(2*np.pi*28*t)); save('whistle',(np.sin(2*np.pi*np.cumsum(f)/R)+band(N(.7),2000,4000)*.25)*np.sin(np.pi*np.minimum(1,t/.7))**.5,.2)
save('tip',seq([72,76,79,84,88],.09,1,.3),.4,.2); x=np.zeros(int(R*1))
for i in range(9): add(x,knock(240 if i%2 else 150,.02,.1)+band(N(.1),600,2600)*np.exp(-T(.1)/.01)*.4,i*.1,1-.06*i)
save('run',x,.35)
t=T(4*B); x=np.zeros(len(t)); u=T(1.0); add(x,band(N(1.0),70,420,3)*np.sin(np.pi*u)**2*(1+.8*np.sign(np.sin(2*np.pi*32*u))),.05,1); u=T(.8); add(x,band(N(.8),700,2400,3)*np.sin(np.pi*u/.8)**2,1.25,.22); save('snore',x,.4,loop=True)
x=np.zeros(int(R*2.4))
for i,n in enumerate((60,67,72,76)): add(x,bell(n,2,.8,((1,1),(2,.3),(3,.1))),i*.16,.8)
save('dawn',x,.36,.4)
