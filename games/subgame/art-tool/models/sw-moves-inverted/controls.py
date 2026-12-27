"""Use the supplied control rig directly. Its curve library was not bundled.
Only the time-zero neutral values are needed to instantiate the bind pose."""
import sys, types
import numpy as np
def start(t,keys,period):
    return {-2:(-.07344454,.00690237),-4:(-.14537276,.02608535),-7:(-.24954868,.07289418),-9:(-.31595265,.11279595)}.get(t,keys[0][1:])
sys.modules['refs.rig']=types.SimpleNamespace(curve=start)
from refs.motion import *
from copy import deepcopy
from functools import lru_cache
from math import acos, degrees, atan2

lengths=dict(notice=24,drop=87,**{'drop-hold':30},hurt=18,leap=51,**{'leap-hold':24},cling=108,arrives=21,climb=30,open=66,killed=48,die=90,creeps=48)
ceiling_clips=list(lengths)[:4]+['arrives']
loops=('creeps','cling')
def quat(R): # w first
    i=np.argmax([np.trace(R),*R.diagonal()])-1
    q=np.empty(4)
    if i==-1:
        q[0]=.5*sqrt(1+np.trace(R))
        q[1:]=V(R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1])/(4*q[0])
    else:
        j,k=(i+1)%3,(i+2)%3
        q[i+1]=.5*sqrt(1+2*R[i,i]-np.trace(R))
        q[0]=(R[k,j]-R[j,k])/(4*q[i+1])
        q[j+1]=(R[j,i]+R[i,j])/(4*q[i+1])
        q[k+1]=(R[k,i]+R[i,k])/(4*q[i+1])
    return q
def matrix(q):
    w,x,y,z=unit(q)
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def align(a,b):
    u,v,w=np.cross(a,b)
    k=np.array([[0,-w,v],[w,0,-u],[-v,u,0]])
    return I+k+k@k/max(1+a@b,1e-10)
def place(f,R=I,d=O,centre=O):
    f=deepcopy(f)
    for n in f.p:
        if n!='root':f.put(n,R@(f.p[n]-centre)+centre+d,R@f.r[n])
    return f
def body(p,a,b,c,n,h,roll=0):
    f=Pose()
    f.trunk(V(*p),*[rz(roll)@(rx(r) if np.isscalar(r) else r) for r in (a,b,c,n,h)])
    return f
def hair(f,r=I,tip=None,offset=O,shift=O):
    p=f.pt('head',0,.007,.204)+offset
    if tip is None:tip=r
    f.put('hair1',p,r)
    f.put('hair2',p+(r-tip)@V(.026,-.169,.082)+shift,tip)
def hem(f,r=I,d=O,drift=0):
    p=f.pt('hips',0,0,-.079)+d
    for i,n in enumerate(['gownF','gownB']):f.put(n,p,r@rz(drift*(1-2*i)))
def reach(f,k,w,d,n,h,l=0,r=0,c=0):
    f.chain(k,True,w,d,n,h,l,r,c)
def leg(f,k,w,d,n,h,c=0):
    f.chain(k,False,w,d,n,h,curl=c)
def extend(f,k,arm):
    s=sides[k]
    if arm:return f.pt('shoulder'+k,.139*s,0,.014)
    return f.pt('hips',s*.081)
def tipset(f,k,arm):
    return [j+k for j in (['arm','fore','hand','fingers'] if arm else ['leg','shin','foot','toes'])]
def extract(f):
    # IK wrist and ankle targets, pole frames and world-space orientation controls
    a={'p':f.p['hips']}
    for n in ['hips','spine','chest','neck','head']:
        a[n]=quat(f.r[n])
    for n in ['gownF','gownB','hair1','hair2']:
        a[n]=quat(f.r[n])
        a['p'+n]=f.p[n]-(f.pt('head',0,.007,.204) if n.startswith('hair') else f.pt('hips',0,0,-.079))
    for k in sides:
        sh='shoulder'+k
        a[sh]=quat(f.r['chest'].T@f.r[sh])
        for arm in [True,False]:
            n,m,w,j=tipset(f,k,arm)
            a[w]=quat(f.r[w]);a[j]=quat(f.r[w].T@f.r[j])
            a['p'+w]=f.p[w]
            a[n]=quat(frame(f.p[w]-f.p[n],f.r[n][:,2]))
    return a
