"""node blender.mjs make.py && python3 -B deliver.py
All paths relative to this project. Never round-trip the accepted mesh through an exporter.
"""
import bpy,sys,os
from mathutils import Matrix,Vector,Quaternion
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
from choreography import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=105
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
src=File(SOURCE)
def obj(n,data):
    o=bpy.data.objects.new(n,data)
    scene.collection.objects.link(o)
    return o
arm=obj('sw-sweeper',bpy.data.armatures.new('sw-sweeper'))
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(parent,h,tail) in bones.items():
    b=arm.data.edit_bones.new(n);b.head=h;b.tail=tail
    b.align_roll(Vector(X if abs(unit(tail-h)@X)<.8 else Y))
    if parent:b.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
bases=np.array([np.array(arm.data.bones[n].matrix_local) for n in bones])
assert np.max(np.abs(bases-F@src.rest))<2.e-5
arm.animation_data_create()
def mesh(n,P,T,U):
    me=bpy.data.meshes.new(n)
    me.from_pydata(P.tolist(),[],T.tolist())
    uv=me.uv_layers.new(name='Ink')
    xy=U.reshape(-1,2)/1024
    xy[:,1]=1.-xy[:,1]
    uv.data.foreach_set('uv',np.ascontiguousarray(xy,np.float32).ravel())
    me.materials.append(mat);me.update()
    return obj(n,me)
with open('tmp/accepted.jpg','wb') as f:f.write(src.jpg)
atlas=bpy.data.images.load(os.path.abspath('tmp/accepted.jpg'))
mat=bpy.data.materials.new(src.g['materials'][0]['name'])
mat.use_nodes=True
tree=mat.node_tree
tex=tree.nodes.new('ShaderNodeTexImage');tex.image=atlas
em=tree.nodes.new('ShaderNodeEmission')
tree.links.new(tex.outputs[0],em.inputs[0])
tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0]);tree.nodes.active=tex
model=mesh('skin preview',src.P,src.T,src.U)
model.parent=arm
model.modifiers.new('sw-sweeper','ARMATURE').object=arm
for i,n in enumerate(bones):
    vg=model.vertex_groups.new(name=n)
    for j in np.flatnonzero(src.W[:,i]):vg.add([int(j)],float(src.W[j,i]),'REPLACE')
arm.show_in_front=True
def quaternion(m):
    x=Matrix(m).to_quaternion().normalized()
    return [x.x,x.y,x.z,x.w]
def bake(label,n):
    times=sample_times(label)
    controls=[pose_at(label,t) for t in times]
    global_bones=np.array([[mat44(*d[j]) for j in bones] for d in controls])
    global_bones[:,:,:3,:3]=global_bones[:,:,:3,:3]@bases[:,:3,:3]
    local=global_bones.copy()
    local[:,1:]=np.linalg.inv(global_bones[:,src.parents[1:]])@global_bones[:,1:]
    # Root has no armature animation. Convert from Z up to Y up at this one joint.
    anim=local.copy()
    anim[:,0]=F.T@local[:,0]
    pos=anim[:,:,:3,3].copy()
    scale=np.linalg.norm(anim[:,:,:3,:3],axis=2)
    rot=np.array([[quaternion(m) for m in frame] for frame in anim[:,:,:3,:3]/scale[:,:,None,:]])
    wait=[arr[0] for arr in src.anim['waits'][1:]]
    for dest,ref in zip((pos,rot,scale),wait):
        dest[:,0]=ref[0]
        if label not in ('killed','rise'):dest[times<=1.]=ref
        if label not in ('open','killed','die'):dest[times>=n-1.]=ref
    for j in range(1,len(times)):
        rot[j,(rot[j-1]*rot[j]).sum(axis=1)<0]*=-1
    a=bpy.data.actions.new(label);a.use_fake_user=True
    arm.animation_data.action=a
    slot=a.slots.new('OBJECT',arm.name)
    arm.animation_data.action_slot=slot
    bag=a.layers.new('IK bake').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    for j,bone in enumerate(order):
        pb=arm.pose.bones[bone];pb.rotation_mode='QUATERNION'
        p=src.parents[j]
        basis=np.linalg.inv(bases[j])@(bases[p] if p>=0 else np.eye(4))@local[:,j]
        m=basis[:,:3,:3];s=np.linalg.norm(m,axis=1)
        q=np.array([quaternion(m0) for m0 in m/s[:,None,:]])
        for k in range(1,len(q)):
            if q[k]@q[k-1]<0:q[k]*=-1
        for prop,values in [('location',basis[:,:3,3]),('rotation_quaternion',q[:,[3,0,1,2]]),('scale',s)]:
            for index,y in enumerate(values.T):
                fc=bag.fcurves.new(pb.path_from_id(prop),index=index)
                fc.keyframe_points.add(len(times))
                fc.keyframe_points.foreach_set('co',np.column_stack([times,y]).astype(np.float32).ravel())
                for key in fc.keyframe_points:key.interpolation='LINEAR'
                fc.update()
    err=0
    for k in range(0,len(times),max(1,len(times)//7)):
        scene.frame_set(int(times[k]),subframe=float(times[k]%1))
        dg=bpy.context.evaluated_depsgraph_get()
        me=model.evaluated_get(dg).data
        pts=np.empty_like(src.P,dtype=np.float32)
        me.vertices.foreach_get('co',pts.ravel())
        err=max(err,float(np.abs(pts-src.skin(controls[k])).max()))
    print(label,'frames',n,'samples',len(times),'max Blender discrepancy',err,flush=True)
    assert err<.0001
    arm.animation_data.action=None
    return [times,pos,rot,scale]
def mat44(p,r):
    M=np.eye(4);M[:3,3]=p;M[:3,:3]=r
    return M
tracks={act:bake(act,n) for act,n in durations.items()}
src.save(tracks)
for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
scene.frame_set(0)
model.hide_render=True
# Review camera and inert proof geometry are not exported.
P=[];UV=[];T=[];offset=0
for row,(act,t,angles) in enumerate([('bow',0,[-44,0,90,180]),('sweep',28,[0,57,90,155]),('nudge',15,[0,48,90,210]),('open',66,[0,50,90,180]),('die',82,[0,50,90,152])]):
    for i,az in enumerate(angles):
        p=src.skin(pose_at(act,t))@(yaw(az)@turn(-10))
        lo=p.min(0);hi=p.max(0)
        k=min(3.75/(hi[0]-lo[0]),3.73/(hi[2]-lo[2]))
        P.append((p-(lo+hi)*.5)*k+v(2+i*4,0,18-row*4))
        UV.append(src.U);T.append(src.T+offset);offset+=len(p)
mesh('review',np.vstack(P),np.vstack(T),np.vstack(UV))
cam=obj('Review camera',bpy.data.cameras.new('Review camera'));scene.camera=cam
cam.location=(8,-36,10);cam.rotation_euler=(pi/2,0,0)
cam.data.type='ORTHO';cam.data.ortho_scale=20.
scene.render.resolution_x=1600;scene.render.resolution_y=2000
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.render.filepath=os.path.abspath('tmp/blender.png')
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.45,.47,.48)
try:
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.background_type='WORLD'
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_specular_highlight=False;sh.show_cavity=False
    bpy.ops.render.render(write_still=True)
except Exception:
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3
    scene.cycles.use_denoising=False
    bpy.ops.render.render(write_still=True)
