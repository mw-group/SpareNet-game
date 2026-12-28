"""Lofted in millimetres. Only the cushion and drop profiles affect the outline.
Each quadrant contains one side-pocket jaw and two corner-pocket jaws."""
import math
from math import sin,cos,radians,sqrt
from mathutils import Vector, geometry
import numpy as np
import bpy,bmesh
# Rows are X,Y in the local coordinates of the half-cushion. X increases
# along the rail away from the pocket. Y increases away from the field.
# Left hand section = inside (ball contact), right = outside (rebate).
Z=[0,9,29.5,36.5,40.6]
SIDE=[
 [(89,16),(80,17),(74,20),(70,26),(69,34),(70,41),(75,46),(82,48),(90,48)],
 [(85,10),(76,11),(70,15),(66,23),(65,33),(66,42),(71,48),(79,50),(88,50)],
 [(81,0),(73,2),(68,7),(65,15),(62,29),(61,40),(64,47),(71,51),(83,51)],
 [(82,1),(75,3),(70,8),(67,16),(64,30),(64,40),(67,46),(73,49),(84,49)],
 [(85,7),(79,9),(75,13),(72,21),(70,30),(70,37),(73,42),(79,44),(87,44)]]
CORNER=[
 [(107,16),(98,17),(89,20),(78,25),(67,31),(60,37),(60,43),(67,47),(76,48)],
 [(104,10),(95,11),(85,15),(73,22),(61,30),(54,37),(54,45),(60,49),(72,50)],
 [(100,0),(91,2),(84,6),(70,17),(55,29),(48,38),(48,46),(54,50),(68,51)],
 [(101,1),(92,3),(85,7),(71,18),(57,29),(51,38),(51,45),(57,48),(70,49)],
 [(103,7),(96,9),(89,13),(76,22),(64,31),(59,37),(59,41),(64,43),(74,44)]]
# UVs in pixels in one 512^2 dye block. The straight rail, its turn and the
# underside share space by reusing patches via exact mirrored cuts.
FAN=[(0,-1),(0,-1),(-.065,-1),(-.355,-.938),(-.657,-.753),(-.759,-.65),(-.876,-.482),(-1,-.15)]
OUTER=[506,331,312,302,293,283]
VI=[254,263,278,285,292]
VO=[350,356,366,372,378]
CROWN=[(506,292),(106,292),(91,292),(82,294),(76,298),(67,309),(59,320),(56,327),(57,332),(64,336),(78,337),(106,337),(506,337)]
TOP=[(635,20,42),(116,20,42),(635,32,42),(116,32,42)]
RIMV=[390,396,412,419]
def extended(p):
    return [(635,p[0][1]),(116,p[0][1])]+p+[(116,p[-1][1]),(635,p[-1][1])]
def outline(corner,shrink):
    # True drop circles R60 and R62. Rounding on the top and reverse
    # folds the cloth into the throat of each pocket.
    pts=[]
    for k in range(9):
        a=radians(-45+67*k/8 if corner else -90+74*k/8)
        r=(62 if corner else 60)+shrink
        pts.append(((-22 if corner else 0)+r*cos(a),(22 if corner else 66)+r*sin(a)))
    if corner:
        pts+= [(34+shrink,52-shrink*.35),(37+shrink,58-shrink*.85),(46+shrink*.6,60-shrink)]
    else:
        pts+= [(60+shrink,55-shrink*.7),(65+shrink*.8,59-shrink*.95),(74+shrink*.4,60-shrink)]
    return pts+[(116,60-shrink),(635,60-shrink)]

