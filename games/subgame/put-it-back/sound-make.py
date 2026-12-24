# python3 sound-make.py : computes the sounds of the night. The band is five players in C over the same four bars (C A7 Dm G7);
# each comes in when enough has been given back, so all five loops have exactly the same length.
import numpy as np, wave, os
R=18000; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(8); T=lambda s:np.arange(int(R*s))/R; hz=lambda n:440*2**((n-69)/12)
def write(n,x):
    w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
def save(n,x,peak,fade=.03):
    k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k); write(n,x/np.abs(x).max()*peak)
def band(x,lo,hi):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4); return np.fft.irfft(f,len(x))
def hall(x,s=.7,wet=.15,loop=False):
    n=int(R*s); ir=rng.normal(size=n)*np.exp(-np.arange(n)/R/(s/5)); ir=band(ir,200,4000); ir/=np.sqrt((ir**2).sum())
    if loop: k=np.zeros(len(x)); k[:n]=ir; return x+wet*np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(k),len(x))
    L=len(x)+n; return np.concatenate([x,np.zeros(n)])+wet*np.fft.irfft(np.fft.rfft(x,L)*np.fft.rfft(ir,L),L)
def tone(f,parts,d,s,a=.003,click=.1):
    t=T(s); x=sum(g*np.sin(2*np.pi*f*q*t)*np.exp(-t/(d*k)) for q,g,k in parts if f*q<R*.45); x*=1-np.exp(-t/a); return x+band(rng.normal(size=len(t)),900,5000)*np.exp(-t/.004)*click
SMALL=[(1,1,1),(2,.28,.5),(3.01,.12,.3),(5.4,.06,.12)]; VIBE=[(1,1,1),(4,.22,.25),(9.9,.04,.06)]; BASS=[(1,1,1),(2,.5,.6),(3,.2,.4),(4,.08,.25)]
# ───────── the band: 4 bars, 120 to the minute, a light swing
B=.5; N=int(R*16*B); swing=lambda b:(int(b)+(b%1)*(4/3 if b%1<=.5 else 1))*B if b%1==.5 else b*B
def part(notes,make):
    x=np.zeros(N)
    for b,n,l,v in notes:
        y=make(n,l)*v; i=(int(swing(b)*R)+np.arange(len(y)))%N; np.add.at(x,i,y)
    return x
walk=[48,52,55,57, 57,55,52,49, 50,53,57,53, 55,53,50,47]
bass=part([(b,n-12,1,1 if b%4 else 1.15) for b,n in enumerate(walk)]+[(7.5,45,.5,.5),(15.5,43,.5,.5)],lambda n,l:tone(hz(n),BASS,.32,1.0,.006,.12))
write('band0',hall(bass,.4,.08,True)/np.abs(bass).max()*.7)
def brush(n,l): t=T(.16); return band(rng.normal(size=len(t)),2500 if n else 500,8000 if n else 3500)*np.exp(-t/(.03 if n else .05))*(1-np.exp(-t/.004))
d=part([(b,1,0,.5) for b in range(16)]+[(b+.5,1,0,.32) for b in range(1,16,2)]+[(b,0,0,1) for b in range(1,16,2)],brush); write('band1',hall(d,.3,.1,True)/np.abs(d).max()*.5)
CH=[(60,64,67,69),(61,64,67,70),(60,62,65,69),(59,62,65,67)]
def reed(n,l): t=T(.24); x=sum(np.sin(2*np.pi*hz(n)*h*t)*g for h,g in ((1,1),(3,.42),(5,.2),(7,.06))); return x*np.minimum(1,t/.012)*np.minimum(1,(.24-t)/.06)
c=part([(k*4+b,n,0,.8) for k,ch in enumerate(CH) for b in (1.5,3) for n in ch[1:]],reed); write('band2',hall(c,.6,.14,True)/np.abs(c).max()*.55)
v=part([(k*4+b,CH[k][i%4]+12,0,g) for k in range(4) for i,(b,g) in enumerate([(0,.9),(.5,.5),(1,.6),(2,.8),(2.5,.45),(3.5,.6)])],lambda n,l:tone(hz(n),VIBE,.45,1.6,.002,.03)); write('band3',hall(v,.9,.18,True)/np.abs(v).max()*.5)
def whistle(n,l):
    s=l*B; t=T(s+.05); f=hz(n)*(1+.008*np.sin(2*np.pi*5.4*t)*np.minimum(1,t/.25)); f*=2**(-np.exp(-t/.025)*1.2/12); x=np.sin(2*np.pi*np.cumsum(f)/R)+.08*np.sin(4*np.pi*np.cumsum(f)/R); return (x+band(rng.normal(size=len(t)),1500,4500)*.05)*np.minimum(1,t/.03)*np.minimum(1,(s+.05-t)/.07)
