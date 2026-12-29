# Continuous lofts in millimetres. Keep the same surface coordinates at all three resolutions.
import bmesh
include('layout')
include('inset')
from bisect import bisect_right
def lerp(x,xs,ys):
    k=max(0,min(len(xs)-2,bisect_right(xs,x)-1))
    return ys[k]+(ys[k+1]-ys[k])*(x-xs[k])/(xs[k+1]-xs[k])
def detail(world,view,master):
    return [world,view,master][level]
def polar(n,i):
    return sin(tau*i/n),-cos(tau*i/n)
class Part:
    def __init__(self,name,bone=38):
        parts.append(self)
        self.name='gun-'+name;self.bone=bone
        self.v=[];self.f=[];self.uv=[]
    def pt(self,co):
        self.v.append(tuple(co));return len(self.v)-1
    def face(self,ii,key,uv):
        x,y,w,h=charts[key]
        assert len(ii)==len(uv)
        self.f.append(ii);self.uv.extend([((x+u*w)/4096,1-(y+v*h)/4096) for u,v in uv])
    def join(self,r,s,key,u,v,ts=None,skip=()):
        n=len(r)
        ts=ts if ts is not None else [i/n for i in range(n+1)]
        for i in range(n):
            if i in skip:continue
            j=(i+1)%n
            self.face([r[i],s[i],s[j],r[j]],key,[(u,ts[i]),(v,ts[i]),(v,ts[i+1]),(u,ts[i+1])])
    def disk(self,r,key):
        self.face(r,key,[(.5+x*.5,.5+h*.5) for x,h in (polar(len(r),i) for i in range(len(r)))])
    def mesh(self):
        used=sorted(set(i for f in self.f for i in f))
        idx={v:i for i,v in enumerate(used)}
        self.v=[self.v[i] for i in used]
        self.f=[[idx[i] for i in f] for f in self.f]
        me=bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(i*.001 for i in v) for v in self.v],[],self.f)
        layer=me.uv_layers.new()
        layer.data.foreach_set('uv',np.asarray(self.uv,np.float32).ravel())
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        faults=sum(not e.is_manifold for e in bm.edges)
        assert faults==0,(self.name,faults)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='EAR_CLIP')
        for e in bm.edges:e.smooth=e.calc_face_angle(0)<1.01
        for f in bm.faces:f.smooth=True
        bm.to_mesh(me);bm.free();me.update()
        self.me=me
        return me
# Cubic Hermite refinement with a monotone tangent limiter at each radius change
def flow(a,n,step=0):
    if n<=1:return a
    p=np.array(a,float)
    d=np.diff(p,axis=0)
    v=np.vstack([d[0],np.where(d[1:]*d[:-1]>0,np.sign(d[1:])*np.minimum(np.abs(d[1:]+d[:-1])/2,2*np.minimum(abs(d[1:]),abs(d[:-1]))),0.),d[-1]])
    r=[]
    for k,delta in enumerate(d):
        m=max(n,ceil(abs(delta[0])/step)) if step else n
        for j in range(m):
            t=j/m
            r.append(tuple(p[k]+t*(t*(3-2*t)*delta+(1-t)*((1-t)*v[k]-t*v[k+1]))))
    return r+[a[-1]]
def section(rows,ids):
    return [rows[i] for i in ids] if not level else list(rows)
def arc(st,axes=(0,1)):
    return np.cumsum([0]+[sqrt(sum((a[i]-b[i])**2 for i in axes)) for a,b in zip(st,st[1:])])
def linear(st,axes=(0,1)):
    d=arc(st,axes)
    return d/d[-1]
def sweep_part(p,rows,n,key,fn,u=None,wrap=False,close=True):
    rings=[];u=linear(rows) if u is None else u
    for j,row in enumerate(rows):
        r=rings[0] if wrap and j==len(rows)-1 else [p.pt(fn(row,*polar(n,i))) for i in range(n)]
        if j:p.join(rings[-1],r,key,u[j-1],u[j])
        rings.append(r)
    if not wrap and close:
        p.disk(rings[0],key+'1');p.disk(rings[-1],key+'2')
    return rings
