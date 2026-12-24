import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(11); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
t=T(.08); save('tap',np.sin(2*np.pi*300*t)*np.exp(-t/.018)+band(N(t),400,2200)*np.exp(-t/.005)*.5,.3)
# The engine: a slow four-beat of low thumps, a little uneven, with a rattle of old metal.
def motor(s,f0,f1):
    t=T(s); f=np.linspace(f0,f1,len(t)); ph=np.cumsum(f)/R; x=np.zeros(len(t))
    for k,a in ((1,1),(2,.75),(3,.42),(4,.3),(6,.16),(8,.08)): x+=a*np.sin(2*np.pi*k*ph+k)
    beat=.72+.28*np.sin(2*np.pi*ph/4)+.1*np.sin(2*np.pi*ph/2); return t,x*beat+band(N(t),250,1400)*(.25+.75*(np.sin(2*np.pi*ph)>0))*.9
t,x=motor(4,42,42); save('engine',loop(band(x,30,900),.5),.45,.001)
t,x=motor(.7,18,44); save('ignite',band(x,30,1100)*(1-np.exp(-t/.05))*np.exp(-np.maximum(t-.45,0)/.09)+band(N(t),500,2400)*np.exp(-t/.03)*.6,.42)
t,x=motor(.6,40,12); save('cut',band(x,30,700)*np.exp(-t/.15),.32)
t=T(.7); save('brake',(band(N(t),700,1900)+.35*np.sin(2*np.pi*(640-60*t)*t))*np.sin(np.pi*np.minimum(t/.7,1))**.8,.16)
t=T(8); save('wind',loop(band(N(t),120,700)*(.7+.3*np.sin(2*np.pi*t/3.5)),1),.3,.001); t=T(5); save('tyre',loop(band(N(t),60,260),.6),.34,.001)
t=T(1.6); x=np.zeros(len(t))
for k in range(26): c=rng.uniform(.05,1.35); u=np.maximum(t-c,0); f=rng.uniform(420,900); x+=(t>c)*np.sin(2*np.pi*(f+900*u)*u)*np.exp(-u/.035)*rng.uniform(.3,1)
save('pour',x+band(N(t),400,1500)*np.sin(np.pi*t/1.6)*.5,.32)
save('done',tones((294,370,440,587.3),.17,2.4,.6),.42,.3); save('lost',tones((294,262,220),.26,1.7,.4,.1),.3); save('coin',tones((587,880),.08,.6,.14),.26); save('lamp',tones((660,990),.03,1.1,.3,.1),.26); save('crest',tones((392,494),.14,1.2,.35,.08),.2)
t=T(.25); save('page',band(N(t),500,2600)*np.sin(np.pi*t/.25)**1.5,.18)
# Early morning: air, and a few birds a long way off.
t=T(14); x=band(N(t),90,420)*.6
for c,f,n in ((1.2,2900,3),(3.9,2300,2),(6.1,3300,4),(9.0,2600,3),(11.3,3000,2)):
    for k in range(n): u=np.maximum(t-c-k*.21,0); x+=(t>c+k*.21)*(u<.13)*np.sin(2*np.pi*(f+500*np.sin(u*24))*u)*np.sin(np.pi*np.minimum(u/.13,1))**2*.7
save('morning',loop(x,1),.2,.001)
