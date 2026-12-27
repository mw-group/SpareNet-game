"""Build with node blender.mjs make.py and then run python3 sheet.py."""
import os,sys
sys.path.insert(0,os.getcwd())
import bpy,bmesh,json,struct
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from form import *
path=os.path.abspath
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.context.preferences.filepaths.save_version=0
scene.frame_start=0;scene.frame_end=108
m=model()
me=bpy.data.meshes.new('body');ob=bpy.data.objects.new('body',me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True)
me.from_pydata(m.p.tolist(),[],m.f)
for n in parents:ob.vertex_groups.new(name=n)
for i,w in enumerate(m.w):
    for n,x in w.items():
        if x>1e-7:ob.vertex_groups[n].add([i],float(x),'REPLACE')
me.attributes.new('part','INT','FACE').data.foreach_set('value',np.arange(len(m.f),dtype='i'))
bm=bmesh.new()
bm.from_mesh(me)
for e in bm.edges:e.seam=tuple(sorted(v.index for v in e.verts)) in m.seams
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
print('nonmanifold',sum(not e.is_manifold for e in bm.edges))
bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='FIXED')
bm.to_mesh(me);bm.free();me.update()
for p in me.polygons:p.use_smooth=True
me.uv_layers.new()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.003)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(rotate=True,margin_method='ADD',margin=.0047,shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
F=np.array([p.vertices[:] for p in me.polygons],np.int32)
P=np.array([p.co[:] for p in me.vertices])
N=np.array([p.normal[:] for p in me.vertices])
G=np.array([m.group[a.value] for a in me.attributes['part'].data])
UV=np.array([u.uv[:] for u in me.uv_layers.active.data]).reshape(-1,3,2)
W=np.array([[w.get(n,0) for n in parents] for w in m.w])
def inspect():
    bt=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    tight=[]
    for j,p in enumerate(P):
        for q,n,i,d in bt.find_nearest_range(p,.006):
            if j not in F[i] and n.dot(Vector(N[j]))>.65 and not np.any(np.isin(F[i],F[(F==j).any(1)])):tight.append((j,i,d))
    print('near',len(tight),tight[:6])
    uv=BVHTree.FromPolygons([(u,v,0) for u,v in UV.reshape(-1,2)],np.arange(F.size).reshape(-1,3).tolist(),all_triangles=True)
    for n,tree in [('mesh',bt),('uv',uv)]:
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
        print(n,len(hits),Counter((str(G[i]),str(G[j])) for i,j in hits),hits[:12])
    a,b,c=UV.transpose(1,0,2)
    q=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]
    print('atlas coverage',abs(q).sum()/2,'inverted',len(q[q<0]),Counter(G[q<0].tolist()),'min area',abs(q).min()*524288)
inspect()
np.savez('tmp/unwrap.npz',F=F,P=P,N=N,G=G,UV=UV,ST=m.st,W=W)
from ink import paint
atlas=paint(F,P,N,G,UV,m.st)
image=bpy.data.images.new('Flax',width=1024,height=1024,alpha=False)
pixels=np.ones((1024,1024,4),'f');pixels[:,:,:3]=atlas[:,:,None]/255
image.pixels.foreach_set(pixels.ravel())
image.filepath_raw=path('tmp/Flax.jpg');image.file_format='JPEG'
image.save(quality=98)
image.pack()
mat=bpy.data.materials.new('Flax')
mat.use_nodes=True
nd=mat.node_tree.nodes
tx=nd.new('ShaderNodeTexImage');tx.image=image
bs=nd.get('Principled BSDF')
bs.inputs['Roughness'].default_value=1
mat.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
ob.data.materials.append(mat)
bpy.ops.object.select_all(action='DESELECT')
arm=bpy.data.objects.new('sw-inverted',bpy.data.armatures.new('sw-inverted'))
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,parent in parents.items():
    b=arm.data.edit_bones.new(n)
    start=bind.p[n]
    children=[k for k,p in parents.items() if p==n]
    end=bind.p[children[0]] if children else start+bind.r[n]@X*.126
    if n=='root':end=-Y*.135
    if n=='head':end=bind.pt('head',0,0,.201)
    if n.startswith('gown'):end=start+Y*.39+Z*(.154 if n=='gownF' else .102)
    if n.startswith('hair'):end=start+V(.04,-.17,.09) if n=='hair1' else start+V(.45,-.3,.112)
    b.head=start;b.tail=end;b.align_roll(Vector(Z if abs(unit(end-start)@Z)<.95 else Y))
    if parent:b.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=arm
