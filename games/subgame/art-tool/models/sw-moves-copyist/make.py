"""Run node blender.mjs make.py and then python3 -B plates.py.
The source GLB is the master for everything except animation accessors."""
import bpy,os,sys,struct,json,importlib.util
from mathutils import Vector,Matrix,Quaternion
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
from choreography import *
spec=importlib.util.spec_from_file_location('accepted','refs/make.py')
accepted=importlib.util.module_from_spec(spec);spec.loader.exec_module(accepted)
os.chdir(here)
def read():
    with open('refs/sw-copyist.glb','rb') as f:
        f.read(12);n,k=struct.unpack('<II',f.read(8));g=json.loads(f.read(n));f.read(8);buf=bytearray(f.read())
    begin=min(s['input'] for a in g['animations'] for s in a['samplers'])
    v=g['accessors'][begin]['bufferView'];end=g['bufferViews'][v]['byteOffset']
    def channel(a):
        view=g['bufferViews'][g['accessors'][a]['bufferView']]
        return np.frombuffer(buf,dtype='<f4',offset=view['byteOffset'],count=4 if g['accessors'][a]['type']=='VEC4' else 3).copy()
    ref={}
    for a in g['animations']:
        ref[a['name']]={(c['target']['node'],c['target']['path']):channel(a['samplers'][c['sampler']]['output']) for c in a['channels']}
    g['animations']=[];g['accessors']=g['accessors'][:begin];g['bufferViews']=g['bufferViews'][:v]
    return g,buf[:end],ref

def samples(n):
    d=dur[n]
    ts=list(np.arange(0,d,1/30))+[d]
    def fine(a,b,e=90):
        ts.extend(np.arange(a,b,1/e));ts.extend([a,b])
    if n in step:
        a,b,_=step[n];fine(a,b,60);h1,h2=hits[n];fine(h1-.05,h2+.06666667,150)
        ts.extend([.45,.8,1.4] if n=='line' else [.38,.60,.85] if n=='stroke' else [.32,.50])
        if n=='line':fine(1.40,1.70,75)
        else:fine(1.29,1.50,120)
    if n=='hurt':fine(0,d,120)
    if n=='hurries':
        fine(0,d,120)
        for i in range(4):ts.extend([.21*i,.21*i+.003])
        ts.extend([.001,d-.001])
    if n=='looks-up':fine(.45,1.1);ts.append(.08)
    if n=='dries':fine(0,.54,90);fine(2.35,2.9)
    if n=='full':fine(0,1.6,60)
    if n=='die':fine(2.45,3.2,60)
    if n=='killed':ts.extend([.59,.60,1.05])
    if n=='open':fine(.25,1.4,60)
    if n=='rise':fine(.2,1.,60)
    return np.unique(np.round(ts,7))
