# python3 sound-make.py : computes the sounds of the loom. Wood on wood, thread, a quiet morning outside.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(34); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[len(x)-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
def wood(f,s,d=.05,n=.5): t=T(s); return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/(d*.5))+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t/(d*.25)))*np.exp(-t/d)+n*band(N(t),600,4200)*np.exp(-t/.006)
save('tap',wood(520,.14,.025),.26)
for i,f in enumerate((392,440,523,587)): save(f'shaft{i}',wood(f,.4,.09,.35),.3)
for i,f in enumerate((147,165,196,220,175,247)): save(f'foot{i}',wood(f,.45,.11,.5)+.5*wood(f/2,.45,.09,0),.36)
save('dye',wood(700,.25,.05,.1)+.4*band(N(T(.25)),1500,5000)*np.exp(-T(.25)/.05),.18)
t=T(.42); save('shuttle',band(N(t),700,3600)*np.sin(np.pi*np.minimum(1,t/.42))**2+.3*wood(210,.42,.03),.2)
t=T(.3); save('beat',wood(118,.3,.06,.8)+.7*band(N(t),200,1500)*np.exp(-t/.03),.4)
save('done',tones((392,523,587,784),.13,2.2,.5,.1),.32,.3); t=T(.4); save('snip',(band(N(t),2500,9000)*(np.exp(-t/.02)+(t>.17)*np.exp(-np.maximum(t-.17,0)/.016))),.22)
t=T(.25); save('page',band(N(t),600,3000)*np.sin(np.pi*t/.25)**1.5,.16); save('hum',tones((330,392),.2,1.3,.35,.05),.2)
t=T(13); x=band(N(t),90,420)*.6
for at,f in ((1.2,2900),(1.5,3300),(4.6,2700),(4.85,3100),(5.1,2700),(8.8,3500),(9.1,3000),(11.0,2800)): u=t-at; x+=(u>0)*(u<.2)*np.sin(2*np.pi*(f+900*u*np.sin(40*np.clip(u,0,1)))*np.clip(u,0,1))*np.sin(np.pi*np.clip(u,0,.2)/.2)**2*.22
save('morning',loop(x,1),.13,0)
