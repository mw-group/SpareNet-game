"""The copyist. World-space controls in m, degrees, seconds. Use the accepted
pattern's conventions (+X anatomical right, +Y forward, +Z vertical)."""
import os,sys
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from motion import *
from math import atan2,degrees

dur=dict(notice=.90,line=1.70,stroke=1.50,stroke2=1.50,dries=2.90,full=1.60,
         **{'looks-up':1.20},hurt=.45,open=2.20,killed=1.60,rise=1.10,die=3.20,hurries=.84)
hits={'line':(.85,1.),'stroke':(.65,.80),'stroke2':(.55,.70)}
step={'line':(.50,.90,.80),'stroke':(.35,.70,.50),'stroke2':(.25,.60,.50)}
def travel(n,t):
    if n=='hurries':return 2.5*t
    if n not in step:return 0
    a,b,d=step[n];return sat((t-a)/(b-a))*d

# Broken-tangent, monotone Hermites. A flat arrival stays flat for a hold.
def tween(t,*keys):
    if t<=keys[0][0]:return np.array(keys[0][1],float)
    if t>=keys[-1][0]:return np.array(keys[-1][1],float)
    j=next(i for i in range(len(keys)-1) if keys[i+1][0]>=t)
    def slope(i):
        a,b=keys[i:i+2];return (np.array(b[1])-a[1])/(b[0]-a[0])
    def tang(i):
        if i<=0 or i==len(keys)-1:return 0.
        a=slope(i-1);b=slope(i)
        return np.where(a*b<=0,0.,2*a*b/np.where(abs(a+b)<1e-8,1,a+b))
    a,b=keys[j:j+2];h=b[0]-a[0];x=(t-a[0])/h
    return mix(np.array(a[1],float),np.array(b[1],float),smooth(x))+x*(1-x)*h*((1-x)*tang(j)-x*tang(j+1))

def qrot(M):
    # Quaternion in wxyz order, taking the largest diagonal branch
    a,b,c=np.diag(M)
    p=np.argmax([a+b+c,a,b,c])
    if not p:return unit(v(1+a+b+c,M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]))
    i=p-1;j=p%3;k=(p+1)%3
    q=np.zeros(4);q[0]=M[k,j]-M[j,k];q[p]=1+2*M[i,i]-a-b-c
    q[1+j]=M[j,i]+M[i,j];q[1+k]=M[k,i]+M[i,k]
    return unit(q)
def rotq(q):
    w,x,y,z=unit(q)
    return I+2*v(-y*y-z*z,x*y-z*w,x*z+y*w,x*y+z*w,-x*x-z*z,y*z-x*w,x*z-y*w,y*z+x*w,-x*x-y*y).reshape(3,3)
def blend(t,*keys):
    data=[]
    for x,M in keys:
        q=qrot(M)
        if data and data[-1][1]@q<0:q=-q
        data.append((x,q))
    return rotq(tween(t,*data))
def euler(r):
    return v(degrees(atan2(r[0,1],r[1,1])),degrees(atan2(-r[2,1],norm(r[:2,1]))),degrees(atan2(-r[2,0],r[2,2])))

mesh,sh=build()
def region(*tags):
    return np.unique(mesh.faces[np.isin(mesh.reg,tags)])
inks={k:region('brush'+k,'end'+k) for k in sides}
nibs={'R':mm(-98,-178,-417),'L':mm(-50,-30,-322)}
soles={k:mesh.verts[region('wrap'+k,'sole'+k)]-head('foot'+k) for k in sides}
def point(r,k):
    return r.p['tip'+k]+r.r['tip'+k]@nibs[k]*r.size['tip'+k]
def arm_base(r,k,lift,reach):
    s=sides[k];b='shoulder'+k
    r.attach(b,r.r['chest']@yaw(-reach*s)@roll(-lift*s))
    a='arm'+k;r.attach(a)
    return r.p[a]

class Puppet(Rig):
    def __init__(self):
        super().__init__()
        self.size={n:1. for n in bones}
        self.size['sheet']=0.
        self.ctrl={}
    def palette(self):
        return np.array([np.column_stack((self.size[n]*self.r[n],self.p[n]-self.size[n]*self.r[n]@head(n))) for n in bones])
    def sheet(self,pos,rot,size=1):
        self.attach('sheet',rot,pos)
        self.size['sheet']=size
    def bodykey(self):
        return np.r_[self.p['hips'],*[euler(self.r[n]) for n in ['hips','spine','chest','neck','stack']], self.leaves,self.hem]
    def trunk(self,key):
        self.leaves=key[18:20];self.hem=key[20:22]
        self.body(key[:3],*[orient(*key[i:i+3]) for i in range(3,18,3)],*self.leaves,tuple(self.hem))
    def foot(self,k,f):
        x,y,z,az,ang=f[:5];rot=yaw(az)@pitch(ang)
        low=min((soles[k][:,1:]@rot[2,1:])[ -40:])
        self.leg(k,v(x,y,max(z,-low)),rot,f[5:8])
        self.ctrl[k+'f']=f
    def hand(self,k,ctrl):
        # Two-link IK with a pole in stage coordinates. Animate the stretch of
        # the sleeve and brush together, preserving the rest skeleton.
        c,shaft,tip=ctrl
        W=c[:3];pole=c[3:6];lift,reach,scale=c[6:9];s=sides[k]
        a=arm_base(self,k,lift,reach)
        A,E,P,T=[x+k for x in ('arm','fore','pen','tip')]
        for n in (A,E,P,T):self.size[n]=scale
        limit=(length(A)+length(E))*scale
        if not getattr(self,'hard',False) and scale<=1.045:
            soft=.0078
            if norm(W-a)>limit-soft:
                W=a+unit(W-a)*(limit-soft*np.exp(-(norm(W-a)-limit+soft)/soft))
        elbow,wrist=ik(a,W,pole,length(A)*scale,length(E)*scale)
        self.error[A]=norm(W-wrist)
        ref=self.r['shoulder'+k]
        self.r[A]=turn(ref@(head(E)-head(A)),elbow-a)@ref
        self.p[E]=elbow
        self.r[E]=turn(ref@(head(P)-head(E)),wrist-elbow)@ref
        self.p[P]=wrist;self.r[P]=shaft
        self.p[T]=wrist+scale*shaft@(head(T)-head(P));self.r[T]=tip
        self.ctrl[k]=ctrl
    def minimum(self,k):
        ids=inks[k]
        h=np.zeros(len(ids))
        for n in ['pen'+k,'tip'+k]:
            h+=mesh.W[ids,list(bones).index(n)]*(self.p[n][2]+self.size[n]*(mesh.verts[ids]-head(n))@self.r[n][2])
        return h.min()
    def sethand(self,k,ctrl,ground=None):
        self.hand(k,ctrl)
        h=self.minimum(k)
        if ground is None and h>=-.0002:return
        for i in range(9):
            c,p,q=ctrl;c=c.copy();c[2]+=(ground or 0)-h
            ctrl=c,p,q;self.hand(k,ctrl)
            h=self.minimum(k)
            if abs(h-(ground or 0))<.0005:break

