"""Millimetre profiles and swept blades for both versions of the Windbend wheel."""
import bpy, bmesh
import math
from math import cos,sin,pi,radians
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

# Atlas coordinates are in pixels from the top left. The two half turns meet at
# the poles of the wheel. The face on the other side reuses every colour sample.
def crown(a,x):
    return (8+1008*a/180, 83+{0:0,37:37,66:75}[abs(x)]*np.sign(x))
def flank(a,y):
    return (8+1008*a/180,340+y)
def hub(a,r):
    return (208+r*cos(radians(a))*200/130,810-r*sin(radians(a))*200/130)
def barrel(a,x):
    return (426+590*a/360,630+26*x/48)
def bell(a,x):
    return (426+590*(a+12)/360,672+34*(68-x)/88)
def panel(a,r):
    return (426+590*a/360,920+96*(212-r)/100)
def blade(i,u,v):
    return (426+121*i+106*u,722+114*v)
def inside(i,u,v):
    return (426+121*i+106*u,852+52*v)

class Casting:
    def __init__(self):
        self.points=[]
        self.faces=[]
        self.uvs=[]
        self.edges=set()
    def point(self,x,r,a):
        self.points.append((x/1000,r*cos(radians(a))/1000,r*sin(radians(a))/1000))
        return len(self.points)-1
    def face(self,chart,*corners):
        inds=[];uvs=[]
        for i,u,v in corners:
            inds.append(i)
            x,y=chart(u,v)
            uvs.append((float(x/1024),float(1-y/1024)))
        self.faces.append(inds)
        self.uvs.append(uvs)
    def join(self,chart,line1,line2):
        # Connect two different resolutions on a shared parameter interval.
        i=j=0
        while i<len(line1)-1 or j<len(line2)-1:
            a=line1[i]; b=line2[j]
            da=line1[i+1][1] if i<len(line1)-1 else 1e9
            db=line2[j+1][1] if j<len(line2)-1 else 1e9
            if abs(da-db)<1.e-5:
                self.face(chart,a,line1[i+1],line2[j+1],b)
                i+=1;j+=1
            elif da<db:
                self.face(chart,a,line1[i+1],b)
                i+=1
            else:
                self.face(chart,a,line2[j+1],b)
                j+=1
    def ring(self,x,r,n,offset=0,sharp=False):
        pts=[self.point(x,r,offset+i*360/n) for i in range(n)]
        if sharp:
            for a,b in zip(pts,pts[1:]+pts[:1]):
                self.edges.add(tuple(sorted([a,b])))
        return pts
    def mesh(self):
        m=bpy.data.meshes.new('wheel')
        m.from_pydata(self.points,[],self.faces)
        m.update()
        assert not m.validate()
        uv=m.uv_layers.new(name='UVMap')
        for f,uvs in zip(m.polygons,self.uvs):
            for li,st in zip(f.loop_indices,uvs):
                uv.data[li].uv=st
        for e in m.edges:
            if tuple(sorted(e.vertices)) in self.edges: e.use_edge_sharp=True
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.normal_update()
        # A sharp change of direction occurs at the rim, brake bell and port walls.
        for e in bm.edges:
            if e.calc_face_angle()>radians(47):e.smooth=False
        for f in bm.faces:f.smooth=True
        if bm.calc_volume(signed=True)<0:
            bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        bm.faces.ensure_lookup_table()
        bm.faces.index_update()
        tree=BVHTree.FromBMesh(bm)
        pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
        print('faces',len(bm.faces),'points',len(bm.verts),'minimum edge mm',1000*min(e.calc_length() for e in bm.edges),'overlap',pairs[:4])
        assert not pairs
        assert min(e.calc_length() for e in bm.edges) >= .010
        bm.to_mesh(m)
        bm.free()
        m.update()
        obj=bpy.data.objects.new('wheel',m)
        bpy.context.collection.objects.link(obj)
        return obj

def row(pts,offset,v,start=0):
    n=len(pts)
    return [(pts[(i+start)%n],offset+i*360/n,v) for i in range(n+1)]
def halves(pts,k,v):
    n=len(pts)//2
    return [(pts[(k*n+j)%(2*n)],180*j/n,v) for j in range(n+1)]
