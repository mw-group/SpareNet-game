"""Rebuild using node blender.mjs make.py
The scene contains the exact skin evaluated by the control rig, plus Blender
actions. Only runtime animation accessors are replaced in the delivered GLB."""
import os,sys
folder=os.path.dirname(os.path.abspath(__file__))
os.chdir(folder)
for d in ("out","tmp"):os.makedirs(d,exist_ok=True)
sys.path[:0]=[folder,folder+'/refs']
import bpy
from mathutils import Matrix,Quaternion,Vector
from motion import *
from publish import write
outpath='out/sw-moves-swallower2.glb'
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=150
    arm=bpy.data.objects.new('sw-glutton',bpy.data.armatures.new('sw-glutton'))
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        j=arm.data.edit_bones.new(n)
        j.head=a;j.tail=b
        j.align_roll(Vector(Y if abs(unit(b-a)@Y)<.9 else Z))
        if parent:j.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    texfile=os.path.abspath('tmp/ink.jpg')
    with open(texfile,'wb') as f:f.write(view(6,base,data))
    mat=bpy.data.materials.new('Vellum')
    if bpy.app.version<(5,0,0):mat.use_nodes=True
    graph=mat.node_tree
    graph.nodes.clear()
    picture=graph.nodes.new('ShaderNodeTexImage')
    picture.image=bpy.data.images.load(texfile)
    picture.image.pack()
    shader=graph.nodes.new('ShaderNodeEmission')
    graph.links.new(picture.outputs[0],shader.inputs[0])
    graph.links.new(shader.outputs[0],graph.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for i in range(2):
        pts,weights,uv,tri=mesh(i)
        m=bpy.data.meshes.new(base['meshes'][i]['name'])
        m.from_pydata(pts.tolist(),[],tri.tolist())
        m.update()
        layer=m.uv_layers.new(name='UVMap')
        coords=uv[tri.flatten()].copy()
        coords[:,1]=1-coords[:,1]
        layer.data.foreach_set('uv',coords.ravel())
        ob=bpy.data.objects.new(m.name,m)
        sc.collection.objects.link(ob)
        m.materials.append(mat)
        for j,n in enumerate(bones):
            grp=ob.vertex_groups.new(name=n)
            for z in np.where(weights[:,j]>0)[0]:grp.add([int(z)],float(weights[z,j]),'REPLACE')
        ob.parent=arm
        ob.modifiers.new('sw-glutton','ARMATURE').object=arm
        ob.hide_render=ob.hide_viewport=not i
    arm.show_in_front=False
    arm.hide_render=True
    arm.animation_data_create()
    bpy.context.view_layer.update()
    return arm

def bake(arm):
    g,buf=read('refs/sw-swallower.glb')
    old=min(s['input'] for a in g['animations'] for s in a['samplers'])
    bv=g['accessors'][old]['bufferView']
    del buf[g['bufferViews'][bv]['byteOffset']:]
    del g['accessors'][old:],g['bufferViews'][bv:]
    g['animations']=[]
    def access(array,kind):
        val=np.asarray(array,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=val.nbytes))
        buf.extend(val.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(val),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(val.min())],max=[float(val.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    bind={n:np.array(j.matrix_local.to_3x3()) for n,j in arm.data.bones.items()}
    for name in dur:
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        ts=keys(name);poses=[sample_motion(name,t) for t in ts]
        times=access(np.array(ts)/30,'SCALAR')
        a=dict(name=name,channels=[],samplers=[])
        g['animations'].append(a)
        def channel(n,path,values):
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=names.index(n),path=path)))
            a['samplers'].append(dict(input=times,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(par,origin,tip) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][names.index(n)]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            baseq=Quaternion((w,x,y,z))
            last=None;rots=[];trans=[];scales=[]
            R=bind[n]
            for t,f in zip(ts,poses):
                q=Matrix(R.T@f.r[par].T@f.r[n]@R).to_quaternion() if par else Quaternion((1,0,0,0))
                if last and last.dot(q)<0:q.negate()
                last=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=t,group=n)
                vq=(baseq@q).normalized()
                rots.append([vq.x,vq.y,vq.z,vq.w])
                if n in ('root','hips'):
                    local=R.T@(f.pos[n]-origin)
                    pb.location=local;pb.keyframe_insert('location',frame=t,group=n)
                    trans.append(list(Vector(node.get('translation',(0,0,0)))+baseq@Vector(local)))
                if n.startswith('belly'):
                    scale=f.scale[n]/f.scale[par]
                    pb.scale=(scale,)*3;pb.keyframe_insert('scale',frame=t,group=n)
                    scales.append([scale]*3)
            channel(n,'rotation',rots)
            if trans:channel(n,'translation',trans)
            if scales:channel(n,'scale',scales)
        for lay in action.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print(name,len(ts),action.frame_range[:])
        arm.animation_data.action=None
        for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    write(outpath,g,buf)
    arm.animation_data.action=bpy.data.actions['die']
    bpy.context.scene.frame_set(80)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motions.blend'),compress=True)

def portrait():
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_specular_highlight=False;sc.display.shading.show_object_outline=False
    sc.display.shading.show_cavity=False;sc.display.shading.show_shadows=False
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=860;sc.render.resolution_y=740;sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(4,-8,2.3)
    cam.rotation_euler=(Vector((0,-.42,1.34))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=5.1
    sc.render.filepath=os.path.abspath('tmp/blender.png')
    bpy.ops.render.render(write_still=True)

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'check' not in args:
    arm=setup()
    bake(arm)
    if 'portrait' in args:portrait()
import check
check.run(outpath)
if 'check' not in args:
    import shutil,subprocess
    python=shutil.which('python3') or '/opt/homebrew/bin/python3'
    subprocess.run([python,os.path.join(folder,'sheet.py')],cwd=folder,check=True,
        env={k:v for k,v in os.environ.items() if k not in ('PYTHONHOME','PYTHONPATH')})