def solve(a):
    f=Pose()
    f.trunk(a['p'],*[matrix(a[n]) for n in ['hips','spine','chest','neck','head']])
    for n in ['gownF','gownB','hair1','hair2']:
        f.put(n,a['p'+n]+(f.pt('head',0,.007,.204) if n.startswith('hair') else f.pt('hips',0,0,-.079)),matrix(a[n]))
    for k in sides:
        sh='shoulder'+k
        f.r[sh]=f.r['chest']@matrix(a[sh])
        for arm in [True,False]:
            n,m,w,j=tipset(f,k,arm)
            A=extend(f,k,arm)
            q=a['p'+w]-A
            l,b=(AH,BH) if arm else (AL,BL)
            axis=unit(q)
            R=matrix(a[n]);M=align(R[:,0],axis)@R
            D=min(max(norm(q),abs(l-b)+.026),l+b-.00015)
            f.err[n]=abs(norm(q)-D)
            x=(l*l-b*b+D*D)/(2*D)
            E=A+x*axis+sqrt(max(0,l*l-x*x))*M[:,1]
            B=A+D*axis
            f.put(n,A,frame(E-A,M[:,2]))
            f.put(m,E,frame(B-E,M[:,2]))
            f.put(w,B,matrix(a[w]))
            f.put(j,f.pt(w,.106 if arm else .148,0,.023),f.r[w]@matrix(a[j]))
    return f

class Track:
    def __init__(self,keys,delay=None):
        # Time offsets on individual controls. Cubic Hermite between breakdowns,
        # tangent broken to zero at extrema, equal-valued holds and end poses.
        self.tr={}
        z=[(t,extract(p)) for t,p in keys]
        for k in z[0][1]:
            times=np.array([t+(delay(t,k) if delay and i and i<len(z)-1 else 0) for i,(t,a) in enumerate(z)])
            P=np.array([a[k] for t,a in z])
            assert min(np.diff(times))>0,(k,times)
            rot=P.shape[1]==4
            if rot:
                for i in range(1,len(P)):
                    if P[i]@P[i-1]<0:P[i]*=-1
            slope=np.diff(P,axis=0)/np.diff(times)[:,None]
            v=np.zeros_like(P)
            a,b=slope[:-1],slope[1:]
            v[1:-1]=np.where(a*b>0,2*a*b/np.where(abs(a+b)>1e-9,a+b,1),0)
            if rot:
                va=np.linalg.norm(a,axis=1)[:,None];vb=np.linalg.norm(b,axis=1)[:,None]
                v[1:-1]=(a*vb+b*va)/(va+vb+1e-9)
                v-=(v*P).sum(1)[:,None]*P
            self.tr[k]=(times,P,v)
    def __call__(self,t):
        out={}
        for k,(T,p,v) in self.tr.items():
            i=min(max(1,T.searchsorted(t)),len(T)-1)
            a,b=T[i-1:i+1];x=min(max((t-a)/(b-a),0),1)
            out[k]=mix(p[i-1],p[i],smooth(x))+(b-a)*x*(1-x)*((1-x)*v[i-1]-x*v[i])
        if hasattr(self,'sweep'):
            start,end=self.sweep
            u=max(0,min(1,(t-start)/(end-start)))
            out['pfootR'][0]-=.108*sin(pi*u**1.38)**2
        return solve(out)
def lag(t,k):
    return (3 if 'hair' in k else 2.6 if 'gown' in k else 1.7 if k in ['head','neck'] else 1 if k=='chest' else .5 if k=='spine' else 2 if k.startswith(('hand','foot','toes','fingers')) else 1.35 if k.startswith(('phand','pfoot')) else .85 if k.startswith(('arm','leg')) else 0)
def board(f,k,arm):
    s=sides[k]
    w=('hand' if arm else 'foot')+k
    if arm:
        reach(f,k,bind.p[w],bind.r[w][:,0],Z,V(1.03*s,.64,-2.55),-9*s-.58149,5)
    else:
        leg(f,k,bind.p[w],bind.r[w][:,0],Z,V(1.18*s,-.85,-2.51))
def flax(f,air=0,lag=0):
    f.wind(air,lag)
    for n in ['gownF','gownB']:f.p[n][2]=min(f.p[n][2],f.p['hips'][2]+.056)
    f.p['hair1'][2]=min(-.178,f.p['hair1'][2])
    return f
def attention(x):
    f=deepcopy(bind)
    f.trunk(bind.p['hips']+V(-.043*x,.014*x,-.021*x),bind.r['hips'],rz(1.706-6*x)@rx(90.706),rz(-9.965-7*x)@rx(80.71+11*x)@ry(4.89+9*x),rz(-5)@rx(86+8*x)@rz(13+62*x),rz(3.56)@rx(88.74+14*x)@rz(28.69+137*x))
    for k in sides:board(f,k,False)
    board(f,'R',True)
    reach(f,'L',V(.603-.153*x,-.426-.202*x,-.046-.263*x),V(.72-.44*x,-.695,-.63*x),Z-.35*x*X,V(1,.64,-2.55),-10+9*x,5+14*x,16*x)
    flax(f,-19*x,5*x)
    f.r['hair1']=ry(-91*x)
    return f