def torso(h,hp,sp,ch,nk,st,leaves,hem):
    return np.r_[h,hp,sp,ch,nk,st,leaves,hem]
def foot(x,y,z=.076,az=0,angle=0,pole=None):
    s=1 if x>0 else -1
    return np.r_[x,y,z,az,angle,(.146*s,1,0) if pole is None else pole]
home={k:foot(*head('foot'+k),4*s) for k,s in sides.items()}
def makebase(orig,w=False):
    r=Puppet()
    r.p=orig.p.copy();r.r=orig.r.copy()
    r.leaves=[degrees(atan2(*[(D.T@r.r['stack'].T@r.r[b]@D)[i,1] for i in (2,1)])) for b in ['leafA','leafB']]
    r.hem=[-101,89] if w else [degrees(atan2(-r.r[b][1,2],-r.r[b][2,2])) for b in ['hemF','hemB']]
    if not w:r.hem=[degrees(atan2(r.r[b][1,2],r.r[b][2,2])) for b in ['hemF','hemB']]
    if w:r.size['sheet']=1
    for k,s in sides.items():
        lift,reach,_=euler(r.r['chest'].T@r.r['shoulder'+k])
        lift=-degrees(atan2(-(r.r['chest'].T@r.r['shoulder'+k])[2,0],(r.r['chest'].T@r.r['shoulder'+k])[2,2]))*s
        reach=-euler(r.r['chest'].T@r.r['shoulder'+k])[0]*s
        pole=(.32*s,-1,.07) if not w else ((.69,-1,-.59) if s==1 else (-.43,-1,-.86))
        r.ctrl[k]=(np.r_[r.p['pen'+k],pole,lift,reach,1],r.r['pen'+k],r.r['tip'+k])
        if not w:r.ctrl[k+'f']=home[k]
        else:r.ctrl[k+'f']=foot(.125,.388,.078,-52,0,(1,.28,.08)) if s==1 else foot(-.15,.592,.076,8,0,(-.68,.4,.37))
    return r
stand=makebase(idle(0))
seat=makebase(writing(0),True)
base=stand.bodykey()

def act(t,d,*keys,start=stand,end=stand):
    r=Puppet()
    r.trunk(tween(t,*([(0,start.bodykey())] if start else []),*keys,*([(d,end.bodykey())] if end else [])))
    return r
def hc(k,w,shaft,tip,pole=None,lift=0,reach=0,scale=1):
    return np.r_[w,pole if pole is not None else (.60*sides[k],-1,-.14),lift,reach,scale],shaft,tip
def pen(k,w,axis,nib=None,pole=None,lift=0,reach=0,scale=1,twist=0):
    shaft=turn(head('tip'+k)-head('pen'+k),axis)
    tip=turn(shaft@nibs[k],axis if nib is None else nib)@shaft
    if twist:
        def tw(a,d):
            m=triad(d,Z if abs(unit(d)@Z)<.98 else X)
            return m@pitch(a)@m.T
        shaft=tw(twist,axis)@shaft;tip=tw(twist,axis if nib is None else nib)@tip
    return hc(k,w,shaft,tip,pole,lift,reach,scale)
def hmix(t,*keys):
    return (tween(t,*[(a,c) for a,(c,p,q) in keys]),
            blend(t,*[(a,p) for a,(c,p,q) in keys]),blend(t,*[(a,q) for a,(c,p,q) in keys]))
def hands(r,k,t,d,*keys,start=stand,end=stand,ground=None):
    ctrl=hmix(t,*([(0,start.ctrl[k])] if start else []),*keys,*([(d,end.ctrl[k])] if end else []))
    r.sethand(k,ctrl,ground)
def feet(r,k,t,d,*keys,start=stand,end=stand):
    r.foot(k,tween(t,*([(0,start.ctrl[k+'f'])] if start else []),*keys,*([(d,end.ctrl[k+'f'])] if end else [])))
def settle(r,t,d,a,b):
    # unwind the small swing/twist difference between the reference solver
    # and the stage-space pole frame at a supplied cut.
    if a is not None and t<.14:
        w=smooth(1-t/.14);orig=a
    elif b is not None and d-t<.14:
        w=smooth(1-(d-t)/.14);orig=b
    else:return r
    for k in sides:
        for j,n in [('arm','fore'),('fore','pen')]:
            x,y=j+k,n+k
            ax=unit(head(y)-head(x))
            rel=orig.r['shoulder'+k]
            rot=turn(rel@ax,orig.p[y]-orig.p[x])@rel
            r.r[x]=r.r[x]@blend(w,(0,I),(1,rot.T@orig.r[x]))
    return r

# Planted ankle tracks are authored in game world, including the cut at
# each end of a step. Subtract the exact continuous game displacement.
def walkfoot(r,n,k,t,*keys):
    f=tween(t,*keys);f[1]-=travel(n,t)
    r.foot(k,f)
def planted(f,n):
    return f+np.r_[0,step[n][2],np.zeros(6)]

def notice(t):
    d=dur['notice']
    r=act(t,d,
        (.19,torso((.017,-.026,.838),(3,1,2),(6,3,3),(7,3,4),(8,1,4),(21,5,18),(23,89),(-9,5))),
        (.37,torso((.022,-.04,.846),(1,-2,2),(-4,-5,1),(-8,-6,-3),(4,-4,8),(21,4,22),(23,89),(-11,6))),
        (.575,torso((-.008,-.06,.863),(-3,-3,-1),(-5,-7,-1),(-9,-8,-4),(-14,-21,-7),(-14,-22,-11),(20,85),(-8,8))),
        (.715,torso((-.006,-.038,.854),(-1,-1,0),(-2,-3,-1),(-4,-3,0),(-8,-12,-4),(-10,-13,-8),(7,12),(-4,5))))
    for k,s in sides.items():
        r.foot(k,home[k])
        hands(r,k,t,d,(.26,stand.ctrl[k]),(.57+.04*s,hc(k,v(.411*s,.061+.05*s,.72),pitch(-6*s),yaw(6*s))),(.78,stand.ctrl[k]))
    return r

