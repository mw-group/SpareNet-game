import bpy,bmesh
from math import sin,cos,pi,hypot
from mathutils import Vector
from paint import tiles

class Mesh:
    def __init__(self):
        self.lookup={}
        self.faces=[]
        self.uvs=[]
        self.lit=[]
        self.tag=0
        self.fn=lambda p:p
    def face(self,points,tex,st=None,light=False):
        if st is None:st=[(0,1),(1,1),(1,0),(0,0)]
        assert len(points)==len(st)
        idx=[]
        for p in points:
            v=tuple(round(k,6) for k in self.fn(p))+(self.tag,)
            idx.append(self.lookup.setdefault(v,len(self.lookup)))
        assert len(set(idx))==len(idx), (points,tex)
        self.faces.append(idx)
        self.lit.append(light)
        x,y,w,h=tiles[tex]
        self.uvs.extend([((x+u*w)/1024,1-(y+v*h)/1024) for u,v in st])
    def strip(self,a,b,c,d,tex,l=0,r=1,bot=1,top=0,light=False):
        self.face([a,b,c,d],tex,[(l,bot),(r,bot),(r,top),(l,top)],light)
    def cap(self,pts,tex,ax=(0,1),flip=False):
        x,y=ax
        x0=min(p[x] for p in pts)
        y0=min(p[y] for p in pts)
        w=max(p[x] for p in pts)-x0
        h=max(p[y] for p in pts)-y0
        if flip:pts=pts[::-1]
        self.face(pts,tex,[((p[x]-x0)/w,1-(p[y]-y0)/h) for p in pts])
    def count(self):
        return sum(len(p)-2 for p in self.faces)
    def finish(self,materials):
        me=bpy.data.meshes.new('loft')
        me.from_pydata([p[:3] for p in self.lookup],[],self.faces)
        me.update()
        uv=me.uv_layers.new(name='UVMap')
        for lp,st in zip(uv.data,self.uvs):lp.uv=st
        for f,l in zip(me.polygons,self.lit):f.material_index=int(l)
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        non=[e for e in bm.edges if len(e.link_faces)!=2]
        if non:print('Boundary edges',len(non),[tuple(round(j,2) for j in e.verts[0].co) for e in non[:10]])
        bm.to_mesh(me)
        bm.free()
        me.update()
        me.calc_loop_triangles()
        print('tris',len(me.loop_triangles),'min area',min(f.area for f in me.loop_triangles))
        ret=[]
        for slot in sorted(set(self.lit)):
            nm=['hard','hard-light'][slot]
            data=me.copy()
            bm=bmesh.new()
            bm.from_mesh(data)
            bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=int(slot)],context='FACES')
            bm.to_mesh(data)
            bm.free()
            data.update()
            data.name=nm
            data.materials.append(materials[slot])
            for f in data.polygons:f.material_index=0
            ob=bpy.data.objects.new(nm,data)
            bpy.context.collection.objects.link(ob)
            ret.append(ob)
        bpy.data.meshes.remove(me)
        return ret
