import bpy,bmesh
from finishes import uv
import numpy as np
from math import pi, sin,cos,hypot, atan2
from mathutils import Vector
from collections import Counter,defaultdict

specs={
 'crate':(1.2,1.2,1.2,3200), 'crate-low':(1.6,1,1,3200),
 'crate-steel':(2,1,1,4800), 'container':(3,2.4,2.5,7200),
 'barrel':(.6,.6,.9,2800), 'barrel-three':(1.3,1.3,1.05,5600),
 'barrier':(2.2,.6,1,2400), 'sandbags':(2.4,.7,1,7200),
 'pallets':(1.2,1,1,4000), 'gold':(1.4,.9,1.3,5600)}
quad=[(0,0),(1,0),(1,1),(0,1)]
def rect(a=0,b=0,c=1,d=1):
    return [(a,b),(c,b),(c,d),(a,d)]
def clamp(t):return min(1,max(0,t))
def rev(flip,a=0,b=1):return (b,a) if flip else (a,b)
def strip(a,b,sides):
    return [a[sides[0]],a[sides[1]],b[sides[1]],b[sides[0]]]
def key(p):return tuple(round(float(t),6) for t in p)
class Mesh:
    def __init__(self,name,hi=False):
        self.hi=hi
        self.name=name
        self.verts=[]; self.faces=[]; self.tex=[];self.mat=[]
        self.pieces=[]
        self.part()
    def part(self):
        self.ids={}
        self.pieces.append((len(self.verts),len(self.faces)))
    def pt(self,p):
        p=key(p)
        if p not in self.ids:
            self.ids[p]=len(self.verts)
            self.verts.append(p)
        return self.ids[p]
    def face(self,pts,tile,coords=quad):
        assert all(-.00001<=a<=1.00001 for v in coords for a in v),(tile,coords)
        assert len(pts)==len(coords),(pts,tile,coords)
        f=[self.pt(p) for p in pts]
        take=[i for i in range(len(f)) if f[i]!=f[i-1]]
        if len(take)<3:return
        self.faces.append([f[i] for i in take])
        self.mat.append(tile)
        self.tex.append([uv(tile,*coords[i]) for i in take])
    def merge(self):
        # Insert shared knots in long edges of planar panel boundaries, UVs interpolated.
        xyz=np.array(self.verts)
        pieces=self.pieces+[(len(xyz),len(self.faces))]
        for (start,j),(end,k) in zip(pieces,pieces[1:]):
            if k==j:continue
            X=xyz[start:end]
            counts=Counter()
            for f in self.faces[j:k]:
                for a,b in zip(f,f[1:]+f[:1]):counts[tuple(sorted((a,b)))]+=1
            for i in range(j,k):
                f=self.faces[i];t=self.tex[i];F=[];T=[]
                for m,(a,b) in enumerate(zip(f,f[1:]+f[:1])):
                    F.append(a);T.append(t[m])
                    if counts[tuple(sorted((a,b)))]==2:continue
                    d=xyz[b]-xyz[a]; offs=X-xyz[a]
                    q=(offs@d)/(d@d)
                    v=np.where((q>1.e-5)&(q<.99999)&(np.sum((offs-q[:,None]*d)**2,axis=1)<3.e-12))[0]
                    for z in sorted(v,key=lambda z:q[z]):
                        F.append(z+start)
                        T.append(tuple(np.array(t[m])*(1-q[z])+np.array(t[(m+1)%len(f)])*q[z]))
                self.faces[i]=F;self.tex[i]=T
    def build(self,mat):
        self.merge()
        objmesh=bpy.data.meshes.new(self.name)
        objmesh.from_pydata(self.verts,[],self.faces)
        objmesh.update()
        u=objmesh.uv_layers.new(name='Station')
        for p,ts in zip(objmesh.polygons,self.tex):
            for l,pair in zip(p.loop_indices,ts):u.data[l].uv=pair
        bm=bmesh.new()
        bm.from_mesh(objmesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bad=[e for e in bm.edges if not e.is_manifold]
        if bad:print(self.name,'OPEN',len(bad),[(key(e.verts[0].co),key(e.verts[1].co)) for e in bad[:8]])
        chunks=0
        todo=set(bm.verts)
        while todo:
            chunks+=1
            wave=[todo.pop()];polys=set()
            while wave:
                v=wave.pop();polys.update(v.link_faces)
                for e in v.link_edges:
                    w=e.other_vert(v)
                    if w in todo:todo.remove(w);wave.append(w)
            vol=sum(p.calc_center_median().dot(p.normal)*p.calc_area() for p in polys)/3.
            if vol<0:bmesh.ops.reverse_faces(bm,faces=list(polys))
        if not self.hi:bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        deg=[f for f in bm.faces if f.calc_area()<1.e-9]
        if deg:print(self.name,'DEGENERATE',len(deg))
        from mathutils.bvhtree import BVHTree
        bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
        if intersections:
            print('WARN intersection',self.name,len(intersections),[[key(bm.faces[k].calc_center_median()) for k in pair] for pair in intersections[:4]])
        n=len(bm.faces)
        bm.to_mesh(objmesh);bm.free()
        objmesh.update()
        obj=bpy.data.objects.new(self.name,objmesh)
        bpy.context.collection.objects.link(obj)
        objmesh.materials.append(mat)
        print('SOURCE' if self.hi else 'BUILD',self.name,'polygons' if self.hi else 'triangles',n,'/',specs[self.name][-1],'shells',chunks,'bounds',key(np.ptp(np.array(self.verts),axis=0)),flush=True)
        return obj,(n,chunks,len(bad),len(deg))

def facefn(center,axis,tall):
    o=np.array(center); u=np.array(axis);v=np.array(tall);n=np.cross(u,v)
    return lambda a,b,h=0:tuple(o+a*u+b*v+h*n)
def plane(m,P,s0,t0,s1,t1,d,tile,coords=quad):
    m.face([P(s,t,d) for s,t in rect(s0,t0,s1,t1)],tile,coords)
def ring(a,b,z,c=.04):
    return [(-a+c,-b,z),(a-c,-b,z),(a,-b+c,z),(a,b-c,z),(a-c,b,z),(-a+c,b,z),(-a,b-c,z),(-a,-b+c,z)]
def interp(a,b,f):return tuple((1-f)*np.array(a)+f*np.array(b))
def band(m,p,q,tiles,y0=0,y1=1,n=1):
    for i in range(len(p)):
        j=(i+1)%len(p)
        count=(n[i] if type(n) is list else n)
        for k in range(count):
            tile=tiles[i] if type(tiles)==list else tiles
            u,v=rev(k%2)
            m.face([interp(p[i],p[j],k/count),interp(p[i],p[j],(k+1)/count),interp(q[i],q[j],(k+1)/count),interp(q[i],q[j],k/count)],tile,rect(u,y0,v,y1))
def cap(m,p,tile,box=(0,0,1,1),axes=(0,1)):
    v=np.array(p)[:,axes]
    a,b,c,d=box
    m.face(p,tile,(v-v.min(0))/np.ptp(v,axis=0)*[c-a,d-b]+[a,b])
def planeuv(q,box):
    x,y,X,Y=box
    return [((i-x)/(X-x),(j-y)/(Y-y)) for i,j in q]
def panel(m,F,points,k,box,d=0):
    m.face([F(a,b,d) for a,b in points],k,planeuv(points,box))
def link(m,p,q,k,box=(0,0,1,1)):
    for i in range(len(p)):
        m.face(strip(p,q,(i-1,i)),k,rect(*box))
def corners(a,b,r):
    return [(x,y) for x,y,z in ring(a,b,0,r)]
def move(poly,x,y):return [(s+x,t+y) for s,t in poly]
def ellipse(x,y,w,h,n,phase=0):
    return [(x+w*cos(i*2*pi/n+phase),y+h*sin(i*2*pi/n+phase)) for i in range(n)]
def hole(m,F,x,y,X,Y,d,poly,k,box=None):
    # connect the four sides of an opening to a CCW outline
    outer=rect(x,y,X,Y)
    r=np.array(poly); L=len(r)
    box=box or (x,y,X,Y)
    indices=[np.argmin(np.sum((r-p)**2,axis=1)) for p in outer]
    for i,j in enumerate(indices):
        f=indices[i-1]
        pts=[outer[i-1],outer[i]]+[poly[(j-q)%L] for q in range((j-f)%L+1)]
        panel(m,F,pts,k,box,d)
def press(m,F,stack,k='steel',top=None,uvbox=None,base=False):
    prev=None
    for poly,d in stack:
        pts=[F(a,b,d) for a,b in poly]
        if prev is not None:
            for i in range(len(poly)):
                pa=[prior[i-1],prior[i],poly[i],poly[i-1]]
                m.face(strip(prev,pts,(i-1,i)),k,planeuv(pa,uvbox) if uvbox else rect(.09,.10,.29,.91))
        elif base:panel(m,F,poly,k,base,d)
        prev=pts;prior=poly
    if top!='open':
        mn=np.min(poly,axis=0);mx=np.max(poly,axis=0)
        panel(m,F,poly,top or k,uvbox if uvbox and (not top or top==k) else (*mn,*mx),d)
    return pts
def button(m,F,x,y,z,r,mat='nut',n=6):
    n=n*3 if m.hi and n!=6 else n
    return [(ellipse(x,y,r*a,r*a,n),z+b*r) for a,b in ([(1,0),(.97,.35),(.89,.57),(.72,.72)] if m.hi else [(1,0),(.83,.7)])]
def plank(m,F,a,b,d,n,seed,brace=False,base=False):
    # boards and returned V joints. Diagonal cleat is mortised into the rim.
    C=2*a/n
    K=.064*hypot(a,b)/a
    cut=[]
    for i in range(n):
        x=-a+i*C;X=x+C
        k='wood'+str(([2,4,0,1,5,3][(i+seed)%6]) if not base else 3)
        for s,t,h,H in [(x,x+.006,d-.01,d),(x+.006,X-.006,d,d),(X-.006,X,d,d-.01)]:
            def v(x,y):
                return F(x,y,h+(H-h)*(x-s)/(t-s))
            def draw(poly):
                uv=[((j+b)/2/b,(i0-x)/C) for i0,j in poly]
                m.face([v(*p) for p in poly],k,uv)
            if not brace:draw(rect(s,-b,t,b));continue
            for sg in (-1,1):
                poly=[]
                box=rect(s,-b,t,b)
                for (x0,y0),(x1,y1) in zip(box,box[1:]+box[:1]):
                    A=sg*(y0-x0*b/a)-K;B=sg*(y1-x1*b/a)-K
                    if A>=0:poly.append((x0,y0))
                    if A*B<0:
                        q=A/(A-B);poly.append((x0+q*(x1-x0),y0+q*(y1-y0)))
                if poly:draw(poly)
        cut+= [x,x+.006,X-.006]
    cut.append(a)
    def ht(x):
        f=(x+a)%C
        return d-.01*max(0,1-min(f,C-f)/.006)
    if brace:
        U=hypot(a,b)
        def outline(k):
            return [(-a,-b),(-a+k*a/b,-b),(a,b-k),(a,b),(a-k*a/b,b),(-a,-b+k)]
        bot=outline(K);up=outline(K-.011)
        for i,(x,y) in enumerate(bot):
            x1,y1=bot[i-1]
            pts=[(x1,y1)]+[(s,y1+(s-x1)*(y-y1)/(x-x1)) for s in sorted(cut,reverse=x<x1) if min(x1,x)<s<max(x1,x)]+[(x,y)]
            if i in [0,1,3,4]:continue
            vv=[F(s,t,ht(s)) for s,t in pts]+[F(*up[i],d+.034),F(*up[i-1],d+.034)]
            m.face(vv,'oak',[(j/(len(pts)-1),.15+(ht(s)-d)*10) for j,(s,t) in enumerate(pts)]+[(1,.6),(0,.6)])
        m.face([F(*p,d+.034) for p in up],'rail',[(.5+.5*(x*a+y*b)/U**2,.5+.5*(y-x*b/a)/(K-.011)) for x,y in up])
    for s in [-1,1]:
        row=cut.copy()
        if brace:
            row=[u for u in cut if s*u<a-K*a/b]+[s*(a-K*a/b)]
            row=sorted(row)
        bottom=[(x,ht(x)) for x in row]
        if brace:
            roof=[(s*(a-(K-.011)*a/b),d+.034),(s*a,d+.034)]
            bottom=bottom+roof if s>0 else roof[::-1]+bottom
        for (x,t),(X,T) in zip(bottom,bottom[1:]):
            m.face([F(x,s*b,t),F(X,s*b,T),F(X,s*b,0),F(x,s*b,0)],'oak',rect(.15,.23,.78,.62))
        points=[(-b,d-.01),(b,d-.01)]
        if brace:
            l=[(s*(b-K),d-.01),(s*(b-K+.011),d+.034),(s*b,d+.034)]
            points=points[:1]+l if s>0 else l[::-1]+points[1:]
        for (x,t),(X,T) in zip(points,points[1:]):
            m.face([F(s*a,x,t),F(s*a,X,T),F(s*a,X,0),F(s*a,x,0)],'oak',rect(.02,.12,.98,.62))
def crate(m):
    w,d,h=specs[m.name][:3];be=.016
    halves=np.array([w/2,d/2,h/2])-.01
    mid=np.array([0,0,h/2]);axes=np.eye(3)
    rail=.132
    # All six faces and their folded guards meet in a single watertight shell
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3
        if k==1:i,j=j,i
        a,b=halves[i]-be,halves[j]-be
        for sign in [-1,1]:
            P=facefn(mid+sign*halves[k]*axes[k],axes[i]*(sign if k!=1 else -sign),axes[j])
            A,B=a-rail,b-rail
            for su in [-1,1]:
                for sv in [-1,1]:
                    def T(u,v,z):return P(su*(a-u),sv*(b-v),z)
                    for e in range(2):
                        l,r=e*rail*.5,(e+1)*rail*.5
                        st=button(m,T,(l+r)/2,rail*(.30+.4*e),0,.014)
                        hole(m,T,l,0,r,rail,0,st[0][0],'steel',(0,0,rail,rail))
                        press(m,T,st,'iron','nut')
            for sw in (True,False):
                l,r=(B,A) if sw else (A,B)
                Q=(lambda u,v,z=0:P(v,u,z)) if sw else P
                for s in [-1,1]:
                    plane(m,Q,-l,s*r,l,s*(r+rail),0,'beam' if sw else 'rail')
            # The lower faces of the corner caps define the floor.
            plank(m,P,A,B,-.054,round(A*2/.111),(k+sign)%6,k==1 and (sign==-1 or w<1.5),k==2 and sign<0)
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3;a=halves[k]-be
        for su in [-1,1]:
            for sv in [-1,1]:
                def verge(t,r):
                    return mid+axes[k]*t+axes[i]*su*(halves[i]-r*be)+axes[j]*sv*(halves[j]-(1-r)*be)
                for t,l,end in [(-a,-a+rail,1),(-a+rail,a-rail,0),(a-rail,a,1)]:
                    m.face([verge(t,0),verge(l,0),verge(l,1),verge(t,1)],'nickel' if end else 'oak',rect(.07,.56,.93,.86))
    for u in [-1,1]:
        for v in [-1,1]:
            for z in [-1,1]:
                m.face([mid+[u,v,z]*(halves-be+ax*be) for ax in axes],'steel',[(.1,.55),(.39,.9),(.55,.72)])
def rounded(x,y,w,h,r,n):
    return [(x+(w-r)*u+r*cos(t),y+(h-r)*v+r*sin(t))
            for i,(u,v) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)])
            for t in [pi+(i+j/n)*pi/2 for j in range(n+1)]]
