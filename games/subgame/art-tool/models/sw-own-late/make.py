"""Build with node blender.mjs make.py. Optional argument is a review pass number."""
import bpy,sys,os,copy,subprocess,shutil
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
folder=os.path.dirname(os.path.abspath(__file__))
os.chdir(folder);sys.path.insert(0,folder)
from motions import *
import model
flip=np.diag([-1.,-1.,1.])
out='out/sw-own-late.glb'
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stage=next((s for s in args if s.isdigit()),'0')
def skeleton():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob=model.mesh(model.build(),'body')
    # Use the approved triangles, normals, UV splits, weights and paint for the
    # production skin. Check the generated cage matches before using the atlas.
    m=body.meshes[0]; src=m['P']@flip
    assert len(ob.data.polygons)>0
    pts=np.array([v.co[:] for v in ob.data.vertices])
    print('procedural cage',len(pts),'export vertices with UV splits',len(src))
    # Transfer the triangle UVs by position onto the generated welded vertices.
    from mathutils.kdtree import KDTree
    tree=KDTree(len(pts))
    for i,x in enumerate(pts):tree.insert(x,i)
    tree.balance()
    matches=[tree.find(x)for x in src]
    assert max(row[2] for row in matches)<.0001
    ids=np.array([row[1]for row in matches])
    assert len(set(ids))==len(pts)
    old=ob.data
    me=bpy.data.meshes.new('Porcelain')
    me.from_pydata(pts.tolist(),[],ids[m['F']].tolist())
    ob.data=me;bpy.data.meshes.remove(old)
    uv=me.uv_layers.new(name='UVMap')
    U=m['U'][m['F']].reshape(-1,2).copy();U[:,1]=1-U[:,1]
    uv.data.foreach_set('uv',U.astype('f').ravel())
    for p in me.polygons:p.use_smooth=True
    me.normals_split_custom_set((body.arr(1)[m['F']].reshape(-1,3)@C@flip).tolist())
    ob.vertex_groups.clear()
    for i,n in enumerate(body.names):
        group=ob.vertex_groups.new(name=n)
        for j in np.flatnonzero(m['W'][:,i]):group.add([int(ids[j])],m['W'][j,i],'REPLACE')
    with open('tmp/field.jpg','wb') as fp:fp.write(body.tex)
    img=bpy.data.images.load(os.path.abspath('tmp/field.jpg'));img.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(mat)
    # Same edit-bone construction and local pose basis as refs/publish.py.
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name);b.head=flip@head;b.tail=flip@tail
        if name in cloth:b.roll=0
        else:b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
    bpy.context.scene.render.fps=30;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=50
    bpy.context.view_layer.update()
    return arm
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8');s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(arm):
    g=copy.deepcopy(body.g)
    # Trim unused binary blocks as well as the old scene references.
    g['nodes']=copy.deepcopy(maul.nodes);g['nodes'].pop(29)
    g['nodes'][29]['children']=[28,27]
    g['scenes'][0]['nodes']=[29]
    g['skins'][0]['joints']=maul.joints[:28]+[30,31,32,33]
    for node in g['nodes'][:28]+g['nodes'][30:]:
        if 'children'in node:node['children']=[i-1 if i>30 else i for i in node['children']]
    g['meshes']=g['meshes'][:1];g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    g['accessors'][6]['count']=32;g['bufferViews'][7]['byteLength']=2048
    buf=bytearray(body.bin[:g['bufferViews'][7]['byteOffset']]+maul.view(1))
    g['animations']=[]
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    def access(a,kind):
        ar=np.asarray(a,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=ar.nbytes));buf.extend(ar.tobytes())
        sp=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(ar),componentType=5126)
        if kind=='SCALAR':sp.update(min=[float(ar.min())],max=[float(ar.max())])
        g['accessors'].append(sp);return len(g['accessors'])-1
    R={n:flip@np.asarray(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    for n in bones:assert np.max(abs(maul.R[n]-R[n]))<.00015,(n,maul.R[n],R[n])
    arm.animation_data_create()
    for name in spec:
        a=bpy.data.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a
        times,poses=sample(name)
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(times,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        seam=maul.local('maul-ready',0) if name==PUSH else body.local('ready',0)
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for index,(t,f) in enumerate(zip(times,poses)):
                q=Matrix(R[n].T@f.rot(parent).T@f.rot(n)@R[n]).to_quaternion() if parent else Quaternion()
                qnode=basis@q
                exact=index in (0,len(times)-1) and n in seam
                if exact:
                    x,y,z,w=seam[n][1];qnode=Quaternion((w,x,y,z))
                    q=basis.inverted()@qnode
                if qprev and q.dot(qprev)<0:q.negate();qnode.negate()
                qprev=q;pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t*30),group=n)
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if n=='hips':
                    loc=R[n].T@(f.pos(n)-rest[n][0])
                    trans=Vector(node.get('translation',(0,0,0)))+basis@Vector(loc)
                    if exact:trans=Vector(seam[n][0])
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t*30),group=n)
                    locations.append(tuple(trans))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:]);arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions[PUSH]
    bpy.context.scene.frame_set(0);bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,out)
