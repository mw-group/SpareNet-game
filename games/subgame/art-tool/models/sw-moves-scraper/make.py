"""Rebuild locally with node blender.mjs make.py then python3 finish.py.
Or run python3 make.py to invoke the same two steps together."""
import os,sys,struct,json
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
if 'bpy' not in sys.modules:
    try: import bpy
    except ImportError:
        import subprocess
        subprocess.run(['node','blender.mjs','make.py'],check=True)
        subprocess.run([sys.executable,'finish.py'],check=True)
        sys.exit(0)
import bpy
from mathutils import Quaternion, Matrix, Vector
from moves import *
from refs.make import rig,geom,B
from pathlib import Path
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0
scene.frame_end=96
# Preserve the supplied skin payload, including all 23 local bind matrices.
raw=Path('refs/sw-scraper.glb').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size])
views=g['bufferViews']
start=g['animations'][0]['samplers'][0]['input']
first=g['accessors'][start]['bufferView']
buf=bytearray(raw[28+size:28+size+views[first]['byteOffset']])
g['accessors']=g['accessors'][:start]
g['bufferViews']=views[:first]
g['animations']=[]
img=views[g['images'][0]['bufferView']]
path=Path('tmp/original.jpg').absolute()
path.write_bytes(buf[img['byteOffset']:img['byteOffset']+img['byteLength']])
mat=bpy.data.materials.new('Lampblack')
mat.use_nodes=True
tree=mat.node_tree
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(str(path))
tree.nodes.active=tex
tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
objects=[(geom(m.name,m.p,m.f,m.uv,mat),m) for m in skins()]
arm=rig(objects)
arm.animation_data_create()
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
assert set(ids)==set(bones)
def access(a,kind):
    v=np.asarray(a,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    buf.extend(v.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def samples(name,n):
    dense={'scrape':(14,21),'scrape2':(12,20),'puff':(11,20),'plane':(22,38)}
    ts=set(np.arange(0,n+.01,.5))
    if name in dense:
        a,b=dense[name]
        ts.update(np.arange(a,b,.125))
    if name=="plane":ts.update([28.3,28.35,28.4,28.45,28.475,28.49])
    if name in travel_data:ts.update(travel_data[name][:2])
    for ctrl in IK[name]:ts.update(ctrl.t)
    ts.update([.02,n-.02])
    return np.array(sorted(ts))
def bake(name,n):
    action=bpy.data.actions.new(name)
    action.use_fake_user=True
    arm.animation_data.action=action
    ts=samples(name,n)
    poses=[evaluate(name,t) for t in ts]
    anim=dict(name=name,channels=[],samplers=[])
    g['animations'].append(anim)
    source=access(ts/30,'SCALAR')
    def channel(k,path,values):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=path)))
        anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    for k,(parent,p,q) in bones.items():
        pb=arm.pose.bones[k]
        pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[k]]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z))
        prev=None
        values=[];locs=[]
        for i,(t,f) in enumerate(zip(ts,poses)):
            if i==1 and name not in handoff:f=poses[0]
            if i==len(ts)-2:f=poses[-1]
            rel=f.r[parent].T@f.r[k] if parent else I
            qr=Matrix(R[k].T@B@rel@B@R[k]).to_quaternion()
            if prev is not None and qr.dot(prev)<0:qr.negate()
            prev=qr
            pb.rotation_quaternion=qr
            pb.keyframe_insert('rotation_quaternion',frame=float(t),group=k)
            v=basis@pb.rotation_quaternion
            values.append([v.x,v.y,v.z,v.w] if parent else node['rotation'])
            if k in ('hips','leak','sack'):
                delta=f.r[parent].T@(f.p[k]-f.p[parent])-(p-bones[parent][1])
                pb.location=R[k].T@B@delta*.001
                pb.keyframe_insert('location',frame=float(t),group=k)
                locs.append(tuple(Vector(node.get('translation',(0,0,0)))+basis@pb.location))
        channel(k,'rotation',values)
        if locs:channel(k,'translation',locs)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print('Blender action',action.name,action.frame_range[:],len(ts))
    arm.animation_data.action=None
for name,n in lengths.items():bake(name,n)
for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
g['buffers'][0]['byteLength']=len(buf)
meta=json.dumps(g,separators=(',',':')).encode()
meta+=b' '*(-len(meta)%4)
Path('out/sw-moves-scraper.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
bpy.data.objects['flat'].hide_set(True)
arm.animation_data.action=bpy.data.actions['plane']
scene.frame_set(19)
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/poses.blend'))
# Unlit Workbench impressions from the actual Blender actions.
def render():
    for ob,m in objects:ob.hide_render=True
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_specular_highlight=False;sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    scene.view_settings.view_transform='Standard'
    if not scene.world:scene.world=bpy.data.worlds.new('Paper')
    scene.world.color=(.48,.46,.415)
    camera=bpy.data.objects.new('Studio',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(camera)
    scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=10.
    camera.location=(0,-12,0);camera.rotation_euler=(pi/2,0,0)
    scene.render.resolution_x=1800;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    config=[('scrape',10,5),('scrape2',9,14),('plane',18,9),('puff',10,-38),('notice',11,0),
          ('scrape',17.8,-48),('scrape2',31,-66),('plane',35,47),('puff',15.3,-37),('hurt',4,24),
          ('open',29,18),('killed',22,38),('burst',48,170),('rise',12,-55),('die',96,-58)]
    for j,(name,t,angle) in enumerate(config):
        arm.animation_data.action=bpy.data.actions[name]
        scene.frame_set(int(t),subframe=t-int(t))
        deps=bpy.context.evaluated_depsgraph_get()
        frames=[]
        for ob,m in objects[:2]:
            me=ob.evaluated_get(deps).data
            v=np.empty(3*len(me.vertices),dtype='f');me.vertices.foreach_get('co',v)
            frames.append((v.reshape(-1,3)@B@yaw(-angle).T@nod(-9).T,m))
        coords=np.vstack([p for p,m in frames])
        center=(coords.min(0)+coords.max(0))*.5
        scale=1860/max(np.ptp(coords,axis=0)[[0,2]])
        for p,m in frames:
            geom('preview',(p-center)*scale+V(((j%5)-2)*2000,0,2000-(j//5)*2000),m.f,m.uv,mat)
    scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
render()
