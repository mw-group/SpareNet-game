from layout import *
import bpy,mathutils
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import os
# uv input coordinates below use a lower-left origin relative to the swatch
class Surface:
    def __init__(self):
        self.vert=[];self.vi={};self.polys=[];self.uv=[]
    def add(self,pts,tile,uv):
        x,y,w,h=tiles[tile]
        ids=[];st=[]
        for p,(u,v) in zip(pts,uv):
            p=tuple(round(a,5) for a in p)
            if p not in self.vi:
                self.vi[p]=len(self.vert);self.vert.append(p)
            if self.vi[p] not in ids:
                ids.append(self.vi[p])
                st.append(((x+8.5+(w-17)*u)/2048,1-(y+8.5+(h-17)*(1-v))/2048))
        if len(ids)>=3:
            self.polys.append(ids);self.uv.extend(st)
    def count(self):return sum(len(p)-2 for p in self.polys)
    def build(self,name,data,mat,tex):
        me=bpy.data.meshes.new(data)
        me.from_pydata(self.vert,[],self.polys)
        me.update()
        assert not me.validate(verbose=True)
        uv=me.uv_layers.new(name='UVMap')
        uv.uv.foreach_set('vector',[v for p in self.uv for v in p])
        ob=bpy.data.objects.new(name,me)
        bpy.context.collection.objects.link(ob)
        mt=bpy.data.materials.new(name=mat)
        mt.use_nodes=True
        nd=mt.node_tree.nodes.new('ShaderNodeTexImage')
        nd.image=tex
        mt.node_tree.nodes.active=nd
        bs=mt.node_tree.nodes.get('Principled BSDF')
        mt.node_tree.links.new(nd.outputs['Color'],bs.inputs['Base Color'])
        me.materials.append(mt)
        print(name,len(me.vertices),'vertices',self.count(),'triangles')
        return ob
solid=Surface();shine=Surface()
holes=[]
def hole(path):
    holes.append(path)
def ring(n,x,y,z,w,h=None,a=0,warp=None):
    h=w if h==None else h
    pts=[]
    for k in range(n):
        r=a+TAU*k/n
        s,t=warp(r,k) if warp else (1,0)
        pts.append((x+w*s*cos(r),y+h*s*sin(r),z+t))
    return pts
def square(x,y,z,w,h=None,b=None):
    h=h if h!=None else w
    corners=[(-w,-h),(w,-h),(w,h),(-w,h)]
    if b:
        corners=[(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),(-w+b,h),(-w,h-b),(-w,-h+b)]
    return [(x+i,y+j,z) for i,j in corners]
def belt(p,q,tex,a,b,reps=1,mesh=solid,span=(0,1)):
    n=len(p)
    for k in range(n):
        u=(k*reps%n)/n;v=u+reps/n
        if v>1.00001:
            raise ValueError('Invalid repeats')
        u,v=[span[0]+i*(span[1]-span[0]) for i in (u,v)]
        j=(k+1)%n
        mesh.add([p[k],p[j],q[j],q[k]],tex,[(u,a),(v,a),(v,b),(u,b)])
def bands(tex,rs,vs,reps=1):
    for k in range(len(rs)-1):belt(rs[k],rs[k+1],tex,vs[k],vs[k+1],reps)
def peakcap(p,top,tex,v0,v1,flip=False):
    n=len(p)
    for i in range(n):
        q=[p[i],p[(i+1)%n],top]
        st=[(i/n,v0),((i+1)/n,v0),((i+.5)/n,v1)]
        solid.add(q[::-1] if flip else q,tex,st[::-1] if flip else st)
def count(tag):print(tag,solid.count()+shine.count())
def rock(x,y,w,d,h,s,seed,side=False):
    rng=random.Random(seed)
    n=12 if side else 10
    angle=rng.uniform(-.34,.34)
    foot=[rng.uniform(.92,1.045) for i in range(n)]
    lumps=[rng.uniform(-1,1) for i in range(n)]
    slope=rng.random()*6+seed*.26
    rings=[]
    for j,(r,t,b) in enumerate([(.827,0,0),(1,.26,.055),(.953,.55,.073),(.81,.675,.076),(.916,.763,.089),(.741,.914,.054)]):
        pts=[]
        for k in range(n):
            a=angle+k*TAU/n
            bump=lumps[k]*.65+sin(a*2+slope)*.52+.23*cos(a*3)
            rr=r*(foot[k]+.037*sin(a+j*.75))
            u,v=cos(a)*rr,sin(a)*rr
            px=s*(x+w*(u+.069*t*sin(slope)));py=s*(y+d*(v+.076*t*cos(slope)))
            z0=.06 if side else 0
            pts.append((px,py,z0+(h-z0)*(t+b*bump)))
        rings.append(pts)
    hole(rings[0])
    bands('rocks',rings[:4],[.0,.163,.348,.51])
    bands('rocks',rings[3:],[.54,.641,.819])
    peakcap(rings[-1],(s*x,s*y,h),'rocks',.819,.99)
