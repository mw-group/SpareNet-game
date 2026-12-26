"""World space controls and two-link IK. A control frame stores the deformed
joint centre and its rotation relative to the bind frame. Blender bakes the
relative matrices after all reach and palm constraints are evaluated.
"""
from sculpture import *
X,Y,Z=np.eye(3);O=v(0,0,0);I=np.eye(3)
def spin(n,ang):
    x,y,z=unit(n);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    a=np.deg2rad(ang)
    return I+sin(a)*K+(1-cos(a))*(K@K)
def Rx(a):return spin(X,a)
def Ry(a):return spin(Y,a)
def Rz(a):return spin(Z,a)
def basis(d,n):
    d=unit(d);b=unit(np.cross(d,n))
    return np.stack([d,np.cross(b,d),b],1)
def aim(a,b):
    q=np.cross(unit(a),unit(b))
    return spin(q,np.rad2deg(np.arctan2(norm(q),unit(a)@unit(b))))
def interpolate(r,t,w):
    D=t@r.T;n=v(D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1])
    return spin(n,w*np.rad2deg(np.arctan2(norm(n),np.trace(D)-1)))@r
def ik(a,b,hint,r1,r2):
    axis=unit(b-a)
    d=np.clip(norm(b-a),abs(r1-r2)+.012,r1+r2-.00008)
    z=(r1*r1+d*d-r2*r2)/(2*d)
    pole=unit(hint-axis*(hint@axis))
    return a+axis*z+pole*np.sqrt(max(0,r1*r1-z*z)),a+axis*d
bones={}
def bone(n,parent,a,b):bones[n]=(parent,a,b)
bone('root',None,O,-Y*.18);bone('all','root',O,.25*Z)
q='all';a=v(0,.004,.929)
for n,b in zip(('hips','spine','chest','neck','head'),[v(0,.029,1.084),v(0,.048,1.26),v(-.016,-.056,1.445),v(-.051,-.163,1.466),v(-.063,-.182,1.63)]):
    bone(n,q,a,b);a=b;q=n
for k,s in sides.items():
    L=v(s*.093,.001,.929);K=v(s*.096,-.05,.514);F=v(s*.1,.014,.121)
    bone('leg'+k,'hips',L,K);bone('shin'+k,'leg'+k,K,F);bone('foot'+k,'shin'+k,F,F+v(.058*s,-.17,-.084))
    A=v(s*.179,.009,1.414+.022*s);E=v(s*.225,.07,1.197+.008*s)
    W=v(s*.321+.011,-.087+.015*s,.884+.01*s)
    G=W+v(s*.044,-.034,-.089);D=G+v(s*.017,-.014,-.045)
    bone('shoulder'+k,'chest',v(.032*s,.006,1.393),A)
    bone('arm'+k,'shoulder'+k,A,E);bone('fore'+k,'arm'+k,E,W)
    bone('hand'+k,'fore'+k,W,G);bone('fingers'+k,'hand'+k,G,D)
    bone('fingers2'+k,'fingers'+k,D,D+v(.015*s,-.02,-.04))
    T=W+v(.061*s,-.025,-.012)
    bone('thumb'+k,'hand'+k,T,T+v(.058*s,-.048,-.021))
for name,y in [('wave',0.),('wake',.745)]:bone(name,'root',y*Y,y*Y+.075*Z)
def direction(n):return bones[n][2]-bones[n][1]
def size(n):return norm(direction(n))