def direct(r,k,target,delta,lift,reach,pole,stretch=.989,frame=None):
    # A tip-space control. Bend the hairs around the chord, then solve the
    # length of the remaining chain to put the wet nib on its mark.
    a=arm_base(r,k,lift,reach); ray=target-a;d=unit(ray)
    plane=I if frame is None else frame
    shaft=turn(plane@(head('tip'+k)-head('pen'+k)),d)@plane
    tip=turn(shaft@nibs[k],delta@d)@shaft
    V=ray*0+shaft@(head('tip'+k)-head('pen'+k))+tip@nibs[k]
    L=(length('arm'+k)+length('fore'+k))*stretch
    scale=norm(ray)/(V@d+sqrt(L*L-norm(V-d*(V@d))**2))
    return hc(k,target-scale*V,shaft,tip,pole,lift,reach,scale)

def line(t):
    d=1.7
    flag=torso((.025,.02,.788),(1,-2,1),(-5,-9,-4),(-9,-13,-15),(-12,-16,-13),(-6,1,-10),(7,17),(-21,8))
    hold=torso((.028,-.063,.747),(1,-3,1),(-5,-10,-5),(-10,-15,-16),(-12,-17,-13),(-7,0,-12),(9,21),(-26,14))
    down=torso((.042,.565,.454),(-17,29,4),(-24,60,21),(-28,74,32),(-26,53,-13),(-10,43,6),(40,77),(-74,68))
    r=act(t,d,
        (.12,torso((-.028,-.062,.778),(7,5,-1),(10,6,-1),(9,8,1),(5,3,0),(2,6,1),(2,8),(-16,6))),
        (.44,flag),(.80,hold),
        (.87,torso((.065,.146,.70),(-9,21,3),(-11,18,7),(-8,4,0),(-26,-13,-19),(-15,-13,-17),(38,119),(-35,29))),
        (.94,torso((.061,.451,.482),(-16,27,4),(-22,50,15),(-25,64,27),(-24,26,-8),(-8,10,-6),(64,120),(-70,55))),
        (1,down),(1.13,down+np.r_[.002,.01,-.012,np.zeros(9),0,6,2,0,13,0,-12,-27,0,1]),
        (1.4,down+np.r_[0,-.008,.01,np.zeros(9),-4,-9,-3,14,-21,2,-34,-68,2,0]),
        (1.54,torso((.009,.215,.636),(-10,15,2),(-16,34,9),(-20,57,21),(-9,48,8),(-2,33,5),(4,8),(-55,48))),
        (1.65,torso((-.01,-.038,.832),(0,1,0),(0,-2,0),(-4,8,2),(-3,14,0),(0,22,3),(1,4),(-18,16))))
    n='line'
    walkfoot(r,n,'L',t,(.16,home['L']),(.33,foot(-.14,.09,.157,-12,-12)),(.48,foot(-.144,.353,.076,-16)),(.85,foot(-.144,.353,.076,-16)),(.925,foot(-.13,.567,.23,-13,16)),(1.006,planted(home['L'],n)))
    walkfoot(r,n,'R',t,(.5,home['R']),(.65,foot(.221,.509,.238,13,10)),(.798,foot(.197,.911,.238,8,-14)),(.899,foot(.191,1.466,.076,6)),(1.408,foot(.191,1.466,.076,6)),(1.54,foot(.19,1.124,.19,12,10)),(1.68,planted(home['R'],n)))
    # Rotate in the coronal plane on the ascent, then in a sagittal arc.
    def overhead(x,y,z,f):
        frame=roll(-155)@yaw(-12)
        return direct(r,'R',v(x,y,z),pitch(-4),57,6,v(.65,-1,.08),.998,frame)
    def floor(y):
        frame=pitch(-62)
        return direct(r,'R',v(.115,y,.025),pitch(-7),23,37,v(1,-.35,.66),.989,frame)
    raised=overhead(.22,-.055,3,t)
    r.hard=True
    if t<=.8:
        hands(r,'R',t,d,
           (.13,pen('R',v(.613,-.09,.951),v(.82,-.19,-.56),v(.32,-.23,-.93),lift=14)),
           (.275,hc('R',v(.736,-.084,1.64),roll(-103),roll(-82),v(.56,-1,.08),36,1,1.12)),
           (.445,overhead(.26,.005,2.992,t)),(.8,raised),end=None)
    elif t<1:
        a=tween(t,(.80,-3),(.852,15),(.897,63),(.928,105),(.956,127),(1,133))
        u=sat((t-.8)/.2)
        dst=tween(t,(.8,v(.22,-.055,3)),(.85,v(.29,.47,2.892)),(.89,v(.453,1.546,2.019)),(.93,v(.229,1.981,.268)),(.946,v(.115,2.096,.019)),(1.,v(.115,2.7,.025)))
        frame=blend(t,(.8,roll(-155)@yaw(-12)),(.89,roll(-95)@pitch(-70)),(.97,pitch(-62)))
        strike=direct(r,'R',dst,pitch(float(tween(t,(.8,-4),(.908,-22),(.96,-9),(1,-7)))),57-34*u,6+31*u,v(.65+.35*u,-1+.65*u,.08+.58*u),.998-.009*u,frame)
        r.sethand('R',strike,0 if t>.946 else None)
    else:
        hands(r,'R',t,d,(1,floor(2.70)),(1.40,floor(2.70)),(1.535,pen('R',v(.425,1.065,.372),v(-.17,.9,-.41),v(-.1,.95,-.38),lift=8,reach=25)),(1.63,pen('R',v(.496,.61,.578),v(.04,.56,-.84),v(-.06,.71,-.70))),start=None,ground=0 if t<=1.4 else None)
    hands(r,'L',t,d,
        (.22,pen('L',v(-.471,.182,.684),v(-.16,.45,-1),v(-.14,.02,-1))),
        (.447,pen('L',v(-.52,.117,.807),v(-.75,.06,-1),v(-.53,-.09,-1))),
        (.81,pen('L',v(-.54,.064,.795),v(-.79,.04,-1),v(-.6,-.13,-1))),
        (.98,pen('L',v(-.752,.47,.864),v(-.62,-.7,.17),v(-.72,-.43,.56),(-.77,-.38,.89),28,-17)),
        (1.17,pen('L',v(-.738,.523,.682),v(-.68,-.7,-.28),v(-.71,-.56,-.07),(-.78,-.39,.89),24,-16)),
        (1.418,pen('L',v(-.745,.522,.624),v(-.66,-.73,-.36),v(-.64,-.61,-.44),(-.78,-.39,.89),22,-16)),
        (1.59,pen('L',v(-.63,.165,.602),v(-.46,-.51,-.74),v(-.46,-.67,-.58))))
    return r

