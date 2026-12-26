"""Build with node blender.mjs make.py. The arguments 'bake', 'hero', and
'proof' run these stages individually. The final proof uses local Python,
NumPy, Pillow and the C compiler for a deterministic, unlit GLB playback.
"""
import os,sys
sys.dont_write_bytecode=True
BASE=os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)
sys.path[:0]=[BASE,BASE+'/refs']
import bpy
from mathutils import Matrix,Vector,Quaternion
from motion import *
from distance import tailoring
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
def bind():
    # Same edit bone construction and roll as refs/make.py.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0
    arm=bpy.data.objects.new('sw-guide',bpy.data.armatures.new('sw-guide'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n);bone.head=a*.001;bone.tail=b*.001
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    return arm

def bake_clip(arm,model,name,duration):
    size=round(30*duration)+1
    keys=[key(name,j/30.) for j in range(size)]
    clip={}
    # Store the local pose on the actual Blender bones as an editable action.
    act=bpy.data.actions.new(name=name);act.use_fake_user=True
    slot=act.slots.new(id_type='OBJECT',name=arm.name)
    bag=act.layers.new(name).strips.new(type='KEYFRAME').channelbags.new(slot)
    def track(n,kind,data):
        path=arm.pose.bones[n].path_from_id(kind)
        for i,vals in enumerate(data.T):
            f=bag.fcurves.new(path,index=i,group_name=n)
            a=f.keyframe_points
            a.add(len(vals));a.foreach_set('co',np.column_stack([np.arange(size),vals]).astype('f').ravel())
            for k in a:k.interpolation='LINEAR'
            f.update()
    for n,(parent,a,b) in bones.items():
        node=model.g['nodes'][model.ids[n]]
        Q=np.asarray(arm.data.bones[n].matrix_local.to_3x3())
        assert np.max(abs(model.frames[n]-Q))<.00001
        A=np.array([p.d[n][1] for p in keys])
        T=np.array([p.d[n][0] for p in keys])
        if parent:
            inv=np.array([p.d[parent][1].T for p in keys])
            A=inv@A;T=np.einsum('nij,nj->ni',inv,T-[p.transform(parent,a) for p in keys])
        rotLocal=Q.T@A@Q
        loc=(T@Q)*.001
        loc[abs(loc)<1e-10]=0
        qs=np.array([tuple(Matrix(r.tolist()).to_quaternion()) for r in rotLocal])
        # Align hemispheres first. The seam's adjacent samples have mirrored
        # tangents, including on the linear playback path in the engine.
        qs*=np.cumprod(np.r_[1,np.where((qs[1:]*qs[:-1]).sum(1)<0,-1,1)])[:,None]
        qs/=np.linalg.norm(qs,axis=1,keepdims=True)
        if name not in once:
            for data in [qs,loc]:
                data[-1]=data[0]
                tangent=.5*(data[1]-data[-2])
                if data is qs:tangent-=qs[0]*(qs[0]@tangent)
                data[1]=data[0]+tangent;data[-2]=data[0]-tangent
            qs/=np.linalg.norm(qs,axis=1,keepdims=True)
        track(n,'rotation_quaternion',qs);track(n,'location',loc)
        # Compose directly with the accepted glTF node. This bypasses any
        # import/export changes to the skin, normal splits, UVs or texture.
        x,y,z,w=node.get('rotation',(0,0,0,1))
        q=np.array([[w,-x,-y,-z],[x,w,-z,y],[y,z,w,-x],[z,-y,x,w]])
        out=(qs@q.T)[:,[1,2,3,0]]
        out/=np.linalg.norm(out,axis=1,keepdims=True)
        clip[n,'rotation']=out
        clip[n,'translation']=loc@matq([x,y,z,w]).T+node.get('translation',[0,0,0])
    # Check evaluated Blender chain at a non-boundary frame.
    arm.animation_data.action=act;arm.animation_data.action_slot=slot
    frame=size//3
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()
    delta=max(np.linalg.norm(np.asarray(arm.pose.bones[n].head)*1000-keys[frame].d[n][0]) for n in bones)
    assert delta<.003,(name,delta)
    print(name,size,'frames, Blender pose deviation',round(delta,6),'mm',flush=True)
    return clip
def publish(model,name,duration,clip):
    times=model.add(np.arange(round(duration*30)+1)/30,'SCALAR')
    channels=[];samplers=[];shared={}
    for (n,path),values in clip.items():
        k=values.astype('f').tobytes()
        if k not in shared:
            shared[k]=model.add(values,'VEC4' if path=='rotation' else 'VEC3')
        channels.append(dict(sampler=len(samplers),target=dict(node=model.ids[n],path=path)))
        samplers.append(dict(input=times,output=shared[k],interpolation='LINEAR'))
    model.g['animations'].append(dict(name=name,samplers=samplers,channels=channels))
def small_jpeg(far):
    path=BASE+'/tmp/source.jpg'
    open(path,'wb').write(far.view(6))
    im=bpy.data.images.load(path)
    pix=np.empty(1024*1024*4,'f');im.pixels.foreach_get(pix)
    # Separable Lanczos with antialiasing, still in the atlas' sRGB space.
    t=(np.arange(1024)[None,:]-4*np.arange(256)[:,None]-1.5)/4.
    weights=np.sinc(t)*np.sinc(t/3)*(abs(t)<3)
    weights/=weights.sum(1,keepdims=True)
    rgb=weights@pix.reshape(1024,1024,4).transpose(2,0,1)@weights.T
    dst=bpy.data.images.new('wash',256,256,alpha=False)
    dst.pixels.foreach_set(np.clip(rgb.transpose(1,2,0),0,1).astype('f').ravel())
    dst.file_format='JPEG';dst.filepath_raw=BASE+'/tmp/wash.jpg';dst.save(quality=100)
    return open(dst.filepath_raw,'rb').read()
def bake():
    arm=bind()
    near=Skin('refs/sw-guide.glb');far=Skin('refs/sw-guide-far.glb')
    near.clear();far.clear()
    tailoring(near,far,small_jpeg(far))
    for name,duration in durations.items():
        clip=bake_clip(arm,near,name,duration)
        publish(near,name,duration,clip)
        if name in farset:publish(far,name,duration,clip)
    near.save('out/sw-moves-guide.glb')
    far.save('out/sw-guide-far.glb')
def hero():
    from exposures import shots
    shots()
def proof():
    import subprocess,shutil
    python=shutil.which('python3')
    if not python or 'Blender.app' in python:python='/opt/homebrew/bin/python3'
    subprocess.run([python,'-B','review.py'],cwd=BASE,check=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
for task in args or ['bake','hero','proof']:
    dict(bake=bake,hero=hero,proof=proof)[task]()
