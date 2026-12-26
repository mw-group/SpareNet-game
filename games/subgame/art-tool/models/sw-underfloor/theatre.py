"""World-space control frames and two-link IK. The baked skeleton needs no targets."""
from carve import *
from math import radians
I=np.eye(3)
X,Y,Z=I;O=np.zeros(3)
def rot(ax,ang):
    a=radians(ang);c,s=cos(a),sin(a);m=np.eye(3)
    j=(ax+1)%3;k=(j+1)%3;m[j,j]=m[k,k]=c;m[j,k]=-s;m[k,j]=s
    return m
def rx(a):return rot(0,a)
def ry(a):return rot(1,a)
def rz(a):return rot(2,a)
def norm(x):return np.linalg.norm(x)
def unit(x):return x/max(norm(x),1e-10)
def orient(A,B):
    d=unit(A);a=unit(np.cross(d,B));return np.array([d,np.cross(a,d),a]).T
def ik(a,b,pole,r1,r2):
    u=unit(b-a);d=min(r1+r2-.00055,max(abs(r1-r2)+.002,norm(b-a)))
    v=unit(pole-u*(pole@u))
    h=(r1*r1-r2*r2+d*d)/(2*d)
    return a+h*u+v*sqrt(max(0,r1*r1-h*h)),a+d*u
bones={}
def bone(n,parent,a,b):bones[n]=(parent,a,b)
bone('root',None,O,Y*.18)
bone('all','root',(2.064+DECK)*Z,(2.164+DECK)*Z)
for n,p,h,t in [('hips','all',1.08,1.3),('spine','hips',1.3,1.54),('chest','spine',1.54,1.846),('neck','chest',1.846,1.924),('head','neck',1.924,2.10)]:
    bone(n,p,Z*(h+DECK),Z*(t+DECK))
for k,s in sides.items():
    A,E,W=shoulder(k),elbow(k),wrist(k)
    bone('shoulder'+k,'chest',pt(342+s*27,197),A)
    bone('arm'+k,'shoulder'+k,A,E)
    bone('fore'+k,'arm'+k,E,W)
    bone('hand'+k,'fore'+k,W,W-.211*Z)
    for name,x,h,dx,dh in [('fingA',-.053,.218,-.079,.383),('fingB',.043,.222,.050,.393)]:
        a=W+x*s*X-h*Z;b=W+dx*s*X-dh*Z
        bone(name+k,'hand'+k,a,b)
        bone(name+'2'+k,name+k,b,b-.112*Z)
    bone('thumb'+k,'hand'+k,W-s*X*.079-Z*.172,W-s*X*.18-Z*.313)
    a=pt(397 if s>0 else 284,500);b=pt(381 if s>0 else 280,630)
    c=pt(366 if s>0 else 271,959)
    bone('leg'+k,'hips',a,b);bone('shin'+k,'leg'+k,b,c);bone('foot'+k,'shin'+k,c,c-Y*.055-Z*.093)
for n,x in [('board',0.),('left',-.405),('right',.405)]:
    a=X*x-Z*(0 if n=='board' else .03)
    bone(n,'root',a,a+Y*.315)