def pose(n,t):
    d=dur[n]
    a=seat if n=='looks-up' else stand if n not in ('stroke2','killed','rise','hurries') else None
    b=stand if n not in ('open','killed','die','hurries') else None
    if a is not None and t<.000001:return a
    if n=="looks-up" and t<.08:return seat
    if b is not None and t>d-.000001:return b
    r=opening(t) if n=='open' else globals()[n.replace('-','_')](t)
    return settle(r,t-.08 if n=="looks-up" else t,d-.08 if n=="looks-up" else d,a,b)

from functools import lru_cache
@lru_cache(None)
def handoff():return stroke(.85)

def stroke(t):return sweep(t,False)
def stroke2(t):return sweep(t,True)
def sweep(t,rev):
    n='stroke2' if rev else 'stroke'
    k,j,s,b=('L','R',-1,.10) if rev else ('R','L',1,0)
    a=handoff() if rev else stand
    d=1.5+b;u=t+b
    # Time from the first preparation. The reverse cut borrows the stretched
    # end of the outward sweep before cocking the other elbow.
    def key(x,y,z,hip,sp,ch,nk,st,leaves,hem):
        mir=lambda q:np.array(q)*v(s,1,s)
        return torso((s*x,y,z),*[mir(q) for q in [hip,sp,ch,nk,st]],leaves,hem)
    coil=key(.102,-.055,.749 if rev else .712,(16,1,4),(43,2,11),(60,-8 if rev else 3,20 if rev else 27),(20,-7,3),(-6,-6,-8),(4,12),(-37,22))
    tight=key(.107,-.083,.72 if rev else .692,(16,2,5),(44,2,12),(62,-8 if rev else 4,21 if rev else 28),(20,-7,4),(-7,-6,-7),(7,18),(-41,24))
    finish=key(-.163,.158,.591,(-27,18,1),(-68,29,0),(-85,37,-10),(-20,-19,-12),(-25,-3,-9),(45,101),(-56,53))
    r=act(u,d,(b,a.bodykey()),(.42 if rev else .377,coil),(.6,tight),
        (.649,key(.148,-.036,.673,(9,4,8),(28,16,17),(49,15,32),(17,-6,6),(-6,-5,-6),(24,64),(-39,27))),
        (.735,key(.01,.24,.608,(-14,16,0),(-20,31,11),(-39,26,32),(5,-31,2),(-1,-13,3),(76,115),(-53,42))),
        (.8,key(-.17,.187,.592,(-25,18,2),(-60,33,7),(-81,37,1),(-4,-24,-5),(-8,-8,0),(72,119),(-58,51))),
        (.87,finish),(1.058,finish+np.r_[.01*s,.012,-.036,0,2,0,0,4,0,0,7,-4*s,-7*s,6,1,-15*s,13,-7*s,-28,-48,-2,4]),
        (1.235,key(-.052,.107,.629,(-14,11,-3),(-42,19,-5),(-71,30,-8),(-38,7,-8),(-41,15,-10),(6,15),(-44,36))),
        (1.42,key(.007,-.016,.83,(1,0,0),(-2,0,0),(-8,4,2),(-16,9,0),(-25,17,-3),(0,4),(-17,12))),start=None)
    # Two alternating catches, both locked to the virtual stage.
    rear=a.ctrl[j+'f'];forward=a.ctrl[k+'f']
    catch=foot(.225*s,.781,.076,-7*s)
    trail=foot(-.217*s,.561,.076,-23*s)
    walkfoot(r,n,k,t,(.358-b,forward),(.492-b,foot(.248*s,.335,.21,6*s,-7)),(.628-b,catch),(1.091-b,catch),(1.23-b,foot(.182*s,.663,.156,2*s,7)),(1.371-b,planted(home[k],n)))
    walkfoot(r,n,j,t,(.608-b,rear),(.728-b,foot(-.242*s,.24,.203,-15*s,5)),(.848-b,trail),(1.25-b,trail),(1.345-b,foot(-.16*s,.536,.137,-14*s)),(1.465-b,planted(home[j],n)))
    angle=float(tween(u,(.375,124 if rev else 118),(.60,127 if rev else 120),(.65,95),(.683,66),(.719,22),(.747,-22),(.78,-56),(.80,-70),(.884,-91),(1.065,-92),(1.27,-35),(1.45,28)))
    reach=tween(u,(.395,1.758),(.6,1.789),(.65,2.30),(.8,2.30),(.89,1.825),(1.088,1.73),(1.26,1.315),(1.45,.69))
    z=tween(u,(.385,1.495 if rev else 1.025),(.6,1.534 if rev else 1.01),(.65,1.138 if rev else 1.022),(.755,.914),(.80,.885),(.925,.625),(1.116,.327),(1.39,.146))
    target=yaw(angle*s)@v(0,reach,z)
    delta=tween(u,(.379,-2),(.6,-1),(.67,18),(.741,25),(.8,21),(.9,3),(1.054,-9),(1.3,4))
    lift=tween(u,(.38,21 if rev else 8),(.6,21 if rev else 8),(.742,18),(.89,12),(1.2,5))
    arc=direct(r,k,target,yaw(s*delta),lift,37,yaw(s*angle)@v(.81*s,-.24,-.86),.99,yaw(s*(angle-90)))
    r.hard=True
    if u<.42:
        mid=pen(k,v(.618*s,-.32,.99 if rev else .81),v(.67*s,-.6,-.3),v(.49*s,-.57,-.69),lift=7,reach=3)
        hands(r,k,u,d,(b,a.ctrl[k]),(.214 if not rev else .234,mid),(.42 if rev else .377,arc),start=None,end=None)
    elif u<1.135:r.sethand(k,arc)
    else:
        hands(r,k,u,d,(1.135,arc),(1.337,pen(k,v(.232*s,.621,.626),v(-.12*s,.66,-.74),v(-.34*s,.65,-.61),(.78*s,-.39,-.25),10,27)),(1.453,pen(k,v(.413*s,.238,.71),v(.123*s,.28,-.98),v(0,.31,-.96))),start=None)
    # The spare tool trails the far shoulder without cutting through the waist.
    ch=euler(r.r['chest'])[0]
    rot=yaw(ch)
    shoulder=arm_base(r,j,9,5)
    relpos=v(-.29*s,.395,-.258) if u<.6 else tween(u,(.6,(-.29*s,.395,-.258)),(.762,(-.38*s,-.046,-.36)),(.89,(-.436*s,-.161,-.213)),(1.2,(-.337*s,-.079,-.369)))
    dr=tween(u,(.6,(-.151*s,.879,-.404)),(.755,(-.54*s,.41,-.73)),(.938,(-.851*s,-.33,-.29)),(1.15,(-.65*s,-.4,-.575)))
    arm=pen(j,shoulder+rot@relpos,rot@dr,rot@unit(dr+v(.1*s,.15,-.22)),rot@v(-.82*s,-.71,-.18),9,5)
    hands(r,j,u,d,(b,a.ctrl[j]),(.39,arm),(1.189,arm),(1.414,pen(j,v(-.43*s,.05,.717),v(-.21*s,-.21,-.979),v(-.26*s,-.31,-.867))),start=None)
    return r

