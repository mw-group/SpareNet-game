"""Leaner motion stage. All action coordinates are actor right, forward, up."""
import sys,json,struct
from pathlib import Path
import rig
sys.modules['refs.rig']=rig
from refs import motion
sys.modules['motion']=motion
from refs.deliver import R,gltf,quat,names
from motion import bones,Pose,attitude,swing,D,sides
from rig import *
from math import pi
src=Path('refs/sw-leaner.glb').read_bytes()
jlen=struct.unpack_from('<I',src,12)[0]
doc=json.loads(src[20:20+jlen])
buf=src[28+jlen:]
def acc(i):
    a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']],offset=b['byteOffset'],count=b['byteLength']//{5126:4,5121:1,5123:2}[a['componentType']]).reshape(a['count'],-1)
P=acc(0)@gltf;J=acc(3);W=acc(4);F=acc(5).reshape(-1,3).astype(int)
weights=np.zeros((len(P),len(names)))
np.add.at(weights,(np.arange(len(P))[:,None],J),W)
def skin(f):
    M=np.array([np.column_stack((f.r(n),f.a(n)-f.r(n)@bones[n][1])) if n in f.d else np.column_stack((I,O)) for n in names])
    B=(weights@M.reshape(len(names),12)).reshape(-1,3,4)
    return (B[:,:,:3]*P[:,None,:]).sum(2)+B[:,:,3]
def rot(q):
    x,y,z,w=unit(q)
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def read_idle():
    f=Pose()
    tracks={c['target']['node']-2:acc(doc['animations'][0]['samplers'][c['sampler']]['output'])[0].astype(float) for c in doc['animations'][0]['channels'] if c['target']['path']=='rotation'}
    for j,n in enumerate(names):
        p=bones[n][0]
        A=f.r(p)@R[p] if p else gltf.T
        B=A@rot(tracks[j])@R[n].T
        if n=='root':f.d[n]=O,I
        elif n=='hips':f.d[n]=R['root']@acc(10)[0],B
        else:f.attach(n,B)
    return f
idle=read_idle()
def angles(A):
    return np.degrees([np.arctan2(-A[1,0],A[1,1]),np.arcsin(A[1,2]),np.arctan2(-A[0,2],A[2,2])])
base=(*idle.a('hips'),*(x for n in ('hips','spine','chest','neck','head') for x in angles(idle.r(n))))
# Curves on the rig. End effectors use a horizontal arm frame to keep a
# hanging hand heavy through spine flexion and lateral curvature.
# Each body row packs the hip centre, then the absolute yaw, forward
# pitch and left cant of hips, spine, chest, neck and head, in degrees.
def body(H,h,b,c,n,d):return (*H,*h,*b,*c,*n,*d)
def key(t,data):return (t,*data)
def track(*args):return [key(t,x) for t,x in zip(args[::2],args[1::2])]
def arm(x,y,z,reach=0,lift=4,twist=6,curl=6,pole=.72,heading=0,bend=0):
    return x,y,z,reach,lift,twist,curl,pole,heading,bend
r0=arm(.30152192,.08038,-.45766448,5.27319979,2.27319766,12.21,6.63525,.99)
l0=arm(.10854,.0157166,-.54989,-4.10928,6.08196,-5.395,.577,.42)
def foot(x,y,turn=0,z=0,roll=0,claw=0,spread=7):return x,y,turn,z,roll,claw,spread
fr=foot(.199,-.122,8,0,0,1.132,6)
fl=foot(-.245,.186,-6,0,0,.835,8)
sole={}
for k in sides:
    i=names.index('foot'+k)
    a=weights[:,i:i+2].sum(1)>.9999
    sole[k]=P[a]-bones['foot'+k][1],weights[a,i+1,None]
def plant(f,k,q):
    x,y,turn,z,roll,claw,spread=q
    footname='foot'+k
    # Heel and ball arcs, fading into an ankle position control for kneeling.
    s=sides[k];rotF=yaw(turn)@pitch(roll);rotT=yaw(turn)@pitch(roll+claw)
    p,w=sole[k];d=D(footname)
    ground=((p@rotF[2])*(1-w[:,0])+((p-d)@rotT[2]+d@rotF[2])*w[:,0]).min()
    shift=(I-pitch(roll))@v(0,.174 if roll>0 else -.079,-.101)
    aim=v(x,y,z-ground)+(yaw(turn)@Y)*shift[1]*(1-smooth((abs(roll)-50)/45))
    dist=aim-(f.a('hips')+f.r('hips')@(.134*s*X))
    rise=np.degrees(np.arctan2((yaw(turn)@Y)@dist,-dist[2]))
    pole=yaw(turn+s*spread)@pitch(-max(0.,rise-18))@Y
    A=f.limb('leg'+k,'shin'+k,aim,pole,True)
    f.d[footname]=A,rotF
    f.attach('toe'+k,rotT)
def reach(f,k,controls,target=None,fold=0):
    x,y,z,a,b,t,c,p,h,d=controls
    s=sides[k];sh='shoulder'+k
    f.attach(sh,f.r('chest')@yaw(-s*a)@lean(-s*b))
    G=yaw(h)
    B=f.attach('arm'+k)
    dest=B+G@v(s*x,y,z) if target is None else target
    # solve in heading space, using the original arm bend plane
    local=G.T@(dest-B)
    fac=smooth((local[2]+.448)/.239)
    axis=swing(-Z,local)
    pole=(1-fac)*v(p*s,-1,-.21)+fac*axis@v(p*s,-1.,0)
    pole=pole*(1-fold)+fold*v(.92*s,-.78,.17)
    U,V,_,_=ik(O,local,pole,norm(D('arm'+k)),norm(D('fore'+k)))
    f.errors['arm'+k]=norm(B+G@V-dest)
    f.d['arm'+k]=B,G@swing(D('arm'+k),U)
    M=I
    # Transport the lower arm in the same frame to avoid a roll singularity
    # as the elbow leaves the vertical.
    if fac>0:M=swing(-Z,(1-fac)*(-Z)+fac*unit(local))
    lower=G@M@swing(D('fore'+k),M.T@(V-U))
    f.d['fore'+k]=B+G@U,lower
    f.d['hand'+k]=B+G@V,lower@yaw(-s*t)@lean(s*c*.25)@pitch(d)
    f.attach('fingers'+k,f.r('hand'+k)@lean(s*c))
