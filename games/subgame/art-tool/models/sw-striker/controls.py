"""Space used to pose and sculpt is the same as refs/rig.py, right, forward, up."""
from refs.rig import v,unit,norm,X,Y,Z,I,O,axes,pitch,lean,yaw,smooth,mix,curve,sides,ik
from math import *
import numpy as np
bones={}
def joint(name,parent,a,b,ref=Y):
    bones[name]=parent,a,b,ref
joint('root',None,O,.15*Y,Z)
for name,parent,a,b in [('hips','root',.95*Z,1.085*Z),('spine','hips',1.085*Z,1.286*Z),('chest','spine',1.286*Z,v(0,.018,1.51)),('neck','chest',v(0,.018,1.51),v(0,.097,1.602)),('head','neck',v(0,.097,1.602),v(0,.108,1.80)),('apron1','chest',v(0,.218,1.413),v(0,.216,1.065)),('apron2','hips',v(0,.214,1.055),v(0,.258,.363))]:
    joint(name,parent,a,b)
for k,s in sides.items():
    H=v(.112*s,0,.95); K=v(.157*s,.033,.525); A=v(.182*s,0,.097)
    joint('leg'+k,'hips',H,K)
    joint('shin'+k,'leg'+k,K,A)
    joint('foot'+k,'shin'+k,A,A+v(0,.185,-.051),Z)
    a=v(.224*s,0,1.426)
    D=lean(-36*s)@-Z
    e=a+.335*D;w=e+.284*D;g=w+.092*D
    joint('shoulder'+k,'chest',v(.042*s,0,1.407),a)
    joint('arm'+k,'shoulder'+k,a,e)
    joint('fore'+k,'arm'+k,e,w)
    joint('hand'+k,'fore'+k,w,g)
    joint('grip'+k,'hand'+k,g,g+.09*Y,D)
def origin(n):return bones[n][1]
def direct(n):return unit(bones[n][2]-origin(n))
def length(n):return norm(bones[n][2]-origin(n))
names=list(bones)
def bind():return {n:(origin(n),I) for n in names}
def deform(m,f):
    pal=np.array([np.column_stack((f[n][1],f[n][0]-f[n][1]@origin(n))) for n in names])
    return np.einsum('ijk,ik->ij',(m.W@pal.reshape(len(names),12)).reshape(-1,3,4),np.c_[m.P,np.ones(len(m.P))])