# Knees fold in succession. Ankle paths use an instep roll and two ground
# contacts, with the long split panels opening in advance of the shin.
def fold(k):
    s=sides[k]
    return foot(.166*s,-.304,.065,-9*s,141,(s*.21,1,-.04))
def lower(r,k,t,a,b):
    s=sides[k]
    r.foot(k,tween(t,(a,home[k]),(a+(b-a)*.31,foot(.129*s,-.069,.18,4*s,31,(s*.23,1,-.02))),
        (a+(b-a)*.67,foot(.167*s,-.226,.246,-4*s,99,(s*.24,1,-.04))),(b,fold(k))))
def outpen(k,loss=0):
    s=sides[k]
    return pen(k,v(s*(.45+.096*loss),.224+.051*s,.33),v(.82*s,.36,-.72),v(.88*s,.48,-.536),(.97*s,-.4,-.04),1,5)
def drag(k,amt=1):
    s=sides[k]
    return pen(k,v(s*.405,-.155*amt,.68),v(.21*s,-.42*amt,-.94),v(.07*s,-.68*amt,-.74),(.65*s,-.95,-.08),2,4)
def opening(t):
    r=act(t,2.2,
        (.25,torso((.061,.047,.761),(7,8,1),(9,19,7),(5,23,7),(-1,12,4),(-4,4,-3),(9,23),(-28,13))),
        (.59,torso((.065,-.079,.574),(3,6,3),(11,8,6),(18,-7,8),(14,-16,3),(7,-12,4),(26,97),(-44,29))),
        (.974,torso((.028,-.106,.47),(2,3,1),(3,1,2),(5,-11,3),(8,3,6),(10,1,11),(86,116),(-56,59))),
        (1.265,torso((.005,-.088,.45),(1,2,0),(0,0,-2),(-3,-9,-4),(-6,15,-7),(6,22,10),(58,93),(-61,66))),
        (1.74,torso((-.012,-.081,.452),(1,2,-1),(0,4,-3),(-4,-4,-6),(-16,30,-11),(-10,34,-1),(7,25),(-57,63))),
        (2.20,torso((-.013,-.08,.452),(1,3,-1),(0,5,-3),(-4,-3,-6),(-18,34,-12),(-15,39,-6),(1,6),(-56,63))),end=None)
    for k,s in sides.items():
        lower(r,k,t,.743 if s==1 else .19,1.21 if s==1 else .743)
        hands(r,k,t,2.2,(.34+.045*s,pen(k,v(.535*s,.246,.664),v(.43*s,.39,-.79),v(.28*s,.01,-1))),
            (.729+.081*s,pen(k,v(.718*s,-.082,.674),v(.87*s,-.32,-.48),v(.79*s,-.09,-.59),(.63*s,-1,-.26),9)),
            (1.258+.086*s,outpen(k)),(1.89,outpen(k,.54)),(2.2,outpen(k,.58)),end=None,ground=0 if t>=1.32+.086*s else None)
    return r

@lru_cache(None)
def offered():return opening(2.2)
def killed(t):
    a=offered()
    if t<1.e-7:return a
    end=torso((-.029,-.11,.449),(-4,7,-3),(-10,16,-8),(-13,20,-14),(-29,47,-13),(-32,46,-16),(91,139),(-61,66))
    recoil=torso((.01,-.141,.474),(2,-7,3),(4,-18,4),(2,-19,4),(-7,1,0),(-13,17,-6),(8,25),(-60,58))
    r=act(t,1.60,
        (.59,a.bodykey()+np.r_[0,0,-.002,np.zeros(12),-2,3,-2,2,5,0,0]),
        (.711,recoil),
        (.86,recoil+np.r_[0,0,-.006,np.zeros(9),10,-21,7,10,-26,4,12,67,0,0]),
        (1.05,recoil+np.r_[0,0,-.009,np.zeros(9),11,-23,6,12,-31,6,22,110,0,0]),
        (1.248,torso((-.021,-.098,.458),(-4,4,-2),(-8,14,-5),(-10,19,-11),(-11,9,-8),(-4,-1,2),(77,146),(-56,61))),
        (1.472,end),(1.60,end),start=a,end=None)
    # Upper leaf first, the next signature pursues it and sticks open.
    for k,s in sides.items():
        r.foot(k,fold(k))
        hands(r,k,t,1.6,(.62,a.ctrl[k]),(.809,pen(k,v(s*.544,.016,.423),v(.82*s,.21,-.53),v(.85*s,.38,-.43),lift=-8)),(1.078,pen(k,v(s*.544,.026,.397),v(.82*s,.21,-.53),v(.85*s,.42,-.38),lift=-8)),(1.46,outpen(k,.88)),start=a,end=None,ground=0 if t<.63 or t>=1.43 else None)
    return r
