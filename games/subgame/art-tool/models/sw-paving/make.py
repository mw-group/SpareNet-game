"""Run using node blender.mjs make.py. One Blender session from the two paintings to the baked game model."""
import os,sys,json,struct
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from motion import *
from paint import atlas
from transition import rise
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=90
sc.view_settings.view_transform='Standard'
flip=np.diag([1.,-1.,1.])
def B(p):return flip@p*.001
def readink(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'))
    a=np.empty(im.size[0]*im.size[1]*4,np.float32)
    im.pixels.foreach_get(a)
    lin=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    return (lin@V(.299,.587,.114))*255

def material(meshes):
    tex=atlas([readink(n) for n in ('concept','portrait')],meshes)
    im=bpy.data.images.new('paving',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    pixels=np.ones((1024,1024,4),'f')
    pixels[:,:,:3]=(tex[::-1,:,None]/255)
    # Non-float image pixels use sRGB byte values
    im.pixels.foreach_set(pixels.ravel())
    im.update()
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=97
    path=os.path.abspath('tmp/paving.jpg')
    im.save_render(path)
    jpg=bpy.data.images.load(path)
    mat=bpy.data.materials.new('Pumice')
    mat.use_nodes=True
    nt=mat.node_tree
    node=nt.nodes.new('ShaderNodeTexImage')
    node.image=jpg
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    nt.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=1.
    return mat

def object3d(m,name,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata((m.v@flip*.001).tolist(),[],m.f.tolist())
    mesh.update()
    mesh.materials.append(mat)
    uv=mesh.uv_layers.new(name='Ink')
    tex=(m.uv/1024)*V(1,-1)+V(0,1)
    uv.data.foreach_set('uv',np.ascontiguousarray(tex,dtype=np.float32).ravel())
    for f in mesh.polygons:f.use_smooth=True
    ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob)
    return ob
def armature(objects,meshes):
    arm=bpy.data.objects.new('sw-paving',bpy.data.armatures.new('sw-paving'))
    sc.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=B(a);bone.tail=B(b)
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob,m in zip(objects,meshes):
        ob.parent=arm
        for n in bones:
            if any(n in w for w in m.w):
                group=ob.vertex_groups.new(name=n)
                for i,w in enumerate(m.w):
                    if n in w:group.add([i],float(w[n]),'REPLACE')
        ob.modifiers.new('sw-paving','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def load(path):
    data=open(path,'rb').read()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),bytearray(data[28+n:])
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=bytes(-len(buf)%4)
    with open(path,'wb') as fp:fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def checks(meshes,clips):
    b,r=meshes
    for m in meshes:
        tree=BVHTree.FromPolygons(m.v.tolist(),m.f.tolist(),all_triangles=True)
        pts=np.concatenate((m.uv.reshape(-1,2),np.zeros((len(m.f)*3,1))),axis=1)
        uvt=BVHTree.FromPolygons(pts.tolist(),np.arange(len(pts)).reshape(-1,3).tolist(),all_triangles=True)
        for t in (tree,uvt):
            hits=[(i,j) for i,j in t.overlap(t) if i<j and not set(m.f[i])&set(m.f[j])]
            print('geometry' if t==tree else 'UV',len(m.f),'crossings',len(hits),hits[:6])
        print('weights',max(map(len,m.w)),max(abs(1-sum(w.values())) for w in m.w))
    for n,poses in clips.items():
        hits=[];blk=[]
        for i,p in enumerate(poses):
            M=BVHTree.FromPolygons(p.skin(b).tolist(),b.f.tolist(),all_triangles=True)
            R=BVHTree.FromPolygons(p.skin(r).tolist(),r.f.tolist(),all_triangles=True)
            count=sum(1 for a,c in M.overlap(M) if a<c and not set(b.f[a])&set(b.f[c]))
            if count:hits.append((i,count))
            if M.overlap(R):blk.append(i)
        print(n,'samples',len(poses),'folds',len(hits),hits[:10],'hits on slab',len(blk),blk[:8])
def publish(arm,times,clips):
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=97,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=load('tmp/bind.glb')
    print('skin',[(m['name'],len(m['primitives'])) for m in g['meshes']],g['images'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['materials'][0]['doubleSided']=False
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    g['animations']=[]
    ids={node['name']:i for i,node in enumerate(g['nodes']) if 'mesh' not in node}
    def access(values,kind):
        arr=np.ascontiguousarray(values,dtype='<f4')
        buf.extend(bytes(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,count=len(arr),componentType=5126,type=kind)
        if kind=='SCALAR':a.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name in lengths:
        frames=times[name];poses=clips[name]
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        tm=access(frames/30,'SCALAR')
        def channel(n,path,samples):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=tm,output=access(samples,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(par,a,b) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            def local(p):
                if not par:return Quaternion(),Vector((0,0,0))
                q=Matrix(R[n].T@flip@p.r[par].T@p.r[n]@flip@R[n]).to_quaternion()
                dp=p.r[par].T@(p.p[n]-p.p[par])-(a-rest(par))
                loc=Vector(R[n].T@B(dp))
                return q,loc
            rot=[];tr=[];last=None
            q0,l0=local(poses[0]);q1,l1=local(poses[1]);q2,l2=local(poses[-2])
            tan=q0.rotation_difference(q1).slerp(q2.rotation_difference(q0),.5)
            for i,(frame,p) in enumerate(zip(frames,poses)):
                q,loc=local(p)
                if i in (1,len(poses)-2):
                    q=q0@(tan if i==1 else tan.inverted())
                    loc=l0+(l1-l2)*(.5 if i==1 else -.5)
                if last is not None and last.dot(q)<0:q.negate()
                last=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(frame),group=n)
                d=basis@q
                rot.append([d.x,d.y,d.z,d.w])
                if n in ('hips','slab'):
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(frame),group=n)
                    tr.append(Vector(node.get('translation',(0,0,0)))+basis@loc)
            channel(n,'rotation',rot)
            if tr:channel(n,'translation',tr)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        arm.animation_data.action=None
        print('bake',name,action.frame_range[:])
    pack(g,buf,'out/sw-paving.glb')
    arm.animation_data.action=bpy.data.actions['stoops'];sc.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/sw-paving.blend'))

def proof(objects,arm,mat,meshes):
    # One orthographic emission contact sheet. Detached posed duplicates for the proofs only.
    arm.hide_render=True
    for o in objects:o.hide_render=True
    nt=mat.node_tree
    node=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    em=nt.nodes.new('ShaderNodeEmission');nt.links.new(node.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
    def tile(p,x,z,angle,elev,size):
        rot=pitch(elev)@yaw(-angle)
        vs=[p.skin(m)@rot.T*.001 for m in meshes]
        cloud=np.vstack(vs);ctr=(cloud.max(0)+cloud.min(0))*.5
        scale=size/max(np.ptp(cloud[:,0]),np.ptp(cloud[:,2]))
        for src,points in zip(objects,vs):
            data=src.data.copy()
            data.vertices.foreach_set('co',np.ascontiguousarray(((points-ctr)*scale+V(x,0,z))@flip,dtype=np.float32).ravel())
            data.update()
            o=bpy.data.objects.new('proof',data);sc.collection.objects.link(o)
    for i,ang in enumerate([0,45,90,135,180,225,270,315]):
        tile(stoops(0),i%4*2+1,9-i//4*2,ang,6,1.87)
    for i,n in enumerate(['lift','slam','turn','knee']):
        tile(testpose(n),1+i*2,5,47,8,1.87)
    for j,(n,fn) in enumerate([('lies',lies),('stoops',stoops),('trudge',trudge)]):
        for k in range(10):tile(fn(k*.1*lengths[n]),.4+k*.8,3.55-j*1.4,[80,25,68][j],9,.79)
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'));sc.collection.objects.link(cam)
    cam.location=(4,-15,5);cam.rotation_euler=(pi/2,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=10;sc.camera=cam
    sc.world=bpy.data.worlds.new('grey');sc.world.color=(.32,.32,.32)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=2;sc.cycles.use_denoising=False
    sc.render.resolution_percentage=100;sc.render.resolution_x=1600;sc.render.resolution_y=2000
    sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.abspath('tmp/emission.png')
    bpy.ops.render.render(write_still=True)
def run():
    meshes=body(),stone()
    mat=material(meshes)
    objects=[object3d(m,n,mat) for m,n in zip(meshes,['body','slab'])]
    arm=armature(objects,meshes)
    times={n:np.unique(np.r_[np.arange(L+1),.1,L-.1]) for n,L in lengths.items()}
    clips={n:[globals()[n](t) for t in ts] for n,ts in times.items()}
    transition=[rise(lies(0),stoops(0),t/9) for t in np.arange(0,9.01,.25)]
    checks(meshes,dict(**clips,rise=transition,stress=[testpose(q) for q in ('lift','slam','turn','knee')]))
    publish(arm,times,clips)
    proof(objects,arm,mat,meshes)
if __name__=='__main__':run()
