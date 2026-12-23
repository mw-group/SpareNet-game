"""Rebuild the Gatepost with node blender.mjs make.py.

The original turnaround and the four painted studies are source assets.
All geometry, weight fields and UVs are generated in form.py, then rasterised
and shaded in pigment.py. No intermediate renders or .blend file required.
"""
import os,sys,bpy
import numpy as np
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
from mathutils.bvhtree import BVHTree
import rig,checks,form,pigment,studio,delivery,audit

def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/stump.glb'))
    arm=bpy.data.objects['stump']
    rig.action(arm,None,1)
    for o in list(bpy.data.objects):
        if o!=arm:bpy.data.objects.remove(o,do_unlink=True)
    for col in (bpy.data.meshes,bpy.data.materials):
        for item in list(col):col.remove(item)
    return arm

def inspect(obj):
    mesh=obj.data
    points=np.array([v.co[:] for v in mesh.vertices])
    polys=[p.vertices[:] for p in mesh.polygons]
    print('Dimensions',obj.name,np.ptp(points,axis=0))
    checks.check(obj,form.rect)
    tree=BVHTree.FromPolygons(points,polys,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(polys[i])&set(polys[j])]
    assert not hits,hits[:6]
    # Local orientation should agree throughout each UV chart.
    tags=np.array([v.value for v in mesh.attributes['cloth'].data])
    uv=np.array([l.uv[:] for l in mesh.uv_layers.active.data]).reshape(-1,3,2)
    v=(uv[:,1]-uv[:,0])*1024;w=(uv[:,2]-uv[:,0])*1024
    det=v[:,0]*w[:,1]-v[:,1]*w[:,0]
    for t in set(tags):
        d=det[tags==t]
        assert min(d)*max(d)>0,list(form.rect)[t]
    return tree

def notes(triangles,jpeg,glb):
    shield,body=triangles
    with open('out/notes.md','w') as f:
        f.write(f"""# The Gatepost

{shield+body:,} triangles across two closed shells. The continuous trunk has {body:,} triangles including the eyes, roots, vines and flowers. The detachable shield has {shield}. Its closest point is 4 cm from the chest.

One 1024 × 1024 base colour JPEG ({jpeg:,} bytes). The GLB is {glb:,} bytes.

The original eight bones and all ten sampled actions match the reference. I checked every frame after reimport.

**What I’d improve**  
The shoulders narrow when the clubs twist overhead. The horn and straps are painted relief, so they lose depth in profile.

Rebuild with `node blender.mjs make.py`.
""")

def main():
    os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
    arm=load()
    body=form.trunk(form.Model()).build('trunk',arm)
    door=form.shield(form.Model()).build('shield',arm)
    a,b=inspect(body),inspect(door)
    assert not a.overlap(b)
    gap=min(min(a.find_nearest(p.co)[-1] for p in door.data.vertices),
            min(b.find_nearest(p.co)[-1] for p in body.data.vertices))
    print('Shield clearance',gap)
    assert abs(gap-.04)<.0001
    audit.rest([body,door])
    pigment.material(body,door,ss=2)
    assert sum(p.material_index for p in body.data.polygons)==32
    rig.export(body,arm,door,'tmp/raw.glb')
    delivery.restore()
    stats=delivery.check()
    arm,body,door,im=delivery.reopen()
    audit.motion(body,arm,door)
    st=studio.Studio(arm,body,door,8)
    st.proof()
    if 'poses' in sys.argv:st.motion();st.select()
    st.distance(im)
    assert tuple(im.size)==(1024,1024)
    st.sheet()
    notes(*stats)

if __name__=='__main__':main()
