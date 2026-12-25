"""Rebuild with node blender.mjs make.py from this directory."""
import os,sys
import bpy,numpy as np
from mathutils.bvhtree import BVHTree
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from inspectglb import read
import rig,checks,preserve
import sculpt,paint,views,deliver

src='refs/m3-joost.glb'
dest='out/m3-joost.glb'
for directory in ('out','tmp'):os.makedirs(directory,exist_ok=True)

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    body=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    rig.action(arm,None,1)
    return arm,body

def validate_mesh(body,arm):
    me=body.data
    checks.check(body,sculpt.boxes)
    checks.charts(body,sculpt.boxes)
    checks.motion_quality(body,arm)
    uv=np.array([x.uv[:] for x in me.uv_layers.active.data])*1024
    boxes=[]
    for i in range(len(sculpt.boxes)):
        coord=uv.reshape(-1,3,2)[np.array([x.value for x in me.attributes['cloth'].data])==i].reshape(-1,2)
        boxes.append((coord.min(0),coord.max(0)))
    sep=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for j,(a,b) in enumerate(boxes) for c,d in boxes[:j])
    print('Minimum UV gap',sep)
    assert sep>=8
    edges=np.array([e.vertices[:] for e in me.edges])
    rest=np.array([v.co[:] for v in me.vertices])
    norms=np.linalg.norm(rest[edges[:,0]]-rest[edges[:,1]],axis=1)
    print('Shortest edge',norms.min())
    assert norms.min()>.01
    adj=[{k} for k in range(len(rest))]
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    dep=bpy.context.evaluated_depsgraph_get()
    polygons=[list(f.vertices) for f in me.polygons]
    ids=[set(f) for f in polygons]
    corners=rest[np.asarray(polygons)]
    anchor=[i for i,w in enumerate(sculpt.W) if 'root' in w]
    for act in [None,*bpy.data.actions]:
        name=act.name if act else None
        last=round(act.frame_range[1]) if act else 1
        for fr in range(1,last+1):
            rig.action(arm,name,fr)
            ob=body.evaluated_get(dep)
            tree=BVHTree.FromPolygons([v.co for v in ob.data.vertices],polygons,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not ids[i]&ids[j]]
            assert not pairs,(name,fr,pairs[:5])
            assert np.allclose([ob.data.vertices[i].co[:] for i in anchor],rest[anchor],atol=.00001)
            for v in ob.data.vertices:
                for p,n,k,d in tree.find_nearest_range(v.co,.004):
                    assert adj[v.index]&ids[k] or n.dot(v.normal)<=.65,(name,fr,v.index,k,d)
            if not act:
                for bone in arm.data.bones:
                    if bone.name=='root':continue
                    # A joint behind a concave crease can have several nearest
                    # faces. Test enclosure independently using solid angle.
                    diff=corners-np.array(bone.head_local)
                    vec=diff/np.linalg.norm(diff,axis=2)[:,:,None]
                    a,b,c=vec.transpose(1,0,2)
                    area=2*np.arctan2((np.cross(a,b)*c).sum(1),1+(a*b+b*c+c*a).sum(1))
                    assert np.isclose(area.sum(),4*np.pi),bone.name
        print(name or 'Rest',last,'frames passed intersection, oar position and clearance tests')
    rig.action(arm,None,1)

def notes():
    g,data=read(dest)
    jpeg=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    with open('out/notes.md','w',encoding='utf-8') as f:
        f.write(f"""# Joost

3,500 triangles in two closed shells. Joost is continuous from cap to soles. The oar stays on `root`. The GLB is {os.stat(dest).st_size:,} bytes with one 1024 × 1024 base colour JPEG ({jpeg:,} bytes).

The 18 bones and original samples match. Idle runs 4 s, talk 2.75 s and wave 1.25 s. The sheet hides the oar in the side view to show the silhouette.

The fingertips still look a little angular. I weighted the oar-side cuff partly to the chest to keep the shaft clear, so that wrist swings less in talk.

Rebuild with `node blender.mjs make.py`.
""")

arm,old=load(src)
oldmesh=old.data
bpy.data.objects.remove(old,do_unlink=True)
bpy.data.meshes.remove(oldmesh)
body=sculpt.create(arm)
validate_mesh(body,arm)
paint.material(body)
deliver.export(body,arm,src,dest)
arm,body=load(dest)
im=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
assert tuple(im.size)==(1024,1024)
assert len(arm.data.bones)==18 and len(body.data.polygons)==3500
assert not body.data.color_attributes and len(body.data.uv_layers)==1
assert body.name==body.data.materials[0].name=='body'
ranges=preserve.clips(read(src)[0])
assert {a.name for a in bpy.data.actions}==set(ranges)
for a in bpy.data.actions:
    assert np.allclose(np.array(a.frame_range)/24,ranges[a.name])
views.proof(body,arm)
views.scalecheck(body,arm,im)
views.page(body,arm)
notes()
deliver.validate(src,dest)