m=part([(0,79,1,.9),(1,76,.5,.7),(1.5,79,1,.9),(3,81,.8,.8),(4,82,1.4,.9),(5.5,79,.5,.6),(6,76,1.6,.8),(8,77,1,.9),(9,81,.5,.7),(9.5,77,1,.9),(11,74,.8,.7),(12,79,.5,.9),(12.5,77,.5,.7),(13,74,.5,.7),(13.5,71,.5,.7),(14,74,1.2,.8)],whistle); write('band4',hall(m,1,.22,True)/np.abs(m).max()*.5)
# ───────── feet, hands, things
def wood(fr,d,p,n,s=.18,nz=1):
    t=T(s); x=np.sin(2*np.pi*fr*t)*np.exp(-t/d)+.4*np.sin(2*np.pi*fr*2.3*t)*np.exp(-t/d*2)+nz*band(rng.normal(size=len(t)),200,1600)*np.exp(-t/.007); x[:16]*=np.linspace(0,1,16); save(n,x,p)
wood(330,.03,.45,'tap'); wood(520,.014,.3,'move',.1); wood(105,.035,.5,'step',.16,.6); wood(70,.09,.8,'land',.4,1); wood(170,.05,.4,'down',.25,.8)
t=T(.18); save('hop',np.sin(2*np.pi*np.cumsum(180+240*t/.18)/R)*np.exp(-t/.07)*(1-np.exp(-t/.008)),.35)
t=T(.3); save('nope',np.concatenate([np.sin(2*np.pi*220*t)*np.exp(-t/.035),np.sin(2*np.pi*185*t)*np.exp(-t/.05)]),.35)
save('home',hall(tone(hz(72),SMALL,.22,.8)+.5*tone(hz(60),BASS,.12,.8),.7,.2),.6,.2)
def run(n,notes,gap,parts,d,p,wet=.18):
    x=np.zeros(int(R*(len(notes)*gap+d*4)))
    for i,q in enumerate(notes):
        y=tone(hz(q),parts,d,d*4,click=.05); a=int(i*gap*R); k=min(len(y),len(x)-a); x[a:a+k]+=y[:k]
    save(n,hall(x,.8,wet),p,.2)
run('free',[72,76,79,84],.07,VIBE,.25,.5); run('morning',[60,64,67,72,76,79],.15,VIBE,.6,.55,.25); run('coin',[88,93],.05,SMALL,.06,.25); run('learn',[67,72,76,79],.08,SMALL,.2,.45); run('ring',[91,86]*7,.055,SMALL,.05,.5)
run('chime',[86,91,88,93],.1,VIBE,.35,.45,.25); run('strike',[43],.1,[(1,1,1),(1.2,.2,.6),(2.01,.5,.6),(3,.22,.35)],1.1,.7,.3); run('lamp',[84],.05,SMALL,.05,.35)
def noise(n,s,lo,hi,env,p): t=T(s); save(n,band(rng.normal(size=len(t)),lo,hi)*env(t),p)
noise('rustle',.22,1200,5000,lambda t:np.exp(-((t-.05)/.03)**2)+.7*np.exp(-((t-.14)/.035)**2),.3); noise('pick',.16,500,3000,lambda t:np.exp(-((t-.05)/.035)**2),.35); noise('wind',2.4,150,700,lambda t:np.sin(np.pi*t/2.4)**2*(.7+.3*np.sin(t*5)),.35)
noise('slide',.9,700,2800,lambda t:np.minimum(1,t/.08)*np.exp(-t/.5),.35); noise('snore',1.5,110,600,lambda t:np.sin(np.pi*np.minimum(1,t/1.3))**2*(.35+.65*np.abs(np.sin(2*np.pi*21*t))),.4)
t=T(2.6); save('lift',(np.sin(2*np.pi*62*t)+.5*np.sin(2*np.pi*124*t)+.25*np.sin(2*np.pi*187*t)+band(rng.normal(size=len(t)),200,900)*.25)*np.minimum(1,t/.4)*np.minimum(1,(2.6-t)/.5),.4)
def voice(f,forms,s,env,p,n):
    t=T(s); ph=2*np.pi*np.cumsum(f(t))/R; x=sum(np.sin(ph*h)/h for h in range(1,24)); y=sum(band(x,c*.82,c*1.18)*g for c,g in forms); save(n,(y+.06*x)*env(t),p,.04)
