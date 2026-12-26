"""Run with node blender.mjs make.py. Builds, bakes, checks, exports and renders."""
import bpy,os,sys,json,struct,traceback
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base);sys.path.insert(0,base)
from theatre import *
from printshop import paint
from proof import render
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
scene.view_settings.view_transform='Standard'
def pigment(m,b):
    A=paint(m,b,2)
    image=bpy.data.images.new('proof',1024,1024,alpha=False)
    image.colorspace_settings.name='Non-Color'
    rgba=np.ones((1024,1024,4),np.float32);rgba[:,:,:3]=A[::-1,:,None]/255.
    image.pixels.foreach_set(rgba.ravel());image.update()
    image.filepath_raw=os.path.abspath('tmp/ink.png')
    image.file_format='PNG';image.save()
    image=bpy.data.images.load(image.filepath_raw)
    mat=bpy.data.materials.new('Ink on rag paper')
    mat.use_nodes=True
    t=mat.node_tree.nodes.new('ShaderNodeTexImage');t.image=image;t.location=(-440,290)
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=1
    mat.node_tree.links.new(t.outputs[0],shader.inputs['Base Color'])
    return mat

def surface(name,P,F,uv,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(P).tolist(),[],np.asarray(F).tolist());mesh.update()
    assert not mesh.validate(verbose=True)
    t=mesh.uv_layers.new(name='UVMap')
    arr=np.asarray(uv,dtype=np.float32).reshape(-1,2)/1024;arr[:,1]=1-arr[:,1]
    t.data.foreach_set('uv',arr.ravel())
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    return obj
def rig(models,mat):
    n='sw-underfloor'
    arm=bpy.data.objects.new(n,bpy.data.armatures.new(n))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(pa,a,b) in bones.items():
        x=arm.data.edit_bones.new(n);x.head=a;x.tail=b
        x.align_roll(Vector(Y if abs(unit(b-a)@Y)<.9 else Z))
        if pa:x.parent=arm.data.edit_bones[pa]
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,m in models.items():
        obj=surface(n,m.V,m.F,m.uv,mat)
        obj.parent=arm;obj.modifiers.new('Skeleton','ARMATURE').object=arm
        groups={name:obj.vertex_groups.new(name=name) for name in bones}
        for i,w in enumerate(m.W):
            for name,v in w.items():groups[name].add([i],v,'REPLACE')
        if n=='body':
            for poly in obj.data.polygons:poly.use_smooth=True
    bpy.context.view_layer.update()
    return arm
def validate(m,b):
    def tree(P,F):return BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    def selfhits(T,F):return [(i,j) for i,j in T.overlap(T) if i<j and not set(F[i]).intersection(F[j])]
    for obj in [m,b]:
        T=tree(obj.V,obj.F)
        print('rest crosses',selfhits(T,obj.F)[:6])
        close=[]
        for i,p in enumerate(obj.V):
            connected=set(obj.F[(obj.F==i).any(1)].flatten())
            for co,n,j,d in T.find_nearest_range(p,.006):
                if not connected.intersection(obj.F[j]):close.append((i,j,d))
        print('proximity',len(close),close[:4])
    U=np.concatenate([m.uv,b.uv]).reshape(-1,2)
    F=np.concatenate([m.F,b.F+len(m.V)])
    T=tree(np.column_stack([U,np.zeros(len(U))]),np.arange(len(U)).reshape(-1,3))
    print('UV crosses',selfhits(T,F)[:8])
    print('bind clearance',tree(m.V,m.F).overlap(tree(b.V,b.F))[:5])
    clips=[('listens',120),('drags',36),('press',0),('prone',0),('warning',0),('grasp',0)]
    for name,last in clips:
        fail=[]
        for t in range(last+1):
            f=pose(name,t);P=f.positions(m);Q=f.positions(b)
            a=tree(P,m.F);bb=tree(Q,b.F)
            hit=a.overlap(bb);h=selfhits(a,m.F)
            if hit or h:fail.append((t,hit[:2],h[:2]))
        print('pose check',name,last+1,'failed',len(fail),fail[:2])
def publish(arm):
    dest=os.path.abspath('tmp/bind.glb')
    bpy.ops.export_scene.gltf(filepath=dest,export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    raw=open(dest,'rb').read();L=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+L]);data=bytearray(raw[28+L:])
    print('base',g['images'],g['materials'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g['materials'][0].pop('doubleSided',None)
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    g['animations']=[]
    nodes={v['name']:i for i,v in enumerate(g['nodes'])}
    print('Nodes',nodes)
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        data.extend(bytes(-len(data)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=v.nbytes))
        data.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for label,end in [('listens',120),('drags',36)]:
        anim=dict(name=label,channels=[],samplers=[]);g['animations'].append(anim)
        action=bpy.data.actions.new(label);action.use_fake_user=True
        arm.animation_data.action=action
        times=np.arange(end+1)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=nodes[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[pose(label,t) for t in times]
        for n,(parent,bind,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][nodes[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            trans=Vector(node.get('translation',[0,0,0]))
            q0=None;locations=[];rotations=[]
            for t,f in enumerate(poses):
                o,r=f.d[n];p,a=f.d.get(parent,(O,I))
                q=Matrix(R[n].T@a.T@r@R[n]).to_quaternion().normalized()
                if q0 and q.dot(q0)<0:q.negate()
                q0=q
                delta=R[n].T@(a.T@(o-p)-bind+(bones[parent][1] if parent else O))
                delta[abs(delta)<1e-7]=0
                pb.location=delta;pb.rotation_quaternion=q
                for prop in ['rotation_quaternion','location']:pb.keyframe_insert(prop,frame=t,group=n)
                u=(basis@q).normalized()
                rotations.append([u.x,u.y,u.z,u.w])
                locations.append(list(trans+basis@Vector(delta)))
            channel(n,'rotation',rotations);channel(n,'translation',locations)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        print(label,action.frame_range[:])
        arm.animation_data.action=None
    g['buffers'][0]['byteLength']=len(data)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);data.extend(bytes(-len(data)%4))
    with open('out/sw-underfloor.glb','wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/sw-underfloor.blend'))
m=build().finalize();b=planks()
print('Budget',len(m.F)+len(b.F))
validate(m,b)
mat=pigment(m,b)
arm=rig({'body':m,'boards':b},mat)
publish(arm)
render(m,b,mat,surface)
# Use the workstation Python for typography and the separate GLB reader.
import subprocess,shutil
py=shutil.which('python3') or '/opt/homebrew/bin/python3'
env=os.environ.copy()
for name in ('PYTHONPATH','PYTHONHOME'):env.pop(name,None)
subprocess.run([py,'-B','finish.py'],env=env,check=True)
