"""Metre-based target rig. FK torso, two-bone IK for each limb and independent hand planes."""
from form import *
from lead import HILL
bones={}
def bone(n,p,a,b):bones[n]=(p,np.array(a,float),np.array(b,float))
bone('root',None,O,-.32*Y)
for name,par,a,b in [('hips','root',2.08,2.35),('spine','hips',2.35,2.898),('chest','spine',2.898,3.72),('neck','chest',3.72,3.835)]:
    bone(name,par,a*Z,b*Z+(-.102*Y if name=='neck' else O))
bone('head','neck',v(0,-.102,3.835),v(0,-.269,4.369))
bone('jaw','head',v(0,-.35,3.882),v(0,-.731,3.457))
for k,s in sides.items():
    sc=lambda p:reflect(p,s)
    B=ry(-14)
    bone('shoulder'+k,'chest',sc(v(.208,0,3.478)),sc(A0))
    bone('arm'+k,'shoulder'+k,sc(A0),sc(E0))
    bone('fore'+k,'arm'+k,sc(E0),sc(W0))
    bone('hand'+k,'fore'+k,sc(W0),sc(W0+.492*D1))
    bone('fingers'+k,'hand'+k,sc(W0+.492*D1),sc(W0+.716*D1))
    bone('fingers2'+k,'fingers'+k,sc(W0+.716*D1),sc(W0+B@v(-.09,0,-.937)))
    bone('thumb'+k,'hand'+k,sc(W0+B@v(-.115,-.039,-.093)),sc(W0+B@v(-.301,-.45,-.489)))
    bone('leg'+k,'hips',sc(v(.391,0,2.08)),sc(v(.43,-.054,1.116)))
    bone('shin'+k,'leg'+k,sc(v(.43,-.054,1.116)),sc(v(.44,0,.179)))
    bone('foot'+k,'shin'+k,sc(v(.44,0,.179)),sc(v(.454,-.58,.097)))
for s,k in [(-1,'F'),(1,'B')]:
    bone('coat'+k,'hips',v(0,.45*s,2.18),v(0,.612*s,1.49))
bone('hill','root',HILL,HILL+Z*.63)
for name,z in [('hillA',1.51),('hillB',.61),('hillC',0)]:
    bone(name,'hill',HILL+Z*z,HILL+Z*(z+.3))

def swing(a,b):
    a=unit(a);b=unit(b);x,y,z=np.cross(a,b);M=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+M+(M@M)/max(1e-9,1+a@b)
def length(n):return np.linalg.norm(bones[n][2]-bones[n][1])
def curve(t,keys,period):
    t=t%period
    frames=np.array([a for a,b in keys]);values=np.array([b for a,b in keys])
    i=np.searchsorted(frames,t,side='right')-1;j=(i+1)%len(keys)
    gap=(frames[j]-frames[i])%period
    def slope(i):
        j=(i+1)%len(keys);h=(i-1)%len(keys)
        a=(values[i]-values[h])/((frames[i]-frames[h])%period)
        b=(values[j]-values[i])/((frames[j]-frames[i])%period)
        return 0 if a*b<=0 else 2*a*b/(a+b)
    r=(t-frames[i])/gap
    return blend(values[i],values[j],sm(r))+r*(1-r)*gap*((1-r)*slope(i)-r*slope(j))
def ik(a,b,pole,l,h):
    line=unit(b-a);d=np.clip(np.linalg.norm(b-a),abs(l-h)+.086,l+h-.0001)
    k=(d*d+l*l-h*h)/(2*d)
    c=a+k*line+sqrt(max(0,l*l-k*k))*unit(pole-line*(line@pole))
    return c,a+line*d
