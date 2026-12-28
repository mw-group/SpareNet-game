"""Build with node blender.mjs make.py. Optional stages after -- are
ref (source), test (clay), quick preview (texture draft and poses),
motion (per-frame contact diagnostics), and check (extra surface tests).
"""
import bpy,math,os,sys,mathutils as mu
from math import *
import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ("out","tmp"): (root/folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=str(root/'refs/hero.glb'),bone_heuristic='BLENDER')
body=bpy.data.objects['body']
rig=next(o for o in s.objects if o.type=='ARMATURE')
def rest():
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
def emissive(material, color):
    nodes=material.node_tree.nodes
    shader=nodes.new('ShaderNodeEmission')
    links=material.node_tree.links
    links.new(color,shader.inputs['Color'])
    links.new(shader.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def setup():
    s.render.engine='CYCLES'
    s.cycles.samples=2
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.film_transparent=True
    s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    bpy.ops.object.camera_add()
    s.camera=bpy.context.object
def look(a=0,b=0,center=(0,0,.83),width=1.38,dist=0):
    cam=s.camera
    cam.data.type='PERSP' if dist else 'ORTHO'
    cam.data.ortho_scale=width
    cam.data.lens=36*(dist or 5)/width
    cam.rotation_euler=(radians(90-b),0,radians(a))
    cam.location=mu.Vector(center)+cam.rotation_euler.to_matrix()@mu.Vector((0,0,dist or 6))
def turnaround(file,angles=[0,90,180,270,40],height=540,width=404):
    setup()
    s.render.resolution_x=width
    s.render.resolution_y=height
    for i,a in enumerate(angles):
        look(a,0,width=1.84)
        s.render.filepath=str(root/f'tmp/{file}{i}.png')
        bpy.ops.render.render(write_still=True)
if 'ref' in args:
    rest()
    print('objects',[(o.name,o.type) for o in s.objects])
    print('arm',rig.matrix_world,'body',body.matrix_world)
    print('bind',[(b.name,tuple(b.head_local),tuple(b.tail_local)) for b in rig.data.bones])
    print('acts',s.render.fps,[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    mat=body.data.materials[0]
    for n in mat.node_tree.nodes:print(n.type)
    att=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    print('color',body.data.color_attributes.keys())
    att.layer_name=body.data.color_attributes[0].name
    emissive(mat,att.outputs[0])
    turnaround('ref')
def action(name,frame):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    for track in ad.nla_tracks:track.mute=True
    ad.action=None
    for pb in rig.pose.bones:pb.matrix_basis=mu.Matrix.Identity(4)
    ad.action=bpy.data.actions[name]
    s.frame_set(frame)
if 'poses' in args:
    rest()
    for group in body.vertex_groups:
        positions=[v.co for v in body.data.vertices if any(g.group==group.index and g.weight>.6 for g in v.groups)]
        if positions:print(group.name,np.min(positions,axis=0),np.max(positions,axis=0))
    for a in bpy.data.actions:
        print(a.name)
        for f in range(1,int(a.frame_range[1])+1,max(2,2*round((a.frame_range[1]-1)/8))):
            action(a.name,f)
            print(f,*[tuple(round(x*1000) for x in (rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()@mu.Vector(p))) for n,p in zip(['armL','armR','legR','head'],[(-.443,-.024,.49),(.443,-.024,.49),(.13,-.05,.08),(0,0,1.24)])])
if not any(k in args for k in ['ref','poses']):
    import sculpt as m
    m.body()
    print('vertex',len(m.V),'triangles',sum(len(f)-2 for f in m.F),m.Counter(m.tag))
    rest()
    import bmesh
    # wind consistently and triangulate deterministically, preserve custom corners
    def triangulate():
        bm=bmesh.new()
        verts=[bm.verts.new(co) for co in m.V]
        key=bm.faces.layers.int.new('id')
        for i,f in enumerate(m.F):
            poly=bm.faces.new([verts[k] for k in f])
            poly[key]=i
        bm.verts.index_update()
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
        print('volume',bm.calc_volume(signed=True),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
        if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
        faces=[];uv=[];param=[];tags=[]
        for f in bm.faces:
            ids=[v.index for v in f.verts]
            k=f[key]
            ii=[m.F[k].index(n) for n in ids]
            faces.append(ids);uv.append([m.UV[k][i] for i in ii]);param.append([m.P[k][i] for i in ii]);tags.append(m.tag[k])
        bm.free()
        used=sorted(set(sum(faces,[])))
        return np.array(m.V)[used],np.searchsorted(used,faces),np.array(uv),np.array(param),np.array(tags),[m.W[i] for i in used]
    V,F,U,P,T,W=triangulate()
    # Align the soles with zero and match measured rest height
    from package import SRC,inspect
    h=float(np.ptp(inspect(SRC)[6]['POSITION'][:,1]))*1000
    V[:,2]-=(V[:,2].max()-h)*np.clip((V[:,2]-1510)/(V[:,2].max()-1510),0,1)
    print('bounds',V.min(0),V.max(0),'atlas',U.min((0,1)),U.max((0,1)))
    def check(V,detail=False):
        tree=mu.bvhtree.BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
        collisions=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
        if detail:
            print('intersections',len(collisions),m.Counter((str(T[i]),str(T[j])) for i,j in collisions))
            for i,j in collisions[:30]:print(i,j,T[i],T[j], np.round(P[i].mean(0),2),np.round(P[j].mean(0),2),np.round(V[F[i]].mean(0)))
        return tree,collisions
    tree,rest_intersections=check(V,True)
    assert not rest_intersections and len(F)<=5500
    if "check" in args or "quick" not in args:
        import meshcheck
        meshcheck.audit(V,F,T,P,U)
        meshcheck.separation(V,F,T,P,tree)
    mesh=bpy.data.meshes.new('new')
    mesh.from_pydata(V*.001,[],F)
    old=body.data
    body.data=mesh
    bpy.data.meshes.remove(old)
    mesh.name='body'
    for name in [b.name for b in rig.data.bones]:
        g=body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
        for i,w in enumerate(W):
            if name in w:g.add([i],w[name],'REPLACE')
    layer=mesh.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',(U/1024.).astype('f').ravel())
    for poly in mesh.polygons:poly.use_smooth=True
    mesh.update()
    if 'test' in args:
        mat=bpy.data.materials['wax']
        mesh.materials.append(mat)
        att=mat.node_tree.nodes.new('ShaderNodeNewGeometry')
        dp=mat.node_tree.nodes.new('ShaderNodeVectorMath');dp.operation='DOT_PRODUCT'
        dp.inputs[1].default_value=(-.28,-.4,.4)
        mat.node_tree.links.new(att.outputs['Normal'],dp.inputs[0])
        add=mat.node_tree.nodes.new('ShaderNodeMath')
        mat.node_tree.links.new(dp.outputs[1],add.inputs[0])
        add.inputs[1].default_value=.32
        emissive(mat,add.outputs[0])
        turnaround('clay',height=660,width=486)
    if 'motion' in args or not any(k in args for k in ("test","quick")):
        for a in bpy.data.actions:
            worst=[];count=m.Counter()
            for frame in range(0,int(a.frame_range[1])+1):
                action(a.name,frame)
                ver=np.zeros(V.shape,'f')
                body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',ver.ravel())
                tr,c=check(ver*1000)
                count.update(tuple(sorted((str(T[i]),str(T[j])))) for i,j in c)
                worst.append(len(c))
            print(a.name,max(worst),np.argmax(worst),count)
            action(a.name,int(np.argmax(worst)))
            body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co',ver.ravel())
            import inspect_pose
            inspect_pose.investigate(ver,F,T,P,check(ver*1000)[1])
    if not any(k in args for k in ('test','motion')):
        rest()
        import palette
        def jpeg(tex):
            img=bpy.data.images.new('Pigment',width=1024,height=1024,alpha=False)
            img.pixels.foreach_set(np.dstack((tex,np.ones((1024,1024)))).astype('f').ravel())
            img.filepath_raw=str(root/'tmp/wax.jpg')
            img.file_format='JPEG'
            img.save(quality=98)
            return bpy.data.images.load(str(root/'tmp/wax.jpg'))
        n=np.array([v.normal for v in mesh.vertices])
        img=jpeg(palette.bake(V,F,U,P,T,tree,n,48 if 'quick' in args else 128))
        mat=bpy.data.materials['wax']
        mesh.materials.append(mat)
        node=mat.node_tree.nodes.new('ShaderNodeTexImage')
        node.image=img
        emissive(mat,node.outputs['Color'])
        if 'preview' in args or 'quick' in args:
            turnaround('art',height=816,width=580)
        if 'preview' in args:
            import preview
            preview.panels(args,s,setup,look,action,rig,bpy,root)

        if 'quick' not in args:
            import package
            package.build(mesh,body,rig,Path('tmp/wax.jpg').read_bytes())
            package.report()
            # Clear the work scene. Only the delivered asset is used in the sheet.
            bpy.ops.wm.read_factory_settings(use_empty=True)
            s=bpy.context.scene
            bpy.ops.import_scene.gltf(filepath=str(root/package.GLB),bone_heuristic='BLENDER')
            body=bpy.data.objects['body']
            rig=next(o for o in s.objects if o.type=='ARMATURE')
            mat=body.data.materials[0]
            tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
            assert tuple(tex.image.size)==(1024,1024)
            emissive(mat,tex.outputs['Color'])
            rest()
            import sheet
            sheet.board(s,setup,look,action,body,root)