def sting(x,phase):
    f=body((-.034-.151*x,.24-.036*x,-.206-.097*x),rz(10+13*x)@rx(101)@ry(-5+16*x),rz(2+8*x)@rx(91)@rz(29*x),rz(-10-23*x)@rx(81)@rz(39*x),rx(84)@rz(52*x),rz(4-17*x)@rx(89+13*x)@rz(29+65*x))
    board(f,'R',True);board(f,'L',False)
    reach(f,'L',V(.603+.012*x,-.426+.36*x,-.046-.633*x),V(.72,-.695+.85*x,-1.05*x),Z-.55*x*Y,V(1,.65,-2.55),-10-12*x,5+13*x,23*x)
    leg(f,'R',V(-.508-.283*x,.639-.21*x,-.05-.482*x),V(-.97,.24+.54*x,-.62*x),Z+.52*x*Y,V(-1.18,-.85,-2.51),14*x)
    return flax(f,phase,12*x)
def letgo(stage):
    if stage==0:
        f=body((-.083,.28,-.244),rz(14)@rx(103),rz(3)@rx(103),rz(-16)@rx(109)@rz(-16),rx(104)@rz(-13),rz(8)@rx(98)@rz(11))
    elif stage==1:
        f=body((-.081,.295,-.265),rz(14)@rx(104),rz(4)@rx(105),rz(-14)@rx(110)@rz(-18),rx(107)@rz(-17),rz(6)@rx(102)@rz(7))
    else:
        f=body((-.02,.421,-.522),rx(117),rx(118),rx(127)@rz(-15),rx(126)@rz(-19),rx(117)@rz(-27))
    for k,s in sides.items():
        board(f,k,False)
        if k=='R' and stage!=2:board(f,k,True)
        elif stage==2:
            reach(f,k,V(s*(.495-.012*s),-.175-.215*(-s),-1.285-.26*s),V(.16*s,-.34,-1),V(-s,-.45,.1),V(s,.63,-.73),13,-2,13)
        else:
            reach(f,k,V(.355-stage*.023,-.284,-1.107-.022*stage),V(.15,-.13,-1),V(-1,-.23,-.09),V(1,.43,-1.8),3,-7,10)
    z=f.pt('head',0,.007,.204)[2]
    hair(f,rx(-12-9*stage),rx(-20-10*stage)@ry(-14*stage))
    hem(f,rx(5+4*stage),Z*.015)
    return f
def plummet(mode,tw=0,pull=0):
    spread=mode=='fan'
    hug=mode=='hug'
    f=body((-.028,.785,-.945+pull),rz(10)@rx(173),rx(179),rx(181)@rz(tw),rx(174)@rz(tw+pull*130),rx(187 if not hug else 167)@rz(tw+pull*340))
    for k,s in sides.items():
        r=bind.r['foot'+k]@ry(-48)
        leg(f,k,bind.p['toes'+k]-r@V(.148,0,.023),r[:,0],r[:,2],V(s,-.72,-.37),48)
        if spread:
            reach(f,k,V(.885*s,.554-.054*s,-1.714-.062*s),V(.32*s,-.65,-1),V(-s,-.54,.05),V(s,.83,-.21),26,3,-6)
        elif hug:
            reach(f,k,V(.228*s,.441+pull*.44,-2.050-.106*s+pull),-s*X,Y,V(s,-.57,.18),26,-7,9)
        else:
            reach(f,k,f.p['chest']+rz(-tw)@V(s*.325,-.059,-1.071),V(.21*s,-.06,-1),V(-.54*s,-1,.01),V(s,.43,-.12),32,-5,2)
    hair(f,rx(-135)@rz(tw/2),ry(-44+tw*.63)@rx(-135)@rz(4),Y*.073-Z*.095)
    f.p['hair2']=f.p['hair1']+X*.022
    hem(f,rx(35)@rz(-4+tw*.31),Z*.05+Y*.158)
    return f
def hoist(phase):
    if phase==0:
        f=body((.008,.49,-.643),rx(126),rx(117),rx(132),rx(145),rx(123)@rz(20))
    else:
        f=body((-.03,.271,-.343),rx(102),rx(94),rx(86),rx(84),rx(82)@rz(36))
    for k,s in sides.items():
        board(f,k,False)
        if phase==0:
            reach(f,k,V(s*.826,.11,-1.248+.126*s),V(s,-.53,.3),Z-.15*Y,V(s,1,-1.66),-2,-2)
        elif s<0:board(f,k,True)
        else:reach(f,k,V(.62,-.297,-.239),V(.86,-.45,-.13),Z,V(1,.54,-2),-8,3)
    if phase:return flax(f,13,2)
    hair(f,rx(-53),ry(-18)@rx(-53));hem(f,rx(13))
    return f