def restD(n):return bones[n][2]-bones[n][1]
class Pose:
    def __init__(self):
        self.d={'root':(O,I)};self.err={};self.contact={}
    def at(self,n):return self.d[n][0]
    def R(self,n):return self.d[n][1]
    def attach(self,n,rot=None):
        p,a,_=bones[n]
        self.d[n]=(self.at(p)+self.R(p)@(a-bones[p][1]),self.R(p) if rot is None else rot)
        return self.at(n)
    def trunk(self,h,hip,spine,chest,head,jaw=0,front=0,back=0):
        self.d['hips']=(h,hip)
        self.attach('spine',spine);self.attach('chest',chest)
        # Independent atlas joint, head pitches back slightly under strain
        self.attach('neck',chest);self.attach('head',head)
        self.attach('jaw',head@rx(jaw))
        self.attach('coatF',rx(front));self.attach('coatB',rx(back))
    def load(self,pos,rot,lag=0):
        self.d['hill']=(pos,rot)
        for k,t in [('A',1.),('B',.23),('C',0)]:self.attach('hill'+k,rot@rx(lag*t))
    def leg(self,k,target,rot=I,pole=None,plant=False):
        s=sides[k];n='leg'+k;l='shin'+k;h='foot'+k
        a=self.attach(n)
        if pole is None:pole=v(.31*s,-1,0)
        c,b=ik(a,target,pole,length(n),length(l))
        self.d[n]=(a,swing(restD(n),c-a)@I)
        self.d[l]=(c,swing(restD(l),b-c))
        self.d[h]=(b,rot);self.err[h]=np.linalg.norm(b-target);self.contact[h]=plant
    def shoulder(self,k,lift,reach):
        s=sides[k];par='shoulder'+k
        self.attach(par,rz(-s*reach)@ry(-s*lift))
        return self.attach('arm'+k)
    def arm(self,k,target,pole,hand,curl=0,tip=0,thumb=0,plant=False,twist=0):
        s=sides[k];n='arm'+k;l='fore'+k;h='hand'+k
        a=self.at(n);c,b=ik(a,target,pole,length(n),length(l))
        self.d[n]=(a,swing(restD(n),c-a))
        self.d[l]=(c,swing(restD(l),b-c)@ry(-s*14)@rz(twist*s)@ry(s*14))
        R=hand@ry(s*14)
        self.d[h]=(b,R)
        self.attach('fingers'+k,R@ry(s*curl));self.attach('fingers2'+k,R@ry(s*(curl+tip)))
        self.attach('thumb'+k,R@rx(thumb)@(rx(-17)@ry(s*4)@rz(s*34) if plant or abs(hand[2,0])>.79 else I))
        self.err[h]=np.linalg.norm(b-target);self.contact[h]=plant
    def skin(self,m):
        if not hasattr(m,'skinids'):
            m.skinids=np.zeros((len(m.V),4),int);m.weights=np.zeros((len(m.V),4))
            ids={n:i for i,n in enumerate(bones)}
            for i,weights in enumerate(m.W):
                for j,(n,t) in enumerate(weights.items()):m.skinids[i,j]=ids[n];m.weights[i,j]=t
        R=np.array([self.R(n) for n in bones])
        offset=np.array([self.at(n)-self.R(n)@bones[n][1] for n in bones])
        return np.einsum('ij,ijk->ik',m.weights,np.einsum('ijkl,il->ijk',R[m.skinids],m.V)+offset[m.skinids])
def palm(s,up=False):
    x=s*Z*(-1 if up else 1);return np.stack((x,np.cross(Y,x),Y),1)
lengths={'stoops':120,'treads':66,'leans':120,'treads2':78,'crawls':120,'treads3':84}
speeds={'treads':1.9,'treads2':1.6,'treads3':1.1}
def step(t,period,spd,duty=.52):
    u=t%period;dist=spd*period/30;h=dist*duty
    if u<=duty*period:return -h/2+u*spd/30,0.,True
    q=(u/period-duty)/(1-duty)
    return -h/2+u*spd/30-dist*sm(q),sin(pi*q)**2*(1+.18*sin(2*pi*q)),False