def make(spinning=False):
    c=Casting()
    # The tyre, bead and casting are made by continuing the same loops.
    belt=c.ring(0,330.078125,36)
    rims={}; inners={}; roots={}; blades={}
    for s in [1,-1]:
        ride=c.ring(s*37,324,36)
        shoulder=c.ring(s*66,302,36)
        bead=c.ring(s*57,245,30,sharp=True)
        rim=rims[s]=c.ring(s*48,212,30,sharp=True)
        for k in [0,1]:
            ch=lambda a,x: (crown(a,x)[0],crown(a,x)[1]+166*k)
            c.join(ch,halves(belt,k,0),halves(ride,k,s*37))
            c.join(ch,halves(ride,k,s*37),halves(shoulder,k,s*66))
            side=lambda a,v:(flank(a,v)[0],flank(a,v)[1]+132*k)
            c.join(side,halves(shoulder,k,0),halves(bead,k,73))
            c.join(side,halves(bead,k,73),halves(rim,k,116))

        # Raised axle boss and machined brake bell, sharing a polar projection.
        axle=c.ring(s*80.078125,43,8,6,True)
        disc=c.ring(s*68,130,20,6,True)
        hubline=row(disc,-12,68,-1)
        if spinning:
            base=inners[s]=c.ring(s*20,112,20,6,True)
            land=row(base,-12,20,-1)
        else:
            # Omit five occluded control points behind the bell. The open
            # blades use those points for curvature on their exposed edges.
            ph=[6+i*18 for i in range(-1,19) if i%4!=2]
            base=inners[s]=[c.point(s*20,112,b) for b in ph]
            land=[(pt,b,20) for pt,b in zip(base,ph)]+[(base[0],348,20)]
        c.face(hub,*row(axle,6,43)[:-1])
        c.join(hub,row(axle,6,43),row(disc,6,130))
        c.join(bell,hubline,land)
        if spinning:
            # The rolling wheel turns the blade envelope into a dished annulus.
            join=c.ring(s*23,212,20,6)
            c.join(barrel,row(rim,0,s*48),row(join,0,s*23))
            outer=row(join,0,212)
            inner=row(base,0,112)
            for j in range(20):
                # Same diagonal as the analytic correction in enamel.motion.
                c.face(panel,outer[j],outer[j+1],inner[j+1])
                c.face(panel,outer[j],inner[j+1],inner[j])
            continue
        for i in range(5):
            a=i*72
            rr=lambda j:rim[(i*6+j)%30]
            bb=lambda j:base[(i*3+j+1)%15]
            p=lambda x,r,b:c.point(s*x,r,a+b)
            # The leading edge sweeps back along the inner arc of the rim.
            D=roots[s,i]=[p(22,212,19),p(30,212,36),p(22,212,51)]
            E=[p(21,194,7.5),p(21,194,41)]
            C=[p(21,176,-.5),p(21,175,31)]
            B=[p(19,151,-6.5),p(19,148,23.5)]
            A=[bb(-1),bb(0),bb(1)]
            def painted(*corners):
                def project(pt):
                    _,y,z=c.points[pt]
                    ang=radians(a)
                    return (pt,((y*cos(ang)+z*sin(ang))*1000-98)/112,((z*cos(ang)-y*sin(ang))*1000+28)/204)
                c.face(lambda u,v:blade(i,u,v),*(project(pt[0]) for pt in corners))
            lo=[(A[0],0,0),(B[0],0,.23),(C[0],0,.46),(E[0],0,.69),(D[0],0,1)]
            hi=[(A[2],1,0),(B[1],1,.23),(C[1],1,.46),(E[1],1,.69),(D[2],1,1)]
            J=(A[1],.5,0)
            K=(D[1],.5,1)
            for edge in (lo,hi):
                painted(J,edge[0],edge[1])
                painted(K,edge[3],edge[4])
            painted(J,lo[1],hi[1])
            painted(lo[1],lo[2],hi[2],hi[1])
            painted(lo[2],lo[3],hi[3],hi[2])
            painted(K,hi[3],lo[3])
            blades[s,i]=lo,hi
            t=[(rr(k),a+12*k,s*48) for k in range(1,6)]
            q=[(D[0],a+19,s*22),(D[1],a+36,s*30),(D[2],a+51,s*22)]
            c.face(barrel,t[0],t[1],q[0])
            for j in range(2):
                c.face(barrel,t[1+j],t[2+j],q[j+1],q[j])
            c.face(barrel,t[3],t[4],q[2])
    if spinning: return c.mesh()
    # Join the opposed contours through every open port. There are no caps
    # at the blade ends, under the disc, or inside the tyre.
    for i in range(5):
        a=i*72
        for side in range(2):
            left=blades[1,i][side];right=blades[-1,i][side]
            def wall(v,t):return inside(i,v,t)
            for j in range(4):
                c.face(wall,(left[j][0],left[j][2],0),(left[j+1][0],left[j+1][2],0),
                            (right[j+1][0],right[j+1][2],1),(right[j][0],right[j][2],1))
        def trim(s):
            return [(rims[s][(6*i+j)%30],a+12*j,s*48) for j in (0,1)]+[(roots[s,i][0],a+19,s*22)]
        c.join(barrel,trim(1),trim(-1))
        def trim2(s):
            return [(roots[s,i][2],a+51,s*22)]+[(rims[s][(6*i+j)%30],a+12*j,s*48) for j in (5,6)]
        c.join(barrel,trim2(1),trim2(-1))
        def back(s):
            return [(inners[s][(3*i+2)%15],a+24,s*20),
                    (inners[s][(3*i+3)%15],a+60,s*20)]
        c.join(bell,back(1),back(-1))
    return c.mesh()