def arrival(i):
    f=[lambda:body((-.024,-.389,-1.10),-6,3,8,5,rx(-14)@rz(34)),
       lambda:body((-.019,-.068,-.967),29,37,45,41,rx(19)@rz(41)),
       lambda:body((-.041,.194,-.442),78,76,75,82,rx(75)@rz(36))][i]()
    for k,s in sides.items():
        board(f,k,True)
        if i==0:leg(f,k,V(.372*s,-.13+.099*s,-2.054+.041*s),V(.4*s,.56,-1),Y,V(s,-1,-.12),9)
        if i==1:leg(f,k,V(.52*s,.518+.139*s,-1.331+.16*s),V(.68*s,1,-.23),Z,V(s,-.67,-1.6),5)
        if i==2:leg(f,k,bind.p['foot'+k]+V(.068*s,.001,-.24+.114*s),bind.r['foot'+k][:,0],Z,V(s,-.85,-2.51))
    if i==2:return flax(f,8,6)
    hair(f,rx(-34+i*29),rz(-33+28*i)@rx(13+i*3),Z*(.031)-Y*.042)
    hem(f,rx(21-i*12),Y*.136-Z*.138)
    return f
def ball(t=0,warning=False):
    q=2*pi*t/108
    h=1 if warning else 0
    f=body((0,.211,.538),rx(136),rx(100),rx(55)@rz(-8),rx(28)@rz(-14),rx(-4)@rz(-16))
    for k,s in sides.items():
        leg(f,k,V(.302*s,.442+.031*s,.878+.047*s),V(-.14*s,1,.52+.33*s),V(-.15*s,.3,-1),V(.6*s,-1,.79),16)
        reach(f,k,V(.186*s,-.129+.018*s,1.145+.102*s),V(-s,.22,-.05),V(-.1,-.15,-1),V(.92*s,-1,-.38),14,-21,-25)
    hair(f,rx(-65),ry(-29)@rx(-52)@rz(-30))
    hem(f,rx(37)@rz(6),Y*.033)
    if warning:
        f=place(f,ry(-43)@rz(24),V(.028,.092,.704),V(0,0,.81))
        f=place(f,I,Z*(1.1-f.p['chest'][2]))
    else:
        # Wrapped in a single slow oscillation, the tips following the turn.
        for n,dt in [('hair1',.16),('hair2',.42),('gownB',.29),('gownF',.26)]:
            f.r[n]=rz(6*(sin(q-dt)-sin(q)))@f.r[n]
        f=place(f,rz(6*sin(q)),Z*(.0967-.008*cos(q)),V(0,0,.8))
    return f
def dart(phase,grip=0):
    f=body((-.014,-.106,1.069),rx(93),rx(86),rx(78),rx(81),rx(109)@rz(-16))
    if phase==2:
        f=body((.017,-.192-grip*.205,.902-.045*grip),rx(111+17*grip),rx(86+9*grip),rx(62-13*grip),rx(68-17*grip),rx(52-13*grip)@rz(-28-27*grip))
    for k,s in sides.items():
        if phase<2:
            leg(f,k,V(.386*s,.765-.045*s,1.06+.131*s),V(.41*s,1,.17*s),Z,V(.75*s,-.26,1),5)
        else:
            leg(f,k,V((.459-.055*grip)*s,.016-.56*grip-.422*grip**3+.039*s,1.324-.028*grip+(.13-.102*grip)*s),V(-.56*s,-.36-.64*grip,.71-.66*grip),V(-s,.15,-.31),V(1.42*s,-.89,-.16-.25*grip),-18)
        if phase==0:
            reach(f,k,V(.775*s,-1.066+.033*s,1.25+.129*s),V(.45*s,-1,.21),V(-s,-.2,.1),V(s,.52,-.45),37,-1,2)
        if phase==1:
            reach(f,k,V(.221*s,-1.426,1.259+.076*s),V(-.26*s,-1,.05),V(-s,.15,.16),V(s,.12,-.42),29,-12,-23)
        if phase==2:
            reach(f,k,V(.23*s,-1.335-.112*grip,1.082+.114*s-.1*grip),V(-s,-.38,-.09),Y,V(s,.22,-.43),22,-14,-17)
    hair(f,rx(-28),ry(-39)@rx(-74)@rz(-11),-Y*.068+Z*.013)
    if phase!=2:ankles(f)
    if phase==2:hair(f,rx(-57),ry(-36)@rx(-59)@rz(-19),Z*.035-Y*.028)
    hem(f,rx(34)@rz(-9),Y*.073,1)
    return f
