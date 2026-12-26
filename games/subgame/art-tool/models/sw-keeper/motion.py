"""Pose the control skeleton in the hero's authoring coordinates (right, forward, up)."""
import sys, os, json, struct
sys.path.insert(0,os.path.abspath("refs"))
from rig import *
def glb(path):
    data=open(path,'rb').read()
    l,=struct.unpack_from('<I',data,12)
    return json.loads(data[20:20+l]),data[28+l:]
hero,raw=glb("refs/sw-hero.glb")
sk=hero['skins'][0]
ib=hero['bufferViews'][hero['accessors'][sk['inverseBindMatrices']]['bufferView']]
inverse=raw[ib['byteOffset']:ib['byteOffset']+ib['byteLength']]
bind=np.linalg.inv(np.frombuffer(inverse,'<f4').astype(float).reshape(-1,4,4).transpose(0,2,1))
names=[hero['nodes'][i]['name'] for i in sk['joints']]
conv=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)
refs={n:conv@m[:3,:3] for n,m in zip(names,bind)}
for n,m in zip(names,bind):
    if n not in bones:
        a=conv@m[:3,3];r=refs[n]
        bone(n,{'cape1':'chest','cape2':'cape1'}.get(n,'hips'),a,a+r[:,1]*.37,r[:,2])
lengths={'stay':180,'talk':120,'bow':54,'flinch':36}
scale=1.72/1.8
grasp=v(.147,-.026,-.026)
def handbase(s):
    # axis of metacarpals, dorsal frame
    return axes(v(-.47*s,1,-.085),Z)
def hold(f,k,origin,rot,lift,reach,nudge,g):
    s=sides[k]
    a,b,h='arm'+k,'fore'+k,'hand'+k
    clav='shoulder'+k
    f.attached(clav,f.rot('chest')@yaw(-s*reach)@lean(-s*lift))
    f.attached(a)
    A=f.pos(a)
    W=origin+rot@(grasp*g*[s,1,1])
    pole=f.rot('chest')@v(s*(.88+nudge),-1,-.54)
    C,B,aa,bb=ik(A,W,pole,.315,.267,156)
    # Independent roll distribution keeps scye and cuff unpinched.
    normal=unit(np.cross(v(s,0,0),aa[:,0]))*s
    f.move(a,A,axes(aa[:,0],-normal))
    f.move(b,C,axes(bb[:,0],-(rot@Z*.85+f.rot('chest')@Y*.42)))
    f.move(h,B,rot@handbase(s))
    f.d[h]=(B,f.rot(h)*g)
    for n in ['grip'+k,'fingers'+k]:f.attached(n)
    f.errors[k]=norm(B-W)
def wipe(t):
    # Position of the linen, relative to the package
    contact=v(.015,.084,-.053)
    H,J,K,q=curve(t,[
        (0,*contact,0),(16,*contact,0),
        (22,.09,.14,-.016,.13),(29,.132,.084,.112,.68),
        (35,.086,.029,.088,1),(38,.081,.024,.0725,1),
        (52,-.071,.01,.0725,1),(55,-.075,.012,.075,1),
        (63,.074,-.009,.114,.96),(68,.081,-.012,.0725,1),
        (82,-.063,-.022,.0725,1),(86,-.066,-.022,.074,1),
        (93,.075,.043,.123,.94),(99,.137,.101,.056,.41),
        (104,.062,.13,-.026,.04),(110,*contact,0),(180,*contact,0)])
    R=lean(-67*q)@pitch(-90*q)
    return v(H,J,K)-R@contact,R
def correct(t):
    q=curve(t,[(0,0),(13,0),(17,.4),(21,1),(26,1),(29,.68),(32,.17),(35,0),(36,0)])[0]
    r=yaw(-71*q)
    dest=curve(t,[(0,0,0,0),(13,0,0,0),(16,.088,.054,.064),(19,.078,-.009,.195),
           (21,.089,-.205,.282),(23,.073,-.241,.298),(26,.074,-.248,.257),
           (28,.095,-.084,.235),(31,.136,.083,.123),(34,.009,.012,.002),(35,0,0,0),(36,0,0,0)])
    return dest,r
