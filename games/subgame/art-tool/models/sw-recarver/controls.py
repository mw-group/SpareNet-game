"""Independent control skeleton, metres in character space. Right, forward, up.
The two-link solver and the nonuniform interpolation are from the supplied rig."""
import os,sys
sys.path.insert(0,os.path.abspath('refs'))
from rig import np,v,X,Y,Z,I,O,unit,norm,axes,pitch,yaw,lean,mix,sat,smooth,curve,ik,sides,radians,cos,sin,sqrt
bones={}
def bone(n,parent,a,b):
    bones[n]=(parent,a,b)
hip=.895*Z
A=.335
B=.300
T=.411
S=.404
down={}; palm={};grip={}
bone('root',None,O,.16*Y)
for n,p,a,b in [('hips','root',.895,1.03),('spine','hips',1.03,1.215),('chest','spine',1.215,1.431),('neck','chest',1.431,1.512),('head','neck',1.512,1.7)]:
    bone(n,p,Z*a,Z*b)
for k,s in sides.items():
    c=v(.179*s,0,1.366)
    bone('shoulder'+k,'chest',v(.035*s,0,1.347),c)
    D=lean(-s*51)@-Z
    down[k]=D
    palm[k]=.08*D
    e=c+A*D;w=e+B*D
    g=w+palm[k];grip[k]=g
    bone('arm'+k,'shoulder'+k,c,e)
    bone('fore'+k,'arm'+k,e,w)
    bone('hand'+k,'fore'+k,w,g)
    bone('grip'+k,'hand'+k,g,g-.08*s*Y)
    j=hip+s*.095*X
    bone('leg'+k,'hips',j,j-T*Z)
    j=j-T*Z
    bone('shin'+k,'leg'+k,j,j-S*Z)
    j=j-S*Z
    bone('foot'+k,'shin'+k,j,j+.174*Y-.05*Z)
belt=v(0,-.174,.976)
bone('apron','hips',v(0,.115,.94),v(0,.144,.632))
bone('rope1','hips',belt,belt+.5*Z)
bone('rope2','rope1',belt,belt-.40*Z)
names=list(bones)
lengths={'idle':102,'idle2':72,'walk2':33}
def solve(keys,t,loop):
    return curve(t,[*keys,(loop,*keys[0][1:])],loop)
class Pose:
    def __init__(self,h,lower,upper,look,cloth=0,sway=0,tail=0):
        self.pos={'root':O,'hips':h}
        self.rot={'root':I,'hips':lower}
        self.res={}
        def blend(a,b,t):
            R=mix(a,b,t)
            return axes(R[:,0],R[:,1])
        for n,r in [('spine',blend(lower,upper,.53)),('chest',upper),('neck',blend(upper,look,.61)),('head',look),('apron',lean(sway)@pitch(cloth)),('rope1',I),('rope2',pitch(tail))]:
            self.follow(n,r)
    def follow(self,n,r=None):
        p,a,b=bones[n]
        self.pos[n]=self.pos[p]+self.rot[p]@(a-bones[p][1])
        self.rot[n]=self.rot[p] if r is None else r
        return self.pos[n]
    def leg(self,k,ankle,pole,foot):
        n,m,f='leg'+k,'shin'+k,'foot'+k
        a=self.follow(n)
        c,b,r,u=ik(a,ankle,pole,T,S,153)
        ref=axes(-Z,Y).T
        self.rot[n]=r@ref;self.rot[m]=u@ref;self.rot[f]=foot
        self.pos[m]=c;self.pos[f]=b
        self.res[n]=norm(ankle-b)
    def arm(self,k,target,tool,pole,reach=8,lift=0,spin=0):
        s=sides[k]
        n,m,h,g='arm'+k,'fore'+k,'hand'+k,'grip'+k
        self.follow('shoulder'+k,self.rot['chest']@yaw(-s*reach)@lean(-s*lift))
        a=self.follow(n)
        c,b,r,u=ik(a,target,pole,A,B+.08,145)
        ref=axes(down[k],-Y).T
        self.rot[n]=r@ref
        self.pos[m]=c
        self.pos[h]=c+B*u[:,0]
        # Turn the radius toward the thumb, allowing the haft to cant in the palm.
        shaft=unit(tool)
        hand=axes(u[:,0],shaft*s)
        fore=axes(u[:,0],mix(u[:,1],hand[:,1],.54))
        self.rot[m]=fore@ref
        self.rot[h]=hand@ref
        self.pos[g]=b
        self.rot[g]=axes(shaft,u[:,0])@pitch(0)@lean(0)@axes(-s*Y,down[k]).T
        if spin:self.rot[g]=axes(shaft,u[:,0])@pitch(spin)@axes(-s*Y,down[k]).T
        self.res[n]=norm(target-b)
    def move(self,d):
        for n in self.pos:
            if n!='root':self.pos[n]=self.pos[n]+d
        return self
    def palette(self):
        return np.array([np.column_stack([self.rot[n],self.pos[n]-self.rot[n]@bones[n][1]]) for n in names])
    def edge(self):return self.pos['gripR']-self.rot['gripR']@Y*1.25
