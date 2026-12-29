import numpy as np, json,struct,math,os
from math import sin,cos,pi
V=lambda *args:np.array(args,float)
I=np.eye(3)
def unit(x):return x/max(np.linalg.norm(x),1e-12)
def rx(r):
 s,c=sin(math.radians(r)),cos(math.radians(r))
 return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(r):return np.roll(rx(r),(1,1),(0,1))
def rz(r):return np.roll(rx(r),(2,2),(0,1))
def mat(r=I,t=(0,0,0)):
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=t;return m
def inv(m):return mat(m[:3,:3].T,-m[:3,:3].T@m[:3,3])
def rotation(q):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
def quaternion(m):
 a=np.zeros(4);M=m[:3,:3];diag=np.diag(M)
 t=np.trace(M)
 if t>0:
    w=math.sqrt(1+t)*.5
    return np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1],4*w*w])/(4*w)
 i=np.argmax(diag);j=(i+1)%3;k=(i+2)%3
 a[i]=math.sqrt(1-t+2*diag[i])*.5
 a[j]=(M[i,j]+M[j,i])/(4*a[i]);a[k]=(M[i,k]+M[k,i])/(4*a[i]);a[3]=(M[k,j]-M[j,k])/(4*a[i])
 return a
class Reader:
 def __init__(self,path):
    buf=open(path,'rb').read();l=struct.unpack_from('<I',buf,12)[0]
    self.j=json.loads(buf[20:20+l]);self.b=buf[l+28:]
 def raw(self,i):
    a=self.j['bufferViews'][i];off=a.get('byteOffset',0)
    return self.b[off:off+a['byteLength']]
 def acc(self,i):
    a=self.j['accessors'][i]
    return np.frombuffer(self.raw(a['bufferView']),dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
arms=Reader('refs/arms-police.glb')
nodes=arms.j['nodes'][:49];parents={i:k for k,n in enumerate(nodes) for i in n.get('children',[])}
ibm=arms.acc(0).reshape(-1,4,4).transpose(0,2,1).astype(float)
# geometry space in mm, +X right, -Y forward, Z vertical
C=rx(-90)
rest=np.array([mat(C.T@m[:3,:3],C.T@m[:3,3]*1000) for m in np.linalg.inv(ibm)])
bind=np.linalg.inv(rest)
local=np.array([bind[parents[i]]@m if i else mat(C@m[:3,:3]) for i,m in enumerate(rest)])
def mesh(reader,i):
 pr=reader.j['meshes'][i]['primitives'][0]
 a={k:reader.acc(v) for k,v in pr['attributes'].items()}
 a['tris']=reader.acc(pr['indices']).reshape(-1,3);a['POSITION']=a['POSITION']@C*1000;a['NORMAL']=a['NORMAL']@C
 return a
if __name__=='__main__':
 for i in [0,1,2,3,4,5,6,7,8,14,17,18,19,20,21,22,23,24,25,26,29,32,35,36,37,38]:
    print(i,nodes[i]['name'],np.round(rest[i,:3,3],2),rest[i,:3,:3].round(2).tolist())
 for index in (0,1):
    a=mesh(arms,index)
    for i in (range(4,20) if not index else range(22,38)):
        p=a['POSITION'][a['JOINTS_0'][np.arange(len(a['POSITION'])),a['WEIGHTS_0'].argmax(1)]==i]
        if not len(p):continue
        q=(p-rest[i,:3,3])@rest[i,:3,:3]
        print(i,len(q),q.min(0).round(1),q.max(0).round(1))
H=rz(180);F=np.diag([1.,-1.,1.]);R0=C@H
home=mat(H)@rest
clips={'idle':90,'run':18,'draw':21,'away':12,'fire':14,'aim-in':6,'aim-idle':60,'aim-fire':14,'reload':69,'reload-empty':81,'look':90}
def curve(x,*knots):
    if x<=knots[0][0]:return np.array(knots[0][1])
    for (a,u),(b,v) in zip(knots,knots[1:]):
        if x<=b:
            t=(x-a)/(b-a);return np.array(u)+(np.array(v)-u)*t*t*(3-2*t)
    return np.array(knots[-1][1])
def orient(d,up=V(0,0,1)):
    y=unit(d);x=unit(np.cross(y,up));return np.stack([x,y,np.cross(x,y)],1)
def aimx(d,x):
    y=unit(d);z=unit(np.cross(x,y));return np.stack([np.cross(y,z),y,z],1)
def arm(M,i,wrist,hand,pole):
    shoulder=M[i][:3,3];diff=wrist-shoulder;axis=unit(diff)
    length=np.linalg.norm(diff);a,b=[np.linalg.norm(local[j,:3,3]) for j in (i+1,i+2)]
    l=np.clip(length,abs(a-b)+.1,a+b-.2);mid=(l*l+a*a-b*b)/(2*l)
    e=shoulder+axis*mid+unit(pole-axis*axis.dot(pole))*math.sqrt(max(a*a-mid*mid,0))
    M[i]=mat(aimx(e-shoulder,V(1,0,0)),shoulder)
    M[i+1]=mat(aimx(wrist-e,V(1,0,0)),e)
    M[i+2]=mat(hand,wrist)
def finger(M,i,dirs,turn,left=False):
    for j,d in enumerate(dirs):
        k=i+j;root=(M[parents[k]]@local[k])[:3,3]
        R=orient(turn@d,turn@V(0,0,1))
        if left:R=R@ry(90 if i==17 else (85,54,10)[j])
        M[k]=mat(R,root)
def pose(clip,frame):
    t=frame;u=t/clips[clip];s=sin(2*pi*u);c=1-cos(2*pi*u)
    idle=V(102,285,-131,13,7,-6)
    aim=V(0,370,-69.1,.0,0,0)
    g=idle.copy();slide=hammer=fire=pull=hold=drop=tilt=release=away=extend=0.
    magoff=V(0,0,0);loff=V(0,0,0)
    if clip=='idle':g+=V(1.35*s,1.2*c,1.3*s,.16*s,.21*s,.28*c)
    if clip=='aim-in':g=curve(t,(0,idle),(6,aim))
    if clip=='aim-idle':g=aim+V(.45*s,.8*c,.48*s,.042*s,.053*s,.05*c)
    if clip in ('fire','aim-fire'):
        if clip=='aim-fire':g=aim.copy()
        fire=curve(t,(0,0),(2,1),(4,.69),(9,.10),(12,-.02),(14,0))
        g+=V(4,-28,14,1.8,11,-3.5)*fire
        slide=curve(t,(0,0),(1,32),(2,26),(4,0))
        hammer=curve(t,(0,0),(1,35),(2,26),(4,0))
        pull=curve(t,(0,0),(1,1),(5,1),(10,0))
    if clip=='run':
        g=curve(t,(0,idle),(4,V(86,303,-169,48,4,-24)),(9,V(127,312,-187,39,3,-17)),(14,V(158,310,-157,35,7,-24)),(18,idle))
    if clip in ('draw','away'):
        away=curve(u if clip=='draw' else 1-u,(0,1),(.24,.83),(.82,-.032),(1,0))
        g+=V(29,-98,-242,-19,-34,24)*away
        loff=V(-94,-5,-75)*away
    if clip=='look':
        g=curve(t,(0,idle),(20,V(54,260,-96,78,9,-12)),(37,V(45,261,-99,80,8,-16)),(55,V(83,313,-108,18,19,48)),(71,V(87,344,-114,-37,10,23)),(90,idle))
        hold=curve(t,(0,0),(14,1),(72,1),(90,0));loff=V(-86,-43,-234)*hold;extend=hold
    if clip.startswith('reload'):
        empty=clip.endswith('empty')
        e=12 if empty else 0
        busy=V(142,322,-67,49,16,-23)
        g=curve(t,(0,idle),(13,busy),(27,busy+V(8,-8,-5,4,-3,-4)),(43,busy+V(-8,0,3,1,3,-2)),(49,busy+V(-2,-6,8,0,2,1)),(50+e,busy+V(1,2,-3,-5,-4,4)),(69+e,idle))
        hold=curve(t,(0,0),(11,1),(49,1),(58 if empty else 62,0))
        extend=curve(t,(0,0),(7,1),(54+e,1),(67+e,0))
        drop=curve(t,(12,0),(20,89),(29,221),(33,221),(41,91),(45,70),(49,0))
        tilt=curve(t,(20,0),(28,1),(34,1),(41,0))
        magoff=V(-68*tilt,-drop*.273-28*tilt,-drop)
        loff=V(-13,0,-5)*sin(hold*pi)
        if empty:
            slide=curve(t,(0,0),(4,32),(58,32),(60,0))
            hammer=35*slide/32
            release=curve(t,(52,0),(57,1),(59,.86),(63,0))
    x,y,z,yaw,pitch,roll=g;A=rz(yaw)@rx(pitch)@ry(roll)
    O=V(x,y,z);G=mat(A,O);M=home.copy()
    if clip.startswith('reload'):magoff+=A.T@V(-192*tilt,-168*tilt,28*tilt)
    M[38]=G
    # Articulations in the actor's right / forward / up basis.
    def pivot(i,center,R,offset=V(0,0,0)):
        M[i]=G@mat(R,center+offset)
    pivot(39,V(0,0,52.5),I,V(0,-slide,0))
    pivot(40,V(0,0,0),ry(tilt*4),magoff)
    M[41]=M[40]
    pivot(42,V(0,37,28),rx(-15*pull))
    pivot(43,V(0,-18,36),rx(hammer))
    pivot(44,V(-11,40,34),rx(7*release))
    setback=min(4.,slide*.25)
    pivot(45,V(0,50,52.5),rx(-setback*.36),V(0,-setback,-setback*.49))
    pivot(46,V(0,0,0),I)
    pivot(47,V(0,145.8,52.5),I,V(0,-setback,0))
    pivot(48,V(11,43,58),I,V(0,-slide*.5,0))
    # Pistol hand with leading knuckle high on the rear strap
    arm(M,20,O+A@V(19,-67,-8),A@rz(-28)@home[22,:3,:3],V(.67,-.28,-1))
    idx=[V(-.075,1,.09),V(-.92,.36-.23*pull,.05),V(-1,.04-.17*pull,0)]
    long=[V(-.06,1,.44),V(-.13,1,.16),V(-.28,1,.04)]
    finger(M,23,[a+(b-a)*extend for a,b in zip(idx,long)],A)
    for i in (26,29,32):
        finger(M,i,[V(-.50,.88,-.1),V(-1,-.04,-.04),V(-.97,-.245,-.01)],A)
    finger(M,35,[V(-.89,.44,.16),V(-.23,1,.16),V(.07,1,.1)],A)
    # Support hand comes down to the heel and captures the magazine
    wrist=V(-49,-62,-49);angle=-12
    if clip.startswith('reload'):
        wrist+=(V(-64,-95,-105)-wrist)*hold+magoff
        wrist+=V(1,5,20)*min(1.,float(drop)/45)
        wrist+=V(-2,0,4)*release
        angle-=9*hold
    B=A@rz(angle)@rx(12)@ry(90)
    arm(M,2,O+A@(wrist+loff),B,V(-.64,-.15,-1))
    def lerp(a,b):return a+(b-a)*hold if clip.startswith('reload') else a
    for j,i in enumerate((5,8,11,14)):
        finger(M,i,[lerp(V(1,.38+.49*j,.02),V(1,.045+.41*j,.06)),lerp(V(1,-.39+.28*j,.02),V(.95,-.08+.15*j,.06)),lerp(V(.48,-.94+.17*j,-.09),V(.29,-1,.1))],A,True)
    finger(M,17,[lerp(V(.14,1,.58+release*.64),V(.38,1,.04)),lerp(V(.08,1,.26+release*.27),V(.46,1,.28)),lerp(V(.02,1,.11),V(.12,1,.1))],A,True)
    return M
# Joint origins when the mechanism is in battery
pivots=pose('idle',0)
pivots=inv(pivots[38])@pivots
def skinpose(clip,t):
    m=pose(clip,t)
    m[38:47]=m[38:47]@np.linalg.inv(pivots[38:47])@inv(home[38])@home[38:47]
    return m
def skin(a,m):
    d=m@np.linalg.inv(home);w=a['WEIGHTS_0'];j=a['JOINTS_0']
    blend=np.einsum('ij,ijkl->ikl',w,d[j])
    p=np.einsum('ijk,ik->ij',blend[:,:3,:3],a['POSITION']@H)+blend[:,:3,3]
    n=np.einsum('ijk,ik->ij',blend[:,:3,:3],a['NORMAL']@H)
    return p,n
