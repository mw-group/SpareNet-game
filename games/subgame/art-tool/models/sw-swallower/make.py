"""Rebuild the GLB, sheet and short report with node blender.mjs make.py.
Optional arguments: fast (clay), proof (unlit), heads (portraits), belly (paint comparison), game (perspective), motion
(pose contact sheet), diag (surface checks), verify (check existing GLB).
"""
import os,sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter

def build(m):
    name='light' if m.light else 'heavy'
    me=bpy.data.meshes.new(name)
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    bm=bmesh.new()
    layer=bm.verts.layers.int.new('orig')
    tag=bm.faces.layers.int.new('region')
    verts=[bm.verts.new(p) for p in m.pos]
    for i,a in enumerate(verts):a[layer]=i
    for i,face in enumerate(m.faces):
        f=bm.faces.new([verts[q] for q in face])
        f[tag]=i
    for a,b in m.cuts:
        e=bm.edges.get((verts[a],verts[b]))
        if e:e.seam=True
    bmesh.ops.delete(bm,geom=[a for a in verts if not a.link_faces],context='VERTS')
    print(name,len(bm.verts),'non-manifold',sum(not e.is_manifold for e in bm.edges))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    ids=[a.value for a in me.attributes['orig'].data]
    for n in bones:ob.vertex_groups.new(name=n)
    for i,j in enumerate(ids):
        for n,r in m.skin[j].items():ob.vertex_groups[n].add([i],r,'REPLACE')
    for p in me.polygons:p.use_smooth=True
    me.uv_layers.new()
    return ob

def geometry(m,ob):
    me=ob.data
    ids=np.array([a.value for a in me.attributes['orig'].data])
    P=np.array([a.co[:] for a in me.vertices])
    N=np.array([a.normal[:] for a in me.vertices])
    F=np.array([a.vertices[:] for a in me.polygons])
    lab=np.array([m.labels[a.value] for a in me.attributes['region'].data])
    uv=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
    W=np.zeros((len(P),len(bones)))
    for a in me.vertices:
        for g in a.groups:W[a.index,g.group]=g.weight
    return P,N,F,W,ids,lab,uv

def audit(m,ob):
    P,N,F,W,ids,lab,uv=geometry(m,ob)
    tr=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i])&set(F[j])]
    tight=[]
    for i,a in enumerate(P):
        for co,no,f,d in tr.find_nearest_range(a,.006):
            if i not in F[f] and no.dot(Vector(N[i]))>.65:tight.append((i,f))
    print(ob.name,len(F),'tri, bounds',P.min(0),P.max(0),'tight',len(tight),'hits',len(hits))
    cnt=Counter()
    for i,j in hits:
        name=str(lab[i])+'-'+str(lab[j])
        if cnt[name]<2:print(name,ids[F[i]],ids[F[j]],P[F[i]].mean(0).round(3),P[F[j]].mean(0).round(3))
        cnt[name]+=1
    print(cnt)
    if tight:print('tight',[(int(ids[i]),ids[F[j]]) for i,j in tight[:8]])
    st=uv[:,1:]-uv[:,0:1]
    area=np.linalg.det(st)*.5
    print('UV',area.sum(),'flips',Counter(lab[area<0].tolist()))

