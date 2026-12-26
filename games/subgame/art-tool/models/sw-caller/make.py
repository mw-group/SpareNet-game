import os,sys
here=os.path.dirname(os.path.realpath(__file__));os.chdir(here);sys.path.insert(0,here)

# For the accepted model use "python3 make.py --repaint". This path never
# loads the DCC, triangulates the mesh or re-bakes any animation.
if __name__ == '__main__' and '--repaint' in sys.argv:
    import repaint
    repaint.deliver()
    raise SystemExit(0)

import bpy,bmesh
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
import form
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=120
def convert(m,name):
    me=bpy.data.meshes.new(name);me.from_pydata(m.p*.001,[],m.f)
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    for i,w in enumerate(m.w):
        for k,v in w.items():
            g=ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k)
            g.add([i],v,'REPLACE')
    uv=me.uv_layers.new(name='Ink')
    for a,pt in zip(uv.data,np.concatenate(m.uv)):a.uv=(pt[0]/512,1-pt[1]/512)
    table=sorted(set(m.tags))
    me.attributes.new('zone','INT','FACE').data.foreach_set('value',np.array([table.index(t) for t in m.tags],dtype=np.int32))
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print(name,'nonmanifold',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    for f in me.polygons:f.use_smooth=name=='body'
    P=np.array([p.co[:] for p in me.vertices])*1000
    N=np.array([p.normal[:] for p in me.vertices])
    F=np.array([p.vertices[:] for p in me.polygons])
    UV=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
    UV=(UV*[1,-1]+[0,1])*512
    tags=np.array([table[a.value] for a in me.attributes['zone'].data])
    print(name,len(F),'triangles')
    return ob,(P,N,F,UV,tags)
def check(data,other=None,detail=True):
    P,N,F,UV,tags=data
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    def hit(i,j):return i<j and not set(F[i]).intersection(F[j])
    hits=[(i,j) for i,j in tree.overlap(tree) if hit(i,j)]
    tight=[]
    for k,p in enumerate(P):
        for co,n,i,d in tree.find_nearest_range(p,6):
            if k in F[i] or n.dot(Vector(N[k]))<.65:continue
            tight.append((k,i,round(d,2)))
    if other:
        p,_,f,_,t=other
        cross=tree.overlap(BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True))
        print('stool vs body',Counter((str(tags[i]),str(t[j])) for i,j in cross))
        if detail and cross:print([(F[i].tolist(),f[j].tolist()) for i,j in cross[:6]])
    print('crossings / close',len(hits),len(tight),Counter((str(tags[i]),str(tags[j])) for i,j in hits))
    if detail:
        for i,j in hits[:30]:print(str(tags[i]),F[i].tolist(),str(tags[j]),F[j].tolist(),P[F[i]].mean(0).round(1))
        for i,j,d in tight[:10]:print('tight',i,P[i].round(1),tags[j],F[j].tolist(),d)
        uv=UV.reshape(-1,2);uvtree=BVHTree.FromPolygons(np.c_[uv,np.zeros(len(uv))].tolist(),np.arange(len(uv)).reshape(-1,3).tolist(),all_triangles=True)
        overlap=[(i,j) for i,j in uvtree.overlap(uvtree) if hit(i,j)]
        print('UV overlap',len(overlap),overlap[:4])
    return len(hits),len(tight)

models=[form.body(),form.stool()]
objs,data=zip(*[convert(m,n) for m,n in zip(models,['body','stool'])])
check(data[0],data[1]);check(data[1])
if 'check' not in sys.argv:
    import paint
    paint.finish(objs,data)
    import gallery
    gallery.study(objs)
