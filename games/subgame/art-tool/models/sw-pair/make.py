import bpy,bmesh,sys,os
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
sys.path[:0]=[os.path.abspath('.'),os.path.abspath('refs')]
from forms import *
import paint
from draw import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.fps=30
sc.view_settings.view_transform='Standard'
def construct(p,mat):
    me=bpy.data.meshes.new(p.name)
    me.from_pydata([(-x*p.scale,-y*p.scale,z*p.scale) for x,y,z in p.V],[],p.faces)
    ob=bpy.data.objects.new(p.name,me);p.ob=ob;bpy.context.collection.objects.link(ob)
    for n in dict.fromkeys(n for w in p.W for n in w):ob.vertex_groups.new(name=p.pre+n)
    for i,w in enumerate(p.W):
        for n,r in w.items():ob.vertex_groups[p.pre+n].add([i],r,'REPLACE')
    uv=me.uv_layers.new()
    for face,arr in zip(me.polygons,p.coords):
        for idx,(x,y) in zip(face.loop_indices,arr):
            uv.data[idx].uv=(x/1024,1-y/1024)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    def label(i):
        for name,rr in p.rings.items():
            for row,r in enumerate(rr):
                if i in r:return name+str(row)+'.'+str(r.index(i))
        return str(i)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    near=[]
    for a in bm.verts:
        for co,n,i,d in tree.find_nearest_range(a.co,.006):
            f=bm.faces[i]
            if a in f.verts or n.dot(a.normal)<.65 or any(e.other_vert(a) in f.verts for e in a.link_edges):continue
            near.append((a.index,i))
    print(p.name,'tris',len(bm.faces),'manifold?',all(e.is_manifold for e in bm.edges),'cross',len(hits),'near',len(near),'volume',bm.calc_volume(signed=True))
    def lab(i):return ','.join(label(v.index) for v in bm.faces[i].verts)
    if hits:print([(lab(i),lab(j)) for i,j in hits][:14])
    if near:print([(label(a),lab(i)) for a,i in near][:10])
    bm.to_mesh(me);bm.free();me.update()
    for f in me.polygons:f.use_smooth=True
    me.materials.append(mat)
    p.F=np.array([list(f.vertices) for f in me.polygons])
    p.UV=np.array([u.uv[:] for u in me.uv_layers[0].data])
    p.P=np.asarray(p.V)*p.scale
    p.WT=np.array([[w.get(n,0) for n in rest] for w in p.W])
def main():
    os.makedirs("out",exist_ok=True)
    os.makedirs("tmp",exist_ok=True)
    import action
    pair=[Figure(True),Figure(False)]
    img=paint.bake(pair)
    mat=bpy.data.materials.new('Soot on linen');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for p in pair:construct(p,mat)
    for p in pair:p.ob.hide_render=True
    if 'sheet' in sys.argv:
        import sheet
        return sheet.render(pair,img)
    if 'review' in sys.argv:
        import review
        return review.tests(pair,img)
    if 'poses' in sys.argv:
        page=Page(2130,1610,img)
        for j,p in enumerate(pair):
            for k,(n,t,turn) in enumerate([('hangs',0,0),('hangs',0,90),('hangs-talk',43 if p.L else 126,-35),('stand',60,0),('walk',0,0),('walk',12,90)]):
                f=action.pose(p,n,t)
                P=action.points(p,f)
                if k<3:
                    view=v(.08,-.18,3.67) if p.L else v(0,0,-2.6)
                    page.draw(p,P,162+315*k,351+790*j,370,turn,focus=view)
                else:
                    view=v(.35 if p.L else -.35,0,.9)
                    page.draw(p,P,1160+374*(k-3),390+790*j,400,turn,focus=view)
        page.render('tmp/poses.png',3)
    elif 'draft' in sys.argv:
        page=Page(2000,1470,img)
        for j,p in enumerate(pair):
            for k,angle in enumerate([0,90,180,-35]):
                page.draw(p,p.P,(290,940,1510,470)[k]+(0 if k==3 else j*255),440,441,angle,focus=v(0,0,.92))
            for k,angle in enumerate([0,90,-35]):
                page.draw(p,p.P,172+332*k+j*998,1164,1560,angle,focus=v(0,.028,1.60 if p.L else 1.56))
        page.render('tmp/proof.png',2)
    else:
        import action,bind
        if 'verify' in sys.argv:
            import review
            review.tests(pair,img)
        bind.run(pair,mat,img)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-pair.glb'))
        a=bpy.data.objects['sw-pair']
        print('Round trip',len(a.data.bones),[(clip.name,tuple(clip.frame_range)) for clip in bpy.data.actions])
        assert len(a.data.bones)==65 and len(bpy.data.actions)==7
main()
