# python3 sound-make.py : computes every sound. The click must be the clearest of all.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(811); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]/np.abs(x).max()*peak; w=wave.open(f'{out}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R//slow); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=True):
    i=int(at*R)+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: i=i[i<len(x)]; x[i]+=y[:len(i)]*v
def note(n,s,d,g=((1,1),(2,.3),(3,.12))): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.5)) for h,v in g)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def reed(n,s,b=.7): t=T(s); ph=2*np.pi*hz(n)*t+.12*np.sin(2*np.pi*5*t); return sum(np.sin(ph*k)*b**k for k in range(1,9))*np.minimum(1,t/.03)*np.minimum(1,(s-t)/.05)
def knock(f,d,s=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-.2*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
z=lambda s:np.zeros(int(round(R*s)))
# Things.
import sys
def whis(n,s): # a round human whistle with a little slide into the note
    t=T(s); f=hz(n)*(1-.05*np.exp(-t/.02))*(1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t/.15)); ph=2*np.pi*np.cumsum(f)/R; return (np.sin(ph)+.05*np.sin(2*ph)+.03*band(N(s),1500,5000))*np.minimum(1,t/.02)*np.minimum(1,(s-t)/.04)
# The click: two hard metal snaps, close together.
x=z(.16); add(x,tick(2200,9000,.004,.05),.0,1,False); add(x,knock(2600,.012,.06),0,.8,False); add(x,tick(1800,8000,.005,.05),.055,.8,False); add(x,knock(2100,.014,.06),.055,.7,False); save('click',x,.85,.03)
save('throw',band(N(.25),600,2400)*np.sin(np.pi*T(.25)/.25)**2,.3)
x=z(.3); [add(x,tick(900,5200,.016,.06),a,v,False) for a,v in((0,1),(.09,.8),(.17,.6))]; save('crunch',x,.5)
x=z(.5); add(x,note(76,.3,.12),0,1,False); add(x,note(83,.35,.18),.09,1,False); save('yes',x,.45)
save('so',note(76,.3,.12),.4)
t=T(.4); save('huh',np.sin(2*np.pi*np.cumsum(300+160*np.sin(np.pi*t/.4))/R)*np.sin(np.pi*t/.4),.4)
save('act',band(N(.18),200,900)*np.exp(-T(.18)/.05)+.4*knock(190,.05,.18),.4)
x=z(.6); add(x,band(N(.25),500,2200)*np.linspace(0,1,int(round(R*.25)))**2,0,.5,False); add(x,band(N(.25),900,7000)*np.exp(-T(.25)/.05),.28,1,False); save('o0',x,.5)
x=z(.6); [add(x,tick(700,3200,.02,.06),i*.09,.8,False) for i in range(6)]; save('o1',x,.4)
t=T(.9); f=np.interp(t,[0,.3,.9],[260,420,170]); save('o2',np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/R))*np.sin(np.pi*t/.9)**1.5,.35,slow=2)
t=T(.6); save('o3',band(N(.6),300,2600)*(.5+.5*np.sin(2*np.pi*13*t))*np.sin(np.pi*t/.6),.4)
x=z(1.4); [add(x,knock(150,.04,.12)+.4*tick(400,1500,.02,.12),i*.17,1-.09*i,False) for i in range(8)]; save('steps',x,.45,slow=2)
save('tick',knock(1500,.01,.06),.4); save('sand',band(N(1),1500,6000)*np.exp(-T(1)/.35),.4)
def claps(s,n,seed): 
    q=np.random.default_rng(seed); x=z(s)
    for a in np.sort(q.random(n))*(s-.1): add(x,tick(700+600*q.random(),2600+1800*q.random(),.013,.07),a,(.4+.6*q.random())*min(1,a/.15+.3)*min(1,(s-a)/.8),False)
    return x
