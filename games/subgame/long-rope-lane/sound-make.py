# python3 sound-make.py [songs|effects] : computes the twelve songs of the lanes and every sound at the rope. Songs need lame (mp3, 24 kbit/s, mono).
# A song is 44 bars: 4 to line up, then four times 8 bars with 2 bars of hand claps between them for changing places, 2 at the end.
import numpy as np, wave, os, sys, subprocess, shutil, tempfile
from concurrent.futures import ProcessPoolExecutor
R=22050; here=os.path.dirname(os.path.abspath(__file__)); out=os.path.join(here,'assets','sfx'); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(804); T=lambda s:np.arange(int(round(R*s)))/R; hz=lambda n:440*2**((n-69)/12); N=lambda s:rng.normal(size=int(round(R*s)))
def write(p,x,rate=R): w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); w.close()
def save(n,x,peak,fade=.02,loop=False,slow=1):
    if not loop: k=int(R*fade); x=x.copy(); x[-k:]*=np.linspace(1,0,k)
    x=x[::slow]; write(f'{out}/{n}.wav',x/np.abs(x).max()*peak,R//slow)
def band(x,lo,hi,p=4):
    f=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); f*=1/(1+(lo/np.maximum(q,1))**p)/(1+(q/hi)**p); return np.fft.irfft(f,len(x))
def add(x,y,at,v=1,wrap=False):
    i=int(round(at*R))+np.arange(len(y))
    if wrap: np.add.at(x,i%len(x),y*v)
    else: k=i<len(x); x[i[k]]+=y[k]*v
def env(s,a=.004,r=.02): t=T(s); return np.minimum(1,t/a)*np.minimum(1,(s-t)/r)
def part(n,s,d,g): t=T(s); f=hz(n); return sum(v*np.sin(2*np.pi*f*h*t)*np.exp(-t/(d/h**.5)) for h,v in g if f*h<R*.45)*env(s)
def knock(f,d,s=.2): t=T(s); return np.sin(2*np.pi*f*t*(1-.2*t/s))*np.exp(-t/d)*np.minimum(1,t/.001)
def tick(lo,hi,d=.012,s=.06): return band(N(s),lo,hi)*np.exp(-T(s)/d)
def puff(lo,hi,s,p=1): t=T(s); return band(N(s),lo,hi)*np.sin(np.pi*(t/s)**p)**2
def clap(): t=T(.16); e=sum(np.where(t>q,np.exp(-(t-q)/.012),0) for q in (0,.011,.021)); return band(N(.16),700,3600)*(e+.35*np.exp(-t/.05))
def slide(a,b,s,d=.12): t=T(s); return np.sin(2*np.pi*np.cumsum(a*(b/a)**(t/s))/R)*np.exp(-t/d)*env(s)
def mix(s,*parts):
    x=np.zeros(int(round(R*s)))
    for at,y,v in parts: add(x,y,at,v)
    return x
def kid(n,s,form=((900,1),(1500,.5),(3100,.16)),vib=5.5):
    # Children singing "la": three voices a hair apart, through the peaks of a small throat.
    t=T(s); y=0
    for det,dl in ((-.09,0),(0,.006),(.08,.013)):
        f=hz(n+det)*(1+.006*np.sin(2*np.pi*vib*t+dl*400))*(1-.05*np.exp(-t/.03)); ph=2*np.pi*np.cumsum(f)/R; y=y+sum(np.sin(ph*k+dl*90*k)/k**.9 for k in range(1,12) if hz(n)*k<R*.45)
    z=.5*y
    for c,v in form: z=z+band(y,c*.8,c*1.22,6)*v*1.6
    return z*np.minimum(1,t/.025)*np.minimum(1,(s-t)/.06)*(.55+.45*np.exp(-t/.25))*.22
def reed(n,s,b=.62): t=T(s); ph=2*np.pi*hz(n)*t+.1*np.sin(2*np.pi*5*t); return sum(np.sin(ph*k)*b**k for k in range(1,9) if hz(n)*k<R*.45)*env(s,.025,.05)*.6
def flute(n,s): t=T(s); ph=2*np.pi*hz(n)*t+.22*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.2); return (np.sin(ph)+.18*np.sin(2*ph)+.05*band(rng.normal(size=len(t)),900,4200))*env(s,.03,.05)*.8
def pluck(n,s):
    k=int(R/hz(n)); b=rng.uniform(-1,1,k); m=int(round(R*s)); y=np.zeros(m); b=np.convolve(b,[.25,.5,.25],'same')
    for i in range(0,m,k): q=min(k,m-i); y[i:i+q]=b[:q]; b=.498*(b+np.roll(b,1))
    return y*env(s,.002,.04)*1.1
