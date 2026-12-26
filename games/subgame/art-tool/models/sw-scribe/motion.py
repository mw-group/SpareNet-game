import os,sys,json,struct,math
import numpy as np
from math import sin,cos,pi,radians,sqrt
from rig import ik,curve,smooth,unit
def vec(*a):return np.array(a,float)
X,Y,Z=I=np.eye(3)
O=vec(0,0,0)
def rx(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):return rx(a)[[2,0,1]][:,[2,0,1]]
def rz(a):return rx(a)[[1,2,0]][:,[1,2,0]]
def tf(p=O,r=I):
    m=np.eye(4);m[:3,:3]=r;m[:3,3]=p
    return m
def axes(a,b):
    a=unit(a);z=unit(np.cross(a,b))
    return np.array([a,np.cross(z,a),z]).T
def readfile(path):
    with open(path,'rb') as f:
        f.seek(12);s=struct.unpack('<I',f.read(4))[0];f.read(4);g=json.loads(f.read(s)); f.read(8);buf=f.read()
    return g,buf
ghero,bhero=readfile('refs/sw-hero.glb')
skin=ghero['skins'][0]
hnode=ghero['nodes']
names=[hnode[n]['name'] for n in skin['joints']]
parent={hnode[ch]['name']:a['name'] for a in hnode for ch in a.get('children',[]) if a['name'] in names}
def extract(g,buf,k):
    a=g['accessors'][k];b=g['bufferViews'][a['bufferView']]
    typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    size=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
    return np.frombuffer(buf,typ,a['count']*size,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size)
IBM=extract(ghero,bhero,skin['inverseBindMatrices'])
conv=tf(r=rx(-90))
rest={}
for n,inv in zip(names,IBM):
    m=np.linalg.inv(conv.T@inv.reshape(4,4).T@conv);m[:3,3]*=1000
    rest[n]=m
P={n:m[:3,3] for n,m in rest.items()}
scale=.9222
dur={'stay':180,'talk':120,'read':78,'flinch':36}
# Hand controls in the nib and page frames
WR=vec(-97,56,-24); WL=vec(53,85,28)
G=vec(0,0,110)
K=vec(-29,-17,24)
end=vec(30,2,18)
tip0=[-147,-353,562, -7,-20, -1,0]
page0=[209,-370,569,0,0,0]
thorax=[0,4,-1]
head0=[9,-5,-15]
def blend(t,init,keys,d,delay=0):
    # clamped tangents for zero velocity at either end
    t=t-delay
    return curve(t,[(0,*init),*keys,(d,*init)])
