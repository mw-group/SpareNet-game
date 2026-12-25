from mathutils.bvhtree import BVHTree
from collections import Counter
from validate import *
import bpy,bmesh
def checks():
    for ob in [bpy.data.objects['body'],bpy.data.objects['sword']]:
        me=ob.data
        bm=bmesh.new();bm.from_mesh(me)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        tree=BVHTree.FromBMesh(bm)
        tight=[];shells=[]
        visited=set()
        for a in bm.verts:
            if a not in visited:
                shell=[a];visited.add(a)
                for i in shell:
                    for e in i.link_edges:
                        j=e.other_vert(i)
                        if j not in visited:shell.append(j);visited.add(j)
                shells.append(len(shell))
            for co,n,i,d in tree.find_nearest_range(a.co,.004):
                f=bm.faces[i]
                if a in f.verts or n.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                tight.append((a.index,i,d,tuple(round(q,3) for q in a.co)))
        print(ob.name,'rest near',len(tight),tight[:6],'shells',shells)
        def disjoint(i,j):return i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)
        hits=[(i,j) for i,j in tree.overlap(tree) if disjoint(i,j)]
        print('mesh crosses',len(hits),hits[:5])
        uv=bm.loops.layers.uv.active
        ps=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
        tr=BVHTree.FromPolygons(ps,[(3*i,3*i+1,3*i+2) for i in range(len(bm.faces))],all_triangles=True)
        hits=[(i,j) for i,j in tr.overlap(tr) if disjoint(i,j)]
        print('uv overlap',len(hits),hits[:5])
    gl=File()
    a,b=gl.meshes
    tags=np.array(list(bones))[a['W'][a['F']].mean(1).argmax(1)]
    G,Q=rest['gripR']
    blade=((b['P'][b['F']].mean(1)-G)@Q[:,0])>.072
    for n,(ts,d) in gl.clips.items():
        collisions=[];prop=[]
        for t in ts:
            f=gl.pose(n,t)
            va=points(a,f);vb=points(b,f)
            ta=BVHTree.FromPolygons(va.tolist(),a['F'].tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(vb.tolist(),b['F'].tolist(),all_triangles=True)
            hits=ta.overlap(tb)
            if any(blade[j] for i,j in hits):collisions.append((float(t),set(tags[i] for i,j in hits if blade[j])))
            parts=set(tags[i] for i,j in hits)-{'handR','handL','fingersR','fingersL','foreR','foreL'}
            if parts:prop.append((float(t),parts))
        print(n,'blade hits',collisions,'hilt',prop)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=__import__('os').path.abspath('out/sw-body.glb'))
    arm=bpy.data.objects['sw-human']
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(arm.data.bones))
