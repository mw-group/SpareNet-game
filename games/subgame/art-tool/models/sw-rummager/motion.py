"""Control rig. Metres, +X left, -Y forward, time controls in 30 Hz frames."""
import os,sys
from form import *
sys.path.insert(0,os.path.abspath('refs'))
from rig import curve,ik
I=np.eye(3);O=Z*0
def spin(axis,deg):
    a=radians(deg);c=cos(a);s=sin(a)
    x,y,z=axis
    return I*c+(1-c)*np.outer(axis,axis)+s*np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
def rx(q):return spin(X,q)
def ry(q):return spin(Y,q)
def rz(q):return spin(Z,q)
def rot(a=0,b=0,c=0):return rz(b)@ry(c)@rx(a)
def swing(a,b):
    a=unit(a);b=unit(b)
    c=np.cross(a,b);q=norm(c)
    if q<1e-8:return I
    return spin(c/q,np.degrees(np.arctan2(q,a@b)))
bones={}
def add(k,p,h,t):bones[k]=(p,np.asarray(h)*.001,np.asarray(t)*.001)
add('root',None,(0,0,0),(0,-125,0))
add('hips','root',(0,64,482),(0,13,544))
add('spine','hips',(0,13,544),(0,-75,608))
add('chest','spine',(0,-75,608),(0,-208,647))
add('neck','chest',(0,-208,647),(0,-282,639))
add('head','neck',(0,-282,639),(0,-402,617))
for s in [1,-1]:
    k=side(s)
    add('arm'+k,'chest',(s*201,-147,647),(s*246,-82,439))
    add('fore'+k,'arm'+k,(s*246,-82,439),(s*270,-195,254))
    add('hand'+k,'fore'+k,(s*270,-195,254),(s*254,-239,74))
    add('leg'+k,'hips',(s*90,64,482),(s*112,-128,225))
    add('shin'+k,'leg'+k,(s*112,-128,225),(s*102,0,65))
    add('foot'+k,'shin'+k,(s*102,0,65),(s*137,-146,23))
add('bundle1','chest',(0,-220,723),(0,70,684))
add('bundle2','bundle1',(0,70,684),(0,188,1108))
lengths={'idle':72.,'rummage':60.,'walk':18.6}
class Pose:
    def __init__(self):
        self.R={'root':I}
        self.H={'root':O}
        self.error={};self.plant={}
    def attach(self,n,r=None):
        p,a,b=bones[n];self.H[n]=self.H[p]+self.R[p]@(a-bones[p][1])
        self.R[n]=self.R[p] if r is None else r
    def body(self,h,hip,chest,look,load,tip,back=None):
        self.H['hips']=np.asarray(h)
        self.R['hips']=rot(*hip)
        self.attach('spine',rot(*(mix(np.array(hip),np.array(chest),.54) if back is None else back)))
        self.attach('chest',rot(*chest))
        self.attach('neck',rot(*mix(np.array(chest),np.array(look),.52)))
        self.attach('head',rot(*look))
        self.attach('bundle1',self.R['chest']@rot(*load))
        self.attach('bundle2',self.R['bundle1']@rot(*tip))
    def limb(self,s,arm,goal,pole,end):
        n,m,l=[a+side(s) for a in (['arm','fore','hand'] if arm else ['leg','shin','foot'])]
        self.attach(n)
        P=self.H[n]
        e1=bones[n][2]-bones[n][1];e2=bones[m][2]-bones[m][1]
        C,B,_,_=ik(P,np.array(goal),np.array(pole),norm(e1),norm(e2),151 if arm else 155)
        self.R[n]=swing(e1,C-P)
        self.H[m]=C
        self.R[m]=swing(self.R[n]@e2,B-C)@self.R[n] if arm else swing(e2,B-C)
        self.H[l]=B;self.R[l]=end
        self.error[n]=norm(np.array(goal)-B)
    def foot(self,s,y=0,x=.102,z=.065,tilt=0,turn=0,roll=0,plant=False):
        self.limb(s,False,(s*x,y,z),(s*.32,-1,0),rot(tilt,s*turn,s*roll))
        if plant:self.plant[side(s)]=np.array([s*x,y,z])
    def arms(self,s,q,pole=(.61,.94,-.21)):
        x,y,z,flex,turn,tilt=q
        self.limb(s,True,(s*x,y,z),(s*pole[0],*pole[1:]),rot(flex,s*turn,s*tilt))
        # Clamp excessive wrist flexion when the wrist leads the recovering elbow.
        n='hand'+side(s);fore='fore'+side(s)
        u=unit(self.H[n]-self.H[fore]);t=unit(self.R[n]@(bones[n][2]-bones[n][1]))
        bend=np.degrees(np.arccos(np.clip(u@t,-1,1)))
        if bend>61:t=spin(unit(np.cross(t,u)),bend-61)@t
        hand_axis=self.R[fore]@(bones[n][2]-bones[n][1])
        self.R[n]=swing(hand_axis,t)@self.R[fore]
    def skin(self,m):
        out=np.zeros_like(m.p)
        for n,(par,a,b) in bones.items():
            w=np.array([q.get(n,0) for q in m.w])
            if w.max()>0:out+=w[:,None]*((m.p-a)@self.R[n].T+self.H[n])
        return out