def controls(name,t):
    d=dur[name]
    def seq(p,*keys,dt=0):return blend(t,p,keys,d-2,dt)
    spine=thorax; head=head0;r=tip0;l=page0
    if name=='stay':
        spine=seq([-3,5,-2],(24,-4,4,-2.8),(43,-2,5,-2),(63,4,12,1),(89,3,11,1),(108,0,10,0),(126,-4,5,-3),(142,-5,4,-3),(166,-3,5,-2))
        head=seq([16,8,-22],(18,20,5,-24),(38,17,7,-22),(66,-6,33,-5),(79,-3,30,-6),(103,3,29,-6),(120,1,20,-9),(133,19,6,-24),(144,15,9,-21),(165,16,8,-22),dt=2)
        r=seq([-89,-383,625, -4,-7,2,3],(27,-95,-376,632,-7,-11,1,5),(43,-84,-389,622,-6,-10,0,3),
           (56,-62,-405,576,-4,-6,0,0),(62,-68,-407,562,-4,-5,0,0),(68,-44,-396,562,-2,-6,0,0),
           (71,-41,-395,570,0,-5,1,0),(75,-33,-411,562,-1,-6,2,0),(81,-34,-384,562,-4,-4,0,0),
           (84,-36,-381,566,-4,-3,0,0),(89,-20,-403,562,-3,-4,0,0),(95,1,-397,562,0,-6,-2,0),
           (99,-1,-395,572,2,-7,0,0),(103,5,-388,562,1,-7,0,0),(106,13,-382,562,0,-5,0,0),
           (116,24,-381,579,2,-6,0,0),(129,7,-375,603,1,-4,1,3),(141,-23,-373,597,-1,-4,1,4),
           (154,-45,-386,579,-2,-3,2,2),(167,-87,-383,623,-4,-7,2,3))
    if name=='talk':
        spine=seq(thorax,(19,2,3,-1),(41,3,5,0),(60,1,4,-2),(83,-2,5,-2),(106,0,4,-1))
        head=seq(head0,(20,4,-9,-12),(43,1,-6,-10),(59,3,-8,-13),(81,13,-4,-19),(98,9,-5,-15),dt=2)
        r=seq(tip0,(24,*tip0),(36,-139,-354,573,-7,-17,0,0),(50,-65,-324,732,-3,-25,3,54),
            (56,-70,-322,729,-2,-26,1,58),(69,-72,-325,713,-3,-24,1,53),
            (83,-108,-358,599,-6,-17,-1,10),(96,*tip0))
    if name=='flinch':
        spine=seq(thorax,(2,1,2,0),(8,7,34,4),(11,5,32,3),(15,4,30,3),(26,0,2,-2),(30,0,5,-1))
        head=seq(head0,(2,5,-8,-10),(9,-8,60,6),(13,-7,54,5),(17,-6,50,5),(25,5,-13,-10),(30,8,-4,-16),dt=1)
        r=seq(tip0,(3,-153,-360,582,-3,-14,-3,0),(10,-34,-421,612,4,-36,-8,0),(15,-45,-410,609,5,-33,-8,0),(26,-127,-375,584,0,-24,0,0),(32,*tip0))
    if name=='read':
        spine=seq(thorax,(11,9,10,1),(23,5,5,1),(33,1,3,0),(53,0,5,-1),(67,0,6,-2))
        head=seq(head0,(12,15,11,-9),(28,6,15,-3),(39,-4,18,-1),(53,3,22,-3),(64,6,16,-8),(73,10,-5,-15),dt=2)
        l=seq(page0,(4,210,-396,589,6,0,0),(13,201,-530,696,18,3,-6),(17,199,-531,703,28,3,-4),(30,110,-420,825,55,4,3),(36,106,-410,818,53,3,2),(50,108,-412,814,54,2,1),(57,113,-417,804,52,3,1),(70,209,-375,581,4,0,0),(74,*page0))
        r=seq(tip0,(13,-152,-348,578,-7,-16,0,0),(27,-102,-323,687,0,-20,0,10),(36,-101,-320,692,0,-19,0,14),(54,-34,-322,679,0,-19,0,14),(61,-68,-310,666,1,-22,1,8),(71,-141,-352,575,-6,-21,1,0),(74,*tip0))
    return np.array(spine),np.array(head),np.array(r),np.array(l)
def turn(ang):
    a,b,c=ang
    return rz(a)@rx(b)@ry(c)