for s in (-1,1):
    for j,rec in enumerate(end):rock(*rec,s,143+j)
    for j,rec in enumerate(garden):rock(*rec,s,34+j,True)
count('stones')
def ground():
    contour=[(-5.8,-8),(-3.3,-8),(-3.3,-8.4),(3.3,-8.4),(3.3,-8),(5.8,-8),(5.8,8),(3.3,8),(3.3,8.4),(-3.3,8.4),(-3.3,8),(-5.8,8)]
    pts=[];links=[];polys=[];heights={}
    def add(line,loop=False):
        at=len(pts);n=len(line)
        if loop:polys.append(list(range(at,at+n)))
        else:links.extend([(i,i+1) for i in range(at,at+n-1)])
        pts.extend([Vector([round(x,5) for x in p[:2]]) for p in line])
        for p in line:
            if len(p)==3:heights[tuple(round(a,5) for a in p[:2])]=p[2]
    add(contour,True)
    for h in holes:add(h,True)
    for s in (1,-1):
        add([(s*2.6,8),(s*2.6,5.4)])
        add([(-2.6,5.4*s),(2.6,5.4*s)])
        add([(s*2.6,-8),(s*2.6,-5.4)])
        line=[];peak=[];flat=[]
        for k in range(73):
            y=(k-36)*.15;x=edge(y);f=max(0,min(1,(4.93-abs(y))*3.55))
            line.append((s*x,s*y,0))
            if f>.28:
                peak.append((s*(x+.147),s*y,.06+f*(.087+.026*sin(4.4*y)+.015*cos(8.4*y))))
                flat.append((s*(2.705+.037*cos(3.7*y)),s*y,.06))
        add(line);add(peak);add(flat)
        add([(s*2.74,s*-7.91,.048),(s*5.59,s*-7.91,.058),(s*5.70,s*-7.8,.06),(s*5.70,s*7.82,.06),(s*5.58,s*7.91,.052),(s*2.72,s*7.91,.046)])
    v,e,f,orig,_,of=delaunay_2d_cdt(pts,links,polys,0,.000005)
    def p3(p):
        x,y=p;key=(round(x,5),round(y,5))
        if key in heights:z=heights[key]
        elif abs(y)>8.001:z=-.01
        elif abs(y)>=7.999 or abs(x)>5.799:z=.007 if abs(x)>3.31 else -.003
        elif abs(y)>5.399 and abs(x)<=2.6001:z=0 if abs(y)<5.401 else -.003
        else:z=.06
        return (x,y,z)
    # Edges split by the deck/pool line must still sit flush with the stone sole.
    def get(p):
        x,y,z=p3(p)
        if ((abs(y)>4.99 and abs(y)<5.39 and abs(x)<2.6) or abs(abs(y)-5.4)<.00001 or abs(abs(x)-2.6)<.00001) and abs(y)<6.05 and abs(y)>4.99:z=0
        return x,y,z
    for face,orig in zip(f,of):
        if len(orig)!=1 or orig[0]!=0:continue
        xyz=[get(v[i]) for i in face]
        x,y=[sum(a)/3 for a in list(zip(*xyz))[:2]]
        if abs(y)>8.0001 or abs(y)>5.39999 and abs(x)<2.600001:
            s=1 if y>0 else -1
            solid.add(xyz,'water',[(.5+s*i/6.6,(s*j-5.4)/3) for i,j,_ in xyz])
        elif abs(y)<5.4 and abs(x)<edge(y if x>0 else -y)+.00001:
            solid.add(xyz,'deck',[(i/5.2+.5,j/10.8+.5) for i,j,_ in xyz])
        else:
            s=1 if x>0 else -1
            solid.add(xyz,'bank',[((s*i-2.25)/3.55,.5+s*j/16) for i,j,_ in xyz])
    # Split the stone rings exactly where the deck, bank and bath meet.
    cuts=[p for p in solid.vert if abs(p[2])<.00001 and abs(p[1])>5.0]
    at=0;rebuilt=[];st=[]
    for face in solid.polys:
        paths=[];uvs=[]
        for idx,vi in enumerate(face):
            paths.append(vi);uvs.append(solid.uv[at+idx])
            w=face[(idx+1)%len(face)]
            a,b=solid.vert[vi],solid.vert[w]
            if abs(a[2])>.000001 or abs(b[2])>.000001 or abs(a[1])<4.98 or abs(b[1])<4.98 or len(face)!=4:continue
            ab=Vector(b)-Vector(a)
            for q in cuts:
                if q in (a,b):continue
                t=(Vector(q)-Vector(a)).dot(ab)/ab.length_squared
                if 0<t<1 and (Vector(a)+ab*t-Vector(q)).length<.000025:
                    paths.append(solid.vi[q])
                    uvs.append(tuple(Vector(solid.uv[at+idx]).lerp(Vector(solid.uv[at+(idx+1)%len(face)]),t)))
        at+=len(face)
        if len(paths)==5:
            for elem in [(4,0,1),(4,1,3),(1,2,3)]:
                rebuilt.append([paths[k] for k in elem]);st.extend(uvs[k] for k in elem)
        else:rebuilt.append(paths);st.extend(uvs)
    solid.polys=rebuilt;solid.uv=st
    for i,j in zip(contour,contour[1:]+contour[:1]):
        a=get(i);b=get(j)
        if max(abs(i[1]),abs(j[1]))>8:
            solid.add([(*i,-.10),(*j,-.10),b,a],'water',[(.1,.013),(.92,.013),(.92,.098),(.1,.098)])
        else:
            solid.add([(*i,-.10),(*j,-.10),b,a],'drift',[(0,0),(1,0),(1,.43),(0,.43)])