def pack(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    data=json.dumps(g,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-moves-copyist.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(buf),len(data),b'JSON')+data+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake(arm):
    g,buf,ref=read()
    def access(vals,typ):
        a=np.array(vals,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        d=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(a),componentType=5126)
        if typ=='SCALAR':d.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(d);return len(g['accessors'])-1
    ids={n['name']:i for i,n in enumerate(g['nodes']) if 'mesh' not in n}
    R={n:accepted.flip@np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,d in dur.items():
        times=samples(name)
        assert np.min(np.diff(times))>.00001 and abs(times[-1]-d)<1.e-6,(name,times)
        poses=[pose(name,t) for t in times]
        clip=dict(name=name,channels=[],samplers=[]);g['animations'].append(clip)
        inp=access(times,'SCALAR')
        action=bpy.data.actions.new(name);action.use_fake_user=True
        slot=action.slots.new('OBJECT',arm.name)
        layer=action.layers.new('Ink')
        bag=layer.strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
        def add(n,path,values,attr,tracks):
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[n],path=path)))
            raw=np.array(values)
            for si,key in [(0,'writes' if name=='looks-up' else 'stands' if name not in ('stroke2','killed','rise','hurries') else None),(-1,'stands' if name not in ('open','killed','die','hurries') else None)]:
                if key and (ids[n],path) in ref[key]:
                    x=ref[key][ids[n],path]
                    raw[si]=(-x if raw[si]@x<0 else x) if path=='rotation' else x
            if name=='hurries':
                # Symmetric one millisecond samples either side of the join.
                if path=='rotation':
                    q=Quaternion(np.roll(raw[0],1));l=Quaternion(np.roll(raw[-2],1));r=Quaternion(np.roll(raw[1],1))
                    avg=l.rotation_difference(q).slerp(q.rotation_difference(r),.5)
                    raw[1]=np.roll(list(q@avg),-1);raw[-2]=np.roll(list(q@avg.inverted()),-1)
                else:
                    slope=.5*(raw[1]-raw[-2])
                    raw[1]=raw[0]+slope;raw[-2]=raw[0]-slope
                raw[-1]=raw[0]
            clip['samplers'].append(dict(input=inp,output=access(raw,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            for i,channel in enumerate(np.array(tracks).T):
                f=bag.fcurves.new('pose.bones["'+n+'"].'+attr,index=i,group_name=n)
                f.keyframe_points.add(len(channel))
                f.keyframe_points.foreach_set('co',np.c_[times*30,channel].astype('f').ravel())
                for k in f.keyframe_points:k.interpolation='LINEAR'
                f.update()
        for n,(par,a,b) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z));q0=None;rotations=[];locations=[];scales=[];quat=[];shifts=[];sizes=[]
            for p in poses:
                if par:
                    rel=p.r[par].T@p.r[n]
                    shift=R[n].T@(p.r[par].T@(p.p[n]-p.p[par])/p.size[par]-(a-head(par)))
                    q=Matrix(R[n].T@rel@R[n]).to_quaternion()
                else:q=Quaternion((1,0,0,0));shift=O
                if q0 and q.dot(q0)<0:q.negate()
                q0=q
                vq=basis@q;rotations.append([vq.x,vq.y,vq.z,vq.w]);quat.append(list(q))
                if n in ('hips','sheet','leafB','root'):
                    locations.append(list(Vector(node.get('translation',[0,0,0]))+basis@Vector(shift)));shifts.append(shift)
                if n in ('armR','armL','sheet'):
                    scales.append(np.array(node.get('scale',[1,1,1]))*p.size[n]);sizes.append([p.size[n]]*3)
            add(n,'rotation',rotations,'rotation_quaternion',quat)
            if locations:add(n,'translation',locations,'location',shifts)
            if scales:add(n,'scale',scales,'scale',sizes)
        print(name,len(times),'samples',action.frame_range[:],flush=True)
    pack(g,buf)

def studio():
    # The character in the scratch .blend is bound to the original edit
    # bones. Use the embedded JPEG and the original mesh's UVs.
    g,buf,_=read()
    def data(i):
        b=g['bufferViews'][i];return buf[b['byteOffset']:b['byteOffset']+b['byteLength']]
    with open('tmp/lampblack.jpg','wb') as f:f.write(data(g['images'][0]['bufferView']))
    img=bpy.data.images.load(os.path.abspath('tmp/lampblack.jpg'));img.pack()
    mat=bpy.data.materials.new('Lampblack');mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=img;tree.nodes.active=tex
    emission=tree.nodes.new('ShaderNodeEmission');dst=tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(tex.outputs[0],emission.inputs[0]);tree.links.new(emission.outputs[0],dst.inputs[0])
    def acc(i,dtype='<f4'):
        a=g['accessors'][i];return np.frombuffer(data(a['bufferView']),dtype=dtype).reshape(a['count'],-1)
    objects=[]
    for m in g['meshes']:
        prim=m['primitives'][0];attr=prim['attributes'];V=acc(attr['POSITION']);F=acc(prim['indices'],'<u2').reshape(-1,3)
        uv=acc(attr['TEXCOORD_0'])[F];uv[:,:,1]=1-uv[:,:,1]
        me=bpy.data.meshes.new(m['name']);me.from_pydata(V[:,[0,2,1]]*[1,-1,1],[],F.tolist())
        me.uv_layers.new(name='Ink');me.uv_layers[0].data.foreach_set('uv',uv.astype('f').ravel());me.materials.append(mat)
        ob=bpy.data.objects.new(m['name'],me);bpy.context.collection.objects.link(ob)
        jattr=attr['JOINTS_0'];joints=acc(jattr,'u1' if g['accessors'][jattr]['componentType']==5121 else '<u2')
        groups=[ob.vertex_groups.new(name=g['nodes'][j]['name']) for j in g['skins'][0]['joints']]
        for i,(row,weights) in enumerate(zip(joints,acc(attr['WEIGHTS_0']))):
            for j,w in zip(row,weights):
                if w>0:groups[j].add([i],float(w),'REPLACE')
        me.update();objects.append(ob)
    return accepted.rig(objects)

def preview(arm):
    scene=bpy.context.scene
    cd=bpy.data.cameras.new('Inspection');cd.type='ORTHO';cd.ortho_scale=3.52
    cam=bpy.data.objects.new('Inspection',cd);bpy.context.collection.objects.link(cam)
    cam.location=(0,-6,2.8);cam.rotation_euler=(radians(76),0,0);scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=740;scene.render.resolution_y=745;scene.render.resolution_percentage=100
    if not scene.world:scene.world=bpy.data.worlds.new('Grey')
    scene.world.color=(.65,)*3
    setting=scene.display.shading;setting.light='FLAT';setting.color_type='TEXTURE';setting.background_type='WORLD'
    setting.show_object_outline=False;setting.show_shadows=False;setting.show_cavity=False;setting.show_specular_highlight=False
    scene.display.render_aa='8'
    for n,t in [('line',.70),('stroke',.5),('stroke2',.4),('dries',1.55),('die',3.20)]:
        action=bpy.data.actions[n];arm.animation_data.action=action;arm.animation_data.action_slot=action.slots[0]
        scene.frame_set(int(t*30),subframe=t*30%1)
        scene.render.filepath=os.path.abspath('tmp/blender-'+n+'.png')
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=96
    arm=studio()
    bake(arm)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/Copyist.blend'))
    if 'bake-only' not in sys.argv:preview(arm)
