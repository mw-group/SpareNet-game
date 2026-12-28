"""Lofted patterns in millimetres. Design coordinates are right, muzzle, up."""
import math
from math import sin,cos,pi
import numpy as np

def norm(a):
    a=np.asarray(a,float)
    return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))

def frame(t,ref):
    t=norm(t); b=norm(np.cross(ref,t))
    return np.cross(t,b),b

def ellipse(o,a,b,rx,rz,n,p=1,phase=0):
    ang=(np.arange(n)+phase)*2*pi/n
    f=lambda x:np.sign(x)*np.abs(x)**p
    return np.array(o)+np.outer(f(np.sin(ang))*rx,a)-np.outer(f(np.cos(ang))*rz,b)

def dist(a):
    return np.linalg.norm(a,axis=-1)

class Model:
    def __init__(self,name):
        self.name=name
        self.v=[]
        self.faces=[]
        self.which='hands'
        self.rows={}
    def points(self,vs):
        i=len(self.v)
        self.v.extend(vs)
        return list(range(i,len(self.v)))
    def coord(self,ring):
        return np.array([self.v[k] for k in ring])
    def face(self,inds,key,uv,part=None):
        self.faces.append((part or self.which,inds,key,uv))
    def cap(self,r,key='end',start=False,sz=24,style='dark',part=None):
        n=len(r)
        if key not in atlas:atlas[key]=dict(size=(sz,sz),style=style,disk=True)
        ang=np.arange(n)*2*pi/n
        uv=np.stack([.5+np.sin(ang)*.498,.5-np.cos(ang)*.498],-1)
        self.face(r if start else r[::-1],key,uv if start else uv[::-1],part)
    def strip(self,key,rows,w,h,style,*,tags=None,holes=(),parts=None,share=None,times=None,**kw):
        n=len(rows[0])
        assert all(len(r)==n for r in rows)
        xyz=np.array([self.coord(r) for r in rows])
        times=np.array(times if times is not None else np.maximum(3,dist(np.diff(xyz,axis=0)).mean(1)).cumsum().tolist())
        ts=np.r_[0.,times];ts/=ts[-1]
        k=share or key
        self.rows.setdefault(k,rows)
        if k not in atlas:
            atlas[k]=dict(size=(w,h),style=style,xyz=xyz,ts=ts,tags=tags,key=key,**kw)
        ts=atlas[k]['ts']
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j in range(n):
                if (i,j) in holes:continue
                l=(j+1)%n
                v0,v1=(1-j/n,1-(j+1)/n) if key=='Lsleeve' else (j/n,(j+1)/n)
                self.face([a[j],b[j],b[l],a[l]],k,[(ts[i],v0),(ts[i+1],v0),(ts[i+1],v1),(ts[i],v1)],parts[i] if parts else None)
        return rows
    def tris(self,part=None):
        return sum(len(f)-2 for k,f,*_ in self.faces if part==k or part==None)
    def fit(self,part,lo,hi,ids=None):
        if ids==None:ids=sorted({i for k,f,*_ in self.faces if k==part for i in f})
        a=self.coord(ids)
        b=(a-a.min(0))/(a.max(0)-a.min(0))*(np.array(hi)-lo)+lo
        for i,v in zip(ids,b):self.v[i]=v