def buckle(m,F,cx,cy,w,h,r,d,D,mat='steel',cut=.024,steps=1):
    # Open cast pull or webbing slide, with returned edges on both sides
    m.part()
    n=4 if m.hi else steps
    path=[]
    for a,t in [(0,d),(0,D-.007),(.006,D),(cut-.006,D),(cut,D-.007),(cut,d)]:
        path.append([F(x,y,t) for x,y in rounded(cx,cy,w-a,h-a,max(.006,r-a),n)])
    for j in range(len(path)):
        link(m,path[j-1],path[j],mat if j!=2 else 'nickel',(.12,.18,.56,.87))
def mounting(m,F,x,y,X,Y,d,base,steps,mat='steel',top=None,box=None):
    hole(m,F,x,y,X,Y,d,steps[0][0],base,box)
    press(m,F,steps,mat,top)
def boxstep(x,y,w,h,z,c=.01):return move(corners(w,h,c),x,y),z
def raised(m,F,x,y,w,h,z,d,t='steel',be=.007):
    st=[boxstep(x,y,w,h,z,be*1.5),boxstep(x,y,w-be,h-be,d,be)]
    return st
def case(m):
    # Chamfered base pan and feet cast into the corners
    r=ring(.961,.461,.078,.048)
    bot=[]
    for i in range(0,8,2):
        j=(i+2)%8
        e,f=interp(r[i],r[i+1],.147/(1.866 if i%4==0 else .866)),interp(r[i+1],r[i],.147/(1.866 if i%4==0 else .866))
        g=interp(r[j],r[j+1],.147/(1.866 if j%4==0 else .866))
        ctr=(f[0],g[1],.078) if i%4==0 else (g[0],f[1],.078)
        foot=[f,r[i+1],r[j],g,ctr]
        low=[(x*.992,y*.984,0) for x,y,z in foot]
        band(m,low,foot,'steel',0,.72)
        cap(m,low,'steel',(0,0,1,.24))
        bot.extend([e,f,ctr])
    # underside runs between the footprints of the four corner feet
    x=bot[0][0];y=bot[2][1]
    for l,r0 in zip([x,0],[0,-x]):
        for j in range(6):
            a,b=-.461+j*.922/6,-.461+(j+1)*.922/6
            m.face([(p,q,.078) for p,q in rect(l,a,r0,b)],'steel')
    for u in [-1,1]:
        for j in range(4):
            m.face([(u*a,b,.078) for a,b in rect(-x,y*(1-j*.5),.961,y*(.5-j*.5))],'steel')
    base=ring(.953,.453,.11);shoulder=ring(.953,.453,.739)
    band(m,r,base,'nickel',.1,.9)
    grips=[]
    def stamp(F,x,y,X,Y,k):
        # Offset rolls around a pressed capsule, one actual recess per rib
        w=(X-x)/2;h=(Y-y)/2
        cx=x+w;cy=y+h;box=x,y,X,Y
        n=14 if m.hi else 7
        def capsule(r):
            return [(cx+r*cos(t),cy+s*.692*h+r*(h/w)*.296*sin(t)) for s in [-1,1]
                    for t in [pi*((s==-1)+j/n) for j in range(n+1)]]
        st=[(capsule(t*w),d) for t,d in ([(.65,0),(.60,-.002),(.56,-.009),(.51,-.017),(.47,-.019)] if m.hi else [(.625,0),(.464,-.019)])]
        hole(m,F,*box,0,st[0][0],k)
        press(m,F,st,k,uvbox=box)
    for i in range(8):
        j=(i+1)%8
        if i%2:
            m.face(strip(base,shoulder,(i,j)),'steel',[(0,.36),(0,.91),(1,.91),(1,.36)])
            continue
        n=8 if i%4==0 else 4
        L=np.linalg.norm(np.subtract(base[j],base[i]))
        u=np.subtract(base[j],base[i])/L
        F=facefn([*base[i][:2],0],u,(0,0,1))
        for l in range(n):
            a,b=L*l/n,L*(l+1)/n
            xt=l if i==0 else 7-l
            if n==4 and l in (1,2):
                if l==2:continue
                x=L/2
                st=[boxstep(x,.56,.196,.14,0,.037),boxstep(x,.56,.169,.114,-.024,.027)]
                plane(m,F,a,.11,L-a,.261,0,'olive')
                plane(m,F,a,.261,L-a,.407,0,'olive')
                mounting(m,F,a,.407,L-a,.739,0,'olive',st,'steel','iron')
                grips.append((F,x))
                continue
            stamp(F,a,.11,b,.739,'case'+str(3 if n==8 and xt==5 else (l+i)%3))
    p=shoulder
    def profile(z,a):return ring(a,a-.5,z,.04)
    for z,a in [(.756,.973),(.778,.973),(.787,.960),(.799,.976),(.931,.976),(.975,.962),(1,.94)]:
        q=profile(z,a)
        for i in range(8):
            j=(i+1)%8
            if i%2:
                m.face(strip(p,q,(i,j)),'steel',rect(.03,.1,.19,.61));continue
            def lerp(r,t):return interp(r[i],r[j],t)
            cuts=[0,.5,1] if i%4 else [0,.285,.5,.666,.709,1]
            if i==4:cuts=[1-t for t in cuts[::-1]]
            for l,h in zip(cuts,cuts[1:]):
                bottom=p[i][2]
                if h-l<.05:
                    tile='case3';uvs=rect(.36,.27+(bottom-.739)*1.35,.64,.27+(z-.739)*1.35)
                else:tile='lip';uvs=rect(0,max(0,(bottom-.739)/.261),1,min(1,(z-.739)/.261))
                m.face([lerp(p,l),lerp(p,h),lerp(q,h),lerp(q,l)],tile,uvs)
        p=q
    t=facefn((0,0,1),(1,0,0),(0,1,0))
    for i in range(8):
        stamp(t,-.9+i*.225,-.44,-.675+i*.225,.44,'case'+str(3 if i==5 else i%3))
    for i in [2,6]:
        m.face([p[i],p[i+1],t(.9 if i==2 else -.9,.44 if i==2 else -.44),t(.9 if i==2 else -.9,-.44 if i==2 else .44)],'olive',[(0,.01),(1,.01),(1,.6),(0,.6)])
    for F,x in grips:
        buckle(m,F,x,.536,.151,.082,.034,-.019,.012,'steel',.026,2)
        for s in [-1,1]:
            m.part()
            st=raised(m,F,x+s*.113,.64,.029,.019,-.022,.014,be=.005)
            press(m,F,st,'iron','nickel',base=(x-.18,.47,x+.18,.68))
    for side in [-1,1]:
        for sign in [-1,1]:
            # Toggle backing plate, two fixing screws, neck, over-centre lever
            F=facefn((.57*sign,side*.476,0),(-side,0,0),(0,0,1))
            m.part()
            st=[boxstep(0,.837,.087,.094,.001,.017),boxstep(0,.837,.081,.087,.015,.013)]
            press(m,F,st,'iron','open',base=(-.087,.743,.087,.931))
            face=st[-1][0]
            for i in [1,5]:
                a=face[i-1];b=face[i]
                b0=face[i-2];b1=face[(i+1)%8]
                panel(m,F,[b0,a,b,b1],'steel',(-.081,.75,.081,.924),.015)
            for a,b in [(-.081,-.041),(.041,.081)]:
                for y in [.787,.861]:
                    st=button(m,F,(.068 if a>0 else -.068),y+.013,.015,.010)
                    mounting(m,F,a,y-.024,b,y+.05,.015,'steel',st,'iron','nut')
            if side==1:
                st=[boxstep(0,.837,.039,.063,.015,.008),boxstep(0,.837,.039,.052,.037,.01)]
            else:
                st=[boxstep(0,.837,.037,.054,.015,.009),boxstep(0,.837,.034,.049,.033,.009),
                    boxstep(0,.839,.028,.046,.042,.007),boxstep(0,.841,.023,.042,.05,.007)]
            mounting(m,F,-.041,.763,.041,.911,.015,'iron',st,'steel','nickel')
            if side<0:buckle(m,F,0,.844,.055,.079,.019,.018,.05,'steel',.015,2)