# The controls set world space targets. Skin matrices are evaluated in the character's frame.
class Pose(dict):
    def __init__(self):
        super().__init__(root=(O,I));self.errors={}
    def socket(self,n):
        parent,p,*_=bones[n]
        x,r=self[parent]
        return x+r@(p-origin(parent))
    def attach(self,n,r):self[n]=(self.socket(n),r)
    def body(self,hip,roll,sp,back,nod,turn=0,twist=0,sway=0,board=0,lower=0,bank=0):
        self['hips']=(hip,yaw(turn)@pitch(roll)@lean(sway))
        self.attach('spine',yaw(mix(turn,twist,.6))@pitch(sp)@lean(sway*.5))
        c=yaw(twist)@pitch(back)@lean(bank)
        self.attach('chest',c)
        self.attach('neck',yaw(.5*twist)@pitch(.44*back+.31*nod)@lean(.4*bank))
        self.attach('head',pitch(nod)@lean(bank*.31))
        U=yaw(twist)@pitch(board)@lean(bank)
        self.attach('apron1',U)
        peg=self['apron1'][0]+U@(origin('apron2')-origin('apron1'))
        peg+=U@v(0,0,-.005*smooth((abs(lower-board)-10)/20))
        self['apron2']=(peg,yaw(twist)@pitch(lower)@lean(bank))
    def step(self,k,x,y,z=0,turn=0,angle=0,pole=None):
        s=sides[k];rot=yaw(turn)@pitch(angle)
        p=v(.013*s,.219 if angle>0 else -.085,-.097)
        target=v(x,y,.097+z)+yaw(turn)@p-rot@p
        if pole is None:pole=yaw(turn*.5+12*s)@Y
        self.leg(k,target,rot,pole)
    def leg(self,k,target,rot,pole):
        u,l='leg'+k,'shin'+k
        A=self.socket(u)
        C,B,r1,r2=ik(A,target,pole,length(u),length(l),157)
        self.errors[u]=norm(B-target)
        self[u]=(A,r1@axes(direct(u),Y).T)
        self[l]=(C,r2@axes(direct(l),Y).T)
        self['foot'+k]=(B,rot)
    def arm(self,k,g,T,pole,reach=8,rise=0,blade=None,free=False):
        s=sides[k];u,l,b='arm'+k,'fore'+k,'hand'+k
        self.attach('shoulder'+k,self['chest'][1]@yaw(-s*reach)@lean(-s*rise))
        clav,orient=self['shoulder'+k]
        self['shoulder'+k]=(clav+s*self['chest'][1]@X*(.039+.021*smooth(rise/31)),orient)
        A=self.socket(u);D=direct(u)
        # elbow pole controls the plane of the arm. Set the wrist on the arc around the handle.
        C,_,_,_=ik(A,g,pole,.335,.373,146)
        fore=unit(g-C)
        if free:T=unit(T-fore*(T@fore))
        H=unit(fore-T*(T@fore))
        W=g-.092*H
        C,B,r1,r2=ik(A,W,pole,.335,.284,146)
        self.errors[b]=norm(W-B)
        # derive axial twist separately from elbow flexion, distributing it into forearm
        upper,lower=unit(C-A),unit(B-C)
        elbowSide=unit(np.cross(upper,lower))
        ref=unit(np.cross(D,Y))
        Ru=axes(upper,elbowSide)@axes(D,ref).T
        wrist=axes(H,T)@axes(D,Y).T
        base=axes(lower,elbowSide)@axes(D,ref).T
        transverse=base@Y;end=unit(T-lower*(T@lower))
        theta=atan2(lower@np.cross(transverse,end),transverse@end)
        q=transverse*cos(theta*.48)+np.cross(lower,transverse)*sin(theta*.48)
        Rf=axes(lower,q)@axes(D,Y).T
        self[u]=(A,Ru);self[l]=(C,Rf);self[b]=(B,wrist)
        self['grip'+k]=(g,axes(blade,(-T if getattr(self,"paired",False) else T))@axes(D,Y).T if blade is not None else wrist)
    def tool(self,g,T,blade,slide=.175,reach=20,rise=2,py=-.6,pz=-.67):
        self.paired=True
        for k,s in sides.items():
            self.arm(k,g+(slide*T if k=='L' else O),-T,v(s*1.66,py+.32,pz),reach,rise,blade)
def grounded(angle,forward,side=0):
    R=pitch(-angle)
    T=R@Y;D=R@-Z
    # extreme chamfer corners in the swing plane, choose the leading contact
    positions=[u*T+h*D for u,h in [(1.258,.3),(1.28,.277),(.962,.3),(.94,.277)]]
    contact=min(positions,key=lambda p:p[2])
    return v(side,forward,0)-contact,T,D
def restfeet(p):
    p.step('R',.224,-.123,0,14)
    p.step('L',-.21,.128,0,-10)
def stands(t):
    p=Pose()
    def pulse(delay):return curve(t-delay,[(0,0),(9,-.33),(16,.44),(19.5,1),(24,.18),(27,.31),(39,0)],39)[0]
    breath=cos(t*tau/78)
    p.body(v(.012*sin(t*tau/78),-.031,.906+.006*breath-.006*pulse(-4)),3,6+1.1*pulse(-3),8+1.5*pulse(-2),15+3.6*pulse(0),-3,-2,0,3,-10+1.3*pulse(2))
    restfeet(p)
    g,T,D=grounded(-76,.568,.007)
    p.tool(g,T,D,.194,18,0,-.8,-.64)
    return p
