# python3 sound-make.py : computes every sound of the lane. The radio is two loops in the same tempo, a lazy tune and only drums.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(518); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=True):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def note(n,s,d,g=((1,1),(2,.3),(3,.12))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.5)) for h,v in g)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def reed(n,s,b=.7): t=T(s); ph=2*np.pi*hz(n)*t+.12*np.sin(2*np.pi*5*t); return sum(np.sin(ph*k)*b**k for k in range(1,9))*np.minimum(1,t/.03)*np.minimum(1,(s-t)/.05)
def knock(f,d,s=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-.2*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
z=lambda s:np.zeros(int(round(R*s)))
def pluck(n,s,d=.35): t=T(s); f=hz(n); return sum(np.sin(2*np.pi*f*h*t+.3*h)*(.62**h)*np.exp(-t/(d/h**.7)) for h in range(1,8))*np.minimum(1,t/.003)*np.minimum(1,(s-t)/.02)
x=z(.4); t=T(.3); add(x,band(N(.3),500,2600)*np.sin(np.pi*(t/.3)**.6)**2,0,1,False); save('throw',x,.3)
# The net: a soft tear of cord, then the cord falls back.
x=z(.7); t=T(.42); add(x,band(N(.42),1500,7500)*np.exp(-((t-.09)/.07)**2),0,1,False); add(x,band(N(.42),700,3000)*np.exp(-((t-.2)/.09)**2),.02,.7,False); add(x,knock(230,.03,.2),.05,.12,False); save('swish',x,.5)
iron=((1,1),(1.52,.6),(2.31,.45),(3.17,.25),(4.4,.15)); x=z(.7); add(x,note(76,.7,.22,iron),0,1,False); add(x,tick(900,3500,.01),0,.5,False); save('rim',x,.42)
x=z(1.1)
for i,at in enumerate((0,.17,.32,.46,.6,.74)): add(x,note(76+(i%2),.4,.1,iron),at,.5+.08*i,False)
save('spin',x,.36)
x=z(.5); add(x,knock(170,.05,.3),0,1,False); add(x,tick(500,2200,.02,.2),0,.7,False); add(x,knock(420,.02,.1),0,.3,False); save('board',x,.5)
x=z(.35); add(x,knock(118,.05,.3),0,1,False); add(x,tick(600,2500,.008),0,.35,False); save('bounce',x,.5); x=z(.8); add(x,note(57,.8,.25,iron),0,1,False); save('lid',x,.4)
x=z(.7); t=T(.6); add(x,band(N(.6),200,1300)*np.exp(-((t-.12)/.1)**2)+.5*band(N(.6),200,900)*np.exp(-((t-.36)/.1)**2),0,1,False); save('sheet',x,.42)
# Somebody at the window: ah-ya, two voices.
def voice(f0,f1,s,F0,F1):
    t=T(s); u=t/s; f=f0+(f1-f0)*u; ph=2*np.pi*np.cumsum(f*(1+.01*np.sin(2*np.pi*5.5*t)))/R; o=0
    for h in range(1,14):
        g=sum(np.exp(-((f*h-(a+(b-a)*u))/w)**2)*v for a,b,w,v in ((F0[0],F1[0],130,1),(F0[1],F1[1],190,.6),(2700,2700,300,.2))); o=o+np.sin(ph*h)*(g+.02)
    return o*np.minimum(1,t/.04)*np.minimum(1,(s-t)/.12)
x=z(1); add(x,voice(330,300,.26,(850,1300),(400,2100)),0,.9,False); add(x,voice(300,205,.6,(400,2100),(850,1300)),.22,1,False); add(x,voice(190,140,.6,(420,1800),(800,1200)),.3,.5,False); save('ohno',band(x,150,3000,2),.4)
x=z(.62); t=T(.55); add(x,band(N(.55),1600,6500)*(.5+.5*np.sign(np.sin(2*np.pi*47*t)))*np.sin(np.pi*t/.55)**.6,0,1,False); add(x,tick(800,3000,.01),0,.5,False); save('stroke',x,.4)
x=z(.6); add(x,pluck(74,.4,.2),0,.8,False); add(x,pluck(81,.45,.25),.1,1,False); save('made',x,.36)
x=z(.9)
for i in range(3): t=T(.24); add(x,band(N(.24),600,3500)*np.sin(np.pi*t/.24),i*.26,1,False)
save('wipe',x,.3)
def strum(x,ns,at,v=1,d=.5):
    for i,n in enumerate(ns): add(x,pluck(n,d+.1,d*.6),at+i*.012,v*.4,False)
x=z(2.6)
for at,n in ((0,69),(.18,74),(.36,78),(.54,81),(.9,79),(1.08,81)): add(x,pluck(n,.6,.3),at,1,False)
strum(x,(50,57,62,66,69),1.3,1.4,1.2); add(x,knock(110,.06),1.3,1,False); save('won',x,.5,fade=.3)
x=z(2.4)
for at,n in ((0,69),(.3,66),(.6,65),(.9,62)): add(x,pluck(n,.7,.35),at,1,False)
strum(x,(43,50,58,62),1.25,1.2,1.0); save('lost',x,.46,fade=.3)
x=z(.5); add(x,note(88,.4,.1,((1,1),(2.4,.4))),0,1,False); add(x,note(93,.4,.12,((1,1),(2.4,.4))),.08,1,False); save('coin',x,.32)
x=z(1.4)
for i,n in enumerate((62,66,69,74,78,81)): add(x,pluck(n,.7,.3),i*.1,1,False)
save('learn',x,.42); x=z(.5); add(x,pluck(86,.45,.2),0,1,False); add(x,pluck(90,.4,.2),.07,.8,False); save('grid',x,.28)
save('tap',knock(300,.02,.09)+.5*tick(1200,4000,.006,.09),.32); save('move',knock(620,.012,.05),.2); x=z(.3); add(x,knock(190,.04,.14),0,1,False); add(x,knock(170,.05,.16),.12,1,False); save('nope',x,.32)
t=T(.6); x=band(N(.6),600,4000)*.4+np.sin(2*np.pi*np.cumsum(700+1500*np.abs(np.sin(9*t)))/R)*.5; save('dial',band(x,500,3200,3)*np.sin(np.pi*t/.6),.3)
# The radio: eight bars of a lazy evening tune through a small loudspeaker, 88 beats a minute.
b=60/88; L=32*b; x=z(L)
ch=((50,(66,69,74)),(47,(66,69,74)),(43,(62,67,71)),(45,(64,67,73)),(50,(66,69,74)),(47,(66,71,74)),(43,(62,67,71)),(45,(61,67,69)))
for i,(r,c) in enumerate(ch):
    for q in (0,2.5): add(x,pluck(r,.9,.5),(i*4+q)*b,1)
    for q in (1,1.66,3,3.66):
        for m in c: add(x,pluck(m,.4,.12),(i*4+q)*b,.34)
mel=((0,78,1.5),(1.66,76,.4),(2,74,2),(4.66,71,.4),(5,74,1),(6,76,1.6),(8,74,1),(9,71,1),(10,69,2),(12.66,69,.4),(13,71,.7),(13.66,73,1.6),(16,78,1.5),(17.66,81,.4),(18,78,2),(20.66,78,.4),(21,76,1),(22,74,1.6),(24,71,1),(25,74,1),(26,79,1.5),(28,76,.7),(28.66,73,.7),(29.33,69,.7),(30,73,1.6))
for at,n,l in mel: add(x,reed(n,l*b+.1,.5),at*b,.62)
for i in range(64): add(x,tick(3500,9000,.012),(i//2+(.66 if i%2 else 0))*b,.35 if i%2 else .2)
save('radio',band(x,230,3000,3)+.006*N(L),.4,loop=True)
L=16*b; x=z(L)
for i in range(4):
    for q,v in ((0,1),(1.66,.6),(2,.9),(3.33,.5)): add(x,knock(82,.09,.3),(i*4+q)*b,v)
    for q in (1,3): add(x,tick(400,2600,.03,.16),(i*4+q)*b,.9)
    for q in range(8): add(x,tick(4000,9000,.01),(i*4+q*.5)*b,.3)
    add(x,pluck(38,.9,.5),i*4*b,.9); add(x,pluck(41 if i==3 else 38,.5,.3),(i*4+2.66)*b,.6)
save('drums',band(x,60,4200,3),.44,loop=True)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB')