@lru_cache(None)
def spent():return killed(1.6)
def rise(t):
    d=1.1;a=spent()
    r=act(t,d,
        (.226,torso((-.053,-.076,.459),(-7,14,-4),(-9,31,-9),(-12,33,-10),(-22,43,-11),(-29,41,-13),(82,132),(-63,66))),
        (.534,torso((-.035,-.016,.59),(-5,13,1),(-6,29,4),(-8,36,9),(-7,28,5),(-20,31,-3),(38,81),(-56,51))),
        (.847,torso((-.006,.009,.837),(1,0,1),(3,-6,0),(2,-4,0),(0,6,2),(-7,12,2),(6,23),(-26,22))),
        (.959,torso((.008,-.016,.864),(2,-1,0),(1,-5,1),(3,-6,2),(-2,-9,1),(-4,-7,-2),(1,5),(-8,9))),start=a)
    for k,s in sides.items():
        lower(r,k,d-t,.4 if s==1 else .742,.742 if s==1 else 1.031)
        hands(r,k,t,d,(.21,outpen(k,.9)),(.602+.045*s,pen(k,v(.485*s,.36,.53),v(.51*s,.61,-.58),v(.37*s,.71,-.63))),(.893,drag(k,.29)),start=a)
    return r

def die(t):
    r=act(t,3.2,
        (.23,torso((.021,-.008,.732),(8,9,1),(9,19,3),(8,18,0),(4,9,1),(1,4,1),(2,11),(-25,13))),
        (.63,torso((.045,-.084,.512),(12,12,1),(14,21,8),(17,31,12),(12,26,8),(6,24,4),(8,27),(-49,47))),
        (.9,torso((.026,-.08,.45),(6,9,2),(11,17,7),(12,27,9),(11,31,6),(9,20,4),(12,31),(-58,64))),
        (1.51,torso((.0,-.085,.45),(-2,12,0),(-7,27,1),(-12,37,2),(-7,28,-1),(-10,21,-5),(19,41),(-61,65))),
        (2.2,torso((-.027,-.09,.45),(-8,14,-2),(-14,34,-4),(-24,44,-7),(-14,35,-6),(-21,26,-9),(21,45),(-63,65))),
        (2.53,torso((-.034,-.094,.45),(-9,17,-3),(-17,41,-6),(-28,50,-9),(-22,41,-8),(-25,31,-12),(15,32),(-67,66))),
        (2.979,torso((-.018,-.078,.454),(-3,16,0),(-2,57,0),(-3,78,-3),(-3,83.5,-2),(0,50,0),(51,98),(-68,67))),
        (3.20,torso((-.018,-.078,.454),(-3,16,0),(-2,57,0),(-3,78,-3),(-3,83.5,-2),(0,50,0),(104,143),(-68,67))),end=None)
    for k,s in sides.items():lower(r,k,t,.097 if s<0 else .51,.51 if s<0 else .878)
    hands(r,'L',t,3.2,(.38,pen('L',v(-.535,.10,.694),v(-.31,.19,-1),v(-.24,-.06,-1))),(.87,outpen('L',.2)),(2.33,outpen('L',.46)),(3.17,pen('L',v(-.6,.271,.214),v(-.77,.55,-.37),v(-.88,.39,-.14),(-.7,-1,-.16))),end=None,ground=0 if t>.91 else None)
    # Trace a single decelerating baseline. The hand's lateral lead rolls
    # the soft point over as it moves from the margin to the binding.
    u=sat((t-.90)/1.30)
    z=1-(1-u)**2.26
    endpoint=v(.724-1.103*z,1.071,.017)
    p=pen('R',O,v(.12-.67*z,.78,-.54),v(.31-.96*z,.61,-.599),(1,-.8,-.02),-7,36)
    c,shaft,tip=p
    c[:3]=endpoint-shaft@(head('tipR')-head('penR'))-tip@nibs['R']
    hands(r,'R',t,3.2,(.243,drag('R',.1)),(.563,pen('R',v(.557,.374,.632),v(.42,.776,-.364),v(.54,.53,-.61),lift=8,reach=23)),(.90,p),(2.2,p),
        (2.584,pen('R',v(.393,.788,.203),v(-.757,.481,-.33),v(-.89,.41,-.155),(1,-.28,-.08),0,19)),
        (3.022,pen('R',v(.417,.798,.183),v(-.84,.52,-.17),v(-.91,.35,-.12),(1,-.22,-.08),5,21)),end=None,ground=0 if t>=.9 else None)
    return r

def hurries(t):
    r=Puppet()
    def wave(delay):return sin(2*pi*(t-delay)/.42)
    def hop(delay):return -cos(2*pi*(t-delay)/.21)
    a,b,c=wave(.042),wave(.097),wave(.164)
    r.trunk(torso((.024*a,-.044,.757+.027*hop(.035)),(9*wave(-.083),11,-3*a),(-4.5*wave(-.028),17+2*hop(.065),1.8*b),(-8*wave(.001),21+2*hop(.083),4*b),(-4*wave(.035),17+2*hop(.126),3*c),(-5*wave(.072),15+3*hop(.177),-5+3*wave(.189)),(4+2*c,16+8*sin(2*pi*(t-.152)/.84)),(-42-8*wave(.179),33+9*wave(.12))))
    for k,s in sides.items():
        u=(t-(0 if s>0 else .21))%.42
        f=sat((u-.213)/.207)
        r.foot(k,foot(s*(.115+.01*sin(pi*f)**2),.26625-2.5*u+1.05*smooth(f),.076+.112*sin(pi*f)**2,5*s,19*sin(pi*f)*sin(2*pi*f)))
        # The arm swings through a much shorter arc than the foot.
        act=s*wave(.057)
        wrist=v(.417*s+.013*b,-.105+.067*act,.682)
        dr=v(.16*s,-.36+.108*act,-.94)
        nib=v(.10*s+.07*c,-.601+.11*s*wave(.103),-.884)
        r.sethand(k,pen(k,wrist,dr,nib,(.81*s,-1,-.05),3,-9,1.04),0)
    return r

# A single loose sheet. Grip and release on the underside, at the left
# margin. Size zero parks the paper in actions where it must not draw.
def paper(r,t,*keys):
    tdata=[(a,np.r_[p,angles,size]) for a,p,angles,size in keys]
    info=tween(t,*tdata);r.sheet(info[:3],orient(*info[3:6]),info[6])
def serve(r,axis,nib,xy=(-.119,.036),lift=2,reach=20,depth=.092):
    c,p,q=pen('L',O,v(*axis),v(*nib),(-.9,-.64,-.46),lift,reach)
    Q=r.r['sheet'];target=r.p['sheet']+Q@v(*xy,-depth)
    c[:3]=target-p@(head('tipL')-head('penL'))-q@mm(-48,-28,-268)
    return c,p,q