def build(t,B,R,L,FR,FL):
    b=curve(t,B)
    r=curve(t,R);l=curve(t,L)
    return b,r,l,curve(t,FR),curve(t,FL)
def get_pose(name,t):
    if t<=0 and name not in ('slump','killed','rise'):return idle
    if t>=lengths[name] and name not in ('open','killed','die'):return idle
    if t<=0 and name in joins:return get_pose(*joins[name])
    seq=moves[name]
    b,r,l,frc,flc=direct(name,t,*seq(t))
    f=Pose()
    f.core(b[:3],*b[3:].reshape(5,3))
    if name in ('open','killed','die','rise'):
        # Floor constraint on the actual kneecaps. Solve a vertical and
        # a differential pelvic adjustment against the two foot locks.
        blend={'open':smooth((t-16)/4),'die':smooth((t-14)/3),'killed':1.,'rise':smooth((5-t)/4)}[name]
        for _ in range(4):
            plant(f,'R',frc);plant(f,'L',flc)
            q=skin(f)
            delta=[]
            for k in sides:
                gap=q[(J[:,0]==names.index('shin'+k))&(P[:,2]>.405),2].min()
                delta.append(max(0,-.003-gap) if blend==0 else (-.003-gap)*(blend if gap>-.003 else 1))
            if max(abs(z) for z in delta)<.0002:break
            b[2]+=.47*sum(delta);b[5]+=183*(delta[0]-delta[1])
            f.core(b[:3],*b[3:].reshape(5,3))
    if name=='die':
        dive=curve(t,[(21,0),(28,9),(31,24),(35,24),(41,5),(43,5),(48,24),(51,24),(56,10),(60,24)])[0]
        for n in ('spine','chest','neck','head'):f.attach(n,pitch(dive)@f.r(n))
    lag=direct(name,max(t-2,0),*seq(max(t-2,0)))[0]
    f.attach('shirt',(pitch(.55*dive) if name=="die" else I)@attitude(*(.58*b[6:9]+.42*b[3:6]+.31*(lag[6:9]-b[6:9]))))
    plant(f,'R',frc);plant(f,'L',flc)
    for k,s,a in [('R',1,r),('L',-1,l)]:
        dest=None
        if name=='lean' and 94<t<125:
            knee=f.a('shin'+k)
            temp=Pose();temp.d['chest']=f.d['chest'];reach(temp,k,a)
            u=smooth((t-94)/8)*smooth((125-t)/5)
            contact=bump(t,100,103,119,121)
            grip=v(.193*s,.183,.177)*(1-contact)+contact*(v(.193,.174,.15) if s>0 else v(-.153,.128,.196))
            dest=temp.a("hand"+k)*(1-u)+u*(knee+grip)
            if k=='R':dest+=v(.018,.021,.0)*bump(t,120,122,123,125)
        if name=='lean' and k=='L' and dest is not None:
            dest+=v(-.054,.028,.013)*bump(t,120,122,123,125)
        reach(f,k,a,dest,smooth((t-12)/6) if name=="die" and k=="R" else 0)
    return f

lengths=dict(notice=24,lean=129,slump=84,press=51,turn=54,hurt=13.5,open=66,killed=48,rise=30,die=78)
joins=dict(slump=('lean',48),killed=('open',66),rise=('killed',48))
def travel(name,t):
    if name=='lean':return 9*min(1,max(0,(t-31.5)/49.5))
    if name=='press':return .8*min(1,max(0,(t-15)/9))
    return 0.
def notice(t):
    up=body((-.084,.067,.866),(-2,5,4),(-4,11,8),(-5,10,7),(3,9,4),(0,-7,-2))
    dip=body((-.057,.061,.814),(0,6,1),(-3,12,6),(-6,13,6),(1,10,2),(0,-1,0))
    return build(t,track(0,base,3,body(base[:3],base[3:6],base[6:9],base[9:12],(2,19,17),(0,1,5)),7,up,11,dip,14,body((-.121,.102,.847),(-6,7,4),(-6,13,11),(-9,16,10),(-2,21,11),(0,16,6)),18,body((-.14,.104,.826),(-4,4,5),(-5,12,12),(-7,18,15),(-2,26,22),(3,18,17)),23,base),
        track(0,r0,4,r0,10,arm(.287,.019,-.486,2,7,4,1),15,arm(.33,.146,-.427,9,6,17,13),19,arm(.304,.114,-.45,6,3,15,11),23,r0),
        track(0,l0,5,l0,11,arm(.15,-.043,-.53,-6,9,-6,-3),16,arm(.127,.099,-.548,2,7,4,7),23,l0),
        track(0,fr,4,fr,7,foot(.212,-.146,12,.067,10,-6),9,foot(.201,-.126,9,.02,-4),10,fr),
        track(0,fl,11,fl,14,foot(-.27,.21,-12,.066,5,-5),16,foot(-.251,.192,-7,.027,-5),17,fl))
def hurt(t):
    sink=body((-.147,.079,.816),(-2,3,6),(-3,9,13),(-3,9,13),(-13,42,28),(-13,46,26))
    return build(t,track(0,base,1.6,body((-.15,.087,.84),(-3,4,6),(-4,10,15),(-3,8,16),(-3,19,20),(5,3,13)),4,sink,6,body((-.147,.08,.819),(-3,4,6),(-3,11,13),(-5,12,13),(-10,40,26),(-8,43,22)),10,body((-.154,.104,.855),(-4,6,6),(-5,14,15),(-6,17,16),(0,29,25),(1,19,15)),12.5,base),
        track(0,r0,1,r0,4,arm(.31,.116,-.422,6,16,18,11),7,arm(.328,.042,-.434,4,11,21,14),12.5,r0),
        track(0,l0,2,l0,4.5,arm(.145,.08,-.52,2,17,-10,10),8,arm(.137,-.034,-.549,-5,11,-6,11),12.5,l0),track(0,fr),track(0,fl))

