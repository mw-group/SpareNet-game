"""Build using node blender.mjs make.py, then python3 -B finish.py.
Or run python3 -B make.py to run both stages with the supplied launcher.
Only animation data is serialized. The static buffer comes from the accepted GLB.
"""
from pathlib import Path
import sys,os,json,struct
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
if __name__=='__main__' and 'bpy' not in sys.modules and Path(sys.argv[0]).name=='make.py':
    import subprocess
    subprocess.run(['node','blender.mjs','make.py'],check=True)
    subprocess.run([sys.executable,'-B','finish.py'],check=True)
    sys.exit()
import bpy
from mathutils import Matrix,Quaternion,Vector
from lateral import *

def unpack(path):
    raw=Path(path).read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+size]),bytearray(raw[28+size:])

def pack(path,g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    data=buf+b'\0'*(-len(buf)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON')+
                           meta+struct.pack('<I4s',len(data),b'BIN\0')+data)

def strip_source():
    g,b=unpack('refs/sw-miscast.glb')
    anim=g.pop('animations')
    accs={s[field] for a in anim for s in a['samplers'] for field in ('input','output')}
    views={g['accessors'][a]['bufferView'] for a in accs}
    assert accs==set(range(13,len(g['accessors'])))
    assert views==set(range(14,len(g['bufferViews'])))
    b=b[:g['bufferViews'][14]['byteOffset']]
    del g['accessors'][13:]
    del g['bufferViews'][14:]
    pack('tmp/static.glb',g,b)
    return g,b

def scene_with_rig():
    sc=bpy.context.scene
    sc.render.fps=30
    sc.frame_start=0
    sc.frame_end=48
    bpy.ops.import_scene.gltf(filepath=str(root/'tmp/static.glb'),bone_heuristic='BLENDER')
    rig=next(ob for ob in sc.objects if ob.type=='ARMATURE')
    print('Blender',bpy.app.version_string,rig.name)

    # Blender estimates tails when importing glTF. Use the original lengths
    # and rolls from the accepted rig for the IK bake and the work file.
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bone=rig.data.edit_bones[n]
        bone.use_connect=False
        bone.head=a
        bone.tail=b
        bone.align_roll(Vector(bind[n][1][:,2]))
        assert (bone.parent.name if bone.parent else None)==parent
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,bone in rig.data.bones.items():
        assert np.allclose(np.array(bone.matrix_local.to_3x3()),bind[n][1],atol=1e-5)
        assert np.allclose(bone.head_local,bind[n][0],atol=1e-5)
    for ob in list(sc.objects):
        if ob.type=='MESH' and ob.name not in ('body','seed'):
            ob.hide_render=True
            continue
        if ob.type=='MESH':
            print(ob.name,len(ob.data.polygons),'triangles')
            for mat in ob.data.materials:
                nodes=mat.node_tree.nodes
                nodes.active=next(x for x in nodes if x.type=='TEX_IMAGE')
    rig.animation_data_create()
    return rig

def times_for(n):
    i,d,N=params(n)
    # Every frame plus half frames, denser on the two passing arcs.
    # Include exact pin release and landing, even at fractional frames.
    t=set(np.arange(0,N,.5))
    for palm in ([False,True] if i==0 else [False]):
        offset=START[i]*N+(ARM_ADVANCE if palm else 0.)
        for lead in [False,True]:
            a,b=swing(i,lead,palm)
            for q in (a,b):
                at=round((q*N-offset)%N,6)
                t.add(at)
            for h in np.arange(.25,N,.5):
                q=((h+offset)/N-a)%1
                if q<b-a and (i==0 or .075<q<b-a-.07):
                    t.add(h)
    keys=np.array(sorted(t|{.08,N-.08,N}))
    # Blender merges very close keys on insertion.
    assert np.min(np.diff(keys))>.011
    return keys

def basis(n,poses):
    # Blender pose-bone deltas, using the same bind-space factorization as
    # refs/make.py. Only axial scaling is used so the links stay shear-free.
    parent,H,_=bones[n]
    B=bind[n][1]
    q=[];v=[];s=[]
    for f in poses:
        A,R=f[n]
        scale=np.linalg.norm(R,axis=0)
        if parent:
            h,P=f[parent];p,U=bind[parent]
            inv=U@P.T
            loc=B.T@(inv@(A-h)+p-H)
            rot=Matrix(B.T@inv@(R/scale)).to_quaternion()
        else:
            loc=O
            rot=Quaternion()
        if q and q[-1].dot(rot)<0:rot.negate()
        q.append(rot);v.append(loc);s.append(scale)
    # Identical endpoint and a common translation, scale and angular
    # tangent on the two short seam segments of the baked linear curves.
    for a in (v,s):
        a[-1]=a[0]
        step=(a[1]-a[-2])*.5
        a[1]=a[0]+step;a[-2]=a[0]-step
    q[-1]=q[0].copy()
    dq=q[-2].rotation_difference(q[0]).slerp(q[0].rotation_difference(q[1]),.5)
    q[1]=q[0]@dq
    q[-2]=q[0]@dq.inverted()
    return v,q,s

def bake(g,b,arm):
    g['animations']=[]
    nodes={g['nodes'][j]['name']:j for j in g['skins'][0]['joints']}
    def output(array,kind):
        data=np.asarray(array,dtype='<f4')
        b.extend(b'\0'*(-len(b)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=data.nbytes))
        b.extend(data.tobytes())
        field=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(data),type=kind)
        if kind=='SCALAR':
            field.update(min=[float(data.min())],max=[float(data.max())])
        g['accessors'].append(field)
        return len(g['accessors'])-1
    for n,N in LENGTH.items():
        action=bpy.data.actions.new(n)
        action.use_fake_user=True
        arm.animation_data.action=action
        clip=dict(name=n,samplers=[],channels=[])
        g['animations'].append(clip)
        ts=times_for(n)
        poses=[sample(n,t) for t in ts]
        time=output(ts/30,'SCALAR')
        def channel(j,path,array):
            target=dict(node=nodes[j],path=path)
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=target))
            values=output(array,'VEC4' if path=='rotation' else 'VEC3')
            clip['samplers'].append(dict(input=time,interpolation='LINEAR',output=values))
        for j in bones:
            v,q,s=basis(j,poses)
            bone=arm.pose.bones[j]
            bone.rotation_mode='QUATERNION'
            for t,L,R,S in zip(ts,v,q,s):
                bone.location=L
                bone.rotation_quaternion=R
                bone.scale=S
                for attr in ('location','rotation_quaternion','scale'):
                    bone.keyframe_insert(attr,frame=float(t),group=j)
            node=g['nodes'][nodes[j]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            Q=Quaternion((w,x,y,z))
            at=Vector(node.get('translation',[0,0,0]))
            channel(j,'translation',[list(at+Q@Vector(a)) for a in v])
            channel(j,'rotation',[[r.x,r.y,r.z,r.w] for r in (Q@r for r in q)])
            channel(j,'scale',s)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation='LINEAR'
        sc=bpy.context.scene
        sc.frame_set(N//3)
        pose=sample(n,N//3)
        err=max(np.max(abs(np.array(arm.pose.bones[j].matrix)[:3]-np.column_stack((r,a)))) for j,(a,r) in pose.items())
        print(n,len(ts),'samples',action.frame_range[:],'Blender pose error',err)
        assert err<.00001
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['stalks-left']
    bpy.context.scene.frame_set(0)
    pack('out/sw-side-miscast.glb',g,b)

def previews(arm):
    # Unlit Workbench turntables from the actual Blender skin and actions.
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Grey')
    sc.world.color=(.47,.47,.47)
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.background_type='WORLD'
    sh.show_shadows=sh.show_cavity=sh.show_object_outline=False
    sc.render.resolution_x=2160
    sc.render.resolution_y=1296
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    cam=bpy.data.cameras.new('Inspection')
    cam.type='ORTHO'
    cam.ortho_scale=13.
    sc.camera=bpy.data.objects.new('Inspection',cam)
    bpy.context.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,16)
    meshes=[ob for ob in sc.objects if ob.name in ('body','seed')]
    for ob in meshes:ob.hide_render=True
    from proof import eyes
    for row,(n,t) in enumerate([('stalks-right',13),('creeps-left',5),('sways-right',10)]):
        arm.animation_data.action=bpy.data.actions[n]
        sc.frame_set(t)
        dep=bpy.context.evaluated_depsgraph_get()
        for col,az in enumerate([0,90,180,-90,37]):
            copies=[]
            for ob in meshes:
                ev=ob.evaluated_get(dep)
                me=bpy.data.meshes.new_from_object(ev,depsgraph=dep)
                copy=bpy.data.objects.new('Turn',me)
                bpy.context.collection.objects.link(copy)
                me.transform(Matrix(eyes(az,[6,17,6][row])).to_4x4()@ob.matrix_world)
                copies.append(copy)
            p=np.vstack([np.asarray([v.co[:] for v in ob.data.vertices]) for ob in copies])
            mid=(p.min(0)+p.max(0))/2
            scale=min(2.51/np.ptp(p[:,0]),[3.7,1.82,1.86][row]/np.ptp(p[:,1]))
            for ob in copies:
                ob.scale=(scale,)*3
                ob.location=v(2.6*(col-2),[1.95,-.92,-2.94][row],0)-scale*mid
    sc.render.filepath=str(root/'tmp/workbench.png')
    bpy.ops.render.render(write_still=True)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Path('out').mkdir(exist_ok=True)
    Path('tmp').mkdir(exist_ok=True)
    g,b=strip_source()
    arm=scene_with_rig()
    bake(g,b,arm)
    bpy.context.preferences.filepaths.save_version=0
    try:bpy.context.preferences.filepaths.file_preview_type='NONE'
    except (AttributeError,TypeError):pass
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'tmp/side.blend'))
    if 'fast' not in sys.argv:previews(arm)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(root/'out/sw-side-miscast.glb'))
    print('Action readback:',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==6
main()