def rect(x0,x1,y0,y1,z,b=0):
    if b==0:return [(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]
    return [(x0+b,y0,z),(x1-b,y0,z),(x1,y0+b,z),(x1,y1-b,z),
            (x1-b,y1,z),(x0+b,y1,z),(x0,y1-b,z),(x0,y0+b,z)]
def belt(m,A,B,tex,bot=1,top=0):
    for i in range(len(A)):
        j=(i+1)%len(A)
        m.strip(A[i],A[j],B[j],B[i],tex if isinstance(tex,str) else tex[i],0,1,bot,top)
def ring(m,x,y,z,rx,ry,n=8):
    return [(x+rx*cos((j+.5)*pi*2/n),y+ry*sin((j+.5)*pi*2/n),z) for j in range(n)]
def cylinder(m,rs,tex,bot=1,top=0,lit=False):
    n=len(rs[0])
    for i in range(n):
        j=(i+1)%n
        m.strip(rs[0][i],rs[0][j],rs[1][j],rs[1][i],tex,i/n,j/n if j else 1,bot,top,lit)
def pad(m,src,dst,tex,flip=False):
    x0=min(p[0] for p in src)
    y0=min(p[1] for p in src)
    w=max(p[0] for p in src)-x0
    h=max(p[1] for p in src)-y0
    for i in range(len(src)):
        j=(i+1)%len(src)
        ps=[src[i],src[j],dst[j],dst[i]]
        if flip:ps.reverse()
        m.face(ps,tex,[((p[0]-x0)/w,1-(p[1]-y0)/h) for p in ps])
def cargo(m,col,z,angle=0):
    c,s=cos(angle),sin(angle)
    m.fn=lambda v:(v[1]*c+v[0]*s,-v[0]*c+v[1]*s,z+v[2])
    a,b,h=(5.764019 if angle else 5.81),1.3,2.55
    rings=[rect(-a+d,a-d,-b+d,b-d,e,.125-d*.5) for d,e in [(.066,0),(0,.072),(0,h-.072),(.066,h)]]
    def row(r,i):
        a,b=r[i],r[(i+1)%8]
        n=4 if i%4==0 else 1
        return [tuple(x+(y-x)*k/n for x,y in zip(a,b)) for k in range(n+1)]
    for r,tex in [(rings[-1],col+'T'),(rings[0],'night')]:
        near,far=row(r,0),row(r,4)[::-1]
        for k in range(4):
            span=[near[k],near[k+1],far[k+1],far[k]]
            if k==0:span.extend([r[6],r[7]])
            if k==3:span[2:2]=[r[2],r[3]]
            m.face(span,tex,[(.5+p[0]/(2*(a-.066)),.5-p[1]/(2*(b-.066))) for p in span])
    for i in range(8):
        j=(i+1)%8
        long=i%4==0
        corner=i%2
        tex=col if long else col+'D'
        for layer in range(3):
            p,q=rings[layer:layer+2]
            l,r=(.01,.044) if corner else (0,1)
            if layer==1 and not corner:continue
            bounds=[1,.971,.029,0]
            rp,rq=row(p,i),row(q,i)
            for k in range(len(rp)-1):
                u=(r-l)/(len(rp)-1)
                m.strip(rp[k],rp[k+1],rq[k+1],rq[k],tex,l+k*u,l+(k+1)*u,bounds[layer],bounds[layer+1])
        if corner:continue
        A,B,C,D=[rings[t][k] for t,k in [(1,i),(1,j),(2,j),(2,i)]]
        # A tapered return around the pressed aluminium panel
        def point(u,d,h):
            return (A[0]+(B[0]-A[0])*u+(1 if i==6 else -1 if i==2 else 0)*d,
                    A[1]+(B[1]-A[1])*u+(1 if i==0 else -1 if i==4 else 0)*d,h)
        def wall(column):
            u,d=column
            return [point(u,d,.201),point(u,d,2.349)]
        l=11/378 if long else .075
        cols=[(l,.054)]
        if long:
            for k in range(10):
                cols.extend([(l+(1-2*l)*(k+.24)/10,.125),(l+(1-2*l)*(k+.88)/10,.045)])
        else:cols.extend([(.45,.075),(.5,.125),(.55,.075)])
        cols.append((1-l,.054))
        U,V=wall(cols[0])
        X,Y=wall(cols[-1])
        m.face([A,U,V,D],tex,[(0,.971),(l,.914),(l,.086),(0,.029)])
        m.face([X,B,C,Y],tex,[(1-l,.914),(1,.971),(1,.029),(1-l,.086)])
        for k,(a0,a1) in enumerate(zip(cols,cols[1:])):
            u0,u1=a0[0],a1[0]
            p0,p1=wall(a0)
            q0,q1=wall(a1)
            m.strip(p0,q0,q1,p1,tex,u0,u1,.914,.086)
        for high in (0,1):
            frame=row(rings[high+1],i)
            v0,v1=(.029,.086) if high else (.971,.914)
            n=len(frame)-1
            j=0
            for k,(u0,d) in enumerate(cols):
                a=wall(cols[k])[high]
                if k==len(cols)-1:break
                u1=cols[k+1][0]
                b=wall(cols[k+1])[high]
                if j<n and (u0+u1)*.5>(j+.5)/n:
                    m.face([frame[j],frame[j+1],a],tex,[(j/n,v0),((j+1)/n,v0),(u0,v1)])
                    j+=1
                m.face([frame[j],a,b],tex,[(j/n,v0),(u0,v1),(u1,v1)])
            assert j==n
    m.fn=lambda v:v
def boxes(name):
    m=Mesh()
    c=name[4:].rstrip('2')
    cargo(m,c,.025)
    if name.endswith('2'):
        cargo(m,dict(blue='silver',red='gold',green='red',sand='blue')[c],2.625,.04392973)
    return m
def deck_with_holes(m,frame,holes,tex):
    # Frame and holes are counterclockwise with port edges first.
    # Run the perimeter up to the first opening, follow the openings,
    # return down the outer edge. Short infill strips close the gaps.
    L,R,S,T=frame
    def side(pts):
        m.face(pts,tex,[((p[0]-L[0])/(R[0]-L[0]),(p[1]-T[1])/(L[1]-T[1])) for p in pts])
    side([L,R]+[v for h in holes[::-1] for v in (h[2],h[1],h[0],h[7])])
    side([S,T]+[v for h in holes for v in (h[6],h[5],h[4],h[3])])
    side([T,L,holes[0][7],holes[0][6]])
    side([R,S,holes[-1][3],holes[-1][2]])
    for h,g in zip(holes,holes[1:]):side([h[2],g[7],g[6],h[3]])

def freighter():
    m=Mesh()
    # Longitudinal stations, stem, half beam, sheer, chine and hull UV run
    stations=[
    (-33.8,4.33,6.5,-32.4,3.92,-30.55,3.32,0),
    (-32,5.85,6.5,-31.1,5.2,-29.62,4.34,.036),
    (-29.4,6.5,6.5,-29.3,5.93,-28.7,5.13,.079),
    (-18.35,6.5,6.5,-18.35,6.13,-18.35,5.36,.226),
    (27.52,6.5,6.5,26.36,5.13,25.65,3.87,.817),
    (29.9,5.98,6.72,27.97,4.23,27.19,3.18,.852),
    (33.12,4.25,7.37,30.3,2.55,29.2,1.98,.904),
    (35.55,1.96,8.25,31.67,1.14,30.66,.8,.96),
    (36.644,.153,8.62,32.18,.128,31.3,.102,1)]
    halves=[]
    vv=[1,.908,.742,.173,.023,0]
    for side in [-1,1]:
        seq=[]
        for k,(xt,wt,zt,xm,wm,xb,wb,u) in enumerate(stations):
            d=.14 if k!=len(stations)-1 else .035
            seq.append([(xb,side*wb,-2),(.47*xb+.53*xm,side*(.25*wb+.75*wm),-1.26),
                       (xm,side*wm,.02),(xt*.91+.09*xm,side*(wt-d*.3),zt-.96),
                       (xt,side*wt,zt-.17),(xt+d*(1-k/4),side*(wt-d),zt)])
        for k in range(len(seq)-1):
            for j in range(5):
                m.strip(seq[k][j],seq[k+1][j],seq[k+1][j+1],seq[k][j+1],'hull',
                        stations[k][-1],stations[k+1][-1],vv[j],vv[j+1])
        halves.append(seq)
    a,b=halves
    for j in range(5):
        for k,tex in [(0,'transom'),(-1,'hull')]:
            m.strip(a[k][j],b[k][j],b[k][j+1],a[k][j+1],tex,0 if k==0 else .992,1,vv[j],vv[j+1])
    for k in range(len(a)-1):
        m.strip(a[k][0],b[k][0],b[k+1][0],a[k+1][0],'night')
        if k not in (2,3):m.strip(a[k][-1],a[k+1][-1],b[k+1][-1],b[k][-1],'deck')
    print('keel',m.count())
    # Deckhouse. Raked aft bulkheads and the visor jut over the glazing.
    specs=[
        (6.5,-29.1,-19.73,5.68,188),
        (8.60,-28.95,-19.8,5.57,174),(9.4,-28.71,-19.8,5.44,156),
        (10.60,-28.08,-19.94,5.32,142),(11.4,-27.91,-19.94,5.22,124),
        (12.60,-27.6,-20,5.09,110),(13.4,-27.44,-20,5,92),
        (14.60,-27.37,-19.86,4.98,78),(15.4,-27.24,-19.86,4.97,60),
        (16.07,-27.2,-19.53,5.37,50),(17.84,-27.58,-18.94,5.88,9),
        (18.02,-27.92,-18.65,6.2,6),(18.48,-27.72,-18.83,6,0)]
    tower=[rect(x0,x1,-w,w,z,w-4.5 if v>=60 else .84) for z,x0,x1,w,v in specs]
    deck_with_holes(m,[a[2][-1],a[3][-1],b[3][-1],b[2][-1]],[tower[0]],'deck')
    for k,(r,s) in enumerate(zip(tower,tower[1:])):
        for i in range(8):
            j=(i+1)%8
            if i==2:
                m.strip(r[i],r[j],s[j],s[i],'tower',0,1,specs[k][4]/188,specs[k+1][4]/188,k in [1,3,5,7])
            else:
                l,h={1:(.885,1),3:(0,.115),5:(.885,1),7:(0,.115),0:(.115,.885),4:(.115,.885),6:(.115,.885)}[i]
                m.strip(r[i],r[j],s[j],s[i],'ivory',l,h,specs[k][4]/188,specs[k+1][4]/188)
    # Surround the funnel trunk with the bridge roof
    rs=[rect(x-l,x+l,-w,w,z,b) for x,l,w,z,b in [(-25.61,1.94,1.95,18.48,.86),(-26.07,1.38,1.47,21.17,.76),(-26.08,1.36,1.43,21.45,.7),(-26.15,1.24,1.33,22,.69)]]
    # bridge roof with a small radar pedestal
    roof=tower[-1]
    for i in (0,1,3,4,5,6,7):
        j=(i+1)%8
        m.strip(roof[i],roof[j],rs[0][j],rs[0][i],'roof')
    mast=[rect(x-d,x+d,-w,w,z) for x,d,w,z in [(-21.4,.61,.65,18.48),(-21.5,.26,.3,20.10),
          (-21.5,.32,1.77,20.2),(-21.5,.29,1.63,20.54),(-21.5,.18,.19,20.54),(-21.56,.113,.12,21.86)]]
    pad(m,[rs[0][2],roof[2],roof[3],rs[0][3]],mast[0],'roof')
    for k,t in enumerate(['sandstone','metal','roof','roof','sandstone']):belt(m,mast[k],mast[k+1],t)
    m.cap(mast[-1],'roof')
    for j in [0,1,2]:
        for k in range(8):
            f=(k+1)%8
            t=[1,.22,.1,0]
            u=[0,.34,.50,.84,1]
            if k>=4:u=[1-x for x in u]
            m.strip(rs[j][k],rs[j][f],rs[j+1][f],rs[j+1][k],'stack',u[k%4],u[k%4+1],t[j],t[j+1])
    m.cap(rs[-1],'night')
    print('pilot house',m.count())
    # Cast the seven cargo seats into the deck with no caps underneath.
    colours=[['red'],['blue','gold','green'],['gold','green'],['green'],['red','blue','gold'],['blue','gold'],['gold']]
    base=[]
    for k,stack in enumerate(colours):
        x=-14+6.4*k
        h=6.5
        def boxring(z,offset):
            return rect(x-3+offset,x+3-offset,-5.75+offset,5.75-offset,z,.17)
        r=boxring(h,.036)
        base.append(r)
        for n,col in enumerate(stack):
            h=9.3+2.7*n
            g=boxring(h,0 if n==len(stack)-1 else .082)
            for j in range(8):
                f=(j+1)%8
                if j%2==0:
                    if j%4==0:m.strip(r[j],r[f],g[f],g[j],col,.157,.842)
                    else:m.strip(r[j],r[f],g[f],g[j],col)
                else:m.strip(r[j],r[f],g[f],g[j],col,0,.023)
            r=g
        m.cap(r,col+'T',(1,0))
    deck_with_holes(m,[a[3][-1],a[4][-1],b[4][-1],b[3][-1]],base,'deck')
    print('ship',m.count())
    return m
def cutter():
    m=Mesh()
    # Loft to a knife-edge stem; leave a mortise on centre for the spar.
    groups=[]
    for side in (-1,1):
        a=[]
        for x,b,w,z,h in [(-3.316,-2.67,.72,.91,0),(-2.37,-2.17,.95,.79,.142),(.9,.88,1,.80,.596),(2.62,2.16,.59,1,.846)]:
            a.append([(b,side*w*.68,-.3),(x+.025,side*w,z-.12),(x,side*(w-.038),z)])
        a.append([(2.88,0,-.22),(3.759,0,1.194)])
        for i,(p,q) in enumerate(zip(a,a[1:])):
            u,v=[0,.142,.596,.846,1][i:i+2]
            if i<3:
                m.strip(p[0],q[0],q[1],p[1],'boat',u,v,1,.11)
                m.strip(p[1],q[1],q[2],p[2],'boat',u,v,.11,0)
            else:
                m.strip(p[0],q[0],q[1],p[1],'boat',u,v,1,.11)
                m.face([p[1],q[1],p[2]],'boat',[(u,.11),(v,.11),(u,0)])
        groups.append(a)
    a,b=groups
    for j in range(2):
        m.strip(a[0][j],b[0][j],b[0][j+1],a[0][j+1],'boat',.046,.279,[1,.11][j],[.11,0][j])
    for i in range(3):
        m.strip(a[i][0],b[i][0],b[i+1][0],a[i+1][0],'night')
    m.face([a[3][0],b[3][0],a[4][0]],'night',[(0,0),(0,1),(1,.5)])
    def teak(ps):
        m.face(ps,'teak',[((p[0]+3.316)/7.075,(1+p[1])*.5) for p in ps])
    for i in (0,2):teak([a[i][-1],a[i+1][-1],b[i+1][-1],b[i][-1]])
    teak([a[3][-1],a[4][-1],b[3][-1]])
    foot=rect(.122,.28,-.085,.085,.798)
    top=rect(.126,.23,-.059,.059,8.20)
    outer=[a[1][-1],a[2][-1],b[2][-1],b[1][-1]]
    for i in range(4):
        j=(i+1)%4
        teak([outer[i],outer[j],foot[j],foot[i]])
        m.face([foot[i],foot[j],top[j],top[i]],'bamboo',[(0,.02),(0,.98),(1,.98),(1,.02)])
    m.cap(top,'signal')
    for x0,x1,lo,hi,tex,Y in [(-3.19,.055,1.54,7.93,'main',-.41),(3.42,.355,1.44,7.15,'jib',-.32)]:
        # Paired skins with a curved foot, leech and a filled luff.
        dx=x1-x0
        outline=[(x0,0,lo-.14),(x0+dx*.51,Y,lo-.13),(x1,0,lo),(x1-.025,0,hi),(x0+dx*.452,Y*.82,lo+.52*(hi-lo))]
        uv=[(0,1),(.51,1),(1,1),(1,0),(.506,.494)]
        a,b=[[(x,y+side*.023,z) for x,y,z in outline] for side in (-1,1)]
        for j in [0,1,2]:
            for skin in [a,b]:
                m.face([skin[j],skin[j+1],skin[4]],tex,[uv[j],uv[j+1],uv[4]])
        for j in range(5):
            k=(j+1)%5
            m.strip(a[j],a[k],b[k],b[j],tex,.985,.998,.77,.27)
    return m

def cut(m,fr,holes,tex,flip=False):
    # Rectangular holes ordered along the local U axis
    def face(ps):
        x1,y1,z=fr[0]
        x2,y2,z=fr[2]
        if flip:ps=ps[::-1]
        m.face(ps,tex,[((p[0]-x1)/(x2-x1),(y2-p[1])/(y2-y1)) for p in ps])
    a,b,c,d=fr
    face([a,b]+[v for h in holes[::-1] for v in (h[1],h[0])])
    face([c,d]+[v for h in holes for v in (h[3],h[2])])
    face([d,a,holes[0][0],holes[0][3]])
    face([b,c,holes[-1][2],holes[-1][1]])
    for h,g in zip(holes,holes[1:]):face([h[1],g[0],g[3],h[2]])

def crane():
    m=Mesh()
    m.fn=lambda p:(p[1],-p[0],p[2])
    feet=[]
    # Two portal frames run on travelling bogies. The legs splay under load.
    for side in (-1,1):
        leg=[]
        for sign in (-1,1):
            rs=[]
            for z,x,y,w,d in [(-.5,4.03,4.9,.93,.7),(1.32,4.03,4.9,.85,.7),
                                (2.19,4.03,4.9,.62,.56),(12.35,3.44,4.45,.55,.47),
                                (13.4,3.37,4.40,.55,.47),(15.54,3.23,4.32,.56,.48),
                                (18.03,3,4.22,1.35,.99)]:
                xx=x*sign
                yy=y*side
                rs.append(rect(xx-w,xx+w,yy-d,yy+d,z))
            m.cap(rs[0],'night',flip=True)
            for k,(r,g) in enumerate(zip(rs,rs[1:])):
                for j in range(4):
                    f=(j+1)%4
                    if k in (0,3) and j==(1 if sign<0 else 3):continue
                    if k==0 and j%2:
                        m.strip(r[j],r[f],g[f],g[j],'caution')
                    elif k==0:
                        m.strip(r[j],r[f],g[f],g[j],'track',0 if sign==-1 else .82,.18 if sign==-1 else 1)
                    elif k==1:m.strip(r[j],r[f],g[f],g[j],'caution')
                    else:
                        a,b=[0,.66,.735,.84,1][k-2:k]
                        tex='leg' if j in (0,2) else 'yellow'
                        if j in (1,3) and j==(1 if sign<0 else 3):tex='amber'
                        m.face([r[j],r[f],g[f],g[j]],tex,[(a,1),(a,0),(b,0),(b,1)])
            feet.append(rs[-1])
            leg.append(rs)
        l,r=leg
        # Channel cross ties with load-spreading haunches
        ll=[l[3][1],l[3][2],l[4][2],l[4][1]]
        rr=[r[3][0],r[3][3],r[4][3],r[4][0]]
        def tie(x):
            z=side*4.42
            return [(x,z-.36,12.57),(x,z+.36,12.57),(x,z+.36,13.23),(x,z-.36,13.23)]
        for a,b in [(ll,tie(-2.28)),(tie(-2.28),tie(2.28)),(tie(2.28),rr)]:
            for j in range(4):
                k=(j+1)%4
                m.strip(a[j],b[j],b[k],a[k],['amber','yellow','yellow','yellow'][j])
        m.strip(l[0][1],r[0][0],r[1][0],l[1][1],'track',.18,.82)
        m.strip(l[0][2],r[0][3],r[1][3],l[1][2],'track',.18,.82)
        m.strip(l[1][1],r[1][0],r[1][3],l[1][2],'metal')
        m.strip(l[0][1],r[0][0],r[0][3],l[0][2],'night')
    deck=rect(-4.56,4.56,-5.49,5.49,18.03)
    a,b,c,d=feet
    A,B,C,D=deck
    for ps in [[A,B,b[1],b[0],a[1],a[0]],[B,C,d[2],d[1],b[2],b[1]],
               [C,D,c[3],c[2],d[3],d[2]],[D,A,a[0],a[3],c[0],c[3]],
               [a[1],b[0],b[3],a[2]],[c[1],d[0],d[3],c[2]],
               [a[3],a[2],c[1],c[0]],[b[3],b[2],d[1],d[0]],[a[2],b[3],d[0],c[1]]]:
        m.cap(ps,'amber')
    ledge=rect(-4.56,4.56,-5.49,5.49,19.13)
    turn=rect(-2.22,2.22,-2.1,2.1,19.13)
    neck=rect(-1.92,1.92,-.86,.86,19.72)
    belt(m,deck,ledge,['yellow','boom','yellow','boom'])
    pad(m,ledge,turn,'deck')
    belt(m,turn,neck,'metal')
    print('frames',m.count())
    # Ends taper at the counterweight and nose. The gantry, stay feet and the trolley
    # are let into the girder, leaving no coincident faces.
    bot=rect(-11.54,23.55,-.96,.96,19.72)
    top=rect(-11.54,23.55,-.96,.96,21.28)
    shoe=rect(14.65,19.35,-.78,.78,19.72)
    cut(m,bot,[neck,shoe],'amber',True)
    for j in (0,2):
        k=j+1
        m.strip(bot[j],bot[k],top[k],top[j],'boom',0 if j==0 else 1,1 if j==0 else 0)
    for j,xx in [(1,24),(3,-12)]:
        f=(j+1)%4
        b=(xx,bot[j][1],20.28)
        c=(xx,bot[f][1],20.28)
        m.strip(bot[j],bot[f],c,b,'night')
        m.strip(b,c,top[f],top[j],'caution')
        for p,q,u in [(bot[j],top[j],b),(bot[f],top[f],c)]:
            m.face([p,q,u],'yellow',[(0,1),(0,0),(.3,.5)])
    t0=rect(-11.36,-10.77,-.119,.119,21.28)
    house=rect(-5.85,-2.34,-.82,.82,21.28)
    mast=rect(.33,1.67,-.6,.6,21.28)
    t1=rect(22.22,23.14,-.119,.119,21.28)
    cut(m,top,[t0,house,mast,t1],'yellow')
    # Sloping operator pod above counterweight
    cr=[house,rect(-5.6,-2.15,-1.58,1.58,21.59),
        rect(-4.72,-1.84,-1.73,1.73,23.46),rect(-4.74,-1.8,-1.84,1.84,23.73)]
    for i in range(3):
        t=[1,.89,.066,0]
        belt(m,cr[i],cr[i+1],'cab',t[i],t[i+1])
    m.cap(cr[-1],'roof')
    # Tension head with twin stays
    lower=rect(.68,1.32,-.119,.119,26.44)
    upper=rect(.72,1.28,-.119,.119,26.9)
    belt(m,mast,lower,['yellow','amber','yellow','yellow'])
    for j in [0,2]:
        m.strip(lower[j],lower[j+1],upper[j+1],upper[j],'night')
    for j,tail in [(1,t1),(3,t0)]:
        f=(j+1)%4
        end=[lower[j],lower[f],upper[f],upper[j]]
        # bottom of the attachment towards the mast
        pt=[tail[t] for t in ([0,3,2,1] if j==1 else [2,1,0,3])]
        for i in range(4):
            k=(i+1)%4
            m.face([pt[i],pt[k],end[k],end[i]],'wire',[(0,.13),(0,.87),(1,.87),(1,.13)])
    lip=rect(.65,1.35,-.303,.303,27)
    beacon=rect(.766,1.234,-.227,.227,27.6)
    belt(m,upper,lip,'metal')
    for j in range(4):
        k=(j+1)%4
        m.strip(lip[j],lip[k],beacon[k],beacon[j],'signal',0,1,1,0,True)
    m.face(beacon,'signal',light=True)
    print('jib',m.count())
    car=rect(14.85,19.15,-.65,.65,19.11)
    belt(m,car,shoe,'track')
    cables=[]
    for xx in [15.32,18.68]:
        cables.append(rect(xx-.068,xx+.068,-.068,.068,19.11))
    cut(m,car,cables,'night')
    ends=[]
    for j,rope in enumerate(cables):
        xx=15.04+j*3.92
        end=rect(xx-.068,xx+.068,-.068,.068,11.69)
        ends.append(end)
        for i in range(4):
            k=(i+1)%4
            m.face([end[i],end[k],rope[k],rope[i]],'metal',[(0,.1),(0,.91),(1,.91),(1,.1)])
    hook=rect(14.57,19.43,-.65,.65,11.69)
    cut(m,hook,ends,'metal')
    bar=rect(14.26,19.74,-.89,.89,11.25)
    belt(m,bar,hook,'caution')
    r=rect(13.9,20.1,-1.25,1.25,8.75,.119)
    g=rect(13.9,20.1,-1.25,1.25,11.25,.119)
    for j in range(8):
        k=(j+1)%8
        tex='blueD' if j%4==2 else 'blue'
        m.strip(r[j],r[k],g[k],g[j],tex,.145 if j%4==0 else 0,.021 if j%2 else .855 if j%4==0 else 1)
    m.cap(r,'night')
    for j in range(4):
        k=(j+1)%4
        m.strip(g[j*2],g[j*2+1],bar[k],bar[j],'blueT')
        m.face([bar[k],g[j*2+1],g[k*2]],'blueT',[(0,1),(0,0),(.1,.3)])
    print('full crane',m.count())
    return m
