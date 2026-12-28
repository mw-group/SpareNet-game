from shared import *
import json,random
import bpy
from mathutils import Vector
random.seed(86)
atlas=json.load(open('tmp/atlas.json'))
im=None
def init():
    import os
    global im
    im=bpy.data.images.load(os.path.abspath('tmp/ClosingTime.jpg'))
def region(t,u,v):
    x,y,w,h=atlas['uv'][t]
    return (x+.4+u*(w-.8))/2048,1-(y+.4+v*(h-.8))/2048
class Batch:
    def __init__(self):
        self.p=[]
        self.ids={}
        self.f=[]
        self.tex=[]
        self.tri=0
    def vert(self,p):
        key=tuple(round(float(v),6) for v in p)
        if key not in self.ids:
            self.ids[key]=len(self.p)
            self.p.append((-key[0],-key[1],key[2]))
        return self.ids[key]
    def face(self,pts,tex,uv=None,rev=False):
        ids=[self.vert(q) for q in pts]
        if uv is None:uv=[(0,1),(1,1),(1,0),(0,0)]
        if len(set(ids))<len(ids):
            ii=[j for j,n in enumerate(ids) if n not in ids[:j]]
            ids=[ids[j] for j in ii]
            uv=[uv[j] for j in ii]
        if len(ids)<3:return
        self.tri+=len(ids)-2
        self.f.append(ids[::-1] if rev else ids)
        self.tex.extend(region(tex,u,v) for u,v in (uv[::-1] if rev else uv))
    def finish(self,name,mat,meshname=None,smooth=False):
        data=bpy.data.meshes.new(meshname or name)
        data.from_pydata(self.p,[],self.f)
        data.update()
        assert len(data.loops)==len(self.tex)
        uv=data.uv_layers.new()
        uv.uv.foreach_set('vector',np.array(self.tex,dtype='f').ravel())
        obj=bpy.data.objects.new(name,data)
        bpy.context.collection.objects.link(obj)
        material=bpy.data.materials.new(mat)
        material.use_nodes=True
        nodes=material.node_tree.nodes
        base=nodes.get('Principled BSDF')
        src=nodes.new('ShaderNodeTexImage')
        src.image=im
        nodes.active=src
        material.node_tree.links.new(src.outputs[0],base.inputs['Base Color'])
        data.materials.append(material)
        if smooth:data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
        print(name,len(self.p),self.tri)
def ball():
    m=Batch()
    # Equal-angle welded quads. A soft dip in the leather above each join.
    n=16
    v,u=np.mgrid[0:n+1,0:n+1]/n
    for k in range(6):
        p=xyz(k,u,v)
        _,d,_=patches(p)
        # Keep the cardinal contacts exactly on the 160 mm rolling radius.
        soften=np.minimum(1,(1-np.max(abs(p),axis=-1))*32)
        p*= (.16-.0022*np.exp(-(d/.052)**2)*soften)[...,None]
        for j in range(n):
            for i in range(n):
                q=[(j+1,i),(j+1,i+1),(j,i+1),(j,i)]
                m.face([p[t] for t in q],'ball'+str(k),[(u[t],v[t]) for t in q])
    m.finish('ball','ball_shine','Icosphere',True)
def ground():
    m=Batch()
    m.face([(-15,-10,0),(15,-10,0),(15,10,0),(-15,10,0)],'floor')
    m.finish('stones','floor_shine')
# Local x right, local y away from the open goal-side spectator.
def texrect(l=0,b=1,r=1,t=0):
    return [(l,b),(r,b),(r,t),(l,t)]
def quad(p,t,l=0,b=1,r=1,h=0,rev=False):
    m.face(p,t,texrect(l,b,r,h),rev)
def revolve(rings,x,y,n=12,start=0,close=True,base=False):
    # (height, radius, type of strip above, v from, v to)
    def points(z,r):return [(x+r*cos(start+i*tau/n),y+r*sin(start+i*tau/n),z) for i in range(n)]
    rows=[points(*entry[:2]) for entry in rings]
    for j,((z,r,key,*vt),lo,hi) in enumerate(zip(rings,rows,rows[1:])):
        a,b=vt if vt else (1,0)
        for i in range(n):
            k=(i+1)%n
            quad([lo[i],lo[k],hi[k],hi[i]],key,i/n,a,(i+1)/n,b)
    for top,cap,row in [(False,base,rows[0]),(True,close,rows[-1])]:
        if cap:
            m.face(row,cap if isinstance(cap,str) else rings[-2 if top else 0][2],
                   [(.5+.495*cos(start+i*tau/n),.5-.495*sin(start+i*tau/n)) for i in range(n)],not top)