def work(t):
    # Feet fixed throughout. Load through hips, then spine, then chest. Let the tool follow.
    p=Pose()
    def r(keys,dt=0):return curve(t-dt,keys,78)
    y,z,roll,turn=r([(0,-.046,.877,6,-3),(4,-.08,.835,9,-5),(13,-.004,.91,1,2),(18,.024,.923,-4,5),(21,.01,.911,-1,4),(26,-.034,.865,11,1),(30,-.072,.779,20,-5),(32,-.068,.766,21,-5),(37,-.04,.785,18,-5),(42,-.04,.781,19,-5),(48,-.111,.81,13,-8),(57,-.084,.867,8,-6),(68,-.043,.894,5,-3),(78,-.046,.877,6,-3)])
    def back(d):return r([(0,10),(5,16),(12,3),(18,-16),(20,-17),(24,3),(28,37),(30,41),(34,34),(40,36),(46,29),(54,16),(65,7),(78,10)],d)[0]
    ch=back(2)
    nod=r([(0,16),(8,20),(18,7),(22,5),(27,15),(33,30),(37,25),(44,27),(58,17),(66,13),(78,16)])[0]
    ap=r([(0,-16),(6,-22),(12,-14),(21,-9),(27,-19),(32,-31),(40,-29),(49,-24),(60,-16),(70,-14),(78,-16)])[0]
    p.body(v(.012*sin(t*tau/78),y,z),roll,.66*back(0)+.34*roll,ch,nod,turn,turn*.56,0,min(ch-3,4)-9*smooth((ch-22)/14),ap)
    restfeet(p)
    hit,T,D=grounded(-34,1.50)
    # pitch is haft elevation. The far edge of the striking face locks for twelve frames.
    gy,gz,ang,slide=r([(0,.478,1.316,-25,.224),(5,.479,1.245,-29,.241),
      (10,.498,1.418,-9,.262),(15,.418,1.714,47,.253),(19,.186,1.919,99,.184),
      (21,.07,1.959,112,.159),(22,.082,1.937,112,.159),(24,.275,1.84,98,.16),
      (26,.546,1.565,67,.16),(28,.632,1.223,22,.158),(29,.598,1.04,-8,.157),
      (30,hit[1],hit[2],-34,.157),(42,hit[1],hit[2],-34,.157),
      (46,.452,.982,-27,.201),(51,.391,1.161,-20,.231),(59,.446,1.308,-13,.253),
      (68,.437,1.357,-19,.213),(73,.466,1.322,-24,.224),(78,.478,1.316,-25,.224)])
    reach,rise,py,pz=r([(0,21,1,-.9,-.67),(8,26,4,-.76,-.82),(14,24,22,-.28,-.82),
        (20,27,39,.49,-.4),(23,25,36,.54,-.48),(26,30,16,.21,-.52),
        (30,24,1,-.86,-.39),(41,24,1,-.86,-.39),(50,17,-3,-.9,-.72),(65,19,2,-.88,-.8),(78,21,1,-.9,-.67)])
    g=v(0,gy,gz);R=pitch(-ang)
    p.tool(g,R@Y,R@-Z,.152+.255*(slide-.152),reach+9,rise,py,pz)
    return p