atlas={}
def arm(m,left=False):
    coach=m.name=='coach'
    offset=120 if coach and left else 0
    dx=1 if not left else -1
    key='L' if left else 'R'
    n=12
    # Fluted sleeve, bound roll, lining and the taper into the wrist
    tail=np.array((-219,-785+offset,-437) if left else (88,-696,-350))
    end=np.array((-123,22+offset,-121) if left else (89 if coach else 28,-156,-121))
    t=norm(end-tail); a,b=frame(t,(1,0,0))
    length=dist(end-tail)
    rows=[]
    profile=[(-78,31),(-35,81),(3,87),(.27*length,82),
        (.61*length,67),(.68*length,71),(.734*length,62),(.80*length,67),
        (length-75,60),(length-71,72),(length-61,76),(length-42,74),
        (length-29,77),(length-8,80),(length,74),(length-2,54),(length-13,48),(length-12,39)]
    for i,(d,r) in enumerate(profile):
        c=tail+t*d+np.array([dx*8,0,5])*sin(max(0,d/length)*pi)
        if coach and not left:
            c[0]+=19*max(0,1-abs(d-length*.79)/125)
        pts=[]
        for j in range(n):
            th=j*pi*2/n
            var=(sin(th*3+.8*i)*.044+cos(th*5-i*.37)*.027+sin(th*2-1)*.027)
            warp=(cos(th+.8)*10+sin(3*th+.84*i)*5) if 6<=i<=9 else cos(th+.2)*4 if i>=10 else 0
            rr=r*(1+var*(.38 if i>=10 else 1))
            pts.append(c+(a*sin(th)-b*cos(th)*.97)*rr+t*warp)
        rows.append(m.points(pts))
    m.cap(rows[0],'sleeve_end',True,40,'clothend')
    m.strip(key+'sleeve',rows,382,258,'sleeve',share='coat')
    # Palm is a continuous extension of the wrist. Inner patch replaced with thumb root.
    palm=[[rows[-1][(3-j)%12] for j in range(12)] if left else rows[-1]]
    if not left:
        for f,x,z,w,h,tilt,lean in [(-126,24,-104,36,35,0,0),(-104,19,-83,43,42,4,0),(-82,15,-69,50,53,4,2),(-61,17,-62,49,58,6,5),(-34,44,-65,22,57,4,2)]:
            if coach and f<=-104:x+=25 if f==-126 else 11
            ps=ellipse((x,f,z),(1,0,0),(0,0,1),w,h,12,.83)
            for j,v in enumerate(ps):
                v[1]+=tilt*sin(j*pi/6)
                v[0]+=(v[2]-z)*lean/h
                if f==-61 and j>=7:v[1]-=13
                if coach and f>=-82:v[2]-=10
                if coach and f==-104:v[2]-=5
            palm.append(m.points(ps))
        # hand back, knuckle row, underside
        ps=[[36,-15,-124],[52,-12,-116],[64,-6,-95],[68,0,-68],[64,4,-40],[58,1,-14],[45,-4,-6],[32,-10,-14],[28,-11,-39],[25,-12,-67],[23,-14,-94],[23,-17,-115]]
        palm.append(m.points(np.array(ps,float)-[0,0,8 if coach else 0]))
    else:
        # Thumb-side of the open palm follows the fore-end, knuckles turn across it
        for x,y,z,w,h,ang in [(-99,55,-92,35,37,.37),(-80,84,-71,36,40,.54),(-61,107,-55,35,44,.80),(-39,128,-48,33,51,1.05),(-9,148,-42,27,61,1.37)]:
            B=np.array([-cos(ang),sin(ang),0])
            A=np.array([0,0,-1])
            ps=ellipse((x,y+offset,z),A,B,w,h,12,.87)
            for j,v in enumerate(ps):
                if j>=7:
                    v[2]=min(v[2],-7 if coach else -8)
            palm.append(m.points(ps))
        ps=np.array([[12,96,-44],[19,104,-59],[24,128,-67],[28,157,-66],[29,188,-62],[28,214,-55],[24,222,-40],[15,212,-26],[12,188,-21],[11,157,-9],[10,128,-11],[6,105,-30]],float)
        ps[:,1]+=offset
        palm.append(m.points(ps))
    # opening boundary: two cells wide and two long
    holes=[(i,j) for i in [2,3] for j in [7,8]]
    m.strip(key+'palm',palm,156,236,'palm',holes=holes,left=left)
    j0=palm[2];j1=palm[3];j2=palm[4]
    thumb=[j0[8],j0[7],j1[7],j2[7],j2[8],j2[9],j1[9],j0[9]]
    # rows are custom arcs oriented with the thumbnail on the outer side
    if not left:
        path=[(-37,-83,-35,19),(-44,-68,-30,18),(-44,-49,-27,17),(-43,-32,-25,16),(-42,-17,-24,15),(-40,-5,-25,13),(-38,4,-26,8)]
    else:
        path=[(-93,148,-16,21),(-89,166,-9,19),(-79,190,-5,17),(-77,211,0,18),(-76,231,4,16),(-79,258,8,13),(-80,268,9,8)]
        path=[(x+(16 if coach else 9),y+offset,z+5,r) for x,y,z,r in path]
    # choose the circular offset and orientation closest to the hole
    angles=[]
    for i,(x,y,z,r) in enumerate(path):
        p=np.array(path[min(len(path)-1,i+1)][:3])-np.array(path[max(0,i-1)][:3])
        a,b=frame(p,(0,0,1))
        pts=ellipse((x,y,z),a,b,r,r*.94,8,.89)
        if i==0:
            angles=min((np.roll(np.arange(8)[::sg],q) for sg in [-1,1] for q in range(8)),key=lambda idx:dist(pts[idx]-m.coord(thumb)).sum())
        thumbrows=[thumb] if i==0 else thumbrows
        thumbrows.append(m.points(pts[angles]))
    m.strip(key+'thumb',thumbrows,118,85,'thumb',left=left)
    m.cap(thumbrows[-1],'tips',False,18,'tip')
    # web edges are shared by the two neighbouring digits
    ring=palm[-1]
    web={0:ring[6],4:ring[0]}
    for i in [1,2,3]:
        pt=np.mean(m.coord([ring[6-i],ring[6+i]]),0)
        pt[0 if left else 1]+=3
        web[i]=m.points([pt])[0]
    for i in range(4):
        g=[web[i+1],ring[4-i],ring[5-i],web[i],ring[7+i],ring[8+i]]
        if not left:
            z=[-23,-54,-82,-108][i]
            md=[0,0,-3,-6][i]
            path=[(43+md*.35,12+md,z,15),(32+md*.35,25+md,z-1,15),(11+md*.7,29+md,z-1,14),(-10+md,25+md,z-2,13.5),(-25+md,16+md,z-2,13),(-31+md,4+md,z-1,11),(-31+md,-3+md,z,7)]
            if i==0:path=[(49,19,-23,15),(47,40,-20,14),(35,57,-19,14),(20,65,-18,13),(3,64,-19,12),(-9,58,-21,10),(-15,53,-23,6)]
            if i==0 and coach:path=[(x,y,z-16,r) for x,y,z,r in path]
            if i>0:
                y0=[0,21,18,11][i]
                z0=[0,-59,-87,-113][i]-(6 if coach else 0)
                path=[(44,11-i*3,z0,14),(34,y0,z0,14),(12,y0+2,z0-1,13.8),(-9,y0,z0-1,13.5),(-27,y0-7,z0,13),(-35,y0-20,z0+2,11),(-37,y0-29,z0+3,7)]
            a0=(0,0,1)
        else:
            f=[204,174,144,114][i]+offset
            adj=[-2,0,-3,-7][i]
            z0=[-40,-43,-45,-46][i]
            path=[(41,f,z0,15),(56,f+2,z0+4,15),(70,f+4,z0+15,14.4),(77,f+4,z0+34,14),(79,f+3,z0+53,13),(78,f,z0+70+adj,11),(76,f-2,z0+76+adj,7)]
            path=[(x+(-12 if coach else -9),y,z+4,r) for x,y,z,r in path]
            a0=(0,1,0)
        digits=[g]
        for l,(x,y,z,r) in enumerate(path):
            t=np.array(path[min(l+1,len(path)-1)][:3])-np.array(path[max(0,l-1)][:3])
            if l==0:t=[1,0,.12] if left else [-.14,1,0]
            u,b=frame(t,a0)
            a=-b if not left else b
            b=u
            rr=r*(.90 if i==3 else .97)
            digits.append(m.points(ellipse((x,y,z),a,b,rr*1.04,rr,6,.75)))
        m.strip(key+str(i),digits,114,69,'digit',left=left,idx=i)
        m.cap(digits[-1],'tips',False,18,'tip')
    # Relax the knuckle and thenar transitions without disturbing the nail beds
    adj={}
    for _,f,k,_ in m.faces:
        if not k.startswith(key):continue
        for i,j in zip(f,f[1:]+f[:1]):
            adj.setdefault(i,set()).add(j);adj.setdefault(j,set()).add(i)
    relax=set(thumb+thumbrows[1]+palm[-1]+palm[-2]+list(web.values()))
    for it in range(3):
        nv={i:.65*m.v[i]+.35*np.mean(m.coord(adj[i]),axis=0) for i in relax}
        for i,p in nv.items():m.v[i]=p
    