class Pattern:
    def __init__(self):
        self.verts={}
        self.faces=[]
        self.uvs=[]
    def face(self,points,uv):
        ids=[self.verts.setdefault(tuple(round(float(x),6) for x in p),len(self.verts)) for p in points]
        assert len(set(ids))==len(ids)
        self.faces.append(ids)
        self.uvs.append(uv)
    def fill(self,points,uv):
        # Constrained Delaunay, retaining every collinear stitch on the boundary.
        assert len(points)==len(uv)
        vv=[Vector(p[:2]) for p in points]
        out,e,f,ids,_,_=geometry.delaunay_2d_cdt(vv,[],[list(range(len(vv)))],1,0.0001)
        assert len(out)==len(vv) and len(f)==len(vv)-2, (len(out), len(f),points)
        for tri in f:
            order=[ids[i][0] for i in tri]
            self.face([points[i] for i in order],[uv[i] for i in order])
    def join(self,a,b,ua,ub):
        for i in range(len(a)-1):
            self.face([a[i],a[i+1],b[i+1],b[i]],[ua[i],ua[i+1],ub[i+1],ub[i]])
    def half(self,kind,signx,signy):
        corner=kind!=0
        def place(s,t,z):
            x,y=[(s,635+t),(1270-s,635+t),(1270+t,635-s)][kind]
            return (signx*x,signy*y,z)
        def panel(p):
            x,y=abs(p[0]),abs(p[1])
            return (6+500*x/1330,6+236*y/695)
        def pocket(p):
            x,y=abs(p[0]),abs(p[1])
            if corner:
                return (6+156*(x-1154)/176,350+156*(y-519)/176)
            return (174+97*x/116,350+156*(y-519)/176)
        def rear(p):
            x,y=abs(p[0]),abs(p[1])
            return (283+223*x/1330,431+75*y/695)
        def flat(poly,uv):
            self.fill(poly,[uv(p) for p in poly])
        frames=CORNER if corner else SIDE
        rows=[[place(s,t,z) for s,t in extended(row)] for row,z in zip(frames,Z)]
        def front(j):
            return [(x+(292-VI[j])*a,y+(292-VI[j])*b) for (x,y),(a,b) in zip(CROWN,FAN)]
        for j in range(len(rows)-1):
            self.join(rows[j][:8],rows[j+1][:8],front(j),front(j+1))
            self.join(rows[j][7:],rows[j+1][7:],[(x,VO[j]) for x in OUTER[::-1]],[(x,VO[j+1]) for x in OUTER[::-1]])
        # Softly crowned rather than a planar ledge.
        crown=rows[-1]+[place(*p) for p in TOP]
        crownuv=CROWN+[(506,308),(106,308),(506,323),(106,323)]
        for ids in [(0,1,14,13),(13,14,16,15),(15,16,11,12)]:
            self.face([crown[i] for i in ids],[crownuv[i] for i in ids])
        order=[*range(1,12),16,14]
        self.fill([crown[i] for i in order],[crownuv[i] for i in order])
        # continuous outside welt
        rims=[[place(s,t,z) for s,t in outline(corner,shrink)] for shrink,z in [(5,0),(0,-7),(0,-32),(6,-40)]]
        ru=[283,286,289,292,295,298,301,304,307,309,311,314,327,506]
        for j in range(3):
            self.join(rims[j],rims[j+1],[(x,RIMV[j]) for x in ru],[(x,RIMV[j+1]) for x in ru])
        seat=rows[0]
        flat([seat[0],seat[1],place(116,-116,0),place(635,-116,0)],panel)
        flat([seat[11],seat[12],rims[0][-1],rims[0][-2]],panel)
        flat([place(116,-116,0)]+seat[1:12]+rims[0][-2::-1],pocket)
        # The flat reverse panel has the same opening as the lip.
        flat([place(116,-116,-40),place(635,-116,-40)]+rims[-1][::-1],rear)
        if not corner:
            flat([place(0,-116,-40),place(116,-116,-40),rims[-1][0]],rear)
            flat([place(0,-116,0),place(116,-116,0),rims[0][0]],pocket)
        return panel,rear
    def cut(self):
        for sx in (-1,1):
            for sy in (-1,1):
                for kind in range(3):
                    panel,rear=self.half(kind,sx,sy)
                for z,uv in [(0,panel),(-40,rear)]:
                    for l,r in [(0,116),(116,635),(635,1154)]:
                        poly=[(sx*x,sy*y,z) for x,y in [(l,0),(r,0),(r,519),(l,519)]]
                        self.face(poly,[uv(p) for p in poly])
    def object(self):
        self.cut()
        m=bpy.data.meshes.new('felt')
        m.from_pydata([tuple(x*.001 for x in pt) for pt in self.verts],[],self.faces)
        m.update()
        uvmap=m.uv_layers.new(name='Tailoring')
        for poly,coords in zip(m.polygons,self.uvs):
            for j,(u,v) in zip(poly.loop_indices,coords):
                uvmap.data[j].uv=(u/1024,v/1024)
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        issues=[e for e in bm.edges if not e.is_manifold]
        for e in issues[:16]: print('edge', [tuple(round(t*1000,3) for t in v.co) for v in e.verts],len(e.link_faces))
        assert not issues
        for f in bm.faces: f.smooth=True
        for e in bm.edges: e.smooth=e.calc_face_angle()<math.radians(62)
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
        bm.to_mesh(m)
        bm.free()
        m.update()
        print('Tri count',len(m.polygons),'Vertices',len(m.vertices),'min face area mm^2',min(f.area for f in m.polygons)*1e6)
        assert len(m.polygons)<=2990
        ob=bpy.data.objects.new('felt',m)
        bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.objects.active=ob
        ob.select_set(True)
        return ob