def tube(path,radii,tex,n=8,axis=(0,1,0),v=None,cap=(False,False),miter=False):
    pts=[Vector(p) for p in path]
    rings=[]
    for i,p in enumerate(pts):
        e0=(p-pts[i-1]).normalized() if i else Vector()
        e1=(pts[i+1]-p).normalized() if i+1<len(pts) else Vector()
        d=(e0+e1).normalized()
        a=d.cross(Vector(axis)).normalized()
        b=d.cross(a)
        if miter and i:a/=max(.01,d.dot(e0))
        r=radii if isinstance(radii,(float,int)) else radii[i]
        rings.append([p+r*(cos(tau*j/n)*a+sin(tau*j/n)*b) for j in range(n)])
    for i,(lo,hi) in enumerate(zip(rings,rings[1:])):
        key=tex if type(tex)==str else tex[i]
        for j in range(n):
            k=(j+1)%n
            l,h=v[i] if v else (1,0)
            quad([lo[j],lo[k],hi[k],hi[j]],key,j/n,l,(j+1)/n,h)
    for i,yes in enumerate(cap):
        if yes:
            m.face(rings[-i],tex if type(tex)==str else tex[-i],[(.5+.48*cos(tau*j/n),.5+.48*sin(tau*j/n)) for j in range(n)],not i)
def rim(x,y,w,d,c,z,ang=0):
    w,d=w*.5,d*.5
    return [(x+u*cos(ang)-v*sin(ang),y+u*sin(ang)+v*cos(ang),z) for u,v in
      [(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)]]
def capuv(row,x,y,ang,w,d):
    return [(.5+((a-x)*cos(ang)+(b-y)*sin(ang))/w,.5+((a-x)*sin(ang)-(b-y)*cos(ang))/d) for a,b,c in row]
def loft(x,y,ang,rows,top=None,base=None):
    # z, width, depth, clipped corners, strip above, optional texture rectangle
    sets=[rim(x,y,w,d,c,z,ang) for z,w,d,c,*_ in rows]
    for spec,p,q in zip(rows,sets,sets[1:]):
        tex=spec[4]
        for i in range(8):
            j=(i+1)%8
            t=tex[i] if isinstance(tex,list) else tex
            if not t:continue
            if isinstance(t,tuple):key,*uv=t
            else:key,uv=t,[]
            quad([p[i],p[j],q[j],q[i]],key,*uv)
    if top:m.face(sets[-1],top,capuv(sets[-1],x,y,ang,*rows[-1][1:3]))
    if base:m.face(sets[0],base,capuv(sets[0],x,y,ang,*rows[0][1:3]),True)
    return sets[-1]
def relief(row,x,y,ang,w,d,z,fruit,rise,tilt=0,detail=3):
    # The contents and tray share their boundary. The top surface follows each row of produce.
    cols=4 if fruit==5 else (3 if fruit<4 else 5)
    rows=1 if fruit in (4,6,7) else 2
    nx=cols*detail
    ny=(2*detail)
    tex=('crop' if fruit<4 else 'tray')+str(fruit)
    def to_world(u,v,h):
        a,b=(u-.5)*w,(.5-v)*d
        return (x+a*cos(ang)-b*sin(ang),y+b*cos(ang)+a*sin(ang),z+h+b*tilt)
    grid=[]
    for j in range(ny+1):
        r=[]
        for i in range(nx+1):
            u,v=i/nx,j/ny
            h=(abs(sin(pi*u*cols)*sin(pi*v*rows)))**.46
            if fruit>=6:h*=.72+.38*cos((v-.34)*4)
            r.append((to_world(.04+.92*u,.072+.856*v,rise*h),(.04+.92*u,.072+.856*v)))
        grid.append(r)
    def face(elements):
        pts,uv=zip(*elements)
        m.face(list(pts),tex,list(uv))
    for j in range(ny):
        for i in range(nx):
            face([grid[j+1][i],grid[j+1][i+1],grid[j][i+1],grid[j][i]])
    bounds=[grid[-1],[r[-1] for r in grid[::-1]],grid[0][::-1],[r[0] for r in grid]]
    edge=list(zip(row,capuv(row,x,y,ang,w,d)))
    for i,inner in enumerate(bounds):
        a,b,c=edge[i*2],edge[i*2+1],edge[(i*2+2)%8]
        k=len(inner)//2
        for j in range(len(inner)-1):
            face([a if j<k else b,inner[j+1],inner[j]])
        face([a,b,inner[k]])
        face([b,c,inner[-1]])