class Pose:
 def __init__(f):
    f.P={n:a for n,(parent,a,b) in bones.items()};f.R={n:I for n in bones}
    f.sc={n:v(1,1,1) for n in bones}
 def fk(f,n,R=None):
    p,a,b=bones[n];f.P[n]=f.P[p]+f.R[p]@(a-bones[p][1]);f.R[n]=f.R[p] if R is None else R
 def torso(f,hip=I,back=I,chest=I,neck=I,head=I,shift=O):
    f.P['all']=shift
    for n,r in zip(('hips','spine','chest','neck','head'),(hip,back,chest,neck,head)):
        f.fk(n,r)
    for k in sides:
        for n in ['leg','shin','foot','shoulder','arm','fore','hand','fingers','fingers2','thumb']:f.fk(n+k)
 def legs(f,k,pos,rot,hint):
    l,s,t=['leg'+k,'shin'+k,'foot'+k]
    A=f.P[l]
    B,C=ik(A,pos,hint,size(l),size(s))
    f.P[s]=B;f.P[t]=C
    f.R[l]=aim(direction(l),B-A);f.R[s]=aim(direction(s),C-B);f.R[t]=rot
 def reach(f,k,wrist,fingers,palm,pole,lift=24,retract=0,curl=0,twist=.58,turn=0,slide=(0,0,0)):
    s=sides[k];C,A,B,H,F,D,T=[n+k for n in ('shoulder','arm','fore','hand','fingers','fingers2','thumb')]
    f.fk(C,f.R['chest']@Rz(s*retract)@Ry(-s*lift))
    f.fk(A)
    a=f.P[A]=f.P[A]+f.R["chest"]@(v(*slide)*v(s,1,1))
    e,w=ik(a,wrist,pole,size(A),size(B))
    f.P[B]=e;f.P[H]=w
    def swing(n,way,ref):
        return aim(ref@direction(n),way)@ref
    u=swing(A,e-a,f.R[C])
    f.R[A]=spin(e-a,turn*s)@u
    Hmat=basis(fingers,palm)@basis(direction(H),-Y).T
    if palm@Z<-.98:Hmat=basis(fingers,palm)@basis(v(.278*s,-.255,-.926),v(-.371*s,-.918,.142)).T
    lo=swing(B,w-e,f.R[A]);hi=swing(B,w-e,Hmat)
    f.R[B]=interpolate(lo,hi,twist) if not curl>25 else spin(w-e,42*s)@hi
    f.R[H]=Hmat
    axis=unit(np.cross(fingers,palm))
    f.fk(F,spin(axis,curl)@Hmat)
    f.fk(D,spin(axis,curl*2.12)@Hmat)
    f.fk(T,spin(unit(fingers),-s*curl*.96)@Hmat)
 def pool(f,r,h,wr=.86,wh=.001,lag=0,hide=False):
    f.sc['wave']=v(r,r,h/.07);f.sc['wake']=v(wr,wr,wh/.032)
    f.P['wake']=Y*(.745+lag)-Z*(.06 if hide else 0)
 def palette(f):
    return {n:np.column_stack((f.R[n]@np.diag(f.sc[n]),f.P[n]-f.R[n]@(f.sc[n]*a))) for n,(_,a,b) in bones.items()}
 def skin(f,m):
    mats=f.palette()
    mat=np.array([sum(mats[k]*t for k,t in q.items()) for q in m.w])
    return mat[:,:,3]+np.einsum('ijk,ik->ij',mat[:,:,:3],m.xyz)
 def shift(f,z):
    for n in bones:
        if n not in ('root','wave','wake'):f.P[n]=f.P[n]+Z*z

def testpose(mode):
 f=Pose()
 if mode=='prone':
    f.torso(Rx(85),Rx(76),Rx(74),Rx(56),Rx(51))
    for k,s in sides.items():
        f.legs(k,v(.204*s,.803,1.025),Rx(67),v(.47*s,0,-1))
        f.reach(k,v(s*.32,-1.107, .814),v(s*.05,-1,-.027),-Z,v(s*.75,0,-.55),29,-5,slide=(.094,-.087,.015))
    f.shift(-.778)
 elif mode=='face':
    f.torso(I,Rx(0),Rx(-33),Rx(-31),Rx(-18))
    for k,s in sides.items():
        f.reach(k,v(s*.253,-.41,1.61),v(.17*s,-1,.035),-Z,v(.67*s,.44,-1),4,-5,twist=.51,slide=(.028,0,0))
    f.shift(-1.573)
 elif mode=='rise':
    f.torso(I,Rx(8),Rx(15),Rx(7),Rx(7))
    for k,s in sides.items():
        f.reach(k,v(s*.306,-.223,2.106),v(-.06*s,0,1),v(-s*.27,-1,.12),v(s,.51,-.4),38,-14,turn=12,slide=(.074,-.086,.014))
    f.shift(-1.787)
 elif mode=='wide':
    f.torso(I,Rx(8),Rx(13),Rx(6),Rx(2))
    for k,s in sides.items():
        f.reach(k,v(s*.7,-.174,1.80),v(s*.05,-.09,1),v(-s*.8,-1,0),v(s,.4,-.9),17,-9,slide=(.094,-.067,.008))
    f.shift(-1.749)
 elif mode=='ankle':
    f.torso(I,Rx(23),Rx(40),Rx(40),Rx(28))
    for k,s in sides.items():
        f.reach(k,v(s*.114,-.407,1.891+s*.054),v(-s*.25,-.93,.18),v(-s,0,0),v(s,-.025,-.24),29,-19,38,.64,turn=-61,slide=(.055,-.105,.061))
    f.shift(-1.783)
 f.pool(2.25,.07,hide=True)
 if mode=='face':
    f.pool(1.54,.010,hide=True);f.P['wave']=-.36*Y
 if mode=='ankle':
    for n in bones:
        if n not in ('root','wave','wake'):f.P[n]=f.P[n]+.483*Y
 return f