def skid(m,w,d,z,h,angle=0,cx=0,cy=0,idx=0):
    # Machined deck, runners and bottom slats share all contact boundaries.
    m.part()
    def P(x,y,t):return (x*cos(angle)-y*sin(angle)+cx,x*sin(angle)+y*cos(angle)+cy,z+t)
    X=[-w/2,-w*.405,-w*.054,w*.054,w*.405,w/2]
    t=.032;b=.026
    for k,n in enumerate([3,7 if m.name=="pallets" else 10]):
        spans=[]
        for i in range(n):
            s=(d-.021*(n-1))/n if k else d*.14
            y=-d/2+i*(d-s)/(n-1);Y=y+s
            spans.append((y,Y))
            base=h-t if k else b
            top=h if k else 0
            step=base+(.019 if k else -.014)
            tile='wood'+str((i+3*idx+k)%6) if k else 'oak'
            profile=[(y,base),(y,step),(y+.011,top),(Y-.011,top),(Y,step),(Y,base)]
            for l in (-w/2,w/2):
                m.face([P(l,u,v) for u,v in profile],'end',[((u-y)/s,.5+(v-base)*10) for u,v in profile])
            for q,((u,v),(U,V)) in enumerate(zip(profile,profile[1:])):
                box=[(.03,.21,.97,.38),(.03,.38,.97,.49),(0,0,1,1),(.03,.49,.97,.57),(.03,.57,.97,.77)][q]
                if q==2 and not k:
                    for l in [-1,0]:
                        m.face([P(a,j,r) for a,j,r in [(l*w/2,u,v),((l+1)*w/2,u,v),((l+1)*w/2,U,V),(l*w/2,U,V)]],'oak',rect(*box))
                else:
                    m.face([P(x,j,r) for x,j,r in [(-w/2,u,v),(w/2,u,v),(w/2,U,V),(-w/2,U,V)]],tile if q==2 else 'oak',rect(*box))
            for l in (1,3):
                m.face([P(x,j,base) for x,j in rect(X[l],y,X[l+1],Y)],'oak',rect(.013,.02,.79,.982))
        for (_,y),(Y,_) in zip(spans,spans[1:]) if k else []:
            for l in (0,2,4):
                m.face([P(x,j,base) for x,j in rect(X[l],y,X[l+1],Y)],'oak',rect(.14,.21,.30,.79))
    # bevel the two fork recesses along each runner
    for i in [0,2,4]:
        a,B=X[i:i+2]
        profile=[(-d/2,b),(-.36*d,b),(-.32*d,b+.029),(-.097*d,b+.029),(-.07*d,b),
                 (.07*d,b),(.097*d,b+.029),(.32*d,b+.029),(.36*d,b),(d/2,b)]
        for x in [a,B]:
            for (u,v),(U,V) in zip(profile,profile[1:]):
                m.face([P(x,u,v),P(x,U,V),P(x,U,h-t),P(x,u,h-t)],'oak',[(.5+j/d,.2+(k-b)*6.2) for j,k in [(u,v),(U,V),(U,h-t),(u,h-t)]])
        for y in [-d/2,d/2]:
            m.face([P(x,y,t0) for x,t0 in rect(a,b,B,h-t)],'end')
        for l in [1,5]:
            for (u,v),(U,V) in zip(profile[l:l+3],profile[l+1:l+4]):
                m.face([P(a,u,v),P(B,u,v),P(B,U,V),P(a,U,V)],'oak',rect(.16,.2,.38,.8))
