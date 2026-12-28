import bpy, os, sys, math
from mathutils import Vector, Matrix
from math import *
import numpy as np
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if not args:args=["finish","game","check","reopen"]
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/cook2.glb"),bone_heuristic='BLENDER')
arm=next(o for o in S.objects if o.type=='ARMATURE')
old=next(o for o in S.objects if o.type=='MESH')
arm.data.pose_position="REST"
bpy.context.view_layer.update()
def look(pos,center,span,w,h):
    ca=bpy.data.cameras.new('display')
    c=bpy.data.objects.new('display',ca)
    S.collection.objects.link(c)
    S.camera=c
    c.location=pos
    c.rotation_euler=(Vector(center)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ca.type='ORTHO'
    ca.ortho_scale=span
    S.render.resolution_x=w
    S.render.resolution_y=h
    S.render.resolution_percentage=100
    S.view_settings.view_transform='Standard'
if "detail" in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("out/lh-supper-cook2.glb"),bone_heuristic="BLENDER")
    next(o for o in S.objects if o.type=="ARMATURE").data.pose_position="REST"
    n=next(o for o in S.objects if o.type=="MESH").active_material.node_tree.nodes
    n.active=next(k for k in n if k.type=="TEX_IMAGE")
    look((0,-10,1.42),(0,0,.733),.36,940,670)
    S.render.engine="BLENDER_WORKBENCH"
    S.display.shading.light="FLAT"
    S.display.shading.color_type="TEXTURE"
    S.render.filepath=here+"/tmp/detail.png"
    bpy.ops.render.render(write_still=True)
    sys.exit(0)
if 'ref' in args:
    print(arm.name,old.name,old.matrix_world,old.data.color_attributes.keys(),arm.matrix_world)
    for b in arm.data.bones:print(b.name,b.head_local,b.tail_local)
    for a in bpy.data.actions:print(a.name,a.frame_range)
    for i,ang in enumerate([0,90,180,270,35,145]):
        m=bpy.data.objects.new('temp',old.data)
        S.collection.objects.link(m)
        m.matrix_world=Matrix.Translation(((i-2.5)*.89,0,0))@Matrix.Rotation(radians(ang),4,'Z')@old.matrix_world
    old.hide_render=True
    look((0,-10,1.3),(0,0,.55),5.34,2400,600)
    S.render.engine='BLENDER_WORKBENCH'
    sh=S.display.shading
    sh.light='STUDIO'
    sh.color_type='VERTEX'
    S.render.filepath=here+'/tmp/ref.png'
    bpy.ops.render.render(write_still=True)