def pose(name,t):
    m=list(lengths).index(name)//2;T=lengths[name];walk=name in speeds
    t%=T;p=Pose()
    def swingtime(offset):
        return curve(t-offset,[(0,0),(.198*T,1),(.331*T,.71),(.5*T,0),(.723*T,-1),(.85*T,-.635)],T)
    def lift(offset):
        return curve(t-offset,[(0,-.58),(.066*T,-1),(.241*T,.94),(.311*T,1),(.429*T,.27)],T*.5)
    def breathe(offset):
        return curve(t-offset,[(0,-.75),(14,-1),(47,.86),(56,1),(71,.43),(92,-.49),(104,-.58)],120)
    def wave(offset):return lift(offset) if walk else breathe(offset)
    sign=lambda i:swingtime(i) if walk else .28*swingtime(i+17)
    sway=sign(1);weight=wave(0)
    if walk:
        hipZ=[1.682+.068*weight,1.447+.061*weight,.879+.046*weight][m]
    else:hipZ=[1.852,1.489,.857][m]+.021*weight
    shift=[-.043,.081,-.054][m]+[.104,.095,.114][m]*sway
    H=v(shift,0,hipZ)
    turn=-10.5*math.cos(t*2*pi/T) if walk else -2.8*sign(0)
    roll=[2.8,12,-3][m]+sign(3)*3.2
    pitch=[48,64,87][m]+wave(3)*(-1.45 if walk else -.65)
    hip=rz(turn)@rx([17,23,37][m]+1.9*sway)@ry(-1.7*sway)
    chest=rz([2,-5,3][m]+4.3*sign(2))@ry(roll)@rx(pitch)
    spine=rz(turn*.39)@ry(roll*.53)@rx(pitch-[8,10,17][m])
    head=rz([-6,-12,4][m]+sign(7)*5)@ry(roll*.52+1.64*wave(6))@rx([20,24,17][m]-2.7*wave(6))
    p.trunk(H,hip,spine,chest,head,1.03*wave(8)-[1,1,11][m],[-43,-50,-43][m]-5*wave(4),[5,7,13][m]+3*wave(5))
    for k,s in sides.items():
        if walk:d,h,plant=step(t-(0 if s==1 else T/2),T,speeds[name])
        else:d,h,plant=.174*s*(-1 if m==0 else 1),0,True
        ankle=v(([.565,.637,.702][m]+.085*h)*s,d+[0,.016,.705][m],.179+h*[.273,.224,.161][m])
        pole=v(s*[.48,.68,1.29][m],-1 if m<2 else -.34,0 if m<2 else -.45)
        foot=rz(s*[12,15,24][m])@rx(9*h)
        p.leg(k,ankle,foot,pole,plant)
        down=(m==2 or (m==1 and s>0))
        a=p.shoulder(k,[1,-19 if s>0 else 7,0][m]-s*(roll*.44+1.1*wave(4)),[1,5,17][m]+s*sign(2)*6)
        if down:
            if walk:
                g,r,contact=step(t-T*(.5 if s>0 else 0)-3,T,speeds[name],.516)
            else:g,r,contact=-.165*s,0,True
            target=v(s*([0,1.635,1.48][m]+.109*r),[0,-1.289,-2.339][m]+g,.187+r*.312)
            p.arm(k,target,v(s*(1 if m==1 else 1.03),.94,.16),rz(12*s)@rx(r*13)@palm(s),3.3+5*r,1.3,0,contact,twist=-46)
        else:
            offset=s*(.42 if walk else .086)*math.cos(2*pi*(t-5)/T)
            target=v(s*(1.489+.063*wave(5)+.05*s),a[1]+offset-.24,1.059+.042*s+.036*wave(5)+(.047*sign(4)*s if walk else 0))
            R=rz(s*(-19+8*sign(6)))@rx(-7+5*wave(6))@ry(-s*(6+5*sign(5)))
            p.arm(k,target,v(.846*s,1,0),R,12+4*s+6*wave(7),14+9*wave(9),-4,False,twist=-17)
    # delayed recoil about the point of support
    c=p.at('chest')
    lag=wave(6)
    lead=v(c[0]+.024*sign(5),[.131,.02,1.135][m]+.031*sign(5),
           ([2.431,2.146,.567][m]+[.074,.065,.044][m]*lag if walk else [2.613,2.207,.579][m]+.03*lag))
    r=rz(4.3*sign(5))@ry([2,7,0][m]+1.712*sign(5))@rx([-21,-13,-25][m]+(.3 if not walk else 1.35)*lag)
    p.load(lead,r,.44*wave(8))
    return p