def crate(x,y,w,d,h,ang=0,fruit=None,front=None,base=0,stack=False):
    side=random.choice(['box1','box3','box3','box2'])
    f=front or random.choice(['box0','box1','box3','box1','box1','box3'])
    rimkey=random.choice(['pine','pine','shadow'])
    walls=[f,rimkey,side,rimkey,f if not front else side,rimkey,side,rimkey]
    z=h+base
    rows=[(base,w-.044,d-.044,.028,'shadow'),
        (base+.036,w,d,.034,walls),
        (z-.032,w,d,.034,('wood',.04,.19,.97,.15)),
        (z,w-.04,d-.04,.03,('wood',.08,.54,.92,.44))]
    if not stack:
        rows.extend([(z,w-.115,d-.115,.022,'shadow'),(z-(.074 if fruit==None else .027),w-.115,d-.115,.022)])
    if fruit is not None:
        row=loft(x,y,ang,rows)
        relief(row,x,y,ang,w-.115,d-.115,z-.027,fruit,.117,detail=6)
    else:
        loft(x,y,ang,rows,top=None if stack else 'planks')
def cask(x,y,r,angle):
    # Match each hoop to its painted rivets in the wrap
    revolve([(0,r*.8,'shadow'),(.042,r*.87,'barrel',1,.89),(.14,r*.94,'barrel',.89,.87),(.163,r*.92,'barrel',.87,.51),(.44,r,'barrel',.51,.14),(.716,r*.92,'barrel',.14,.12),(.74,r*.94,'barrel',.12,0),(.853,r*.87,'pine'),(.88,r*.81,'wood',.34,.24),(.88,r*.68,'shadow'),(.84,r*.66)],x,y,14,angle,'lid')
def goal(sign):
    # Form one bent frame. The posts are on the goal line at +/-1.71.
    x=11*sign
    path=[]
    keys=[]
    for j in range(7):
        path.append((x,-1.71,j*1.64/6))
        keys.append('red' if j%2==0 else 'ivory')
    path.extend([(x,-1.685,1.705),(x,-1.62,1.73)])
    keys.append('red')
    for j in range(12):
        keys.append('ivory' if j%2==0 else 'red')
        path.append((x,-1.62+(j+1)*3.24/12,1.73))
    path.extend([(x,1.685,1.705),(x,1.71,1.64)])
    keys+=['red','red']
    for j in range(6):
        path.append((x,1.71,(5-j)*1.64/6))
        keys.append('ivory' if j%2==0 else 'red')
    tube(path,.065,['bar'+t for t in keys],n=12,axis=(1,0,0),miter=True)
    n=sign
    tube([(x+.058*n,-1.71,1.62),(11.9*n,-1.71,.031),(11.9*n,1.71,.031),(x+.058*n,1.71,1.62)],.024,'iron',n=8,axis=(.88*n,0,.48))
def globe(x,y,z):
    # Burnished caps, fluted oiled paper, little bronze acorn foot
    revolve([(z-.357,.047,'brass'),(z-.32,.075,'iron'),(z-.286,.117,'brass'),(z-.26,.116,'lamp',1,.87),
            (z-.202,.204,'lamp',.87,.7),(z-.115,.263,'lamp',.7,.5),(z,.284,'lamp',.5,.31),(z+.115,.26,'lamp',.31,.14),
            (z+.209,.196,'lamp',.14,0),(z+.262,.115,'brass'),(z+.292,.14,'iron'),(z+.324,.111,'brass'),(z+.353,.061,'iron'),(z+.412,.038)],x,y,16,close=False,base='brass')
def pillar(x,y,height,size):
    h=height
    profile=[(0,1,'iron'),(.13,1,'brass'),(.17,.935,'iron'),(.33,.84,'iron'),(.4,.64,'brass'),(.443,.61,'iron'),(h-1.23,.49,'brass'),(h-1.19,.56,'iron'),(h-.39,.61,'brass'),(h-.35,.65,'iron'),(h-.18,.61,'iron'),(h-.135,.88,'brass'),(h-.087,.9,'iron'),(h-.052,.83,'iron'),(h,.28,'iron')]
    revolve([(z,r*size,k) for z,r,k in profile],x,y,10,close='brass')
def lampside(s,y):
    x=s*12
    pillar(x,y,5.2,.17)
    path=[(s*(12-d),y,h) for d,h in [(.08,4.06),(.2,4.06),(.375,4),(.45,3.92),(.45,3.7)]]
    tube(path,[.079,.055,.045,.038,.037],['brass','iron','iron','brass'],n=8)
    # Single forged scrolling bracket returning into the side-post ferrule
    volute=[(.084,4.411),(.14,4.359),(.23,4.296),(.36,4.244),(.406,4.183),(.396,4.108),(.331,4.064),(.267,4.092),(.26,4.145),(.31,4.166)]
    tube([(s*(12-d),y,h) for d,h in volute],[.041,.033,.028,.026,.027,.027,.024,.024,.027,.031],
        ['brass']+['iron']*6+['brass']*2,7,cap=(False,True))
    globe(s*11.55,y,3.3)