else:
    import sculpt as sc
    import bmesh
    M=bpy.data.meshes.new("Cage")
    M.from_pydata([v*.001 for v in sc.P],[],sc.F)
    M.update()
    live=sorted(sc.nbr);orig={v:i for i,v in enumerate(live)}
    for e in M.edges:e.use_seam=tuple(sorted(e.vertices[:])) in sc.cuts
    B=bmesh.new()
    B.from_mesh(M)
    bmesh.ops.delete(B,geom=[v for v in B.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(B,faces=B.faces[:])
    print('topology',len(B.verts),len(B.edges),len(B.faces),sum(len(f.verts)-2 for f in B.faces),'tris',len([e for e in B.edges if not e.is_manifold]),'open edges')
    oldindex=B.faces.layers.int.new("patch")
    for i,f in enumerate(B.faces):f[oldindex]=i
    bmesh.ops.triangulate(B,faces=B.faces[:],quad_method="BEAUTY")
    B.faces.index_update()
    for k in range(18):
        for ed in B.edges:
            a,b=ed.verts
            delta=b.co-a.co
            if delta.length<.00825:
                step=delta.normalized()*(.00825-delta.length)*.5
                a.co-=step; b.co+=step
    B.normal_update()
    sc.ID=[sc.ID[f[oldindex]] for f in B.faces]
    B.to_mesh(M)
    M.update()
    from mathutils.bvhtree import BVHTree
    def audit(M):
        M.calc_loop_triangles()
        T=M.loop_triangles
        A=BVHTree.FromPolygons([v.co for v in M.vertices],[f.vertices[:] for f in T],all_triangles=True)
        bad=[(i,j) for i,j in A.overlap(A) if i<j and not set(T[i].vertices[:])&set(T[j].vertices[:])]
        print('overlaps',len(bad))
        def show(i):
            tri=T[i]
            return sc.ID[tri.polygon_index],tuple(round(x*1000) for x in tri.center)
        import collections
        print(collections.Counter((show(i)[0],show(j)[0]) for i,j in bad))
        for i,j in bad[::8]:print(show(i),show(j))
    audit(M)
    bpy.data.objects.remove(old,do_unlink=True)
    def display(m,fn,color='MATERIAL',angles=[0,90,180,40],px=1800):
        for i,ang in enumerate(angles):
            o=bpy.data.objects.new('tmp',m)
            S.collection.objects.link(o)
            o.matrix_world=Matrix.Translation(((i-(len(angles)-1)*.5)*.90,0,0))@Matrix.Rotation(radians(ang),4,'Z')
        look((0,-10,1.35),(0,0,.55),.90*len(angles),px,int(px*1.32/(.9*len(angles))))
        S.render.engine='BLENDER_WORKBENCH'
        sh=S.display.shading
        sh.light='STUDIO' if color=='MATERIAL' else 'FLAT'
        sh.color_type=color
        sh.show_object_outline=False
        sh.show_cavity=(color=='MATERIAL')
        S.render.filepath=here+'/tmp/'+fn+'.png'
        bpy.ops.render.render(write_still=True)
    if 'clay' in args and 'check' not in args:display(M,'clay')
    import collections
    z=[v.co.z for v in M.vertices]
    print('height',max(z),min(z))
    print('short edges',sorted([round(e.calc_length()*1000,3) for e in B.edges])[:18])
    print('sharpest angles',sorted([(round(degrees(e.calc_face_angle())),sc.ID[e.link_faces[0].index],tuple(round(k*1000) for k in e.verts[0].co)) for e in B.edges],reverse=True)[:15])
    hero=bpy.data.objects.new('soft',M)
    S.collection.objects.link(hero)
    hero.parent=arm
    mod=hero.modifiers.new('cook2','ARMATURE');mod.object=arm
    for b in arm.data.bones:hero.vertex_groups.new(name=b.name)
    for idx,k in enumerate(live):
        for b,w in sc.W[k].items():
            if w>0:hero.vertex_groups[b].add([idx],w,'REPLACE')
    for f in M.polygons:f.use_smooth=True
    def unwrap():
        bpy.ops.object.select_all(action='DESELECT')
        hero.select_set(True);bpy.context.view_layer.objects.active=hero
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=.001,iterations=20,no_flip=True)
        bpy.ops.object.mode_set(mode='OBJECT')
        def islands():
            seen=set()
            graph=collections.defaultdict(set)
            for e in B.edges:
                if not e.seam:
                    a,b=[f.index for f in e.link_faces]
                    graph[a].add(b);graph[b].add(a)
            for f in M.polygons:
                if f.index in seen:continue
                q={f.index};group=set()
                while q:
                    k=q.pop()
                    group.add(k);seen.add(k);q.update(graph[k]-seen)
                yield sorted(group)
        def inspect(autosize):
            M.calc_loop_triangles()
            uv=M.uv_layers.active.data
            groups=list(islands())
            I={f:i for i,g in enumerate(groups) for f in g}
            arr=collections.defaultdict(list)
            for t in M.loop_triangles:
                pts=[Vector(uv[j].uv).to_3d() for j in t.loops]
                a,b,c=pts
                arr[I[t.polygon_index]].append(((b-a).cross(c-a).z*.5,t.area,t))
            total=0
            for i,ts in arr.items():
                g=groups[i]
                nam=sc.ID[g[0]]
                center=sum([M.polygons[j].center for j in g],Vector())/len(g)
                uarea=sum(abs(a) for a,b,t in ts)
                marea=sum(b for a,b,t in ts)
                total+=uarea
                rev=[tuple(round(x*1000) for x in t.center) for a,b,t in ts if a<=0]
                if autosize:
                    scale={'head':1.47 if center.y<-.05 else .78,'nose':1.47,'foot':.86,'pom':.91,'tail':.8,'body':1.16 if center.y<0 else 1.04,'arm':.85,'hat':.92,'hand':.95}.get(nam,1)
                    scale*=.39*sqrt(marea/max(1.e-12,uarea))
                    for f in g:
                        for l in M.polygons[f].loop_indices:uv[l].uv*=scale
                else:
                    print(i,nam,len(g),tuple(round(x*1000) for x in center),round(uarea*100,2),round(1024*sqrt(uarea/marea)),len(rev),rev[:4])
            if not autosize: print("coverage",total)
        inspect(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.uv.select_all(action='SELECT')
        bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00425,shape_method='CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT')
        inspect(False)
    if 'clay' not in args:
        unwrap()
        import paint
        pic=paint.paint(M,'quick' in args)
        mat=bpy.data.materials.get("wax")
        # material uses a single image
        n=mat.node_tree.nodes
        n.clear()
        tex=n.new('ShaderNodeTexImage')
        tex.image=pic
        out=n.new('ShaderNodeOutputMaterial')
        glow=n.new('ShaderNodeEmission')
        mat.node_tree.links.new(tex.outputs[0],glow.inputs[0])
        mat.node_tree.links.new(glow.outputs[0],out.inputs[0])
        n.active=tex
        M.materials.append(mat)
        hero.hide_render=True
        if 'finish' not in args:display(M,'review','TEXTURE',[0,90,180,-90,-34],2450)
    import exchange
    mot=exchange.Motion(hero)
    exchange.close_test(M)
    if "check" in args:mot.inspect(steps=2)
    if 'clay' not in args:
        exchange.save(hero)
        import verify
        verify.verify()
        if 'finish' in args:
            import stage
            for mode in ('study','game','sheet'):
                if mode in args or mode=='sheet':stage.board(hero,look,mot,mode)
    if "reopen" in args:
        # Reopen the actual export with Blender and check action slots, skinning and image links.
        expected={a.name:tuple(a.frame_range) for a in bpy.data.actions}
        bpy.ops.wm.read_factory_settings(use_empty=True)
        S=bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(exchange.dst),bone_heuristic='BLENDER')
        rig=next(o for o in S.objects if o.type=='ARMATURE')
        loaded=next(o for o in S.objects if o.type=='MESH')
        got={a.name:tuple(a.frame_range) for a in bpy.data.actions}
        print('Reopened',got,loaded.name,loaded.active_material.name)
        assert expected==got
        n=loaded.active_material.node_tree.nodes
        n.active=next(k for k in n if k.type=='TEX_IMAGE')
        assert tuple(n.active.image.size)==(1024,1024)
        loaded.hide_render=True
        rig.data.pose_position="REST"
        display(loaded.data,"reopened","TEXTURE",[0,56,160,-30],2200)
