"""Run with node blender.mjs make.py. Source paintings: concept.png, concept-revision.png.
Optional arguments after make.py:
  check   evaluate intersections, floor contact and IK errors
  fast    stop after triangulating the geometry without UVs
  paint   render the six-view proof
  cache   use the last baked skin to work on poses only
  import  check round trip in an empty scene after the build
"""
import bpy,os,sys
base=os.path.dirname(os.path.realpath(__file__))
os.chdir(base);sys.path.insert(0,base)
os.makedirs("tmp",exist_ok=True);os.makedirs("out",exist_ok=True)
from sculpt import *
from mathutils.bvhtree import BVHTree
from collections import Counter
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('building',args)
def inspect(objects):
    count=0
    for ob in objects:
        P,N,F,A,G,uv,W=data(ob);count+=len(F)
        print(ob.name,len(P),len(F),P.min(0),P.max(0))
        span=np.linalg.norm(P[F]-P[np.roll(F,1,axis=1)],axis=2)
        print('minimum edge',round(float(span.min()),5))
        if span.min()<.012:print(P[F[span.min(1)<.012]].round(4)[:6])
        tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
        print('crossings',Counter((int(G[i]),int(G[j])) for i,j in hits))
        for i,j in hits[:2]+hits[-10:]:print(G[i],G[j],P[F[i]].mean(0).round(3),P[F[j]].mean(0).round(3))
        E=uv[:,1:]-uv[:,:1]
        area=np.linalg.det(E)*.5
        print('UV',abs(area).sum(),min(abs(area)),sum(area<0),sum(area>0))
        if ob.name=='body':body_tree=tree;bodypoints=P[F]
        else:
            pairs=[(i,j) for i,j in body_tree.overlap(tree) if not any(np.array_equal(p,q) for p in bodypoints[i] for q in P[F[j]])]
            if 'verbose' in args:
                for i,j in pairs[:25]:print(i,j,bodypoints[i].mean(0).round(3), P[F[j]].mean(0).round(3), A[F[j],2].round(2))
            print('touching load',Counter(int(G[j]) for i,j in pairs))
            if 'verbose' in args:print('CONTACT',sorted(set((int(G[j]),*map(float,P[F[j]].mean(0).round(2))) for i,j in pairs)))
    print('total',count)
    assert count<=4200
bpy.ops.wm.read_factory_settings(use_empty=True)
prefs=bpy.context.preferences.filepaths
if hasattr(prefs,'file_preview_type'):prefs.file_preview_type='NONE'
prefs.save_version=0
if 'cache' in args:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('tmp/skin.blend'))
    objects=[bpy.data.objects[n] for n in ('body','lead')]
else:objects=[body().finish('body'),burden().finish('lead')]
if 'cache' in args:pass
elif 'fast' in args:
    for ob in objects:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(ob.data);bm.free()
else:unwrap(objects)
inspect(objects)
if 'check' in args:
    import inspectpose
    inspectpose.validate(objects)
    inspectpose.tight(objects)
    inspectpose.floor_test(objects)
if 'fast' in args:pass
elif 'cage' in args:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/cage.blend'))
else:
    if 'cache' not in args:
        import paint
        paint.bake(objects)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/skin.blend'))
    import publish
    publish.run(objects,args)
    if 'import' in args:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-leadback.glb'))
        arm=bpy.data.objects['sw-carrier']
        print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],list(arm.data.bones.keys()))
        assert set(arm.data.bones.keys())==set(bones)
        assert len(bpy.data.actions)==2
