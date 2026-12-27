"""node blender.mjs make.py
Rebake the control performances on the accepted armature. No re-encoding of the skin.
Optional --bake-only skips print production. python3 -B printbook.py regenerates proofs.
"""
import os,sys,json,struct,subprocess,shutil
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
sys.dont_write_bytecode=True
import bpy
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from dance import *
from perform import pack
from time import perf_counter
start=perf_counter()
def log(*a):print(round(perf_counter()-start,1),*a,flush=True)
Path("tmp").mkdir(exist_ok=True);Path("out").mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=180
src=Path('refs/sw-unsettled.glb').read_bytes()
size=struct.unpack_from('<I',src,12)[0]
g=json.loads(src[20:20+size])
names=[n['name'] for n in g['nodes']]
raw=src[28+size:]
def block(i):
    v=g['bufferViews'][i];start=v.get('byteOffset',0)
    return raw[start:start+v['byteLength']]
def read(i):
    a=g['accessors'][i]
    return np.frombuffer(block(a['bufferView']),dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
lies0={}
for c in g['animations']:
    if c['name']=='lies':
        for ch in c['channels']:
            t=ch['target'];lies0[names[t['node']],t['path']]=read(c['samplers'][ch['sampler']]['output'])[0]
primitive=g['meshes'][0]['primitives'][0]
attrs={k:read(i) for k,i in primitive['attributes'].items()}
F=read(primitive['indices']).reshape(-1,3).astype(int)
P=attrs['POSITION'][:,[0,2,1]]*v(1,-1,1)
ids=np.array([np.linalg.norm(M.p-x,axis=1).argmin() for x in P])
assert abs(P-M.p[ids]).max()<1.e-6
faces=ids[F].tolist()
# Keep the eight original binary views including the JPEG and inverse bind matrices.
viewmax=max(g['images'][0]['bufferView'],g['accessors'][g['skins'][0]['inverseBindMatrices']]['bufferView'])
g['bufferViews']=g['bufferViews'][:viewmax+1]
g['accessors']=[a for a in g['accessors'] if a['bufferView']<=viewmax]
g['animations']=[]
buf=bytearray(raw[:max(a.get('byteOffset',0)+a['byteLength'] for a in g['bufferViews'])])
def access(arr,kind):
    a=np.asarray(arr,dtype='<f4')
    buf.extend(b'\x00'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
    buf.extend(a.tobytes())
    entry=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
    if kind=='SCALAR':entry.update(min=[float(a.min())],max=[float(a.max())])
    g['accessors'].append(entry)
    return len(g['accessors'])-1
# Same edit bones and roll rule as refs/make.py. The Blender scene is a local working copy.
def setup():
    name='sw-unsettled'
    arm=bpy.data.objects.new(name,bpy.data.armatures.new(name))
    scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,p,q) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=p;b.tail=q
        b.align_roll(Vector((0,0,1) if n.startswith(('root','foot')) else (0,-1,0)))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh=bpy.data.meshes.new('body')
    mesh.from_pydata(P.tolist(),[],F.tolist());mesh.update()
    ob=bpy.data.objects.new('body',mesh);scene.collection.objects.link(ob)
    uv=attrs['TEXCOORD_0'][F].reshape(-1,2).copy();uv[:,1]=1-uv[:,1]
    mesh.uv_layers.new(name='Paint').data.foreach_set('uv',uv.ravel())
    joints=[ob.vertex_groups.new(name=names[j]) for j in g['skins'][0]['joints']]
    for i,(js,ws) in enumerate(zip(attrs['JOINTS_0'],attrs['WEIGHTS_0'])):
        for j,w in zip(js,ws):
            if w>0:joints[j].add([i],float(w),'REPLACE')
    ob.parent=arm;ob.modifiers.new(name,'ARMATURE').object=arm
    Path('tmp/silt.jpg').write_bytes(block(g['images'][0]['bufferView']))
    tex=bpy.data.images.load(os.path.abspath('tmp/silt.jpg'));tex.pack()
    mat=bpy.data.materials.new('Silt');mat.use_nodes=True
    nt=mat.node_tree;src=nt.nodes.new('ShaderNodeTexImage');src.image=tex
    nt.nodes.active=src
    nt.links.new(src.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    mesh.materials.append(mat)
    arm.animation_data_create()
    bpy.context.view_layer.update()
    return arm,ob
arm,ob=setup()
def times(name,d):
    t=np.arange(0,d+1.e-5,1.)
    def add(a,b,step):
        nonlocal t
        t=np.r_[t,np.arange(a,b+.00001,step)]
    if name=='hugs':
        add(0,18,.5);add(24,37,.25);add(51,69,.5);t=np.r_[t[t!=28.25],18.6,28.2]
    if name=='hurt':add(0,13.5,.5)
    if name=='killed':add(15,42,.5)
    if name=='settles':add(0,48,.5)
    return np.unique(np.r_[t,d])
def bake(name,fn,duration):
    times30=times(name,duration)
    frames=[fn(t) for t in times30]
    anim=dict(name=name,channels=[],samplers=[])
    g['animations'].append(anim)
    source=access(times30/30,'SCALAR')
    def channel(n,path,values):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=names.index(n),path=path)))
        anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    action=bpy.data.actions.new(name);action.use_fake_user=True;arm.animation_data.action=action
    for n,(parent,rest,end) in bones.items():
        pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
        R=np.array(arm.data.bones[n].matrix_local.to_3x3())
        node=g['nodes'][names.index(n)]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z));keys=[];pos=[];last=None
        for j,p in enumerate(frames):
            a=Matrix(R.T@p.r[parent].T@p.r[n]@R).to_quaternion() if parent else Quaternion()
            if last is not None and last.dot(a)<0:a.negate()
            last=a
            pb.rotation_quaternion=a;pb.keyframe_insert('rotation_quaternion',frame=float(times30[j]),group=n)
            q=basis@a
            original=(name in ('notice','hugs') and j in (0,len(frames)-1)) or (name=='again' and j==len(frames)-1)
            k=[q.x,q.y,q.z,q.w]
            if original:
                a0=lies0[n,'rotation']
                k=a0 if np.dot(a0,k)>0 else -a0
            keys.append(k)
            if n=='hips':
                pb.location=R.T@(p.p[n]-rest)
                pb.keyframe_insert('location',frame=float(times30[j]),group=n)
                pos.append(lies0[n,'translation'] if original else list(Vector(node['translation'])+basis@pb.location))
        channel(n,'rotation',keys)
        if pos:channel(n,'translation',pos)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    hits=[]
    for t,p in zip(times30,frames):
        pts=p.skin(M)
        tr=BVHTree.FromPolygons(pts.tolist(),faces,all_triangles=True)
        pairs=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(faces[i]).intersection(faces[j])]
        if pairs:hits.append((float(t),len(pairs)))
    log(name,action.frame_range[:],len(frames),'samples, BVH crossings',hits[:12])
    arm.animation_data.action=None