def lathe(m,key,profile,n,w,h,style,z0=0,*,x=0,holes=(),**kw):
    rows=[];tags=[];parts=[]
    for rec in profile:
        f,rx,rz,z,p,tag=rec
        pts=ellipse((x,f,z+z0),(1,0,0),(0,0,1),rx,rz,n,p)
        rows.append(m.points(pts))
        if len(rows)>1:
            tags.append(tag)
            parts.append('gun-light' if tag.startswith('lit') else 'gun')
    return m.strip(key,rows,w,h,style,tags=tags,holes=holes,parts=parts,**kw)

def tube(m,key,profile,n,w,h,style,z0=0,**kw):
    return lathe(m,key,[(f,r,r,0,1,tag) for f,r,tag in profile],n,w,h,style,z0,**kw)

def bend(m,key,profile,n,w,h,style,ref=(1,0,0),square=.69,**kw):
    rows=[];tags=[];parts=[]
    for i,(x,f,z,r,d,tag) in enumerate(profile):
        t=np.array(profile[min(i+1,len(profile)-1)][:3],float)-profile[max(i-1,0)][:3]
        a,b=frame(t,ref)
        rows.append(m.points(ellipse((x,f,z),a,b,r,d,n,square)))
        if i:tags.append(tag);parts.append('gun-light' if tag.startswith('lit') else 'gun')
    return m.strip(key,rows,w,h,style,tags=tags,parts=parts,**kw)