profile=[(0,2),(12,2),(17.4,2.75),(20.6,6.2),(21,15),(21,32),(21,42),(21,53),(21,63),(19,68),(14,72),(8,74),(0,74)]
profile+=[(-x,z) for x,z in profile[1:-1][::-1]]
profile.append(profile[0])
perim=linear(profile)
# North and south deck, cheek and squareness of the stock. The two raised rolls compress the cover.
wood=[
 (-320,-116,9,17,.12),(-319.2,-118.9,12,19.6,.17),(-317,-121,14,21.7,.21),
 (-313,-122,15,23,.23),(-301,-118.5,16,23.25,.25),(-298,-117.5,16,23,.26),
 (-296.8,-116.2,14.85,21.65,.27),(-295.6,-116.8,15.8,22.4,.27),(-294,-116,16,22,.27),
 (-275,-110.1,17.4,21.95,.30),(-256,-104,19,21.8,.31),(-251,-102.3,19.2,21.85,.31),
 (-249.8,-103.6,21.7,24,.32),(-247,-104.3,22.6,25.25,.33),(-244,-103.6,22.65,25.45,.33),
 (-242,-101.8,21.8,24.4,.33),(-239,-101.6,22,24.8,.34),(-227,-98,23,25,.34),
 (-202,-90,24.5,24.9,.37),(-177,-82.6,26.3,24.45,.39),(-151,-74,28.5,23.8,.39),
 (-142,-71.1,28.6,23.35,.37),(-140,-69.9,28.2,22.9,.36),(-138,-70.6,29.4,23.6,.36),
 (-135,-69.9,29.9,23.9,.36),(-132,-68.5,29.2,23.3,.35),(-130,-65.2,26.3,20.35,.31),
 (-119,-62,26,19.6,.23),(-106,-60,27,19,.12),(-94,-61,25.5,18.5,.07),
 (-85,-63.4,21.6,18.4,.08),(-78,-64,18.6,18.5,.1),(-72,-63.5,17.2,18.85,.12),
 (-67,-60.4,16.9,19.15,.13),(-62,-52.5,17.1,19.6,.14),(-55,-39,19,20,.18),
 (-44,-23,24,20,.25),(-32,-12,31,19.2,.34),(-17,-4,41,18.7,.48),(-1,1,51,19.3,.65),
 (8.5,2,56.7,19.95,.81),(11,2.2,57.7,19.88,.83),(12,2.9,57.5,19.5,.85)]
receiver=[(13,2.6,58.7,20.55,.89),(14.5,2,60,21,.91),(19,2,62.5,21,.94),(27,2,66.8,21,.98),
 (38,2,70,21,1),(49,2,72.1,21,1),(57,2,73,21,1),(70,2,73.9,21,1)]