# Drive. Seven frames per stamp. Footfall starts at the end of the pickup.
speed=9/49.5
def stride(t,k):
    s=sides[k]
    first=31 if s>0 else 38
    u=(t-first)%14
    x=.203*s
    if u<=5:
        return v(*foot(x,.407-u*speed,3*s,0,0,0,6))
    return curve(u,[(5,-.0,*foot(x,.407-5*speed,3*s,0,0,0,6)),(6,0,*foot(x,-.611,3*s,.063,28,-22,6)),(8,0,*foot(x+s*.013,-.61,6*s,.16,65,-25,6)),(10,0,*foot(x+s*.022,-.232,9*s,.15,41,-8,6)),(12,0,*foot(x+s*.014,.322,5*s,.123,5,-2,6)),(13,0,*foot(x+s*.004,.455,3*s,.065,-9,2,6)),(14,0,*foot(x,.407,3*s,0,0,0,6))])[1:]
rback=arm(.228,-.466,-.20,-6,7,3,10,1.5,-25)
lback=arm(.235,-.462,-.199,-11,6,-12,2,1,-22)
drive=body((-.023,-.015,.708),(-8,18,1),(-21,42,-8),(-43,53,-14),(-36,38,13),(-18,27,15))
dig=body((-.057,-.043,.679),(-9,21,1),(-23,44,-8),(-46,54,-15),(-39,42,11),(-21,30,13))
braceR=foot(.203,.31609,3)
braceL=foot(-.213,-.795,-5,0,47,-42,6)
def charge(t):
    u=(t-31)%7;w=(t-31)*pi/7
    b0=curve(u,[(0,0.),(2,-.041),(4,-.018),(6,.015),(7,0.)])[0]
    a=cos(w-.95);c=cos(w-2.0);h=cos(w-2.55)
    j=.5-.5*cos(2*w)
    b=np.array(drive)+v(.025*a,.036+.026*sin(2*w),b0,8*a,2*j,-3*a,4*c,1.5*j,2*c,-3*h,2*j,2*c,2*h,3*j,-3*h,3*h,3*j,-4*h)
    r=v(*arm(.212+.031*h,-.359+.127*h,-.321-.091*h,-5+6*c,7+4*c,7+7*h,9+4*h,1.45,-24+5*c))
    l=v(*arm(.255-.053*h,-.241-.229*h,-.363+.135*h,-5-9*c,7-4*c,3-12*h,7-5*h,1.05,-19+6*c))
    return b,r,l,stride(t,'R'),stride(t,'L')
pant=body((-.05,.019,.747),(-4,17,3),(-8,46,5),(-6,59,6),(-3,64,9),(0,55,5))
def leaner(t):
    if t<36:
        b1,r1,l1,_,_=charge(36)
        wind=body((-.105,.064,.757),(-8,12,5),(-12,26,8),(-18,30,6),(-11,32,11),(-2,23,9))
        thrust=body((-.015,.111,.734),(-13,19,-1),(-25,44,-8),(-56,58,-18),(-33,57,0),(-10,41,7))
        B=track(0,base,1,base,7,wind,12,body((-.045,.016,.691),(-11,18,2),(-18,41,-4),(-34,46,-9),(-20,43,5),(-4,30,6)),16.5,drive,29,dig,31.5,dig,33,body((-.032,-.01,.69),(-11,22,0),(-23,45,-8),(-48,55,-15),(-33,54,1),(-9,40,6)),34.5,thrust,36,b1)
        b=curve(t,B);r=curve(t,track(0,r0,4,r0,10,arm(.389,-.185,-.329,-5,6,13,11,1.2,-9),16.5,rback,30,arm(.219,-.489,-.172,-8,9,6,16,1.6,-26),33,rback,36,r1))
        l=curve(t,track(0,l0,5,l0,11,arm(.283,-.293,-.31,-8,9,-8,5,.85,-10),17,lback,30,arm(.265,-.432,-.214,-9,9,-6,6,1,-24),33,lback,36,l1))
        stress=smooth((t-16)/4)*smooth((31-t)/2)
        b+=stress*v(.003*sin(t*2),.003*cos(t*2),.004*sin(2.4*t),0,0,0,0,0,0,.6*sin(t*2.4),.5*cos(t*2),.4*sin(t*1.8),0,0,0,0,.6*sin(t*2),0)
        rf=curve(t,track(0,fr,2,fr,5,foot(.244,.063,11,.111,12,-4),7,foot(.211,.293,5,.061,-9),8,braceR))
        lf=curve(t,track(0,fl,7,fl,10,foot(-.238,-.183,-9,.009,14,-11),14,foot(-.22,-.708,-6,.005,38,-35),16.5,braceL,31.5,braceL,33,foot(-.211,-.673,-6,.093,53,-33),34.5,foot(-.224,-.163,-9,.15,37,-12),36,tuple(stride(36,'L'))))
        if t>31.5:rf[1]-=travel('lean',t)
        return b,r,l,rf,lf
    if t<=79:return charge(t)
    start=charge(79)
    brake=body((.005,.046,.762),(-10,9,0),(-18,30,-10),(-32,48,-17),(-30,56,-6),(-15,48,3))
    reel=body((-.077,.05,.789),(9,3,8),(19,-4,12),(23,8,17),(13,23,17),(11,19,12))
    pitchout=body((.033,.021,.668),(-7,21,-4),(-22,46,-9),(-28,64,-10),(-23,66,-8),(-12,63,-8))
    gasp=body((-.05,.014,.764),(-5,16,3),(-8,39,5),(-6,51,5),(-3,52,8),(0,39,4))
    pp=arm(.219,-.056,-.47,4,5,9,6,1)
    return build(t,track(79,start[0],81,brake,85,reel,90,pitchout,95,body((-.072,-.05,.73),(4,21,1),(8,40,2),(11,48,5),(7,56,10),(5,59,7)),101,pant,106,gasp,111,pant,115,gasp,120,pant,123,body((-.09,.04,.787),(-3,11,3),(-6,27,9),(-9,42,11),(-6,48,17),(1,44,13)),127.9,base),
        track(79,start[1],82,arm(.372,-.371,-.163,-9,9,3,7,1,-19),86,arm(.397,.295,-.026,14,13,5,-4,1,7),90,arm(.44,.25,-.194,12,14,10,3,1,-10),94,arm(.398,-.256,-.223,-4,7,15,10,1,-18),102,pp,120,pp,124,arm(.234,.015,-.502,6,4,6,6),128,r0),
        track(79,start[2],82,arm(.327,.077,-.398,6,7,6,9,.8,-17),86,arm(.391,-.383,.023,-12,16,-11,-4,.9,14),90,arm(.444,-.088,-.106,0,18,7,2),95,arm(.305,.28,-.26,14,9,7,8),102,pp,120,pp,124,arm(.157,.032,-.501,3,5,-1,4),128,l0),
        track(79,start[3],81,foot(.234,-.482,9,.16,44,-29),83,foot(.294,.069,12,.16,12,-5),86,foot(.283,.391,15,0,-6),87,foot(.283,.391,15),92,foot(.283,.391,15),95,foot(.273,.095,13,.083,13,-8),98,fr),
        track(79,start[4],80,stride(80,'L'),81,stride(81,'L'),86,stride(81,'L'),89,foot(-.308,.244,-17,.09,16,-8),92,fl))

