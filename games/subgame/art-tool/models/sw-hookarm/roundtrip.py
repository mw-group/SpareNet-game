from studio import *
from mathutils.bvhtree import BVHTree
def check():
    init()
    options=bpy.ops.import_scene.gltf.get_rna_type().properties.keys()
    kw={'disable_bone_shape':True} if 'disable_bone_shape' in options else {}
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-hookarm.glb'),**kw)
    arm=bpy.data.objects['sw-weigher']
    print('import',len(arm.data.bones),[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print([(x.name,x.size[:]) for x in bpy.data.images])
    assert len(arm.data.bones)==28
    assert {a.name:tuple(a.frame_range) for a in bpy.data.actions}=={'idle':(0,90),'walk':(0,33)}
    print([(o.name,o.type) for o in bpy.context.scene.objects])
    for n in ['arm','body']:
        ob=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.data.name.startswith(n))
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-6)
        bm.normal_update()
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
        bm.faces.index_update()
        tree=BVHTree.FromBMesh(bm)
        tight=[]
        for a in bm.verts:
            for co,no,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or no.dot(a.normal)<.65:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                tight.append((a.index,i,d))
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
        print(n,len(bm.verts),len(bm.faces),'branch edges',sum(len(e.link_faces)>2 for e in bm.edges),'boundary',sum(e.is_boundary for e in bm.edges),'near',len(tight),tight[:5],'hits',hits[:5])
        assert not hits and not tight and not any(len(e.link_faces)>2 for e in bm.edges)
        bm.free()
