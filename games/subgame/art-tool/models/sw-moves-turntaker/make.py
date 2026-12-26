"""Build with node blender.mjs make.py. All poses computed on the accepted armature."""
import bpy,sys,os,subprocess,time,struct,json
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
from poses import *
from mathutils import Matrix,Quaternion
start=time.monotonic()
for d in ['out','tmp']:Path(d).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0
scene.frame_end=108
scene.view_settings.view_transform='Standard'
# Original control armature, including the horizontal offsets in the bind pose.
offs={n:O if n in handles else X*(-.995 if n.startswith('a-') else .995 if n.startswith('b-') else 0) for n in bind}
data=bpy.data.armatures.new('sw-turntaker')
arm=bpy.data.objects.new(data.name,data)
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,p in bind.items():
    b=data.edit_bones.new(n)
    b.head=p+offs[n];b.tail=tails[n]+offs[n]
    if parents[n]:b.parent=data.edit_bones[parents[n]]
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
R={n:np.array(b.matrix_local.to_3x3()) for n,b in data.bones.items()}
arm.animation_data_create()
# Carry the static section forward verbatim, including the inverse bind matrices,
# material, normals, seams, weights, default node transforms and compressed JPEG.
source=Path('refs/sw-turntaker.glb').read_bytes()
sz=struct.unpack_from('<I',source,12)[0]
g=json.loads(source[20:20+sz]);data0=source[28+sz:]
ids={node['name']:i for i,node in enumerate(g['nodes'])}
def access(i):
    ac=g['accessors'][i];view=g['bufferViews'][ac['bufferView']]
    return np.frombuffer(data0[view['byteOffset']:view['byteOffset']+view['byteLength']],'<f4').reshape(ac['count'],-1)
anchors={}
for clip in g['animations'][:2]:
    anchors[clip['name']]={(ch['target']['node'],ch['target']['path']):access(clip['samplers'][ch['sampler']]['output'])[0].copy() for ch in clip['channels']}
assert 'carries2' in anchors
cut=g['animations'][0]['samplers'][0]['input']
at=g['accessors'][cut]['bufferView']
buf=bytearray(data0[:g['bufferViews'][at]['byteOffset']])
g['accessors']=g['accessors'][:cut];g['bufferViews']=g['bufferViews'][:at]
g['animations']=[]
def store(values,kind):
    arr=np.array(values,'<f4');assert np.isfinite(arr).all()
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteLength=arr.nbytes,byteOffset=len(buf)))
    buf.extend(arr.tobytes())
    entry=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(arr),componentType=5126)
    if kind=='SCALAR':entry.update(min=[float(arr.min())],max=[float(arr.max())])
    g['accessors'].append(entry)
    return len(g['accessors'])-1
def save():
    g['buffers'][0]['byteLength']=len(buf)
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    Path('out/sw-moves-turntaker.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def curves(prop,arr):
    for i,col in enumerate(arr.T):
        fc=bag.fcurves.new(pb.path_from_id(prop),index=i)
        fc.keyframe_points.add(len(times))
        fc.keyframe_points.foreach_set('co',np.column_stack([times,col]).astype('f').ravel())
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        fc.update()
def channel(n,path,arr):
    idx=ids[n]
    origin='carries2' if name.endswith('2') else 'carries'
    for j,ref in [(0,None if name.startswith(('killed','rise')) else origin),
                  (-1,None if name.startswith(('open','killed','die')) else 'carries2' if name=='kneel' else origin)]:
        if ref:
            k=anchors[ref][idx,path]
            if path=='rotation' and arr[j]@k<0:k=-k
            assert np.linalg.norm(k-arr[j])<2e-5,(name,n,k,arr[j])
            arr[j]=k
            # Exact zero-velocity joins, using the original quaternion signs
            # where compatible with the winding of this animation.
            arr[1 if j==0 else -2]=k
    anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=idx,path=path)))
    anim['samplers'].append(dict(input=grid,output=store(arr,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
for name,N in clips.items():
    act=bpy.data.actions.new(name);act.use_fake_user=True
    arm.animation_data.action=act
    slot=act.slots.new('OBJECT',arm.name)
    arm.animation_data.action_slot=slot
    bag=act.layers.new('IK bake').strips.new(type='KEYFRAME').channelbags.new(slot)
    times,frames=bake(name)
    anim=dict(name=name,channels=[],samplers=[])
    g['animations'].append(anim);grid=store(times/30,'SCALAR')
    for n,p in parents.items():
        pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
        basis=Matrix(R[p].T@R[n] if p else R[n]).to_quaternion()
        delta=bind[n]+offs[n]-bind[p]-offs[p] if p else O
        Q=[];L=[];out=[];V0=[]
        for f in frames:
            a,r=f[n];b,s=f[p] if p else (O,I)
            local=s.T@(a-b)
            q=Matrix(R[n].T@s.T@r@R[n]).to_quaternion()
            if Q and q.dot(Q[-1])<0:q.negate()
            Q.append(q)
            z=basis@q if p else Quaternion()
            out.append([z.x,z.y,z.z,z.w])
            L.append(R[n].T@(local-delta))
            V0.append(R[p].T@local if p else O)
        curves('rotation_quaternion',np.array(Q))
        channel(n,'rotation',np.array(out))
        if n in handles or n.endswith('root'):
            curves('location',np.array(L))
            channel(n,'translation',np.array(V0))
        else:assert np.max(abs(np.array(L)))<1.e-4,(n,name,np.max(abs(np.array(L))))
    scene.frame_set(N//2);bpy.context.view_layer.update()
    f=frames[list(times).index(N//2)]
    error=max(np.linalg.norm(np.array(arm.pose.bones[n].matrix.translation)-f.pt(n)) for n in bind)
    assert error<.0001,(error,name)
    print(name,len(times),'samples, Blender FK check',round(error*1e6,2),'micrometres',flush=True)
    arm.animation_data.action=None
save()
subprocess.run(['/opt/homebrew/bin/python3','proof.py'],check=True)
print('Complete in',round(time.monotonic()-start,2),'s')