def press(t):
    coil=body((-.078,-.104,.726),(21,9,6),(37,7,11),(56,2,20),(32,13,15),(9,7,8))
    take=body((-.09,-.132,.704),(20,12,6),(38,8,11),(58,2,21),(34,14,15),(9,10,8))
    lead=body((-.074,-.09,.678),(-6,16,4),(17,14,8),(42,7,16),(25,18,11),(3,13,5))
    hit=body((-.036,.136,.707),(-18,22,0),(-37,38,-6),(-63,44,-13),(-43,45,2),(-14,31,5))
    push=body((-.018,.198,.737),(-17,17,1),(-33,36,-6),(-60,43,-14),(-48,41,-1),(-19,33,7))
    over=body((-.045,.157,.695),(-13,21,3),(-29,44,1),(-51,54,-4),(-38,51,3),(-21,49,7))
    ar=arm(.35,-.326,-.227,-13,8,21,16,1.2,44)
    al=arm(.34,.26,-.134,9,12,10,5,.4,43)
    p=arm(.231,-.402,-.29,-3,11,6,13,1.4,-41)
    q=arm(.329,-.331,-.266,-10,8,-8,4,1,-35)
    b,r,l,f,g=build(t,track(0,base,1,base,4,body((-.122,-.01,.755),(19,10,5),(25,11,12),(29,10,18),(23,16,19),(9,8,11)),6.6,coil,14.4,take,18.5,lead,20,body((-.063,-.051,.682),(-14,19,1),(-4,22,3),(21,14,10),(14,20,6),(0,15,4)),22.6,hit,25,push,30,over,35,push,38,over,44,body((-.119,.112,.75),(-8,12,4),(-14,28,8),(-25,39,8),(-17,44,15),(-4,35,13)),50,base),
        track(0,r0,1,r0,6.6,ar,14.4,arm(.331,-.343,-.237,-14,10,24,18,1.3,46),19,ar,21,arm(.334,-.36,-.204,-9,13,20,19,1.6,10),24,p,32,arm(.234,-.311,-.36,-1,12,13,17,1.2,-36),37,p,44,arm(.32,.04,-.421,9,5,16,12,1,-21),50,r0),
        track(0,l0,1,l0,6.6,al,14.4,arm(.35,.263,-.115,9,13,12,6,.4,45),19,al,22,arm(.429,.037,-.244,-3,13,8,5,.7,-11),26,q,34,arm(.26,-.155,-.412,-6,7,-12,3,1,-36),40,arm(.269,.06,-.381,3,6,6,9,.76,-26),50,l0),
        track(0,fr,14,fr,16,foot(.214,-.175,11,.062,27,-19),19,foot(.21,.12,8,.153,24,-13),21,foot(.19,.44,-4,.07,-8),22,foot(.19,.398,-5),24,foot(.19,.398-2*.8/9,-5),38,foot(.19,.398-2*.8/9,-5),41,foot(.22,.03,4,.102,14,-7),44,fr),
        track(0,fl,15,fl,20,foot(-.245,.186-5*.8/9,-6,0,0,.835,8),22,foot(-.264,-.37,-9,.067,34,-22),25,foot(-.296,-.067,-15,.152,21,-15),28,fl))
    if 15<t<=20:g[1]=fl[1]-travel('press',t)
    if 22<t<=24:f[1]=.398-(t-22)*.8/9
    return b,r,l,f,g

def turn(t):
    look=body(base[:3],base[3:6],base[6:9],base[9:12],(-43,16,18),(-93,4,7))
    wind=body((-.091,.019,.753),(10,7,7),(19,10,5),(29,9,0),(-16,17,3),(-64,5,2))
    wound=body((-.078,.006,.74),(7,7,7),(20,11,6),(32,10,-1),(-13,18,3),(-63,6,2))
    cast=body((-.159,.005,.746),(-19,7,4),(-13,11,7),(9,9,7),(-44,10,5),(-81,1,1))
    lash=body((-.213,-.037,.77),(-41,7,2),(-67,6,8),(-95,2,10),(-105,1,4),(-129,1,0))
    spent=body((-.209,-.101,.691),(-49,4,14),(-84,-5,26),(-119,-9,31),(-135,-10,24),(-141,-9,22))
    miss=body((-.158,-.068,.684),(-26,12,12),(-51,10,17),(-77,4,26),(-84,1,33),(-102,-6,28))
    unwind=body((-.094,.048,.765),(-2,9,3),(-9,20,11),(-24,24,13),(-32,27,21),(-38,25,16))
    r=arm(.303,-.303,-.292,-11,4,7,11,1,21)
    l=arm(.323,.407,-.057,13,14,-8,-9,.45,29)
    snap=arm(.585,.017,-.028,0,20,-22,-19,.3,-78,9)
    fp=foot(-.305,.062,-65,0,0,0,30)
    fq=foot(.135,-.285,-33,0,0,0,12)
    return build(t,track(0,base,2,base,6.6,look,8.4,wind,16.5,wound,18.5,cast,21.7,lash,26,spent,30,miss,34,body((-.158,-.099,.715),(-32,6,12),(-57,-4,21),(-80,-7,24),(-88,-6,29),(-90,-4,23)),40,unwind,46,body((-.127,.091,.807),(-2,8,5),(6,18,11),(13,21,15),(7,27,20),(0,22,16)),53,base),
        track(0,r0,6,r0,8.8,r,17,r,20,arm(.371,-.137,-.308,-2,5,15,14,1,-21),23,arm(.294,.291,-.274,10,10,7,11,.8,-78),28,arm(.348,.287,-.116,13,17,-5,2,1,-108),34,arm(.299,.182,-.35,7,4,9,7,1,-74),42,arm(.342,-.19,-.34,-6,6,8,6,1,-16),53,r0),
        track(0,l0,6,l0,8.7,l,16.5,arm(.32,.419,-.04,14,15,-9,-10,.41,31),18.5,l,19.7,arm(.511,.276,-.006,11,21,-15,-14,.36,8,6),21.3,snap,23,arm(.565,-.124,.014,-5,18,-25,-18,.4,-111,11),26,arm(.506,-.133,-.204,-9,12,-14,-8,.6,-123,6),31,arm(.345,.021,-.427,3,7,6,4,.9,-86),37,arm(.266,-.181,-.398,-3,5,5,7,1,-62),45,arm(.19,.206,-.423,8,6,3,9,.7,-2),53,l0),
        track(0,fr,20,fr,23,foot(.134,-.29,-22,.126,22,-12),25,fq,39,fq,43,foot(.22,-.141,-7,.075,16,-9),46,fr),
        track(0,fl,16.5,fl,19.5,foot(-.297,.102,-39,.063,9,-6,21),21,fp,33,fp,36,foot(-.323,.126,-35,.089,16,-9,13),39,fl))