def fold(grip=0):
    f=body((0,-.031-.151*grip,.734),rx(126),rx(98),rx(58)@rz(-6),rx(46),rx(21)@rz(-20))
    for k,s in sides.items():
        reach(f,k,V(.579*s,-.58-.176*grip,1.245+.084*s),V(-.19*s,.33,1),V(-s,-.09,.12),V(s,-1,.1),11,-21,-21)
        leg(f,k,V(.454*s,.097-.25*grip,1.124+.08*s),V(-.24*s,.47,1),V(-.38*s,.57,-.42),V(1.14*s,-.72,.04),-8)
    hair(f,rx(-58),ry(-41)@rx(-61)@rz(-21),Z*.042)
    hem(f,rx(46),Y*.069)
    return f
def ankles(f):
    for k,s in sides.items():
        for n in ['foot','toes']:
            f.r[n+k]=f.r[n+k]@rx(-86*s)
def windup():
    f=body((0,.232,1.184),rx(116),rx(95),rx(73),rx(56),rx(41)@rz(18))
    for k,s in sides.items():
        reach(f,k,V(.651*s,-.414-.054*s,1.6+.078*s),V(-.12*s,-.7,1),V(-s,.2,.32),V(s,.3,-1.4),6,-12,-12)
        leg(f,k,V(.483*s,.697+.076*s,1.581+.091*s),V(.47*s,1,.21),V(.23*s,-.27,1),V(.95*s,-.91,.14),3)
    hair(f,rx(-36),ry(-35)@rx(-58)@rz(-13),Z*.027)
    hem(f,rx(34),Y*.064)
    ankles(f)
    return f
def sky():
    f=place(bind,rx(-5),Z*1.328)
    hair(f,rx(-12),ry(-23)@rx(-19))
    hem(f,rx(24)@rz(-8),Y*.049)
    return f
def plume(f,i):
    hair(f,rz(22)@rx(-35+i),rz(26)@ry(-37+2*i)@rx(-44)@rz(-15),-Y*.052+Z*.014)
def prone(phase=0,t=0):
    # on the back; legs and hands feel at staggered heights
    f=body((.006,.343,.133),rx(103),rx(88),rx(89),rx(87),rx(86)@rz(-9))
    if phase:
        d=[0,26,-19,9,-5][phase]
        f=body((.006,.343,.133),rx(103),rx(88),rx(89),rx(87)@rz(d*.33),rx(86)@rz(d))
    for k,s in sides.items():
        i=phase
        a=[.42,.639,.266,.592,.378][i]+s*[.076,.092,-.07,-.109,.104][i]
        b=[.612,.362,.729,.482,.61][i]+s*[.112,-.14,.044,.212,-.092][i]
        reach(f,k,V(s*a,-.216-.007*s+.081*sin(i*2+s),b),V(.21*s,-.32+.22*s,1),V(-s,-.26,.02),V(s,1.51,.294),9,-14,-13-4*s)
        d=[.783,.969,.554,.792,.935][i]+s*[.154,-.18,.097,-.217,.011][i]
        v=[.42,.27,.721,.45,.396][i]-s*[.069,-.12,.065,.147,.171][i]
        leg(f,k,V(s*(.472+.034*sin(i+s)),d,v),V(.28*s,.58+.24*s,1),V(s*.04,.61,-.63),V(.79*s,-.36,1),9)
    plume(f,i)
    hem(f,rx(49+2*i)@rz(-4),Y*.061-Z*.039)
    return f
def sword(state):
    f=prone()
    press=state==1
    for k,s in sides.items():
        if state in (0,1):
            v=.118*s
            z=(.543 if press else .739)+v
            reach(f,k,V(.172*s,-.117-z*.48,z),V(-s,.15,.045),Y+.48*Z,V(s,.09,-.27),10,-16,-49)
        else:
            reach(f,k,V(.57*s,-.368+.124*s,.186+.099*s),V(.78*s,-.75,.36),Z,V(s,.85,.18),2,-2,-6)
            leg(f,k,V(.423*s,1.09+.058*s,.085),V(.43*s,1,.31),Z,V(.92*s,-.1,.47))
    f.r['head']=rx(92)@rz([16,26,-31][state])
    plume(f,state)
    return f