save('clap',claps(2.4,150,3),.6)
x=claps(1.6,40,5)*.35; [add(x,note(n,.9,.4),a,.7,False) for n,a in((72,0),(76,.1),(79,.2),(84,.32))]; save('cheer',x,.55)
x=z(1.4); [add(x,note(n,1.2,.6),i*.08,.6,False) for i,n in enumerate((60,64,67,72,76))]; save('glow',x,.4,slow=2)
x=z(1.6); [add(x,note(79,1.2,.7,((1,1),(2.7,.5),(5.1,.25))),a,1,False) for a in(0,.3)]; save('bell',x,.5)
x=z(.5); add(x,note(79,.3,.1),0,1,False); add(x,note(86,.4,.2),.1,1,False); save('buy',x,.45)
save('wheel',tick(1200,4500,.01,.07),.4); save('tap',knock(520,.03,.12),.5); save('move',knock(780,.018,.07),.4); save('nope',knock(170,.07,.22),.5)
# Loops: a slow plucked round for the yard, the same for the market with more people in it.
def pluck(n,s=.9): return note(n,s,.32,((1,1),(2,.45),(3,.22),(4,.1)))
B=.42; x=z(B*32); ch=((60,64,67),(57,60,64),(65,69,72),(55,59,62)); mel=(76,0,79,0,81,79,76,0,72,0,76,0,74,0,0,0,77,0,81,0,84,81,77,0,79,0,74,0,72,0,0,0)
for i in range(32):
    c=ch[i//8]
    if i%4==0: add(x,pluck(c[0]-12,1.4),i*B,.8)
    elif i%2==0: add(x,pluck(c[1]),i*B,.4); add(x,pluck(c[2]),i*B+.02,.4)
    if mel[i]: add(x,pluck(mel[i],1.1),i*B,.5)
yard=x; save('amb-yard',x,.4,loop=True,slow=2)
y=z(B*16)
for i in range(16):
    c=ch[(0,2,3,0)[i//4]]; add(y,pluck(c[0]-12) if i%2==0 else pluck(c[1]),i*B,.7); add(y,pluck((79,76,81,79,84,81,79,76,79,83,86,83,84,0,72,0)[i]) if (79,76,81,79,84,81,79,76,79,83,86,83,84,0,72,0)[i] else z(.1),i*B,.5); add(y,tick(2500,7000,.02,.08),i*B+B/2,.25)
save('amb-fair',y+.03*band(N(B*16),300,900)/.3,.4,loop=True,slow=2)
x=z(3.6); [add(x,note(43,3,1.1,((1,1),(1.52,.7),(2.3,.6),(3.1,.4))),a,v) for a,v in((0,1),(1.2,.6),(2.4,.8))]; save('amb-gong',x,.4,loop=True,slow=2)
x=z(2); [add(x,tick(2500,9000,.012,.09),a) for a in(0,.18,.7,.88,1.4,1.58)]; save('amb-snip',x,.3,loop=True)
s=4; n=band(N(s),200,1600); k=int(.5*R); t=T(s); n[:k]=n[:k]*np.linspace(0,1,k)+n[-k:]*np.linspace(1,0,k); m=n[:int(s*R)-k]; q=np.arange(len(m))/len(m); save('amb-water',m*(.55+.45*np.sin(2*np.pi*2*q)),.35,loop=True,slow=2)
# One whistled tune in eight parts; every animal has one, longer with every trick.
P=.2; tune=[((67,1),(72,1),(76,1),(74,1),(72,2)),((69,1),(72,1),(77,1),(76,1),(74,2)),((67,1),(71,1),(74,1),(77,1),(76,2)),((76,1),(79,1),(84,1),(83,1),(79,2)),((81,1),(79,1),(77,1),(76,1),(74,2)),((72,1),(74,1),(76,1),(77,1),(79,2)),((84,1),(83,1),(81,1),(79,1),(77,2)),((76,1),(79,1),(74,1),(71,1),(72,3))]
for i,ph in enumerate(tune):
    for k,cut in enumerate((2,3,5)):
        part=ph[:cut]; x=z(sum(d for _,d in part)*P+.45); a=0
        for j,(n,d) in enumerate(part): L=(d+(1.2 if j==len(part)-1 else 0))*P; add(x,whis(n+12,L),a,1,False); a+=d*P
        save(f'w{i}-{k}',x,.42)
