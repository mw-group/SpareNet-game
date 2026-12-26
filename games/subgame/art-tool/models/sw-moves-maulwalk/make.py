"""Run with node blender.mjs make.py. Add 'draft' to skip the final QA and sheet."""
import bpy,sys,os,copy,subprocess,shutil
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Quaternion,Vector,Matrix
from motion import *
import model
flip=np.diag([-1.,-1.,1.])
outpath='out/sw-moves-maulwalk.glb'
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.file_preview_type="NONE"
# The accepted composite maul rig holds the exact atlas, split normals, skin
# and bind bytes, including the four unweighted joints. Keep its static block.
g=copy.deepcopy(maul.g)
first=min(s[key] for a in g['animations'] for s in a['samplers'] for key in ['input','output'])
nv=g['accessors'][first]['bufferView']
buf=bytearray(maul.bin[:g['bufferViews'][nv]['byteOffset']])
del g['accessors'][first:];del g['bufferViews'][nv:];g['animations']=[]
def access(a,kind):
    data=np.asarray(a,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=data.nbytes))
    buf.extend(data.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(data),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(data.min())],max=[float(data.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def pack():
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    buf.extend(b'\0'*(-len(buf)%4))
    with open(outpath,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def skeleton():
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name not in cloth:b.align_roll(Vector(flip@rest[name][1][:,1]))
        else:b.roll=0
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0
    bpy.context.scene.frame_end=120
    bpy.context.view_layer.update()
    return arm
def skins(arm):
    # Rebuild the original body. Retain the reference's triangle splits,
    # exact UV loops and packed weights to avoid any re-unwrap or JPEG loss.
    body=model.mesh(model.build(),'body')
    verts=np.array([q.co[:] for q in body.data.vertices])
    assert set(map(tuple,verts))==set(map(tuple,maul.meshes[0]['P']@flip))
    bpy.data.objects.remove(body,do_unlink=True)
    tool=Scene('refs/sw-maul.glb')
    raw=tool.arr(0)
    # Hang the supplied unscaled tool off gripR's bind frame (+Y up the haft).
    gm=maul.meshes[1]
    P=(np.c_[raw,np.ones(len(raw))]@np.linalg.inv(maul.bind['gripR']).T)[:,:3]@C
    assert np.max(abs(P-gm['P']))<1.e-6
    assert np.allclose(gm['W'][:,list(bones).index('gripR')],1)
    assert np.array_equal(tool.arr(3).ravel(),gm['F'].ravel())
    with open('tmp/atlas.jpg','wb') as fp:fp.write(maul.image)
    tex=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'));tex.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    texnode=nodes.new('ShaderNodeTexImage');texnode.image=tex
    em=nodes.new('ShaderNodeEmission')
    mat.node_tree.links.new(texnode.outputs['Color'],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs['Surface'])
    for k,m in enumerate(maul.meshes):
        name=g['meshes'][k]['name']
        me=bpy.data.meshes.new(name)
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        xyz,indices,rev=np.unique(m['P']@flip,axis=0,return_index=True,return_inverse=True)
        me.from_pydata(xyz.tolist(),[],rev.reshape(-1)[m['F']].tolist());me.update()
        uv=me.uv_layers.new()
        co=m['U'][m['F']].reshape(-1,2);co[:,1]=1-co[:,1]
        uv.data.foreach_set('uv',co.astype('f').ravel())
        ob.data.materials.append(mat)
        for j,n in enumerate(bones):
            group=ob.vertex_groups.new(name=n)
            w=m['W'][indices,j]
            for i in np.where(w>0)[0]:group.add([int(i)],float(w[i]),'REPLACE')
        for p in me.polygons:p.use_smooth=True
        ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
        if k:ob['mass_kg']=25
        print(name,len(xyz),'points',len(me.polygons),'triangles')

def blender_curves(bag,pb,prop,values,times):
    for j,y in enumerate(np.asarray(values).T):
        fc=bag.fcurves.new(pb.path_from_id(prop),index=j,group_name=pb.name)
        keys=fc.keyframe_points
        keys.add(len(times));keys.foreach_set('co',np.stack((times,y),axis=1).astype('f').ravel())
        for k in keys:k.interpolation='LINEAR'
        fc.update()
def bake(arm):
    R={n:flip@np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    for n in bones:assert np.allclose(C@maul.bind[n][:3,:3].T,R[n],atol=1e-5),(n,R[n],C@maul.bind[n][:3,:3].T)
    anchor=maul.clips['maul-light1'][1]
    arm.animation_data_create()
    for label in dur:
        fs,ts=sample(label)
        name='maul-'+label
        a=bpy.data.actions.new(name);a.use_fake_user=True
        slot=a.slots.new('OBJECT',arm.name)
        bag=a.layers.new('Controls').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        taccess=access(ts/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=maul.ids[n],path=path)))
            anim['samplers'].append(dict(input=taccess,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=maul.nodes[n]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            qs=[]
            for j,f in enumerate(fs):
                q=Matrix(R[n].T@f.rot(parent).T@f.rot(n)@R[n]).to_quaternion() if parent else Quaternion()
                if qs and q.dot(qs[-1])<0:q.negate()
                qs.append(q)
            if label!='toss':
                qs[-1]=qs[0]
                # Symmetric one-sided SLERP slopes at the loop seam.
                right=qs[0].rotation_difference(qs[1])
                left=qs[-2].rotation_difference(qs[0])
                tangent=right.slerp(left,.5)
                qs[1]=qs[0]@tangent;qs[-2]=qs[0]@tangent.inverted()
            vals=np.array([list(basis@q) for q in qs])[:,[1,2,3,0]]
            def pin(values,path):
                if label in ['ready','toss']:
                    key=anchor[n,path][0]
                    if path=='rotation' and key@values[1]<0:values*=-1
                    values[0]=values[-1]=key
            pin(vals,'rotation')
            blender_curves(bag,pb,'rotation_quaternion',qs,ts)
            channel(n,'rotation',vals)
            if n=='hips':
                loc=np.array([R[n].T@(f.pos(n)-head) for f in fs])
                if label!='toss':
                    diff=(loc[1]-loc[-2])*.5
                    loc[1]=loc[0]+diff;loc[-2]=loc[0]-diff
                locations=np.array([Vector(node['translation'])+basis@Vector(q) for q in loc])
                pin(locations,'translation')
                blender_curves(bag,pb,'location',loc,ts)
                channel(n,'translation',locations)
        print(name,len(ts),a.frame_range[:])
        if label=='ready':arm.animation_data.action=a
    bpy.context.scene.frame_set(0)
    pack()
    bpy.context.view_layer.objects.active=arm
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'),compress=True)

if "measure" in sys.argv:
    from check import audit
    audit(outpath)
    sys.exit(0)
arm=skeleton()
skins(arm)
bake(arm)
if 'draft' not in sys.argv:
    from check import audit
    audit(outpath)
    python='/opt/homebrew/bin/python3' if os.path.isfile('/opt/homebrew/bin/python3') else shutil.which('python3')
    subprocess.run([python,'film.py','sheet'],check=True)
