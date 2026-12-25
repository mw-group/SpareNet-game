"""Reconstruct the four models, bake their shared paint, export and check the GLBs."""
import sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path[:0]=[str(root),str(root/'refs')]
sys.dont_write_bytecode=True
import bpy,bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
import forms,paint

assets={'m2-spark':(forms.spark,160),'m4-page':(forms.plane,90),'m5-page':(forms.letter,60),'m5-thorn':(forms.crown,250)}
def inspect(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    pieces=[];seen=set()
    for v in bm.verts:
        if v in seen:continue
        q=[v];seen.add(v)
        for vert in q:
            for e in vert.link_edges:
                u=e.other_vert(vert)
                if u not in seen:q.append(u);seen.add(u)
        pieces.append(len(q))
    collisions=[(i,j) for i,j in tree.overlap(tree) if i<j and not (set(bm.faces[i].verts)&set(bm.faces[j].verts))]
    near=[]
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.005):
            f=bm.faces[i]
            if v not in f.verts and v.normal.dot(n)>.65:near.append((v.index,i,round(d,6)))
    p=np.array([v.co[:] for v in bm.verts])
    print(o.name,len(bm.faces),'tris. Shells:',pieces,'extent',p.min(0).round(4),p.max(0).round(4),'min edge',round(min(e.calc_length() for e in bm.edges),6))
    print('Overlap',len(collisions),collisions[:24],'near',near[:10])
    layer=bm.loops.layers.uv.active
    coords=[(*l[layer].uv,0) for f in bm.faces for l in f.loops]
    bt=BVHTree.FromPolygons(coords,[(i*3,i*3+1,i*3+2) for i in range(len(bm.faces))],all_triangles=True)
    uvhits=[(i,j) for i,j in bt.overlap(bt) if i<j and not (set(bm.faces[i].verts)&set(bm.faces[j].verts))]
    print('UV overlaps',len(uvhits),uvhits[:10])
    bm.free()
    return len(pieces),len(collisions),len(near)
def texture(p,q):
    path=str(root/'tmp/paint.jpg')
    im=bpy.data.images.new('Briar',width=512,height=512,alpha=False)
    im.colorspace_settings.name='sRGB'
    arr=np.ones((512,512,4),'f');arr[:,:,:3]=np.clip(p[::-1]/255,0,1)
    im.pixels.foreach_set(arr.ravel());im.filepath_raw=path;im.file_format='JPEG'
    im.save(quality=q)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False)
    print('JPEG',q,os.stat(path).st_size)
    return im
def material(name,im):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.use_backface_culling=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    m.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    m.node_tree.nodes.active=tex
    return m

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Path('out').mkdir(exist_ok=True);Path('tmp').mkdir(exist_ok=True)
    models={name:func() for name,(func,limit) in assets.items()}
    px=paint.brush_seams(paint.make(),[models["m2-spark"],models["m5-thorn"]])
    for q in (95,93,91,90,89,88,87,85,83,81,79):
        im=texture(px,q)
        if os.path.getsize('tmp/paint.jpg')<=80000:break
        bpy.data.images.remove(im)
    materials=[material(k,im) for k in ['eyes_shine','body']]
    objs={};info={}
    for i,(name,fg) in enumerate(models.items()):
        ob=fg.build(['eyes_shine','body'] if not i else ['body'])
        objs[name]=ob
        ns,nh,nn=inspect(ob)
        info[name]=[len(fg.f),ns,nh,nn]
    if 'test' in sys.argv:return
    import deliver
    deliver.package(objs,assets,info)
    import studio
    studio.render(objs,materials,im)
    deliver.reimport(objs)
main()