tests=['wide','ankle','rise','face','prone']
# Cyclic cubic interpolation, zero slopes at extrema and weighted harmonic
# derivatives everywhere else. Each follow control can have a different lag.
def curve(t,keys):
    period=keys[-1][0]
    t=t%period
    A=np.array([(keys[-2][0]-period,*keys[-2][1:]),*keys,(period+keys[1][0],*keys[1][1:])])
    j=A[:,0].searchsorted(t,side='right')-1
    d=np.diff(A[:,1:],axis=0)/np.diff(A[:,0,None],axis=0)
    def tan(j):
        a,b=d[j-1:j+1];return np.where(a*b>0,2*a*b/np.where(a*b>0,a+b,1),0)
    h=A[j+1,0]-A[j,0];w=(t-A[j,0])/h
    return mix(A[j,1:],A[j+1,1:],sm(w))+h*w*(1-w)*((1-w)*tan(j)-w*tan(j+1))
lengths={'still':90,'ripples':27}
def motion(name,t):
 idle=name=='still';f=Pose()
 if idle:
    keys=[(0,.016),(9,.011),(22,.003),(28,.001),(37,.005),(55,.030),(63,.023),(69,.025),(83,.018),(90,.016)]
    h=curve(t,keys)[0];r=.44+curve(t-3,keys)[0]*18.65
    f.pool(r,h,hide=True)
 else:
    keys=[(0,.044),(3,.058),(6,.07),(11,.035),(14,.04),(19,.052),(24,.033),(27,.044)]
    h=curve(t,keys)[0];r=1.35-curve(t-2,keys)[0]*9.8
    wh=.005+.39*curve(t-3,keys)[0];wr=1.45-curve(t-6,keys)[0]*12.4
    f.pool(r,h,wr,wh,max(.4*r+.328*wr+.024-.745,0)+.044)
 # all travels down an exact 1.4 metres. Fold the swimmer at the hips to
 # keep even his high crest clear. The slow underwater scull follows the wave.
 def trail(lag):
    return curve(t-lag,keys)[0]*(90 if idle else 110)-(1.3 if idle else 5.3)
 f.torso(Rx(57+trail(1)),Rx(76+trail(3)),Rx(82+trail(5)),Rx(76+trail(7)),Rx(63+trail(10))@Ry(trail(10)),shift=-1.4*Z)
 for k,s in sides.items():
    a=trail(7+s);z=trail(10+s)
    f.reach(k,v(s*(.405+.009*a),-1.019-.008*a,-.413+.014*z),v(s*.18,-1,.035*trail(13+s)),-Z,v(s*.85,.05,-1),23+trail(5+s),-5,5+trail(16+s),slide=(.036,-.048,.01))
    f.legs(k,v(s*.129,.63+s*.01*trail(5+s),-.9+.007*trail(7+s)),Rx(29+trail(10+s)),v(s*.4,0,-1))
 return f
if __name__=='__main__':
 from audit import report
 from PIL import Image
 from raster import render
 m=body();tex=np.array(Image.open('tmp/lead.jpg'),float)
 images=[]
 for k in tests+list(lengths):
    f=testpose(k) if k in tests else motion(k,0);P=f.skin(m)
    print(k,P.min(0).round(3),P.max(0).round(3),f.P['handL'].round(3))
    report(m,P)
    el=35 if k!='rise' else 5
    center=(0,-.22,-.12) if k!='prone' else (0,-.2,.06)
    if k in lengths:center=(0,-.26,-.51)
    images.append(render([(m,P)],tex,710,440,385,center=center,az=18 if k!='prone' else 55,el=el,bg=152,aa=1))
 images.append(images[2])
 Image.fromarray(np.vstack([np.hstack(images[i:i+2]) for i in range(0,len(images),2)])).save('tmp/poses.png')
