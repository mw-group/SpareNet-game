import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
import bpy,bmesh
import numpy as np
import form,collections
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
m=form.build()
scale=1.8/(922-min(p[2] for p in m.v))
def world(p):return (np.array(p)*[1,1,-1]+[0,0,922])*scale
me=bpy.data.meshes.new('body')
me.from_pydata(world(m.v).tolist(),[],m.f)
ob=bpy.data.objects.new('body',me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob
ob.select_set(True)
bm=bmesh.new();bm.from_mesh(me)
source=bm.verts.layers.int.new('cage')
for v in bm.verts:v[source]=v.index
for e in bm.edges:e.seam=form.key(*(v.index for v in e.verts)) in m.seams
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
assert all(e.is_manifold for e in bm.edges)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
bm.verts.index_update();bm.faces.index_update()
bm.to_mesh(me);bm.free()
me.uv_layers.new()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.002)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.object.mode_set(mode='OBJECT')
bm=bmesh.new();bm.from_mesh(me)
uv=bm.loops.layers.uv.active;source=bm.verts.layers.int['cage']
for f in bm.faces:
    part=any(m.tag[q[source]]=="head" for q in f.verts)
    for l in f.loops:
        i=l.vert[source];tag=m.tag[i]
        l[uv].uv*=1.39 if part else 1.
bm.to_mesh(me);bm.free()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0055,shape_method='CONVEX')
bpy.ops.object.mode_set(mode='OBJECT')
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
bm.to_mesh(me);bm.free()
me.update()
ix=np.array([v.value for v in me.attributes['cage'].data])
F=np.array([f.vertices[:] for f in me.polygons])
P=np.array([v.co[:] for v in me.vertices])
N=np.array([v.normal[:] for v in me.vertices])
UV=np.array([q.uv[:] for q in me.uv_layers.active.data]).reshape(-1,3,2)
def check(P,F,prt=True):
    t=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in t.overlap(t) if i<j and not set(F[i])&set(F[j])]
    if prt:
        print('overlap',len(hits),[(ix[F[i]].tolist(),ix[F[j]].tolist()) for i,j in hits[:45]])
    return hits
check(P,F)
a,b=(UV[:,1:]-UV[:,:1]).transpose(1,0,2)
det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
print('UV',len(F),'area',abs(det).sum()*.5,'winding',np.sum(det<0),np.sum(det>0),ix[F[det<0]][:16])
print('bounds',P.min(0),P.max(0))
np.savez('tmp/body.npz',P=P,N=N,ix=ix,F=F,UV=UV)
if 'test' in sys.argv:quit()
import motion,qa
poses=motion.tests()
if 'qa' in sys.argv:
    qa.diagnose(m,P,N,F,ix,dict(idle=[motion.idle(i) for i in range(90)],walk=[motion.walk(i) for i in range(36)],**{k:[p] for k,p in poses.items()}))
    quit()
