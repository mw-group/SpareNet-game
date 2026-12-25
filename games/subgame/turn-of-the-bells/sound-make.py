# python3 sound-make.py : computes every sound of the towers. Eight bells walk down one scale; the last is always home.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(801); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=False):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def knock(f,d,s=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-.2*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
z=lambda s:np.zeros(int(round(R*s)))
def bell(n,s,d,v=1):
    # A cast bell: hum an octave below, strike note, a minor third, fifth, octave and the thin ones that die first; pairs beat slowly.
    t=T(s); f=hz(n); o=0
    for h,a,k in ((.5,.32,1.5),(1,1,1),(1.19,.34,.7),(1.5,.24,.6),(2,.62,.55),(2.52,.2,.35),(3.01,.22,.28),(4.1,.13,.18),(5.4,.08,.11)):
        o=o+a*(np.sin(2*np.pi*f*h*t)+.35*np.sin(2*np.pi*(f*h+.7)*t+1))*np.exp(-t/(d*k))
    return (o*np.minimum(1,t/.002)+.6*band(N(s),1800,6500)*np.exp(-t/.007))*v
for i,n in enumerate((84,83,81,79,77,76,74,72)): save(f'bell{i}',bell(n-5,2.1,.62+.05*i),.5+.012*i,.4)
def voice(f0,f1,s,F0,F1):
    t=T(s); u=t/s; f=f0+(f1-f0)*u; ph=2*np.pi*np.cumsum(f*(1+.01*np.sin(2*np.pi*5.5*t)))/R; o=0
    for h in range(1,14):
        g=sum(np.exp(-((f*h-(a+(b-a)*u))/w)**2)*v for a,b,w,v in ((F0[0],F1[0],130,1),(F0[1],F1[1],190,.6),(2700,2700,300,.2))); o=o+np.sin(ph*h)*(g+.02)
    return o*np.minimum(1,t/.04)*np.minimum(1,(s-t)/.1)
save('call',band(voice(320,400,.42,(500,1800),(850,1300)),150,3200,2),.42); save('hold',band(voice(330,240,.5,(600,1000),(420,800)),150,3000,2),.42)
x=z(1.1); add(x,voice(300,260,.3,(420,2000),(650,1700)),0); add(x,voice(280,190,.55,(650,1700),(420,900)),.36); save('stand',band(x,150,3000,2),.42)
x=z(.4); t=T(.3); add(x,band(N(.3),300,1500)*np.sin(np.pi*t/.3)**2,0); add(x,knock(120,.05),.02,.4); save('rope',x,.24)
x=z(.35); add(x,knock(150,.05,.22),0); add(x,tick(300,1400,.02),0,.5); save('miss',x,.3)
x=z(.7); add(x,bell(84,.6,.16),0); add(x,bell(88,.6,.16),.09,.8); save('heal',x,.26,.1)
x=z(2.6)
for i,n in enumerate((79,76,72,67)): add(x,bell(n,1.6,.5),i*.16)
for n in (60,64,67,72): add(x,bell(n,1.8,.7),.8,.5)
save('won',x,.45,.5); x=z(1.1); add(x,bell(79,1,.2),0); add(x,bell(84,1,.25),.12); save('buy',x,.34,.2)
x=z(.8)
for i in range(4): add(x,knock(95+10*(i%2),.03,.12),.05+i*.17,.9); add(x,tick(400,2000,.012),.05+i*.17,.4)
save('steps',x,.34); save('tap',knock(300,.02,.09)+.5*tick(1200,4000,.006,.09),.32); save('move',knock(620,.012,.05),.2); x=z(.3); add(x,knock(190,.04,.14),0); add(x,knock(170,.05,.16),.12); save('nope',x,.32)
# Outside the six windows, eight seconds each, joined at the ends because everything wraps round.
L=8; q=T(L)/L; w=lambda k,p=0:.5+.5*np.sin(2*np.pi*(k*q+p)); per=lambda lo,hi:band(N(L),lo,hi,3)
a=per(120,900)*(.4+.6*w(2)); 
for i in range(9): add(a,voice(230+20*(i%4),200+30*(i%3),.3,(500,1500),(700,1200)),.4+i*.83,.10,True)
save('air0',a,.3,loop=True,slow=2); b=per(500,3400)*(.75+.25*w(3))+.5*per(120,500)
for i in range(16): add(b,knock(210,.03,.12),i*.5,.7,True)
save('air1',b,.24,loop=True,slow=2); c=per(300,1400)*(.3+.3*w(1))
def chirp(f,s): t=T(s); return np.sin(2*np.pi*(f*t+900*t*t+20*np.sin(2*np.pi*24*t)/24))*np.sin(np.pi*t/s)
for at,f,k in ((.5,2700,3),(2.2,3300,2),(3.9,2500,4),(6.1,3000,3)):
    for j in range(k): add(c,chirp(f,.11),at+j*.17,1.5,True)
save('air2',c,.2,loop=True,slow=2); d=per(180,700)*(.25+.75*w(1))+.4*per(500,1300)*w(2,.3); save('air3',d,.26,loop=True,slow=2)
e=per(80,420)
for i in range(6): add(e,voice(180+25*(i%3),170,.35,(420,900),(600,1100)),.7+i*1.3,.09,True)
save('air4',e,.26,loop=True,slow=2); f=per(150,1100)*(.12+.88*w(1)**2)+.5*per(90,300)*(.4+.6*w(1,.2)); save('air5',f,.3,loop=True,slow=2)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB')