ports=[76,92,111,114.6,116,117.5,120,124,157,196,200,202.5,204,205.4,212,216,219.3,221,222]
bodyY=[-320,-130,-90,-50,12,222]
bodyU=[0,1170,1450,1860,2320,4064]
def bu(x):return lerp(x,bodyY,bodyU)/4064
def stock(w):
    p=Part('action')
    m=detail(1,2,5);n=24*m
    rows=section(wood,[0,2,3,5,6,8,11,13,14,15,16,19,21,22,23,24,26,28,29,31,32,33,34,35,36,37,38,39,41,42])
    rows+=section(receiver,[1,4,6])
    if w:ys=[76,92,114.6,116,120,157,200,204,205.4,216,219.3,222]
    else:ys=ports
    rows+=[(y,2+max(y-219.3,0)**2*.15,74-max(y-219.3,0)**2*.15,21-max(y-219.3,0)**2*.15,1) for y in ys]
    if level==2:rows=flow(rows,2,4.8)
    # smooth the section while retaining the flat of the housing
    pr=flow(profile,m)
    cross=[]
    for i,(x,z) in enumerate(pr[:-1]):
        t=i/m
        if t<1 or t>23:z=2
        if 4<=t<=8:x=21
        if 16<=t<=20:x=-21
        if 11<=t<=13:z=74
        cross.append((x,z))
    ts=[lerp(i/m,list(range(25)),perim) for i in range(n+1)]
    skip=list(range(m))+list(range(23*m,24*m))+list(range(6*m,8*m))
    side=[];links=[];lip=detail(0,1,1)
    for k,(y,lo,hi,rad,flat) in enumerate(rows):
        r=[];uv=[]
        for i,(x,z) in enumerate(cross):
            a0,b0=polar(n,i)
            xx=rad*(a0*(1-flat)+x/21*flat)
            zz=lo+(hi-lo)*((b0+1)*.5*(1-flat)+(z-2)/72*flat)
            yy=y
            if y<-255:yy+=(-y-255)/65*6*(zz-lo)/(hi-lo)
            if -251<y<-130:
                t=tau*i/n
                fold=sin(1.6*t+y*.138+1.7*cos(t*3))*.36+.19*sin(6*t-.22*y)+.18*cos(11*t+.028*y)
                if level==2:fold+=.12*sin(.91*y+4*sin(t*4))
                xx+=a0*fold-.79*tanh(xx/7.0);zz+=b0*fold
                yy+=sin(t*2+.91)+.4*sin(t*4-1.6)+(-y-130)*.008*b0
            if y>30 and abs(x)<10 and z>72:
                zz+=.28*min(1,(y-30)/28)*max(0,1-abs(x)/8)
            # Eased external returns at the two access openings
            j=i/m
            s=min(j,24-j);h=min(abs(j-7),s)
            if h<=1.00001 and (116<=y<=204):
                d=min(y-116,204-y)
                yy+=max(0,1-d/5)*(3.35*h**4)*(1 if y<160 else -1)
                if lip:
                    roll=max(max(0,1-d/1.45),h**8)
                    if s<=1:zz+=roll*.76
                    else:xx-=roll*.76
            r.append(p.pt((xx,yy,zz)))
            uv.append((bu(y),ts[i]))
        uv.append((bu(y),1))
        if k:
            for i in range(n):
                if not w and 49<y<=205.4 and 16*m<=i<19*m:continue
                if 116<y<=204 and i in skip:continue
                j=(i+1)%n
                p.face([last[i],r[i],r[j],last[j]],'body',[old[i],uv[i],uv[i+1],old[i+1]])
        else:p.face(r,'butt',[(.5+p.v[v][0]/34,(p.v[v][2]+116)/125) for v in r])
        if 49<=y<=205.4:side.append(r)
        if 116<=y<=204:links.append((y,r))
        last=r;old=uv
    if not w:pocket(p,side,m,ts)
    # One internal wall, from the back of the bolt path through both radiused mouths.
    def channel(y,ring=None):
        side=[];bottom=[]
        for j in range(2*m+1):
            side.append(ring[6*m+j] if ring else p.pt((18,y,42+21*j/(2*m))))
            bottom.append(ring[(23*m+j)%n] if ring else p.pt((-12+12*j/m,y,10)))
        def point(x,z):return p.pt((x,y,z))
        return side+[point(16,65),point(-14,65),point(-14,12)]+bottom+[point(12,34),point(16,40)]
    skip=list(range(2*m))+list(range(2*m+4,4*m+4))
    inside=channel(37)
    def endwall(r,key):
        # Flatten ends in the section plane
        p.face(r,key,[((p.v[v][0]+14)/35,(p.v[v][2]-2)/63) for v in r])
    endwall(inside,'well1')
    prev=0.
    for k,(y,rr) in enumerate(links):
        wall=channel(y,rr)
        p.join(inside,wall,'well',prev,(y-37)/167,skip=skip if k else ())
        inside=wall;prev=(y-37)/167
    endwall(inside,'well2')
    barrel(p,r)
barY=[222.4,245,416,620,675,678,678.3]
barS=[0,169,1284,2298,2601,2623,2656]
def barrel(p,outer):
    n=detail(24,40,112)
    st=[(222.4,15.4),(223.5,15.9),(225,16),(232.1,16),(233.25,15.3),(234.3,15.23),(235.35,15.55),(239,15.15),(242,14.65),(249,14.35),(276,13.76),(310,13.4),(416,13.02),(540,12.97),(618,13),(643,13),(672,13),(676.65,13),(678,11.97),(678,10.05),(677.4,9.24)]
    st=section(st,[0,3,4,8,11,13,17,18,19,20])
    fn=lambda row,x,h:(x*row[1],row[0],56+h*row[1])
    if level==2:st=flow(st,3,8)
    # Account for the turned muzzle face sharing one axial position.
    uv=[lerp(min(y,676.65),barY,barS) if y<676.65 and i<len(st)-3 else 2613.1+(13-r)*11.4 for i,(y,r) in enumerate(st)]
    uv=np.array(uv)/2656
    br=sweep_part(p,st,n,'barrel',fn,uv,close=False)
    last=br[-1]
    for y,r,t0,t1 in [(673,9.12,0,.10),(628,9,.10,1)]:
        ring=[p.pt(fn((y,r),*polar(n,i))) for i in range(n)]
        p.join(last,ring,'bore',t0,t1);last=ring
    p.disk(last,'boreend')
    # Stitch two unequal loops on the receiver nose using a polar zipper.
    def angle(i):
        x,_,z=p.v[i];return atan2(x,56-z)%tau
    out=sorted(outer,key=angle);inn=br[0]
    i=j=0
    while i<len(out) or j<n:
        tri=[out[i%len(out)],inn[j%n]]
        if i<len(out) and (j==n or (angle(out[(i+1)%len(out)]) if i+1<len(out) else tau)<=tau*(j+1)/n):
            i+=1;tri.append(out[i%len(out)])
        else:j+=1;tri.append(inn[j%n])
        p.face(tri,'face',[(.5+p.v[v][0]/40,(p.v[v][2]-2)/72) for v in tri])