def pose(name='talk',t=0,bindPose=False):
    f=Frame()
    h=v(0,-.009,.958)
    pitchH=pitchS=pitchC=turn=leanC=leanH=0.
    look=v(-4,2,0)
    shift=v(0,.278,.997)
    local=I
    step=height=0
    lag=0
    rise=0
    reach=3
    nudge=0
    right=O;delta=I
    def value(d,keys):
        return curve(t-d,keys,lengths[name] if name in ('stay','talk') else 0)[0]
    def controls(keys,delay=0):
        return curve(t-delay,keys,lengths[name] if name in ('stay','talk') else 0)
    if name in ('talk','bow'):
        formal=name=='bow'
        arc=[(0,0),(3,0),(8,3.2),(22,30.1),(25,30.65),(30,30),(35,28.6),(46,-.46),(49,0),(54,0)] if formal else [(0,0),(10,0),(15,-.42),(31,5.7),(35,5.9),(44,5.45),(61,-.38),(68,0),(120,0)]
        def hinge(delay):return value(delay,arc)
        pitchH=hinge(0)*.93;pitchS=hinge(1);pitchC=hinge(2)
        h+=v(0,-.00185,-.00022)*pitchH
        if formal:
            look=v(-4+hinge(4)*.105,2+hinge(4)*1.027,0)
        else:
            look+=controls([(0,0,0,0),(12,0,0,0),(23,3.2,2.3,-.6),(40,2.6,1.9,-.5),
              (55,-5.7,.4,1.4),(64,-9.2,-.4,1.65),(72,-8.5,0,1.4),(93,-8.4,.16,1.35),(110,.36,.1,-.15),(116,0,0,0),(120,0,0,0)],3)
            look[1]+=hinge(4)*.69
            turn=value(0,[(0,0),(18,0),(40,1.14),(68,-2.5),(93,-2),(115,0),(120,0)])
            breath=value(0,[(0,0),(8,0),(23,.4),(53,-.1),(79,1),(111,0),(120,0)])
            rise=breath*.67
            shift+=Z*.005*breath
        shift+=v(0,.00064,.0013)*hinge(3)
        local=pitch(-hinge(4)*.66)
        lag=.11*hinge(3)-.14*hinge(0)
    if name=='stay':
        # The long look comes after the dusting, with a small turn to catch the light.
        b=[(0,0),(13,0),(26,1.8),(53,3.2),(64,2.65),(81,2),(103,1.7),(117,3.1),(143,3.3),(163,-.25),(173,0),(180,0)]
        pitchH=value(0,b)*.55;pitchS=value(1,b)*.84;pitchC=value(3,b)
        h+=v(.004,-.003,-.0005)*pitchH
        turn=value(1,[(0,0),(12,0),(29,-2),(48,-5),(66,-2.3),(85,-4.2),(105,1.1),(121,5.5),(141,5.3),(165,-.4),(175,0),(180,0)])
        look=controls([(0,-4,2,0),(9,-4,2,0),(26,2,25,-2),(34,.7,24.5,-2.1),(49,-5.5,26.5,-.6),
           (64,3.3,24.7,-2.2),(86,-3.5,25,0),(109,3,22,1),(120,7,29,5),(135,7.3,30,5.2),(146,6.7,29,4.5),(163,-4.8,1.3,-.1),(173,-4,2,0),(180,-4,2,0)])
        sh=controls([(0,0,0,0),(11,0,0,0),(29,-.024,.016,.035),(51,-.028,.018,.032),(76,-.024,.008,.039),(90,-.018,.011,.041),(107,-.009,.018,.064),
           (121,.011,.049,.168),(128,.01,.05,.163),(144,.008,.049,.16),(163,-.002,-.002,-.003),(173,0,0,0),(180,0,0,0)],2)
        shift+=sh
        spin,tilt,roll=controls([(0,0,0,0),(14,0,0,0),(32,-4,0,1),(87,-3,1,0),(104,1,0,-2),(123,-17,-18,-6),(132,-14,-16,-5),(145,-14.5,-16,-5.4),(165,-1,.9,.4),(174,0,0,0),(180,0,0,0)],3)
        local=yaw(spin)@pitch(tilt)@lean(roll)
        rise=sh[2]*19
        # Hand follows the pressed corner of the folded linen. Lift between strokes.
        right,delta=wipe(t)
    if name=='flinch' and 0<t<36:
        # soles remain fixed except the one recovery step
        jolt=[(0,0),(1,0),(5,1),(8,.88),(14,.44),(18,.46),(25,-.015),(30,0),(36,0)]
        a=value(0,jolt);b=value(2,jolt)
        h+=v(.029,-.108,-.048)*a
        step,height=controls([(0,0,0),(2,0,0),(5,.141,.065),(8,.211,0),(16,.211,0),(19,.101,.043),(22,0,0),(36,0,0)])
        pitchH=-4*a;leanH=3*a
        shock=[(0,0),(2,-10),(3,-11),(7,8),(10,10.2),(16,4.5),(23,3),(31,-.3),(34,0),(36,0)]
        pitchS=value(1,shock)*.68;pitchC=value(0,shock)
        turn=-9*b;leanC=4*b
        look+=controls([(0,0,0,0),(1,0,0,0),(4,-10,4,-4),(9,-4,23,4),(14,1,20,2),(20,1,26,-3),(24,2,25,-3),(33,-.2,-.4,.3),(36,0,0,0)])
        shift+=controls([(0,0,0,0),(2,0,0,0),(6,-.018,-.045,.149),(10,-.014,-.064,.153),(14,-.032,-.03,.092),(19,-.048,.017,.03),(26,-.042,.009,.01),(33,.002,0,-.002),(36,0,0,0)])
        local=pitch(-12*b)@lean(5*b)
        rise=4.5*b
        lag=7*(b-a)
        # brush down the chest label by its thread
        right,delta=correct(t)
    hip=pitch(pitchH)@lean(leanH)
    spine=yaw(turn*.53)@pitch(pitchS)@lean(leanC*.6)
    chest=yaw(turn)@pitch(pitchC)@lean(leanC)
    look[1]=pitchC+min(look[1]-pitchC,26+.15*max(0,look[1]-pitchC-26))
    head=yaw(look[0])@pitch(look[1])@lean(look[2])
    neck=yaw(mix(turn,look[0],.52))@pitch(mix(pitchC,look[1],.79))@lean(mix(leanC,look[2],.63))
    f.trunk(h,hip,spine,chest,neck,head)
    for k,s in sides.items():
        x=.079*s;y=-.018*s
        if s>0:y-=step;x+=step*.24
        f.leg(k,v(x,y,.08+height*(s>0)),yaw(s*9),yaw(s*7)@Y)
    # parcel control at belt, wrist constraints in its local frame
    p=h+chest@(shift-v(0,-.009,.958))
    q=chest@local
    f.box=(p,q)
    # Preserve the parcel's 220 mm width even as the keeper is shorter than the hero.
    g=1 if bindPose else 1/scale
    hold(f,'L',p,q,rise,reach,nudge,g)
    hold(f,'R',p+q@right*(g if name=='stay' else 1),q@delta,rise,reach,nudge,g)
    knees=[f.pos('shin'+k)[1]-h[1] for k in sides]
    front=degrees(np.arcsin(max(0,max(knees)-.043)/.45))
    rear=degrees(np.arcsin(min(0,min(knees)-.026)/.45))
    f.attached('skirtF',pitch(lag*.24-front));f.attached('skirtB',pitch(lag*.19-rear))
    f.attached('cape1',pitch(lag*.45+pitchC*.55))
    f.d['cape2']=(f.pos('hips')+pitch(lag*.4-rear)@(rest['cape2'][0]-rest['hips'][0]),pitch(lag*.4-rear))
    return f
def xform(f,n):
    return f.rot(n),f.pos(n)-f.rot(n)@rest[n][0]
def undo(f,n,p):
    return f.rot(n).T@(p-f.pos(n))+rest[n][0]
if __name__=='__main__':
    f=pose()
    print(names,f.errors)
    for k,s in sides.items():
        for n in ['arm'+k,'fore'+k,'hand'+k]:
            print(n,f.pos(n),np.round(np.array([f.rot(n)@D for D in [Y,v(.643*s,0,.766),rest[n][1][:,0]]]),3))
    print('parcel at rest',undo(f,'handL',f.box[0]))