def contacts():
    gl=File(out);m=gl.meshes[0]
    tags=np.array(gl.names)[m['W'][m['F']].mean(1).argmax(1)]
    rows=[]
    for n in spec:
        for t in np.unique(np.round(np.r_[gl.clips[n][0],np.arange(0,spec[n][0],1/180)],6)):
            f=gl.pose(n,t);p=gl.skin(f)
            tree=BVHTree.FromPolygons(p.tolist(),m['F'].tolist(),all_triangles=True)
            issues={}
            for i,j in tree.overlap(tree):
                if j<=i:continue
                a,b=sorted((str(tags[i]),str(tags[j])))
                if a==b:continue
                if any(x.startswith(('hand','fingers','fore'))for x in [a,b]) and not any(a.endswith(k) and b.endswith(k) and a.startswith(('hand','fore','arm','fingers')) and b.startswith(('hand','fore','arm','fingers'))for k in sides):
                    issues[a+'-'+b]=[0.]
            for mm in props[n].meshes:
                V=mm['P']@mount(f).T+f.pos('gripR')
                T=BVHTree.FromPolygons(V.tolist(),mm['F'].tolist(),all_triangles=True)
                for i,j in tree.overlap(T):
                    tag=str(tags[i])
                    if tag in ('handR','fingersR'):continue
                    y=float(np.mean((p[m['F'][i]]-f.pos('gripR'))@mount(f)[:,1]))
                    issues.setdefault(tag,[]).append(y)
            for k in cloth:
                orig=f.pos(k);vec=f.rot(k)@(bones[k][2]-bones[k][1])
                point,normal,i,dist=tree.ray_cast(Vector(orig+unit(vec)*.015),Vector(vec),float(norm(vec)-.015))
                if i is not None:issues[k+'-'+str(tags[i])]=[dist+.015]
            for k,ys in issues.items():rows.append(f'{n} {t:.4f} {k} {min(ys):.3f} {max(ys):.3f}')
    with open('tmp/hits','w')as fp:fp.write('\n'.join(rows))
arm=skeleton();publish(arm);contacts()
# Re-import the actual deliverable into a clean scene as a last integration check.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath(out))
assert len(bpy.data.actions)==3 and len(bpy.data.armatures)==1
print("Re-import scene",[(o.name,o.type) for o in bpy.context.scene.objects])
print("Meshes",[(m.name,m.users,len(m.polygons)) for m in bpy.data.meshes])
print("Re-import bones",list(bpy.data.armatures[0].bones.keys()))
assert set(bones)==set(bpy.data.armatures[0].bones.keys())
# Blender may create a control shape for the armature during import.
armature=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
print('Imported bone shapes',set(p.custom_shape.name for p in armature.pose.bones if p.custom_shape))
skinned=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature()==armature]
assert len(skinned)==1 and len(skinned[0].data.polygons)==3754
assert len(read(out)[0]['meshes'])==1
print('Round-trip actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
print('Export and intersection checks complete')
py=shutil.which('python3')
subprocess.run([py,'review.py',stage],check=True)
