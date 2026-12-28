import bpy,bmesh,mathutils
from mathutils.bvhtree import BVHTree
import numpy as np
import sculpt as g
from collections import Counter
def build(body):
    g.torso()
    if hasattr(g,'accents'):g.accents()
    print('total',len(g.P),len(g.F),Counter(g.M))
    me=bpy.data.meshes.new('replacement')
    me.from_pydata(np.array(g.P)*[.001,-.001,.001],[],g.F)
    old=body.data;body.data=me
    bpy.data.meshes.remove(old)
    me.name='body'
    bm=bmesh.new();bm.from_mesh(me)
    for i,p in enumerate(bm.faces):p.material_index=i
    bad=[(e.verts[0].index,e.verts[1].index) for e in bm.edges if not e.is_manifold]
    print('non-manifold',bad[:30])
    for e in bm.edges:
        e.seam=tuple(sorted(v.index for v in e.verts)) in g.cuts or len(set(g.C[f.index] for f in e.link_faces))>1
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    islands=[]
    left=set(bm.faces)
    while left:
        part=set(); q=[left.pop()]
        while q:
            f=q.pop()
            part.add(f)
            for e in f.edges:
                for n in e.link_faces:
                    if n in left: left.remove(n); q.append(n)
        vol=sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in part)
        if vol<0:bmesh.ops.reverse_faces(bm,faces=list(part))
        islands.append(len(part))
    print('shells',len(islands),islands)
    drape(bm)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.normal_update()
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    print('intersections',len(pairs),Counter((g.M[i],g.M[j]) for i,j in pairs))
    for i,j in pairs[:24]:
        print(i,g.M[i],j,g.M[j],np.round(np.array(bm.faces[i].calc_center_median())*1000),np.round(np.array(bm.faces[j].calc_center_median())*1000))
    bm.to_mesh(me);bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    # Match original vertex ids after omitting isolated control points.
    ids=sorted(set(i for f in g.F for i in f))
    g.T=np.array(g.T)[ids]
    body.vertex_groups.clear()
    for j,i in enumerate(ids):
        for n,w in g.W[i].items():
            vg=body.vertex_groups.get(n) or body.vertex_groups.new(name=n)
            vg.add([j],w/sum(g.W[i].values()),'REPLACE')
    print('triangles',len(me.loop_triangles),'vertices',len(me.vertices))
    return me
def drape(bm):
    # Conform the underside of each cloth fold and hair lock to its support.
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()
    from mathutils import Vector
    def fit(tags,support,axis,gap=1.5):
        faces=[f for f in bm.faces if g.M[f.material_index] in support]
        tree=BVHTree.FromPolygons([v.co for v in bm.verts],[[v.index for v in f.verts] for f in faces])
        verts={v for f in bm.faces if g.M[f.material_index] in tags for v in f.verts}
        direction=Vector(axis).normalized()
        for k in range(6):
            moves={}
            for v in verts:
                for e in [None]+list(v.link_edges):
                    w=v if e is None else e.other_vert(v)
                    point=(v.co+w.co)/2
                    hit,n,ind,dist=tree.find_nearest(point)
                    h=(point-hit).dot(n)
                    if h<gap*.001 and dist<.052 and n.dot(direction)>.05:
                        offset=min(.021,(gap*.001-h)/max(.45,n.dot(direction)))
                        for vv in (v,w):moves[vv]=max(moves.get(vv,0),offset)
            if not moves:break
            if any(t.startswith(("curl",)) for t in tags):
                rings={}
                for v,step in moves.items():rings[g.T[v.index][3]]=max(step,rings.get(g.T[v.index][3],0))
                for v in verts:moves[v]=max(moves.get(v,0),.88*rings.get(g.T[v.index][3],0))
            for v in verts:
                v.co+=direction*max(moves.get(v,0),max(moves.get(e.other_vert(v),0) for e in v.link_edges)*.44)
    skull=['face','band','scarf','ear0','ear1','ear2','ear3','ear4']
    fit(['tail'],skull,(0,1,0))
    fit(['ribbon1','ribbon-1'],skull,(0,1,0),1.25)
    for s in (1,-1):fit(['curl'+str(s)],skull,(s,-.78,0),2.5)
    fit(['flick'],skull+['curl-1'],(-.4,-1,0),4.15)
    fit(['swoop'],skull+['flick'],(0,-1,0))
    fit(['petal'],skull+['swoop','curl1'],(.65,-.69,.32))
    fit(['knot'],['belt','trouser','shirt'],(0,1,0),1.5)
    for s in (1,-1):
        fit(['loop'+str(s)],['knot'],(s,0,-.3))
        fit(['tie'+str(s)],['knot'],(s*.3,0,-1))
    bm.normal_update()

def unwrap(body):
    me=body.data
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0.001)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    u=me.uv_layers.active.data
    for p in me.polygons:
        c=g.C[p.index]
        k={'portrait':1.85,'nape':.88,'daisy':1.55,'skirt':1.35,'shirtFront':1.23,'waist':1.12,'dome':.91,'wrap':.94,'collar':1,'chin':.78,'daisyback':.66}.get(c,1)
        if c.startswith('panel'):k=1.25
        if c.startswith('bottom'):k=.68
        for i in p.loop_indices:u[i].uv*=k
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00465,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([x.uv for x in me.uv_layers.active.data])
    a,b,c=uv[np.array([t.loops[:] for t in me.loop_triangles])].transpose(1,0,2)
    det=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]
    print('UV',uv.min(),uv.max(),abs(det).sum()/2,'reversed',Counter(g.C[t.polygon_index] for t,x in zip(me.loop_triangles,det) if x<=0))
def diagnose(me,details=False):
    from mathutils import Vector
    fgroup={}
    for f in me.polygons:
        m=g.M[f.index]
        if f.index<g.M.index('swoop'):m='body'
        fgroup.setdefault(m,[]).append(f)
    coord=[v.co for v in me.vertices]
    tab={}
    for name,faces in fgroup.items():
        polys=[f.vertices[:] for f in faces]
        tab[name]=(BVHTree.FromPolygons(coord,polys),set(i for f in polys for i in f))
    for name,(tree,ids) in tab.items():
        if name=='body':continue
        print(name,'gap',[(s,round(1000*k,2)) for s,(t,ii) in tab.items() if name!=s and (k:=min(t.find_nearest(coord[i])[3] for i in ids))<.03])
        if details and name in ['tail','ribbon1','knot','tie1','loop1','swoop']:
            for q in sorted(set(g.T[i][3] for i in ids)):
                sel=[i for i in ids if g.T[i][3]==q]
                pp=np.array([coord[i] for i in sel])*[1000,-1000,1000]
                print(int(q),np.round(pp.mean(axis=0)),np.round(pp.min(axis=0)),np.round(pp.max(axis=0)))
