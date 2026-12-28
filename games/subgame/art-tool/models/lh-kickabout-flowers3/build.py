import os,sys,bpy,bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter
import sculpt as m, numpy as np
from __main__ import S,path,camera,draw,args
def inspect(ob):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    print('nonmanifold',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:40])
    bad=[(e.calc_length()*1000,tuple(v.index for v in e.verts)) for e in bm.edges if e.calc_length()<.008]; print('small',bad[:20])
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    bad=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts)]
    print('crossings',len(bad),Counter((m.T[a],m.T[b]) for a,b in bad))
    for a,b in bad:print(m.F[a],m.F[b])
    bm.to_mesh(ob.data);bm.free()
    ob.data.update()
def main(rig,ob):
    P,F,U=m.create()
    mesh=bpy.data.meshes.new('bakery')
    X=P.copy()
    X[:,2]=957-X[:,2];X*=1.65012254333/920
    mesh.from_pydata(X,[],F.tolist());mesh.update()
    ob.data=mesh;ob.data.name='body'
    ob.vertex_groups.clear()
    for b in rig.data.bones:ob.vertex_groups.new(name=b.name)
    for i,w in enumerate(m.W):
        for b,f in w.items():ob.vertex_groups[b].add([i],f,'REPLACE')
    inspect(ob)
    for p in mesh.polygons:p.use_smooth=True
    if 'check' in args:
        import motioncheck;motioncheck.check(ob,rig);return
    if 'clay' in args:
        c=camera()
        sh=S.display.shading;sh.light='STUDIO';sh.color_type='SINGLE'
        sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_object_outline=False
        for i,a in enumerate([0,45,90,180,-45,-95]):
            draw(c,a,5 if i%2 else 0,width=560,height=850,name='tmp/clay%d.png'%i)
        for i,a in enumerate([0,60,-58,146]):
            draw(c,a,10,center=(0,0,1.39),width=600,height=600,scale=.61,name='tmp/clayface%d.png'%i)
        return
    import paint
    paint.bake(ob,P,F,U)
    import finish
    finish.export(ob,rig)