# Japanese cloud pines. A swept root collar and trunk with laterals grown
# directly from openings in the stem, ending at pendant fans of needles.
def pine(x,y,sc,s):
    big=y>0
    theta=(-.31 if big else .31)+(pi if s<0 else 0)
    def pt(a,b,h):
        return (s*x+sc*(a*cos(theta)-b*sin(theta)),s*y+sc*(a*sin(theta)+b*cos(theta)),.06+(2.928 if big else 2.43)*h/2.988)
    n=10
    stem=[]
    for j,(dx,dy,z,r) in enumerate([(0,0,0,.313),(.04,-.025,.154,.222),(.132,-.025,.436,.202),(.049,0,.676,.193),(-.056,0,.911,.153),(-.022,.023,1.23,.147),(.049,.02,1.495,.133),(-.041,.016,1.687,.129),(-.199,.055,1.961,.125),(-.257,.031,2.201,.093),(-.194,.01,2.55,.077)]):
        stem.append([])
        for k in range(n):
            a=k*TAU/n-.33
            b=r*(1+(.27 if j==0 else (.18 if j==1 else .08))*cos(5*a+1.2+.32*j))
            stem[-1].append(pt(dx+b*cos(a),dy+b*sin(a),z))
    hole(stem[0])
    forks=[(3,4,(-.474,-.126,.98),(-.742,-.224,1.218)),(4,1,(.127,.436,1.186),(.212,.667,1.397)),(6,9,(.302,-.111,1.722),(.525,-.242,1.918))]
    for j,(p,q) in enumerate(zip(stem,stem[1:])):
        for k in range(n):
            if any(j==row and k in [idx,(idx+1)%n] for row,idx,_,_ in forks):continue
            h=(k+1)%n
            u=k/n;v=(k+1)/n
            a=[0,.1,.22,.336,.45,.56,.66,.76,.824,.91,.99]
            solid.add([p[k],p[h],q[h],q[k]],'bark',[(u,a[j]),(v,a[j]),(v,a[j+1]),(u,a[j+1])])
    tips=[]
    for j,k,mid,endpt in forks:
        p,q=stem[j:j+2]
        path=[p[k],p[(k+1)%n],p[(k+2)%n],q[(k+2)%n],q[(k+1)%n],q[k]]
        axis=(Vector(pt(*endpt))-sum(map(Vector,path),Vector())/6).normalized()
        side=Vector((0,0,1)).cross(axis).normalized()
        up=axis.cross(side)
        def twig(center,w):
            return [tuple(Vector(pt(*center))+w*sc*(cos(TAU*i/6-5*pi/6)*side+sin(TAU*i/6-5*pi/6)*up)) for i in range(6)]
        phi=atan2(axis.y,axis.x)-pi/3-theta
        tip=[pt(endpt[0]+.059*cos(phi+TAU*i/6),endpt[1]+.059*sin(phi+TAU*i/6),endpt[2]) for i in range(6)]
        bands('bark',[path,twig(mid,.088 if j<6 else .065),tip],[.31,.54,.85])
        tips.append(tip)
    tips.append(stem[-1])
    def pad(dx,dy,z,w,h,th,seed):
        # Outward-facing lobes have a longer fringe and a cuff of snow
        n=14 if seed in [4,14] else 16
        rng=random.Random(seed)
        phase=seed*.78
        rr=[rng.uniform(-1,1) for i in range(n)]
        bank=[]
        for j,(r,t) in enumerate([(.998,.041),(.938,.213),(.714,.51),(.791,.603),(.708,.789),(.452,.946)]):
            piece=[]
            for k in range(n):
                a=TAU*k/n+.17*seed
                b=(cos(5*a+phase)*.60+rr[k]*.38+.32*cos(3*a))
                m=r*(1+(.142 if j<2 else .096)*b+.039*cos(a*2))
                v=t-.08*b+.064*sin(2*a+phase)+.045*cos(a)
                if j==5:v=t-.03*b+.025*cos(a)
                if seed==4 and big and j<3:v=[.176,.303,.532][j]+.33*(v-t)
                piece.append(pt(dx+w*cos(a)*m,dy+h*sin(a)*m,z+th*v))
            bank.append(piece)
        # Stitch each branch directly to the underside without internal faces.
        tip=tips.pop(0)
        p=bank[0]
        center=sum(map(Vector,tip),Vector())/len(tip)
        ray=Vector(tip[0])-center
        j=round((atan2(ray.y,ray.x)-theta-.17*seed)*n/TAU)%n
        ni,nt=len(p),len(tip)
        a=b=0
        while a<ni or b<nt:
            v=[p[(a+j)%ni],tip[b%nt]]
            if (a+.5)*nt < (b+.5)*ni:
                a+=1;v.append(p[(a+j)%ni])
                solid.add(v,'needles',[((a-1)/ni,.086),((a-.5)/ni,.001),(a/ni,.086)])
            else:
                b+=1;v.append(tip[b%nt])
                solid.add(v,'needles',[((b-.5)/nt,.086),((b-1)/nt,.001),(b/nt,.001)])
        bands('needles',bank[:3],[.086,.244,.508],2)
        bands('needles',bank[2:],[.545,.638,.774,.883])
        peakcap(bank[-1],pt(dx-.045,dy,z+th),'needles',.883,1)
    pad(-.767,-.252,1.073,.526,.715,.776,6 if big else 16)
    pad(.218,.722,1.268,.554,.508,.623,14)
    pad(.539,-.247,1.805,.559,.656,.526,4)
    pad(-.194,.01,2.443,.786,.696,.545,21 if big else 10)
