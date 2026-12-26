"""Rebuild with node blender.mjs make.py in the project directory."""
import bpy,os,sys,json,struct
from mathutils import Quaternion,Matrix,Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
BASE=os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE);sys.path.insert(0,BASE)
from atlas import *
from controls import *
flip=np.diag([-1.,-1.,1.])
path=lambda p:os.path.abspath(p)
def material(tex):
    image=bpy.data.images.new('Charcoal',width=1024,height=1024,alpha=False)
    rgba=np.ones((1024,1024,4),dtype='f');rgba[:,:,:3]=tex[::-1,:,None]/255
    image.pixels.foreach_set(rgba.ravel());image.update()
    image.filepath_raw=path('tmp/Charcoal.jpg');image.file_format='JPEG';image.save(quality=98)
    im=bpy.data.images.load(image.filepath_raw)
    mat=bpy.data.materials.new('Foundry_ink')
    mat.use_nodes=True;mat.use_backface_culling=True
    nodes=mat.node_tree.nodes
    t=nodes.new('ShaderNodeTexImage');t.image=im;t.location=(-510,305)
    mat.node_tree.links.new(t.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=t
    return mat
def build_mesh(m,mat,rig):
    data=bpy.data.meshes.new(m.name)
    data.from_pydata(m.P@flip,[],m.F.tolist())
    data.materials.append(mat)
    for i,f in enumerate(data.polygons):
        f.use_smooth=m.name=='body' and i<m.shells[0]
    uv=data.uv_layers.new(name='Wash')
    uv.data.foreach_set('uv',((m.UV/1024)*[1,-1]+[0,1]).astype('f').ravel())
    data.update()
    ob=bpy.data.objects.new(m.name,data)
    bpy.context.collection.objects.link(ob)
    for j,n in enumerate(names):
        group=ob.vertex_groups.new(name=n)
        for i in np.flatnonzero(m.W[:,j]>1.e-7):group.add([int(i)],float(m.W[i,j]),'REPLACE')
    ob.parent=rig
    ob.modifiers.new('Skin','ARMATURE').object=rig
    return ob
def armature():
    arm=bpy.data.objects.new('sw-striker',bpy.data.armatures.new('sw-striker'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b,ref) in bones.items():
        bone=arm.data.edit_bones.new(n);bone.head=flip@a;bone.tail=flip@b
        bone.align_roll(Vector(flip@ref))
        if parent:bone.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm
def pack_glb(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-striker.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(buf),len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def times(name):
    d=clips[name]
    t=list(np.arange(d+1,dtype=float))+[.05,d-.05]
    if name=='trudge':t+=list(np.arange(.5,d,1.))
    if name=='work':t+=list(np.arange(17,46,.25))
    if name=='stands':t+=[19.5,58.5]
    return np.unique(t)
def export(arm):
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=path('tmp/rest.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    raw=Path('tmp/rest.glb').read_bytes()
    end=20+struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:end]);buf=bytearray(raw[end+8:])
    print('exported',[(n['name'],i) for i,n in enumerate(g['nodes'])])
    g['animations']=[]
    mat=g['materials'][0];mat.setdefault('extensions',{})['KHR_materials_unlit']={}
    if 'KHR_materials_unlit' not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append('KHR_materials_unlit')
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    assert g['images'][0]['mimeType']=='image/jpeg' and len(g['images'])==1
    def access(data,kind):
        a=np.asarray(data,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    local={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,d in clips.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        ts=times(name);ps=[pose(name,t) for t in ts]
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(ts/30,'SCALAR')
        def track(n,prop,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=prop)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,*_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            translations=[];rotations=[]
            for p in ps:
                p0,r0=p[parent] if parent else (O,I)
                xy,rot=p[n];delta=r0.T@(xy-p0)-(origin(n)-(origin(parent) if parent else O))
                loc=local[n].T@flip@delta
                q=Matrix(local[n].T@flip@r0.T@rot@flip@local[n]).to_quaternion() if parent else Quaternion()
                if rotations and q.dot(rotations[-1])<0:q.negate()
                translations.append(loc);rotations.append(q)
            # Same in and out angular velocity at the loop boundary.
            right=rotations[0].rotation_difference(rotations[1]);left=rotations[-2].rotation_difference(rotations[-1])
            v0=right.slerp(left,.5)
            rotations[1]=rotations[0]@v0;rotations[-2]=rotations[-1]@v0.inverted()
            dv=(translations[1]-translations[-2])*.5
            translations[1]=translations[0]+dv;translations[-2]=translations[-1]-dv
            rq=[];lq=[]
            for t,q,loc in zip(ts,rotations,translations):
                pb.rotation_quaternion=q;pb.location=loc
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                pb.keyframe_insert('location',frame=float(t),group=n)
                a=basis@q;rq.append([a.x,a.y,a.z,a.w])
                lq.append(Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
            track(n,'rotation',rq);track(n,'translation',lq)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,action.frame_range[:],len(ts),'farthest target error',max(max(p.errors.values()) for p in ps))
        arm.animation_data.action=None
    pack_glb(g,buf)
    arm.animation_data.action=bpy.data.actions['stands']
    bpy.context.scene.frame_set(0);bpy.context.view_layer.update()
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
        bpy.ops.wm.save_as_mainfile(filepath=path('tmp/striker.blend'))
def audit(ms):
    for m in ms:
        near=[]
        tree=BVHTree.FromPolygons(m.P.tolist(),m.F.tolist(),all_triangles=True)
        for i,p in enumerate(m.P):
            for _,n,j,d in tree.find_nearest_range(p,.006):
                if i not in m.F[j] and n.dot(Vector(m.N[i]))>.65:near.append((i,j,round(d,5),m.tags[j],p.round(3).tolist()))
        print(m.name,'near',len(near),near[:9])
        print('crossings',[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.F[i])&set(m.F[j])][:12])
        # Coplanar shared-edge UV folds can escape a BVH overlap test.
        A,B,C=m.UV.transpose(1,0,2)
        det=np.linalg.det(np.stack([B-A,C-A],axis=1))
        assert np.min(abs(det))>1.e-5
        for key in m.sizes:
            assert np.ptp(np.sign(det[m.tags==key]))==0,("UV fold",key)
        u=m.UV.reshape(-1,2)
        tr=BVHTree.FromPolygons(np.c_[u,np.zeros(len(u))].tolist(),np.arange(len(u)).reshape(-1,3).tolist(),all_triangles=True)
        print('uv crossings',[(i,j) for i,j in tr.overlap(tr) if i<j and not set(m.F[i])&set(m.F[j])][:10])
    m,h=ms
    for j,p in enumerate(tests()):
        P,Q=[deform(o,p) for o in ms]
        a=BVHTree.FromPolygons(P.tolist(),m.F.tolist(),all_triangles=True)
        b=BVHTree.FromPolygons(Q.tolist(),h.F.tolist(),all_triangles=True)
        inter=[(i,jj) for i,jj in a.overlap(a) if i<jj and not set(m.F[i])&set(m.F[jj])]
        print('Test',j,'ground',P[:,2].min(),'crossings',inter[:5],'hammer',len(a.overlap(b)) if j in (0,2) else 'off')
    for clip,d in clips.items():
        coll=Counter();inter=Counter()
        for t in times(clip):
            p=pose(clip,t);P,Q=[deform(m,p) for m in ms]
            a=BVHTree.FromPolygons(P.tolist(),m.F.tolist(),all_triangles=True)
            b=BVHTree.FromPolygons(Q.tolist(),h.F.tolist(),all_triangles=True)
            coll.update((str(m.tags[i]),str(h.tags[j])) for i,j in a.overlap(b))
            inter.update(tuple(sorted([str(m.tags[i]),str(m.tags[j])])) for i,j in a.overlap(a) if i<j and not set(m.F[i])&set(m.F[j]))
        print(clip,'hammer',coll,'body',inter)
def main():
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=78
    ms=[body(),hammer()]
    assert len(ms[0].shells)==1 and len(ms[1].F)<=260 and sum(len(m.F) for m in ms)<=3200
    assert all(np.max(np.count_nonzero(m.W,axis=1))<=4 for m in ms)
    tex=bake(ms);mat=material(tex)
    rig=armature();objs=[build_mesh(m,mat,rig) for m in ms]
    audit(ms);export(rig)
    for m,ob in zip(ms,objs):
        ob=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        real=np.array([v.co[:] for v in ob.data.vertices])@flip
        print('Blender pose residual',m.name,np.max(abs(real-deform(m,stands(0)))))
    from proofs import proofs
    proofs(ms,mat,tex)
if __name__=='__main__':main()
