"""Run with node blender.mjs make.py. The -- ref mode renders the supplied figure.
The -- fast option is for a draft sheet with reduced sampling.
concept.png is the local art plate produced using the brief in concept-prompt.txt.
"""
import os,sys
import bpy
from mathutils import Matrix
from math import pi, radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[x for x in args if x!='--']
for d in ('tmp','out'):os.makedirs(d,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=root+'/refs/bibi.glb',bone_heuristic='BLENDER')
rig=next(o for o in s.objects if o.type=='ARMATURE')
body=next(o for o in s.objects if o.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()

def prepare():
    s.render.engine='CYCLES'
    s.cycles.samples=4
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    s.world=bpy.data.worlds.new('paper')
    s.world.color=(.775,.82,.823)
    cam=bpy.data.objects.new('camera',bpy.data.cameras.new('cam'))
    s.collection.objects.link(cam)
    cam.data.type='ORTHO'
    s.camera=cam
    return cam
def views(obj,ang,width,height,scale,path,el=0):
    cam=prepare()
    cam.data.ortho_scale=scale*max(1,width*len(ang)/height)
    cam.location=(0,-8,.815)
    cam.rotation_euler=(pi/2,0,0)
    s.render.resolution_x=width*len(ang)
    s.render.resolution_y=height
    s.render.filepath=root+'/'+path+'.png'
    snap=bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj.hide_render=True
    copies=[]
    for i,a in enumerate(ang):
        o=bpy.data.objects.new('preview',snap)
        s.collection.objects.link(o)
        o.matrix_world=Matrix.Translation(((i-(len(ang)-1)/2)*scale*width/height,0,.815))@Matrix.Rotation(radians(el),4,'X')@Matrix.Rotation(-radians(a),4,'Z')@Matrix.Translation((0,0,-.815))@obj.matrix_world
        copies.append(o)
    bpy.ops.render.render(write_still=True)
    for o in copies: bpy.data.objects.remove(o,do_unlink=True)
    obj.hide_render=False
if 'ref' in args:
    print(rig,rig.matrix_world,body,body.matrix_world)
    for b in rig.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print(body.data.color_attributes[:])
    m=body.data.materials[0]
    n=m.node_tree.nodes
    col=n.new('ShaderNodeVertexColor')
    col.layer_name=body.data.color_attributes[0].name
    em=n.new('ShaderNodeEmission')
    m.node_tree.links.new(col.outputs[0],em.inputs[0])
    m.node_tree.links.new(em.outputs[0],n.get('Material Output').inputs[0])
    views(body,[0,90,180,-90,36],350,530,1.8,'tmp/ref')
if 'ref' not in args:
    import sculpt as sc
    import bmesh
    from mathutils.bvhtree import BVHTree
    def meshbuild():
        old=body.data
        me=bpy.data.meshes.new('body')
        me.from_pydata([tuple(x/1000. for x in v) for v in sc.V],[],sc.F)
        body.data=me
        bpy.data.meshes.remove(old)
        me.name='body'
        uv=me.uv_layers.new(name='UVMap')
        for i,p in enumerate(me.polygons):
            x,y,w,h=sc.atlas[sc.K[i]]
            for j,(u,v) in zip(p.loop_indices,sc.U[i]):
                uv.data[j].uv=((x+w*u)/1024,1-(y+h*v)/1024)
            p.use_smooth=True
        for b in rig.data.bones:body.vertex_groups.new(name=b.name)
        for i,weights in enumerate(sc.W):
            for b,w in weights.items():body.vertex_groups[b].add([i],w,'REPLACE')
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
        assert all(e.is_manifold for e in bm.edges)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
        bm.to_mesh(me);bm.free()
        me.update()
        print('totals',len(me.vertices),len(me.polygons))
        return me
    me=meshbuild()
    from geometry_checks import clearance
    assert len(me.polygons)<=5500
    assert all((me.vertices[a].co-me.vertices[b].co).length>=.008 for a,b in [e.vertices for e in me.edges])
    assert clearance(me)==0
    faces=[list(f.vertices) for f in me.polygons]
    def check_pose(data):
        tree=BVHTree.FromPolygons([v.co for v in data.vertices],faces,all_triangles=True)
        pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
        if pairs:raise ValueError(('Self intersection',s.frame_current,pairs[:5]))
    check_pose(me)
    from paint import texture
    tex=texture(me,'fast' in args)
    m=bpy.data.materials.get('wax') or bpy.data.materials.new('wax')
    n=m.node_tree.nodes
    n.clear()
    col=n.new('ShaderNodeTexImage')
    col.image=tex
    em=n.new('ShaderNodeEmission')
    m.node_tree.links.new(col.outputs[0],em.inputs[0])
    m.node_tree.links.new(em.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0])
    me.materials.append(m)
    views(body,[0,90,180,37],420,690,1.79,'tmp/study')
    def pose(name,frame):
        rig.data.pose_position='POSE'
        a=rig.animation_data
        for t in a.nla_tracks:t.mute=True
        a.action=None
        for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
        if name:
            a.action=bpy.data.actions[name]
            a.action_slot=a.action.slots[0]
        s.frame_set(frame)
        bpy.context.view_layer.update()
    # Exercise the actual imported Blender actions, including clips that start on frame zero.
    tests=0
    for action in bpy.data.actions:
        for fi in range(int(action.frame_range.x),int(action.frame_range.y)+1):
            pose(action.name,fi)
            ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            check_pose(ev.data)
            tests+=1
        print('Checked',action.name,tuple(action.frame_range))
    from glb import pack,verify
    path='out/lh-answerisle-bibi.glb'
    pack(body,path)
    verify(path,f'The mesh passed a 4 mm rest clearance test. I checked {tests} frames at {s.render.fps} fps in Blender. No non-adjacent triangles intersected at those frames.')
    # Create the final sheet from a fresh import of the delivery file.
    if 'mesh-only' not in args:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
        rig=next(o for o in s.objects if o.type=='ARMATURE')
        body=next(o for o in s.objects if o.type=='MESH')
        import display
        tex=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
        body.data.materials[0]=display.emission('unlit',tex=tex)
        display.distance(body,pose)
        display.sheet(body,pose,'fast' in args)