for s in [1,-1]:
    for t in tree:pine(*t,s)
count('pines')
def fence(s):
    ends=[]
    for k in range(26):
        y=-5+.4*k
        a=.088
        # Rails seat tangentially on the culms
        p=ring(6,4.70*s,y,.06,a,a*1.15,pi if s>0 else 0)
        q=[(i,j,1.706) for i,j,z in p]
        hole(p);belt(p,q,'culm'+str(k%3),0,1)
        ends.append(q)
    for z in [.50,1.35]:
        rings=[]
        for k in range(14):
            y=-5.2+k*.8
            q=[(s*(4.7-.088-.0451)+.052*sin(i*TAU/6),y,z+.052*cos(i*TAU/6)) for i in range(6)]
            rings.append(q)
        for p,q in zip(rings,rings[1:]):
            for k in range(6):
                t=(k+1)%6
                solid.add([p[k],p[t],q[t],q[k]],'cross',[(0,k/6),(0,(k+1)/6),(1,(k+1)/6),(1,k/6)])
        for q in [rings[0][::-1],rings[-1]]:
            solid.add(q,'cross',[(.25+.05*sin(i*TAU/6),.47+.21*cos(i*TAU/6)) for i in range(6)])
    # deep snow on the top timber. Rounded cornice, deep scalloped lower lip.
    ys=[-5.3]+[-5.22+i*.522 for i in range(21)]+[5.3]
    last=None;left=[];right=[]
    for i,y in enumerate(ys):
        r=.63 if abs(y)>5.25 else 1
        top=1.86+.021*cos(y*5)+.013*sin(y*2.7)-.059*(1-r)
        base=1.706
        row=[(s*4.7+r*x,y,z) for x,z in [(-.116,base),(-.153,base+.063+.017*sin(y*6)),(-.117,top-.017),(.048,top),(.147,top-.045+.016*cos(y*7)),(.124,base)]]
        v=[.064,.393,.841,.985,.586,.064,.01]
        left.append(row[0]);right.append(row[-1])
        if last:
            for k in range(5):
                m=(k+1)%6
                a,b=((i-1)%5)/5,((i-1)%5+1)/5
                solid.add([last[k],last[m],row[m],row[k]],'drift',[(a,v[k]),(a,v[k+1]),(b,v[k+1]),(b,v[k])])
        if i in [0,len(ys)-1]:
            q=row if i else row[::-1]
            solid.add(q,'drift',[(.5+(x-s*4.7),min(1,max(0,(z-1.71)/.16))) for x,y,z in q])
        last=row
    vtx=[];polys=[]
    for loop in [right+left[::-1]]+ends:
        polys.append(list(range(len(vtx),len(vtx)+len(loop))))
        vtx.extend(Vector([round(x,5),round(y,5)]) for x,y,z in loop)
    vs,_,faces,_,_,tags=delaunay_2d_cdt(vtx,[],polys,0,1e-6)
    for face,tag in zip(faces,tags):
        if len(tag)==1 and tag[0]==0:
            path=[(*vs[k],1.706) for k in face[::-1]]
            solid.add(path,'drift',[(.5+y/10.65,.045+.23*(x-4.7*s)) for x,y,z in path])
