# python3 sound-make.py : computes the short sounds of the house in the manner of an old game machine (square and triangle waves).
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); rng=np.random.default_rng(8); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.01):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def soft(x,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(q/hi)**4),len(x))
def tri(f,t): p=np.cumsum(np.broadcast_to(f,t.shape))/R; return 2*np.abs(2*(p%1)-1)-1
def sq(f,t,d=.5): p=np.cumsum(np.broadcast_to(f,t.shape))/R; return np.where(p%1<d,1.,-1.)
def notes(fs,gap,each,wv=tri,d=.12):
    x=np.zeros(int(R*(gap*(len(fs)-1)+each))+8)
    for i,f in enumerate(fs):
        if f: t=T(each); a=int(R*gap*i); x[a:a+len(t)]+=wv(f,t)*np.exp(-t/d)*(1-np.exp(-t/.002))
    return soft(x,5000)
t=T(.07); save('tap',tri(520,t)*np.exp(-t/.02),.35)
t=T(.12); save('lever',tri(180-600*t,t)*np.exp(-t/.03)+soft(rng.normal(size=len(t)),2500)*np.exp(-t/.01)*.6,.4)
t=T(.16); save('slide',soft(rng.normal(size=len(t)),1400)*np.sin(np.pi*t/.16)**2*.5+tri(150,t)*np.sin(np.pi*t/.16)**2,.2)
t=T(.3); save('stop',tri(110-120*t,t)*np.exp(-t/.07)+notes([392,587.33],.05,.25,d=.08)[:len(t)]*.35,.5)
t=T(.3); save('off',tri(95-60*t,t)*np.exp(-t/.09)+soft(rng.normal(size=len(t)),700)*np.exp(-t/.05)*.5,.4)
t=T(.26); f=700+260*np.sin(2*np.pi*9*t)+180*np.sin(2*np.pi*23*t); save('water',(np.sin(2*np.pi*np.cumsum(f)/R)*.35+soft(rng.normal(size=len(t)),2600))*np.sin(np.pi*t/.26),.22)
save('open',notes([659.26,987.77],.09,.35,d=.13),.35); save('close',notes([587.33,440],.06,.2,d=.06),.22); save('in',notes([329.63,392],.05,.12,d=.04),.25); save('out',notes([783.99,1046.5,1318.5],.06,.2,d=.07),.32)
save('coin',notes([987.77,1318.5],.06,.3,sq,.09),.2); save('walk',notes([196,0,196,0],.1,.08,d=.03),.35); save('spill',notes([880,740,622,494],.05,.12,d=.05),.3); save('still',notes([220,220],.12,.12,d=.05),.35); save('come',notes([440],.1,.09,d=.03),.18)
save('done',notes([392,523.25,659.26,783.99,659.26,783.99,1046.5],.11,.7,d=.25),.45,.05); save('lost',notes([392,349.23,293.66,261.63],.16,.5,d=.2),.35,.05); save('buy',notes([523.25,659.26,1046.5],.07,.3,sq,.1),.22)