def fade(i):
    f=prone()
    f.r['head']=rx(90)@rz(-7 if i<2 else 1)
    for k,s in sides.items():
        if i==0:
            reach(f,k,V(.217*s,-.262-.108*s,.767+.031*s),V(-.24*s,-.16,1),V(-s,0,0),V(s,.6,-.56),12,-27,-16)
        elif i==1:
            reach(f,k,V(.704*s,-.232+.208*s,.397-.097*s),V(.81*s,-.34,.58),Z-.2*s*X,V(s,1.55,.176),3,-1,-7)
        else:
            reach(f,k,V(.819*s,-.238+.079*s,.036),V(.82*s,-.43+.21*s,-.169),Z,V(s,.99,.212),-2,1,3)
        if i!=0:
            leg(f,k,V(.391*s,1.07+.053*s,.214) if i==1 else V(.463*s,1.133+.028*s,.042),V(.61*s,1,.45 if i==1 else -.182),Z,V(.98*s,-.04,.73 if i==1 else .309))
    r=[-53,-49,-46,-4,11][i]
    if i<3:plume(f,i)
    else:hair(f,rz(15 if i==3 else 0)@rx(r),ry([-54,-51,-47,-18,7][i])@rx(r)@rz(-5),-Y*.028)
    hem(f,rx([49,47,42,4,-20][i])@rz(-4),Y*.061-Z*.039)
    return f
def climb(i):
    p=[(.052,.241,.248),(.043,.022,.398),(-.048,-.042,.384),(-.047,-.04,.327),(0,-.025,.889)][i]
    b=[(87,54,27,17,13),(48,16,6,-11,-27),(28,5,-9,-17,-33),(32,8,-4,-14,-27),(-3,0,4,-6,-18)][i]
    f=body(p,*[rx(t)@rz([15,19,-9,-12,8][i]*(.3+.16*j)) for j,t in enumerate(b)])
    for k,s in sides.items():
        if i==0:
            leg(f,k,V(.4*s,.626+.068*s,.255),V(.72*s,1,-.19),-Z,V(s,-.42,.9))
            reach(f,k,V(.632*s,-.23+.148*s,.572+.157*s),V(.43*s,.51,1),V(-s,.17,-.1),V(s,-1,-.68),14,-15,-9)
        elif i<4:
            leg(f,k,V(.282*s,.133+.085*s,.05),V(.65*s,1,0),-Z,V(s,.94,.28))
            reach(f,k,f.pt('chest',.41*s,-.11,.915-.041*s-.087*(i==1)),V(.2*s,.09,1),V(-s,.29,.1),V(s,-.78,.12),32,-12,-9)
        else:
            leg(f,k,V(.282*s,.133+.085*s,.05),V(.65*s,1,0),-Z,V(s,1,.15))
            reach(f,k,V(.377*s,.126+.028*s,2.065),V(.21*s,.04,1),V(-s,.22,.12),V(s,-.8,.1),47,-2,2)
    hair(f,rx(-47),ry(-52)@rx(-42)@rz(-8),Z*.059-Y*.04)
    hem(f,rz(-12)@rx(5+4*i),Y*(.119-.021*(i==4))-Z*(.058+.065*(i==4)))
    return f
def creeps(t):
    t=t%48
    def beat(dt=0):return cos(2*pi*(t-dt-8)/48)
    M=rx(90)@rz(180)
    f=body((-.043*beat(),.247,.158+.009*beat(4)),rz(7*beat())@M,rz(3*beat(2))@M,rz(-8*beat(4))@rx(92)@rz(180+7*beat(3)),rx(86)@rz(135+8*beat(5)),rx(81)@rz(78+12*beat(7)))
    for k,s in sides.items():
        for arm in [True,False]:
            u=(t-(24 if s<0 else 0)-(21 if not arm else 0))%48
            a=17 if arm else 27
            v=.95/30
            x=max(0,(u-a)/(48-a))
            h=sin(pi*x)**2
            y=v*(u-a*.5-48*x**3*(10+x*(-15+6*x)))
            if arm:
                reach(f,k,V(-s*(.503+.094*h),-.356+y-.076*h*sin(pi*x*2),.046+.586*h),rz(-s*(57-31*h))@rx(-69*h)@-Y,rz(-s*(57-31*h))@rx(-69*h)@-Z,V(-s,.5,3),3+h*8,4-19*h,18*h)
                f.r["arm"+k]=f.r["arm"+k]@rx(52*s)
            else:
                leg(f,k,V(-s*(.412+.124*h),.572+y,.05+.183*h),rz(s*(67+16*h))@Y,-Z,V(-1.27*s,-.78,2.21),15*h)
    hair(f,rz(17)@rx(-23)@ry(-72),ry(-30+3*beat(9))@rx(-42)@rz(-19),-Y*.063+Z*.043)
    hem(f,rx(72)@rz(-6*beat(6))@ry(180),Y*.133+Z*.036)
    return f