def dries(t):
    d=2.9
    low=torso((.026,-.055,.454),(-7,4,1),(-13,17,-3),(-10,26,-6),(-16,35,-7),(-12,19,-4),(4,8),(-60,59))
    r=act(t,d,
        (.21,torso((.054,-.056,.726),(-7,3,3),(-10,11,2),(-12,10,-1),(-7,2,-3),(-5,1,-3),(2,6),(-33,19))),
        (.5,torso((.04,-.073,.466),(-6,6,1),(-9,16,2),(-11,21,-4),(-14,11,-5),(-11,3,-5),(5,13),(-54,55))),
        (.734,low),(2.35,low),
        (2.501,torso((.018,-.076,.489),(-13,3,-2),(-20,5,-5),(-21,1,-6),(-22,-18,-2),(-19,-9,2),(22,55),(-57,59))),
        (2.616,torso((.034,-.061,.539),(-11,6,1),(-17,14,-2),(-20,11,-3),(-19,3,-2),(-17,8,-1),(62,104),(-52,57))),
        (2.775,torso((.019,-.034,.746),(-3,2,0),(-4,2,1),(-5,-5,3),(-8,-9,2),(-14,-6,1),(23,66),(-25,35))))
    # Three single gusts, each a longer curl at the free edge. Only the
    # paper flares quickly. There is one gradual settling of the spine.
    if .734<t<2.35:
        air=tween(t,(.734,(4,8)),(.80,(25,66)),(1.021,(6,16)),(1.316,(7,19)),(1.5,(44,83)),(1.861,(7,17)),(1.981,(7,16)),(2.20,(69,112)),(2.35,(43,87)))
        low[18:20]=air
        r.trunk(low)
    if 2.35<=t<2.501:
        x=r.bodykey();x[18:20]=tween(t,(2.35,(43,87)),(2.501,(22,55)));r.trunk(x)
    if t<1.5:lower(r,'L',t,.181,.5)
    else:lower(r,'L',d-t,.035,.394)
    rf=foot(.205,.314,.076,17,0,(.61,.61,.28))
    feet(r,'R',t,d,(.0+.012,home['R']),(.094,foot(.164,.163,.15,12,-3)),(.181,rf),(2.536,rf),(2.711,foot(.145,.172,.18,9,7)),(2.853,home['R']))
    paper(r,t,(0,stand.p['sheet'],euler(stand.r['sheet']),0),(.134,(-.507,.446,1.039),(-18,37,-8),0),
        (.318,(-.364,.663,.876),(-19,6,-6),1),(.602,(-.242,.704,.608),(-11,-18,-4),1),(.741,(-.238,.701,.582),(-11,-18,-4),1),
        (2.351,(-.238,.701,.582),(-11,-18,-4),1),(2.506,(-.361,.898,.883),(-21,-48,7),1),
        (2.673,(-1.148,.314,1.041),(-47,-19,-4),1),(2.803,(-.962,-.561,.947),(-81,-4,-3),1),
        (2.859,(-.899,-.607,.94),(-74,1,-2),0),(d,stand.p['sheet'],euler(stand.r['sheet']),0))
    axis=tween(t,(.4,(.296,.905,.01)),(2.35,(.296,.905,.01)),(2.508,(-.065,.94,.19)),(2.678,(-.95,.08,.22)),(2.81,(-.48,-.87,-.049)))
    nib=tween(t,(.388,(.589,.79,.167)),(2.35,(.589,.79,.167)),(2.508,(.43,.8,.47)),(2.678,(-.84,.41,.06)),(2.81,(-.47,-.79,-.18)))
    left=serve(r,axis,nib,depth=tween(t,(.3,.082),(.4,.097),(.585,.091),(2.35,.091),(2.5,.10),(2.559,.084),(2.626,.107),(2.691,.094),(2.788,.086)))
    left[0][3:6]=tween(t,(2.44,(-.9,-.64,-.46)),(2.69,(-.32,-.61,-.87)),(2.806,(-.51,.17,-.89)))
    hands(r,'L',t,d,(.175,pen('L',v(-.57,.174,.841),v(-.22,.91,-.16),v(-.12,.77,-.61))),(.356,left),(2.788,left),(2.846,pen('L',v(-.561,-.185,.796),v(-.43,-.59,-.71),v(-.38,-.75,-.6))),end=stand)
    hands(r,'R',t,d,(.26,pen('R',v(.56,.322,.838),v(-.31,.89,-.19),v(-.65,.61,-.35),lift=8,reach=17)),
        (.587,pen('R',v(.619,.087,.448),v(.69,-.42,-.66),v(.68,-.31,-.66),lift=4,reach=-8)),
        (1.34,pen('R',v(.548,-.056,.415),v(.64,-.59,-.54),v(.52,-.61,-.61),lift=2,reach=-8)),
        (2.381,pen('R',v(.537,-.086,.415),v(.61,-.64,-.54),v(.49,-.677,-.61),lift=2,reach=-8)),
        (2.634,pen('R',v(.561,.176,.57),v(.52,.54,-.652),v(.54,.26,-.74))))
    return r