class Stage:
    def __init__(self):
        self.d={n:(a,I) for n,(p,a,b) in bones.items()}
    def follow(self,n,rot=None):
        p,a,b=bones[n];o,r=self.d[p]
        self.d[n]=(o+r@(a-bones[p][1]),r if rot is None else rot)
        return self.d[n][0]
    def place(self,z=0,d=O,R=I,twist=0):
        self.d['all']=(bones['all'][1]+z*Z+d,R)
        for n in list(bones)[2:]:
            if bones[n][0]=='root':continue
            self.follow(n,R@rz(twist) if n=='head' else None)
    def reach(self,k,target,M,lift=29,pole=None,wristRoll=29,bend=(0,0,0,0,0),turn=0):
        s=sides[k];h='shoulder'+k;n='arm'+k;f='fore'+k
        A,E,W=shoulder(k),elbow(k),wrist(k)
        if pole is None:pole=s*X-.28*Y
        self.follow(h,rz(turn)@ry(-s*lift))
        a=self.follow(n)+s*.041*X+Z*.14
        e,w=ik(a,target,pole,norm(A-E),norm(E-W))
        for label,head,U,V,roll in [(n,a,E-A,e-a,0),(f,e,W-E,w-e,s*wristRoll)]:
            self.d[label]=(head,orient(V,Y)@rx(roll)@orient(U,Y).T)
        self.d['hand'+k]=(w,M)
        for name,angle in zip(('fingA','fingA2','fingB','fingB2','thumb'),bend):
            j=name+k
            self.follow(j,self.d[bones[j][0]][1]@rx(angle))
        return norm(target-w)
    def onset(self,t,start):
        # Feather in the relative joint changes in order after the shrug.
        # Preserve segment lengths while the full IK solution takes over.
        original=self.d.copy()
        for n,delay in [('armL',8),('foreL',9),('handL',10),('fingAL',11),('fingBL',11),('fingA2L',13),('fingB2L',14),('thumbL',11)]:
            parent=bones[n][0]
            def local(d):
                o,U=d[parent]
                return U.T@(d[n][0]-o),U.T@d[n][1]
            o,r=local(original);a,b=local(start.d)
            R=ler(b,r,ramp((t-delay)/4))
            R=orient(R[:,0],R[:,1])
            head,Q=self.d[parent]
            self.d[n]=(head+Q@o,Q@R)
    def positions(self,m):
        F={n:np.column_stack((r,pos-r@bones[n][1])) for n,(pos,r) in self.d.items()}
        if not hasattr(m,'blend'):
            m.blend=np.array([[w.get(n,0.) for n in bones] for w in m.W])
            m.rest=np.column_stack((m.V,np.ones(len(m.V))))
        return np.einsum('nij,nj->ni',(m.blend@np.stack(list(F.values())).reshape(len(F),12)).reshape(-1,3,4),m.rest)
    def rotate(self,R,off):
        for n,(t,r) in self.d.items():
            if n not in ['root','board','left','right']:self.d[n]=(R@t+off,R@r)
    def liftboards(self,high=.08,tilt=27,spread=.035):
        self.d['board']=(high*Z,I)
        for s,n in [(-1,'left'),(1,'right')]:
            self.d[n]=(s*(.405+spread)*X+.22*Z,ry(-s*tilt))
def cue(t,delay=0):
    t-=delay
    return ramp((t-5)/40)-.07*ramp((t-45)/14)-.93*ramp((t-79)/30)
def pose(name='idle',t=0):
    f=Stage()
    if name=='idle':f.place(-DECK)
    if name in ['listens','drags']:
        moving=name=='listens'
        f.place(-3.364-DECK,twist=4*cue(t,1) if moving else 0)
        for k,s in sides.items():
            on=s>0 and moving
            a=cue(t,2);b=cue(t,4);c=cue(t,6)
            T=.174*X+(-.04+.108*b)*Y+(-.357+.006*c)*Z if on else s*.265*X+.02*Y-.57*Z
            M=rz(90*s)@ry(180)
            err=f.reach(k,T,M,16+1.5*a if on else 16,bend=(.4*c,25+23*cue(t,8),.6*c,19+20*cue(t,9),-8) if on else (0,0,0,0,0))
            if on and err>.001:print('short',t,err)
        if moving and 5<t<18:f.onset(t,pose('listens',0))
        if not moving:
            f.d['board']=(Z*.03*(ramp((t-2)/16)-ramp((t-19)/15)),I)
    if name=='prone':
        f.place(-DECK)
        for k,s in sides.items():
            f.reach(k,X*s*.305+Z*(2.95+.057*s),ry(-180*s),16,pole=s*X,wristRoll=0)
        f.rotate(rx(90),Y*1.74+Z*.090)
    if name in ['warning','grasp','press']:
        f.liftboards(.057,29,.070)
        if name=='warning': f.liftboards(.09,31,0)
        if name=='press':
            f.liftboards(.08,0,.107)
        f.place((-3.32 if name=='warning' else -2.62 if name=='press' else -2.81)-DECK)
        for k,s in sides.items():
            T=s*.222*X+s*.028*Y+(.003+.015*s)*Z;M=rz(90*s)@ry(180)
            if name=='press':
                T=s*.235*X+.275*Z
                M=rz(90*s)@rx(-90)
            if name=='warning':T=s*.265*X+.02*Y-.57*Z
            f.reach(k,T,M,16,pole=Y if name=='press' else None, wristRoll=-61 if name=='press' else 29,bend=(32,64,35,61,34) if name=='grasp' else (0,0,0,0,-9))
    return f
