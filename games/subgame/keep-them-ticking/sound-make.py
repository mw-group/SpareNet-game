# python3 sound-make.py : computes the sounds of the shop. The fifteen clocks are the play itself: any of them may ring together,
# so all tones are taken from one row of five notes (C D E G A) and the longer the wait, the lower the tone.
import numpy as np, wave, os
R=24000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(3); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak
    w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4); return np.fft.irfft(f,len(x))
def room(x,s=.8,wet=.15):
    n=int(R*s); ir=rng.normal(size=n)*np.exp(-np.arange(n)/R/(s/5)); ir=band(ir,200,4000); ir/=np.sqrt((ir**2).sum()); L=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L); return np.concatenate([x,np.zeros(n)])+y*wet
def tone(f,parts,d,attack=.002,s=None,click=.25):
    t=T(s or d*4); x=np.zeros(len(t))
    for q,a,k in parts:
        if f*q<R*.45: x+=a*np.sin(2*np.pi*f*q*t)*np.exp(-t/(d*k))
    x*=1-np.exp(-t/attack); c=band(rng.normal(size=len(t)),900,5000)*np.exp(-t/.004)*click; return x+c
C=261.63; N={'c':1,'d':9/8,'e':5/4,'g':3/2,'a':5/3}; f=lambda n,o:C*N[n]*2.0**(o-4)
SMALL=[(1,1,1),(2.0,.28,.5),(3.01,.12,.3),(5.4,.08,.12)]; WOOD=[(1,1,.5),(2.02,.4,.2),(3.9,.3,.1)]; BELL=[(1,1,1),(2.003,.5,.6),(2.76,.22,.35),(4.1,.12,.2)]; BIG=[(.5,.5,1.2),(1,1,1),(1.2,.18,.6),(2.01,.45,.6),(3.0,.2,.35)]; REED=[(1,1,.7),(2,.5,.6),(3,.32,.5),(4,.15,.4)]
K={'watch':(f('g',5),SMALL,.12,.5),'tea':(f('e',5),SMALL,.3,.6),'ball':(f('a',5),BELL,.3,.5),'kitchen':(f('c',5),WOOD,.35,.7),'doctor':(f('d',5),SMALL,.4,.65),'twin':(f('g',4),REED,.25,.5),
 'ship':(f('a',4),BELL,.5,.65),'rain':(f('c',6),SMALL,.15,.1),'mantel':(f('e',4),BELL,.6,.7),'station':(f('d',5),REED,.22,.5),'night':(f('d',4),SMALL,.7,.75),'floor':(f('c',4),BIG,.7,.75),'lazy':(f('a',3),REED,.45,.6),'grand':(f('g',3),BIG,.9,.8),'tower':(f('c',3),BIG,1.3,.9)}
for k,(q,p,d,v) in K.items(): save('c-'+k,room(tone(q,p,d,s=max(.5,d*3.2)),.7,.14),v*.75,.15)
def wood(fr,d,n,p,s=.16): t=T(s); x=np.sin(2*np.pi*fr*t)*np.exp(-t/d)+.4*np.sin(2*np.pi*fr*2.3*t)*np.exp(-t/d*2)+band(rng.normal(size=len(t)),300,1800)*np.exp(-t/.005); x[:16]*=np.linspace(0,1,16); save(n,x,p)
wood(330,.03,'tap',.45); wood(520,.014,'move',.3); wood(95,.045,'step1',.4,.22); wood(120,.03,'step2',.28,.2); wood(1250,.008,'tick',.25); wood(230,.05,'hang',.55,.3); wood(130,.03,'dull',.4,.2)
save('bass',tone(f('c',2),[(1,1,1),(2,.45,.6),(3,.12,.3)],.4,.008,1.2,.03),.6)
t=T(2.2); x=np.zeros(len(t))
for q in (1,1.25,1.5,2,2.5):
    for k in range(3): v=5.1+k*.3; x+=sum(np.sin(2*np.pi*C*q*h*t*(1+.002*(k-1))+.05*h*np.sin(2*np.pi*v*t)+k)*a for h,a in ((1,1),(2,.4),(3,.16)))/q
save('choir',room(x*(1-np.exp(-t/.05))*np.exp(-t/.55),.9,.25),.5,.4)
t=T(.3); save('nope',np.concatenate([np.sin(2*np.pi*220*t)*np.exp(-t/.035),np.sin(2*np.pi*185*t)*np.exp(-t/.05)]),.35)
t=T(.35); save('late',np.sin(2*np.pi*np.cumsum(330-160*t/.35)/R)*np.exp(-t/.09)*(1-np.exp(-t/.004)),.35)
# A clock runs down: its ticks come later and later and lower.
x=np.zeros(int(R*2.2)); at=0
for i,g in enumerate([.16,.2,.27,.37,.5,.6]):
    p=int(at*R); q=tone(f('e',5)*2**(-i/7),SMALL,.12,s=.5,click=.1)*(1-i*.1); m=min(len(q),len(x)-p); x[p:p+m]+=q[:m]; at+=g
save('stop',room(x,.8,.2),.5,.3)
def chain(n,notes,gap,parts,d,p,wet=.18):
    s=len(notes)*gap+d*4; x=np.zeros(int(R*s))
    for i,q in enumerate(notes):
        y=tone(q,parts,d,s=d*4,click=.08); a=int(i*gap*R); m=min(len(y),len(x)-a); x[a:a+m]+=y[:m]
    save(n,room(x,.8,wet),p,.2)
chain('door',[f('a',6),f('e',6),f('a',6)],.09,BELL,.18,.32); chain('coin',[f('e',7),f('a',7)],.05,SMALL,.05,.22); chain('dawn',[f('c',4),f('e',4),f('g',4),f('c',5),f('e',5),f('a',5)],.16,BELL,.5,.55); chain('buy',[f('g',5),f('c',6),f('e',6)],.07,SMALL,.15,.4); chain('back',[f('e',5),f('c',5)],.09,WOOD,.15,.35)
t=T(.9); x=band(rng.normal(size=len(t)),120,700)*(np.sin(np.pi*np.minimum(1,t/.75))**2)*(.4+.6*np.abs(np.sin(2*np.pi*23*t))); save('snore',x,.3,.1)
t=T(.2); q=700+800*(1-np.exp(-t/.03)); save('drip',room(np.sin(2*np.pi*np.cumsum(q)/R)*np.exp(-t/.03)*(1-np.exp(-t/.0015)),.4,.1),.22)
save('tower',room(tone(f('c',2)*1,BIG+[(4.2,.15,.2)],1.8,.004,5.5,.1),1.6,.3),.9,.5)