def rot(a,b=0,c=0):return yaw(b)@pitch(a)@lean(c)
hang=.60
def idle(t):
    def key(t,*ks):return solve(ks,t,102)
    def swing(t):return sin(2*np.pi*t/102)
    def exhale(t):
        return key(t,(0,0),(19,0),(32,.15),(45,1),(50,.94),(55,1),(61,.69),(73,-.065),(82,0))[0]
    h=v(.048*swing(t),.034*swing(t+24),hang+.007*swing(2*t))
    f=Pose(h,rot(-11+4*swing(t-1),4*swing(t-2),-3*swing(t)),rot(36+4*swing(t-4)+7*exhale(t-2),-5-6*swing(t-6),-3+3*swing(t-4)),rot(14+7*swing(t-9)+15*exhale(t-5),6-34*exhale(t-5)+6*swing(t-8),-6+5*swing(t-7)), -22+6*swing(t-3),2*swing(t-5))
    for k,s in sides.items():
        p=t-6 if s>0 else t-14
        feel=key(p,(0,0),(15,.3),(30,1),(38,.93),(47,1),(72,-.12),(89,0))[0]
        foot=rot(35+12*swing(p-7)-19*feel,11*s+6*swing(p-4),4*s)
        a=v(s*(.117+.036*swing(p)),.322+.061*feel+.037*swing(p-5),(-.257 if s>0 else -.443)+.035*swing(p+6)+.046*feel)
        f.leg(k,h+a,v(.206*s,1,.24),foot)
    f.arm('R',h+v(.44+.036*swing(t-9),.524+.046*swing(t-7),.197+.053*swing(t-8)),v(.19+.060*swing(t-12),.54+.07*swing(t-11),-.86),v(1.63,-.73,-1.55),10,4)
    l=exhale(t-4)
    fist=mix(v(-.303-.024*swing(t-10),.53+.025*swing(t-9),.277+.025*swing(t-5)),v(-.117,.528,.512),l)
    f.arm('L',h+fist,v(-.13-.66*l+.09*swing(t-12),.38+.45*l+.25*swing(t-11),.96-.42*l),v(-.84,-.70,-.90),10+10*l,0,24*swing(t-12)+36*l)
    return f
def idle2(t):
    def pulse(t):return solve([(0,.0),(9,.85),(13,1),(24,-.17),(30,0),(42,.68),(45,.64),(51,.87),(64,-.3)],t,72)[0]
    def wave(t):return sin(t*np.pi/36)
    h=v(.042*wave(t),-.055+.022*wave(t+12),.797+.038*pulse(t))
    f=Pose(h,rot(7-4*pulse(t),9,-3*wave(t)),rot(37-10*pulse(t-3),-8+4*wave(t-4),3*wave(t-3)),rot(27-16*pulse(t-6),8+16*wave(t-6),-7),-12+5*pulse(t-3),2*wave(t-6),-2+6*wave(t-4))
    for k,s in sides.items():f.leg(k,v(.143*s,.142*s,.08),v(.43*s,1,0),yaw(13*s))
    g=h+v(.374-.045*wave(t-7),.544,.134+.033*pulse(t-6))
    z=g[2]-.036-.026*(1+wave(t-10))
    f.arm('R',g,v(.115,sqrt(1.25**2-z*z-.115**2),-z),v(.73,-.62,-1.71),11)
    f.arm('L',h+v(-.345,.295+.079*wave(t-9),-.096+.081*pulse(t-6)),v(-.28,.9,.46+.27*wave(t-11)),v(-.70,-1,-.32),4,0,12*wave(t-8))
    return f
# Contact stations specified in frame time. The shorter right support bears
# weight under the tool. The long left support then drives the recovery.
contact={'R':(0,15,.465),'L':(14.5,19,.562)}
def footprint(k,u):
    start,length,reach=contact[k]
    s=sides[k]
    y=reach-u/15
    angle=curve(u,[(0,-9),(1.45,0),(length-5,0),(length-2.5,19),(length,43)])[0]
    pivot=v(0,.203 if angle>0 else -.071,-.076 if angle>0 else -.08)
    R=pitch(angle)
    return v(s*.114,y,.08)+pivot-R@pivot,angle
