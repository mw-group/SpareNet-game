"""Dimensions in mm. The rim, joinery, stretcher sockets and ironwork share vertices."""
import bpy,bmesh
import math
from math import pi,sin,cos
import numpy as np
from mathutils.bvhtree import BVHTree

# Atlas rectangles, measured from upper left. Repeated parts use the same charts.
charts=dict(deck=(7,7,442,792),red=(461,7,270,263),blue=(745,7,270,263),
    black=(461,282,270,263),grip=(745,282,202,263),ply=(959,282,56,263),
    leg=(461,557,250,242),post=(723,557,138,140),under=(873,557,142,140),
    cove=(723,709,292,41),shadow=(723,762,208,37),sole=(943,762,20,37),cap=(975,762,15,37),
    bracket=(1002,762,15,37),butt=(461,282,33,25),
    rim=(7,811,1008,32),long=(7,855,1008,75),short=(7,942,492,75),rail=(511,942,504,75))
def uv(name,u,v):
    x,y,w,h=charts[name]
    assert -.00001<=u<=1.00001 and -.00001<=v<=1.00001,(name,u,v)
    return ((x+w*u)/1024,1-(y+h*v)/1024)

class Surface:
    def __init__(self):
        self.idx={}
        self.faces=[]
        self.uvs=[]
    def add(self,poly,coords):
        ids=[self.idx.setdefault(tuple(round(float(c),6) for c in p),len(self.idx)) for p in poly]
        assert len(set(ids))==len(ids) and len(ids)==len(coords)
        self.faces.append(ids)
        self.uvs.extend(coords)
    def patch(self,a,b,c,d,name,u0,v0,u1,v1):
        self.add([a,b,c,d],[uv(name,u0,v0),uv(name,u1,v0),uv(name,u1,v1),uv(name,u0,v1)])
    def finish(self,material):
        me=bpy.data.meshes.new('hard')
        me.from_pydata((np.array(list(self.idx))/1000).tolist(),[],self.faces)
        layer=me.uv_layers.new(name='UVMap')
        layer.uv.foreach_set('vector',np.array(self.uvs,'f').ravel())
        me.update()
        bm=bmesh.new()
        bm.from_mesh(me)
        bm.normal_update()
        errors=[tuple(round(v,4) for v in e.verts[0].co) for e in bm.edges if not e.is_manifold]
        assert not errors,errors[:30]
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        collisions=[(x,y) for x,y in tree.overlap(tree) if x<y and not set(bm.faces[x].verts)&set(bm.faces[y].verts)]
        print('Mesh',len(bm.verts),len(bm.faces),'volume',bm.calc_volume(),'intersections',len(collisions),'min tri',min(f.calc_area() for f in bm.faces)*1e6)
        assert all(e.is_contiguous for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        for pair in collisions[:8]:print([[list(map(lambda a:round(a*1000),v.co)) for v in bm.faces[f].verts] for f in pair])
        assert not collisions
        assert min(f.calc_area() for f in bm.faces)>1e-10
        # Keep hard boundaries at joinery, smooth over the turned profiles.
        for f in bm.faces:f.smooth=True
        for e in bm.edges:e.smooth=e.calc_face_angle()<math.radians(52)
        bm.to_mesh(me)
        bm.free()
        me.update()
        me.materials.append(material)
        ob=bpy.data.objects.new('hard',me)
        bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        return ob

# Octagonal timber section. Consecutive rows trace the splay, foot and shoulder.
profile=[(0,689,1229,49,14),(12,687,1226,59,16),(83,675,1207,59,16),
         (96,673,1204,53,16),(177,663,1181,50,14),(238,653,1164,49,14),
         (330,642,1145,48,14),(412,637,1134,51,15),(555,637,1130,61,17),(693,642,1137,76,20)]
# A B C D E F G H
legS=[0,24,124,148,248,272,372,396,496]
def section(z,x,y,r,b,sx=1,sy=1):
    k=r-b
    return [(sx*(x+i),sy*(y+j),z) for i,j in [(r,k),(k,r),(-k,r),(-r,k),(-r,-k),(-k,-r),(k,-r),(r,-k)]]
# indices 3->4 accept the short-side beam, 5->6 receive rail and apron
def table():
    M=Surface()
    corners=[(1,1),(-1,1),(-1,-1),(1,-1)]
    legs={}
    for sx,sy in corners:
        L=[section(*p,sx,sy) for p in profile]
        legs[sx,sy]=L
        for row,(a,b) in enumerate(zip(L,L[1:])):
            for i in range(8):
                if (row>=7 and i in (3,5)) or (row==4 and i==5):continue
                j=(i+1)%8
                M.patch(a[i],a[j],b[j],b[i],'leg',legS[i]/496,1-a[i][2]/693,legS[i+1]/496,1-b[i][2]/693)
        M.add(L[0],[uv('sole',.5+(abs(x)-689)/98,.5+(abs(y)-1229)/98) for x,y,z in L[0]])
    # flowing arched aprons bridging the leg openings.
    for long in (True,False):
        k=1 if long else 0
        i,j=(5,6) if long else (4,3)
        extent=1083 if long else 586
        for sign in (-1,1):
            q={}
            for end in (1,-1):
                L=legs[sign,end] if long else legs[end,sign]
                for side,h in enumerate((i,j)):
                    arc=[L[7][h]]
                    for offset,z in [(34,484),(100,536),(192,555)]:
                        f=(z-412)/143
                        width=36+8*f
                        x=(637+width*(side*2-1)) if long else (1134-4*f+width*(side*2-1))
                        r=extent-offset
                        arc.append((sign*x,end*r,z) if long else (end*r,sign*x,z))
                    q[end,side]=(L[9][h],L[8][h],arc)
            def beam(points,side):
                if side: M.add(points,[uv('long' if long else 'short',.5+p[k]/(extent*2),(693-p[2])/281) for p in points])
                else: M.add(points,[uv('shadow',.5+p[k]/(extent*2),(693-p[2])/281) for p in points])
            for side in (0,1):
                a,b,arc=q[1,side]
                c,d,arc2=q[-1,side]
                beam([a,c,d,arc2[-1],arc[-1],b],side)
                for jnt,curve in [(b,arc),(d,arc2)]:
                    for t in range(3):beam([jnt,curve[t],curve[t+1]],side)
            for e in (1,-1):
                a=q[e,0][2]
                b=q[e,1][2]
                for t in range(3):
                    M.patch(a[t],a[t+1],b[t+1],b[t],'cove',t*.075,0,(t+1)*.075,1)
            M.patch(q[1,0][2][-1],q[-1,0][2][-1],q[-1,1][2][-1],q[1,1][2][-1],'cove',.225,0,1,1)
    # Shaped stretchers are welded into the two mortises, with chamfers that die out at both ends.
    for sign in (1,-1):
        rails={}
        for end in (1,-1):
            L=legs[sign,end]
            a=[L[4][5],L[4][6],L[5][6],L[5][5]]
            y,x,w,h=957,657,24,28
            b=[(sign*(x+dx),end*y,208+dz) for dx,dz in [(-w+9,-h),(w-9,-h),(w,-h+9),(w,h-9),(w-9,h),(-w+9,h),(-w,h-9),(-w,-h+9)]]
            def rail(P,v):
                M.add(P,[uv('rail',.5+p[1]/2262,s/8) for p,s in zip(P,v)])
            for t in range(4):
                u=2*t
                rail([a[t],a[(t+1)%4],b[u+1],b[u]],[max(0,u-.5),u+1.5 if t<3 else 8,u+1,u])
                rail([a[(t+1)%4],b[(u+2)%8],b[u+1]],[u+1.5 if t<3 else 8,u+2,u+1])
            rails[end]=b

        b,c=rails[1],rails[-1]
        for t in range(8):
            j=(t+1)%8
            rail([b[t],c[t],c[j],b[j]],[t,t,t+1,t+1])
    # Rounded slab, tangency points aligned across bevels. Two sockets are left open.
    edge=[]
    for z,d in [(693,11),(705,0),(749,0),(762,13)]:
        ring=[]
        for n,(sx,sy) in enumerate(corners):
            for j in range(5):
                ang=pi*.5*(n+j/4)
                ring.append((sx*698.5+(89-d)*cos(ang),sy*1306+(89-d)*sin(ang),z))
            if n%2: ring.extend([(sx*(787.5-d),sy*34,z),(sx*(787.5-d),-sy*34,z)])
        edge.append(ring)
    def below(P,k=1):
        M.add(P,[uv('under',.5+x/1575*k,.5+y/2790*k) for x,y,z in P])
    # Close interior and exterior underside up to the apron shoulders.
    inn=[]
    for n,key in enumerate(corners):
        L=legs[key][-1]
        K=legs[corners[(n+1)%4]][-1]
        O=[L[i] for i in [6,7,0,1,2,3]]
        inn.extend([L[5],L[4]] if n%2==0 else [L[4],L[5]])
        if n%2: O.reverse()
        idx=[0,5,12,17][n]
        a=edge[0][idx:idx+5]
        below([*a,O[3],O[2]])
        extra=edge[0][idx+5:idx+7] if n%2 else []
        below([a[-1],*extra,edge[0][(idx+5+len(extra))%24],*[K[h] for h in ([0,7,6] if n%2 else [1,2,3])],*O[3:][::-1]])
    below(inn,.89)
    V=[1,.845,.20,0]
    s=np.array([np.linalg.norm(np.subtract(edge[1][(i+1)%24],p)) for i,p in enumerate(edge[1])])
    s=np.cumsum([0,*s[:12]])/sum(s[:12])
    for j,(a,b) in enumerate(zip(edge,edge[1:])):
        for i in range(24):
            if j==1 and i%12==10:continue
            k=(i+1)%24
            M.patch(a[i],a[k],b[k],b[i],'rim',s[i%12],V[j],s[i%12+1],V[j+1])
    M.add(edge[-1],[uv('deck',.5+x/1549,.5-y/2764) for x,y,z in edge[-1]])
    # Cast bracket and post rise directly out of the break in the rim.
    for sx in (1,-1):
        def base(z):
            return [(sx*x,y,z) for x,y in [(787.5,-34),(825,-34),(837.5,-22),(837.5,22),(825,34),(787.5,34)]]
        a,b=base(705),base(749)
        M.add(a,[uv('bracket',(abs(x)-787.5)/50,.5+y/68) for x,y,z in a])
        f=[0,.235,.317,.558,.64,.875]
        for i in range(5):
            M.patch(a[i],a[i+1],b[i+1],b[i],'post',f[i],1,f[i+1],166/210)
        def ring(z,r):
            return [(sx*(811+r*cos((i-3.5)*pi/4)),r*sin((i-3.5)*pi/4),z) for i in range(8)]
        rings=[ring(*zr) for zr in [(768,22),(861,16.8),(871,26.5),(890,28.55),(907,21),(915,9.5)]]
        c=rings[0]
        def pjoin(ind,js):
            M.add([b[t] for t in ind]+[c[t%8] for t in js],[uv('post',f[t],166/210) for t in ind]+[uv('post',t/8,147/210) for t in js])
        pjoin([0],[1,0])
        for i in range(5):pjoin([i,i+1],[i+2,i+1])
        pjoin([5],[7,6])
        M.patch(b[5],b[0],c[0],c[7],'post',.875,166/210,1,147/210)
        for l,h in zip(rings,rings[1:]):
            for i in range(8):
                k=(i+1)%8
                M.patch(l[i],l[k],h[k],h[i],'post',i/8,(915-l[i][2])/210,(i+1)/8,(915-h[i][2])/210)
        M.add(rings[-1],[uv('cap',.50+(abs(x)-811)/19,.5+y/19) for x,y,z in rings[-1]])
    return M

# One paddle pattern. The five blade contours turn into a single rounded grip.
gripZ=[38,30,21,9,-10,-36,-50,-59,-65,-68]
gripX=[41.0,26.0,18.8,15.1,14.4,18,19.7,18.8,15.9,10.5]
gripY=[8.6,10.2,12,13.25,13.1,12.9,13,12.1,10,7.8]
outline=np.array([(41,38),(50.9,43.6),(60.5,51.2),(68.4,60.8),(74.8,72.2),(79.1,85.6),
    (81.3,99.8),(81.74,114.5),(80.6,129.6),(77.2,144.5),(71.5,158.3),(63.65,170.8),
    (53.8,181.5),(42.4,190.2),(29.5,196.7),(15.2,200.8),(0.0,202.2)])
def resample(control,n):
    pts=np.vstack((control[0]*2-control[1],control,[-control[-2,0],control[-2,1]]))
    curve=[]
    for val in np.linspace(0,len(control)-1,n+1)[:-1]:
        i=int(val)
        t=val-i
        a,b,c,d=pts[i:i+4]
        curve.append(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*b-3*c+d-a))))
    curve.append(control[-1])
    return np.array(curve)