def loop(t,T,keys):return curve(t,[*keys,(T,*keys[0][1:])],T)
def idle(t):
    f=Pose()
    def k(d,keys):return loop(t-d,72,keys)
    weight=[(0,0,.064,.472,1),(8,-.006,.074,.452,3),(19,.004,.062,.481,-2),(25,.001,.06,.474,0),
            (35,-.023,.085,.417,6),(41,-.054,.087,.405,7),(49,-.064,.081,.43,5),
            (56,-.054,.078,.414,6),(62,-.044,.083,.421,5),(68,.002,.068,.476,0)]
    x,y,z,p=k(0,weight)
    q=k(2,weight)[3]
    head=[(0,-1,-13,1),(6,8,-15,-2),(9,11,19,4),(11,7,26,5),(14,8,21,3),
          (17,1,20,3),(19,6,20,4),(21,-3,20,2),(23,5,21,1),(26,4,22,3),
          (30,12,-21,-6),(33,15,-28,-4),(38,13,-24,-4),(46,18,-9,-4),(54,13,2,-3),
          (61,12,4,0),(65,-4,-15,2),(69,0,-14,1)]
    look=k(0,head)
    f.body((x,y,z),(p*.52,-x*61,x*-46),(q*.67, k(2,head)[1]*.12,55*x),look,
           (-k(4,weight)[3]*.64,0,x*65),(p*.34,-k(5,head)[1]*.12,-x*83))
    f.foot(-1,plant=True)
    sx,sy,sz,r,ang=k(0,[(0,.102,0,.065,0,0),(36,.102,0,.065,0,0),(40,.091,.032,.093,4,-15),
        (45,.023,-.033,.154,16,-41),(49,-.001,-.041,.115,7,-43),(52,.019,-.035,.155,17,-44),
        (55,-.002,-.037,.112,8,-43),(58,.015,-.036,.148,17,-41),(62,.09,.014,.084,6,-11),
        (64,.102,0,.065,0,0)])
    f.foot(1,sy,sx,sz,r,ang,plant=sz<=.0651)
    for s in [1,-1]:
        ax,ay,az,ap=k(3 if s==1 else 5,weight)
        d=k(5 if s==1 else 7,head)[0]
        f.arms(s,(.271+ax*s+.010*s,-.20-.004*ap-.013*s,.245+(az-.47)*.68+.013*s,-6-d*.77,3+2*ap,7+ap))
    return f

