"""Rebuild with node blender.mjs make.py. Then run python3 -B finish.py for independent verification, notes and sheet."""
import sys, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path.insert(0,os.getcwd());sys.dont_write_bytecode=True
import bpy
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from stage import *
from refs.motion import flip
from collections import Counter
import copy,time
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0;sc.frame_end=129
for d in ['tmp','out']:Path(d).mkdir(exist_ok=True)
# Exact reference rest frames and a seam-split review mesh.
me=bpy.data.meshes.new('body')
me.from_pydata((P@flip).tolist(),[],F.tolist())
me.update()
uv=me.uv_layers.new()
uv.data.foreach_set('uv',np.ascontiguousarray((acc(2)[F.ravel()]*[1,-1]+[0,1]),dtype='f').ravel())
me.normals_split_custom_set_from_vertices((acc(1)@gltf@flip).tolist())
for p in me.polygons:p.use_smooth=True
ob=bpy.data.objects.new('body',me)
sc.collection.objects.link(ob)
def tex():
    b=doc['bufferViews'][6];i=b['byteOffset']
    Path('tmp/original.jpg').write_bytes(buf[i:i+b['byteLength']])
    im=bpy.data.images.load(str(Path('tmp/original.jpg').resolve()))
    mat=bpy.data.materials.new('Grey office')
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    a=tree.nodes.new('ShaderNodeTexImage');a.image=im;a.location=(-320,0)
    c=tree.nodes.new('ShaderNodeEmission')
    o=tree.nodes.new('ShaderNodeOutputMaterial');o.location=(200,0)
    tree.links.new(a.outputs[0],c.inputs[0]);tree.links.new(c.outputs[0],o.inputs[0])
    ob.data.materials.append(mat)
    im.pack()
    data=np.empty(1024*1024*4,'f');im.pixels.foreach_get(data)
    x=data.reshape(1024,1024,4)[::-1,:,:3]
    return np.clip(x*255+.5,0,255).astype(np.uint8)
texture=tex()
armature=bpy.data.objects.new('sw-leaner',bpy.data.armatures.new('sw-leaner'))
sc.collection.objects.link(armature)
bpy.context.view_layer.objects.active=armature;armature.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(p,a,b) in bones.items():
    j=armature.data.edit_bones.new(n)
    j.head=flip@a;j.tail=flip@b;j.align_roll(Vector(flip@R[n][:,2]))
    if p:j.parent=armature.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=armature
ob.modifiers.new('sw-leaner','ARMATURE').object=armature
for u,n in enumerate(names):
    group=ob.vertex_groups.new(name=n)
    for i in np.where(weights[:,u]>0)[0]:group.add([int(i)],float(weights[i,u]),'REPLACE')
armature.animation_data_create()
# Replace only the animation data, preserving every byte before the idle sampler.
g=copy.deepcopy(doc)
g['animations']=[]
g['bufferViews']=g['bufferViews'][:8];g['accessors']=g['accessors'][:7]
data=bytearray(buf[:doc['bufferViews'][8]['byteOffset']])
def store(a,kind):
    q=np.array(a,'<f4')
    info=dict(bufferView=len(g['bufferViews']),componentType=5126,type=kind,count=len(q))
    if kind=='SCALAR':info.update(min=[0.],max=[float(q[-1])])
    g['accessors'].append(info)
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=q.nbytes))
    data.extend(q.tobytes())
    return len(g['accessors'])-1
def publish(name,tm,tracks):
    a=dict(name=name,channels=[],samplers=[])
    g['animations'].append(a)
    t=store(tm/30,'SCALAR')
    for (n,k),q in tracks.items():
        i=store(q,'VEC4' if k=='rotation' else 'VEC3')
        a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=names.index(n)+2,path=k)))
        a['samplers'].append(dict(input=t,interpolation='LINEAR',output=i))
