# python3 sound-make.py : computes the sounds of the hill. The three voices are the play itself: loops on one tone (G) without a seam,
# whose speed the game sets from the height of the kite in every frame, so they have to be made exactly.
import numpy as np, wave, os
R=24000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(8); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02,rate=None):
    k=int(R*fade); x=x.copy()
    if k: x[-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate or R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,r=None):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/(r or R)); f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4); return np.fft.irfft(f,len(x))
def room(x,s=.9,wet=.18):
    n=int(R*s); ir=rng.normal(size=n)*np.exp(-np.arange(n)/R/(s/5)); ir=band(ir,200,4000); ir/=np.sqrt((ir**2).sum()); L=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L); return np.concatenate([x,np.zeros(n)])+y*wet
# A hum: many partials under the shape of a half closed mouth, a vibrato that fits the loop, a little breath.
def hum(n,formants,breath,vib,partials,peak,people=1):
    S=3; N=R*S; t=np.arange(N)/R; f0=392.0; x=np.zeros(N)
    for p in range(people):
        cyc=round(vib*S)+p; d=0.004+.002*p; det=p*(1/S)*(1 if p%2 else -1)*2
        ph=2*np.pi*(f0+det)*t+d*f0/ (cyc/S)*np.sin(2*np.pi*cyc/S*t+p)
        for h in range(1,partials+1):
            f=f0*h; a=sum(g*np.exp(-((f-c)/w)**2) for c,w,g in formants)/h**.5; x+=a*np.sin(h*ph+p*h)*(1+.08*np.sin(2*np.pi*(2/S)*t+h+p))
    b=np.fft.irfft(np.fft.rfft(rng.normal(size=N))*np.exp(-((np.fft.rfftfreq(N,1/R)-900)/900)**2),N); x=x/np.abs(x).max()+b/np.abs(b).max()*breath; save(n,x,peak,0)
hum('voice',[(380,330,1),(900,420,.3),(2300,500,.09)],.03,5.3,7,.6)
hum('wind',[(380,300,1),(800,300,.12)],.22,4,4,.5)
hum('far',[(400,350,1),(1100,450,.42),(2600,600,.1)],.05,5,7,.5,4)
def pluck(f,d,parts=((1,1),(2,.5),(3,.3),(4,.16),(5,.08)),s=None):
    t=T(s or d*4); return sum(a*np.sin(2*np.pi*f*q*(1+.0004*q*q)*t)*np.exp(-t*q**.7/d) for q,a in parts)*(1-np.exp(-t/.003))
save('pluck',room(pluck(196,.45),.8,.2),.5,.2)
def chain(n,seq,gap,d,p,parts=((1,1),(2,.3),(3,.1))):
    x=np.zeros(int(R*(len(seq)*gap+d*4)))
    for i,s in enumerate(seq): y=pluck(261.63*2**(s/12),d,parts); a=int(i*gap*R); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]
    save(n,room(x,1,.25),p,.2)
chain('closed',[12,16,19],.08,.35,.4); chain('open',[7],.1,.4,.16); chain('buy',[7,12,16],.09,.3,.4); chain('back',[9,4],.1,.12,.3); chain('end',[0,4,7,12,16,19],.22,.8,.5); chain('ring',[21,24],.05,.12,.24); chain('chime',[12],.1,.5,.3,((1,1),(2.76,.4),(5.4,.15))); chain('write',[12],.1,.18,.3)
t=T(.5); save('breath',band(rng.normal(size=len(t)),700,2600)*np.sin(np.pi*np.minimum(1,t/.5))**2,.12)
t=T(.6); save('whistle',room(np.sin(2*np.pi*np.cumsum(1046+90*np.sin(np.pi*t/.6)+8*np.sin(2*np.pi*6*t))/R)*np.sin(np.pi*t/.6)**.6+.15*band(rng.normal(size=len(t)),900,3000)*np.sin(np.pi*t/.6),.7,.2),.25)
save('bell',pluck(2093,.09,((1,1),(2.4,.5),(3.9,.2))),.14)
x=np.zeros(int(R*2.2))
for k in range(9):
    d=.16; u=T(d); f=(430 if k%2 else 520)*(1+.02*rng.normal()); g=sum(np.sin(2*np.pi*f*h*u*(1-.15*u/d))/h for h in range(1,7))*np.sin(np.pi*u/d)**.7; a=int((.05+k*.21+rng.uniform(0,.05))*R); x[a:a+len(g)]+=g*(.4+.6*np.sin(np.pi*k/8))
save('geese',room(band(x,500,2600),1.2,.6),.22,.3)
def wood(n,f,d,p): t=T(.14); x=np.sin(2*np.pi*f*t)*np.exp(-t/d)+.4*band(rng.normal(size=len(t)),500,2600)*np.exp(-t/.006); save(n,x,p)
wood('tap',420,.03,.35); wood('move',620,.014,.22); t=T(.3); save('nope',np.sin(2*np.pi*np.cumsum(260-80*t/.3)/R)*np.exp(-t/.08),.25)
# Four seasons of air, ten seconds each, their ends laid over their beginnings.
r=16000; S=11; n=r*S; t=np.arange(n)/r
def slow(f,s): q=np.random.default_rng(s); m=int(S*f)+3; return np.interp(t,np.arange(m)/f,q.uniform(0,1,m))
def loop(name,x,peak): c=r; k=np.linspace(0,1,c); y=x[:-c].copy(); y[:c]=y[:c]*np.sqrt(k)+x[-c:]*np.sqrt(1-k); save(name,y,peak,0,r)
wind=lambda lo,hi,s: band(rng.normal(size=n),lo,hi,r)*(.35+slow(.5,s)**2)
def chirp(x,at,f,k,a,sl=.16):
    for i in range(k): d=.08; m=int(d*r); u=np.arange(m)/r; g=np.sin(2*np.pi*np.cumsum(f*(1+sl*np.sin(np.pi*u/d)))/r)*np.sin(np.pi*u/d)**2*a; p=int((at+i*.13)*r); x[p:p+m]+=g[:max(0,len(x)-p)]
a=wind(150,700,1)
for at,f,k,v in [(1.4,3000,3,.5),(4.1,2500,2,.35),(6.6,3300,5,.3),(8.8,2700,2,.4)]: chirp(a,at,f,k,v)
loop('air0',a,.3)
a=wind(120,500,2)*.8
for f,sp,v in [(4300,38,.1),(3900,31,.08)]: a+=np.sin(2*np.pi*f*t)*(.5+.5*np.sin(2*np.pi*sp*t))*slow(.6,int(f))*v*2
loop('air1',a,.24)
a=wind(200,1500,3)
for k in range(40): p=int(rng.uniform(0,S-1)*r); m=int(.05*r); a[p:p+m]+=band(rng.normal(size=m),1500,5000,r)*np.exp(-np.arange(m)/r/.012)*rng.uniform(.2,.6)
loop('air2',a,.26); loop('air3',wind(90,420,4)+.25*wind(700,1100,5),.26)