BELL=((1,1),(2.76,.3),(5.4,.1)); WOOD=((1,1),(3.9,.18),(9.2,.03)); SOFT=((1,1),(2,.2),(3,.06))
VOICE={'bell':lambda n,s:part(n+12,max(s,.5),.35,BELL)*.7,'wood':lambda n,s:part(n,max(s,.35),.3,WOOD),'kid':kid,'reed':reed,'flute':flute,'pluck':lambda n,s:pluck(n,max(s,.45))}
# name: beats a minute, key note, first voice, second voice, a colour of its own, five phrases of two bars each (a b a c, then d e d c)
SONGS=[(124,60,'kid','bell','beans',['1-2-3-4-5-5-5---','5-4-3-2-1-1-1---','5-4-3-2-1-5,-1---','3-3-3-5-6-6-5---','4-4-4-6-5-3-2---']),
(124,62,'reed','kid','wind',['5-3-5-3-6-5-3---','2-2-3-2-1-6,-5,---','2-2-3-2-1-2-1---',"1'---6-5-6-5-3---",'2-3-5-3-2-3-2---']),
(126,60,'wood','kid','tyre',['1-1-1-.-5-5-5-.-','6-5-4-3-2-2-2-.-','6-5-4-2-1-1-1-.-','4-4-6-6-5-5-3-.-','4-4-3-3-2-2-5-.-']),
(126,64,'pluck','reed','cat',['6,-.1-.2-3---2-1-','6,-.1-.2-1---7,-6,-','3-.2-.1-6,-------','3-3-.3-5-3-2-1--','2-2-.2-3-2-1-6,--']),
(128,65,'bell','kid','tofu',['3-5-3-2-3---5---','3-5-3-2-1---6,---','2-3-2-1-1-------','6---5-3-5---3---','2-3-5-3-2---2---']),
(128,60,'flute','pluck','gong',['6-5-3---6-5-3---','2-3-5---3-2-1---','2-3-2---1-6,-1---',"1'-6-1'---6-5-6---",'5-3-5---3-2-3---']),
(130,64,'wood','flute','drip',['.3.5.6.5.3.2.3..','.2.3.5.3.2.1.6,..','.2.3.2.1.2.6,.1..','.6.6.5.3.5.5.3..','.2.2.3.5.3.2.2..']),
(130,60,'reed','bell','steps',['1-3-2-4-3-5-5---','6-4-5-3-4-2-2---','6-4-5-3-4-2-1---',"5-1'-5-1'-6-4-6---",'5-3-5-3-4-2-5---']),
(132,57,'flute','kid','oar',['6---5-6-3-------','3-5-6-5-3-2-3---','3-5-3-2-1-2-1---',"1'---6-1'-5-------",'6-5-6-5-3-2-3---']),
(136,60,'kid','wood','school',['5355535513524---','4244424472432---','5355432154321---',"1'-1'-7-6-5-5-5---",'6-6-5-4-3-2-5---']),
(132,62,'pluck','flute','lamp',['6,---1---2---3---','5---3---2---1---','2---1---6,-------','3-5-6---5-3-5---',"6-1'-6-5-3---2---"]),
(134,60,'kid','reed','feast',['1-2-3-4-5-5-5---','5-3-5-3-6-5-3---','6-5-3---2-3-1---',"1'---6-1'-5-------",'6-5-3---6-5-3---'])]
DEG=[0,2,4,5,7,9,11]
def read(p):
    l=[]
    for c in p:
        if c in "1234567": l.append([DEG[int(c)-1],1])
        elif c=="'": l[-1][0]+=12
        elif c==",": l[-1][0]-=12
        elif c=='-': l[-1][1]+=1
        else: l.append([None,1])
    assert sum(q[1] for q in l)==16,p; return l
