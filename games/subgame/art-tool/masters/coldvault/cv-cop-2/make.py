import bpy,sys,os,math,struct,json,time
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi,radians
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=60
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/cv-moves.glb"),bone_heuristic='BLENDER',guess_original_bind_pose=False)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
for o in list(scene.objects):
 if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
import form,paint,bmesh,atelier,layout,pickle,delivery,subprocess
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
os.makedirs('hd',exist_ok=True)
if not args or args==['--']:args=['export','sheet','audit','check']
if 'reuse' not in args:
    sculpt=atelier.build()
    pair=[atelier.reduce(sculpt,far) for far in [0,1]]
    del sculpt
    pickle.dump(pair,open('hd/meshes.bin','wb'))
else:pair=pickle.load(open('hd/meshes.bin','rb'))
def model(data,far=False):
    points,w,bones,faces,uv,zones=data
    w=atelier.soften(points,w,faces,bones)
    me=bpy.data.meshes.new('Breacher')
    me.from_pydata(points.tolist(),[],faces)
    me.update()
    obj=bpy.data.objects.new('body-far' if far else 'body',me)
    scene.collection.objects.link(obj)
    layer=me.uv_layers.new()
    a=np.concatenate(uv).astype('f');a[:,1]=1-a[:,1]
    layer.data.foreach_set('uv',a.ravel())
    for name in ['Watch','head']:me.materials.append(bpy.data.materials.new(name))
    me.polygons.foreach_set('material_index',(np.array(zones)<2).astype('i'))
    bm=bmesh.new();bm.from_mesh(me)
    print('bad edges',sum(not e.is_manifold or not e.is_contiguous for e in bm.edges))
    for f in bm.faces:f.smooth=True
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(signed=True),len(bm.faces))
    bm.to_mesh(me);bm.free()
    for b in bones:obj.vertex_groups.new(name=b)
    for i,vals in enumerate(w):
        j=np.argsort(-vals)[:4]
        for k in j:
            if vals[k]>1e-6:obj.vertex_groups[int(k)].add([i],float(vals[k]/vals[j].sum()),'REPLACE')
    obj.modifiers.new('Skin','ARMATURE').object=rig
    rig.animation_data.action=None
    rig.animation_data.use_nla=False
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    me.update()
    return obj
body=model(pair[0]);low=model(pair[1],True);low.hide_render=True
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.world=bpy.data.worlds.new('stage')
scene.world.color=(.33,.31,.30)
scene.render.engine='CYCLES'
scene.cycles.samples=1
scene.cycles.use_denoising=False
scene.render.resolution_percentage=100
scene.render.film_transparent=True
cam=bpy.data.objects.new('inspection',bpy.data.cameras.new('orthographic'))
cam.data.type='ORTHO'
scene.collection.objects.link(cam)
scene.camera=cam
def frame(x,y,z,yaw,pitch,w,h,scale,path):
    yaw=radians(yaw);pitch=radians(pitch)
    n=Vector((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
    cam.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
    cam.location=Vector((x,y,z))+n*6
    cam.data.ortho_scale=scale*max(1,w/h)
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
def diagnostics(obj):
    from mathutils.bvhtree import BVHTree
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=obj.evaluated_get(deps).data
    b=bmesh.new();b.from_mesh(mesh)
    b.faces.ensure_lookup_table();tree=BVHTree.FromBMesh(b)
    bad=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(b.faces[i].verts)&set(b.faces[j].verts)]
    print('intersections',len(bad),[tuple([v.index for v in b.faces[q].verts]for q in (i,j)) for i,j in bad[:24]])
    v=np.array([p.co[:] for p in mesh.vertices])*1000
    print('extents',v.min(0),v.max(0),'where',[[round(t) for t in v[b.faces[i].verts[0].index]] for i,j in bad[:18]])
    b.free()
if 'check' in args:
    bpy.context.view_layer.update()
    diagnostics(body);diagnostics(low)
def light(pos,color,energy,size):
    bulb=bpy.data.lights.new('Softbox','AREA');bulb.color=color;bulb.energy=energy*.59;bulb.shape='DISK';bulb.size=size
    o=bpy.data.objects.new('Softbox',bulb);scene.collection.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector((0,0,1.13))-o.location).to_track_quat('-Z','Y').to_euler()
