"""node blender.mjs make.py
Blender 5.1. A single launch bakes all actions, checks the pose surfaces, writes
the GLB and renders all film strips. Re-use original buffer views verbatim.
"""
from pathlib import Path
import os,sys,subprocess,copy
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
os.chdir(root)
from choreography import *
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
scn=bpy.context.scene
scn.render.fps=30;scn.frame_start=0;scn.frame_end=90
scn.view_settings.view_transform='Standard'
for d in ['out','tmp']:Path(d).mkdir(exist_ok=True)
# Identical edit-bone axes to those used in the accepted animation bake.
arm=bpy.data.objects.new('sw-knotter',bpy.data.armatures.new('sw-knotter'))
scn.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,a,b) in bones.items():
    e=arm.data.edit_bones.new(name)
    e.head=a;e.tail=b;e.align_roll(Vector(Y if abs(unit(b-a)@Y)<.95 else Z))
    if parent:e.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
arm.animation_data_create()
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
assert max(abs(R[n]-Rb[n]).max() for n in names)<1e-5
def mesh(xyz,f,uv,title):
    me=bpy.data.meshes.new(title);me.from_pydata(xyz.tolist(),[],f.tolist());me.update()
    layer=me.uv_layers.new(name='Ink');layer.data.foreach_set('uv',uv.astype('f').ravel())
    me.materials.append(mat)
    ob=bpy.data.objects.new(title,me);scn.collection.objects.link(ob)
    return ob
g=copy.deepcopy(src);g['animations']=[]
cut=g['bufferViews'][8]['byteOffset']
g['bufferViews']=g['bufferViews'][:8];g['accessors']=g['accessors'][:7]
data=bytearray(buf[:cut])
im=g['bufferViews'][6];jpg=root/'tmp/tally.jpg'
jpg.write_bytes(data[im['byteOffset']:im['byteOffset']+im['byteLength']])
img=bpy.data.images.load(str(jpg))
mat=bpy.data.materials.new('Tally');mat.use_nodes=True
nt=mat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=img;nt.nodes.active=node
nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
faces=read(5).reshape(-1,3)
mapper={tuple(a):i for i,a in enumerate(m.p)}
f=np.array([mapper[tuple(a)] for a in read(0)@M.T])[faces]
uv=read(2)[faces].copy();uv[:,:,1]=1-uv[:,:,1]
body=mesh(m.p,f,uv,'body');body.parent=arm
body.modifiers.new('sw-knotter','ARMATURE').object=arm
for n in bones:body.vertex_groups.new(name=n)
for i,d in enumerate(m.w):
    for n,w in d.items():body.vertex_groups[n].add([i],w,'REPLACE')
def accessor(values,kind):
    a=np.asarray(values,dtype='<f4')
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
    data.extend(a.tobytes())
    rec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
    if kind=='SCALAR':rec.update(min=[float(a.min())],max=[float(a.max())])
    g['accessors'].append(rec)
    return len(g['accessors'])-1
