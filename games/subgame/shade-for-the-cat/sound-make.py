# python3 sound-make.py : computes the sounds of a hot, still yard. Everything near is soft; only the evening is bright.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(3); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[len(x)-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
t=T(.07); save('tap',np.sin(2*np.pi*520*t)*np.exp(-t/.014)+band(N(t),500,3000)*np.exp(-t/.004)*.5,.3)
t=T(.16); save('lift',band(N(t),400,1800)*np.exp(-((t-.05)/.035)**2),.18)
t=T(.3); save('put',np.sin(2*np.pi*(150-90*t)*t)*np.exp(-t/.05)+.5*np.sin(2*np.pi*410*t)*np.exp(-t/.02)+band(N(t),200,1500)*np.exp(-t/.012)*.7,.5)
t=T(.55); x=np.zeros(len(t))
for k,(c,a) in enumerate(((.02,.5),(.2,1),(.33,.4))): u=np.maximum(t-c,0); x+=a*(t>c)*(np.sin(2*np.pi*(240-k*30)*u)*np.exp(-u/.04)+band(N(t),300,2200)*np.exp(-u/.015)*.7)
save('slip',x,.36)
t=T(.35); save('take',band(N(t),500,2600)*np.exp(-((t-.12)/.07)**2),.2)
t=T(.22); save('card',band(N(t),900,4200)*np.exp(-t/.04)*(1-np.exp(-t/.006)),.2)
save('cool',tones((392,523.25),.12,.8,.2,.1),.28); save('turn',tones((330,294),.16,.6,.13,.1),.25)
t=T(.9); save('sigh',band(N(t),250,1100)*np.sin(np.pi*t/.9)**2,.16)
t=T(2.2); save('gust',band(N(t),180,900)*np.sin(np.pi*t/2.2)**2*(1+.3*np.sin(2*np.pi*1.4*t)),.4)
save('done',tones((262,330,392,523.25,659.25),.13,2.2,.5),.45,.3); save('lost',tones((330,294,262),.22,1.4,.3,.1),.3); save('coin',tones((784,1047),.07,.5,.12),.28)
t=T(.25); save('page',band(N(t),700,3600)*np.sin(np.pi*t/.25)**1.5,.2)
# Cicadas far away: two bands of quick clicks that swell and fade, never close.
t=T(12); x=band(N(t),3300,4300)*(.5+.5*np.sin(2*np.pi*61*t))**2*(.45+.4*np.sin(2*np.pi*t/5.5))+.6*band(N(t),2300,2900)*(.5+.5*np.sin(2*np.pi*43*t))**2*(.5+.5*np.sin(2*np.pi*t/3.7+1)); save('cicada',loop(x+band(N(t),120,500)*.25,1),.13,0)
t=T(4.4); b=.5+.5*np.sin(2*np.pi*t/2.2); x=band(N(t),45,420)*(.5+.5*np.sin(2*np.pi*25*t))**3*(.35+.65*b); save('purr',loop(x,.4),.4,0)