grooves=list(range(318,469,13))
pumpPath=[(300,12.65),(300,16),(300.6,19),(302.8,21.6),(305.4,22.9),(309.8,23.65),(313.7,23.77)]
for y in grooves:
    pumpPath.extend([(y-3.4,23.68),(y-2,23.19),(y-1.16,21.48),(y,20.9),(y+1.16,21.48),(y+2,23.19),(y+3.4,23.68),(y+6.5,23.81)])
pumpPath.extend([(474,23.77),(478,23.5),(483.5,22.55),(486.3,20.66),(487.5,18.55),(488,15.25),(488,12.65)])
pumpArc=linear(pumpPath)
tubePath=[(222.6,11.82),(224,12),(230,12),(233,11.83),(235,11.4),(240,11.3),(310,11.3),(470,11.3),(551,11.3),(587,11.3),(598,11.3),
(601,11.1),(602.1,10.9),(603.1,12.1),(604.2,12.65),(608,12.65),(609.3,11.96),(610.5,12.62),(626,12.62),(627.5,12),(628.75,12.6),(633,12.6),(634.8,12.18),(636,10.42),(636,8.7),(635.25,7.92),(635.25,3.95)]
tubeArc=linear(tubePath)
def plumbing(w):
    p=Part('tube',40)
    def tub(row,x,h):
        y,r=row[:2]
        if 610<=y<=626:r+=.22*cos(20*atan2(x,h))
        return (r*x,y,24+h*r)
    ix=[0,4,10,13,15,16,17,18,19,20,21,23,26] if w else list(range(len(tubePath)))
    rows=[(*tubePath[i],tubeArc[i]) for i in ix]
    if level==2:rows=flow(rows,3,7)
    sweep_part(p,rows,detail(20,40,120),'tube',tub,[r[-1] for r in rows])
    p=Part('pump',39)
    def walnut(row,x,h):
        y,r=row[:2];f=min(1,max(0,(r-12.65)/8.2))
        return (x*r*(1+.018*f*h),y,24-4*f+h*r*(1+(.028 if h<0 else -.157)*f))
    ix=list(range(len(pumpPath)))
    if w:ix=[0,3,5]+[7+8*j+i for j in range(len(grooves)) for i in (1,3,5)]+[104,106,109]
    rows=[(*pumpPath[i],pumpArc[i]) for i in ix]
    if level==2:rows=flow(rows,4)
    n=detail(20,32,84)
    rs=sweep_part(p,rows,n,'pump',walnut,[r[-1] for r in rows],close=False)
    p.join(rs[-1],rs[0],'pumpin',1,0)
    # saddle between tube and barrel, fitted to the tube all the way round
    p=Part('clamp')
    st=[(558,11.62),(558,13.25),(559.45,14.61),(561,15.1),(563,15.05),(564.2,14.68),(574,14.68),(575.3,15.05),(577,15.02),(578.8,14.58),(580,13.14),(580,11.62),(558,11.62)]
    def saddle(row,x,h):
        y,r=row[:2]
        return (x*r,y,24+r*h+max(0,h)**2*min(3.7,(r-11.62)*1.16))
    st=[(*row,t) for row,t in zip(st,linear(st))]
    st=section(st,[0,2,8,10,11,12])
    sweep_part(p,st,detail(16,32,92),'clamp',lambda r,x,h:saddle(r[:2],x,h),[r[-1] for r in st],wrap=True)
