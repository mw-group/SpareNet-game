# python3 sound-make.py : computes the sounds of the halls. No music and no drums: boards, cloth, bamboo, breath and the air outside.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(9); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02,loop=False):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
N=lambda s:rng.normal(size=int(R*s))
def hall(x,s=.5,wet=.2):
    n=int(R*s); ir=band(N(s),250,3500)*np.exp(-np.arange(n)/R/(s/6)); ir[:200]=0; ir/=np.sqrt((ir**2).sum()); L=len(x)+n; return np.concatenate([x,np.zeros(n)])+wet*np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)
def knock(parts,s,click=.3,lo=600,hi=5000,ck=.003):
    t=T(s); x=sum(g*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,g,d in parts); x*=1-np.exp(-t/.0006); return x+band(rng.normal(size=len(t)),lo,hi)*np.exp(-t/ck)*click
BAM=[(790,1,.03),(1530,.7,.018),(2480,.5,.011),(3710,.3,.007),(5200,.15,.004)]
save('tap',hall(knock([(520,1,.03),(1290,.4,.015)],.12,.2),.2,.1),.45); save('move',knock([(900,1,.012)],.06,.1),.25); save('nope',hall(knock([(190,1,.05),(260,.4,.04)],.2,.3),.2,.1),.4)
save('step',hall(knock([(88,1,.05),(143,.6,.035),(310,.18,.02)],.2,.35,150,1500,.012)+np.pad(band(N(.12),900,4000)*np.hanning(int(R*.12))*.05,(0,int(R*.2)-int(R*.12))),.3,.14),.6)
t=T(.34); save('slide',band(N(.34),700,3200)*np.sin(np.pi*t/.34)**.8,.35)
t=T(.3); save('lift',band(N(.3),500,2600)*np.exp(-((t-.11)/.06)**2)+.5*band(N(.3),1800,6000)*np.exp(-((t-.05)/.025)**2),.4)
t=T(.34); x=np.zeros(len(t))
for lo,c,w in ((500,.1,.045),(1100,.12,.035),(2100,.135,.025)): x+=band(N(.34),lo,lo*1.9)*np.exp(-((t-c)/w)**2)
save('air',x,.55)
save('hit',hall(knock(BAM,.3,.9,900,7000,.004)+.7*np.pad(knock([(150,1,.05),(95,.8,.07)],.25,.2,200,900,.01),(0,int(R*.3)-int(R*.25))),.7,.26),.85)
save('cross',hall(knock(BAM,.25,.6)+np.roll(np.pad(knock([(960,.8,.02),(2100,.5,.012)],.2,.3),(0,int(R*.25)-int(R*.2))),int(R*.028)),.5,.2),.7)
save('slip',band(N(.3),900,3800)*np.linspace(.2,1,int(R*.3))**2*np.exp(-T(.3)/.4),.4,.05); save('part',hall(knock([(640,1,.025),(1500,.5,.012)],.18,.4),.3,.15),.5)
t=T(.55); save('gasp',band(N(.55),500,2300)*(np.exp(-((t-.13)/.07)**2)+.7*np.exp(-((t-.4)/.09)**2)),.4)
save('block',hall(knock([(735,1,.09),(1180,.45,.05),(2050,.25,.025)],.5,.35),1.1,.35),.6,.15)
x=np.zeros(int(R*.3))
for i in range(11): k=int(R*(.012*i+.0006*i*i)); y=knock([(1300+70*i,.4,.008)],.05,1,1500,7000,.004)*(.4+.06*i); x[k:k+len(y)]+=y
save('fan',hall(x,.4,.15),.5)
x=np.zeros(int(R*1.1))
for i,f in enumerate((523,659,784,1047)): y=knock([(f,1,.16),(f*2.76,.3,.05),(f*5.4,.1,.02)],.6,.2); k=int(R*.1*i); x[k:k+len(y)]+=y[:len(x)-k]
save('learn',hall(x,.8,.25),.5,.2); save('tag',hall(knock([(430,1,.045),(890,.6,.03),(1740,.3,.015)],.25,.5)+np.roll(np.pad(knock([(460,.6,.03),(930,.3,.02)],.15,.3),(0,int(R*.25)-int(R*.15))),int(R*.075)),.5,.2),.6)
t=T(.7); save('write',band(N(.7),1500,6500)*np.maximum(0,np.sin(2*np.pi*3.4*t))**.7*(1+.4*np.sin(2*np.pi*31*t)),.25,.1); save('seal',hall(knock([(120,1,.06),(240,.5,.04)],.25,.5,200,1400,.012),.3,.15),.7)
# ───────── air: loops made in the frequency domain, so that the end meets the beginning
def loop(s,lo,hi,rate,depth,c=1): n=int(R*s); x=band(rng.normal(size=n),lo,hi,3); x/=x.std(); t=np.arange(n)/n; m=1+depth*sum(np.sin(2*np.pi*(k*t+rng.random()))/len(rate) for k in rate); return x*m*c
def add(x,y,at): i=(int(at*R)+np.arange(len(y)))%len(x); np.add.at(x,i,y)
def drip(f): t=T(.16); return np.sin(2*np.pi*np.cumsum(f*(1+.5*t/.16))/R)*np.exp(-t/.035)*(1-np.exp(-t/.003))
S=7; x=loop(S,250,1100,(1,2,3),.35)+loop(S,900,3000,(3,5,8),.6,.25)
for a in rng.random(26)*S: add(x,drip(380+rng.random()*600)*.55,a)
save('air0',x,.4,loop=True)
x=loop(S,120,420,(1,2),.3,.8)+loop(S,1500,4200,(1,3),.4,.06)
for a in (1.1,3.9,5.7): add(x,knock([(180+a*9,1,.08),(405,.4,.04)],.3,.1)*1.1,a)
save('air1',x,.3,loop=True)
save('air2',loop(S,300,760,(1,2,3),.7)+loop(S,1100,1900,(1,3,4),.9,.22),.36,loop=True)
x=loop(S,110,340,(1,2),.25,.7); t=T(.5); ch=np.sin(2*np.pi*4150*t)*np.maximum(0,np.sin(2*np.pi*26*t))*np.sin(np.pi*t/.5)
for a in (.4,1.5,2.7,4.4,5.6): add(x,ch*.32,a)
save('air3',x,.3,loop=True)
x=loop(S,180,620,(1,2,4),.6)+loop(S,2000,5000,(1,2,5),.7,.12)
for a,f in ((1.2,2700),(1.45,3100),(4.8,2500),(5.0,2900),(5.2,2600)): t=T(.13); add(x,np.sin(2*np.pi*np.cumsum(f*(1+.12*np.sin(np.pi*t/.13)))/R)*np.sin(np.pi*t/.13)*.35,a)
save('air4',x,.36,loop=True)
n=int(R*4); t=np.arange(n)/R; x=np.zeros(n)
for a,lo,hi,g in ((.6,600,1900,1),(1.7,380,1300,.8),(2.6,700,2200,.7),(3.5,420,1500,.6)): x+=band(rng.normal(size=n),lo,hi)*np.exp(-((t-a)/.27)**2)*g
save('breaths',x,.4,loop=True)
