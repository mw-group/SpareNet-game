"""Offline puppeteering controls. Targets and poles are solved in metres,
then sampled into local bone transforms for the game skeleton."""
from form import *
from math import radians,atan2,degrees
def rx(deg):
    a=radians(deg);c=cos(a);s=sin(a)
    return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(deg):
    a=radians(deg);c=cos(a);s=sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(deg):
    a=radians(deg);c=cos(a);s=sin(a)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def swing(a,b):
    u,w=unit(a),unit(b);x,y,z=np.cross(u,w)
    M=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+M+M@M/(1+u@w)
def mag(a):return np.linalg.norm(a)
def curve(t,keys,period=0):
    # Nonuniform Hermite slopes are limited where a pull changes direction
    if period:
        t=t%period
        keys=[(keys[-1][0]-period,*keys[-1][1:]),*keys,(period,*keys[0][1:]),(period+keys[1][0],*keys[1][1:])]
    a=np.array(keys,float)
    if t<=a[0,0]:return a[0,1:]
    if t>=a[-1,0]:return a[-1,1:]
    j=np.searchsorted(a[:,0],t,side='right')-1
    d=np.diff(a[:,1:],axis=0)/np.diff(a[:,0,None],axis=0)
    def slope(i):
        if i==0 or i==len(a)-1:return d[0 if not i else -1]
        u,b=d[i-1],d[i]
        return np.where(u*b<=0,0,2*u*b/np.where(abs(u+b)<1e-10,1,u+b))
    dt=a[j+1,0]-a[j,0];u=(t-a[j,0])/dt
    return mix(a[j,1:],a[j+1,1:],u*u*(3-2*u))+dt*u*(1-u)*((1-u)*slope(j)-u*slope(j+1))
def smooth(x):x=sat(x);return x*x*(3-2*x)
bones={}
def bone(name,parent,h,t):bones[name]=parent,h,t
bone('root',None,v(0,0,0),Y*.15)
for n,p,a,b in zip(('hips','spine','chest','neck','head'),('root','hips','spine','chest','neck'),(Hip,Spine,Chest,Neck,Head),(Spine,Chest,Neck,Head,v(.015,.642,1.254))):bone(n,p,a,b)
for k,s in sides.items():
    for n,p,t in [('shoulder','chest','arm'),('arm','shoulder'+k,'elbow'),('leg','hips','shin'),('shin','leg'+k,'foot')]:bone(n+k,p,joint(k,n),joint(k,t))
    bone('foot'+k,'shin'+k,joint(k,'foot'),joint(k,'foot')+.161*Y-.075*Z)
bone('handle1','chest',H,J)
bone('handle2','handle1',J,B)
bone('bowl','handle2',B,B-Z*.165)
bone('lead','bowl',Liquid,Liquid+Z*.06)
bone('smockF','hips',Hip+Y*.144,v(0,.305,.469))
bone('smockB','hips',Hip-Y*.144,v(0,-.38,.338))
def origin(name):return bones[name][1]
clips={'holds':90,'shuffle':48,'hollow':60,'hurries':30}