# One common pair of folded legs, hand off to the next take without a cut.
kr=foot(.187,-.183,4,0,147,0,-2)
kl=foot(-.225,-.151,-3,0,145,0,-5)
fallen=body((-.024,.139,.467),(-1,9,2),(-5,20,5),(-10,18,6),(-6,3,8),(0,-19,-2))
dropR=arm(.225,-.069,-.531,-5,1,-4,-5,.9,-8,8)
dropL=arm(.165,-.098,-.551,-6,3,-3,-4,.65,-8,6)
lowest=body((.003,.121,.427),(-8,18,0),(-18,36,-2),(-32,47,-5),(-24,66,5),(-14,74,14))
deadR=arm(.264,-.112,-.47,-4,2,0,-4,.92,-17,1)
deadL=arm(.207,-.171,-.486,-8,2,-6,-4,.76,-18,3)
def opening(t):
    start=body((-.079,.22,.808),(-7,11,4),(-13,21,4),(-21,29,-1),(-13,28,7),(1,14,7))
    trip=body((.003,.235,.638),(-5,17,-5),(-13,29,-3),(-18,39,-4),(-9,34,2),(0,13,4))
    bang=body((.003,.153,.435),(-3,21,-4),(-9,37,-8),(-14,49,-9),(-8,48,1),(1,29,3))
    recoil=body((-.053,.076,.467),(1,4,7),(1,7,11),(-2,7,11),(-1,16,19),(4,12,8))
    breath=body((-.025,.139,.467),(-1,8,2),(-5,18,5),(-10,15,6),(-6,0,8),(0,-23,-2))
    return build(t,track(0,base,2,base,9,start,14,trip,18,bang,20,body((-.019,.134,.422),(-1,20,0),(-6,41,-4),(-9,54,-6),(-3,60,3),(3,49,5)),26,recoil,32,body((-.037,.131,.464),(-2,11,3),(-6,23,8),(-11,24,8),(-6,27,10),(0,13,5)),42,breath,52,fallen,59,breath,65,fallen),
        track(0,r0,4,r0,11,arm(.346,.198,-.318,9,11,18,11,1,-14),16,arm(.436,-.154,-.159,-6,15,13,6,1,-13),20,arm(.386,-.296,-.196,-9,14,1,-5,1,-14),26,arm(.294,.254,-.339,12,10,3,1,.8,-2),34,arm(.244,.012,-.507,0,4,-3,-4,.85,-7),43,arm(.235,-.147,-.498,-9,3,-8,-8,.9,-8),54,dropR,60,arm(.22,-.081,-.528,-5,1,-3,-6,.9,-8,9),65,dropR),
        track(0,l0,6,l0,13,arm(.287,.19,-.371,9,14,6,9,.6,-7),19,arm(.389,-.232,-.215,-7,16,-7,-4,.9,-10),22,arm(.313,-.119,-.391,-3,9,-3,-2,.8,-9),28,arm(.238,.246,-.419,11,7,7,4,.65,-2),37,arm(.175,-.158,-.512,-7,6,-6,-3,.8,-8),48,dropL,58,arm(.172,-.087,-.551,-5,4,-1,-2,.65,-7,6),65,dropL),
        track(0,fr,6,fr,10,foot(.199,-.122,8,0,36,-32),13,foot(.205,-.068,7,.025,82,-29),16,foot(.192,-.174,4,.017,137),18,kr),
        track(0,fl,10,fl,12,foot(-.245,.186,-6,0,31,-24),15,foot(-.241,.061,-5,.091,85,-21),18,foot(-.225,-.141,-3,.035,133),20,kl))
def killed(t):
    heave=body((-.024,.137,.467),(-1,8,2),(-6,18,5),(-11,14,6),(-6,-2,9),(0,-24,-3))
    pierced=body((-.039,.091,.46),(0,1,3),(3,-8,10),(6,-11,11),(5,-12,17),(9,-33,9))
    flinch=body((-.052,.091,.456),(-3,0,5),(-4,-6,11),(-5,2,14),(-3,20,20),(2,30,13))
    resist=body((-.022,.132,.464),(-9,8,2),(-21,12,0),(-44,14,-7),(-28,21,3),(-9,9,1))
    catch=body((.001,.142,.462),(-10,16,-2),(-24,23,-5),(-47,28,-10),(-29,29,2),(-12,24,4))
    return build(t,track(0,fallen,1,fallen,12,heave,17.6,fallen,19.6,pierced,23,flinch,27,body((-.038,.104,.448),(-6,4,4),(-12,5,8),(-20,9,8),(-11,26,12),(-5,31,9)),31.5,resist,34,catch,39,body((.011,.136,.425),(-9,21,0),(-22,43,-6),(-38,54,-9),(-30,62,5),(-17,61,12)),43,lowest,46,lowest),
        track(0,dropR,18,dropR,21,arm(.309,.111,-.452,6,12,7,6,1),25,arm(.248,.042,-.477,3,7,10,9,1,-6),32,arm(.233,-.26,-.403,-2,13,19,14,1,-27),38,arm(.318,-.271,-.325,-8,7,5,2,1,-31),44,deadR,47,deadR),
        track(0,dropL,18.7,dropL,22,arm(.249,.109,-.471,3,11,6,8,.75,1),28,arm(.181,.059,-.505,1,6,13,11,.7,-7),35,arm(.293,-.101,-.432,-7,6,6,4,.8,-29),41,arm(.241,-.192,-.421,-9,4,-4,-1,.8,-24),47,deadL),track(0,kr),track(0,kl))