if __name__=='__main__':
    import proof
    from inspectmesh import report,hits
    M,T=proof.load();cells=[]
    for name in lengths:
        p=pose(name,0);a=p.skin(M[0]);b=p.skin(M[1]);print(name,p.err,'body Z',a[:,2].min(),a[:,2].max(),'hill',b[:,2].max(),'touch',len(hits(a,M[0].F,b,M[1].F)))
        print('collisions',Counter((str(M[0].tags[i]),str(M[0].tags[j])) for i,j in hits(a,M[0].F)).most_common(9))
        sc=proof.scene(M,p)
        for ang in (0,48,90,160):cells.append(proof.render(sc,T,ang,3,396,377,157,1))
    proof.board(cells,1584,4,6).save('tmp/poses.png')

tests=['brace','kneel','overhead','down','offer','sit','reach','sky']
def stress(name):
    p=Pose()
    height,bend,roll,look={
        'brace':(1.65,83,31,21),'kneel':(1.211,56,4,17),'overhead':(1.992,17,-4,-23),
        'down':(1.291,68,6,30),'offer':(1.738,41,7,5),'sit':(.629,-9,1,8),
        'reach':(.69,86,1,8),'sky':(2.077,-3,0,-37)}[name]
    H=height*Z
    if name=='sit':H+=.056*Y
    p.trunk(H,rx(-12 if name=='sit' else bend*.29),ry(roll*.4)@rx(bend*.72),ry(roll)@rx(bend),ry(roll*.45)@rx(look),-2,-72 if name=='sit' else -bend*.89,54 if name=='sit' else 12)
    for k,s in sides.items():
        ay=.21*s;az=.179;ax=.606;foot=rz(10*s);pole=v(s*.589,-1,0)
        if name=='kneel':
            if s==1:
                ay=.568;ax=.466;pole=v(.08,-1,-1)
            else:ay=-1.216;ax=.729
        if name=='sit':ax=.62;ay=-1.759;foot=rx(-70);az=.357
        if name=='reach':ax=.689;ay=1.744;pole=v(s,.1,-.48)
        if name=='sky':ax=.475;ay=0
        if name=='brace':ay=.446*s
        p.leg(k,v(ax*s,ay,az),foot,pole)
        lift=48 if name=='overhead' else (-29 if name=='brace' and s==1 else 1)
        a=p.shoulder(k,lift,16 if name in ('reach','kneel','down','offer') else 0)
        W=v(1.396*s,a[1]-.37,max(1.046,a[2]-2.041));hand=rz(-27*s)@ry(-7*s);elbow=v(.89*s,1,0);curl=10;tip=12;twist=-18
        if name=='overhead':
            W=a+v(s*.39,-.696,1.906);elbow=v(s*.67,1,.1);hand=ry(-167*s)@rx(12);twist=0
        if name=='down' or name=='kneel':
            W=v(1.27*s,-2.061,.692);hand=rx(-17);curl=64;tip=64;twist=-10
        if name=='brace' and s==1:
            W=v(1.16,-1.882,.187);hand=palm(s);curl=3;tip=2;twist=-38
        if name=='offer' and s==1:
            W=v(.922,-2.788,1.34);hand=palm(s,True);elbow=v(.6,.3,-1);twist=58;curl=2;tip=6
        if name=='reach':
            W=v(1.345*s,-3.26,.196);hand=palm(s);elbow=v(s,.2,.16);twist=-62;curl=3;tip=1
        if name=='sit':
            W=v(1.42*s,-.888,.206);hand=rz(23*s)@palm(s);twist=-41;curl=3;tip=1
        p.arm(k,W,elbow,hand,curl,tip,twist=twist)
    p.load(HILL,I)
    return p
