"""Rebuild from this directory.

node blender.mjs make.py
python3 publish.py

Blender bakes the original control rig and writes only the animation part
of the accepted GLB. The second step plays the exported skin on the CPU
for measured checks, film strips and the contact sheet.
"""
import sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here))
sys.dont_write_bytecode=True
if 'bpy' not in sys.modules and Path(sys.argv[0]).name=='make.py':
    import subprocess
    subprocess.run(['node','blender.mjs','make.py'],check=True)
    subprocess.run([sys.executable,'publish.py'],check=True)
    sys.exit()
import bpy
from mathutils import Matrix,Vector,Quaternion
from moves import *
from source import read,pack,get

def times_for(n):
    end=TIMES[n]
    times=set(np.arange(0,round(60*end)+1)/60)
    rapid={'notice':[(.1,.45)],'pounce':[(.04,.29),(.7,1.21)],'snap':[(.069,.18),(.36,.69)],
           'snap-long':[(.056,.18),(.36,.69)],'stamp':[(.045,.42),(.74,1.224)],'topple':[(.15,.58),(1.07,1.36),(2.26,2.793)],
           'lash':[(.06,.25),(.528,1.06)],'sweep':[(.739,1.47)],'killed':[(.51,.75),(1.049,1.34)]}
    for a,b in rapid.get(n,[(0,.35)] if n.startswith(('open','hurt')) else []):
        times.update(np.arange(np.floor(a*240),np.ceil(b*240)+1)/240)
    # At the fastest pivots the two sides of a skinned hinge must agree
    # even between samples, where orientation and position interpolate differently.
    for lo,hi in {'snap':[(.73,1.025)],'snap-long':[(.73,1.05)],'sweep':[(.18,.45)],
                  'lash':[(0,.26)],'stamp':[(.91,1.22)],'notice':[(.04,.16)]}.get(n,[]):
        times.update(np.arange(np.floor(lo*240),np.ceil(hi*240)+1)/240)
    if n in TRAVEL:times.update(TRAVEL[n][:2])
    if n in WINDOWS:times.update(WINDOWS[n])
    if n=='topple':times.update([1.248,1.25014,1.251])
    if n.startswith(('open','form')):times.update([.35])
    if n=='pounce':times.update([.957,1.08])
    if n.startswith('snap'):times.add(.563)
    if n=='lash':times.add(.848)
    if n=='stamp':times.add(.944)
    # One flat key at each terminal holds the join exactly, including velocity.
    times.update([0,.0025,end-.0025,end])
    return np.array(sorted(set(round(float(x),8) for x in times if 0<=x<=end)))
def get_pose(n,t):
    if t<=.00251:t=0
    if t>=TIMES[n]-.00251:t=TIMES[n]
    return action(n,t)
def rig():
    # Use the accepted edit bone positions and roll. glTF stores no tails.
    bpy.ops.import_scene.gltf(filepath=str(here/'tmp/bind.glb'))
    arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones[n]
        j.use_connect=False;j.head=a;j.tail=b
        j.align_roll(Vector(bind[n][1][:,2]))
        j.parent=arm.data.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for n in bones:
        assert np.max(abs(np.array(arm.data.bones[n].matrix_local.to_3x3())-bind[n][1]))<.00001
    arm.animation_data_create()
    return arm
def bake():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=90
    for d in ('out','tmp'):Path(d).mkdir(exist_ok=True)
    g,b=read('refs/sw-miscast.glb')
    # All reference action accessors and views are a contiguous suffix.
    st=min(s['input'] for a in g['animations'] for s in a['samplers'])
    k=g['accessors'][st]['bufferView']
    b=b[:g['bufferViews'][k]['byteOffset']]
    g['accessors']=g['accessors'][:st];g['bufferViews']=g['bufferViews'][:k]
    del g['animations']
    pack(g,b,'tmp/bind.glb')
    arm=rig()
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    def acc(values,kind):
        a=np.asarray(values,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
        b.extend(a.tobytes())
        info=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,type=kind,count=len(a))
        if kind=='SCALAR':info.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(info)
        return len(g['accessors'])-1
    g['animations']=[]
    for name,dur in TIMES.items():
        clip=bpy.data.actions.new(name);clip.use_fake_user=True
        arm.animation_data.action=clip
        times=times_for(name);poses=[get_pose(name,t) for t in times]
        source=acc(times,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=acc(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,H,_) in bones.items():
            node=g['nodes'][ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1])
            Q=Quaternion((w,x,y,z));offset=Vector(node.get('translation',[0,0,0]))
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            rot=[];loc=[];scale=[];B=bind[n][1]
            for t,f in zip(times,poses):
                A,R=f[n];sz=np.linalg.norm(R,axis=0)
                if parent:
                    h,P=f[parent];p,U=bind[parent];inv=U@P.T
                    dl=B.T@(inv@(A-h)+p-H)
                    dq=Matrix(B.T@inv@(R/sz)).to_quaternion()
                else:dl=O;dq=Quaternion()
                if rot and rot[-1].dot(dq)<0:dq.negate()
                rot.append(dq);loc.append(dl);scale.append(sz)
                pb.location=dl;pb.rotation_quaternion=dq;pb.scale=sz
                for path in ('location','rotation_quaternion','scale'):
                    pb.keyframe_insert(path,frame=float(t*30),group=n)
            channel(n,'translation',[list(offset+Q@Vector(u)) for u in loc])
            channel(n,'rotation',[[r.x,r.y,r.z,r.w] for r in ((Q@q).normalized() for q in rot)])
            channel(n,'scale',scale)
        for layer in clip.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        ix=len(times)//3;sub=times[ix]*30
        sc.frame_set(int(sub),subframe=float(sub%1))
        err=max(np.max(abs(np.array(arm.pose.bones[n].matrix)[:3]-np.column_stack([M,h]))) for n,(h,M) in poses[ix].items())
        print('Action',name,clip.frame_range[:],len(times),'keys / channel. Pose error',err,flush=True)
        assert err<.0002
        arm.animation_data.action=None
    pack(g,b,'out/sw-moves-miscast.glb')
    arm.animation_data.action=bpy.data.actions['topple']
    sc.frame_set(25);sc.view_settings.view_transform='Standard'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'tmp/animation.blend'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(here/'out/sw-moves-miscast.glb'))
    print('Reimport',[(j.name,j.frame_range[:]) for j in bpy.data.actions])
    assert len(bpy.data.actions)==20
bake()