def rise(t):
    heave=body((-.09,.036,.461),(-3,7,8),(-9,17,14),(-15,24,18),(-9,45,25),(-3,53,19))
    legup=body((-.073,.108,.55),(9,12,5),(2,25,6),(-6,28,11),(-6,28,16),(0,21,11))
    stand=body((-.116,.141,.744),(3,14,8),(-4,30,13),(-15,38,11),(-13,38,18),(-4,26,15))
    overshoot=body((-.126,.098,.862),(-3,3,6),(-3,6,12),(-6,6,14),(-4,14,20),(2,7,12))
    return build(t,track(0,lowest,1,lowest,6,heave,12,legup,16,stand,22,overshoot,26,body((-.152,.108,.84),(-3,5,6),(-5,14,15),(-6,17,16),(-2,25,25),(2,15,17)),29,base),
        track(0,deadR,3,deadR,9,arm(.317,-.195,-.299,-8,8,0,1,1,-15),16,arm(.334,.193,-.311,11,11,15,13,1,-13),23,arm(.306,.002,-.475,0,3,6,6,1,-4),29,r0),
        track(0,deadL,4,deadL,11,arm(.22,.216,-.381,11,9,1,8,.8),17,arm(.23,-.142,-.461,-7,11,-9,3,.8,-11),24,arm(.151,.091,-.534,2,6,-2,5),29,l0),
        track(0,kr,9,kr,12,foot(.194,-.223,6,.044,91,-13),16,foot(.201,-.174,8,.046,45,-31),19,fr),
        track(0,kl,4,kl,8,foot(-.384,.014,-24,.073,78,-11),10,foot(-.283,.168,-12,.091,21,-9),12,fl))
moves=dict(notice=notice,lean=leaner,press=press,turn=turn,hurt=hurt,open=opening,killed=killed,rise=rise)
def slump(t):
    first=charge(48)
    slam=body((.01,.113,.685),(-7,22,-5),(-29,41,-5),(-63,41,-12),(-53,49,4),(-68,36,5))
    shock=body((.013,-.004,.63),(-12,22,-4),(-35,49,-3),(-62,53,-17),(-57,54,1),(-64,46,6))
    slide=body((.002,.106,.523),(-51,10,-5),(-63,23,-6),(-81,29,-11),(-74,39,-2),(-68,49,2))
    half=body((-.031,.256,.369),(-91,-3,0),(-99,10,-2),(-106,14,-5),(-109,17,4),(-99,28,9))
    sit=body((-.048,.276,.164),(-124,-6,1),(-130,2,5),(-134,6,2),(-125,-12,17),(-102,-11,37))
    low=body((-.049,.276,.156),(-124,-7,1),(-130,0,7),(-133,1,6),(-126,-19,23),(-99,-17,44))
    fumble=body((-.04,.254,.263),(-108,-5,0),(-116,0,11),(-118,6,17),(-102,-3,28),(-84,-4,39))
    kneel=body((-.044,.163,.465),(-69,9,1),(-64,18,18),(-63,20,22),(-52,14,19),(-32,11,16))
    stand=body((-.061,.111,.698),(-23,15,0),(-32,27,4),(-38,34,8),(-31,32,15),(-15,24,9))
    hitR=arm(.205,-.357,-.325,-4,10,6,11,1.3,-43)
    hitL=arm(.377,-.269,-.183,-6,13,-9,-2,.9,-39)
    sr=arm(.327,.309,-.288,4,1,-1,-4,.9,-134,5)
    sl=arm(.26,.152,-.408,0,2,1,-4,.76,-134,9)
    srft=foot(-.795,-.155,-128,0,-81,0,5)
    slft=foot(-.596,-.464,-138,0,-74,0,5)
    return build(t,track(0,first[0],1.4,slam,4.5,shock,7,slam,13,slide,19,half,25,low,30,sit,39,low,51,sit,59.9,low,64,fumble,69,kneel,76,stand,80,body((-.087,.115,.82),(-9,11,3),(-11,19,11),(-16,23,13),(-10,29,21),(-2,24,15)),83.4,base),
        track(0,first[1],2,hitR,5,arm(.305,-.29,-.351,-9,8,7,14,1.2,-52),9,hitR,16,arm(.325,.137,-.387,2,5,9,3,.9,-88),23,arm(.34,.362,-.211,9,8,9,-7,1,-126),30,sr,55,sr,61,arm(.301,.154,-.225,6,6,-8,3,.9,-129),65,arm(.329,.21,.051,4,16,-6,-3,.9,-115),70,arm(.329,-.02,-.224,-3,13,4,5,1,-75),77,arm(.323,-.166,-.31,-9,7,1,4,1,-34),83.5,r0),
        track(0,first[2],3,hitL,8,arm(.399,.174,-.31,6,13,-3,3,.8,-49),15,arm(.319,.228,-.238,8,4,-4,5,.9,-88),21,arm(.344,.12,-.381,4,7,5,11,1,-109),28,sl,43,arm(.268,.143,-.397,-1,3,-2,-5,.76,-134,9),59,sl,66,arm(.303,.263,-.23,10,9,3,6,.8,-89),72,arm(.256,.217,-.392,11,9,7,8,.8,-56),79,arm(.211,-.186,-.391,-8,7,-7,0,.8,-13),83.5,l0),
        track(0,first[3],7,first[3],12,foot(.056,.022,-43,.122,29,-19),17,foot(-.374,.191,-87,.093,-24),23,srft,60,srft,64,foot(-.43,.032,-98,.123,-43),68,foot(.077,.066,-53,.094,12,-9),72,fr),
        track(0,first[4],4,foot(-.275,-.362,-15,.121,63,-29),11,foot(-.429,-.11,-52),15,foot(-.429,-.11,-52),19,foot(-.527,-.276,-99,.102,-33),26,slft,65,slft,69,foot(-.495,-.213,-93,.094,-39),73,foot(-.354,.017,-38,.119,3),76,fl))