N=20
outline=resample(outline,N)
outline[1:,0]*=81.73904568/outline[:,0].max()
inset=outline.copy()
for i,pt in enumerate(outline):
    dx,dz=outline[min(N,i+1)]-outline[max(0,i-1)]
    inset[i]+=np.array([-dz,dx])*2.9/np.hypot(dx,dz)
inset[0]=[38.1,38]
inset[N]=[0,199.3]
def bat(index):
    M=Surface()
    def band(points,d):
        return [(sgn*x,d,z) for sgn,seq in [(-1,points),(1,points[-2::-1])] for x,z in seq]
    bands=[band(inset,-8.6),band(outline,-5.5),band(outline,5.5),band(inset,8.6)]
    v=np.r_[0,np.cumsum(np.linalg.norm(np.diff(outline,axis=0),axis=1))]
    v=v/v[-1]
    def face(poly,back):
        M.add(poly,[uv('black' if back else ('blue' if index else 'red'),.5+(-1 if back else 1)*x/164,(202.2-z)/164.2) for x,y,z in poly])
    for j,(a,b) in enumerate(zip(bands,bands[1:])):
        for i in range(2*N):
            quad=[a[i],a[i+1],b[i+1],b[i]]
            if j in (0,2):face(quad,j==2)
            else:
                ix=[i,i+1,i+1,i]
                if i==0:
                    quad.append((-41,0,38))
                    ix.append(0)
                elif i==2*N-1:
                    quad.insert(2,(41,0,38))
                    ix.insert(2,2*N)
                M.add(quad,[uv('ply',.5+p[1]/11,v[min(t,2*N-t)]) for p,t in zip(quad,ix)])
    rows=sections()
    face(bands[0]+rows[0][3:8][::-1],False)
    face(bands[3]+rows[0][13:18],True)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(20):
            k=(i+1)%20
            u0=(i%10)/10
            u1=u0+.1
            v0,v1=(38-a[0][2])/106,(38-b[0][2])/106
            p=[a[i],a[k],b[k],b[i]]
            tex=[uv('grip',u0,v0),uv('grip',u1,v0),uv('grip',u1,v1),uv('grip',u0,v1)]
            for tri in [(0,1,2),(0,2,3)]:
                M.add([p[h] for h in tri],[tex[h] for h in tri])
    M.add(rows[-1],[uv('butt',.5+x/21,.5+y/15.6) for x,y,z in rows[-1]])
    return M

def sections():
    rows=[]
    for j,(z,w,d) in enumerate(zip(gripZ,gripX,gripY)):
        row=[]
        t=min(1,j/2)
        for i in range(20):
            a=i*math.pi/10
            # Rectilinear shoulders gradually soften to a comfortable oval.
            dx=[-w,-w,-(w-2.9),-.67*w,-.34*w,0][min(i%10,10-i%10)]
            dy=[0,-5.5,-8.6,-8.6,-8.6,-8.6][min(i%10,10-i%10)]
            xx=-math.copysign(abs(cos(a))**.82,cos(a))*w
            yy=-math.copysign(abs(sin(a))**.78,sin(a))*d
            x=xx*t+math.copysign(abs(dx),xx)*(1-t)
            y=yy*t+math.copysign(abs(dy)*d/8.6,yy)*(1-t)
            row.append((x,y,z))
        rows.append(row)
    return rows