ob.modifiers.new('sw-inverted','ARMATURE').object=arm
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=path('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
data=open('tmp/base.glb','rb').read()
jlen=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+jlen]);buf=bytearray(data[28+jlen:])
ids={n['name']:i for i,n in enumerate(g['nodes'])}
print(ids)
g['animations']=[]
def access(v,key):
    v=np.asarray(v,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
    buf.extend(v.tobytes())
    a=dict(bufferView=len(g['bufferViews'])-1,type=key,count=len(v),componentType=5126)
    if key=='SCALAR':a.update(min=[float(v.min())],max=[float(v.max())])
    g['accessors'].append(a)
    return len(g['accessors'])-1
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
arm.animation_data_create()
for clip,end in lengths.items():
    act=bpy.data.actions.new(clip);act.use_fake_user=True
    arm.animation_data.action=act
    times=np.arange(0,end+.1,.5 if clip=='crawls' else 1.)
    times=np.r_[0,.05,times[1:-1],end-.05,end]
    frames=[pose(clip,t) for t in times]
    anim=dict(name=clip,channels=[],samplers=[])
    g['animations'].append(anim)
    source=access(times/30,'SCALAR')
    def channel(n,typ,values):
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=typ)))
        anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if typ=='rotation' else 'VEC3'),interpolation='LINEAR'))
    for n,parent in parents.items():
        pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[n]]
        x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z))
        qprev=None;qq=[];ll=[]
        for i,(t,f) in enumerate(zip(times,frames)):
            A=f.r[n]@bind.r[n].T
            B=f.r[parent]@bind.r[parent].T if parent else I
            q=Matrix(R[n].T@B.T@A@R[n]).to_quaternion()
            if qprev and q.dot(qprev)<0:q.negate()
            qprev=q;qq.append(q)
            d=R[n].T@(B.T@(f.p[n]-f.p[parent])-(bind.p[n]-bind.p[parent])) if parent else O
            ll.append(Vector(d))
        tangent=qq[0].rotation_difference(qq[1]).slerp(qq[-2].rotation_difference(qq[-1]),.5)
        qq[1]=qq[0]@tangent;qq[-2]=qq[-1]@tangent.inverted()
        delta=(ll[1]-ll[-2])*.5
        ll[1]=ll[0]+delta;ll[-2]=ll[0]-delta
        rots=[];locs=[]
        for t,q,loc in zip(times,qq,ll):
            pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            qr=basis@q
            rots.append([qr.x,qr.y,qr.z,qr.w])
            if n in ('hips','hair1','hair2','gownF','gownB'):
                pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                locs.append(Vector(node.get('translation',(0,0,0)))+basis@loc)
        channel(n,'rotation',rots)
        if locs:channel(n,'translation',locs)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print('Baked',act.name,act.frame_range[:])
    arm.animation_data.action=None
g['buffers'][0]['byteLength']=len(buf)
s=json.dumps(g,separators=(',',':')).encode()
s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
with open('out/sw-inverted.glb','wb') as fp:
    fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
arm.animation_data.action=bpy.data.actions['clings']
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=path('tmp/inverted.blend'))
# Flat review in Blender. The full sheet rasterises the final GLB in sheet.py
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
bpy.context.collection.objects.link(cam)
cam.data.type='ORTHO';cam.data.ortho_scale=2.74
scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=760;scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_specular_highlight=False
scene.display.shading.show_object_outline=False
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=True
arm.hide_render=True
for i,dir in enumerate([-Z,unit(-Z-Y*.75+X*.8),unit(X-Y*.3-Z*.4),Z]):
    cam.location=dir*4
    up=unit(np.cross(dir,np.cross(-Y,dir)))
    cam.rotation_euler=Matrix(np.array([np.cross(up,dir),up,dir]).T).to_euler()
    scene.render.filepath=path('tmp/work%d.png'%i)
    bpy.ops.render.render(write_still=True)
print('Complete.')