TRI={0:(0,4,7),2:(2,5,9),5:(5,9,12),7:(7,11,14),9:(9,12,16)}
def chords(notes):
    bars=[[0]*12 for _ in range(8)]; at=0
    for n,d in notes:
        if n is not None: bars[min(7,at//8)][n%12]+=d+(2 if at%8==0 else 0)
        at+=d
    res=[]
    for i,b in enumerate(bars): res.append(max(TRI,key=lambda r:sum(b[q%12] for q in TRI[r])+(1.2 if r in (0,5,7) else 0)+(1 if not res or res[-1]!=r else 0)+(4 if i==7 and r==0 and b[0] else 0)))
    return res
def song(i):
    bpm,key,v1,v2,own,ph=SONGS[i]; b=60/bpm; x=np.zeros(int(R*(44*4*b+1.5))); a,bb,c,d,e=map(read,ph); A=a+bb+a+c; B=d+e+d+c; kick=knock(82,.075,.24)+.3*tick(200,900,.01,.24); cl=clap(); shake=tick(3200,8200,.02,.07); stick=knock(1250,.012,.08); lo=min(key,60)-24
    def at(bar,beat): return (bar*4+beat)*b
    for bar in (0,1):
        for q in ((0,2) if bar==0 else (0,1,2,3)): add(x,stick,at(bar,q),.5)
    for bar in (2,3):
        for q in range(4): add(x,cl if q&1 else kick,at(bar,q),.4 if q&1 else .7)
        for q in (0,2): add(x,pluck(lo+12+(7 if q else 0),b*1.6),at(bar,q),.4)
    for sec in range(4):
        s0=4+sec*10; mel=A if sec in (0,2) else B; ch=chords(mel); full=min(3,sec) if own=='lamp' else 3; hush=.75 if own=='tofu' and sec==3 else 1; pos=0
        for n,l in mel:
            bar=pos//8; mute=own=='cat' and bar==4
            if n is not None and not mute:
                w=l*b/2*(.96 if l>1 else .9); nn=key+n+(12 if v1 in('wood','pluck') and key<62 else 0); add(x,VOICE[v1](nn,w),at(s0,pos/2),.5*hush)
                if sec>=1 and full>=2: add(x,VOICE[v2](nn-(12 if v2 in('reed','kid') and nn>74 else 0),w),at(s0,pos/2),.22 if v2!='bell' else .16)
                if sec==3 and own in('oar','feast') and l>=3: add(x,kid(nn-5,w),at(s0,pos/2+.5),.14)
            pos+=l
        for k in range(8):
            bar=s0+k; r=ch[k]; t=TRI[r]
            if own=='cat' and k==4:
                for q in range(4): add(x,tick(1500,4000,.008,.05),at(bar,q),.16)
                continue
            if full>=1:
                for q,n in ((0,r),(2,r+7 if r<5 else r-5)): add(x,pluck(lo+12+n,b*1.5),at(bar,q),.5)
            for q in (.0,1,2,3):
                off=int(q)
                if off%2==0: add(x,kick,at(bar,q),.75 if full>=2 else .4)
                else:
                    if full>=2: add(x,cl,at(bar,q),.34*hush)
                if full>=1: add(x,sum(part(key+z-(12 if key+z>72 else 0),.22,.1,SOFT) for z in t),at(bar,q+.5),.07)
            if full>=3 and sec:
                for q in range(8): add(x,shake,at(bar,q/2),.1 if q&1 else .06)
            if own=='tyre': add(x,part(76,.5,.12,BELL),at(bar,1.5),.2); add(x,part(71,.5,.12,BELL),at(bar,3.5),.16)
            if own=='gong': add(x,part(50,2.2,.8,((1,1),(1.48,.6),(2.09,.5),(2.9,.35),(4.1,.2))),at(bar,2),.42)
            if own=='drip':
                for q in (.5,1.5,2.5,3.5): add(x,slide(900,1500,.09,.04),at(bar,q),.2)
            if own=='steps': add(x,part(key+12+(0 if k&1 else 7),.4,.15,WOOD),at(bar,0),.2); add(x,part(key+12+(7 if k&1 else 12),.4,.15,WOOD),at(bar,2),.2)
            if own=='oar': add(x,knock(120,.12,.35),at(bar,0),.5); add(x,puff(300,1600,b*1.8,.6),at(bar,1),.06)
            if own=='school' and k in(3,7): [add(x,part(84,.3,.12,BELL),at(bar,2+z/4),.12) for z in range(8)]
            if own=='beans':
                for q in (0,.5,1): add(x,tick(1800,5200,.007,.05),at(bar,3+q/1.5*.66),.14)
            if own=='wind' and k%4==0: add(x,puff(400,1900,b*5,.8),at(bar,0),.07)
            if own=='feast': add(x,knock(150,.09,.3),at(bar,1.5),.4); add(x,knock(150,.09,.3),at(bar,3.5),.3); add(x,part(84,.3,.1,BELL),at(bar,3),.12)
        for bar in (s0+8,s0+9):
            if bar>=44: break
            for q in range(4): add(x,cl if q&1 else kick,at(bar,q),.36 if q&1 else .7)
            if bar==s0+9 and sec<3: [add(x,stick,at(bar,q),.4) for q in (2,2.5,3,3.5)]
            if sec==3 and bar==s0+8: add(x,sum(VOICE['bell'](key+z,1.4) for z in (0,4,7)),at(bar,0),.3)
    if own!='feast' or True:
        for q in range(3): add(x,kick,at(43,q),.8); add(x,sum(part(key+z,.5,.25,SOFT) for z in (0,4,7,12)),at(43,q),.3)
    x=np.tanh(x/np.abs(x).max()*1.7); x=x/np.abs(x).max()*.8; f=os.path.join(tempfile.gettempdir(),f'rope-song{i}.wav'); write(f,x); subprocess.run([shutil.which('lame') or '/opt/homebrew/bin/lame','--quiet','-m','m','--resample','22.05','-b','24','-q','2',f,f'{out}/song{i}.mp3'],check=True); os.remove(f); return i
def effects():
    save('slap',mix(.22,(0,tick(900,5200,.018,.12),1),(0,knock(190,.03,.16),.9),(.004,tick(200,900,.03,.16),.7)),.5); save('high',puff(700,3800,.26,.7),.3); save('hop',slide(330,560,.12,.05)+.3*tick(400,1500,.01,.12),.2); save('duck',slide(420,250,.14,.06),.22)
    save('trip',mix(.7,(0,slide(420,140,.3,.14),.6),(.16,knock(120,.07,.3),1),(.17,tick(200,1400,.05,.3),.6),(.34,slide(300,360,.14,.05),.3)),.46); save('fooled',mix(.5,(0,slide(500,820,.14,.08),.7),(.17,slide(760,300,.28,.16),.8)),.3); save('clap',clap(),.4); save('whoosh',puff(500,2800,.24,.8),.22)
    save('point',mix(.45,(0,part(84,.4,.14,BELL),1),(.06,part(88,.36,.16,BELL),.8)),.26); f=((800,1),(1300,.6),(2900,.2)); save('cheer',mix(1.2,*[(.02*i,kid(67+z,.9-.05*i,f,7),.8) for i,z in enumerate((0,4,9,12,7))],(0,puff(900,3600,1,.4),.5)),.36,fade=.2)
    save('place',mix(.2,(0,knock(420,.02,.1),1),(0,tick(1200,4200,.008,.08),.6)),.32); save('hide',mix(.3,(0,puff(900,4200,.16,.6),.8),(.12,knock(300,.03,.14),.7)),.26); save('nope',mix(.3,(0,knock(230,.04,.14),1),(.12,knock(195,.05,.16),1)),.28); save('tap',knock(480,.02,.09)+.25*tick(900,2800,.006,.09),.28); save('move',tick(700,2400,.01,.05)+.5*knock(640,.012,.05),.17); save('stick',knock(1250,.012,.08),.3)
    save('bell',mix(.9,(0,part(79,.8,.3,BELL),1),(.14,part(84,.7,.3,BELL),.9)),.28); t=T(.5); save('meow',(lambda ph:sum(np.sin(ph*k)*.6**k for k in range(1,8)))(2*np.pi*np.cumsum(520+260*np.sin(np.pi*t/.5)**2)/R)*env(.5,.05,.12),.22)
    def run(l,v,s,g=.5): return mix(s,*[(at,VOICE[v](n,g),1) for at,n in l])
    save('win',mix(2.2,(0,run([(0,72),(.14,76),(.28,79),(.42,84),(.7,79),(.84,84)],'bell',2.1),1),(.84,sum(kid(z,.9,f) for z in (60,64,67)),.7),(.84,clap(),.5)),.46,fade=.3); save('aww',mix(1,(0,run([(0,67),(.2,64),(.4,60)],'reed',.95,.3),1)),.26); save('buy',run([(0,76),(.09,81),(.18,84)],'bell',.8,.4),.3); save('grow',mix(1.9,*[(.3+1.6*(i/22)**.9,part(60+i,.16,.06,WOOD),.4+.02*i) for i in range(22)]),.24)
    # An evening in the street: crickets, a far train, somebody practising the same eight bars.
    s=16.; t=T(s); y=np.zeros(len(t)); c=band(rng.normal(size=len(t)),4000,5200)*(np.sin(2*np.pi*22*t)>0)*(np.sin(2*np.pi*.5*t)>.1); y+=.05*c; b=.5; mel=[(0,67),(1,64),(2,67),(3,69),(4,67),(6,64),(8,62),(9,64),(10,62),(11,60),(12,57),(16,60),(17,62),(18,64),(19,67),(20,64),(22,62),(24,64),(25,62),(26,60),(27,62),(28,60)]
    for q,n in mel: add(y,pluck(n,1.1),q*b,.42,True)
    for k,r in enumerate((48,48,53,45,48,43,50,48)):
        add(y,part(r,1.8,.8,SOFT),k*2,.3,True)
        for z in (12,16 if r not in(50,45) else 15,19): add(y,part(r+z,1,.35,SOFT),k*2+1,.1,True)
    save('street',y,.3,loop=True,slow=2)
if __name__=='__main__':
    what=sys.argv[1] if len(sys.argv)>1 else ''
    if what!='songs': effects()
    if what!='effects':
        with ProcessPoolExecutor(4) as p: list(p.map(song,range(12)))
    print(sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out))//1024,'kB',len(os.listdir(out)))
