"""Run with node blender.mjs make.py. Then print/read the GLB with python3 review.py."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from choreo import *
import bpy,bmesh,copy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from collections import Counter,defaultdict
import model
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0
# Rebuild the original control skeleton using the published rest frames.
ob=model.mesh(model.build(),'body')
bm=bmesh.new();bm.from_mesh(ob.data)
seen=set();shells=[]
for vert in bm.verts:
    if vert in seen:continue
    Q=[vert];seen.add(vert)
    for u in Q:
        for e in u.link_edges:
            j=e.other_vert(u)
            if j not in seen:seen.add(j);Q.append(j)
    shells.append(len(Q))
bm.free()
flip=np.diag([-1.,-1.,1.])
arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(p,a,b) in bones.items():
    bone=arm.data.edit_bones.new(n);bone.head=flip@a;bone.tail=flip@b
    if n not in [c[0] for c in cloth]:bone.align_roll(Vector(flip@rest[n][1][:,1]))
    else:bone.roll=0
    if p:bone.parent=arm.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
arm.animation_data_create()
# As in refs/publish.py, preserve the static chunk and write LINEAR quaternion tracks.
# Use the accepted version with cloth joints to retain its UVs, normals, JPEG and weights verbatim.
g=copy.deepcopy(G.g)
ids=G.ids
g['animations']=[]
g['bufferViews']=g['bufferViews'][:8];g['accessors']=g['accessors'][:7]
buf=bytearray(G.bin[:G.g['bufferViews'][8]['byteOffset']])
def access(a,kind):
    v=np.asarray(a,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    buf.extend(v.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def qarray(q):return np.array([q.x,q.y,q.z,q.w])
def channel(n,path,values):
    anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
    anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
for i,(name,d) in enumerate(clips.items()):
    ts=times(i);source=access(ts,'SCALAR')
    anim=dict(name=name,channels=[],samplers=[])
    g['animations'].append(anim)
    poses=[sample(i,t) for t in ts]
    ref,clip=(G,'great-ready') if i==1 else (B,'ready')
    refdata=ref.clips[clip][1]
    a=bpy.data.actions.new(name);a.use_fake_user=True
    arm.animation_data.action=a
    for n,(p,_,_) in bones.items():
        pb=arm.pose.bones[n]
        pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[n]]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z))
        rotations=[];locations=[]
        refq=refdata.get((ref.ids.get(n),'rotation'))
        for index,(t,f) in enumerate(zip(ts,poses)):
            edge=index in (0,1,len(ts)-2,len(ts)-1)
            q=Matrix(R[n].T@flip@f.rot(p).T@f.rot(n)@flip@R[n]).to_quaternion() if p else Quaternion()
            val=qarray(basis@q)
            if edge or not p:
                val=refq[0] if refq is not None else qarray(basis)
                q=basis.inverted()@Quaternion((val[3],*val[:3]))
            if rotations and rotations[-1]@val<0:val=-val;q.negate()
            rotations.append(val)
            pb.rotation_quaternion=q
            pb.keyframe_insert('rotation_quaternion',frame=float(t*30),group=n)
            if n=='hips':
                loc=R[n].T@flip@(f.pos(n)-rest[n][0])
                pb.location=loc;pb.keyframe_insert('location',frame=float(t*30),group=n)
                locations.append(refdata[ref.ids[n],'translation'][0] if edge else Vector(node['translation'])+basis@Vector(loc))
        channel(n,'rotation',rotations)
        if locations:channel(n,'translation',locations)
        elif not p:channel(n,'translation',np.zeros((len(ts),3)))
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print('baked',name,a.frame_range[:])
    arm.animation_data.action=None
def pack(path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf.extend(b'\0'*(-len(buf)%4))
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
path='out/sw-own-first.glb'
pack(path)
gl=Asset(path)
body=gl.meshes[0];F=body['F']
assert G.jpg==B.jpg==gl.jpg
assert all(np.array_equal(B.meshes[0][k],body[k]) for k in ['P','F','W','U'])
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
tags=np.array(list(bones))[body['W'][F].mean(1).argmax(1)]
report=dict(shells=shells)
for i,(name,d) in enumerate(clips.items()):
    weapon=Asset('refs/sw-'+weapons[i]+'.glb').meshes[0]
    blade=weapon['P'][weapon['F']].mean(1)[:,1]>.072
    issues=defaultdict(list)
    for t in np.unique(np.round(np.r_[times(i),np.arange(0,d,1/240)],7)):
        f=gl.pose(name,t);va=skin(body,f)
        ta=tree(va,F)
        vb=mount(weapon,f)
        if i!=2 or t<.42 or t>=.86:
            for j,k in ta.overlap(tree(vb,weapon['F'])):
                tag=str(tags[j])
                if blade[k] or tag[:-1] not in ['hand','fingers','fore']:
                    issues['blade '+tag if blade[k] else 'hilt '+tag].append(float(t))
        for j,k in ta.overlap(ta):
            if j>=k:continue
            m,n=sorted([tags[j],tags[k]])
            if m==n or bones[m][0]==n or bones[n][0]==m:continue
            if any(x in F[k] for x in F[j]):continue
            issues[m+' '+n].append(float(t))
        for n,p,x,y in cloth:
            delta=f.rot(n)@(v(*y)-v(*x))
            res=ta.ray_cast(f.pos(n)+unit(delta)*.01,unit(delta),norm(delta)-.01)
            if res[2] is not None:issues[n+' hits '+tags[res[2]]].append(float(t))
    report[name]={k:sorted(set(ts)) for k,ts in issues.items()}
    print(name,[(k,min(ts),max(ts),len(set(ts))) for k,ts in issues.items()])
json.dump(report,open('tmp/tests.json','w'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
print('Re-import',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(bpy.data.objects['sw-human'].data.bones))
# Print from the unpacked GLB with the workspace Python and its existing Pillow.
# This also works independently as "python3 proof.py" after the Blender job.
import subprocess,shutil
host=shutil.which('python3') or '/opt/homebrew/bin/python3'
if os.path.isfile('/opt/homebrew/bin/python3'):host='/opt/homebrew/bin/python3'
subprocess.run([host,'proof.py'],check=True)