def shells(w):
    from mathutils.bvhtree import BVHTree
    cuff=BVHTree.FromPolygons(parts[0].v,parts[0].f)
    # Extend the return of each carved fabric sleeve to follow the actual cheek.
    def return_fold(ax,ay,az,x,y):
        if x<-.42 and 20<y<42:
            contact=cuff.ray_cast(V((60,ay,az)),V((-1,0,0)),55)[0]
            if contact is not None:
                fall=min(1.,(-x-.42)*2.5,(y-20)/1.73,(42-y)/1.57)
                ax+=(contact.x+(1.26 if w else .325)-ax)*fall
        return ax,ay,az
    for j in range(4 if w else 5):
        p=Part('round' if j==4 else 'reserve-'+str(j+1),41 if j==4 else 38)
        # The web loop continues across the obscured part of each brass and paper shell.
        steps=[(0,9.9),(.64,10.74),(1.55,10.89),(2.65,10.88),(3.55,10.1),(4.55,9.86),(16.95,9.92),(18.6,10),(19.43,9.66),(20,9.59)]
        if j!=4:steps.extend([(20.55,10.48),(21.85,11.05),(24,11.09),(28,10.88),(37,10.8),(40.45,11.10),(41.5,10.91),(42.32,9.62)])
        steps.extend([(56,9.6),(60.5,9.66),(62,9.57),(63.3,9.18),(64,8.26),(63.95,7.5),(63.27,6.8)])
        d=linear(steps)
        steps=[(*r,t) for r,t in zip(steps,d)]
        steps=section(steps,[0,2,4,7,9,11,15,17,19,22,24])
        if level==2:steps=flow(steps,3,3)
        def case(row,x,h):
            y,r=row[:2]
            if j==4:return (x*r,y,h*r)
            f=max(0,1-abs(y-31)/13)
            # Restrained web folds on the high sculpt and sloped line along the cheek
            if level==2:r+=.16*f*cos(y*1.68+sin(7*x))
            dx=max(0,-x)**3*.44*f
            return return_fold(35.81+x*r-dx-.21*j,-224+j*23-h*r,-56+j*3+y,x,y)
        rs=sweep_part(p,steps,detail(12,20,64),'case%d'%j,case,[r[-1] for r in steps],close=False)
        p.disk(rs[0],'primer%d'%j);p.disk(rs[-1],'crimp%d'%j)