def die(t):
    buckle=body((-.073,.126,.729),(-3,11,3),(-9,19,5),(-17,26,-1),(-15,26,6),(-3,26,9))
    tip=body((.013,.178,.496),(-8,13,-4),(-14,30,-8),(-25,41,-12),(-16,46,-3),(-8,47,6))
    low=body((-.003,.132,.475),(-6,24,-3),(-18,48,-10),(-29,63,-17),(-21,64,-9),(-14,60,-1))
    fold=body((.033,.141,.464),(-6,38,-3),(-13,76,-14),(-23,96,-28),(-17,94,-21),(-4,79,-4))
    floor=body((.035,.14,.453),(-8,49,-2),(-14,87,-14),(-15,107,-31),(-12,101,-23),(-3,80,-4))
    push1=body((.006,.133,.469),(-6,32,-3),(-17,65,-10),(-23,78,-22),(-16,86,-18),(-4,87,-6))
    push2=body((.024,.136,.464),(-7,41,-3),(-17,78,-12),(-19,95,-27),(-13,96,-21),(-3,91,-6))
    r=arm(.308,-.403,.024,-6,7,4,9,1,-14,-8)
    l=arm(.415,.085,-.241,6,7,-3,3,1,-14,2)
    return build(t,track(0,base,1,base,8,buckle,14,tip,18,low,22,tip,28,fold,31,floor,35,floor,41,push1,43,push1,48,floor,51,floor,56,push2,60,floor,65,floor,78,floor),
        track(0,r0,4,r0,11,arm(.239,-.069,-.497,-4,2,3,6,.9,-10),18,arm(.289,-.266,-.309,-9,5,-5,-1,.9,-19),23,arm(.364,-.159,-.25,-1,4,5,1,1,-19),29,r,35,r,42,arm(.329,-.315,-.143,0,10,13,14,1,-19),49,r,57,arm(.316,-.361,-.054,-4,9,10,12,1,-17),61,r,66,arm(.31,-.399,.019,-6,6,0,0,1,-14,-9)),
        track(0,l0,6,l0,13,arm(.252,.196,-.403,12,6,9,7,.8,-9),21,arm(.294,.069,-.395,3,7,4,4,1,-11),28,arm(.411,.201,-.221,10,11,-5,-2,1,-13),33,l,37,l,43,arm(.315,.123,-.332,9,14,15,9,1,-12),49,l,58,arm(.386,.103,-.269,7,10,8,6,1,-13),63,l,68,arm(.42,.064,-.258,4,6,-6,-3,1,-14,3)),
        track(0,fr,7,fr,10,foot(.199,-.122,8,0,45,-40),13,foot(.198,-.158,6,.021,115),15,kr),
        track(0,fl,9,fl,12,foot(-.245,.186,-6,.027,53,-33),15,foot(-.229,-.086,-4,.09,108),17,kl))
moves.update(slump=slump,die=die)

# Swept-volume edits in frame space. All edits act on controls, before IK.
def bump(t,a,b,c,d):
    return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