@lru_cache(None)
def get(clip):
    if clip=='creeps':return creeps
    if clip=='cling':return ball
    if clip=='notice':return Track([(0,bind),(7,attention(.38)),(24,attention(1))],lambda t,k:lag(t,k)*1.3)
    if clip=='hurt':return Track([(0,bind),(4,sting(1,17)),(8,sting(.78,32)),(14,bind),(18,bind)],lag)
    if clip=='drop':
        seq=[(0,bind),(2,bind),(12.6,letgo(0)),(18.6,letgo(1)),(22,letgo(2)),(28.5,plummet('fan')),(29.35,plummet('fan')),(32.4,plummet('hug')),(42,plummet('hang')),(51,plummet('hang',-12)),(68,plummet('hang',15)),(76,hoist(0)),(83,hoist(1)),(87,bind)]
        return Track(seq,lambda t,k:lag(t,k)*(.66 if t in (2,22,42,68,76,83) else 0))
    if clip=='drop-hold':return Track([(0,get('drop')(32.4)),(15,plummet('hug',-6,.123)),(19,plummet('hug',-6,.118)),(30,get('drop')(51))],lambda t,k:lag(t,k)*.75)
    if clip=='arrives':return Track([(0,arrival(0)),(8,arrival(1)),(14,arrival(2)),(19,bind),(21,bind)],lambda t,k:lag(t,k)*.64)
    if clip=='leap':
        load=ball(warning=True)
        return Track([(0,sky()),(5,windup()),(10.2,load),(18,place(load,rx(-2),O,load.p['chest'])),(27,dart(0)),(30,dart(1)),(33.6,dart(2)),(39,dart(2,.24)),(45,fold()),(51,ball())],lambda t,k:lag(t,k)*(.66 if t in (18,39) else .43 if t==27 else 0))
    if clip=='leap-hold':return Track([(0,get('leap')(33.6)),(9,dart(2,1)),(14,dart(2,.95)),(19,fold(.85)),(24,ball())],lambda t,k:lag(t,k)*.47)
    if clip=='open':return Track([(0,ball()),(11,prone(1)),(21,prone(2)),(33,prone(3)),(49,prone(4)),(66,prone())],lambda t,k:lag(t,k)+(1.3 if k.endswith('R') else 0))
    if clip=='killed':return Track([(0,prone()),(12,prone()),(16,sword(0)),(18,sword(1)),(31.5,sword(1)),(36,sword(0)),(48,sword(2))])
    if clip=='die':return Track([(0,prone()),(21,fade(0)),(28,fade(0)),(41,fade(1)),(54,fade(2)),(72,fade(3)),(90,fade(4))],lambda t,k:lag(t,k)+(2 if k.endswith('L') else 0))
    if clip=='climb':return Track([(0,prone()),(4,climb(0)),(9,climb(1)),(16,climb(2)),(27,climb(3)),(28.5,climb(3)),(30,climb(4))],lambda t,k:lag(t,k)*(.55 if t<27 else 0))
    raise ValueError(clip)
stops={'hair2':[V(x,y,.1768) for x,y in ((.79,-.35),(.67,-.6),(.45,-.06),(.16,-.24),(.36,-.466))],
       **{k:[V(x,y,.199) for x,y in ((-.3,.54),(-.17,.622),(.2,.48),(-.25,.35))] for k in ('gownF','gownB')}}