def channel(n,path,values):
    ac['channels'].append(dict(sampler=len(ac['samplers']),target=dict(node=ids[n],path=path)))
    ac['samplers'].append(dict(input=timeline,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
tris=m.f.tolist();sets=list(map(set,tris))
def inspect(a):
    b=BVHTree.FromPolygons(a.tolist(),tris,all_triangles=True)
    return Counter('/'.join(sorted([str(m.names[i]),str(m.names[j])])) for i,j in b.overlap(b) if i<j and sets[i].isdisjoint(sets[j]))
stats={}
for name,L in lengths.items():
    action=bpy.data.actions.new(name);action.use_fake_user=True
    arm.animation_data.action=action
    T=np.arange(0,L+.001,.5)
    if name=='noose':T=np.r_[T,np.arange(5,34,.25),22.8,28.8]
    if name=='slap':T=np.r_[T,np.arange(16.5,24,.125),16.8,22.2]
    if name=='pulls':T=np.r_[T,.25,35.75]
    T=np.unique(T)
    P=[pose(name,t) for t in T]
    ac=dict(name=name,channels=[],samplers=[])
    g['animations'].append(ac)
    timeline=accessor(T/30,'SCALAR')
    stats[name]={str(t):dict(inspect(deformed(m,p))) for p,t in zip(P,T)}
    for n,(parent,head,tail) in bones.items():
        bone=arm.pose.bones[n];bone.rotation_mode='QUATERNION'
        rec=g['nodes'][ids[n]]
        x,y,z,w=rec.get('rotation',[0,0,0,1])
        rest=Quaternion((w,x,y,z))
        vals=[];locs=[];prev=None
        for t,p in zip(T,P):
            q=Matrix(R[n].T@p.r(parent).T@p.r(n)@R[n]).to_quaternion() if parent else Quaternion()
            if prev and q.dot(prev)<0:q.negate()
            prev=q;bone.rotation_quaternion=q
            bone.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            value=rest@q
            value=np.array([value.x,value.y,value.z,value.w])
            if p is start:
                v0=Qstart[names.index(n)]
                value=v0 if value@v0>=0 else -v0
            vals.append(value)
            if n=='hips':
                loc=Vector(R[n].T@(p.pos(n)-head));bone.location=loc
                bone.keyframe_insert('location',frame=float(t),group=n)
                locs.append(Tstart[1] if p is start else np.array(Vector(rec['translation'])+rest@loc))
        channel(n,'rotation',vals)
        if locs:channel(n,'translation',locs)
    for layer in action.layers:
        for st in layer.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    scn.frame_set(L//2);bpy.context.view_layer.update()
    ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    diff=np.max(abs(np.array([a.co[:] for a in ev.data.vertices])-deformed(m,pose(name,L//2))))
    print('Bake',name,len(T),'keys',diff,'error',flush=True)
    assert diff<1e-5
    arm.animation_data.action=None
Path('tmp/contacts.json').write_text(json.dumps(stats))
g['buffers'][0]['byteLength']=len(data)
s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
Path('out/sw-moves-knotter.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(data),len(s),b'JSON')+s+struct.pack('<I4s',len(data),b'BIN\0')+data)
for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
arm.animation_data.action=bpy.data.actions['notice']
scn.frame_set(0);img.pack()
prefs=bpy.context.preferences
if hasattr(prefs.filepaths,'file_preview_type'):prefs.filepaths.file_preview_type='NONE'
prefs.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tmp/work.blend'))
body.hide_render=True
# A single Workbench pass. Crop each perspective view before tiling for resolution.
cols=12;rows=32;tile=336
plan=[];sheets=[]
def add(name,t,az=0,el=3,dist=0,wide=1):
    xyz=deformed(m,pose(name,t))
    a=(xyz-v(0,0,.68))@(turn(az)@pitch(-el))
    if dist:a[:,[0,2]]*=dist/(dist+a[:,1:2])
    lo=a.min(0);hi=a.max(0);mid=(lo+hi)*.5
    scale=.95*wide/max((hi-lo)[0],(hi-lo)[2])
    j=len(plan);row=j//12;col=j%12
    if wide==2:row=28+2*((j-336)//6);col=2*((j-336)%6)
    plan.append([float(scale*tile),float(lo[2]+.68),float(hi[2]+.68),row,col,wide])
    a=(a-mid)*scale
    a+=v(col+wide*.5-cols/2,0,rows/2-wide*.5-row)
    sheets.append(a)
for name,L in lengths.items():
    for ang,el,dist in [(0,3,0),(-90,3,0),(5,23,3.74)]:
        for t in np.linspace(0,L,12):add(name,t,ang,el,dist)
for k,t in [('notice',0),('noose',11),('noose',25),('slap',15),('slap',20.5),('noose',31.5),('slap',33),('noose',45),('die',60),('open',66),('killed',20),('die',90)]:add(k,t,2,13,6.2)
for ang in (0,90,180,-38,36,0):add('notice',0,ang,5 if ang else 2,6 if len(plan)==341 else 0,2)
for k,t,a,el in [('noose',31.5,-77,7),('slap',20.625,-65,9),('die',60,-14,15),('die',90,-53,14),('open',66,-75,22),('notice',14,1,10)]:add(k,t,a,el,0,2)
Path('tmp/layout.json').write_text(json.dumps(dict(tile=tile,views=plan)))
for i in range(0,len(sheets),24):
    block=sheets[i:i+24];num=len(block)
    mesh(np.concatenate(block),np.concatenate([f+j*len(m.p) for j in range(num)]),np.tile(uv,(num,1,1)),'Study')
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
scn.collection.objects.link(cam);scn.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=rows
cam.location=(0,-12,0);cam.rotation_euler=(pi/2,0,0)
r=scn.render;r.resolution_x=tile*cols;r.resolution_y=tile*rows;r.resolution_percentage=100
r.film_transparent=True;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA'
r.filepath=str(root/'tmp/contact.png');r.engine='BLENDER_WORKBENCH'
sh=scn.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
scn.display.render_aa='8'
try:bpy.ops.render.render(write_still=True)
except Exception:
    r.engine='CYCLES';scn.cycles.device='CPU';scn.cycles.samples=3;scn.cycles.use_denoising=False
    em=nt.nodes.new('ShaderNodeEmission');nt.links.new(node.outputs['Color'],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    bpy.ops.render.render(write_still=True)
for script in ['proof.py','printsheet.py','check.py']:
    if Path(script).exists():subprocess.run(['/opt/homebrew/bin/python3',script],check=True,cwd=root)