def bent(p,curve,n,key):
    profile=[(0,-1),(.71,-1),(.92,-.82),(1,-.35),(1,0),(1,.35),(.92,.82),(.71,1),(0,1),(-.71,1),(-.92,.82),(-1,.35),(-1,0),(-1,-.35),(-.92,-.82),(-.71,-1)]
    u=linear(curve)
    for k,(y,h,r,t) in enumerate(curve):
        a=curve[max(0,k-1)];b=curve[min(len(curve)-1,k+1)]
        f=atan2(b[1]-a[1],b[0]-a[0]);ring=[]
        if y<70 and h>-10:f=-pi/2
        if y>88 and h>-14:f=pi/2
        for i in range(n):
            if n<=16:x,c=profile[16*i//n]
            else:
                x,c=polar(n,i)
                x=copysign(abs(x)**.52,x);c=copysign(abs(c)**.67,c)
            ring.append(p.pt((r*x,y-sin(f)*c*t,h+cos(f)*c*t)))
        if k:p.join(last,ring,key,u[k-1],u[k])
        else:p.disk(ring,key+'1')
        last=ring
    p.disk(last,key+'2')
def iron(p,profile,st,key,fn):
    h=linear(profile+[profile[0]])
    for k,(y,a0,u) in enumerate(st):
        r=[p.pt(fn(x,z,y,a0)) for x,z in profile]
        if k:p.join(q,r,key,last,u,h)
        q=r;last=u
        if not k or k==len(st)-1:
            uv=[(x/36+.5,(z-69)/14) if key=='leaf' else (x/11+.5,(z-68)/17) for x,z in profile]
            p.face(r,key+('1' if not k else '2'),uv)
def mechanisms(w):
    c=[(19,1.86,9.55,5.6),(19.3,.36,9.16,5),(20.4,-1.5,8.91,4.1),(22.4,-4,8.16,3.35),
       (25.9,-15,7.75,2.64),(28.15,-20,7.59,2.59),(31,-24,7.5,2.5),(39,-29,7.3,2.46),(49,-31,7.26,2.33),
       (60,-31.31,7.26,2.32),(70,-31,7.3,2.4),(79,-29,7.3,2.5),(87,-23,7.5,2.5),(94,-10,8,3),(99,-4,8.25,3.84),
       (104,-1,9,5.3),(106,.51,9.5,6.2),(106.4,1.88,9.8,6.3)]
    bent(Part('bow'),flow(section(c,[0,3,4,6,7,8,10,11,12,13,15,17]),detail(1,2,6)),detail(8,16,48),'bow')
    c=[(54,1.75,4.78,4.14),(53.78,.15,4.57,3.95),(51,-2,4,3.5),(48,-7,4,3),(47,-13,4,2.65),(47.6,-17,4,2.48),(50,-20.75,4,2.1),(53.45,-22.66,3.45,1.85),(54.8,-23,2.6,1.38)]
    bent(Part('trigger',42),flow(section(c,[0,2,3,4,6,8]),detail(1,2,6)),detail(8,16,48),'trigger')
    p=Part('bolt',45)
    rows=[(118,3.4,7),(118.9,4.4,8.5),(121,4.9,9.48),(125,5,9.85),(172,5,9.85),(175.55,4.9,9.7),(176.25,4.6,9.3),(177.2,4.94,9.74),(179,5,9.84),(198,5,9.85),(201.5,4.8,9.45),(203,4,8)]
    def bolt(row,x,h):
        y,r,hh=row
        return (12.24+r*copysign(abs(x)**.68,x),y,52.7+h*hh)
    sweep_part(p,flow(section(rows,[0,2,9,11]),detail(1,1,4),3),detail(10,20,52),'bolt',bolt)
    p=Part('carrier',44)
    rows=[(122,7,1.2),(123,8.7,1.85),(126,10,2.36),(131,10.53,2.6),(177,10.53,2.6),(192,10.1,2.57),(196,9,2.16),(198,7.6,1.38)]
    sweep_part(p,flow(section(rows,[0,3,5,7]),detail(1,1,5),4),detail(8,16,40),'carrier',lambda row,x,h:(x*row[1],row[0],7+row[2]*h+.87*x*x))
    p=Part('blade')
    blade=[(-5.5,69.2),(-5.5,72),(-4.6,73.5),(-2.82,76),(-2.82,83.9),(-1.93,85),(1.93,85),(2.82,83.9),(2.82,76),(4.6,73.5),(5.5,72),(5.5,69.2),(3.3,69.3),(0,69.43),(-3.3,69.3)]
    st=[(640,.14,0),(642,.19,.058),(650,.25,.3),(655,.34,.45),(659,.52,.59),(662,.96,.76),(663,1,.81),(671.7,1,.97),(673,.935,1)]
    iron(p,section(blade,[0,3,5,6,8,11]),section(st,[0,3,4,6,8]),'blade',lambda x,z,y,a:(x,y,69.22+(z-69.22)*a))
    p=Part('leaf')
    shape=[(-18,71.05),(-18,75.3),(-17.5,76.55),(-14.65,82.1),(-13.35,83),(-6.35,83),(-5.32,82.15),(-4.03,78.1),(-3.12,77),(3.12,77),(4.03,78.1),(5.32,82.15),(6.35,83),(13.35,83),(14.65,82.1),(17.5,76.55),(18,75.3),(18,71.05),(14,72.78),(8,74.28),(0,74.51),(-8,74.28),(-14,72.78)]
    def notch(x,z,y,k):
        if z<74.8:
            dz=-max(0,75-y)*.039+(.31 if w else .04)
            return x,y,z+dz
        return (x*(1-.032*k),y+.34*(z-75),z-k)
    st=[(55,1.4,0),(56,.44,.052),(57,0,.088),(60,0,.214),(72,0,.702),(76,0,.87),(78,.22,.956),(79,1,1)]
    iron(p,shape,section(st,[0,2,6,7]),'leaf',notch)
def build(lod):
    global parts,level
    parts=[];level=lod
    w=not lod
    stock(w);plumbing(w);shells(w);mechanisms(w)
    print(('world','view','high')[lod],[(p.name,len(p.mesh().polygons)) for p in parts])
    print('total',sum(len(p.me.polygons) for p in parts),flush=True)
    return parts
