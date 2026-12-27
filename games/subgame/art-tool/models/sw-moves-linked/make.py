"""Run node blender.mjs make.py, then python3 proofing.py for game readback."""
import os,sys,struct,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix,Vector,Quaternion
from actions import *
D=np.diag([1.,1.,-1.])
C=np.array([[1.,0,0],[0,0,-1],[0,-1,0]])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=132
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
data=open('refs/sw-linked.glb','rb').read()
length=struct.unpack_from('<I',data,12)[0]
g=json.loads(data[20:20+length])
binary=data[length+28:]
ids={n['name']:i for i,n in enumerate(g['nodes'])}
def read(i):
    a=g['accessors'][i]
    return np.frombuffer(binary,dtype={5126:'<f',5123:'<H',5121:'B'}[a['componentType']],
        offset=g['bufferViews'][a['bufferView']]['byteOffset'],count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]).reshape(a['count'],-1).copy()
hang={}
for ch in g['animations'][0]['channels']:
    s=g['animations'][0]['samplers'][ch['sampler']]
    hang[ch['target']['node'],ch['target']['path']]=read(s['output'])[0]
# Retain every byte up through the last static accessor, including the bind matrices.
g['animations']=[];g['accessors']=g['accessors'][:13]
buf=bytearray(binary[:g['bufferViews'][14]['byteOffset']])
g['bufferViews']=g['bufferViews'][:14]
def access(x,kind):
    v=np.ascontiguousarray(x,dtype='<f4')
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    buf.extend(v.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def save():
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    with open('out/sw-moves-linked.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,len(s)+28+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def rig():
    arm=bpy.data.objects.new('sw-linked',bpy.data.armatures.new('sw-linked'))
    scene.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=D@head;b.tail=D@tail
        b.align_roll(Vector((0,0,1) if n=='root' else (0,-1,0)))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    img=g['bufferViews'][g['images'][0]['bufferView']]
    path=os.path.abspath('tmp/linked.jpg');start=img['byteOffset']
    open(path,'wb').write(buf[start:start+img['byteLength']])
    mat=bpy.data.materials.new(g['materials'][0]['name']);mat.use_nodes=True
    nodes=mat.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(path);tex.image.pack()
    nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    jointnames=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    obs=[]
    for obj in g['meshes']:
        m=bpy.data.meshes.new(obj['name'])
        pr=obj['primitives'][0];a={k:read(j) for k,j in pr['attributes'].items()}
        fs=read(pr['indices']).reshape(-1,3)
        m.from_pydata((a['POSITION']@C@D).tolist(),[],fs.tolist());m.update()
        uv=m.uv_layers.new(name='Ink');co=a['TEXCOORD_0'][fs].copy();co[:,:,1]=1-co[:,:,1]
        uv.data.foreach_set('uv',co.ravel())
        ob=bpy.data.objects.new(m.name,m);scene.collection.objects.link(ob)
        for name in jointnames:ob.vertex_groups.new(name=name)
        for j,(js,ws) in enumerate(zip(a['JOINTS_0'],a['WEIGHTS_0'])):
            for b,w in zip(js,ws):
                if w>0:ob.vertex_groups[int(b)].add([j],float(w),'REPLACE')
        m.materials.append(mat)
        ob.parent=arm;ob.modifiers.new('sw-linked','ARMATURE').object=arm
        obs.append(ob)
    bpy.context.view_layer.update()
    return arm,obs
def curves(act):
    for l in act.layers:
        for s in l.strips:
            for b in s.channelbags:
                for fc in b.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def animate(arm,obs):
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    cache={}
    for name,end in clips.items():
        extras={'reach':[30.6,31.5,32.5,40.5], 'clap':[22.8,24.5,25.5,26.5,27.6],
                'pulled':[13.5,22.5],'killed':[31.5]}
        times=np.unique(np.r_[np.arange(end+1,dtype=float),extras.get(name,[])])
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        src=access(times/30,'SCALAR')
        def channel(n,k,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=k)))
            anim['samplers'].append(dict(input=src,output=access(values,'VEC4' if k=='rotation' else 'VEC3'),interpolation='LINEAR'))
        frames=[act(name,t) for t in times]
        cache[name]={int(t):x for t,x in zip(times,frames) if t.is_integer()}
        for n,(par,start,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            ofs=Vector(node.get('translation',(0,0,0)))
            v=bones[par][1] if par else O
            L=R[n].T@D
            prev=None;rots=[];locs=[]
            for t,(frame,_,_) in zip(times,frames):
                p,r=frame[n];pp,pr=frame[par] if par else (O,I)
                loc=L@(pr.T@(p-pp)-(start-v))
                q=Matrix(L@pr.T@r@L.T).to_quaternion()
                if n=='root':q=Quaternion()
                if prev is not None and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q;pb.location=loc
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                pb.keyframe_insert('location',frame=float(t),group=n)
                qr=(basis@q).normalized()
                val=[qr.x,qr.y,qr.z,qr.w];pos=list(ofs+basis@Vector(loc))
                if frame is rest or n=='root':
                    q0=hang[ids[n],'rotation']
                    val=q0 if np.dot(val,q0)>0 else -q0
                    pos=hang[ids[n],'translation']
                rots.append(val);locs.append(pos)
            channel(n,'rotation',rots);channel(n,'translation',locs)
        if name in ('torn','pulled','die'):
            channel('lower','translation',[C@d for p,d,h in frames])
        curves(a);arm.animation_data.action=None
        print('IK baked',name,a.frame_range[:],flush=True)
    save()
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    return cache
def workbench(arm,obs,cache):
    # Evaluate actual Blender actions for the textured contact sheet.
    def sample(n,t,x,z,size=1.,az=0):
        arm.animation_data.action=bpy.data.actions[n]
        scene.frame_set(t);bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        p,offset,hide=cache[n][t]
        for ob in obs:
            low=ob.name=='lower'
            if low and hide:continue
            mesh=bpy.data.meshes.new_from_object(ob.evaluated_get(deps),depsgraph=deps)
            obj=bpy.data.objects.new('proof',mesh);scene.collection.objects.link(obj)
            obj.location=V(x,0,z)+(rot(2,-az)@D@offset*size if low else O);obj.scale=(size,)*3
            obj.rotation_euler.z=-radians(az)
    for ob in obs:ob.hide_render=True
    for j,(n,t) in enumerate([('notice',0),('reach',22),('reach',34),('clap',15),('clap',28),('open',66)]):
        sample(n,t,-6.5+2.47*j,4.71)
    for i,(n,t) in enumerate([('reach-hold',30),('reach-hold',56),('die',117)]):
        sample(n,t,-5.64+i*5.53, -4.95 if i==0 else -6.92 if i==1 else -5.03,1.26,72 if i<2 else 15)
    cd=bpy.data.cameras.new('Proof');cam=bpy.data.objects.new('Proof',cd)
    scene.collection.objects.link(cam);scene.camera=cam;cam.location=(0,-24,-2.5);cam.rotation_euler.x=pi/2
    cd.type='ORTHO';cd.ortho_scale=17
    scene.render.resolution_x=1700;scene.render.resolution_y=1500;scene.render.resolution_percentage=100
    scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE';scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_cavity=False;scene.display.shading.show_shadows=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
arm,obs=rig()
frames=animate(arm,obs)
workbench(arm,obs,frames)