G='gold'; S='steel'; D='black'; B='bronze'; W='wood'; I='silver'
def handle(m):
    arc=m.name=='arc'
    rows=[]
    for z,f,w,d in [(-164,-40,17,26),(-160,-40,23,32),(-150,-38,23,32),(-146,-38,20,29),(-138,-36,21,29),(-111,-29,20,27),(-80,-24,19,25),(-46,-21,19,25),(-26,-22,22,28),(-9,-22,24,31),(6,-21,24,31)]:
        ps=ellipse((0,f,z*(.95 if arc else 1)),(1,0,0),(0,1,0),w,d,12,.7)
        if z==6 and arc:ps[:,2]=65-np.sqrt(74**2-ps[:,0]**2)
        rows.append(m.points(ps))
    m.strip('handle',rows,130,98,'handle',tags=[B,G,B,W,W,W,W,W,B,B])
    m.cap(rows[0],'pommel',True,48,'pommel')
def trigger(m):
    coach=m.name=='coach'
    arc=m.name=='arc'
    off=-14 if coach else 0
    pf=[(8,-16,9,7),(14,-25,8,5.5),(29,-41,7,5.5),(49,-48,7,5.5),(67,-44,7,6),(81,-35,7,6),(88,-21,7,6),(92,0,10,7),(104,9,12,6)]
    if coach:pf[:3]=[(4,-11,8,6),(17,-21,7,5.5),(36,-41,7,5.5)]
    if arc:pf=pf[:6]+[(87,-15,8,6),(82,-2,9,6),(70,4,10,6)]
    bend(m,'guard',[(0,y,z+off,w,d,G) for y,z,w,d in pf],6,110,36,'guard')
    prof=[(47,5,8),(41,-9,7),(40,-20,6),(46,-29,5.4),(53,-32,5.1)]
    if coach:prof=[(47,-12,8),(38,-23,7),(38,-35,6),(44,-43,5.5),(49,-46,5.2)]
    if arc: prof=[(47,-5,8),(40,-15,7),(42,-26,6),(47,-28,5.5),(52,-29,5.2)]
    h=bend(m,'trigger',[(0,y,z,6,d,S) for y,z,d in prof],6,60,28,'metal')
    m.cap(h[-1])