for s in [1,-1]:fence(s)
count('bamboo')
def lantern(x,y):
    def octagon(z,r,b=.15):
        return square(x,y,z,r,b=b*r)
    def carve(p,q,key,a,b):
        for i in range(8):
            k=(i+1)%8
            v=.12 if i%2 else .94
            solid.add([p[i],p[k],q[k],q[i]],key,[(.06,a),(v,a),(v,b),(.06,b)])
    rows=[(.06,.192,0),(.134,.201,.11),(.162,.177,.15),(.181,.133,.2),(.251,.117,.262),(.574,.094,.659),(.646,.146,.738),(.668,.191,.776),(.736,.195,.914),(.765,.165,.99)]
    p=octagon(*rows[0][:2]);hole(p)
    for k,(z,r,t) in enumerate(rows[1:]):
        q=octagon(z,r)
        carve(p,q,'toro',rows[k][2],t)
        p=q
    def wrap(z,r):
        return [(x+dx,y+dy,z) for dx,dy in [(-.089,-.125),(.089,-.125),(r,-r),(.125,-.089),(.125,.089),(r,r),(.089,.125),(-.089,.125),(-r,r),(-.125,.089),(-.125,-.089),(-r,-r)]]
    low=wrap(.765,.156);high=wrap(1.035,.156)
    for k in range(12):
        m=(k+1)%12
        pts=[low[k],low[m],high[m],high[k]]
        if k%3==0:shine.add(pts,'light',[(0,0),(1,0),(1,1),(0,1)])
        else:solid.add(pts,'rim',[(0,0),(1,0),(1,1),(0,1)])
    def join(p,q,up):
        # Connect the window sill and soffit to the square chamfered pedestal
        for k in range(4):
            i=k*2;j=k*3
            a=[p[i],p[i+1],q[j+1],q[j]]
            b=[p[i+1],p[(i+2)%8],q[j+2]]
            c=[p[(i+2)%8],q[(j+3)%12],q[j+2]]
            d=[p[i+1],q[j+2],q[j+1]]
            for poly in [a,b,c,d]:
                solid.add(poly if up else poly[::-1],'cap',[(.5+(x1-x),.06+(y1-y)*.25) for x1,y1,z1 in poly])
    join(p,low,True)
    p=octagon(1.035,.173)
    join(p,high,False)
    def brim(z,r,f):
        return [(a,b,c+f*(abs(a-x)+abs(b-y)-1.4*r)/(.6*r)) for a,b,c in octagon(z,r,.32)]
    for z,r,f,v,t in [(1.048,.249,.023,.04,.186),(1.09,.263,.032,.19,.316),(1.141,.248,.025,.38,.593),(1.188,.165,.008,.6,.813),(1.248,.056,0,.82,.99)]:
        q=brim(z,r,f)
        new=[]
        for i in range(8):
            new.append(q[i])
            if z<1.10 and i%2==0:
                mid=(Vector(q[i])+Vector(q[i+1]))*.5
                mid.z-=.027 if z<1.09 else .032
                new.append(tuple(mid))
        for k in range(4):
            def path(a):
                n=len(a)//4
                return [a[(k*n+j)%len(a)] for j in range(n+1)]
            a,b=path(p),path(new)
            solid.add([a[-2],a[-1],b[-1],b[-2]],'cap',[(0,v),(.11,v),(.11,t),(0,t)])
            if len(a)==len(b):
                for j in range(len(a)-2):
                    u0=j/(len(a)-2);u1=(j+1)/(len(a)-2)
                    solid.add([a[j],a[j+1],b[j+1],b[j]],'cap',[(u0,v),(u1,v),(u1,t),(u0,t)])
            else:
                h,l=(a,b) if len(a)>len(b) else (b,a)
                f,g=(v,t) if len(a)>len(b) else (t,v)
                for poly,uv in [([h[0],h[1],l[0]],[(0,f),(.5,f),(0,g)]),([h[1],l[1],l[0]],[(.5,f),(1,g),(0,g)]),([h[1],h[2],l[1]],[(.5,f),(1,f),(1,g)])]:
                    solid.add(poly if f==v else poly[::-1],'cap',uv if f==v else uv[::-1])
        p=new
    q=ring(8,x,y,1.286,.071,a=-pi*.674)
    belt(p,q,'rim',.24,.91,4)
    peakcap(q,(x,y,1.354),'drift',.43,.989)
