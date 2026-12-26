"""Run with node blender.mjs make.py to build, bake, verify and render the release.
Optional arguments check, preview, act, publish or sheet select a development pass.
All paint sources live beside this script.
"""
import os,sys,bpy,bmesh
sys.path.insert(0,os.getcwd())
from sculpt import *
from test import *
def mesh(m,name):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(-x,-y,z) for x,y,z in m.vertices],[],[f for n,f,u in m.cells])
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    for n in names:ob.vertex_groups.new(name=n)
    for j,w in enumerate(m.weights):
        for n,r in w.items():ob.vertex_groups[n].add([j],r,'REPLACE')
    layer=me.uv_layers.new()
    for f,(tag,idx,uv) in zip(me.polygons,m.cells):
        x,y,w,h=boxes[tag]
        for l,(u,t) in zip(f.loop_indices,uv):
            layer.data[l].uv=((x+w*u)/1024,1-(y+h*t)/1024)
    bm=bmesh.new();bm.from_mesh(me)
    labels=bm.faces.layers.int.new('index_')
    for f,(n,a,uv) in zip(bm.faces,m.cells):
        f[labels]=list(boxes).index(n)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='FIXED',ngon_method='BEAUTY')
    ob['labels']=' '.join(list(boxes)[f[labels]] for f in bm.faces)
    bm.to_mesh(me);bm.free();me.update()
    return ob
bpy.ops.wm.read_factory_settings(use_empty=True)
from ink import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args:args=['publish']
obs=[mesh(m,n) for m,n in zip(model(),['body','parcel'])]
print('triangles',sum(len(o.data.polygons) for o in obs),args)
check(obs)
inspect(obs,dict(rest=[None],talk=[stand]),True)
if 'check' not in args:
    paint(obs)
    from show import *
    if 'preview' in args or 'act' in args:show(obs)
if 'act' in args:
    anims={name:[pose(name,t) for t in range(L+1)] for name,L in lengths.items()}
    inspect(obs,anims,True)
    from show import motions
    motions(obs,anims)
    contact(obs,anims)
    render(obs,[(anims[n][t],pitch(12)@yaw(45),295+(i%3)*590,355+(i//3)*720,z,1330) for i,(n,t,z) in enumerate([('stay',0,1.07),('stay',47,1.11),('stay',130,1.17),('flinch',8,1.06),('flinch',23,1.17),('flinch',26,1.17)])],1770,1440,'hand')
if 'publish' in args:
    from deliver import *
    anims={name:[pose(name,t) for t in range(L+1)] for name,L in lengths.items()}
    encode(obs,anims)
    verify(obs,anims)
    readback()
if 'sheet' in args and 'publish' not in args:
    from deliver import readback
    readback()
if 'sheet' in args or 'publish' in args:
    from sheet import sheet
    sheet()
if 'publish' in args:
    import shutil
    shutil.copyfile('notes.txt','out/notes.md')