def unwrap(ms,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    for m,ob in zip(ms,obs):
        P,N,F,W,ids,lab,uv=geometry(m,ob)
        for f,(region,coords) in enumerate(zip(lab,uv)):
            if region=='head':coords*=2.24 if not m.light else .00001
            if region.startswith('palm'):coords*=.82
            if region.startswith('leg'):coords*=.73
            if region=='gut' and not m.light:coords*=1.13
        ob.data.uv_layers[0].data.foreach_set('uv',uv.astype('f').ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='ADD',margin=.0048,shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')

    a,b=[geometry(m,o) for m,o in zip(ms,obs)]
    assert np.array_equal(a[2][a[5]=='head'],b[2][b[5]=='head'])
    uv=b[-1];uv[b[5]=='head']=a[-1][a[5]=='head']
    obs[1].data.uv_layers[0].data.foreach_set('uv',uv.astype('f').ravel())

def padding(ms,obs):
    from mathutils.kdtree import KDTree
    faces=[]
    for m,ob in zip(ms,obs):
        _,_,_,_,_,lab,uv=geometry(m,ob)
        faces.extend(uv[lab!='head'] if m.light else uv)
    points,F=np.unique(np.array(faces).reshape(-1,2)*1024,axis=0,return_inverse=True)
    F=F.reshape(-1,3)
    un=np.arange(len(points))
    def root(j):
        while un[j]!=j:j=un[j]
        return j
    edges=Counter()
    for a,b,c in F:
        for i,j in ((a,b),(b,c),(c,a)):
            un[root(i)]=root(j)
            edges[tuple(sorted((i,j)))]+=1
    uv_tree=BVHTree.FromPolygons(np.c_[points,np.zeros(len(points))].tolist(),F.tolist(),all_triangles=True)
    overlaps=[(a,b) for a,b in uv_tree.overlap(uv_tree) if a<b and not set(F[a])&set(F[b])]
    print('UV crossings',len(overlaps))
    ids=[root(i) for i in range(len(points))]
    kd=KDTree(len(points))
    for i,p in enumerate(points):kd.insert((*p,0),i)
    kd.balance()
    dist=100
    for (i,j),count in edges.items():
        if count!=1:continue
        a,b=points[i],points[j]
        r=np.linalg.norm(b-a)
        for _,k,d in kd.find_range((*(.5*(a+b)),0),min(dist,15)+r*.5):
            if ids[k]!=ids[i]:
                q=points[k]-a
                dist=min(dist,np.linalg.norm(q-(b-a)*sat(q@(b-a)/r**2)))
    print('UV islands',len(set(ids)),'gap',round(dist,3),'boundary',round(min(points.min(),1024-points.max()),3))
    assert not overlaps and dist>=8
    return dist

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if 'verify' in sys.argv:
        from verify import verify
        verify()
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath("out/sw-swallower.glb"))
        print("Round trip",[(a.name,a.frame_range[:]) for a in bpy.data.actions])
        print("Bones",len(bpy.data.objects['sw-glutton'].data.bones))
        return
    for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
    ms=[sculpt(i) for i in (False,True)]
    obs=list(map(build,ms))
    if "fast" not in sys.argv:unwrap(ms,obs)
    from portrait import finish_head
    for m,ob in zip(ms,obs):finish_head(m,ob)
    for m,ob in zip(ms,obs):audit(m,ob)
    if "fast" not in sys.argv:gap=padding(ms,obs)
    if "diag" in sys.argv:
        from diag import diagnose
        return diagnose(ms,obs,geometry)
    if "check" in sys.argv:return
    if "fast" not in sys.argv:
        from paint import paint
        paint(ms,obs,geometry)
    if "heads" in sys.argv:
        from display import portraits
        return portraits(obs)
    if not set(sys.argv)&{'proof','motion','fast','sheet','game','belly'}:
        from publish import publish
        publish(obs)
        heavy,light=[len(ob.data.polygons) for ob in obs]
        with open('out/notes.md','w') as report:
            report.write(f"""# The Swallower of Weights

| Mesh | Triangles | Closed shells |
| --- | ---: | ---: |
| heavy | {heavy:,} | 13 |
| light | {light:,} | 13 |

{heavy+light:,} triangles in total. Each form has one continuous body and 12 loose accessory shells for the balance, ring, leather tab, keys and slips. The torn bib and shoulder straps are painted on the skin.

Both forms share one 1024 × 1024 JPEG and the same head UVs. The minimum measured gap between distinct islands is {gap:.2f} pixels.

Only the heavy belly was repainted. The last two rows of the sheet compare the original and revised paint in identical poses. The overhead view uses the backward lean to expose the top of the sack.

Show one mesh at a time. Use idle and walk on heavy, float on light. All three loops use the 35 joints of sw-glutton at 30 fps. The root stays fixed. The walk expects 1.7 m/s forward travel.

## Remaining compromises

The painted rim follows the front silhouette. In profile it reads as a crease along the flank. At 0.4 scale the thicker limbs still give away the switch to light. The key teeth and fine hairs soften at a distance.
""")
    from display import render
    if 'game' in sys.argv:
        from display import game
        game(obs)
    elif "motion" in sys.argv:
        from display import poses
        poses(ms,obs,geometry)
    elif set(sys.argv)&{"fast","proof"}:render(obs)
    else:
        from sheet import sheet
        sheet(ms,obs,geometry,compare_only="belly" in sys.argv)
main()