class Pose:
    def __init__(self):
        self.d={'root':(v(0,0,0),I)}
        self.plant={};self.excess={};self.fill=True
    def p(self,n):return self.d[n][0]
    def r(self,n):return self.d[n][1]
    def point(self,n,a):return self.p(n)+self.r(n)@(a-origin(n))
    def parent(self,n):return self.point(bones[n][0],origin(n))
    def fix(self,n,r):self.d[n]=self.parent(n),r
    def trunk(self,h,hip=I,spine=I,chest=I,neck=I,head=I):
        self.d['hips']=h,hip
        for n,R in zip(('spine','chest','neck','head','smockF','smockB'),(spine,chest,neck,head,hip,hip)):self.fix(n,R)
    def ik(self,n,m,goal,pole,base,follow=None):
        # Analytic two-link IK. Swing without rebuilding the roll from the pole.
        a=self.parent(n);b=origin(m);c=bones[m][2]
        l=mag(b-origin(n));r=mag(c-b);d=mag(goal-a)
        ray=unit(goal-a)
        length=np.clip(d,abs(l-r)+.001,l+r-.0005)
        along=(length*length+l*l-r*r)/(2*length)
        elbow=a+ray*along+sqrt(max(0,l*l-along*along))*unit(pole-ray*(pole@ray))
        self.excess[n]=float(d-length)
        self.d[n]=a,swing(base@(b-origin(n)),elbow-a)@base
        follow=base if follow is None else follow
        self.d[m]=elbow,swing(follow@(c-b),goal-elbow)@follow
    def leg(self,k,pt=None,rot=I,plant=False,pole=None):
        if pt is None:pt=joint(k,'foot')
        if pole is None:pole=v(.17*sides[k],1,0)
        self.ik('leg'+k,'shin'+k,pt,pole,I)
        self.d['foot'+k]=pt,rot
        self.plant[k]=plant
    def tool(self,grip,u,w,b,fill=True):
        self.d['handle1']=grip,u
        self.fix('handle2',w);self.d['bowl']=self.parent('bowl')+(w-b)@(H+L*D-B),b
        self.fill=fill
        self.fix('lead',I)
        for k,s in sides.items():
            c=self.r('chest')
            pole=c@(joint(k,'arm')-joint(k,'shoulder'))
            goal=self.point('handle1',joint(k,'elbow'))
            self.ik('shoulder'+k,'arm'+k,goal,pole,c)
    def level(self,grip,goal,yaw=0):
        # Separated lever controls allow flex while keeping the bowl flat
        b=rz(yaw)
        loc=goal-b@(B-(H+L*D))
        r=swing(D,loc-grip)
        self.tool(loc-r@(L*D),r,r,b)
    def palette(self):
        a=[]
        for n in bones:
            r=self.r(n)
            if n=='lead' and not self.fill:r=I*0
            a.append(np.column_stack([r,self.p(n)-r@origin(n)]))
        return np.array(a)
def weights(m):
    return np.array([[w.get(n,0) for n in bones] for w in m.W])
def posed(m,p):
    if not hasattr(m,'weights'):m.weights=weights(m)
    return np.einsum('nj,nij->ni',np.column_stack([m.P,np.ones(len(m.P))]),(m.weights@p.palette().reshape(len(bones),12)).reshape(-1,3,4))

def walking(f,t,fast):
    step,speed=(15,2.4) if fast else (24,1.)
    contact=11 if fast else 25
    for k,s in sides.items():
        u=(t-(step if s<0 else 0))%(step*2)
        y0=.407 if fast else .36
        a=.243 if fast else .236
        if u<=contact:
            f.leg(k,v(s*a,y0-u*speed/30,.12),plant=True)
        else:
            start=y0-contact*speed/30;T=2*step
            keys=([(11,start,0,0,0),(12.8,start-.109,.083,-13,.02),(16.6,-.51,.168,-35,.036),
                   (19.4,-.263,.18,-36,.05),(23.7,.319,.147,-10,.043),(26.3,.491,.122,11,.023),
                   (28.6,.499,.057,6,.004),(30,y0,0,0,0)] if fast else
                  [(25,start,0,0,0),(27.4,start-.052,.034,-7,.004),(31,-.407,.076,-13,.011),
                   (36,-.063,.10,-9,.024),(41.8,.361,.058,5,.013),(45,.43,.035,6,.004),(48,y0,0,0,0)])
            y,z,p,out=curve(u,keys)
            # Tangent at touchdown and toe-off matches the speed of the floor.
            y=mix(y,start-(u-contact)*speed/30,smooth(1-(u-contact)/1.8))
            y=mix(y,y0+(T-u)*speed/30,smooth(1-(T-u)/1.8))
            ease=smooth(min(u-contact,T-u)/1.65)
            z*=ease;p*=ease;out*=ease
            z=max(z,.203*abs(sin(radians(p)))+.12*(cos(radians(p))-1)+.003*ease)
            f.leg(k,v(s*(a+out),y,.12+z),rx(p))
