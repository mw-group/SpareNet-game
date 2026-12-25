# python3 sound-make.py : computes every sound of the houses: door, wall, men, water, and four quick dances for accordion and clapping hands.
import numpy as np, wave, os
R=22050; out=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(810); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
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
def whis(n,s,bend=.05,v=5.5):
    t=T(s); f=hz(n)*(1-bend*np.exp(-t/.035))*(1+.006*np.sin(2*np.pi*v*t)); ph=2*np.pi*np.cumsum(f)/R; return (np.sin(ph)+.12*np.sin(2*ph))*np.minimum(1,t/.018)*np.exp(-t/(s*.42))*np.minimum(1,(s-t)/.04)
def puff(lo,hi,s,p=1): t=T(s); return band(N(s),lo,hi)*np.sin(np.pi*(t/s)**p)**2
def soft(x): n=int(.4*R); y=x[:-n].copy(); y[:n]=y[:n]*np.linspace(0,1,n)**.5+x[-n:]*np.linspace(1,0,n)**.5; return y
z=lambda s:np.zeros(int(round(R*s)))
SOFT=((1,1),(2,.18),(3,.05)); FELT=((1,1),(2,.32),(3,.1),(4,.04))
def slide(a,b,s,d=.12): t=T(s); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/s))/R)*np.exp(-t/d)*np.minimum(1,t/.004)*np.minimum(1,(s-t)/.02)
def seq(s,l,v=.8,g=SOFT,d=.4,L=.9):
    x=z(s)
    for at,n in l: add(x,note(n,L,d,g),at,v,False)
    return x
def thud(f,s=.4,d=.09): return knock(f,d,s)+.5*band(N(s),60,900)*np.exp(-T(s)/.03)
def clap(): t=T(.16); e=sum(np.where(t>q,np.exp(-(t-q)/.012),0) for q in (0,.011,.021)); return band(N(.16),700,3600)*(e+.35*np.exp(-t/.05))
def mix(s,*parts):
    x=z(s)
    for at,y,v in parts: add(x,y,at,v,False)
    return x
