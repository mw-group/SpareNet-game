# python3 sound-make.py : computes the sounds of thick paper, thread and a quiet room.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(55); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[len(x)-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
def rub(s,a,b,p=1.4): t=T(s); return band(N(t),a,b)*np.sin(np.pi*t/s)**p*(1+.4*band(N(t),20,60)/.4)
t=T(.1); save('tap',band(N(t),300,2600)*np.exp(-t/.012)+.4*np.sin(2*np.pi*190*t)*np.exp(-t/.03),.26)
save('slide',rub(.16,500,3200),.2); t=T(.2); save('cut',rub(.2,1800,7000)+.6*band(N(t),900,5000)*np.exp(-t/.02),.17)
save('flip',rub(.34,250,2400,1.1)+.3*rub(.34,3000,8000,2),.26)
t=T(.4); save('shut',band(N(t),80,900)*np.exp(-t/.05)+.9*np.sin(2*np.pi*(92-30*t)*t)*np.exp(-t/.08),.42)
t=T(.6); x=np.zeros(len(t))
for at,f in ((0,410),(.09,520),(.2,390)): u=np.maximum(t-at,0); x+=(t>=at)*(np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.7*u))*np.exp(-u/.07)
save('jam',x+band(N(t),200,900)*np.exp(-t/.06),.24)
def voice(f0,f1,s): t=T(s); f=f0+(f1-f0)*np.sin(np.pi*t/s/2); ph=2*np.pi*np.cumsum(f)/R; return sum(a*np.sin(k*ph) for k,a in ((1,1),(2,.35),(3,.12)))*np.sin(np.pi*t/s)**.7
save('hm',voice(430,520,.24),.2,.05); x=np.concatenate([voice(440,480,.13),np.zeros(int(R*.03)),voice(560,680,.24)]); save('yes',x,.2,.05)
for i in range(3):
  t=T(.7); save(f'stitch{i}',rub(.7,900+300*i,4200+600*i,2)*.8+(t>.52)*np.sin(2*np.pi*(260+70*i)*t)*np.exp(-np.maximum(t-.52,0)/.05)*.8,.24)
save('done',tones((392,494,587,784),.17,2.4,.55,.18),.3,.3); save('page',rub(.4,400,3600,1.3),.2); save('pencil',np.concatenate([rub(.18,1500,5200),rub(.14,1500,5200),rub(.24,1500,5200)]),.12)
t=T(13); x=band(N(t),70,320)*.8
for at in np.arange(.4,12.6,1.0): u=np.maximum(t-at,0); x+=(t>=at)*np.sin(2*np.pi*1900*u)*np.exp(-u/.008)*.35
save('room',loop(x,1),.1,0)