def full(t):
    d=1.6
    r=act(t,d,
        (.28,torso((.006,-.021,.823),(-2,3,1),(-8,8,-1),(-12,12,-5),(-2,12,1),(-1,7,3),(9,27),(-16,9))),
        (.571,torso((-.071,-.046,.784),(-11,1,-4),(-20,3,-11),(-29,7,-15),(-3,4,6),(2,7,9),(35,87),(-24,12))),
        (.924,torso((-.083,-.047,.779),(-10,2,-3),(-17,4,-9),(-21,4,-13),(-1,4,9),(7,-1,11),(77,111),(-26,16))),
        (1.235,torso((-.039,-.019,.792),(-5,2,1),(-9,6,-3),(-16,8,-7),(-3,6,2),(2,4,4),(22,72),(-19,14))),
        (1.435,torso((.004,-.013,.842),(1,0,1),(2,1,3),(-1,5,3),(-4,5,-1),(-8,3,-6),(2,14),(-7,8))))
    for k in sides:r.foot(k,home[k])
    pile=(-1.013,.39,.851)
    paper(r,t,(0,stand.p['sheet'],euler(stand.r['sheet']),0),(.117,(-.247,.644,.88),(-9,13,-12),1),(.282,(-.238,.789,.928),(-6,-14,-9),1),
        (.478,(-.859,.575,1.008),(-18,-13,-15),1),(.619,pile,(-11,0,0),1),(.993,pile,(-11,0,0),1),
        (1.043,(-1.013,.39,.83),(-11,0,0),1),(1.207,(-.739,.71,.977),(-19,-7,16),1),
        (1.381,(-.236,.716,.881),(-9,7,4),1),(1.521,(-.221,.566,.89),(-8,21,1),1),(d,stand.p['sheet'],euler(stand.r['sheet']),0))
    ax=tween(t,(.26,(.17,.97,.04)),(.478,(-.654,.756,-.105)),(.568,(-.91,.414,-.259)),(1.062,(-.91,.414,-.259)),(1.367,(.154,.91,-.07)))
    nib=tween(t,(.26,(.654,.72,.22)),(.478,(-.457,.853,-.11)),(.568,(-.65,.7,-.233)),(1.062,(-.65,.7,-.233)),(1.367,(.561,.775,.108)))
    left=serve(r,ax,nib,(-.08,.046),depth=tween(t,(.17,.102),(.276,.089),(.473,.125),(.61,.119),(1.084,.18),(1.139,.168),(1.205,.106),(1.418,.098)))
    left[0][3:6]=(-.65,-.425,-.84)
    def wipe(y,z):
        return pen('L',v(-.674,y,z),v(-.976,.25,-.18),v(-.92,.36,.24),(-.59,-.73,-.61),0,15)
    hands(r,'L',t,d,(.172,left),(.565,left),(.686,wipe(.094,.992)),(.767,wipe(.141,.97)),(.927,wipe(.402,.974)),(1.0,wipe(.375,1.018)),(1.132,left),(1.422,left))
    near=pen('R',v(.402,.388,.989),v(-.744,.761,-.118),v(-.86,.48,-.24),(.7,-1,-.12),4,21)
    hands(r,'R',t,d,(.254,near),(.53,pen('R',v(.461,.38,.983),v(.24,.67,-.55),v(.05,.67,-.77),lift=3,reach=9)),(.987,pen('R',v(.401,.36,.893),v(.19,.6,-.59),v(.12,.45,-.77),lift=3,reach=7)),(1.371,near))
    return r

def looks_up(t):
    if t<.08:return seat
    d=1.2
    r=act(t,d,(.08,seat.bodykey()),(.307,torso((.001,-.053,.17),(0,-27,0),(-2,-14,1),(2,-14,-7),(-5,-32,-4),(-4,-28,-9),(7,36),(-101,89))),
        (.467,torso((.001,-.053,.17),(0,-26,0),(-2,-13,1),(2,-13,-7),(-4,-29,-5),(-5,-23,-8),(11,46),(-101,89))),
        (.725,torso((-.04,.072,.359),(-6,2,-4),(-8,17,-4),(-9,32,-8),(-6,8,-6),(-5,-5,-6),(63,109),(-79,72))),
        (.931,torso((-.023,.041,.692),(-5,10,0),(-5,22,1),(-5,25,4),(-3,14,4),(-3,7,5),(37,94),(-48,38))),
        (1.107,torso((.008,-.018,.853),(2,0,0),(1,-4,2),(2,-6,2),(-3,-5,0),(-4,-3,-3),(4,18),(-14,10))),start=seat)
    feet(r,'R',t,d,(.474,seat.ctrl['Rf']),(.634,foot(.276,.242,.177,-19,-4,(.891,.48,.16))),(.803,home['R']),start=seat)
    feet(r,'L',t,d,(.683,seat.ctrl['Lf']),(.855,foot(-.227,.366,.246,8,19,(-.68,.72,.24))),(1.081,home['L']),start=seat)
    paper(r,t,(.44,seat.p['sheet'],(-6,13,-5),1),(.655,(-.049,.672,.41),(2,-19,12),1),(.845,(-.103,.813,.247),(-8,23,-6),1),(1.045,(-.046,.872,.008),(-16,0,0),1),(1.129,(-.046,.872,.008),(-16,0,0),0),(d,stand.p['sheet'],euler(stand.r['sheet']),0))
    for k,s in sides.items():
        hands(r,k,t,d,(.46,seat.ctrl[k]),(.652,pen(k,v(.558*s,.267,.513),v(-.223*s,.957,.259),v(-.51*s,.777,-.267),(.69*s,-1,-.3),-1,14)),
            (.889,pen(k,v(.529*s,.354,.612),v(.54*s,.44,-.74),v(.73*s,.42,-.56),lift=2,reach=9)),(1.067,drag(k,.08)),start=seat)
    return r

def hurt(t):
    d=.45
    r=act(t,d,
        (.095,torso((-.057,-.071,.779),(-7,-4,-4),(-9,-15,-9),(-13,-15,-11),(-7,-18,-6),(-3,-15,-6),(71,122),(-23,16))),
        (.182,torso((-.041,-.055,.769),(-5,0,-2),(-6,6,-3),(-7,9,-1),(-12,3,-8),(-5,-3,-2),(59,105),(-27,18))),
        (.26,torso((.008,-.004,.78),(1,6,1),(3,13,4),(6,17,8),(-10,15,-5),(-1,16,4),(8,16),(-22,19))),
        (.332,torso((.014,.006,.822),(2,4,1),(3,8,4),(4,11,6),(-4,13,-2),(0,12,5),(2,5),(-16,9))))
    for k in sides:r.foot(k,home[k])
    hands(r,'R',t,d,(.107,pen('R',v(.649,.208,1.445),v(.14,.65,.85),v(.41,.86,.22),lift=34,reach=12)),
        (.197,pen('R',v(.406,.524,1.667),v(-.85,.44,.04),v(-.93,.43,.22),(.79,-.34,-.62),36,39)),
        (.276,pen('R',v(.48,.691,1.452),v(-.96,.34,-.12),v(-.95,.28,.12),(.92,-.21,-.49),23,26,1.09)),
        (.352,pen('R',v(.558,.439,.983),v(.34,.86,-.38),v(.09,.91,-.14),lift=8,reach=15)))
    hands(r,'L',t,d,(.161,pen('L',v(-.678,-.121,.888),v(-.832,-.23,-.512),v(-.45,-.35,-.81),lift=5)),(.33,drag('L',.47)))
    return r