def export():
    g['buffers']=[dict(byteLength=len(data))]
    j=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    Path('out/sw-moves-leaner.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(j),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
from localqa import groups,ftags
def collisions(q):
    points=q.tolist()
    trees={k:BVHTree.FromPolygons(points,F[h].tolist(),all_triangles=True) for k,h in groups.items()}
    pairs=[]
    for a,b in [('armR','body'),('armL','body'),('armL','legL'),('armR','legR'),('armR','legL'),('armL','legR'),('armL','armR'),('legL','legR'),('legR','body'),('legL','body')]:
        for i,j in trees[a].overlap(trees[b]):
            x,y=groups[a][i],groups[b][j]
            if not set(F[x]).intersection(F[y]) and np.linalg.norm(P[F[x]].mean(0)-P[F[y]].mean(0))>.115:
                pairs.append((ftags[x],ftags[y]))
    return Counter(pairs)
def one(name,N):
    # Insert exact fractional breakpoints where game travel starts, and on fast arcs.
    extra={'lean':[16.5,31.5,33.5,34.5],'press':[6.6,14.4,18.5,20.5,21.5,22.6],'turn':[6.6,8.4,16.5,18.5,19.7,20.5,21.3,21.7],'slump':[1.4,4.5],'killed':[17.6,19.6,31.5],'hurt':[1.6,12.5]}
    tm=np.unique(np.r_[np.arange(0,N),N,extra.get(name,[])])
    if name=='lean':tm=np.unique(np.r_[tm,np.arange(30.5,81,.5)])
    if name=='turn':tm=np.unique(np.r_[tm,np.arange(6,9,.25),np.arange(17,23,.5)])
    if name=="die":tm=np.unique(np.r_[tm,np.arange(22,62,.5)])
    if name=='press':tm=np.unique(np.r_[tm,np.arange(15,24,.5)])
    if name in ('notice','lean','press','turn','hurt'):
        tm=np.unique(np.r_[tm,.5,N-.5])
    poses=[get_pose(name,t) if .5<t<N-.5 or name not in ('notice','lean','press','turn','hurt') else idle for t in tm]
    act=bpy.data.actions.new(name);act.use_fake_user=True;armature.animation_data.action=act
    for n in names:
        b=armature.pose.bones[n];b.rotation_mode='QUATERNION'
        p=bones[n][0]
        prev=None
        for t,f in zip(tm,poses):
            q=quat(R[n].T@(f.r(p).T if p else I)@f.r(n)@R[n])
            if prev is not None and prev@q<0:q=-q
            prev=q
            b.rotation_quaternion=Quaternion(np.roll(q,1))
            b.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            if n=='hips':
                b.location=R[n].T@(f.a(n)-bones[n][1])
                b.keyframe_insert('location',frame=float(t),group=n)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    tracks={(n,'rotation'):[] for n in names}
    tracks['hips','translation']=[]
    cases={};diff=0.;floor=1.
    for t,f in zip(tm,poses):
        sc.frame_set(int(t),subframe=float(t%1))
        for n in names:
            b=armature.pose.bones[n];p=bones[n][0]
            # Read evaluated keys in the local frames of the original GLB.
            rel=(R[p].T if p else gltf)@R[n]@np.array(b.rotation_quaternion.to_matrix())
            q=quat(rel)
            prev=tracks[n,'rotation']
            if prev and q@prev[-1]<0:q=-q
            prev.append(q)
        tracks['hips','translation'].append(R['root'].T@(bones['hips'][1]+R['hips']@np.array(armature.pose.bones['hips'].location)))
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        verts=np.empty(len(P)*3,'f')
        ev.data.vertices.foreach_get('co',verts)
        q=verts.reshape(-1,3)@flip
        diff=max(diff,float(abs(q-skin(f)).max()))
        floor=min(floor,q[:,2].min())
        for (a,b),count in collisions(q).items():cases.setdefault(a+'-'+b,[]).append((float(t),count))
    print(name,len(tm),'floor',round(float(floor),4),'Blender/rig max error',round(diff,7),{k:(len(x),max(z for t,z in x)) for k,x in cases.items()},flush=True)
    Path('tmp/'+name+'.json').write_text(json.dumps(cases))
    assert diff<.0001
    publish(name,tm,tracks)
for name,n in lengths.items():one(name,n)
export()
sc.frame_set(0)

print('actions baked in',time.time()-start,flush=True)
from review import proof
proof(texture)
print('complete in',time.time()-start)
