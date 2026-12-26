"""node blender.mjs make.py
Bake the reference controls onto the reference Blender joint axes. No re-export
of the model. The original GLB through the last skin accessor is immutable.
"""
import bpy,os,sys,subprocess,struct,json
from pathlib import Path
from mathutils import Matrix,Quaternion,Vector
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here))
from motions import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for folder in ['tmp','out']:Path(folder).mkdir(exist_ok=True)
def external(*args):
    subprocess.run(['/opt/homebrew/bin/python3',*args],cwd=here,check=True)
def read(path):
    raw=Path(path).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]),bytearray(raw[28+n:])
def save(g,data):
    g['buffers'][0]['byteLength']=len(data)
    content=json.dumps(g,separators=(',',':')).encode()
    content+=b' '*(-len(content)%4)
    data+=b'\0'*(-len(data)%4)
    Path('out/sw-moves-ladler.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(content)+len(data),len(content),b'JSON')+content+struct.pack('<I4s',len(data),b'BIN\0')+data)
flip=np.diag([1.,-1.,1.])
def rig():
    arm=bpy.data.objects.new('sw-ladler',bpy.data.armatures.new('sw-ladler'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=flip@a;bone.tail=flip@b
        if p:bone.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    return arm
def schedule(n,end):
    a=list(np.arange(0,end+.01,.5))
    if n in ['scoop','scoop-empty','hurt','hurt-empty']:a.extend([.08,end-.08])
    if n in attacks:
        hit=attacks[n][0]
        a.extend(np.arange(hit-5,hit+3,.125))
        a.extend([9.6,17.4,18.6,24.6])
    if n=='pour':a.extend([30.6,34.2])
    if n=='fill':a.extend([29.96,30])
    burst={'scoop':(1,11),'scoop-empty':(43,53),'pour':(63,78),'fill':(3,17),
           'hurt':(0,13.5),'hurt-empty':(0,13.5),'rise':(15,28),'open':(11,23)}
    if n in burst:a.extend(np.arange(*burst[n],.25))
    return np.unique(a+[end])
def bake():
    g,buf=read('refs/sw-ladler.glb')
    first=min(d['input'] for a in g['animations'] for d in a['samplers'])
    cut=g['accessors'][first]['bufferView']
    buf=buf[:g['bufferViews'][cut]['byteOffset']]
    g['animations']=[];g['bufferViews']=g['bufferViews'][:cut];g['accessors']=g['accessors'][:first]
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    assert set(ids)==set(bones)
    arm=rig()
    U={n:np.array(b.matrix_local.to_3x3()).T@flip for n,b in arm.data.bones.items()}
    def add(values,kind):
        a=np.asarray(values,'<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        d=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':d.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(d)
        return len(g['accessors'])-1
    for clip,T in lengths.items():
        action=bpy.data.actions.new(clip);action.use_fake_user=True
        arm.animation_data.action=action
        times=schedule(clip,T)
        poses=[animate(clip,t) for t in times]
        anim=dict(name=clip,channels=[],samplers=[])
        g['animations'].append(anim)
        input_id=add(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=input_id,output=add(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            ref=Vector(node.get('translation',(0,0,0)))
            hasloc=n in ('hips','root','handle1','bowl','footL','footR','smockB','lead')
            hasscale=n=='lead' or (clip=='die' and n in ['handle2','bowl'])
            qprev=None;R=[];P=[];S=[]
            for t,p in zip(times,poses):
                pr=p.r(parent) if parent else I
                q=Matrix(U[n]@pr.T@p.r(n)@U[n].T).to_quaternion()
                if qprev is not None and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qr=basis@q;qr.normalize();R.append([qr.x,qr.y,qr.z,qr.w])
                if hasloc:
                    loc=pr.T@(p.p(n)-p.p(parent))/(p.short if parent=='handle2' else 1)-(head-origin(parent)) if parent else p.p(n)-head
                    loc=Vector(U[n]@loc);pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    P.append(ref+basis@loc)
                if hasscale:
                    val={'lead':p.liquid,'handle2':p.short,'bowl':1./p.short}[n]
                    S.append(leadscale(clip,t,p) if n=='lead' else [val]*3);pb.scale=S[-1]
                    pb.keyframe_insert('scale',frame=float(t),group=n)
            channel(n,'rotation',R)
            if P:channel(n,'translation',P)
            if S:channel(n,'scale',S)
        for lay in action.layers:
            for strip in lay.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print('Baked',clip,len(times),action.frame_range[:])
        arm.animation_data.action=None
    save(g,buf)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    if 'render' in args:
        from contact import render
        render()
        return
    if 'proof' not in args:bake()
    if 'bake' in args:return
    external('audit.py')
    from contact import render
    render()
    external('finish.py')
if __name__=='__main__':main()
