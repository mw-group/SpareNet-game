"""Rebuild with node blender.mjs make.py. Body and bind data preserved byte for byte."""
import os,sys,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from roll import *
import model
# Only the lossless GLB packing part of the original exporter is needed.
sys.modules['sample']=sys.modules['roll']
sys.modules['inspectglb']=sys.modules['field']
from publish import pack
flip=np.diag([-1.,-1.,1.])
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=19
template=guards['great']
P,W,F,U=template.meshes[0]
g,buf=read('refs/sw-moves-great.glb')
del g['accessors'][7:],g['bufferViews'][8:]
g['animations']=[]
for n in cloth:g['nodes'][template.ids[n]]['extras']={'length':float(norm(bones[n][2]-bones[n][1]))}
buf=bytearray(buf[:g['bufferViews'][7]['byteOffset']+g['bufferViews'][7]['byteLength']])
def build():
    # Compare the procedural control mesh with the actual UV-split delivery surface
    ob=model.mesh(model.build(),'body')
    v=np.array([a.co[:] for a in ob.data.vertices])@flip
    def signature(p):return {tuple(x) for x in np.rint(p*1.e5).astype(int)}
    print('body source',len(v),'matched',len(signature(v)&signature(P)),'of',len(signature(P)))
    assert signature(v)==signature(P)
    # Transfer exact triangulation and atlas from the approved asset
    me=bpy.data.meshes.new('body.exact')
    unique,ids,inv=np.unique(P,axis=0,return_inverse=True,return_index=True)
    me.from_pydata((unique@flip).tolist(),[],inv.ravel()[F].tolist());me.update()
    uv=me.uv_layers.new()
    uv.data.foreach_set('uv',np.array(U[F]*[1,-1]+[0,1],dtype='f').ravel())
    for p in me.polygons:p.use_smooth=True
    ob.data=me
    for k in bones:
        if ob.vertex_groups.get(k) is None:ob.vertex_groups.new(name=k)
    for i,j in enumerate(ids):
        for idx in np.where(W[j]>1e-8)[0]:ob.vertex_groups[list(bones)[idx]].add([i],W[j,idx],'REPLACE')
    with open('tmp/field.jpg','wb') as fp:fp.write(template.view(6))
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/field.jpg'));tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        e=arm.data.edit_bones.new(n);e.head=flip@a;e.tail=flip@b
        if n not in cloth:e.align_roll(Vector(flip@rest[n][1][:,1]))
        if parent:e.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm
    ob.modifiers.new('sw-human','ARMATURE').object=arm
    arm.animation_data_create()
    bpy.context.view_layer.update()
    for n,b in arm.data.bones.items():
        assert np.max(abs(np.array(b.matrix_local.to_3x3())-flip@template.base[n]))<.0001,n
    return arm
def access(values,kind):
    arr=np.array(values,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
    buf.extend(arr.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(arr),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(arr.min())],max=[float(arr.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def action(arm,n):
    label=n+'-roll'
    times=np.unique(np.round(np.r_[np.arange(0,18.6,.125),np.arange(0,2.45,.03125 if n=='great' else .0625),np.arange(12.6,16.6,.0625),.63,2.4,2.65,12.6,13.2,13.69,14.05,14.53,15.35,16.85,18.6],5))
    frames=[pose(n,t) for t in times]
    ref=guards[n].sample(n+'-ready',0)
    clip=dict(name=label,channels=[],samplers=[])
    g['animations'].append(clip)
    timeline=access(times/30,'SCALAR')
    def channel(k,path,values):
        clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=template.ids[k],path=path)))
        clip['samplers'].append(dict(input=timeline,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    act=bpy.data.actions.new(label);act.use_fake_user=True;arm.animation_data.action=act
    for k,(par,_,_) in bones.items():
        pb=arm.pose.bones[k];pb.rotation_mode='QUATERNION'
        node=template.nodes[template.ids[k]]
        base=template.base[k]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        qrest=Quaternion((w,x,y,z))
        rots=[];locs=[]
        for i,(t,f) in enumerate(zip(times,frames)):
            q=Matrix(base.T@local(f,k)@base).to_quaternion().normalized()
            value=qrest@q
            if k=='root' or i in [0,len(frames)-1]:
                x,y,z,w=ref.get((k,'rotation'),node.get('rotation',[0,0,0,1]))
                value=Quaternion((w,x,y,z))
            if rots and value.dot(prev)<0:value.negate()
            prev=value
            pb.rotation_quaternion=qrest.inverted()@value
            pb.keyframe_insert('rotation_quaternion',frame=float(t),group=k)
            rots.append([value.x,value.y,value.z,value.w])
            if k=='hips':
                loc=Vector(base.T@(f.pos(k)-rest[k][0]))
                pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=k)
                locs.append(ref[k,'translation'] if i in [0,len(frames)-1] else Vector(node['translation'])+qrest@loc)
            elif k=='cape1':
                delta=f.pos(k)-f.pos(par)-f.rot(par)@(rest[k][0]-rest[par][0]) if i not in (0,len(frames)-1) else O
                loc=Vector(base.T@f.rot(par).T@delta)
                pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=k)
                locs.append(Vector(node['translation'])+qrest@loc)
        channel(k,'rotation',rots)
        if locs:channel(k,'translation',locs)
        if k=='root':channel(k,'translation',np.zeros((len(times),3)))
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print(label,act.frame_range[:],len(times),'keys per track')
    arm.animation_data.action=None
def audit():
    asset=File(output)
    labels=np.array(list(bones))[W[F].mean(1).argmax(1)]
    for n in names:
        clip=n+'-roll';ts=asset.clips[clip][0]
        T,_,H,_=tools[n].meshes[0]
        prop=BVHTree.FromPolygons(T.tolist(),H.tolist(),all_triangles=True)
        trouble={};floor=2
        for t in np.unique(np.round(np.r_[ts,(ts[1:]+ts[:-1])/2,np.arange(0,18.6,.05)],6)):
            f=asset.pose(clip,t)
            B=f.globalR['gripR'];G=f.pos('gripR')
            p=asset.points(f)
            floor=min(floor,p[:,2].min(),(T@B.T+G)[:,2].min())
            b=BVHTree.FromPolygons(((p-G)@B).tolist(),F.tolist(),all_triangles=True)
            for i,j in prop.overlap(b):
                k=str(labels[j])
                if k.startswith(('hand','fingers')):
                    if n!='great' or T[H[i],1].min()<.103:continue
                trouble.setdefault(k,set()).add(round(float(t),3))
        print(n,'min',floor,'unexpected weapon contacts', {k:sorted(val) for k,val in trouble.items()})
        assert not trouble and floor>-.010
arm=build()
for n in names:action(arm,n)
pack(g,buf,output)
scene.frame_set(0)
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/rolls.blend'))
audit()
# Rasterise the finished GLB with the local CPU player, no preview objects in the file
if os.path.isfile('/opt/homebrew/bin/python3'):
    subprocess.run(['/opt/homebrew/bin/python3','proof.py'],check=True)
