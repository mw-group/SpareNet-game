import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(102); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
t=T(.09); save('tap',np.sin(2*np.pi*520*t)*np.exp(-t/.02)+band(N(t),600,2600)*np.exp(-t/.006)*.4,.24)
t=T(3); save('burn',loop(band(N(t),110,900)*(.8+.2*band(N(t),3,9)/.05*.05),.5),.34,.001)
t=T(2.4); save('vent',loop(band(N(t),1200,4200),.4),.14,.001)
# Wide open land early in the morning, and the same when a fast layer carries one off: broader, with a low open fifth.
t=T(12); air=band(N(t),90,520)*(.75+.25*np.sin(2*np.pi*t/6)); x=air.copy()
for c,f,n in ((1.4,2700,3),(4.8,3100,2),(8.1,2500,4)):
    for k in range(n): u=np.maximum(t-c-k*.19,0); x+=(t>c+k*.19)*(u<.12)*np.sin(2*np.pi*(f+420*np.sin(u*26))*u)*np.sin(np.pi*np.minimum(u/.12,1))**2*.5
save('open',loop(x,1),.22,.001)
t=T(10); w=band(N(t),160,1300)*(.8+.2*np.sin(2*np.pi*t/5)); p=sum(a*np.sin(2*np.pi*f*t+q)*(.7+.3*np.sin(2*np.pi*t/r)) for a,f,q,r in ((.5,146.8,0,5),(.4,220,1,3.33),(.25,293.7,2,2.5),(.18,440,.5,10))); save('wide',loop(w*.9+p*.42,1),.3,.001)
t=T(.8); save('ribbon',band(N(t),1500,6000)*np.sin(np.pi*t/.8)**2*(.6+.4*np.sin(2*np.pi*17*t)),.2)
t=T(.6); save('bag',band(N(t),70,420)*np.exp(-np.maximum(t-.1,0)/.09)*(t>.1)+band(N(t),500,2000)*np.exp(-t/.05)*.4,.4)
t=T(1); save('rope',band(N(t),300,1300)*np.sin(np.pi*t)**.6*(.7+.3*np.sin(2*np.pi*11*t)),.26)
t=T(3.4); save('bell',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for a,f,d in ((1,262,1.5),(.6,524,1),(.45,660,.8),(.3,786,.6),(.2,1310,.3)))*(1-np.exp(-t/.004)),.4,.3)
save('can',tones((740,554),.13,.9,.22,.1),.2); save('done',tones((293.7,440,587.3,740),.2,2.8,.7,.15),.36,.3); save('late',tones((392,349,294),.24,1.8,.45,.1),.26); save('coin',tones((880,1175),.07,.6,.14),.22); save('say',tones((620,700),.06,.25,.05,.1),.14)
