# python3 sound-make.py : computes the sounds of a mountain at night. Far and small, so that a passing car is an event.
import numpy as np, wave, os
R=32000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True); rng=np.random.default_rng(21); T=lambda s:np.arange(int(R*s))/R
def save(n,x,peak,fade=.02):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); x=x/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi): f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(f/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4),len(x))
N=lambda t:rng.normal(size=len(t))
def loop(x,s): k=int(R*s); x[:k]=x[:k]*np.linspace(0,1,k)+x[-k:]*np.linspace(1,0,k); return x[:-k]
def tones(notes,gap,s,d,bright=.25):
    x=np.zeros(int(R*s)+8)
    for k,f in enumerate(notes): t=T(s-k*gap); a=int(R*k*gap); x[a:a+len(t)]+=(np.sin(2*np.pi*f*t)+bright*np.sin(2*np.pi*f*3.01*t)*np.exp(-t/.05))*np.exp(-t/d)*(1-np.exp(-t/.003))
    return x
t=T(.09); save('tap',np.sin(2*np.pi*440*t)*np.exp(-t/.02)+band(N(t),400,2000)*np.exp(-t/.004)*.4,.28)
t=T(.6); save('bay',band(N(t),200,900)*np.exp(-((t-.1)/.08)**2)+.5*np.sin(2*np.pi*(120-60*t)*t)*np.exp(-((t-.35)/.08)**2),.3)
save('thanks',tones((587,880),.12,1.1,.28,.12),.3)
t=T(.5); save('meet',(np.sin(2*np.pi*196*t)+.6*np.sin(2*np.pi*233*t))*np.exp(-t/.16)*(1-np.exp(-t/.01)),.28)
def hoot(f,s): t=T(s); return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.26*t)+.25*np.sin(2*np.pi*f*2*t))*np.minimum(1,t/.03)*np.minimum(1,(s-t)/.12)
save('horn',hoot(330,.5),.3); x=hoot(262,.7); e=np.zeros(len(x)+R//2); e[:len(x)]+=x; e[R//4:R//4+len(x)]+=x*.4; e[R//2:R//2+len(x)][:len(x)]+=x[:len(e)-R//2]*.2; save('answer',band(e,150,900),.2,.2)
t=T(.8); x=np.zeros(len(t))
for c in (.02,.28,.54): u=np.maximum(t-c,0); x+=(t>c)*(band(N(t),300,2400)*np.exp(-u/.05)+.7*np.sin(2*np.pi*(190-60*u)*u)*np.exp(-u/.05))
save('dig',x,.4)
save('done',tones((330,392,494,659),.16,2.2,.5,.15),.4,.3); save('late',tones((330,294,247),.22,1.5,.35,.1),.28); t=T(.25); save('page',band(N(t),600,3000)*np.sin(np.pi*t/.25)**1.5,.18)
t=T(5); x=np.zeros(len(t))
for f,a,d in ((110,1,2.2),(221,.7,1.6),(331,.45,1.1),(447,.3,.7),(596,.2,.5)): x+=a*np.sin(2*np.pi*f*t)*np.exp(-t/d)
save('bell',x*(1-np.exp(-t/.004)),.5,.6)
# Crickets far below, a little wind.
t=T(13); x=band(N(t),80,360)*.7+band(np.sin(2*np.pi*3700*t)*(np.sin(2*np.pi*17*t)>.2)*(np.sin(2*np.pi*.62*t)>.1),3000,4600)*.16+band(np.sin(2*np.pi*3150*t)*(np.sin(2*np.pi*13*t)>.4)*(np.sin(2*np.pi*.41*t+2)>.35),2500,3900)*.12; save('night',loop(x,1),.17,.001)
def motor(s,f): t=T(s); return t,sum(a*np.sin(2*np.pi*k*f*t+k) for k,a in ((1,1),(2,.7),(3,.4),(5,.2)))*(.8+.2*np.sin(2*np.pi*f/3*t))+band(N(t),200,1200)*.3
t,x=motor(3.6,60); save('drive',loop(band(x,40,900),.6),.34,.001); t=T(3); x=(np.sin(2*np.pi*620*t)+.3*np.sin(2*np.pi*1240*t))*(np.sin(2*np.pi*1.0*t)>.3); save('reverse',loop(band(x,300,1500)+band(motor(3,45)[1],40,600)*.6,.0+1/R*8),.14,.001)
t=T(2.4); save('pass',band(N(t),90,700)*np.exp(-((t-1.1)/.45)**2)+.8*np.sin(2*np.pi*(70-8*t)*t)*np.exp(-((t-1.1)/.5)**2),.42,.2)
