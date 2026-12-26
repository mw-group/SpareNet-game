"""Rebuild in this directory with node blender.mjs make.py, then python3 -B plates.py.
Optional modes: check [names...] for control-pose intersections, bake or audit to
run the two Blender steps separately when the renderer queue is busy.
"""
import os,sys
from pathlib import Path
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
from actions import *
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from collections import defaultdict
Path("out").mkdir(exist_ok=True)
Path("tmp").mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def base(i):
    a=g['accessors'][i]; w=g['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,{5126:'f',5121:'u1',5123:'<u2'}[a['componentType']],offset=w.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]).reshape(a['count'],-1)
p0=base(0)@S
_,ind,ix=np.unique(p0,axis=0,return_inverse=True,return_index=True)
P=np.column_stack((p0[ind],np.ones(len(ind))))
F=ix.flatten()[base(5).reshape(-1,3)].astype(int)
faces=F.tolist()
idx=np.array([names.index(g['nodes'][j]['name']) for j in skin['joints']])
J=idx[base(3)[ind]];W=base(4)[ind]
parts=[names[np.bincount(J[f].ravel(),weights=W[f].ravel()).argmax()] for f in F]
def posed(f):
    return np.einsum('ni,nijk,nk->nj',W,f.matrices()[J],P)
def intersections(p):
    bvh=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
    return set(tuple(sorted([parts[a],parts[b]])) for a,b in bvh.overlap(bvh) if a<b and not set(faces[a]).intersection(faces[b]))
def summary(hits,step):
    for l,tt in hits.items():
        print(*l,', '.join('%.2f-%.2f'%(a[0],a[-1]) for a in np.split(tt,np.flatnonzero(np.diff(tt)>step+.01)+1)))
def checks():
    for name in args[1:] or acts:
        act=acts[name];hits=defaultdict(list);below=[];step=.25
        for t in np.arange(0,act.N+.01,step):
            f=act(t);p=posed(f)
            for pair in intersections(p):hits[pair].append(t)
            if min(p[:,2])<-.004:below.append((round(1000*min(p[:,2])),float(t),names[J[p[:,2].argmin(),0]]))
        print(name, sorted(below)[:4])
        summary(hits,step)
if args and args[0]=='check':checks()
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=78
    scene.view_settings.view_transform='Standard'
    # Editable Blender working copy, using the supplied rig's bone endpoints and roll rules.
    flip=np.diag([-1.,-1.,1.])
    ob=bpy.data.objects.new('sw-trimmer',bpy.data.armatures.new('sw-trimmer'))
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=ob.data.edit_bones.new(n);bone.head=flip@a;bone.tail=flip@b
        ref=hub(n[-1])@Y if n.startswith(('cut','edge')) else (Z if n.startswith(('foot','root')) else Y)
        bone.align_roll(Vector(flip@ref))
        if p:bone.parent=ob.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh=bpy.data.meshes.new('body');body=bpy.data.objects.new('body',mesh)
    scene.collection.objects.link(body)
    mesh.from_pydata((P[:,:3]@flip).tolist(),[],faces)
    tc=base(2)[base(5).ravel()];tc[:,1]=1-tc[:,1]
    mesh.uv_layers.new(name='Ink').data.foreach_set('uv',tc.ravel())
    for poly in mesh.polygons:poly.use_smooth=True
    imageview=g['bufferViews'][g['images'][0]['bufferView']]
    j=imageview['byteOffset']
    path=Path('tmp/atlas.jpg').absolute()
    path.write_bytes(buf[j:j+imageview['byteLength']])
    ink=bpy.data.images.load(str(path));ink.pack()
    mat=bpy.data.materials.new(g['materials'][0]['name'])
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=ink;tex.location=(-520,220)
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=tex;mesh.materials.append(mat)
    for i,n in enumerate(names):
        vg=body.vertex_groups.new(name=n)
        for j,b in zip(*np.where((J==i)&(W>0))):vg.add([int(j)],float(W[j,b]),'REPLACE')
    body.parent=ob;body.modifiers.new('sw-trimmer','ARMATURE').object=ob
    ob.animation_data_create()
    return ob
def times(act):
    a=[act.N,0,.05,act.N-.05,*act.body.time]
    for k in sides:a.extend(act.feet[k].time);a.extend(act.arms[k].time)
    if act.travel:a.extend(act.travel[1:])
    if act==C:a.append(23.4)
    a.extend(np.arange(0,act.N,.25))
    return np.unique(np.round(a,5))
def bake():
    rig=setup()
    target=Path('out/sw-moves-trimmer.glb')
    doc,data=read('refs/sw-trimmer.glb')
    # The prefix including the JPEG and inverse binds is never reencoded.
    del data[doc['bufferViews'][8]['byteOffset']:]
    del doc['bufferViews'][8:];del doc['accessors'][7:]
    doc['animations']=[]
    def add(ar,kind):
        ar=np.asarray(ar,dtype='<f4')
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=ar.nbytes))
        data.extend(ar.tobytes())
        att=dict(bufferView=len(doc['bufferViews'])-1,type=kind,count=len(ar),componentType=5126)
        if kind=='SCALAR':att.update(min=[float(ar.min())],max=[float(ar.max())])
        doc['accessors'].append(att)
        return len(doc['accessors'])-1
    for label,act in acts.items():
        ts=times(act)
        poses=[act(float(t)) for t in ts]
        # Pin the shortest key either side of a handoff. Cut and return with zero velocity.
        poses[1]=poses[0];poses[-2]=poses[-1]
        an=dict(name=label,channels=[],samplers=[]);doc['animations'].append(an)
        ti=add(ts/30,'SCALAR')
        def channel(n,path,ar):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[n],path=path)))
            an['samplers'].append(dict(input=ti,output=add(ar,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        action=bpy.data.actions.new(label);action.use_fake_user=True
        rig.animation_data.action=action
        for n,(parent,origin,_) in bones.items():
            pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION'
            A=np.diag([-1.,-1.,1.])@np.array(rig.data.bones[n].matrix_local.to_3x3())
            local=np.array([f.rot(parent).T@f.rot(n) for f in poses]) if parent else np.tile(I,(len(ts),1,1))
            def clean(q):
                for i in range(1,len(q)):
                    if q[i]@q[i-1]<0:q[i]*=-1
                return q
            qs=clean(np.array([quat(m) for m in A.T@local@A]))
            # Store rotations in the exact joint frames of the existing skin.
            vs=np.array([first[n,'rotation'] if f is idle or not parent else result(f,n) for f in poses])
            channel(n,'rotation',clean(vs))
            if n=='hips':
                pos=np.array([f.at(n) for f in poses])
                offset=(pos-origin)@A
                pp=np.array([first[n,'translation'] if f is idle else bind['root'][:3,:3].T@S@f.at(n) for f in poses])
                channel(n,'translation',pp)
            for i,t in enumerate(ts):
                x,y,z,w=qs[i]
                pb.rotation_quaternion=Quaternion((w,x,y,z))
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                if n=='hips':
                    pb.location=offset[i]
                    pb.keyframe_insert('location',frame=float(t),group=n)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for point in fc.keyframe_points:point.interpolation='LINEAR'
        rig.animation_data.action=None
        print('Baked',label,len(ts),action.frame_range[:],flush=True)
    doc['buffers'][0]['byteLength']=len(data)
    info=json.dumps(doc,separators=(',',':')).encode()
    info+=b' '*(-len(info)%4)
    target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(info)+len(data),len(info),b'JSON')+info+struct.pack('<I4s',len(data),b'BIN\0')+data)
    rig.animation_data.action=bpy.data.actions['clip']
    bpy.context.scene.frame_set(8)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motions.blend'))
if not args or args[0]=='bake':bake()
if not args or args[0]=='audit':
    from verify import readout
    readout(intersections)
    from report import notes
    notes()
