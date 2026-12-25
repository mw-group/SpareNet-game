# python3 sound-make.py : computes every sound of the quilt: thread, needle, cloth, and four small waltzes and marches.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(808); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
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
SOFT=((1,1),(2,.18),(3,.05))
def whis(n,s,bend=.05,v=5.5):
    t=T(s); f=hz(n)*(1-bend*np.exp(-t/.035))*(1+.006*np.sin(2*np.pi*v*t)); ph=2*np.pi*np.cumsum(f)/R; return (np.sin(ph)+.12*np.sin(2*ph))*np.minimum(1,t/.018)*np.exp(-t/(s*.42))*np.minimum(1,(s-t)/.04)
def puff(lo,hi,s,p=1): t=T(s); return band(N(s),lo,hi)*np.sin(np.pi*(t/s)**p)**2
def soft(x): n=int(.4*R); y=x[:-n].copy(); y[:n]=y[:n]*np.linspace(0,1,n)**.5+x[-n:]*np.linspace(1,0,n)**.5; return y
z=lambda s:np.zeros(int(round(R*s)))
def puff(lo,hi,s,p=1): t=T(s); return band(N(s),lo,hi)*np.sin(np.pi*(t/s)**p)**2
def soft(x): n=int(.4*R); y=x[:-n].copy(); y[:n]=y[:n]*np.linspace(0,1,n)**.5+x[-n:]*np.linspace(1,0,n)**.5; return y
SOFT=((1,1),(2,.18),(3,.05)); FELT=((1,1),(2,.32),(3,.1),(4,.04))
def slide(a,b,s,d=.12): t=T(s); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/s))/R)*np.exp(-t/d)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def pluck(n,s=.6,b=.5):  # a stretched thread, plucked
    p=R/hz(n); L=int(p); x=band(N(L/R+.001)[:L],100,5000); y=np.zeros(int(round(R*s))); y[:L]=x
    for i in range(L,len(y)): y[i]+=.994*(b*y[i-L]+(1-b)*y[i-L-1])
    return y*np.minimum(1,(T(s)[::-1])/.03)
def stitch(s=.05): return tick(1400,5200,.008,s)+.5*knock(520,.01,s)
def seq(s,l,v=.8,g=SOFT,d=.4,L=.9):
    x=z(s)
    for at,n in l: add(x,note(n,L,d,g),at,v,False)
    return x
# The loop: a small snap, then the pull, then as many stitches as there are creatures, each time one note higher.
x=z(.4); add(x,pluck(74,.35),0,1,False); add(x,tick(1500,5000),0,.4,False); save('close',x,.4)
t=T(.5); x=band(N(.5),500,2600)*(.3+t/.5)*(.6+.4*np.sin(2*np.pi*34*t))+.35*np.sin(2*np.pi*np.cumsum(220+260*t/.5)/R)*np.minimum(1,t/.05); save('pull',x,.24,fade=.06)
P=(72,76,79,84,88)
for k in range(5):
    x=z(1.1)
    for i in range(k+1): add(x,stitch(),i*.07,.6,False); add(x,note(P[i],.7,.3,FELT),i*.07,.8,False)
    save(f'sew{k+1}',x,.42+.03*k)