def pose(name='talk',t=0):
    if name in ("stay","talk") and (t<=1 or t>=dur[name]-1):t=0
    if name in ("read","flinch") and t>=dur[name]:t=0
    d=dur[name]
    s,h,r,l=controls(name,t)
    ss,hh,rr,ll=controls(name,max(0,t-2))
    D={'root':np.eye(4)}
    def joint(n,R,p=None):
        if p is None:p=(D[parent[n]]@np.r_[P[n],1])[:3]
        D[n]=tf(p-scale*R@P[n],R*scale)
        return p
    def pt(n):return (D[n]@np.r_[P[n],1])[:3]
    joint('hips',I,vec(0,0,432))
    joint('spine',turn(s*.6))
    C=turn(.5*(s+ss))
    joint('chest',C);joint('neck',turn(.46*s+.54*h));joint('head',turn(h))
    joint('back',C);joint('belt',I)
    # Bind both hem and back panels with the robe falling to the ankles.
    Q=rx(.012*(ss[1]-4))
    anchor=vec(0,-365,423)
    D['skirtF']=tf(anchor-Q@anchor,Q)@tf(vec(0,-361,0),I*scale)
    joint('skirtB',rx(.02*(ss[1]-4)))
    def solve(n,m,last,target,pole,hint):
        a=(D[parent[n]]@np.r_[P[n],1])[:3]
        u=P[m]-P[n];v=P[last]-P[m]
        c,b,R1,R2=ik(a,target,pole,scale*np.linalg.norm(u),scale*np.linalg.norm(v),158)
        joint(n,R1@axes(u,hint).T,a);joint(m,R2@axes(v,hint).T,c)
        return b
    for k,sign in [('R',-1),('L',1)]:
        a=vec(sign*65,-379-sign*32,74)
        b=solve('leg'+k,'shin'+k,'foot'+k,a,vec(-.04*sign,-1,.46),-Y)
        joint('foot'+k,rz(sign*7),b);joint('toe'+k,rz(sign*7))
    Page=rz(l[5])@ry(l[4])@rx(-l[3])
    L=rz(l[5])@ry(l[4])@rx(-l[3]*.58)
    if name=='stay':r[2]+=7.18*smooth((t-45)/9)*smooth((126-t)/9)
    R=rz(r[5])@rx(r[3])@ry(r[4])
    g=r[:3]+R@G
    alpha=r[6]
    if name=='read':
        w=smooth((t-24)/11)*smooth((64-t)/10)
        q=curve(t,[(30,-136,23),(37,-129,19),(42,-108,17),(53,-52,14),(57,-51,14)])
        R=rx(40*w)@rz(-47*w)@ry(8*w)@R
        g=(1-w)*g+w*(l[:3]+Page@vec(*q,12)-R@(K+ry(-alpha)@(end-K)))
        g+=Page@Z*curve(t,[(0,0),(20,0),(26,49),(30,40),(36,0),(52,0),(56,28),(61,62),(65,31),(69,0),(78,0)])[0]
    # IK palm target and stable pole plane, anticipatory shoulder
    for k,sg,A,H,ctl in [('R',-1,R,WR,g),('L',1,L,WL,l[:3])]:
        w=ctl+A@H
        reach=6+max(0,-w[1]-264)*.064
        joint('shoulder'+k,C@rz(-sg*reach)@ry(-sg*(1.5+max(0,w[2]-680)*.026)))
        pole=vec(sg*(.36 if k=='L' else .46),.38,-1)
        if k=='R' and name=='read':pole[0]-=.93*smooth((t-21)/10)*smooth((68-t)/10)
        b=solve('arm'+k,'fore'+k,'hand'+k,w,pole,Y)
        ort=axes(-H,Z)@axes(P['fingers'+k]-P['hand'+k],-Y).T
        joint('hand'+k,A@ort,b)
        D['grip'+k]=D['hand'+k].copy()
        if k=='R':
            z0=ctl+A@K;Q=A@ry(-alpha)@A.T
            D['fingersR']=tf(z0-Q@z0+A@vec(0,-4*alpha/50-12*smooth((alpha-19)/26),0),Q)@D['handR']
        else:
            D['fingersL']=D['handL'].copy()
            Q=Page@L.T
            D['gripL']=tf(ctl-Q@ctl,Q)@D['handL']
        D[k]=tf(ctl+b-w,A)
        D[k+'err']=np.linalg.norm(w-b)
    # The hanging part of either cuff is constrained to gravity at the elbow
    for k,sg,bn in [('R',-1,'cape1'),('L',1,'cape2')]:
        e=pt('fore'+k);a=vec(-273,-44,621) if k=='R' else vec(249,-40,620)
        carry=e-a
        carry[0]=min(carry[0]*sg,28)*sg
        if name=='read' and k=='R':carry+=vec(-54,61,18)*smooth((t-28)/16)*smooth((65-t)/8)
        carry[1]*=.52
        carry[2]*=.86
        sway=rx(.11*(ss[1]-4))@ry(-sg*.085*(hh[1]+5))
        p=a+carry
        D[bn]=tf(p-sway@a,sway)@neutral['fore'+k] if 'neutral' in globals() else D['fore'+k]
    D['face']=tf(pt('head'),turn(h))
    return D
neutral=pose()
base=pose()
if __name__=='__main__':
    for n in names:print(n,P[n].round(),(base[n]@np.r_[P[n],1])[:3].round())
    for n,d in dur.items():
        ps=[pose(n,t) for t in range(d+1)]
        for k in 'RL':
            a=[p[k+'err'] for p in ps];print(n,k,max(a),np.argmax(a))
