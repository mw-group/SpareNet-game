"""Run with node blender.mjs make.py. Use -- look for a turnaround,
-- look paint for the head and cloth close-ups, or -- inspect for mesh checks."""
import bpy,bmesh,os,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector, Matrix, Quaternion
path=os.path.dirname(os.path.abspath(__file__))
os.chdir(path)
for folder in ("tmp","out"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,path)
from form import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.render.fps_base=1
scene.frame_start=0;scene.frame_end=72
def mesh(m):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(m.p.tolist(),[],m.f.tolist())
    ob=bpy.data.objects.new(m.name,me);bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new(name='Linen')
    for p in me.polygons:
        for j,i in enumerate(p.loop_indices):uv.data[i].uv=m.uv[p.index,j]/512
        p.use_smooth=True
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.update()
    m.n=np.array([p.normal[:] for p in me.vertices])
    for i,w in enumerate(m.w):
        for k,t in w.items():
            g=ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k)
            g.add([i],t,'REPLACE')
    return ob
def inspect(skins,objects):
    trees=[]
    for m,ob in zip(skins,objects):
        bm=bmesh.new();bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm);trees.append(tree)
        tight=[]
        for a in bm.verts:
            for co,n,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or n.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                tight.append((a.index,i,round(d,5),str(m.tag[i])))
        print(m.name,'rest near',len(tight),tight[:10])
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.f[i])&set(m.f[j])]
        print('crosses',len(hits),Counter((str(m.tag[i]),str(m.tag[j])) for i,j in hits))
        print([(i,j,m.f[i].tolist(),m.f[j].tolist()) for i,j in hits[:8]])
        print('min edge',min(e.calc_length() for e in bm.edges))
        bm.free()
    for i,j in [(0,1),(0,2),(1,3)]:
        pairs=trees[i].overlap(trees[j])
        print('contacts',i,j,len(pairs),Counter((str(skins[i].tag[a]),str(skins[j].tag[b])) for a,b in pairs))
    uv=np.concatenate([m.uv for m in skins]);tags=np.concatenate([m.tag for m in skins])
    tv=BVHTree.FromPolygons([(a,b,0) for t in uv for a,b in t],np.arange(len(uv)*3).reshape(-1,3).tolist(),all_triangles=True)
    bad=Counter()
    for a,u in enumerate(uv):
        for pt in u:
            for co,n,b,d in tv.find_nearest_range((*pt,0),7.999):
                if a==b or set(map(tuple,u))&set(map(tuple,uv[b])):continue
                if tags[a]!=tags[b]:bad[tuple(sorted([str(tags[a]),str(tags[b])]))]+=1
    print('uv near',bad)
    print('uv intersections',Counter((str(tags[a]),str(tags[b])) for a,b in tv.overlap(tv) if a<b and not set(map(tuple,uv[a]))&set(map(tuple,uv[b]))))
if __name__=='__main__':
    skins=supported();objects=[mesh(m) for m in skins]
    inspect(skins,objects)
    if 'inspect' not in sys.argv:
        import ink
        img=ink.draw(skins)
        import plate
        if 'look' in sys.argv:
            if 'paint' in sys.argv:plate.paint_test(skins,img)
            else:plate.study(skins,img)
        if 'test' in sys.argv:plate.preview(skins,img)
        if not any(q in sys.argv for q in ['look','test']):
            import publish
            g,b=publish.publish(objects,img,skins)
            from verify import Player,notes
            from uvcheck import margin
            play=Player();play.test(skins)
            assert margin(skins)>=8
            plate.finished(skins,play)
            notes(play)
    if 'contact' in sys.argv:
        import contact
        contact.tests(skins)
    if 'inspect' not in sys.argv and not any(q in sys.argv for q in ['look','test']):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-rummager.glb'))
        print('reimported',[(a.name,a.frame_range[:]) for a in bpy.data.actions],[(o.name,o.type) for o in bpy.context.scene.objects])
        print('images',[(i.name,tuple(i.size)) for i in bpy.data.images if i.type=='IMAGE'])