save('good',seq(1.3,((0,76),(.1,79),(.2,84),(.32,88))),.4); save('more',seq(.6,((0,79),(.08,83)),d=.2,L=.5),.3)
x=z(.45); add(x,tick(2600,7000,.012),0,1,False); add(x,tick(2200,6500,.014),.06,1,False); add(x,slide(520,240,.25,.08),.07,.35,False); save('cut',x,.38)
x=z(.35); add(x,puff(300,1400,.2),0,1,False); add(x,note(67,.3,.1,SOFT),.03,.5,False); save('wax',x,.28)
x=z(.7); add(x,pluck(69,.4),0,.7,False); add(x,pluck(76,.5),.09,1,False); save('join',x,.36)
x=z(.42)
for i in range(4): add(x,knock(300-30*i,.02,.08),i*.075,1-.15*i,False)
add(x,puff(200,900,.36),0,.8,False); save('roll',x,.3)
x=z(.5); add(x,knock(190,.06,.25),0,1,False); add(x,slide(420,230,.35,.12),.03,.5,False); add(x,puff(500,2500,.3),.04,.3,False); save('ouch',x,.45)
save('bump',knock(260,.03,.14),.28)
x=z(.8); add(x,pluck(57,.7,.6),0,1,False); add(x,slide(330,210,.5,.2),.05,.3,False); save('slack',x,.32)
x=z(.6)
for h in (2100,3170,4400): add(x,np.sin(2*np.pi*h*T(.5))*np.exp(-T(.5)/.1),0,.4,False)
add(x,knock(700,.01,.06),0,.8,False); save('thimble',x,.34)
x=z(.45); add(x,puff(300,1500,.25),0,1,False); add(x,slide(260,520,.25,.12),.05,.6,False); save('come',x,.26)
save('wave',seq(1.5,((0,60),(.16,67),(.32,72)),g=FELT,d=.45,L=1.1),.38); save('waved',seq(1.3,((0,72),(.1,76),(.2,79)),g=FELT),.36)
x=z(.25); add(x,note(91,.2,.05,SOFT),0,1,False); add(x,puff(1500,5000,.05),0,.3,False); save('coin',x,.22)
save('bounce',slide(180,620,.32,.16),.3)
x=z(.16); add(x,tick(1800,5200,.01),0,1,False); add(x,knock(880,.012,.08),.01,.7,False); save('tooth',x,.3)
save('steam',puff(900,5200,.8,.5),.24); x=z(.8)
for i in range(9): add(x,slide(240+40*(i%4),420+50*(i%3),.09,.05),i*.08,.6+.04*i,False)
save('boil',x,.32)
save('wake',slide(280,700,.4,.2)+.2*band(N(.4),400,1600),.32); save('steal',slide(700,980,.22,.1)+.4*tick(800,3000,.02,.22),.28); save('shoo',puff(500,2600,.4,.6),.3)
x=z(.4)
for i in range(4): add(x,tick(900,3200,.01),i*.09,1,False)
save('nibble',x,.26); save('puff',puff(250,1200,.5,.5),.3)
x=z(1.6); t=T(1.5); add(x,np.sin(2*np.pi*np.cumsum(90+110*np.sin(np.pi*t/3)**2)/R)*np.sin(np.pi*t/1.5),0,.8,False); add(x,puff(200,900,1.5),0,1,False); save('rise',x,.42)
x=z(1.2); add(x,slide(200,80,1,.5),0,1,False); add(x,puff(160,800,1.1,.6),0,1,False); save('dive',x,.4)
save('half',seq(1.4,((0,67),(.12,71),(.24,74),(.4,79)),g=FELT),.4); save('late',seq(1.2,((0,69),(.22,64)),g=FELT,d=.35),.3)
x=z(.5); add(x,stitch(),0,.8,False); add(x,note(79,.4,.15,SOFT),.02,.8,False); save('hemmed',x,.3)
save('ring',seq(1.4,((0,84),(.09,79),(.18,88)),d=.3),.36)
x=z(.8); add(x,pluck(62,.5),0,1,False); add(x,pluck(57,.6),.16,1,False); save('otherway',x,.34)
save('fold',puff(150,900,1.1)+.4*slide(150,240,1.1,.6),.36)
x=seq(2.8,((0,72),(.16,76),(.32,79),(.48,84),(.8,81),(.96,84),(1.12,88),(1.44,91)),g=FELT,d=.6,L=1.3)
for at,n in ((0,48),(.8,53),(1.44,60)): add(x,note(n,1.3,.8,SOFT),at,.7,False)
save('won',x,.5,fade=.3)
x=seq(1.9,((0,67),(.28,64),(.56,60)),g=FELT,d=.6,L=1.2); save('lost',x,.34,fade=.3)
x=z(1); add(x,knock(420,.02,.1),0,.8,False); add(x,note(79,.7,.25,FELT),.08,1,False); add(x,note(84,.7,.25,FELT),.2,1,False); save('buy',x,.36)
save('tap',knock(520,.016,.08)+.25*tick(900,2800,.006,.08),.3); save('move',tick(700,2600,.01,.05)+.4*knock(700,.01,.05),.18)
x=z(.3); add(x,knock(240,.04,.14),0,1,False); add(x,knock(210,.05,.16),.12,1,False); save('nope',x,.3)
x=z(.5)
for i in range(7): add(x,tick(700,2400,.012),i*.06,.5+.07*i,False)
add(x,note(76,.3,.12,SOFT),.2,.4,False); save('reel',x,.26)
x=z(1)
for i in range(8): add(x,stitch(),i*.09,.8,False)
add(x,note(84,.5,.3,FELT),.5,.4,False); save('seam',x,.32)
# Behind the sewing: the tread of a sewing machine far off and four tunes, one for each piece of the quilt; hems are in three, wool in slow four.
def bed(name,bar,beats,chords,tune,v=.3,tread=.13,g=FELT,d=.5):
    s=bar*len(chords); x=z(s); q=bar/beats
    for b,(root,*c) in enumerate(chords):
        add(x,note(root,min(s,bar*1.3),.9,SOFT),b*bar,.62)
        for k in range(1,beats): add(x,note(c[(k-1)%len(c)],q*1.6,.35,SOFT),b*bar+k*q,.24)
        for k in range(beats): add(x,knock(170,.02,.09),b*bar+k*q,tread); add(x,tick(900,2600,.008),b*bar+(k+.5)*q,tread*.45)
    for at,n in tune: add(x,note(n,1.3,d,g),at*q,.42); add(x,pluck(n,.5),at*q,.1)
    save(name,x,v,loop=True,slow=2)
bed('bed1',1.8,3,((48,60,64),(53,60,65),(55,59,65),(48,60,64)),((0,76),(2,79),(3,81),(5,77),(6,74),(8,71),(9,72)))
bed('bed2',2,4,((45,57,60,64),(50,57,62,65),(43,55,59,62),(48,55,60,64)),((0,72),(1.5,76),(3,74),(4,77),(6,74),(8,71),(9.5,74),(11,79),(12,76)))
bed('bed3',2.4,4,((41,53,57,60),(48,55,60,64),(46,53,58,62),(41,53,57,60)),((0,69),(2,72),(4,67),(7,69),(8,70),(10,65),(12,65)),tread=.08,d=.8)
bed('bed4',1.4,4,((43,55,59,62),(40,55,59,64),(48,55,60,64),(50,57,60,66),(43,55,59,62),(48,55,60,64)),((0,79),(1,78),(2,74),(4,76),(6,71),(8,72),(9,74),(10,76),(12,78),(14,81),(16,79),(20,76),(22,72)),tread=.18,d=.3)
bed('big',1.5,4,((38,50,53,57),(38,50,55,58),(36,48,52,55),(41,53,57,60)),((0,74),(1.5,77),(3,74),(4,79),(6,77),(8,76),(10,72),(12,69),(14,72)),tread=.3,d=.4)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB', len(os.listdir(out)))