def arcgun(m):
    m.which='gun'
    # ivory dial, stacked bezel, engine drum, electrode, horn, rolled rim and lens
    p=[(-87,47,D),(-86,51,D),(-83,54,G),(-77,55,G),(-75,61,B),(-71,68,G),(-63,73,G),(-52,73,G),(-48,70,B),(-44,74,G),(-35,74,G),(-31,71,B),(-21,73,B),(0,74,B),(21,73,B),(32,71,B),(36,75,G),(46,75,G),(50,71,B),(55,74,G),(65,74,G),(74,68,G),(80,58,B),(80,43,D),(85,39,G),(90,38,G),(94,27,S),(98,25,'litcore'),(228,25,'litcore'),(234,34,S),(238,40,G),(238,58,D),(243,65,G),(252,66,G),(259,58,B),(265,57,G),(270,54,G),(285,50,B),(329,52,B),(353,60,B),(394,85,B),(397,92,G),(403,96,G),(415,96,G),(420,91,G),(420,83,B),(415,79,D),(417,75,'litlens'),(424,60,'litlens'),(429,34,'litlens')]
    holes=[(i,j) for i in (12,13) for j in (7,8,11,12)]
    drum=tube(m,'drum',p,20,584,360,'drum',65,holes=holes)
    m.cap(drum[0],'dial',True,134,'dial','gun-light')
    m.cap(drum[-1],'lens',False,72,'lens','gun-light')
    # sockets sewn directly into the drum
    for side in [1,-1]:
        j=7 if side==1 else 11
        ring=[drum[i][l] for i,l in [(12,j),(12,j+1),(12,j+2),(13,j+2),(14,j+2),(14,j+1),(14,j),(13,j)]]
        rows=[ring];tags=[]
        for z,r,tag in [(140,22,B),(146,22,G),(151,17,G),(158,17,'litvial'),(192,17,'litvial'),(202,17,'litvial'),(205,20,G),(213,20,G),(219,13,B),(225,10,G)]:
            pts=ellipse((side*36,0,z),(1,0,0),(0,1,0),r,r,8)
            if len(rows)==1:
                order=min((np.roll(np.arange(8)[::sg],q) for sg in [-1,1] for q in range(8)),key=lambda idx:dist(pts[idx]-m.coord(ring)).sum())
            rows.append(m.points(pts[order]))
            tags.append(tag)
        m.strip('vial',rows,126,128,'vial',tags=tags,parts=['gun-light' if tag.startswith('lit') else 'gun' for tag in tags])
        path=[(0,225,8),(1,231,7),(8,239,7),(24,243,7),(47,241,7),(76,232,7),(110,211,7),(145,184,7),(173,159,7),(204,139,7),(223,132,7),(232,130,10),(243,128,10),(250,122,10)]
        # curved lacquered leads
        cable=[rows[-1]]
        for i,(y,z,r) in enumerate(path[1:],1):
            t=np.array((0,*path[min(i+1,len(path)-1)][:2]))-np.array((0,*path[i-1][:2]))
            a,b=frame(t,(1,0,0))
            pts=ellipse((side*36,y,z),a,b,r,r,8)
            if i==1:
                seq=min((np.roll(np.arange(8)[::sg],q) for sg in [-1,1] for q in range(8)),key=lambda idx:dist(pts[idx]-m.coord(cable[0])).sum())
            cable.append(m.points(pts[seq]))
        m.strip('cable',cable,190,48,'cable',tags=['red']*10+[G,G,B])
    for i in range(6):
        th=(i+.5)*pi/3
        a=np.array([cos(th),0,sin(th)])
        b=np.array([-sin(th),0,cos(th)])
        rows=[]
        for f,r,w in [(80,51,10),(90,51,10),(96,50,7.5),(222,50,7.5),(227,51,10),(238,51,10)]:
            if i in (0,5):
                r=67 if 90<=f<=227 else 62
                w=12
            rows.append(m.points(ellipse(np.array([0,f,65])-b*r,a,b,w,w*.94,6,.55)))
        m.strip('rail',rows,144,48,'rail',tags=[B,G,S,S,S,G,B])
    handle(m);trigger(m)