def load_pose(name,t):
    fast=name=='hurries';walking_now=fast or name=='shuffle'
    empty=name in ['hollow','hurries']
    T=clips[name];t=t%T
    f=Pose()
    if walking_now:
        step=T*.5
        def gait(lag,seq):return curve(t-lag,[(x*T,*a) for x,*a in seq],T)
        stride=[(0,.22,1),(.128,1,.46),(.218,.9,-.17),(.37,.25,-.82),(.50,-.22,-1),(.625,-1,-.56),(.74,-.86,.15),(.89,-.24,.91)]
        height=[(0,0),(.22,-1),(.41,-.66),(.79,.72),(.90,.54)]
        sway,tw=gait(0,stride)
        up=curve(t,[(u*step,h) for u,h in height],step)[0]
        h=v((.039 if fast else .058)*sway,-.042 if fast else -.08,(.867+.056*up if fast else .909+.018*up))
        a,b=gait(2,stride);c,d=gait(4,stride)
        nod=curve(t-2,[(u*step,h) for u,h in height],step)[0]
        hip=rz(tw*(13 if fast else 8))@ry(-3*sway)
        lean=(22 if fast else 0)
        ch=rz(lean-b*(8 if fast else 4))@rx((-8 if fast else -1)+nod*(4 if fast else 2.1))@ry(a*4)
        sp=rz(lean*.42+tw*3)@rx((-5 if fast else -1)+nod*1.6)@ry(a)
        head=rz((16 if fast else 0)-d*4)@rx((-10 if fast else 0)+c*2+nod*1.6)@ry(c*3)
        f.trunk(h,hip,sp,ch,rz(lean*.81-d*4)@rx(-5 if fast else -1),head)
        walking(f,t,fast)
        for n,shift in [('smockF',3),('smockB',4)]:
            drift,tug=gait(shift,stride)
            f.fix(n,rz(tug*(11 if fast else 7))@rx((12 if n=='smockF' else -12) if fast else (3 if n=='smockF' else -4))@ry(-drift*3))
        a1,b1=gait(5,stride);a2,b2=gait(7,stride)
        bob=curve(t-4,[(u*step,h) for u,h in height],step)[0]
        if fast:
            carry(f,v(-.475+.057*a1,.73-.026*b1,1.515+.048*bob),18-5*b1,92+3*a1,166+3*bob,-10+4*b2,-4+a2*4)
        else:
            grip=v(.043*a1,.798+.026*b1,.913+.019*bob)
            f.tool(grip,rz(3*b1)@rx(-.3-.9*bob),rz(2.6*b2)@rx(-.13-.68*bob),rz(1.4*b2))
    elif not empty:
        lift=[(0,.0,-.2),(11,-.82,.36),(29,.76,.93),(39,1,.58),(57,-.92,-.87),(70,.18,-.41),(79,-.20,-.28)]
        def wave(delay):return curve(t-delay,lift,T)
        u,w=wave(0);s,r=wave(2);a,b=wave(4);n,m=wave(7)
        h=Hip+v(w*.027,.014*u,.014*u-.006)
        f.trunk(h,rz(w*2.4),ry(r*2.5)@rx(s*1.4),rz(-b*3)@rx(a*3.1)@ry(b*1.3),rx(n*3.5)@rz(m*-3),rz(-m*4)@rx(n*2.8-1))
        for k in sides:f.leg(k,plant=True)
        f.fix('smockF',rz(1.2*r)@rx(.9*a));f.fix('smockB',rz(2.1*r)@rx(-.7*a))
        tremor=[(0,0),(27,0),(36,.27),(40,-.57),(43,.67),(46,-1),(48.75,.85),(51.25,-.53),(54,.36),(57,-.25),(61,.10),(66,0)]
        def trem(delay):return curve(t-delay,tremor,T)[0]
        a,b=wave(6);drift,sink=wave(8)
        grip=H+v(.025*b+.004*trem(0),a*.016,.018*a+.009*trem(0))
        f.tool(grip,rz(-3.17*b+trem(1)*1.7)@rx(-.98*a+2.9*trem(1)),rz(-2.87*sink+.86*trem(3))@rx(-1.22*drift+.91*trem(3)),rz(-2.81*sink+.57*trem(4)))
    else:
        seek=[(0,0,-.38),(6,-.15,-.51),(20,.84,.77),(26,.61,.94),(35,1,.84),(49,-.82,-.30),(55,-.64,-.53)]
        def wave(delay):return curve(t-delay,seek,T)
        a,b=wave(0);c,d=wave(2);e,g=wave(4);u,w=wave(7)
        h=Hip+v(.043*b,.023*a,-.018+.016*a)
        f.trunk(h,rz(7+5*b)@ry(-2*b),rz(14+6*d)@rx(1+c*3),rz(24+9*g)@rx(e*4)@ry(-3+g*4),rz(21+9*g)@rx(e*3),rz(13+16*w)@rx(-1+5*u)@ry(-4+u*4))
        for k in sides:f.leg(k,plant=True)
        f.fix('smockF',rz(7+5*d));f.fix('smockB',rz(7+5*g))
        a,b=wave(6);c,d=wave(9)
        carry(f,v(-.475-.047*b,.687-.033*b,1.594+.037*a),25+7*b,93+5*a,174-4*c,-14+7*d,4*c)
    return f