light((-2,-3,4),(1,.87,.77),215,2.7)
light((2.5,-1.1,2.6),(.66,.81,1),122,2.2)
light((1.1,1.75,3.4),(1,.86,.69),196,1.85)
light((-2,2,2.8),(.75,.83,1),98,2.3)
scene.cycles.max_bounces=1
scene.cycles.use_adaptive_sampling=False
def preview(prefix):
    for i,ang in enumerate([0,90,180,-40,42,-90]):frame(0,0,.9,ang,3,512,1060,1.89,prefix+'view%d'%i)
    for i,ang in enumerate([0,45,90]):frame(0,-.015,1.605,ang,1,560,640,.367,prefix+'face%d'%i)
if 'clay' in args:
    scene.cycles.samples=9;scene.cycles.use_denoising=True
    scene.world.color=(.12,.12,.12)
    preview('clay')
def pose(name,f):
    a=bpy.data.actions[name]
    rig.animation_data.action=a
    rig.animation_data.action_slot=a.slots[0]
    v=(1-f)*a.frame_range[0]+f*a.frame_range[1]
    scene.frame_set(int(v),subframe=v-int(v))
    bpy.context.view_layer.update()
def bake():
    for lod,obj in enumerate([body,low]):
        m=obj.data;m.calc_tangents()
        uv=m.uv_layers.active.data
        for h in range(2):
            a=np.array([(*uv[i].uv,*m.vertices[m.loops[i].vertex_index].normal,*m.loops[i].tangent,m.loops[i].bitangent_sign) for f in m.polygons if f.material_index==h for i in f.loop_indices],'f')
            a[:,1]=1-a[:,1]
            with open('hd/low%d%d.bin'%(h,lod),'wb') as out:
                np.array([len(a)//3],'i').tofile(out);a.tofile(out)
    if not os.path.isfile('hd/baker') or os.path.getmtime('bake.cpp')>os.path.getmtime('hd/baker'):
        subprocess.run(['c++','-std=c++20','-O3','-fmodules-cache-path=hd','bake.cpp','-o','hd/baker'],check=True,env={**os.environ,'TMPDIR':base+'/hd'})
    subprocess.run(['hd/baker','112'],check=True)
if 'bake' in args or ('export' in args and 'reuse' not in args):bake()
if 'paint' in args or ('export' in args and 'reuse' not in args):
    import textile
    textile.maps()
def adjust_far(obj):
    m=obj.data;layer=m.uv_layers.active.data
    for f in m.polygons:
        for i in f.loop_indices:
            uv=layer[i].uv
            uv.y=uv.y*.25 if f.material_index else .25+uv.y*.75
        f.material_index=0
    m.materials.pop(index=1);m.update()
adjust_far(low)
def shader(obj,lit):
    scene.cycles.use_denoising=lit
    scene.cycles.samples=20 if lit else 1
    scene.cycles.max_bounces=1
    scene.cycles.diffuse_bounces=0
    scene.world.color=(.50,.52,.55)
    for i,mat in enumerate(obj.data.materials):
        mat.use_nodes=True
        nt=mat.node_tree;nt.nodes.clear()
        node=nt.nodes.new;link=nt.links.new
        def attach(name):
            q=node('ShaderNodeTexImage')
            q.image=bpy.data.images.load(os.path.abspath('hd/%d-%s.jpg'%(i if obj==body else 2,name)),check_existing=True)
            q.image.colorspace_settings.name='sRGB' if name=='color' else 'Non-Color'
            return q
        tex=attach('color')
        out=node('ShaderNodeOutputMaterial')
        if lit:
            sh=node('ShaderNodeBsdfPrincipled')
            n=node('ShaderNodeNormalMap')
            link(attach('normal').outputs[0],n.inputs['Color']);link(n.outputs[0],sh.inputs['Normal'])
            parts=node('ShaderNodeSeparateColor')
            link(attach('orm').outputs[0],parts.inputs[0])
            link(parts.outputs[1],sh.inputs['Roughness'])
            link(parts.outputs[2],sh.inputs['Metallic'])
            ao=node('ShaderNodeMixRGB');ao.blend_type='MULTIPLY'
            ao.inputs[0].default_value=.42
            link(tex.outputs[0],ao.inputs[1]);link(parts.outputs[0],ao.inputs[2])
            link(ao.outputs[0],sh.inputs[0])
        else:
            sh=node('ShaderNodeEmission');link(tex.outputs[0],sh.inputs[0])
        link(sh.outputs[0],out.inputs[0]);nt.nodes.active=tex
if 'preview' in args:
    shader(body,False);preview('flat')
    body.hide_render=True;low.hide_render=False
    shader(low,False)
    for i,a in enumerate([0,58,150,-90]):frame(0,0,.89,a,2,232,475,1.90,'distant%d'%i)
    body.hide_render=False;low.hide_render=True
    shader(body,True)
    for i,ang in enumerate([0,90,180,-31]):frame(0,0,.9,ang,3,512,1060,1.89,'litview%d'%i)
    for i,ang in enumerate([0,36,90]):frame(0,-.015,1.61,ang,1,608,720,.397,'litface%d'%i)
if 'export' in args:
    delivery.save(body)
    delivery.save(low,True)
if 'sheet' in args or 'audit' in args:
    import gallery
    gallery.start(globals())
    if 'audit' in args:gallery.audit()
    if 'sheet' in args:gallery.sheet()
if 'export' in args or 'sheet' in args:
    import verify
    verify.report()
if 'stress' in args:
    import gallery
    gallery.start(globals())
    shader(body,False)
    for i,(action,t,yaw) in enumerate([('throw',.5,-122),('throw',.5,-39),('glad',.42,-18),('rifle-fire',.25,-110),('crouch-f',.18,67),('aim-up',0,-53),('ladder',.62,-40),('out-crouch',.48,78)]):
        a=gallery.showpose(action,t,yaw,504,685,el=9,gun=False,scale=2)
        bg=gallery.backdrop(504,685);gallery.place(bg,0,0,a,2)
        paint.write('hd/stress%d.png'%i,bg)

# Last pass uses the actual GLBs with Blender's glTF importer.
if 'roundtrip' in args or ('export' in args and 'sheet' in args):
    for suffix in ('','-far'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps=60
        bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/cv-cop-2'+suffix+'.glb'),bone_heuristic='BLENDER',guess_original_bind_pose=False)
        objs=list(bpy.context.scene.objects)
        arm,=[o for o in objs if o.type=='ARMATURE']
        # Blender creates an additional display mesh for bone shapes.
        skin,=[o for o in objs if o.type=='MESH' and o.name=='body']
        if arm.animation_data:
            arm.animation_data.action=None;arm.animation_data.use_nla=False
        # The importer represents the height adjustment on the root pose bone.
        assert abs(arm.pose.bones['root'].scale.x-1.88/1.78)<1e-5
        for b in arm.pose.bones:
            if b.name!='root':b.matrix_basis=Matrix.Identity(4)
        bpy.context.view_layer.update()
        state=skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pos=np.array([(state.matrix_world@v.co)[:] for v in state.data.vertices])
        print('Read back',suffix or 'main',skin.name,[m.name for m in skin.data.materials],len(arm.data.bones),len(bpy.data.actions),pos.min(0),pos.max(0))
        assert len(arm.data.bones)==40 and len(bpy.data.actions)==(0 if suffix else 42)
        assert abs(pos[:,2].min())<.001 and abs(pos[:,2].max()-1.88)<.001