def pistol(m):
    m.which='gun'
    handle(m)
    # revolver frame around a scalloped blued cylinder
    pf=[(-55,19,36,42,.55,D),(-48,24,43,43,.55,G),(-30,25,46,45,.5,B),(-3,25,47,45,.5,B),(2,22,45,45,.5,G),(4,31,31,56,1,D),(8,36,36,56,1,G),(18,36,36,56,1,S),(88,36,36,56,1,S),(98,35,35,56,1,G),(100,32,32,56,1,D),(102,22,44,46,.4,G),(110,24,46,46,.5,B),(133,24,44,47,.5,B),(143,21,35,54,.48,G),(146,20,30,59,.45,B)]
    # narrow, rounded vanes and recesses cut into the cylinder
    rs=lathe(m,'lock',pf,16,237,195,'lock')
    m.cap(rs[0],'lockback',True,72,'lockback')

    # integral top and bottom frame straps between front and back
    for upper in [True,False]:
        z=99 if upper else 7
        br=lathe(m,'topbar' if upper else 'keel',[(y,w,h,z,.55,t) for y,w,h,t in [(-8,11,6,B),(1,14,8,G),(11,14,7,G),(88,13,7,B),(100,14,8,G),(111,10,6,G)]],8,117,51,'metal')

    p=[(151,24,S),(155,27,G),(163,27,G),(170,24,D),(187,24,S),(307,21,S),(329,21,S),(334,22,G),(345,22,G),(349,21,S),(379,22,S),(384,25,B),(395,26,S),(407,26,S),(412,23,I),(412,15,S),(409,13,D),(377,12,D)]
    br=tube(m,'barrel',p,12,252,135,'barrel',63)
    join(m,br[0],rs[-1], [0,1,3,4,5,7,8,9,11,12,13,15,16])
    m.cap(br[-1],'bore',False,30,'bore')
    eject=tube(m,'eject',[(139,11,B),(160,12,G),(171,11,B),(308,10,B),(321,12,G),(332,11,G),(338,7,D)],8,148,58,'metal',27)
    for ii,row in enumerate(eject):
        for idx in row:
            pt=m.v[idx]
            pt[2]+=[-2,-3,0,4,1,1,4][ii]
    m.cap(eject[-1])
    hammer(m,0)
    sight(m,390,87)
    trigger(m)

def hammer(m,x):
    coach=m.name=='coach'
    z=13 if coach else 0
    y=50 if coach else 0
    path=[(-55,67,10),(-62,78,10),(-59,89,10),(-61,97,7),(-71,101,7),(-76,104,7)]
    if coach:path=[(-55,67,10),(-55,81,11),(-55,92,10),(-62,97,8),(-70,101,7),(-77,103,8)]
    h=bend(m,'hammer',[(x,f+y+3,a+z,7,r,G if i==4 else I) for i,(f,a,r) in enumerate(path)],6,90,55,'metal')
    m.rows['hammer'+str(x)]=h
    m.cap(h[-1],'h_end',False,23,'silver')
def sight(m,f,z):
    rows=[m.points(ellipse((0,f-1,z+h),(1,0,0),(0,1,0),r,d,8,.75)) for h,r,d in [(-5,8,16),(5,9,15),(10,8,12),(13,6,9),(19,6,8),(24,4,6)]]
    m.strip('sight',rows[:4],37,47,'metal',tags=[D,B,G])
    m.which='gun-light'
    m.strip('bead',rows[3:],25,38,'bead')
    m.cap(rows[-1],'gem',False,16,'bead')
    m.which='gun'

def join(m,rear,front,route):
    for i,(a,b) in enumerate(zip(route,route[1:])):
        for j in range(a,b):
            m.face([rear[i],front[j],front[(j+1)%len(front)]],'bridge',[(.05,.5),(.94,.2),(.94,.8)])
        m.face([rear[i],front[b%len(front)],rear[(i+1)%len(rear)]],'bridge',[(.05,.1),(.94,.5),(.05,.9)])
    atlas['bridge']=dict(style='bronze',disk=True,size=(20,20))