def rummage(t):
    f=Pose()
    def k(delay,keys):return loop(t-delay,60,keys)
    body=[(0,.415,6,1),(3,.387,11,-6),(7,.411,6,7),(11,.382,12,-6),(15,.414,7,7),
          (19,.381,12,-4),(22,.394,11,1),(27,.478,-5,4),(30,.486,-7,5),(33,.466,-4,6),
          (35,.448,1,12),(39,.493,-12,-18),(42,.489,-10,-24),(46,.446,0,-7),
          (50,.458,-3,3),(54,.441,3,1),(58,.417,7,0)]
    h,p,y=k(0,body);_,q,r=k(1.5,body)
    look=k(0,[(0,17,0,0),(6,22,-6,1),(13,20,5,-2),(19,26,1,-2),(24,19,-3,0),
       (28,8,-6,-4),(31,4,7,6),(33,9,-8,-5),(35,6,10,3),(38,0,13,4),
       (42,5,8,3),(46,13,-2,1),(50,12,-4,-3),(55,21,3,0)])
    f.body((.012*y/10,.048,h),(p*.44,y*.38,-y*.17),(q,r*.79,r*.26),look,
           (-k(3,body)[1]*.32,k(3,body)[2]*-.4,-r*.17),(-k(5,body)[1]*.38,k(5,body)[2]*.38,y*.21))
    for s in [-1,1]:
        f.foot(s,.036*s,.14,plant=True)
        rest=(.178,-.32,.246,-24,-13,18)
        if s<0:
            dig=[(0,.21,-.44,.306,-41,-16,7),(2.7,.177,-.38,.189,-9,-17,14),
                 (5.2,.33,-.301,.267,24,-6,13),(7.4,.243,-.335,.334,-60,-6,12),
                 (10.6,.168,-.385,.193,-8,-23,17),(13,.329,-.297,.267,27,-15,11),
                 (15.8,.218,-.356,.30,-59,-10,13),(19,.161,-.379,.19,-17,-26,13),
                 (22,.157,-.43,.227,-16,-12,26),(25,.166,-.518,.382,-97,-11,11),
                 (28,.121,-.524,.562,-146,-21,16),(31,.100,-.525,.574,-145,-14,16),
                 (33,.134,-.498,.544,-130,-15,13),(35,.245,-.484,.48,-107,7,-22),
                 (37,.461,-.373,.675,-166,-3,-32),(39,.566,-.154,.879,-218,-4,-9),
                 (41.2,.552,.055,.794,-271,10,17),(44,.551,.091,.623,-312,4,20),
                 (48,.412,-.095,.413,-353,10,7),(53,.272,-.196,.246,-371,4,11),
                 (57,.241,-.28,.256,-381,-9,8)]
            if t%60>36:
                dig[0]=(0,*dig[0][1:4],dig[0][4]-360,*dig[0][5:])
            else:
                dig=[(t0,x,y,z,a+(360 if t0>44 else 0),b,c) for t0,x,y,z,a,b,c in dig]
        else:
            dig=[(0,.283,-.23,.24,16,-5,19),(3.7,.238,-.413,.315,-41,-8,13),(6.8,.174,-.383,.192,-8,-16,13),
                 (9,.306,-.227,.243,27,-6,4),(11.8,.225,-.38,.317,-55,-7,12),(14.7,.175,-.379,.191,-10,-17,11),
                 (17,.309,-.241,.246,18,-5,14),(20,.182,-.38,.2,-46,-15,23),
                 (23,.165,-.439,.279,-51,-29,18),(27,.162,-.492,.492,-139,-25,15),
                 (29,.116,-.528,.555,-144,-12,24),(32,.143,-.516,.528,-134,-18,18),
                 (36,.256,-.401,.338,-52,3,15),(40,.334,-.38,.378,-87,7,-14),
                 (44,.403,-.36,.346,-44,-3,-7),(48,.292,-.241,.272,-18,-15,8),
                 (52,*rest),(56,.164,-.336,.193,-18,-10,7)]
        q=k(0,dig)
        q[3:]=k(1,dig)[3:]
        pole=k(1,[(0,.69,.75,-.18),(21,.6,.82,-.23),(25,.93,.39,-.42),(32,.73,.56,-.74),
                 (36,.84,.61,-.44),(39,.16,.89,-.44),(42,.22,.15,-1),(44,.9,-.31,-.72),(46,1,-.33,-.31),(49,1,.55,-.12),(55,.55,.9,-.22)])
        if s<0 and 38<t%60<49:
            a=np.clip(min((t%60-38)/2.4,(49-t%60)/3.4),0.,1.)
            pole=mix(pole,np.array([.2,-.49,-1]),a*a*(3-2*a))
        f.arms(s,q,pole)
    return f