# The two sounds the whole game beats on: the door comes out of the wall, somebody meets the wall.
save('clack',mix(.3,(0,tick(1200,5200,.012),1),(.012,knock(900,.018,.12),.8),(.03,knock(420,.03,.16),.6)),.5)
save('slam',mix(.6,(0,thud(84,.55,.13),1),(.004,clap(),.35),(.05,slide(190,90,.4,.14),.4)),.62)
save('put',mix(.3,(0,knock(330,.03,.16),1),(.07,knock(250,.04,.18),.8)),.34); save('open',mix(.5,(0,slide(300,430,.3,.2)*(.6+.4*np.sin(2*np.pi*46*T(.3))),.5),(0,tick(1600,4600,.01),.6),(.06,puff(300,1500,.3),.5)),.26)
save('pass',puff(500,2600,.24,.7),.2); save('jump',slide(260,430,.18,.08),.2); save('land',thud(150,.2,.04),.24); save('step',mix(.08,(0,knock(210,.014,.08),1),(0,tick(700,2200,.006),.3)),.14)
save('shove',mix(.34,(0,puff(300,1800,.2,.5),1),(.06,knock(300,.03,.18),.7)),.36); save('hit',mix(.6,(0,thud(140,.3,.06),1),(.04,slide(300,760,.5,.22),.4)),.42); save('block',mix(.3,(0,knock(340,.04,.2),1),(0,tick(900,3000),.5)),.36)
save('caught',seq(1.1,((0,67),(.14,63),(.28,60)),g=FELT,d=.3,L=.7),.34); save('again',mix(.9,(0,puff(200,900,.5),.7),(.25,note(60,.5,.2,FELT),1),(.4,note(67,.5,.25,FELT),1)),.3)
save('rattle',mix(.62,*[(i*.1,mix(.1,(0,tick(1100,4200,.012),1),(.02,knock(480,.014,.07),.5)),.6+.08*i) for i in range(6)]),.24); save('out',mix(.4,(0,knock(280,.03,.15),1),(.08,slide(200,330,.2,.08),.7)),.3)
t=T(.7); save('whistle',np.sin(2*np.pi*np.cumsum(2050+130*np.sin(2*np.pi*22*t))/R)*np.minimum(1,t/.02)*np.minimum(1,(.7-t)/.05),.16)
save('stuck',mix(.7,(0,slide(240,120,.3,.14),.8),(.12,thud(120,.3,.07),1),(.3,slide(420,520,.25,.1),.4)),.42); save('gone',mix(.4,(0,puff(300,1300,.2),.6),(.14,knock(260,.03,.14),1)),.2)
save('brick',mix(.5,*[(i*.12,mix(.12,(0,knock(560,.012,.08),1),(.02,tick(1200,4200,.02,.1),.6)),1-.1*i) for i in range(4)]),.24); save('bricked',mix(.4,(0,thud(110,.35,.08),1),(0,tick(800,3000,.02),.6)),.34)
save('edge',seq(1.4,((0,74),(.16,75),(.32,74)),g=((1,1),(2.4,.3),(3,.1)),d=.5,L=.9),.24); save('lord',mix(1,(0,reed(43,.8),.3),(0,thud(90,.4,.1),1)),.42); save('home',mix(.9,(0,thud(95,.4,.1),1),(.1,slide(620,180,.5,.25),.5)),.44)
save('wash',mix(1.5,(0,puff(180,1700,1.4,.45),1),(.1,puff(900,4200,1,.5),.3)),.42); save('cool',mix(1.1,(0,puff(1800,6200,.8,.5),.6),(.1,note(91,.6,.3,SOFT),.5),(.22,note(96,.6,.3,SOFT),.4)),.24); save('steam',puff(1100,6000,.7,.4),.22); save('burn',mix(.6,(0,puff(1500,6000,.4,.3),.7),(0,slide(420,700,.25,.1),.6)),.32)
save('throw',puff(500,2200,.25,.6),.2); save('ball',knock(330,.03,.12),.18); save('bat',mix(.35,(0,knock(520,.03,.16),1),(0,clap(),.6)),.38); save('bonk',mix(.4,(0,knock(390,.05,.25),1),(.08,slide(500,320,.2,.08),.4)),.34)
save('goal',seq(1,((0,79),(.09,84)),d=.3,L=.8),.34); save('friend',seq(1.7,((0,67),(.12,72),(.24,76),(.36,79),(.5,84)),g=FELT,d=.45,L=1.1),.44); t=T(.5); save('cat',reed(76,.5,.45)*np.interp(t,[0,.12,.3,.5],[.2,1,.7,0]),.16)
save('quiet',mix(1.5,(0,note(83,1,.4,SOFT),.8),(.15,note(88,1,.45,SOFT),.8),(.36,note(91,1,.5,SOFT),.7)),.3); save('stamp',mix(.3,(0,thud(170,.25,.05),1),(0,tick(700,2600,.01),.5)),.42)
save('turn',mix(1.1,*[(i*.12,mix(.14,(0,knock(300-12*i,.02,.1),1),(0,tick(900,2600,.01),.7)),.8) for i in range(8)],(0,puff(90,420,1.05),.8)),.3); save('dark',mix(.9,(0,knock(620,.012,.08),1),(.04,slide(330,120,.7,.4),.5)),.34); save('fake',mix(.7,(0,thud(130,.3,.06),1),(.1,puff(400,2600,.4,.5),.7),(.28,thud(180,.25,.05),.7)),.42)
save('stolen',seq(1.3,((0,64),(.12,63),(.24,62),(.4,57)),g=FELT,d=.3),.36); save('trip',mix(.6,(0,slide(500,220,.3,.12),.7),(.2,thud(150,.3,.06),1)),.36); save('back',seq(1.3,((0,72),(.1,76),(.2,79),(.34,84)),g=FELT,d=.35),.4)
save('nope',mix(.3,(0,knock(240,.04,.14),1),(.12,knock(210,.05,.16),1)),.3); save('buy',mix(1,(0,knock(420,.02,.1),.8),(.06,tick(1500,4500),.6),(.08,note(79,.7,.25,FELT),1),(.2,note(84,.7,.25,FELT),1)),.36); save('tap',knock(520,.016,.08)+.25*tick(900,2800,.006,.08),.3); save('move',tick(700,2600,.01,.05)+.4*knock(700,.01,.05),.18)
x=seq(2.8,((0,72),(.16,76),(.32,79),(.48,84),(.8,81),(.96,84),(1.12,88),(1.44,91)),g=FELT,d=.6,L=1.3)
for at in (0,.32,.64,.96,1.44): add(x,clap(),at,.5,False)
save('won',x,.5,fade=.3); save('lost',seq(1.9,((0,67),(.28,64),(.56,60)),g=FELT,d=.6,L=1.2),.34,fade=.3)
# Quick steps for the chase: low notes and chords in turn, clapping hands, an accordion on top. The calm one is what one hears through a wall.
def acc(n,s): return .5*reed(n,s,.55)+.5*reed(n+.12,s,.55)
def dance(name,beat,chords,tune,v=.3,claps=(1,3)):
    s=beat*4*len(chords); x=z(s)
    for b,(root,*c) in enumerate(chords):
        o=b*4*beat
        for k in (0,2): add(x,note(root+(0 if k==0 else (7 if root<48 else -5)),beat*1.6,.3,FELT),o+k*beat,.9)
        for k in (1,3):
            for n in c: add(x,acc(n,beat*.42),o+k*beat,.13)
        for k in claps: add(x,clap(),o+k*beat,.5)
        for k in range(8): add(x,tick(2500,6500,.006),o+k*beat/2,.09)
    for at,n,d in tune: add(x,acc(n,beat*d*.92),at*beat,.3)
    save(name,x,v,loop=True,slow=2)
