import bpy,bmesh,os,math,sys
from math import *
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
from forms import V,F,W,A,T,create
from collections import Counter

def sculpt(ref,rig):
    create()
    mesh=bpy.data.meshes.new('Pim')
    mesh.from_pydata(V,[],F)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    uv=mesh.uv_layers.new(name="Paint")
    aux=[]
    for p in mesh.polygons:
        p.use_smooth=True
        f=p.index
        for i in p.loop_indices:
            pt,local=A[f][F[f].index(mesh.loops[i].vertex_index)]
            uv.data[i].uv=Vector(pt)/1024
            aux.append(local)
    ref.data=mesh
    for bn in rig.data.bones:ref.vertex_groups.new(name=bn.name)
    bpy.context.view_layer.update()
    print('groups',list(ref.vertex_groups.keys()))
    for k,wt in enumerate(W):
        for bone,w in wt.items():
            ref.vertex_groups[['cart','body','head','armL','armR'][bone]].add([k],w,'REPLACE')
    mesh.calc_loop_triangles()
    polys=list(mesh.loop_triangles)
    tri=np.array([p.vertices[:] for p in polys])
    tags=np.array([T[p.polygon_index] for p in polys])
    loop=np.array([p.loops[:] for p in polys])
    uv=np.array([v.uv[:] for v in uv.data])[loop]*1024
    pts=np.array(V)
    normals=np.array([v.normal[:] for v in mesh.vertices])
    tree=BVHTree.FromPolygons(pts.tolist(),tri.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    print('contacts',len(hits),Counter((tags[i],tags[j]) for i,j in hits))
    for i,j in hits:
        print(i,j,tags[i],tags[j],pts[tri[i]].mean(0).round(3),pts[tri[j]].mean(0).round(3))
    assert not hits
    print('bounds',pts.min(0),pts.max(0))
    np.savez('tmp/cage.npz',tri=tri,pts=pts,loop=loop,tags=tags,uv=uv,normal=normals,aux=np.array(aux)[loop])
    return tree

def render(views,name,w=480,h=480,n=4,scale=2.25,flat=False):
    scene=bpy.context.scene
    obj=next(o for o in scene.objects if o.type=='MESH')
    oblist=[]
    for i,view in enumerate(views):
        angle,el,*opts=view
        mesh=opts[0] if opts else obj.data
        o=bpy.data.objects.new('model',mesh)
        scene.collection.objects.link(o)
        oblist.append(o)
        center=opts[1] if len(opts)>1 else .92
        x=(((i%n)-(n-1)*.5)*scale)
        z=(((len(views)//n-1)*.5-i//n)*scale*h/w)
        o.matrix_world=Matrix.Translation((x,0,z))@Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(radians(angle),4,'Z')@Matrix.Translation((0,0,-center))
    obj.hide_render=True
    bpy.ops.object.camera_add(location=(0,-20,0),rotation=(pi/2,0,0))
    cam=bpy.context.object
    scene.camera=cam;cam.data.type='ORTHO'
    cam.data.ortho_scale=scale*max(n,h/w*len(views)//n)
    scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=w*n
    scene.render.resolution_y=h*len(views)//n
    scene.render.resolution_percentage=100
    s=scene.display.shading
    if flat:
        s.light='FLAT';s.color_type='TEXTURE'
        s.show_specular_highlight=False
    else:
        s.light='STUDIO';s.color_type='SINGLE';s.single_color=(.57,.43,.26)
        s.show_cavity=True;s.cavity_type='BOTH'
    scene.display.render_aa='16'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
    for o in oblist+[cam]:bpy.data.objects.remove(o,do_unlink=True)
    obj.hide_render=False