def walk(t):
    f=Pose()
    step=[(0,.45,5),(2.2,.412,9),(3.6,.42,7),(5.4,.466,1),(6.8,.476,-1),(7.8,.476,2)]
    sway=[(0,.019,8,-5),(2.6,.039,3,-8),(5,.025,-4,-5),(7,-.002,-9,1),
          (9.3,-.019,-8,5),(11.9,-.039,-3,8),(14.3,-.025,4,5),(16.3,.002,9,-1)]
    def s(d):return loop(t-d,18.6,sway)
    def b(d):return loop(t-d,9.3,step)
    x,y,r=s(0);h,p=b(0)
    f.body((x,.058,h),(p*.42,y*.73,r*.56),(b(1)[1],-s(1)[1]*.77,-s(1)[2]*.58),
           (b(2)[1]+4,-s(2)[1]*.48,-s(2)[2]*.39),
           (-b(2)[1]*.63,s(2)[1]*.8,s(2)[2]*.95),(-b(3)[1]*.51,s(3)[1]*.81,s(3)[2]*.86))
    for k in [1,-1]:
        u=(t+2.32-(9.3 if k<0 else 0))%18.6
        vel=3.5/30
        if u<=4.72:
            f.foot(k,-.222+vel*u,.112,plant=True)
        else:
            y,z,r=curve(u,[(4.72,-.222+vel*4.72,.065,0),(5.46,.40,.129,19),(7.2,.454,.211,49),
                 (9.6,.347,.238,61),(11.5,.115,.199,48),(14.6,-.19,.146,13),
                 (16.3,-.282,.137,-12),(17.4,-.289,.114,-9),(18.6,-.222,.065,0)])
            a=np.clip((u-17.8)/.8,0,1)**2
            y=mix(y,-.222+(18.6-u)*vel,a);z=mix(z,.065,a);r*=1-a
            f.foot(k,y,.112+.072*sin(pi*(u-4.72)/13.88)**2,z,r)
        arm=[(0,.312,.023,.341,31,-3,6),(2.8,.33,-.074,.26,19,-2,7),
             (5.6,.291,-.368,.30,-18,4,17),(9.3,.201,-.492,.414,-63,-7,11),
             (11.6,.221,-.447,.357,-58,-13,23),(14.6,.332,-.178,.258,-20,-8,9),(17.5,.34,.008,.317,20,-3,4)]
        q=loop(u-.33,18.6,arm);q[3:]=loop(u-1.7,18.6,arm)[3:]
        f.arms(k,q)
    return f
moves={'idle':idle,'rummage':rummage,'walk':walk}

def hard_poses(m=None):
    low=Pose()
    low.body((0,.104,.33),(13,0,0),(32,0,0),(23,-7,0),(116,0,0),(-41,0,0))
    # The slide of the sheet over the shoulder draws its knot forward.
    low.H['bundle2']=v(0,-.738,.412)-low.R['bundle2']@v(0,.12,.154)
    for s in [-1,1]:
        low.foot(s,.04,.187,turn=15)
        low.arms(s,(.212,-.557,.222,-62,-16,0),(.68,.6,-.26))
    sit=Pose()
    sit.body((0,.084,.249),(-6,0,0),(-35,-7,1),(-16,-22,3),(-1,0,0),(12,0,0))
    for s in [-1,1]:
        sit.limb(s,False,(s*.338,-.345,.077),(s*.26,-.38,.92),rot(-61,s*25,0))
        sit.arms(s,(.32,-.261,.246,-17,-8,4))
    sup=Pose()
    sup.body((0,0,.79),(-148,2,0),(-124,4,-5),(-84,-13,4),(0,0,0),(-2,0,-2))
    for s in [-1,1]:
        sup.limb(s,False,(.19*s,-.361+.052*s,.952+.076*s),(s*.35,-.23,1),rot(-72-s*18,s*8,2))
        sup.arms(s,(.488,.19+.077*s,.768+.083*s,-97,-37,-18),(.55,-.8,.38))
    if m:
        from copy import copy
        for f in [low,sit,sup]:
            a,b=map(copy,m[:2]);a.p=f.skin(a);b.p=f.skin(b)
            def translate_person(delta):
                for key in f.H:
                    if key not in ('root','bundle2'):f.H[key]=f.H[key]+delta
            b.p[:,2]-=b.p[:,2].min()
            if f is sit:a.p[:,2]-=a.p[:,2].min()
            if f is sup:settle(a,b,Z)
            else:settle(b,a,-Y if f is low else Y)
            translate_person(a.p[0]-f.skin(m[0])[0])
            f.H['bundle2']=f.H['bundle2']+(b.p[0]-f.skin(m[1])[0])
    return [low,sit,sup]
def demos():
    return [[moves[n](t) for t in times] for n,times in [('idle',[0,8,11,17,23,32,41,45,52,60]),('rummage',[0,3,7,15,21,28,34,39,43,50]),('walk',np.arange(10)*1.86)]]

def seat_load(f,skins):
    # The gathered corners slide on the back when the contents rock.
    from copy import copy
    a,b=map(copy,skins[:2]);a.p=f.skin(a);b.p=f.skin(b)
    a.f=a.f[np.isin(a.tag,['coat','scarf','sleeveR','sleeveL'])]
    b.f=b.f[np.isin(b.tag,['underside','sheet'])]
    p=b.p[0].copy()
    settle(b,a,f.R['chest']@unit(v(0,.64,.77)),quiet=True)
    delta=b.p[0]-p
    for k in ['bundle1','bundle2']:f.H[k]=f.H[k]+delta
    return f