def pose(n,t=0):
    a=get(n)
    if n in ('leap','leap-hold'):a.sweep=(45,51) if n=='leap' else (19,24)
    f=a(t)
    # Thigh twist is independent of the knee pole. Unwind the top of
    # the sleeve as the legs come up to avoid inverting the hip seam.
    for k,s in sides.items():
        r=60 if s>0 else 66
        if n in ('climb','open','killed','die','leap','leap-hold','cling'):
            if n=='climb':r-= (38*smooth((t-8)/12)+25*smooth((t-27)/3))*(s<0)
            if n=="leap-hold":r-=(43 if s>0 else 61)*smooth((t-1)/5)*smooth((20-t)/4)
            if n=='leap':r*=smooth(t/8)
            if n=='die':r*=1-smooth((t-29)/21)
            if n=='killed':r*=1-smooth((t-36)/12)
            if n in ('leap','leap-hold'):
                if k=='R':r+=5*smooth((t-a.sweep[0])/3)*smooth((a.sweep[1]-t)/.64)
                h=sin(pi*max(0,min(1,(t-(45 if n=='leap' else 19))/(6 if n=='leap' else 5))))**2
                for j in ('gownF','gownB'):
                    if k=='L':
                        f.r[j]=rx(-12*h)@rz(-25*h)@f.r[j]
                        f.p[j]+=V(.031,-.022,0)*smooth((t-(45 if n=="leap" else 19))/2)*smooth(((51 if n=="leap" else 24)-t)/1.01)
                        if n=='leap':f.p[j]+=X*.091*sin(pi*max(0,min(1,(t-18)/8)))**2
            f.r['leg'+k]=f.r['leg'+k]@rx(s*r)
    if n=='leap':
        d=sin(pi*min(1,max(0,(t-5)/5.2)))**2
        f.p['hair1']-=Y*.083*d
        f.p['hair2']-=Y*.083*d
    if n=='killed':
        d=sin(pi*min(1,max(0,(t-37)/11)))**2
        for j in ['hair1','hair2']:f.p[j]-=Y*.05*d
    if n=='die':
        d=smooth((t-65)/25)
        for j,h in [('hair1',.047),('hair2',.061),('gownF',.052),('gownB',.044)]:
            f.p[j]-=Z*h*d
    if n=='leap' and t<27:
        f=place(f,I,Z*(1.1-f.p['chest'][2])*smooth((27-t)/8))
    if n=="arrives":f.p["gownB"]+=V(-.01,.009,.012)*smooth((4-t)/2.8)
    if n=="climb":
        f.p["gownB"]+=V(-.017,-.017,-.021)*smooth((t-28.5)/1.3)
        f.r['armR']=f.r['armR']@rx(-41*smooth((t-2)/3)*smooth((10-t)/3))
        f.r['legR']=f.r['legR']@rx(-18*smooth((t-28.5)/.5))
    if n=='hurt':
        for key in ('gownF','gownB'):f.p[key]-=Z*.019*sin(pi*min(1,t/10))**2
    if n=='creeps':
        f.r['legL']=f.r['legL']@rx(-12)
    if n in ('drop','drop-hold'):
        for k,s in sides.items():
            w='foot'+k
            r=f.r[w]
            b=bind.p['toes'+k]-r@V(.148,0,.023)
            leg(f,k,b,r[:,0],r[:,2],f.p['shin'+k]-f.p['leg'+k])
            f.r['toes'+k]=bind.r['toes'+k]
        if n=='drop' and (18.6<t<28.5 or 68<t<83):
            orig=[(f.p[j],f.r[j]) for j in ['hair1','hair2']]
            x=smooth((t-18.6)/9.9) if t<30 else smooth((83-t)/15)
            v=sin(pi*x)
            q=smooth((x-.41)/.59)
            r=rx(mix(-21 if t<30 else 0,225,x))@rz(4*x if t<30 else 13-9*x)
            tip=ry(-14*(1-x)-44*x if t<30 else -44*x)@rx(mix(-30 if t<30 else 0,225,x))@rz(4*x if t<30 else 13-9*x)
            hair(f,r,tip,(-Y*.092-Z*.086)*v+(Y*.073-Z*.095)*q)
            f.p['hair2']=mix(f.p['hair2'],f.p['hair1']+X*.022,x)
            u=ry(56*sin(pi*x**2))@rz((-26 if t<30 else 51)*v)
            f.p['hair2']+=(I-u)@tip@V(.026,-.169,.082)
            f.r['hair2']=u@tip
            fac=smooth((t-18.6)/2.8) if t<30 else smooth((t-68)/3)*smooth((83-t)/3)
            for j,(p,w) in zip(['hair1','hair2'],orig):
                a,b=quat(w),quat(f.r[j])
                f.put(j,mix(p,f.p[j],fac),matrix(mix(a,b if a@b>0 else -b,fac)))
    if n=='drop':
        # Wrist follows the failing grip before the palm opens.
        q=-13*smooth((t-32.4)/2.1)*smooth((39-t)/5)
        r=f.r['handL']
        f.r['handL']=r@rx(q)
        f.p['fingersL']=f.pt('handL',.106,0,.023)
        f.r['fingersL']=f.r['handL']@r.T@f.r['fingersL']
    if n in ceiling_clips:
        # The hem and tip locks follow the boards when their trailing edge lands.
        for bone in ['hair2','gownF','gownB']:
            if bone=='hair2':
                bound=-.178
            else:bound=-.204
            if f.p[bone][2]>bound:f.p[bone][2]=bound
            cap=max((f.r[bone][2]@u for u in stops[bone]))
            f.p[bone][2]=min(f.p[bone][2],-cap-.001)
    return f
if __name__=='__main__':
    for n,e in lengths.items():
        fs=[pose(n,t) for t in range(e+1)]
        print(n,min(f.p['hips'][2] for f in fs),max(f.p['hips'][2] for f in fs))