M=lambda l:[(a,n,d) for a,n,d in l]
dance('run1',.27,((45,60,64),(45,60,64),(40,59,62),(45,60,64),(50,62,65),(45,60,64),(40,59,62),(45,60,64)),M(((0,76,1),(1,72,.5),(1.5,74,.5),(2,76,1),(3,81,1),(4,80,.5),(4.5,81,.5),(5,76,2),(8,74,1),(9,71,.5),(9.5,72,.5),(10,74,1),(11,80,1),(12,76,3),(16,77,1),(17,74,.5),(17.5,76,.5),(18,77,1),(19,81,1),(20,76,1),(21,72,1),(22,69,1),(23,72,1),(24,71,1),(25,74,1),(26,71,.5),(26.5,72,.5),(27,68,1),(28,69,3))))
dance('run2',.29,((43,59,62),(48,60,64),(50,60,66),(43,59,62),(43,59,62),(48,60,64),(50,60,66),(43,59,62)),M(((0,74,1.5),(1.5,71,.5),(2,74,1),(3,79,1),(4,76,1.5),(5.5,72,.5),(6,76,2),(8,78,1),(9,76,.5),(9.5,74,.5),(10,72,1),(11,69,1),(12,71,3),(16,79,.5),(16.5,78,.5),(17,79,1),(18,74,1),(19,71,1),(20,72,.5),(20.5,74,.5),(21,76,1),(22,79,2),(24,78,1),(25,74,1),(26,72,.5),(26.5,71,.5),(27,69,1),(28,67,3))),claps=(1,3,3.5))
dance('run3',.25,((41,57,60),(41,57,60),(46,58,62),(41,57,60),(48,58,64),(48,58,64),(41,57,60),(41,57,60)),M(((0,77,.5),(.5,76,.5),(1,77,.5),(1.5,72,.5),(2,69,1),(3,72,1),(4,77,1),(5,81,1),(6,79,2),(8,74,.5),(8.5,73,.5),(9,74,.5),(9.5,70,.5),(10,65,1),(11,70,1),(12,72,3),(16,76,.5),(16.5,75,.5),(17,76,.5),(17.5,72,.5),(18,70,1),(19,72,1),(20,79,1),(21,76,1),(22,72,2),(24,77,1),(25,72,1),(26,69,1),(27,72,1),(28,65,3))),claps=(1,2.5,3))
dance('run4',.26,((38,57,62),(38,57,62),(43,58,62),(45,57,61),(38,57,62),(46,58,62),(45,57,61),(38,57,62)),M(((0,74,1),(1,77,1),(2,81,1),(3,77,.5),(3.5,76,.5),(4,74,1),(5,73,.5),(5.5,74,.5),(6,69,2),(8,79,1),(9,77,.5),(9.5,76,.5),(10,74,1),(11,70,1),(12,73,1),(13,76,1),(14,69,2),(16,74,.5),(16.5,76,.5),(17,77,1),(18,81,2),(20,82,1),(21,81,.5),(21.5,79,.5),(22,77,1),(23,74,1),(24,76,1),(25,73,1),(26,69,1),(27,73,1),(28,74,3))),claps=(1,2,3))
x=z(9.6)
for b,(root,a) in enumerate(((48,64),(45,60),(53,69),(43,59))): add(x,note(root,2.2,1.1,SOFT),b*2.4,.6); add(x,note(a,1.6,.9,SOFT),b*2.4+.8,.25)
for at,n in ((.2,72),(1.4,76),(2.6,69),(4,72),(5,77),(6.2,72),(7.4,71),(8.6,74)): add(x,band(note(n,1.2,.5,FELT),80,900),at,.35)
for at in (.6,1.8,4.4,6.9): add(x,band(knock(190,.04,.2),60,500),at,.2)
save('calm',x,.2,loop=True,slow=2)
print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB', len(os.listdir(out)))