def fence():
    # Across the open side, short cases alternating with painted team boxes
    for i in range(7):
        x=10.775-i*3.07
        crate(x,-6.71,1.21,.595,.64)
        xx=x-1.035
        col=[2,1,0,3,2,1,0][i]
        loft(xx,-6.74,0,[(0,.65,.367,.065,'sack'),(.09,.733,.399,.072,'sack'),(.503,.727,.399,.062,'sack'),(.575,.65,.365,.09,'sack'),(.6,.56,.266,.087)],top='sack')
        loft(xx,-6.500,0,[(0,.758,.061,.014,'pine'),(.05,.79,.061,.014,['pine','pine','pine','pine','team'+str(col),'pine','pine','pine']),(.572,.79,.061,.014,'pine'),(.597,.756,.055,.014)],top='pine')
        crate(x-1.945,-6.71,.96,.595,.64)
    crate(10.775-7*3.07,-6.71,1.21,.595,.64)
    for s in [-1,1]:
        for e in [-1,1]:
            for j in range(5):
                fruit=(1 if e*s*(-1)**(j//2)>0 else 2) if j%2 else None
                crate(11.33*s,e*[2.225,3.175,4.125,5.075,6][j],.91 if j<4 else (.875 if e>0 else .81),.635,1,s*pi/2,fruit,'box'+str([3,0,1,4,1][j]))
            lampside(s,e*3.2)
        for y,r in [(1.3,.34),(.5,.36),(-.45,.34),(-1.35,.36)]:
            cask(12.55*s,y,r,random.uniform(-.28,.28))
        for i,(y,a,num) in enumerate(sidestacks):
            for j in range(num):
                w=1.01
                if i==3:
                    overhang=.551361 if s>0 else .548123
                    w=2*(overhang-(.455-.034)*abs(sin(a)))/cos(a)
                crate(12.7*s,y,w,.91,.6,a*(-1)**j,base=j*.6,stack=j<num-1)
        goal(s)
def yard():
    global m
    ground()
    m=Batch()
    fence()
    ring=m
    m=Batch()
    market()
    m.finish('far','far_shine')
    ring.finish('ring','ring_shine')
def gallery():
    # A continuous U-shaped interior elevation, viewed from the playing surface.
    # Sweep cornices through the mitres rather than overlaying beams on the brickwork.
    for wall in (-1,0,1):
        start=-14.9 if wall==0 else (-10 if wall<0 else -9.25)
        end=14.9 if wall==0 else (9.25 if wall<0 else 10)
        def p(a,z,h=0):
            if wall==0:
                return (a+(-copysign(h,a) if abs(a)==14.9 else 0),9.25-h,z)
            return (wall*(14.9-h),-wall*a-(h if -wall*a==9.25 else 0),z)
        def wallface(a,b,z,Z,t,offset=0,uv=None):
            m.face([p(a,z,offset),p(b,z,offset),p(b,Z,offset),p(a,Z,offset)],t,uv)
        def bevel(a,b,c,d,z,Z,L,H,tex,uv=None):
            m.face([p(a,z,L),p(b,z,L),p(d,Z,H),p(c,Z,H)],tex,uv)
        def ledge(a,b,path):
            for (z,s,t,*uv),(Z,S,_) in zip(path,path[1:]):
                bevel(a,b,a,b,z,Z,s,S,t,texrect(*uv) if uv else texrect(.39,.97,.522,.12))
        def arch(a,b,k):
            center=(a+b)*.5
            w=4.28
            Z=6.983
            h=2.967
            key='window'+str(k%2)
            def A(u):return center+w*(u-.5)
            def B(v):return Z-h*v
            def frame(uv,offset):
                return [p(A(u),B(v),offset) for u,v in uv]
            # Each frame is raised from a real cutout, and each glass recess returns into it.
            outer=[(.024,.906),(.976,.906)]
            lip=[(.033,.906),(.967,.906)]
            inside=[(.091,.906),(.909,.906)]
            inset=[(.108,.883),(.892,.883)]
            for j in range(21):
                t=j*pi/20
                for curve,rx,ry in [(outer,.476,.445),(lip,.467,.431),(inside,.409,.324),(inset,.392,.302)]:
                    curve.append((.5+rx*cos(t),.461-ry*sin(t)))
            rings=[(outer,0),(outer,.095),(lip,.14),(inside,.14),(inset,.035)]
            for index,((lo,L),(hi,H)) in enumerate(zip(rings,rings[1:])):
                r,s=frame(lo,L),frame(hi,H)
                for i in range(1,len(lo)):
                    j=(i+1)%len(lo)
                    if not index:quad([r[i],r[j],s[j],s[i]],'border',.5,.6,.66,.24)
                    else:m.face([r[i],r[j],s[j],s[i]],key,[lo[i],lo[j],hi[j],hi[i]])
            m.face(frame(inset,.035),key,inset)
            m.face([frame(inside,.14)[0],frame(inside,.14)[1],frame(inset,.035)[1],frame(inset,.035)[0]],key,inside[:2]+[inset[1],inset[0]])
            low,high=3.91,6.99
            def filler(points):
                m.face([p(x,z) for x,z in points],'brick1',[((x-a)/(b-a),(high-z)/(high-low)) for x,z in points])
            for l,r in [(a,A(.024)),(A(.976),b)]:
                filler([(l,low),(r,low),(r,high),(l,high)])
            for i in range(2,len(outer)-1):
                u,v=outer[i+1]
                U,V=outer[i]
                filler([(A(u),B(v)),(A(U),B(V)),(A(U),high),(A(u),high)])
            l=A(.024)
            r=A(.976)
            filler([(l,low),(r,low),(r,B(.989)),(l,B(.989))])
            m.face([p(l,B(.989)),p(r,B(.989)),p(r,B(.979),.2),p(l,B(.979),.2)],'border')
            m.face([p(l,B(.979),.2),p(r,B(.979),.2),p(r,B(.906),.2),p(l,B(.906),.2)],key,texrect(.024,.979,.976,.906))
            m.face([p(l,B(.906),.2),p(r,B(.906),.2),p(r,B(.906),.14),p(l,B(.906),.14)],'stone',texrect(.52,.61,.8,.17))
            for xx,rev in [(l,1),(r,0)]:
                m.face([p(xx,B(.989)),p(xx,B(.906)),p(xx,B(.906),.2),p(xx,B(.979),.2)],'border',rev=rev)
        # Pier bays laid out on the original wall centers.
        cols=columns if not wall else [-6.4,-3.2,3.2,6.4]
        bays=[]
        a=start
        for b in cols:
            bays.append((a,b-.26))
            a=b+.26
        bays.append((a,end))
        for k,(a,b) in enumerate(bays):
            if wall and k==2:
                for left,right in [(a,-2.3),(2.3,b)]:wallface(left,right,0,3.57,'brick0',uv=texrect(.29,1,.45,0))
                wallface(-2.3,2.3,0,3.4,'door',.112)
                wallface(-2.3,2.3,3.4,3.57,'border')
                bevel(-2.3,2.3,-2.3,2.3,3.4,3.4,.112,0,'pine')
                for t in [-2.3,2.3]:
                    m.face([p(t,0),p(t,3.4),p(t,3.4,.112),p(t,0,.112)],'pine',rev=t<0)
            else:
                ledge(a,b,[(0,.066,'border'),(.21,.066,'stone'),(.272,0,'stone')])
                wallface(a,b,.272,3.57,'brick0')
            if not wall and 1<=k<=4:arch(a,b,k-1)
            else:wallface(a,b,3.91,6.99,'brick1')
        for cx in cols:
            for lo,hi in [(0,3.57),(3.91,6.99)]:
                # Bevelled stone pier profile, flared at foot and capital
                profile=[(lo,.1),(lo+.15,.1),(lo+.19,.084),(lo+.24,.064),(hi-.23,.064),(hi-.18,.08),(hi-.145,.12),(hi-.04,.12),(hi,.108)]
                for z,depth in [profile[0],profile[-1]]:
                    if z:
                        m.face([p(cx-.26,z),p(cx-.194,z,depth),p(cx+.194,z,depth),p(cx+.26,z)],'border',rev=z==lo)
                for idx,((z,h),(Z,H)) in enumerate(zip(profile,profile[1:])):
                    t=['border','stone','border','stone','border','stone','stone','border'][idx]
                    bevel(cx-.194,cx+.194,cx-.194,cx+.194,z,Z,h,H,'pier' if idx==3 else t,texrect() if idx==3 else texrect(.39,.97,.548,.16))
                    for s in [1,-1]:
                        m.face([p(cx+s*.194,z,h),p(cx+s*.26,z),p(cx+s*.26,Z),p(cx+s*.194,Z,H)],t,texrect(.36,.57,.475,.21),s<0)
        ledge(start,end,[(3.57,0,'border'),(3.66,.15,'stone')])
        bands=[start]+cols+[end]
        for a,b in zip(bands,bands[1:]):
            wallface(a,b,3.66,3.83,'rail',.15)
        ledge(start,end,[(3.83,.15,'stone'),(3.91,0,'stone')])
        ledge(start,end,[(6.99,0,'border'),(7.06,.074,'border'),(7.155,.074,'stone'),(7.2,.025,'border')])
        # Extrados of the building, kept in cooler shadow
        L=16 if wall==0 else 10
        def rear(t,z):
            return (t,9.55,z) if not wall else (wall*15.2,-t*wall,z)
        if wall:
            ends=np.linspace(-10,9.25,9) if wall<0 else np.linspace(-9.25,10,9)
        else:
            ends=[-16,-15.2,-14.9,-12,-8,-4,0,4,8,12,14.9,15.2,16]
        for a,b in zip(ends,ends[1:]):
            if not wall and 14.91<abs(a+b)/2<15.19:continue
            for z in (0,3.6):
                m.face([rear(a,z),rear(b,z),rear(b,z+3.6),rear(a,z+3.6)],'brick2',rev=True)
        if wall:
            for z,Z in [(0,3.57),(3.57,3.91),(3.91,7.2)]:
                t=wall*10
                m.face([p(t,z),rear(t,z),rear(t,Z),p(t,Z)],'border',texrect(.4,.8,.61,.2),wall<0)
            for low,high,h,H in [(0,.21,.066,.066),(.21,.272,.066,0),(3.57,3.66,0,.15),(3.66,3.83,.15,.15),(3.83,3.91,.15,0),(6.99,7.06,0,.074),(7.06,7.155,.074,.074),(7.155,7.2,.074,.025)]:
                m.face([p(t,low,h),p(t,low),p(t,high),p(t,high,H)],'border',texrect(.38,.69,.58,.28),wall<0)
            m.face([(wall*14.875,-10,7.2),(wall*15.2,-10,7.2),(wall*15.2,9.25,7.2),(wall*14.875,9.225,7.2)],'border',texrect(.4,.5,.61,.32),wall<0)
            for x in [14.9,15.2]:
                for y in [9.55]:
                    Y=10
                    m.face([(wall*x,y,0),(wall*x,Y,0),(wall*x,Y,7.2),(wall*x,y,7.2)],'brick2',rev=(x==14.9)==(wall>0))
            for y in [10]:
                m.face([(wall*14.9,y,0),(wall*15.2,y,0),(wall*15.2,y,7.2),(wall*14.9,y,7.2)],'border',rev=wall>0)
            m.face([(wall*14.9,9.55,7.2),(wall*15.2,9.55,7.2),(wall*15.2,10,7.2),(wall*14.9,10,7.2)],'border',rev=wall<0)
        else:
            m.face([p(start,7.2,.025),p(end,7.2,.025),(15.2,9.25,7.2),(16,9.25,7.2),rear(L,7.2),rear(-L,7.2),(-16,9.25,7.2),(-15.2,9.25,7.2)],'border',[(.4,.6),(.52,.6),(.526,.5),(.53,.5),(.53,.4),(.39,.4),(.39,.5),(.394,.5)])
            for s in [-1,1]:
                x=16*s
                for z in [0,3.6]:m.face([(s*15.2,9.25,z),(x,9.25,z),(x,9.25,z+3.6),(s*15.2,9.25,z+3.6)],'brick2',rev=s<0)
                m.face([(x,9.25,0),rear(x,0),rear(x,7.2),(x,9.25,7.2)],'border',rev=s<0)
def canopy(x,i):
    # Loft a gently bellied stretched cloth and continue through the rolled
    # leading edge to the hanging scallops. The reverse side is in shade.
    segments=66
    def row(j):
        u=j/segments
        a=2*u-1
        wave=cos(tau*11*u)
        sag=(1-a*a)
        fold=-.022*wave-.006*cos(44*pi*u)+.006*sin(u*29+i)
        tip=(max(0,1-((j%6)/3-1)**2))**.58
        X=x+a*2.494
        def pt(y,z,v,n=0):
            return ((X,y,z), (u,v),n)
        path=[]
        for f in [0,.16,.38,.62,.83,.96,1.]:
            y=8.53-2.155*f
            z=3.315-.714*f-.124*sin(f*pi)-sag*(.056+.095*f)+fold*(.46+.54*f)
            path.append(pt(y,z,f*.776))
        h=z
        path+= [pt(6.304,h-.024,.797,1),pt(6.276+.012*wave,h-.089,.833,1),
                pt(6.29+.019*wave,h-.172-.035*tip,.895,1),pt(6.31+.019*wave,h-.218-.134*tip,.999,1)]
        f=[q for q,uv,n in path]
        b=[(xx,y+(.038 if n else .013),z-(.0 if n else .036)) for (xx,y,z),uv,n in path]
        return f,b,[uv for q,uv,n in path]
    t='canvas'+str(i)
    for j in range(segments):
        a,b,ua=row(j)
        c,d,ub=row(j+1)
        for k in range(1,len(a)):
            uv=[ua[k],ub[k],ub[k-1],ua[k-1]]
            m.face([a[k],c[k],c[k-1],a[k-1]],t,uv)
            m.face([b[k],d[k],d[k-1],b[k-1]],'back',uv,True)
            if j==0:quad([a[k-1],b[k-1],b[k],a[k]],t,.01,ua[k-1][1],.022,ua[k][1])
            if j==segments-1:quad([c[k-1],d[k-1],d[k],c[k]],t,.976,ub[k-1][1],.995,ub[k][1],True)
        for k in [0,-1]:
            quad([a[k],b[k],d[k],c[k]],t,j/segments,.96,(j+1)/segments,.9,rev=k==0)
def crest(x,i):
    key='crest'+str(i)
    uv=atlas['shape'][key]
    def shape(s,d):
        return [(x+(u-.5)*s*2.24,d+(.5-v)*s*.204,3.034+(.5-v)*s*1.048) for u,v in uv]
    front=shape(1,6.055)
    m.face(front,key,uv)
    # gold reveal, walnut edge and chamfer
    last=front
    for s,y,t in [(1.025,6.082,'gold'),(1.025,6.184,'pine'),(.981,6.211,'shadow')]:
        nxt=shape(s,y)
        for j in range(len(uv)):
            shade=.43-.17*(uv[j][1]-.5)
            quad([last[j-1],nxt[j-1],nxt[j],last[j]],t,shade,.67,shade+.08,.2)
        last=nxt
    m.face(last,'planks',uv,True)
    for s in [-1,1]:
        tube([(x+s*.56,6.19,2.883),(x+s*.56,6.59,2.875),(x+s*.56,6.82,2.52)],[.04,.044,.055],'brass',axis=(1,0,0))
def line_and_flags(a,b,i):
    def at(f):
        return Vector((a+(b-a)*f,6.126-.19*sin(pi*f),4.02-.32*4*f*(1-f)))
    tube([at(j/24) for j in range(25)],.019,'brass',6)
    for j in range(14):
        f=(j+.5)/14
        if abs(f-.5)<.134:continue
        h=.24+random.uniform(-.055,.06)
        tilt=random.uniform(-.12,.12)
        left,right=at(f-.027)-Vector((0,0,.016)),at(f+.027)-Vector((0,0,.016))
        p=[left,at(f)+Vector((tilt,random.choice([-.073,.064]),-h)),right]
        q=[pt+Vector((0,.016,0)) for pt in p]
        t=['red','gold','ivory',['pink','amber','green','blue'][i]][(j+i)%4]
        uv=[(.485,.22),(.616,.91),(.732,.24)]
        m.face(p,t,uv)
        m.face(q,t,uv,True)
        for k in range(3):quad([p[k-1],q[k-1],q[k],p[k]],t,.43,.65,.5,.48)
def stand(x,i):
    # Counter cabinet with rubbed maple nosing
    panel='panel'+str(i)
    sides=[panel,'pine','planks','pine','back','pine','planks','pine']
    loft(x,7.035,0,[(0,4.727,1.2,.052,'shadow'),(.071,4.735,1.2,.044,sides),
         (.898,4.735,1.2,.044,'shadow'),(.933,4.82,1.274,.063,('wood',.01,.19,.97,.03)),
         (.992,4.82,1.274,.063,('wood',.01,.09,.97,0)),(1.015,4.776,1.239,.066)],'counter'+str([0,1,2,1][i]))
    loft(x,8.561,0,[(0,4.7,.104,.031,['back','shadow','shadow','shadow','back','shadow','shadow','shadow']),
                    (2.541,4.7,.104,.031,'pine'),(2.605,4.654,.115,.04)],'pine')
    for s in [-1,1]:
        xx=x+s*2.282
        # canvas stretcher uprights
        for y,base,H in [(6.578,1.015,2.557),(8.37,0,3.182)]:
            loft(xx,y,0,[(base,.151,.153,.023,'brass'),(base+.092,.151,.153,.023,'pine'),
                         (base+.16,.114,.11,.017,'pine'),(H-.236,.114,.11,.017,'brass'),(H-.173,.136,.13,.026,'pine'),(H,.16,.16,.03)])
        tube([(xx,6.58,2.16),(xx,6.69,2.302),(xx,6.876,2.466),(xx,7.18,2.62)],[.066,.055,.063,.077],'pine',6,axis=(1,0,0))
    if i==0:
        for j in range(6):bouquet(x+(j-2.5)*.706,6.923,j)
    else:
        items=[[],[4,5,4],[2,3,0,1],[6,7,6]][i]
        spacing=4.35/len(items)
        for j,f in enumerate(items):
            tray(x+spacing*(j-(len(items)-1)/2),7.01,spacing-.042,.928,f)
def tray(x,y,w,d,f):
    row0=rim(x,y,w-.051,d-.044,.044,1.015)
    row1=rim(x,y,w,d,.033,1.319)
    row2=rim(x,y,w-.046,d-.046,.034,1.353)
    row3=rim(x,y,w-.081,d-.081,.024,1.358)
    t=.375
    def slope(r):
        return [(a,b,z+t*(b-y)) for a,b,z in r]
    for a,b,v,V in [(row0,slope(row1),.39,.205),(slope(row1),slope(row2),.355,.26),(slope(row2),slope(row3),.15,.08)]:
        for j in range(8):
            quad([a[j-1],a[j],b[j],b[j-1]],'wood',.04,v,.98,V)
    relief(slope(row3),x,y,0,w-.081,d-.081,1.358,f,.112,t,6)
def bouquet(x,y,j):
    h=1.332+random.uniform(-.025,.05)
    revolve([(1.015,.145,'pot'),(1.045,.16,'pot'),(h-.085,.202,'amber'),(h-.054,.229,'pot'),(h,.226,'amber'),(h+.019,.183)],x,y,10,close='shadow')
    # A continuous fan of broad leaves folded over the pot lip
    center=Vector((x,y,h))
    C=Vector((0,0,1))
    layers=[[],[],[],[]]
    for k in range(18):
        t=k*tau/18+j
        a=Vector((cos(t),sin(t),0))
        odd=k%2
        layers[0].append(center+.068*a+.022*C)
        layers[1].append(center+(.147 if odd else .137)*a+(.037 if odd else .079)*C)
        layers[2].append(center+(.222 if odd else .307)*a+(.053 if odd else random.uniform(-.028,.036))*C)
        layers[3].append(center+(.144 if odd else .132)*a+(.113 if odd else .161)*C)
    for idx,(row,other) in enumerate(zip(layers,layers[1:])):
        for k in range(18):
            shade=.46 if idx!=2 else .6
            quad([row[k-1],row[k],other[k],other[k-1]],'green' if k%2==0 else 'leaf',shade-.12,.74,shade,.22)
    m.face(layers[-1],'leaf',[(.39+.17*cos(tau*k/18),.56+.1*sin(tau*k/18)) for k in range(18)])
    for k in range(4):
        t=k*tau/3+j+.12
        A=Vector((cos(t),sin(t),0))
        B=Vector((-sin(t),cos(t),0))
        C=Vector((0,0,1))
        P=Vector((x,y,h))+A*(.158 if k!=3 else 0)+C*(.212 if k!=3 else .308)
        R=(C+A*(.8 if k!=3 else .15)).normalized()
        s=random.uniform(.099,.122)
        t=['ivory','pink','gold','red','ivory','pink'][j]
        tube([center+A*(.085 if k!=3 else 0)+C*.1,P-R*.074],.021,'leaf',5,cap=(False,False))
        U=R.cross(B)
        rows=[]
        for d,r in [(-.076,.21),(0,1),(.02,.41),(.041,.33)]:
            rows.append([P+R*d+r*s*(.715 if r==1 and m%2==0 else 1)*(B*cos(m*pi/5)+U*sin(m*pi/5)) for m in range(10)])
        for n,(a,b) in enumerate(zip(rows,rows[1:])):
            for g in range(10):
                quad([a[g-1],a[g],b[g],b[g-1]],t if n!=2 else 'amber',.43 if not n else .54,.7,.65,.19)
        m.face(rows[-1],'gold',[(.54+.09*cos(m*pi/5),.4+.17*sin(m*pi/5)) for m in range(10)])
def market():
    gallery()
    for i,x in enumerate(stalls):
        canopy(x,i)
        crest(x,i)
        line_and_flags(lamps[i],lamps[i+1],i)
        stand(x,i)
    for i,x in enumerate(columns):
        bx=lamps[i]
        pillar(x,7.38,4.3,.219)
        path=[(x,7.27,4.013),(x,6.89,4.005),(bx,6.315,4.063),(bx,6.136,4.027),(bx,6.104,3.935),(bx,6.15,3.57)]
        tube(path,[.096,.074,.058,.073,.046,.038],['brass','iron','iron','brass','iron'],10,(1,0,0))
        tube([(x,7.29,3.504),(x,7.074,3.695),(bx,6.75,3.904),(bx,6.6,4.026)],.048,'iron',8,(1,0,0))
        globe(bx,6.15,3.15)
        crate(x,6.7,.479,.552,1,front='box1')
