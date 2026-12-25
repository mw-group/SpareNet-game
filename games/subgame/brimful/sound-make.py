# python3 sound-make.py : computes every sound of the wet town. Rain is always there; heavy things must feel heavy.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(806); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=False):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def knock(f,d,s=.2,fall=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-fall*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
def puff(lo,hi,s,up=.2): t=T(s)/s; return band(N(s),lo,hi)*np.minimum(1,t/up)*(1-t)**1.6
def drop(f,s=.09): t=T(s); return np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t/.022)*np.minimum(1,t/.002)
def ping(f,d,s,h=((1,1),(2.01,.4),(3.9,.15))): t=T(s); return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*k**.5/d) for k,a in h)*np.minimum(1,t/.002)
z=lambda s:np.zeros(int(round(R*s)))
# Catching: the same drop, played higher the fuller the umbrella is.
x=z(.2); add(x,drop(620,.12),0); add(x,drop(930,.08),.05,.5); add(x,tick(900,4000,.01),0,.25); save('drip',x,.4)
save('jump',puff(300,1600,.16,.1)+.5*knock(220,.05,.16,-.6),.26); save('land',knock(95,.035,.14)+.5*tick(300,2400,.02,.14),.3); x=puff(200,1100,.5,.3); add(x,knock(140,.05,.2),0,.35); save('open',x,.34)
save('swing',puff(500,2600,.17,.45),.24); x=z(.3); add(x,knock(170,.035,.15),0); add(x,tick(500,3000,.02,.1),0,.7); save('hit',x,.42)
x=z(.55); add(x,knock(68,.11,.5,.35),0); add(x,knock(130,.05,.25),0,.6); add(x,puff(400,3400,.42,.04),.01,.55); save('hit2',x,.72)
x=ping(410,.14,.4,((1,1),(2.41,.7),(3.77,.5),(5.3,.25))); x[:len(T(.06))]+=tick(1500,6000,.008); save('clang',x,.34)
x=puff(350,4600,.6,.06); add(x,knock(110,.06,.3),0,.6)
for i in range(6): add(x,drop(500+120*(i*3%5)),.22+i*.055,.22)
save('splash',x,.55); x=z(.3); add(x,drop(420),.02); add(x,puff(700,2500,.1),0,.3); save('nothing',x,.2)
x=z(.6); add(x,puff(300,2600,.4,.05),0); 
for i,f in enumerate((700,560,470)): add(x,drop(f),.1+i*.09,.6)
save('dead',x,.4); x=z(.35); add(x,knock(240,.06,.3,.5),0); add(x,tick(300,1800,.03,.1),0,.5); save('ouch',x,.42)
x=z(1.3); add(x,puff(120,900,1.1,.3),0,.6)
for i,n in enumerate((64,60,57,52)): add(x,ping(hz(n),.3,.6),.05+i*.2,.4)
save('down',x,.4,.2); x=z(.9)
for i,n in enumerate((67,72,76)): add(x,ping(hz(n),.35,.7),i*.1,.6)
save('shelter',x,.3,.2); x=z(.3); add(x,ping(1240,.07,.25),0); add(x,ping(1660,.07,.25),.055,.8); save('coin',x,.2)
x=z(1.2)
for i,n in enumerate((72,76,79,84)): add(x,ping(hz(n),.4,.9),i*.09,.6)
save('item',x,.34,.2); x=z(.6); add(x,knock(80,.1,.4),0); add(x,ping(300,.1,.3),.02,.4); save('press',x,.45)
x=z(.8)
for i in range(7): add(x,tick(400,5000,.02,.12),i*.05*(1+i*.1),1-.1*i); add(x,ping(300+90*(i*5%7),.07,.2),i*.06,.5)
add(x,knock(75,.09,.4),0,1.2); save('broke',x,.55); save('curtain',puff(250,2200,.45,.3),.34); save('hiss',puff(2200,8000,.9,.05),.26); x=z(.5); add(x,knock(900,.02,.1),0); add(x,puff(3000,8000,.35,.05),0,.5); save('off',x,.26); x=z(.5); add(x,ping(120,.2,.5,((1,1),(2,.8),(3,.5),(4,.4))),0); add(x,knock(700,.01,.05),0,.6); save('on',x,.28)
t=T(.9); save('ring',np.sin(2*np.pi*(520*t+160*t*t))*np.minimum(1,t/.2)*(1-t/.9)*(.6+.4*np.sin(2*np.pi*9*t)),.2); x=z(1.6); add(x,tick(800,7000,.05,.3),0,1.2); add(x,puff(50,380,1.5,.05),.02,1.6); save('bolt',x,.5,.3)
x=z(.3); add(x,knock(330,.05,.2,-.5),0); add(x,knock(420,.05,.2,-.5),.09); save('wind',x,.2); save('act',puff(250,1700,.22,.2)+.6*knock(140,.05,.22),.3)
t=T(1.1); save('breath',band(N(1.1),400,1500)*np.sin(np.pi*t/1.1*.5)**2,.34); x=puff(180,3200,1.1,.08); add(x,knock(60,.15,.6),0,1.2); save('gush',x,.55,.1); x=z(.5); add(x,knock(420,.05,.3,.4),0); add(x,puff(300,1500,.3),0,.5); save('kick',x,.28)
x=z(1.6)
for i,n in enumerate((60,64,67,72,76)): add(x,ping(hz(n),.5,1.2),i*.11,.5)
add(x,ping(hz(48),.7,1.2),.44,.5); save('won',x,.42,.3); x=z(.7); add(x,ping(hz(79),.2,.4),.0); add(x,ping(hz(84),.25,.5),.1); add(x,knock(200,.03,.1),0,.5); save('buy',x,.34,.1)
save('tap',knock(300,.02,.09)+.4*tick(1200,4000,.006,.09),.3); save('move',knock(620,.012,.05),.18); x=z(.3); add(x,knock(190,.04,.14),0); add(x,knock(170,.05,.16),.12); save('nope',x,.3)
# Loops wrap round, so end and start meet.
L=8; q=T(L)/L; per=lambda lo,hi:band(N(L),lo,hi,3); w=lambda k,p=0:.5+.5*np.sin(2*np.pi*(k*q+p))
def rain(hi,n,v):
    a=per(500,hi)*(.85+.15*w(2)); 
    for i in range(n): add(a,drop(rng.uniform(400,1500)),rng.uniform(0,L),rng.uniform(.3,1)*v,True)
    return a
save('rain',rain(7000,150,2),.3,loop=True); save('rain2',band(rain(1500,40,3),90,1800,3),.26,loop=True,slow=2); a=per(90,420)*(.3+.7*w(1)); 
for i in range(5): add(a,drop(700+90*i),.8+i*1.45,.7,True)
save('calm',a,.18,loop=True,slow=2); save('gale',per(160,1200)*(.25+.75*w(1)**2)+.4*per(700,2200)*w(2,.3),.34,loop=True,slow=2)
c=per(300,1400)*(.25+.25*w(1))
def chirp(f,s): t=T(s); return np.sin(2*np.pi*(f*t+900*t*t+20*np.sin(2*np.pi*24*t)/24))*np.sin(np.pi*t/s)
for at,f,k in ((.5,2700,3),(2.2,3300,2),(3.9,2500,4),(5.4,3500,2),(6.3,3000,3)):
    for j in range(k): add(c,chirp(f,.11),at+j*.17,1.6,True)
save('birds',c,.22,loop=True,slow=2)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB')