def trudge(t):
    p=Pose()
    def stride(keys,d=0):return curve(t-d,keys,36)
    def step(keys,d=0):return curve(t-d,keys,18)
    x,turn,tilt=stride([(0,-.012,-15,2),(5,.03,-10,-2),(10,.057,3,-4),(16,.031,14,-3),(18,.012,15,-2),(23,-.03,10,2),(28,-.057,-3,4),(34,-.031,-14,3),(36,-.012,-15,2)])
    z,bend=step([(0,.813,11),(2,.809,13),(8.8,.898,8),(12,.889,7),(16,.838,9),(18,.813,11)])
    twist=stride([(0,7),(3,9),(11,-2),(17,-7),(21,-9),(29,2),(36,7)],1)[0]
    lower=step([(0,-38),(3,-38),(7,-20),(9,-21),(12,-37),(14,-39),(18,-38)],0)[0]
    p.body(v(x,0,z),5,bend*.8,bend,15+2.4*cos((t-4)*tau/18),turn,twist,tilt,3,lower,-tilt*.61)
    for k,s in sides.items():
        u=(t+(18 if s<0 else 0))%36
        if u<=18:p.step(k,.147*s,.45-u*.05,0,s*5)
        else:
            y,h,a=curve(u,[(18,-.45,0,0),(20,-.526,.019,13),(24,-.307,.048,24),(27,.034,.085,3),(30,.278,.083,-9),(34,.507,.021,-6),(36,.45,0,0)])
            if u<19.3:y=mix(-.45-(u-18)*.05,y,smooth((u-18)/1.3))
            if u>34.8:y=mix(.45+(36-u)*.05,y,smooth((36-u)/1.2))
            p.step(k,(.147+.047*sin(pi*(u-18)/18))*s,y,h,s*5,a)
    # Seat the haft over the right shoulder, the free arm counter-swings.
    g=p['chest'][0]+p['chest'][1]@v(.302,.478,.171+.012*sin((t-3)*tau/18))
    r=pitch(step([(0,28),(5,25),(12,31),(18,28)],3)[0])
    T=unit(r@-Y+.022*X);D=unit(np.cross(X,T))
    p.arm('R',g,T,v(.92,-.48,-.96),9,6,D)
    fwd=stride([(0,.326),(4,.38),(11,.08),(18,-.304),(22,-.323),(28,-.123),(36,.326)],1)[0]
    l=p['chest'][0]+v(-.366,fwd,-.474+.87*fwd*fwd)
    p.arm('L',l,Y,v(-.66,-1,.02),0,1,free=True)
    return p
clips={'stands':78,'trudge':36,'work':78}
def pose(clip,t):return globals()[clip](t)
if __name__=='__main__':
    for clip,dur in clips.items():
        ps=[pose(clip,t) for t in range(dur+1)]
        print(clip,'max IK errors',[(k,round(1000*max(p.errors[k] for p in ps),2)) for k in ps[0].errors])
        for i,p in enumerate(ps):
            if max(p.errors.values())>.001: print(i,{k:round(e*1e3) for k,e in p.errors.items() if e>.001})
        for n in names:
            angles=[degrees(acos(np.clip((np.trace(a[n][1].T@b[n][1])-1)/2,-1,1))) for a,b in zip(ps,ps[1:])]
            if max(angles)>44:print(n,'turn',round(max(angles)),np.argmax(angles))
def tests():
    p=Pose();p.body(v(0,0,.91),-10,-15,-20,6,board=-20,lower=-15)
    restfeet(p)
    p.tool(v(0,.106,1.899),Z,Y,.155,26,43,.32,-.59)
    yield p
    p=Pose();p.body(v(0,-.025,.905),0,-2,-5,8,board=-7,lower=-8)
    restfeet(p)
    for k,s in sides.items():p.arm(k,v(s*.747,.086,1.95),Y,v(s,-.6,-.75),3,27,free=True)
    yield p
    p=Pose();p.body(v(0,.536,.768),17,35,49,25,4,0,0,-7,-52)
    p.step('L',-.242,1.008,0,-11);p.step('R',.188,-.073,0,18,43)
    g,T,D=grounded(-24,2.2)
    p.tool(g,T,D,.157,31,8,-.43,-.57)
    yield p
    p=Pose();p.body(v(0,-.025,.4771),5,6,9,13,turn=4,twist=12,board=2,lower=-42)
    p.step('L',-.571,.334,0,-60)
    p.leg('R',v(.19,-.533,.197),pitch(115),v(0,.2,-1))
    for k,s in sides.items():p.arm(k,v(.454*s,.37,.636-.054*s),Y,v(s,-.8,.02),10,2,free=True)
    yield p
    p=Pose();p.body(v(0,0,.268),90,90,90,85,board=90,lower=90)
    p['head']=(p['head'][0],pitch(80)@yaw(68))
    for k,s in sides.items():
        p.leg(k,v(.224*s,-.841,.263),pitch(111),-Z)
        p.arm(k,v(.493*s,.935,.093),X*s,v(s,-1,-.12),13,5,free=True)
    yield p