def walk2(t):
    def path(t,*ks):return solve(ks,t,33)
    x,z,a,b=path(t,(0,.008,.707,-13,-4),(2.3,.036,.679,-10,-6),(7,.044,.777,0,-5),(11,.017,.716,9,-2),(14.5,-.012,.675,15,2),(17,-.039,.671,12,6),(24,-.061,.829,0,5),(29,-.034,.776,-10,2),(32,-.002,.724,-14,-3))
    h=v(x,0,z)
    c,d=path(t-2,(0,27,9),(3,36,11),(9,29,0),(16,24,-14),(20,27,-9),(25,21,0),(30,25,7))
    e,g=path(t-4,(0,20,4),(5,33,7),(11,16,-4),(16,21,-8),(22,12,-4),(28,14,5))
    f=Pose(h,rot(6,a,b),rot(c,d,-b*.62),rot(e,g,b*.36),-26-14*sin(t*.38),9*sin(t*.19),-9+11*sin(4*pi*(t-4)/33))
    for k,s in sides.items():
        start,l,r=contact[k];u=(t-start)%33
        if u<=l: ankle,angle=footprint(k,u)
        else:
            p,th=footprint(k,l);end,last=footprint(k,0)
            j=(u-l)/(33-l)
            y,z,angle=curve(j,[(0,p[1],p[2],th),(.095,p[1]-.045,p[2]+.069,62),(.26,-.416,.319 if s>0 else .407,71),(.51,.037,.239 if s>0 else .306,35),(.72,.427,.18,5),(.874,end[1]+.06,.139,-13),(1,end[1],end[2],last)])
            q=smooth((j-.91)/.09)
            ankle=v(s*(.114+.024*sin(j*pi)),mix(y,end[1]+(33-u)/15,q),mix(z,end[2],q))
        f.leg(k,ankle,v(s*.20,1,0),pitch(angle))
    # Plant the chisel as a third support. Its centre of contact has the same
    # backwards velocity as a planted sole, and rises in an asymmetric arc.
    if t%33<=10:
        tip=v(.456,.858-(t%33)/15,.004)
    else:
        tip=curve(t%33,[(10,.456,.858-10/15,.004),(11.4,.47,.136,.045),(16,.568,.407,.163),(22,.531,1.019,.144),(26,.475,1.174,.09),(31,.457,.987,.028),(33,.456,.858,.004)])
    dx,dy=path(t-1,(0,.052,.414),(4,.032,.208),(10,.006,-.082),(15,.125,.201),(20,.135,.609),(25,.099,.645),(30,.066,.52))
    vec=v(dx,dy,-sqrt(1.25**2-dx*dx-dy*dy))
    f.arm('R',tip-vec,vec,v(1.19,-1.78,-.46),14,6)
    a,b=path(t-3,(0,.443,.10),(4,.372,.048),(10,.103,-.061),(14,-.099,-.113),(17,-.07,-.098),(25,.31,.047),(30,.48,.126))
    f.arm('L',h+v(-.342,a,b),v(-.26,.92-a,.5+a),v(-.9,-.83,-.75),5,0,14*sin(t*tau33))
    return f
pi=np.pi;tau33=2*pi/33
def trial(i):
    if i==0:
        h=v(0,0,.812)
        f=Pose(h,rot(5,11),rot(21,-18,10),rot(14,12),-15)
        for k,s in sides.items():f.leg(k,v(s*.15,s*.203,.08),v(.28*s,1,0),yaw(9*s))
        f.arm('R',v(.376,.561,1.21),v(.15,.24,-1),v(.9,-.3,-1),13)
        f.arm('L',v(-.214,-.182,1.937),v(.02,-.89,.53),v(-1,1,0),16,38,36)
    elif i==1:
        h=v(0,0,.249)
        f=Pose(h,rot(62),rot(125,4),rot(85,0,3),0)
        for k,s in sides.items():
            f.leg(k,v(.13*s,-.62,.178),v(.42*s,.26,-1),pitch(59))
        dest=v(.284,.88,-1.38)
        shaft=unit(v(-.095,.18,-1))
        f.arm('R',dest-1.25*shaft,shaft,v(1.6,-.16,-.5),18)
        f.arm('L',v(-.47,.57,.463),v(-.4,.96,.24),v(-1,-.7,-.35),18)
    elif i==2:
        h=v(0,0,.154)
        f=Pose(h,rot(89),rot(86),rot(64,-43),109,0,35)
        for k,s in sides.items():f.leg(k,v(.208*s,-.786,.164),v(1.34*s,0,-.52),rot(146,22*s))
        f.arm('R',v(.354,1.134,.118),v(.59,.806,.14),v(1,-.55,.04),28,34)
        f.arm('L',v(-.334,1.182,.138),v(-.89,.13,.21),v(-1,-.5,-.08),25,35)
    else:
        h=v(0,0,.45)
        f=Pose(h,rot(13,-11),rot(38,8),rot(14,11),-12)
        f.leg('R',v(.163,-.353,.20),v(.23,.73,-.64),pitch(45))
        f.leg('L',v(-.195,.459,.08),v(-.33,1,1),yaw(-15))
        f.arm('R',v(.39,.572,.606),v(.13,1,-.541),v(1,-.6,-1.3),14)
        f.arm('L',v(-.418,.513,.716),v(-.33,.69,.88),v(-1,-.95,-.6),15)
    return f