def carry(f,h,tw,lift,tip,yaw,bank):
    c=f.r('chest')
    q=v(.042+.10*(h[0]+.475),.875+.12*(h[1]-.7),1.53+.42*(h[2]-1.525))
    f.tool(f.point('chest',q),c@rx(83+(lift-92)*.44),rz(yaw-3)@rx(tip),rz(yaw-3)@rx(tip)@ry(bank),False)
hard=['twist','reach','high','kneel','prone']
def stress(name):
    f=Pose();f.trunk(Hip)
    for k in sides:f.leg(k)
    if name=='twist':
        f.trunk(Hip-.047*Z,rz(10),rz(27),rz(45),rz(54),rz(60)@rx(-11))
        for k in sides:f.leg(k)
        f.tool(f.point('chest',v(-.028,.844,.96)),rz(54)@rx(-2),rz(143)@rx(-6),rz(143))
    if name=='reach':
        f.trunk(Hip+v(0,.118,-.132),rx(-5),rx(-11),rx(-8),rx(-9),rx(-10))
        for k in sides:f.leg(k)
        f.level(v(0,.97,.753),v(0,2.3,.19535))
    if name=='high':
        f.trunk(Hip,I,rx(7),rx(12),rx(3),rx(-1))
        f.tool(f.point('chest',v(.035,.885,1.536)),rx(95),rx(149),rx(163),False)
    if name=='kneel':
        f.trunk(v(0,-.04,.615),rx(-5),rx(-9),rx(-16),rx(-24),rx(-20))
        for k,s in sides.items():
            f.leg(k,v(.233*s,-.464,.240),rx(-82),pole=v(.19*s,.95,-.15))
        f.fix('smockB',rx(-70))
        f.level(v(0,.93,.424),v(0,2.036,-.30))
    if name=='prone':
        f.trunk(v(0,0,.40),rx(-81),rx(-46),rx(-14),rx(4),rx(7))
        for k,s in sides.items():
            f.leg(k,v(.255*s,-.881,.233),rx(-88),pole=v(.18*s,.03,-1))
        f.fix('smockF',rx(-96));f.fix('smockB',rx(-72))
        r=rx(23.18)
        grip=f.point('chest',v(0,.837,1.217))
        f.tool(grip,rx(19),r,I)
    return f