for n,(fn,d) in actions.items():bake(n,fn,d)
pack(g,buf,'out/sw-moves-unsettled.glb')
log('animation binary written')
arm.animation_data.action=bpy.data.actions['hugs'];scene.frame_set(22)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/performances.blend'))
def render():
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_object_outline=False;sh.show_specular_highlight=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100;scene.render.resolution_x=1650;scene.render.resolution_y=1100
    scene.render.image_settings.file_format='PNG'
    cam=bpy.data.cameras.new('review');cam.type='ORTHO';cam.ortho_scale=5.1
    camera=bpy.data.objects.new('review',cam);scene.collection.objects.link(camera)
    camera.location=(0,-10,1.56);camera.rotation_euler.x=pi/2;scene.camera=camera
    scene.world=bpy.data.worlds.new('studio');scene.world.color=(.55,.535,.48);sh.background_type='WORLD'
    for i,(name,t,yaw,el) in enumerate([('hugs',22,-8,25),('hugs',22,0,0),('hugs',35,65,8),('killed',31,-31,24),('settled',75,74,31),('die',67,-12,17)]):
        arm.animation_data.action=bpy.data.actions[name];scene.frame_set(t)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=bpy.data.meshes.new_from_object(ev)
        work=bpy.data.objects.new('test',mesh);scene.collection.objects.link(work)
        a=rx(el)@rz(yaw)
        x=np.array([a@pt.co for pt in mesh.vertices])
        work.rotation_euler=Matrix(a).to_euler()
        work.location=v((-1.26 if i%2==0 else 1.26),0,2.68-(i//2)*1.13)-.5*(x.min(0)+x.max(0))
    ob.hide_render=True
    scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
render()
log('Workbench proof complete')
if '--bake-only' not in sys.argv:
    python=shutil.which('python3')
    if Path('/opt/homebrew/bin/python3').is_file():python='/opt/homebrew/bin/python3'
    subprocess.run([python,'-B','printbook.py'],check=True,cwd=os.getcwd())