def coach(m):
    m.which='gun'
    # comb, wrist and sculpted break-action lock share their edge rings
    pf=[(-300,21,61,-121,.66,B),(-296,28,68,-120,.67,G),(-280,28,68,-116,.65,G),(-276,26,65,-113,.68,B),(-248,26,56,-83,.72,W),(-211,25,45,-41,.74,W),(-174,23,38,-22,.77,W),(-132,20,28,1,.83,W),(-93,19,27,11,.88,W),(-64,21,33,14,.72,W),(-59,26,40,18,.67,G),(-49,32,57,31,.6,G),(-30,36,64,39,.56,B),(5,38,63,42,.5,B),(29,42,58,42,.55,G),(41,45,58,42,.55,B)]
    stock=lathe(m,'stock',pf,12,316,217,'stock')
    for i,r in enumerate(stock[:5]):
        for j in r:
            v=m.v[j]
            v[1]+= (v[2]-pf[i][3])*.208
    m.cap(stock[0],'butt',True,68,'pommel')

    # two joined bores; central concave rib, swaged retaining bands
    rows=[]; tags=[]
    prof=[(50,31,B),(57,33,G),(73,33,G),(79,31,B),(183,30,S),(188,34,G),(205,34,G),(210,30,B),(441,29,S),(446,33,G),(463,33,G),(468,29,B),(646,29,S),(651,32,G),(661,32,G),(677,32,S),(680,30,I)]
    for f,r,tag in prof:
        ps=[]
        for s in [1,-1]:
            a0=.89 if r<=31 else .91
            for theta in np.linspace(-a0,pi+a0,10):
                ps.append([s*(32+r*sin(theta)),f,70-s*r*cos(theta)])
        rows.append(m.points(np.array(ps,float)))
        if len(rows)>1:tags.append(tag)
    m.strip('double',rows,420,253,'double',tags=tags,holes=[(i,j) for i in range(11) for j in (18,19,0)])
    for k in (0,1):
        s=1 if not k else -1
        ring=rows[-1][k*10:k*10+10]
        mouth=[ring]
        for f,r in [(680,22),(676,20),(637,19)]:
            ps=ellipse((32*s,f,70),(1,0,0),(0,0,1),r,r,10,1,-1.34+5*k)
            mouth.append(m.points(ps))
        m.strip('mouth',mouth,56,116,'metal',tags=[I,D,D])
        m.cap(mouth[-1],'bore',False,30,'bore')
    q=rows[-1];m.face([q[9],q[10],q[19],q[0]],'end',[(0,0),(1,0),(1,1),(0,1)])
    # shaped walnut forearm and the downward step beneath the lock
    lower=[]
    for i,(w,z) in enumerate([(34,-14),(39,-18),(39,-18),(36,-15),(34,-8),(40,-11),(40,-11),(37,-8),(35,-6),(38,-7),(38,-7),(31,10)]):
        y=prof[i][0]
        a=m.points(np.array([[0,y,z],[w*.79,y,z+4],[w,y,22],[-w,y,22],[-w*.79,y,z+4]],float))
        lower.append(a[:3]+[rows[i][1],rows[i][0],rows[i][19],rows[i][18]]+a[3:])
    tags=[G,G,B,B,G,G,W,W,G,G,B]
    m.strip('fore',lower,268,118,'fore',tags=tags,holes=[(i,j) for i in range(11) for j in (3,4,5)])
    m.cap(lower[-1],'foreend',False,40,'bronze')
    # bridge the wider breech into the stock
    front=lower[0][:3]+rows[0][1:19]+lower[0][-2:]
    rear=stock[-1]
    join(m,rear,front,[0,1,2,5,7,9,11,14,16,18,21,22,23])
    grip=bend(m,'coachgrip',[(0,-38,-132,18,24,G),(0,-33,-120,22,28,B),(0,-24,-73,20,24,W),(0,-22,-12,24,29,W)],8,82,70,'metal')
    m.cap(grip[0],'pommel',True)
    for x in [-32,32]:hammer(m,x)
    sight(m,654,91)
    trigger(m)

def build():
    ms=[]
    for name,func in [('arc',arcgun),('coach',coach),('pistol',pistol)]:
        m=Model(name)
        arm(m)
        if name!='pistol':arm(m,True)
        print('hands',m.tris())
        func(m)
        # Force a small contact clearance inside the curled palm.
        for i in set(j for k,f,key,_ in m.faces if key=='Rpalm' for j in f):
            x,y,z=m.v[i]
            if y < -26 and z<-11 and -30<x<28:
                m.v[i][1]=min(y,-53-.14*max(0,-z-53)+min(18,.018*x*x))
        from refine import refine
        refine(m)
        for k,rows in m.rows.items():
            if k in atlas and 'actual' not in atlas[k]:
                atlas[k]['actual']=True
                atlas[k]['xyz']=np.array([m.coord(r) for r in rows])
        print(name,m.tris())
        ms.append(m)
    return ms