voice(lambda t:118-18*t+6*np.sin(9*t),[(420,1),(900,.5)],.75,lambda t:np.sin(np.pi*t/.75)**1.2*(.7+.3*np.sin(2*np.pi*4*t)),.4,'mumble')
voice(lambda t:150+190*np.minimum(1,t/.18),[(560,1),(1100,.7)],.42,lambda t:np.minimum(1,t/.02)*np.exp(-t/.2),.5,'sit')
voice(lambda t:330*np.exp(-t/.25)+130,[(620,1),(1250,.8),(2300,.3)],.24,lambda t:np.minimum(1,t/.008)*np.exp(-t/.07),.6,'bark')
voice(lambda t:560+170*np.sin(np.pi*np.minimum(1,t/.65)),[(900,1),(1900,.8),(2900,.3)],.7,lambda t:np.sin(np.pi*t/.7)**.8,.4,'meow')
def crow(t): return np.where(t<.16,620,np.where(t<.32,760,np.where(t<.95,900+60*np.sin(20*t),900-520*(t-.95))))
voice(crow,[(1100,1),(2100,.9),(3200,.4)],1.5,lambda t:np.where((t>.13)&(t<.17)|(t>.29)&(t<.34),.15,1)*np.minimum(1,t/.02)*np.minimum(1,(1.5-t)/.4),.5,'rooster')
x=np.zeros(int(R*.9))
for i in range(7): y=tone(rng.uniform(300,620),[(1,1,1),(2.3,.5,.5)],.03,.2,.001,.5); a=int((i*.075+rng.uniform(0,.03))*R); x[a:a+len(y)]+=y*(1-i*.09)
save('clatter',hall(x,.4,.15),.6)
x=np.zeros(int(R*1))
for i in range(16): y=tone(rng.uniform(1800,5200),[(1,1,1),(1.7,.5,.6)],rng.uniform(.03,.12),.4,.0005,.6); a=int(rng.exponential(.09)*R); a=min(a,int(R*.55)); x[a:a+len(y)]+=y*rng.uniform(.3,1)
save('smash',hall(x,.5,.12),.5)
t=T(.5); save('chirp',np.sin(2*np.pi*np.cumsum(3300+900*np.sin(2*np.pi*12*t))/R)*np.maximum(0,np.sin(2*np.pi*6*t))*np.exp(-t/.3),.3)
wood(130,.06,.5,'door',.35,.8); wood(210,.05,.6,'stamp',.22,1.2)
t=T(.55); save('caught',(np.sin(2*np.pi*hz(63)*t)+np.sin(2*np.pi*hz(66)*t)+.7*np.sin(2*np.pi*hz(69)*t)+.3*np.sin(2*np.pi*hz(75)*t))*np.exp(-t/.16)*(1-np.exp(-t/.004)),.45)
x=np.zeros(int(R*.3))
for a,f in ((0,2600),(.13,1900)): t=T(.05); i=int(a*R); x[i:i+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t/.006)+band(rng.normal(size=len(t)),2000,7000)*np.exp(-t/.008)
save('photo',x,.4)