def pallets(m):
    for i,a in enumerate([0,.026,-.022,.035,-.03,.014]):
        skid(m,1.156,.964,i*.167,.164,a,.013*sin(i*3.6),.008*sin(i*4.5),i)
def cask(m,cx,cy,z0,angle,n,seed,trio=False):
    from mathutils.geometry import tessellate_polygon
    m.part()
    if m.hi:n*=3
    circ=[i*2*pi/n+angle for i in range(n)]
    prev=None
    levels=[(0,.293),(.013,.30),(.026,.298),(.035,.281),(.186,.28),
            (.267,.282),(.284,.298),(.302,.299),(.316,.282),(.435,.28),
            (.570,.282),(.587,.299),(.604,.299),(.622,.282),(.758,.282),
            (.868,.282),(.879,.298),(.895,.30),(.9,.292),(.899,.277),(.883,.27),(.872,.253)]
    if trio:levels=[v for i,v in enumerate(levels) if i not in [2,4,9,14,17,20]]
    if m.hi:
        orig=levels;levels=[orig[0]]
        for a,b in zip(orig,orig[1:]):
            if b[0]-a[0]>.1:
                for k in range(1,7):levels.append(interp(a,b,k/7))
            levels.append(b)
    for h,r in levels:
        pts=[]
        for i,t in enumerate(circ):
            dent=max(0,cos(t+1.15+seed))**13
            crease=max(0,cos(t-2.3-seed))**18
            dr=.036*dent*(.60+.40*sin(h*11))+.026*crease*(.55+.45*cos(12*h))
            edge=max(0,min(1,(h-.03)*6,(.87-h)*6))
            R=r-edge*(dr+.0028*(1+sin(3*t+h*13)))
            z=z0+h+edge*(.015*dent*sin(12*h)-.009*crease)
            pts.append((cx+R*cos(t),cy+R*sin(t),z))
        if prev is None:
            m.face(pts,'lid',[(.5+.49*cos(t),.5+.49*sin(t)) for t in circ])
        else:
            for i in range(n):
                j=(i+1)%n
                k='drum'+str(i//(n//2));x=(i%(n//2))/(n//2)
                st=rect(x,last/.9,x+2/n,h/.9)
                if h<=.035 or h>=.879 or last>.88:
                    k='steel' if h<=.035 or h==.883 else 'nickel'
                    st=rect(i/(n*.5)%1,.2,(i/(n*.5)%1)+2/n,.84)
                elif h==.872:
                    k='lid';st=[(.5+R*cos(t-angle)/.553,.5+R*sin(t-angle)/.553) for R,t in [(.27,circ[i]),(.27,circ[j]),(.253,circ[j]),(.253,circ[i])]]
                m.face(strip(prev,pts,(i,j)),k,st)
        prev=pts;last=h
    # A single lid with two real drawn bosses, crimped flanges and recessed plugs
    F=facefn((cx,cy,z0+.872),(cos(angle),sin(angle),0),(-sin(angle),cos(angle),0))
    loop=[(.253*cos(t-angle),.253*sin(t-angle)) for t in circ]
    paths=[loop]
    for x,r in [(-.1675,.042),(.175,.026)]:
        n0=(10 if trio else 16)*(3 if m.hi else 1)
        st=[(ellipse(x,0,r*scale,r*scale,n0),h) for scale,h in [(1.1,0),(1,.012),(.8,.017),(.68,.009),(.61,.021)]]
        if trio:st=st[:2]+st[3:]
        paths.append(st[0][0][::-1])
        press(m,F,st,'steel','plug')
    tris=tessellate_polygon([[Vector(p) for p in q] for q in paths])
    verts=sum(paths,[])
    for tri in tris:
        ps=[verts[i] if isinstance(i,int) else i for i in tri]
        panel(m,F,ps,'lid',(-.276,-.276,.276,.276))
def drum(m):
    cask(m,0,0,0,.25,54,.2)
def drumset(m):
    skid(m,1.30,1.30,0,.148)
    centers=[(-.306,-.25),(.306,-.25),(0,.28)]
    for i,(cx,cy) in enumerate(centers):
        cask(m,cx,cy,.15,[.31,-.78,1.52][i],38,i*2.6,True)
    m.part()
    loops=[]
    n=21 if m.hi else 8
    for r,z in [(.286,.557),(.298,.557),(.298,.639),(.286,.639)]:
        p=[]
        for k,(x,y) in enumerate(centers):
            for j in range(n+1):
                t=pi*(k*2/3+5/6+j*2/(3*n))
                p.append((x+r*cos(t),y+r*sin(t),z+.005*sin(3*t+k)))
        loops.append(p)
    for l in range(4):
        for i in range(len(p)):
            f=i%(n+1);box=(0,0,1,1) if f==n else (f/n,0,(f+1)/n,1)
            m.face(strip(loops[l],loops[(l+1)%4],(i,(i+1)%len(p))),'strap' if l in [1,3] else 'iron',rect(*box))
    F=facefn((-.044,-.55,.598),(1,0,0),(0,0,1))
    buckle(m,F,0,0,.089,.066,.021,0,.026,'steel',.018)
    m.part()
    st=raised(m,F,-.012,0,.018,.047,.002,.034,be=.006)
    press(m,F,st,'steel','nickel',base=(-.030,-.047,.006,.047))
def post(m,F,profile,seg=10,tile='steel',end='nut',phase=0):
    m.part()
    prev=None
    for row in profile:
        z,r=row[:2]
        circ=ellipse(0,0,r,r,seg*(3 if m.hi else 1),phase)
        pts=[F(a,b,z) for a,b in circ]
        if prev is None or row is profile[-1]:
            m.face(pts,end,planeuv(circ,(-r,-r,r,r)))
        if prev is not None:
            for i in range(len(pts)):
                k=row[2] if len(row)>2 else tile
                u=min(1,abs(last-z)*2+.10)
                j=(i+1)%len(pts)
                m.face(strip(prev,pts,(i,j)),k,[(0,.1),(0,.84),(u,.84),(u,.1)])
        prev=pts;last=z
def cabinet(m,F,x,y,w,h,d,t,k='steel',end=None,be=.01):
    m.part()
    stack=[boxstep(x,y,w,h,d,be),boxstep(x,y,w,h,t-be*.6,be),boxstep(x,y,w-.6*be,h-.6*be,t,be*.8)]
    press(m,F,stack,k,end,base=(x-w,y-h,x+w,y+h))
def container(m):
    # All four walls, roof and underside meet on the same edge network.
    def socket(F,x,y,w,h,turn=False):
        n=4 if not m.hi else 12
        def shape(r):
            return ellipse(x,y,r*(1.12 if turn else .91),r*(.94 if turn else 1.23),n*2,pi*.1)
        st=[(shape(.043),0),(shape(.035),-.011),(shape(.034),-.033)]
        mounting(m,F,x-w,y-h,x+w,y+h,0,'steel',st,'iron','iron')
    def wall(F,W,H,n,repeat):
        for j in range(n):
            l=-W+j*2*W/n;r=l+2*W/n
            # rolled trapezoidal section, flat at its seams
            pts=[(0,0),(.145,0),(.326,.052),(.366,.055),(.634,.055),(.674,.052),(.855,0),(1,0)]
            # Texel spacing follows the developed length of the sheet metal.
            arc={0:0.}
            for (u,h),(v,H0) in zip(pts,pts[1:]):arc[v]=arc[u]+hypot((v-u)*(r-l),H0-h)
            def coord(t,z,a):return F(l+t*(r-l),z,-.089+a)
            for y in [.16,H-.16]:
                for (t,d),(u,b) in zip(pts,pts[1:]):
                    m.face([F(l+t*(r-l),y),F(l+u*(r-l),y),coord(u,y,b),coord(t,y,d)],'iron' if y>.2 else 'frame',[(.11+.36*t,.84),(.11+.36*u,.84),(.11+.36*u,.17+b),(.11+.36*t,.17+d)])
            for (t,d),(u,b) in zip(pts,pts[1:]):
                for v in range(repeat):
                    y=.16+(H-.32)*v/repeat;Y=.16+(H-.32)*(v+1)/repeat
                    kk=v%2
                    a0=([0,1,1,0,1,0,0,0,1,1][j] if v==0 else [1,1,0,1,0,0,1,0,0,1][j])*.5
                    m.face([coord(t,y,d),coord(u,y,b),coord(u,Y,b),coord(t,Y,d)],'rust'+str(kk),rect(a0+arc[t]*.5/arc[1],0,a0+arc[u]*.5/arc[1],1))
        for s in [-1,1]:
            x=s*W
            for j in range(3):
                z=.16+j*(H-.32)/3;Z=.16+(j+1)*(H-.32)/3
                m.face([F(x,z),F(x,Z),F(x,Z,-.089),F(x,z,-.089)],'frame',rect(.04,.12,.953,.81))
    def frame(F,a,H,n,roof):
        low=.16;high=H-.16;A=a-.16
        for s in [-1,1]:
            for z in [.08,H-.08]:socket(F,s*(a-.08),z,.08,.08,roof)
            for j in range(3):
                z=low+j*(high-low)/3;Z=low+(j+1)*(high-low)/3
                plane(m,F,s*A,z,s*a,Z,0,'frame',[(0,.03),(0,.99),(1,.99),(1,.03)])
            for j in range(n):
                l=-A+2*A*j/n;r=-A+2*A*(j+1)/n
                z=0 if s<0 else high
                if n==3 and not roof and s<0 and j!=1:
                    # forklift ports in the lower frame
                    x=(l+r)*.5
                    st=[boxstep(x,.079,.167,.052,0,.011),boxstep(x,.079,.157,.042,-.012,.008),
                        boxstep(x,.079,.157,.042,-.178,.008)]
                    mounting(m,F,l,z,r,z+.16,0,'frame',st,'iron','iron')
                else:plane(m,F,l,z,r,z+.16,0,'frame')
    def doors(P):
        lo=.16;hi=2.34;A=1.04
        for s in [-1,1]:
            z=lo if s<0 else hi

            m.face([P(s*A,lo),P(s*A,hi),P(s*A,hi,-.095),P(s*A,lo,-.095)],'iron',rect(.21,0,.97,.73))
            # folded stiles along both edges of the leaf and rubber gasket
            st=[(0,-.095),(.017,-.095),(.03,-.073),(.119,-.073),(.136,-.094),(.908,-.094),(.927,-.073),(1.011,-.073),(1.023,-.095),(A,-.095)]
            for i,((u,d),(v,b)) in enumerate(zip(st,st[1:])):
                for z,Z in [(lo,.276),(2.224,hi)]:
                    m.face([P(s*u,z,d),P(s*v,z,b),P(s*v,Z,b),P(s*u,Z,d)],'frame' if i==4 else 'iron',rect(.15,.1,.88,.92))
                if i==4:continue
                for j in range(3):
                    z=.276+1.948*j/3;Z=.276+1.948*(j+1)/3
                    m.face([P(s*u,z,d),P(s*v,z,b),P(s*v,Z,b),P(s*u,Z,d)],'iron' if i in (0,8) else 'frame',[(0,.1),(0,.89),(1,.89),(1,.1)])
            for z in [lo,hi]:
                for (u,d),(v,b) in zip(st,st[1:]):
                    m.face([P(s*u,z,d),P(s*v,z,b),P(s*v,z),P(s*u,z)],'iron',rect(.12,.16,.96,.71))
            for j in range(5):
                l,r=sorted([s*.136,s*.908]);z=.276+j*.3896;Z=z+.3896
                st=[boxstep(s*.522,z+.1948,.369,.131,-.094,.024),
                    boxstep(s*.522,z+.1948,.363,.119,-.099,.019),
                    boxstep(s*.522,z+.1948,.341,.089,-.133,.015),
                    boxstep(s*.522,z+.1948,.331,.082,-.137,.015)]
                hole(m,P,l,z,r,Z,-.094,st[0][0],'door')
                press(m,P,st,'door',uvbox=(l,z,r,Z))
    for k,(a,b,v,n) in enumerate([(1.5,1.2,1,10),(1.2,1.5,1,8),(1.5,1.2,-1,10),(1.2,1.5,-1,8)]):
        F=facefn((0,-v*b,0) if k%2==0 else (v*b,0,0),(v,0,0) if k%2==0 else (0,v,0),(0,0,1))
        frame(F,a,2.5,3 if a>1.3 else 4,False)
        if k==3:doors(F)
        else:wall(F,a-.16,2.5,n,2)
    F=facefn((0,-1.2,2.5),(1,0,0),(0,1,0))
    frame(F,1.5,2.4,3,True)
    wall(F,1.34,2.4,10,2)
    F=facefn((0,0,0),(1,0,0),(0,1,0))
    for i in range(6):
        for j in range(4):
            plane(m,F,-1.5+i*.5,-1.2+j*.6,-1+i*.5,-.6+j*.6,0,'rust0')
    # Four cam rods, swaged collars and folding levers on the -X short face.
    P=facefn((-1.5,0,0),(0,-1,0),(0,0,1))
    for s in [-1,1]:
        for z in [.466,1.06,2.05]:
            # Forged hinge knuckles nest in the clearance of the door jamb.
            m.part()
            section=[(.986,-.071),(1.038,-.071),(1.038,-.017),(1.027,-.006),
                     (1.007,-.006),(.995,-.017),(.986,-.054)]
            loops=[]
            for h in [z-.071,z+.071]:
                pts=[P(s*u,h,d) for u,d in section]
                loops.append(pts);cap(m,pts,'steel',axes=(0,1))
            link(m,*loops,'steel',(.09,.12,.38,.84))
        for x0 in [.077,.965]:
            x=s*x0
            F=facefn(P(x,0,-.043),(1,0,0),(0,1,0))
            st=[(.169,.025)]
            for z in [.228,.749,1.25,1.75,2.272]:
                st+=[(z-.042,.017),(z-.032,.029,'iron'),(z+.032,.029,'steel'),(z+.042,.017,'iron')]
            st+=[(2.331,.025)]
            post(m,F,st,9,'nickel')
            start=s*(x0+(.030 if x0<.2 else -.030))
            x=start+(.172*s if x0<.2 else -.172*s)
            cabinet(m,P,x,.944,.182,.022,-.053,-.003,'steel','nickel',.012)
            # Bent keeper from the raised web of the door around the lever.
            outline=[(.907,-.058),(.921,-.058),(.921,-.001),(.971,-.001),(.971,-.092),(1.048,-.092),
                     (1.048,-.077),(.988,-.077),(.988,.005),(.978,.016),(.916,.016),(.907,.006)]
            m.part()
            arcs=[]
            for dx in [-.025,.025]:
                poly=[P(x+dx,z,d) for z,d in outline]
                m.face(poly,'steel',[(.08+(z-.9),.6+d*4) for z,d in outline])
                arcs.append(poly)
            link(m,*arcs,'steel',(.07,.23,.26,.79))
def barrier(m):
    # Sweep a chipped Jersey mould over eased fork ports. Geometry recedes at
    # broken arrises, retaining the casting draft through each spalled spot.
    rng=np.random.default_rng(58)
    ts=[(-1.1,0),(-1.075,0),(-1.036,0),(-.95,0),(-.809,0),(-.73,0),(-.712,.011),(-.697,.092),(-.683,.114),(-.657,.122),(-.453,.122),(-.425,.114),(-.409,.092),(-.394,.011),(-.376,0),(-.31,0),(-.19,0),(-.12,0),(0,0)]
    ts+= [(-x,z) for x,z in ts[-2::-1]]
    if m.hi:ts=sorted(ts+[(x+(X-x)*q/4,z+(Z-z)*q/4) for (x,z),(X,Z) in zip(ts,ts[1:]) for q in [1,2,3]])
    profile=[(0,.277),(.022,.3),(.15,.3),(.188,.292),(.212,.28),(.382,.191),(.412,.18),(.446,.175),(.718,.136),(.732,.135),(.954,.114),(.982,.101),(1,.072)]
    last=None
    for i,(x,t) in enumerate(ts):
        end=abs(x)>1.09
        chip=max(0,1-abs(x-.19)*12)+max(0,1-abs(x+.683)*32)
        both=[]
        for s in [-1,1]:
            p=[]
            for j,(z,y) in enumerate(profile):
                h=z
                if j==0:h=t
                if j==1:h=t+.016
                loss=(.023 if end else 0)
                if j in [1,2,3,4,10,11,12]:
                    loss+=rng.uniform(-.001,.003)+(chip*.014 if s<0 else .003)
                if end and j==0:h+=.02
                if end and j==1:h+=.018
                if j>=11:
                    h-=.018*end+chip*(.016 if s<0 else 0)+rng.uniform(0,.004)
                p.append((x,s*(y-loss),h))
            both.append(p)
            if i==0:continue
            prev=last[(s+1)//2]
            def u(k):
                return (k+1.1)/1.1 if x<=0 else k/1.1
            for j in range(1,len(p)):
                a,b,c,d=prev[j-1],p[j-1],p[j],prev[j]
                k='cast' if j<=9 else 'stripe'
                def v(z):return min(1,z/.735) if j<=9 else clamp((z-.732)/.268)
                m.face([a,b,c,d],k,[(u(k0[0]),v(k0[2])) for k0 in (a,b,c,d)])
        if i:
            for j in (0,-1):
                a,b,c,d=last[0][j],both[0][j],both[1][j],last[1][j]
                m.face([a,b,c,d],'cast',[(u(v[0]),.52+v[1]*1.5) for v in (a,b,c,d)])
        else:start=both
        last=both
    for l,r in [start,last]:
        for j in range(1,len(l)):
            pts=[l[j-1],r[j-1],r[j],l[j]]
            m.face(pts,'cast' if j<=9 else 'stripe',[(.5+y*.93,z/.735 if j<=9 else (z-.732)/.268) for x,y,z in pts])
def sandbags(m):
    rand=np.random.default_rng(781)
    def r(s=1):return rand.uniform(-s,s)
    def surface(x,y,level):
        return level*.248+(sin(x*3.8+.83*level+y*2.1)*.009+sin(5*y)*.006+.003*cos(5.2*x+y*1.5+level) if 0<level<4 else 0)
    for k in range(4):
        xs=[-1.199,-.612+r(.039),r(.046),.606+r(.051),1.199] if k%2==0 else [-1.193,-.885+r(.033),-.30+r(.044),.303+r(.054),.882+r(.03),1.193]
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            m.part()
            cx=(a+b)*.5;dx=(b-a)*.5-.004
            cy=r(.028);dy=.305+r(.012)-.005*k
            side=r(.045);lean=r(.046);skew=r(.031);phase=r(4)
            rings=[]
            # Hand-set runs around the tied corners, pinched seam and belly.
            front=[(-.954,-.72),(-.796,-.927),(-.56,-.988),(-.275,-1.01),(.0,-1.025),(.26,-1.02),(.577,-.975),(.824,-.917),(.956,-.738),(1,-.4),(.994,-.031),(.99,.36)]
            contour=front+[(-x,-y) for x,y in front]
            levels=[(0,.872,.813),(.062,.955,.934),(.255,.997,1),(.422,1,1),(.504,.982,.968),(.737,.993,.982),(.934,.958,.911),(1,.861,.828)]
            if k==3:
                levels=levels[:3]+levels[4:-1]+[(.973,.901,.859),(1,.885,.79),(1.078,.52,.442)]
            if m.hi:
                for _ in range(2):
                    contour=[q for v,w in zip(contour,contour[1:]+contour[:1]) for q in (v,interp(v,w,.5))]
                levels=[v for a0,b0 in zip(levels,levels[1:]) for v in (a0,interp(a0,b0,.5))]+[levels[-1]]
            n=len(contour);step=n//24
            for t,u,v in levels:
                loop=[]
                for i,(s,p) in enumerate(contour):
                    q=i/step
                    fold=sin(s*10+phase+p*5+t*5)*.011+sin(p*9-4*t+phase)*.01
                    corner=max(0,min(abs(s)-.75,abs(p)-.63))*4
                    seam=np.exp(-((t-.435)/.062)**2)*max(0,abs(s)-.4)
                    x=cx+dx*np.clip(s*u+(lean*p+skew)*(t-.5)+.04*fold+.06*seam*s,-1,1)
                    y=cy+dy*(v*p+side*s+skew*(t-.5))+fold+.016*cos(s*6+phase)*v+seam*.013*p
                    if m.hi:y+=.0035*sin(q*6+sin(11*t+phase))*sin(pi*t)
                    t0=t+sin(pi*t)*(.051*sin(s*7+phase+p*4)+corner*.084)+seam*(.11*sin(8*p+phase))
                    z=(1-t0)*surface(x,y,k)+t0*surface(x,y,k+1)
                    if k==3:z+=(.016*cos(x*8+y*5)+.012*sin(15*y+x*6)+.016*s*sin(phase)+.007*sin(s*6+phase))*t**2
                    if t>.06 and t<.94:y+=.008*cos(11*t+s*5+phase)*sin(7*p+phase)
                    if k==3 and t==.973:y+=.008*p
                    z+=(.0048 if k else .0)*(1-t)-(.0048 if k<3 else 0)*t
                    loop.append((x,y,z))
                if rings:
                    prev=rings[-1]
                    for i in range(n):
                        q=i/step;seg=q%12
                        pts=strip(prev,loop,(i,(i+1)%n))
                        if t<=1:
                            s0=(seg if seg<8 else seg-8)/(8 if seg<8 else 4)
                            s1=s0+1/step/(8 if seg<8 else 4)
                            f=(k+j+(q>=12)+int(seg>=8))%3
                            off=((j+2*k)%4)*.026
                            m.face(pts,'sack'+str(f),rect(off+s0*(.99-off),last,off+s1*(.99-off),t))
                        else:
                            m.face(pts,'cloth',[(clamp(.5+.532*(x-cx)/dx),clamp(.5+.526*(y-cy)/dy)) for x,y,z in pts])
                rings.append(loop);last=t
            cap(m,rings[0],'cloth')
            if k!=3:cap(m,rings[-1],'cloth')
            else:
                m.face(loop,'cloth',[(.5+.532*(x-cx)/dx,.5+.526*(y-cy)/dy) for x,y,z in loop])
def gold(m):
    # Welded cage. The holes are real through-holes and the rods share their roots with the tray.
    z0=.182;floor=.267;rim=1.239;end=1.30
    def ring4(w,d,z):return [(x,y,z) for x,y in rect(-w,-d,w,d)]
    base=ring4(.70,.45,z0)
    floorout=ring4(.70,.45,floor); floorin=ring4(.654,.404,floor)
    low=ring4(.70,.45,rim); high=ring4(.70,.45,end)
    inside=ring4(.654,.404,rim); lip=ring4(.654,.404,end)
    for w,d,z in [(.7,.45,z0),(.654,.404,floor)]:
        for i in range(2):
            for j in range(6):
                m.face([(a,b,z) for a,b in rect(w*(i-1),d*(j/3-1),w*i,d*((j+1)/3-1))],'steel')
    band(m,base,floorout,'steel',n=[2,1,2,1])

    band(m,low,high,'steel',.03,1,n=[2,1,2,1])
    band(m,high,lip,'steel',.72,.97)
    band(m,inside,lip,'steel',.18,.76)
    for i in range(4):
        j=(i+1)%4
        v=Vector(floorout[j])-Vector(floorout[i]);length=v.length;v.normalize()
        n=4 if i%2==0 else 1
        def pt(u,d,z):
            p=Vector(floorout[i])+u*v+d*Vector((-v.y,v.x,0));p.z=z
            return tuple(p)
        cuts=[0,.046]
        for l in range(n):
            center=(l+1)*length/(n+1)
            cuts.extend([center-.016,center+.016])
        cuts.extend([length-.046,length])
        for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
            if k%2==0:
                m.face([pt(u,0,z) for u,z in rect(a,floor,b,rim)],'steel',[(0,0),(0,1),(1,1),(1,0)])
                if k>0 and k<len(cuts)-2:
                    m.face([pt(u,.046,z) for u,z in rect(a,floor,b,rim)],'steel',[(0,.2),(0,.64),(1,.64),(1,.2)])
            else:
                for u in [a,b]:
                    m.face([pt(u,d,z) for d,z in rect(0,floor,.046,rim)],'steel',[(0,.11),(0,.46),(1,.46),(1,.11)])
                for z in (floor,rim):
                    m.face([pt(u,d,z) for u,d in rect(a,0,b,.046)],'steel',rect(0,.13,1,.54 if z==floor else .24))
    # Loaded truck wheels, with a flat bottom and crown.
    for x in [-.533,.533]:
        for y in [-.336,.336]:
            # hubs turn inside a stepped tire, separate from the fork
            F=facefn((x,y,.08),(1,0,0),(0,0,1))
            post(m,F,[(-.048,.046),(-.044,.069,'steel'),(-.032,.081,'tyre'),(.032,.081,'tyre'),(.044,.069,'tyre'),(.048,.046,'steel')],16,'tyre','wheel',pi/16)
            for s in [-1,1]:
                cabinet(m,F,0,.042,.036,.059,.049*s if s>0 else -.065,.066 if s>0 else -.049,'iron','steel',.012)
    rng=np.random.default_rng(81)
    # Individual cast bars. Die draft, rolled shoulders and an offset top course.
    for j in range(5):
        for i in range(4):
            for r in range(5):
                m.part()
                z=.269+.071*j
                x=(i-1.5)*(.301 if j<4 else .278)+rng.uniform(-.001,.001)
                y=(r-2)*(.134 if j<4 else .126)+rng.uniform(-.0008,.0008)
                w=.148 if j<4 else .136
                d=.065 if j<4 else .061
                angle=rng.uniform(-.006,.006)
                levels=[(0,0),(.056,.006),(.069,.016)]
                prev=None
                for h,e in levels:
                    poly=corners(w-e,d-e,.012-e*.44) if j==4 or m.hi else rect(-w+e,-d+e,w-e,d-e)
                    pts=[(x+u*cos(angle)-v*sin(angle),y+v*cos(angle)+u*sin(angle),z+h) for u,v in poly]
                    if prev is None:cap(m,pts,'gold')
                    else:
                        for u in range(len(pts)):
                            a,b=(0,1) if abs(pts[u-1][0]-pts[u][0])>.1 else (.12,.55)
                            m.face(strip(prev,pts,(u-1,u)),'gold',rect(a,last/.069,b,h/.069))
                    prev=pts;last=h
                cap(m,pts,'gold')
    for j,(x,y,h,r,angle) in enumerate([(-.397,-.043,.569,.18,-.13),(0,-.066,.635,.184,.09),(.397,.029,.544,.179,-.097)]):
        m.part()
        prev=None
        n=16
        levels=[(0,.796),(.051,.938),(.205,1),(.443,.938),(.604,.748),(.727,.374),(.752,.274),
                (.759,.334),(.809,.312),(.818,.254),(.931,.421),(1,.497),(.978,.324),(.872,.138)]
        for level,(u,f) in enumerate(levels):
            pts=[]
            for i in range(n):
                t=i*2*pi/n+angle
                z=.625+u*h
                if level>=10:z+=.023*sin(5*t-3*j)+.014*cos(3*t+3*j)
                if 2<=level<=5:z+=.017*cos(3*t+3*j+u*5)
                fold=(.006+.011*u)*(.65*cos(5*t+2.7*u)+sin(7*t+3*j-2*u))
                if level in (7,8):fold*=.22
                pts.append((x+cos(t)*(f*r+fold)+u*u*.047*(1-j),y+sin(t)*(f*.246+fold)+.024*u,z))
            if prev is None:cap(m,pts,'money',(.23,0,.73,.08))
            else:
                for i in range(n):
                    s=i%(n//2)/(n//2);t=s+2/n
                    tex='seal' if level in (7,8,9) else 'money'
                    st=rect(s,last,t,u) if tex=='money' else rect(.25,.25,.48,.64)
                    if i==12 and level in (5,6):
                        A,B,C,D=strip(prev,pts,(i,i+1))
                        def mapseal(a,b,d=0):
                            v=interp(interp(A,B,a),interp(D,C,a),b)
                            return (v[0],v[1]-.71*d,v[2]+.704*d)
                        if level==5:
                            st=[(ellipse(.5,.52,a,b,28 if m.hi else 12),d) for a,b,d in [(.49,.245,0),(.69,.276,.012),(.61,.236,.02)]]
                            mounting(m,mapseal,0,0,1,1,0,'money',st,'seal','seal',(-4,-.604/.123,4,(1-.604)/.123))
                        else:
                            for a,b,k in [(0,.26,'money'),(.26,.74,'seal'),(.74,1,'money')]:
                                plane(m,mapseal,a,0,b,1,0,k,rect(.5+a*.125,last,.5+b*.125,u))
                    else:m.face(strip(prev,pts,(i,(i+1)%n)),tex,st)
            last=u;prev=pts
        cap(m,pts,'iron',(.14,.22,.45,.61))