def direct(name,t,b,r,l,rf,lf):
    """Final performance adjustments on top of the pose blocking.
    b is the core. r/l index arm() controls. rf/lf index foot() controls.
    This layer also handles the contact corrections shared across shots.
    """
    if name=='slump':
        # Rotate the heels on different radii as he spills down the wall.
        # Carry the pelvis along with the thighs to distribute deep flexion.
        u=bump(t,6,23,61,76)
        B=curve(t,[(0,0,0,0),(6,0,0,0),(12,0,.079,.014),(17,0,.069,.057),(23,0,0,0),(59,0,0,0),(66,0,.048,.061),(70,0,.08,.008),(76,0,0,0)])
        b[:3]+=B
        b[2]+=.072*bump(t,8,16,70,77)
        b[1]-=.07*bump(t,7,12,73,79)
        b[3:6]=angles(attitude(*b[3:6])@pitch(-61*u))
        b[6:9]+=u*v(0,10,12)
        b[15:18]+=u*v(-10,-4,5)
        rf=curve(t,track(0,charge(48)[3],6,charge(48)[3],10,foot(.178,.133,-29,.06,13,-7),14,foot(-.26,.358,-60,.048,-10),18,foot(-.591,.309,-96,.026,-58),24,foot(-.806,-.075,-127,0,-79,0,4),60,foot(-.806,-.075,-127,0,-79,0,4),64,foot(-.607,.166,-102,.034,-51),68,foot(-.243,.301,-64,.038,-14),71,foot(.132,.076,-29,.04,21,-13),74,fr))
        lf=curve(t,track(0,charge(48)[4],4,foot(-.307,-.342,-19,.092,57,-19),11,foot(-.429,-.118,-48),14,foot(-.429,-.118,-48),18,foot(-.593,-.223,-88,.038,-32),24,foot(-.462,-.539,-137,0,-78,0,5),64,foot(-.462,-.539,-137,0,-78,0,5),68,foot(-.491,-.273,-93,.05,-27),71,foot(-.399,-.011,-52,.064,7),75,fl))
        l[0]+=.091*bump(t,18,22,70,77)
        l[8]-=17*bump(t,19,24,62,69)
        # Palm follows the wall as the shoulder loses height.
        u=bump(t,3,10,19,26)
        r[:]=(1-u)*r+u*v(*arm(.205,.412,.159,13,12,6,2,1,-104))
        w=bump(t,57,63,69,76)
        r[:]=(1-w)*r+w*v(*arm(.201,.384,.322,15,17,-1,-3,1,-106))
        b[1]-=.134*u+.08*w
        shock=bump(t,0,1.7,2.3,7)
        b[12:]+=shock*v(0,38,-14,49,41,0)
        b[1]+=curve(t,[(0,0),(1.4,.026),(3,.048),(4.5,0),(7,-.025),(8,-.043),(10,0),(13,.027),(18,-.011),(25,0),(31,-.015),(56,-.01),(60,-.05),(63,.035),(66,-.06),(69,-.08),(72,-.067),(76,0)])[0]
        r[1]-=.145*bump(t,64,67,70,73)
        r[7]+=1.27*bump(t,0,1,6,9)
        b[2]+=.026*(bump(t,6,8,10,13)+bump(t,71,73,75,78))
        b[2]+=.085*bump(t,60,63,65,69)
        b[1]-=.123*bump(t,4.5,7,7.6,11)
        b[2]+=.07*bump(t,64,68,73,78)
        b[4]-=23*bump(t,68,73,76,80)
        b[2]-=.014*bump(t,22,25,60,64)
    if name in ('lean','slump'):
        u=bump(t,6,16,81,86) if name=='lean' else smooth((7-t)/6)
        w=bump(t,31,36,80,84) if name=='lean' else smooth((5-t)/4)
        l[0]+=.125*u
        l[8]+=20*u
        l[3]+=8*u;l[2]+=.166*w
        l[1]-=.064*w
        r[0]+=.096*u;r[3]-=10*w+6*u;r[2]+=.075*w;r[0]+=.045*w
        r[8]+=9*u
        b[2]+=.044*w
        b[4]-=20*u+6*w
        rf[6]+=10*w*(smooth((78-t)/3) if name=="lean" else 1)* smooth((.551-rf[1])/.5)*smooth((rf[1]+.663)/.081)*smooth((rf[4]-15)/18)
        b[13]-=9*u;b[15]-=18*u;b[16]-=16*u
        b[11]+=2*u
        b[10]-=5*u
        b[11]+=5*u
        b[13]-=18*u;b[14]+=8*u;b[12]-=7*u
        b[16]-=9*u;b[15]-=24*u;b[9]-=9*u
        if name=='lean':
            r[0]+=.058*bump(t,31,33,35.5,39)
            l[7]+=.99*bump(t,82,85,86,90)
            l[0]+=.061*bump(t,120,122,124,127)
            b[4]-=3*bump(t,78,79,79.5,80)
            b[2]+=.025*bump(t,20,29,30,33)
            r[0]+=.06*bump(t,2,4,6,10)
            l[0]+=.083*bump(t,2,5,8,12)
            b[4]-=12*bump(t,84,89,92,97)
            r[0]+=.069*bump(t,84,89,92,97);r[3]-=14*bump(t,85,89,92,97)
    if name=='lean' and 80<t<81:lf[1]=.407-(t-80)*speed
    if name=='notice':l[0]+=.065*bump(t,9,12,16,20)
    if name=='press':
        up=bump(t,1,6.6,18,21)
        l[:3]+=v(.123,-.18,-.22)*up
        l[8]-=28*up
        r[0]+=.021*up
        r[2]+=.169*up
        r[4]+=5*up
        r[8]-=14*up
        b[4]-=16*bump(t,15,18,20,23)
        l[0]+=.149*bump(t,23,28,38,43)
        l[8]+=13*bump(t,22,28,37,43);l[2]+=.19*bump(t,26,30,37,42)
        r[3]-=10*bump(t,18,22,25,29)
        r[0]+=.103*bump(t,19,22,24,28)
        b[13]-=10*bump(t,19,22,35,42)
        b[15]-=9*bump(t,19,22,35,42)
        r[0]+=.068*bump(t,37,40,41,44)
    if name=='turn':
        # A tall, flung-out elbow as a counterweight to the arm that will sweep.
        u=bump(t,6.6,8.4,17.8,20.5)
        r[:3]+=v(.163,.055,.268)*u
        r[8]-=18*u;r[4]+=14*u;r[5]-=18*u
        l[2]+=.339*u;l[0]+=.09*u;l[8]-=8*u;l[1]-=.136*u;l[4]+=9*u
        b[4]-=17*bump(t,16,19,36,39)
    if name in ('open','die'):
        u=bump(t,5,10,15,19) if name=='die' else bump(t,6,12,15,20)
        b[2]+=.069*u
        b[4]-=14*u
        l[0]+=u*.114+.067*bump(t,2,5,7,11)
        r[0]+=.101*u
        lf[0]-=.106*u
        lf[3]*=1-.64*u
        lf[6]+=19*u
        if name=="open":lf=curve(t,track(0,fl,8,fl,11,foot(-.322,.094,-13,.038,29,-21,20),14,foot(-.344,-.103,-12,.047,85,-15,19),18,kl))
        if name=='die':
            lf=curve(t,track(0,fl,7,fl,10,foot(-.34,.018,-17,.045,29,-21,22),13,foot(-.314,-.142,-11,.041,83,-12,14),17,kl))
            u=smooth((t-21)/8)
            r[:3]+=v(.089,.216,-.025)*u
            r[3]+=11*u;r[4]+=8*u;r[7]+=1.15*u
            l[:3]+=v(-.029,.225,-.032)*u
            l[3]+=12*u;l[4]+=13*u
            pressure=smooth((t-22)/8)
            b[4]+=22*pressure;b[7]+=25*pressure;b[10]+=7*pressure;b[11]-=6*pressure
            r[0]+=.115*pressure;r[2]+=.052*pressure;r[9]+=8*pressure;r[4]+=9*pressure
            l[2]+=.08*pressure
            r[8]-=13*bump(t,24,26,29,31)
            r[2]+=curve(t,[(44,0),(46,.021),(47,.029),(49,.003),(52,.026),(55,0),(57,.007),(58,.037),(59,.042),(60,.02),(61,0)])[0]
            b[7]-=2.0*pressure
            b[4]+=2*u;b[1]+=.185*u;r[3]-=16*u;r[2]+=.031*u;l[2]+=.029*u
    if name=='killed' or name=='rise':
        u=bump(t,30,36,42,47) if name=='killed' else 0.
        l[0]+=.117*u;l[8]+=15*u;l[2]+=.105*u
        if name=='rise':
            u=bump(t,1,6,11,16)
            b[2]+=u*.113;b[4]-=23*u
            l[0]+=.108*u
            lf=curve(t,track(0,kl,4,kl,7,foot(-.404,-.131,-26,.034,93,-16,28),9,foot(-.402,.049,-28,.061,34,-23,25),12,fl))
    return b,r,l,rf,lf