for s in [-1,1]:
    for x,y in lamp:lantern(x*s,y*s)
count('toro')
def oke(s,toppled):
    # Bevelled nested cedar wash tubs. Use a continuous exterior at the seat.
    n=14
    def loop(z,r):
        if toppled:
            pts=[]
            for k in range(n):
                a=k*TAU/n-pi/2
                i,j=r*cos(a),r*sin(a)
                pts.append((s*(-1.887+.940*i-.341*(z-.085)),s*(4.58-.341*i-.940*(z-.085)),.159+j))
            return pts
        return ring(n,-s*2.2,s*4.2,z,r,a=.37)
    p=loop(0,.142)
    if not toppled:
        hole(p)
        q=loop(.156,.159)
        belt(p,q,'cedar',0,.607)
        p=loop(.17,.141)
        belt(q,p,'cedar',.62,.672)
    else:
        # Align the lower stave with the deck
        p=[(i,j,k-.017) for i,j,k in p]
        pts=p[::-1]
        solid.add(pts,'cedar',[(.5+.217*cos((n-i-1)*TAU/n),.332+.138*sin((n-i-1)*TAU/n)) for i in range(n)])
    z=.17 if not toppled else 0
    q=loop(z+.17,.159)
    belt(p,q,'cedar',.004,.632)
    p=loop(z+.17,.141)
    belt(q,p,'cedar',.636,.678)
    q=loop(z+.024,.123)
    belt(p,q,'cedar',.99,.724)
    solid.add(q,'cedar',[(.5+.23*cos(i*TAU/n),.822+.079*sin(i*TAU/n)) for i in range(n)])
def towels(s):
    def row(k,w,z):
        off=[-.043,.012,.064,-.028][k]
        pts=square(0,0,z,.178+w,.127+w,.026)
        return [(s*(2.195+u*cos(off)-v*sin(off)),s*(4.5+v*cos(off)+u*sin(off)),h) for u,v,h in pts]
    p=row(0,-.017,0);hole(p)
    for k in range(4):
        a=row(k,.001,k*.06+.017)
        b=row(k,.002,k*.06+.04)
        q=row(k,-.016,(k+1)*.06)
        # Map both the guest stripe and the turned-down selvage
        for i,j,t,z in [(p,a,.03,.31),(a,b,.31,.69),(b,q,.69,.99)]:
            us=[(.075,.925),(.925,.998),(.05,.63),(.01,.08),(.075,.925),(.925,.998),(.05,.63),(.01,.08)]
            for m,(u,v) in enumerate(us):
                h=(m+1)%8
                solid.add([i[m],i[h],j[h],j[m]],'linen',[(u,(k+t)/7.5),(v,(k+t)/7.5),(v,(k+z)/7.5),(u,(k+z)/7.5)])
        p=q
    solid.add(q,'linen',[(.083,.573),(.917,.573),(1,.622),(1,.947),(.917,1),(.083,1),(0,.947),(0,.622)])
for s in [-1,1]:
    oke(s,True);oke(s,False);towels(s)
count('small props')
