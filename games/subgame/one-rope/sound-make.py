# python3 sound-make.py : computes the sounds of the tower. The five bells are the play itself and any of them may ring
# together, so they are one family: all tones come from A minor pentatonic, and each bell has a tick of its own height.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(5); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.03):
    k=int(R*fade); x=x.copy(); x[len(x)-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
def room(x,s=1.1,wet=.2): n=int(R*s); ir=band(rng.normal(size=n)*np.exp(-np.arange(n)/R/(s/5)),150,3500); ir/=np.sqrt((ir**2).sum()); L=len(x)+n; return np.concatenate([x,np.zeros(n)])+np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)*wet
def bell(f,d,s,deep):
    t=T(s); x=np.zeros(len(t))
    for q,a,k in ((.5,deep,1.3),(1,1,1),(1.5,.16,.5),(2,.55,.55),(2.52,.16,.35),(3,.26,.3),(4.02,.15,.2),(5.4,.08,.1)):
        for e in (-.0009,.0009): x+=a*.5*np.sin(2*np.pi*f*q*(1+e)*t+q)*np.exp(-t/(d*k))
    return room(x*(1-np.exp(-t/.0015))+band(rng.normal(size=len(t)),800,5000)*np.exp(-t/.005)*.25)
for i,(f,d,s,deep) in enumerate(((659.26,.55,1.3,.15),(523.25,.7,1.6,.25),(440,.9,1.9,.35),(329.63,1.2,2.4,.5),(220,1.7,3.2,.8))):
    save(f'ring{i+1}',bell(f,d,s,deep),(.5,.52,.56,.62,.7)[i],.2)
    t=T(.12); save(f'tick{i+1}',(np.sin(2*np.pi*f*1.5*t)+.4*np.sin(2*np.pi*f*3.1*t))*np.exp(-t/.016)+band(rng.normal(size=len(t)),500,3000)*np.exp(-t/.003)*.5,(.34,.34,.36,.4,.46)[i],.02)
t=T(.28); save('pull',band(rng.normal(size=len(t)),180,900)*np.exp(-((t-.05)/.05)**2)+np.sin(2*np.pi*(90-60*t)*t)*np.exp(-t/.05)*.5,.3)
t=T(.6); save('hold',band(rng.normal(size=len(t)),300,1600)*np.exp(-t/.18)*(1-np.exp(-t/.02)),.25)
t=T(.1); save('tap',np.sin(2*np.pi*360*t)*np.exp(-t/.02)+band(rng.normal(size=len(t)),300,2000)*np.exp(-t/.004),.35)
t=T(.9); x=np.zeros(len(t))
for k in range(7): c=.06+k*.1; x+=band(rng.normal(size=len(t)),400,2600)*np.exp(-((t-c)/.022)**2)*(1-k*.1)
save('dove',x,.35)
def seq(notes,gap,s,d=.5):
    x=np.zeros(int(R*s))
    for k,f in enumerate(notes): t=T(s-k*gap); x[int(R*k*gap):int(R*k*gap)+len(t)]+=(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t/d)*(1-np.exp(-t/.004))
    return room(x)
save('window',seq((659.26,880),.09,.8,.18),.35); save('done',seq((220,329.63,440,523.25,659.26,880),.11,2.4,.7),.55,.3); save('lost',seq((330,261.6,220),.2,1.6,.3),.35)
t=T(8); x=band(rng.normal(size=len(t)),120,700); x*=.6+.4*np.sin(2*np.pi*t/8*2+1)**2; k=R; x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); save('wind',x[:-k],.16,0)
