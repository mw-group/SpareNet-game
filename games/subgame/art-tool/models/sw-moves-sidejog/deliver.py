"""Bake Blender actions, then write those channels onto the original binary asset."""
from stage import *
import bpy, bmesh, types, copy
from mathutils import Matrix, Quaternion, Vector
from mathutils.kdtree import KDTree
import rig, model, animate, review

# refs/publish.py expects two helpers from the old motion production directory.
# Only its armature builder and GLB writer are used, not its original action list.
sys.modules['sample']=rig
sys.modules['inspectglb']=types.SimpleNamespace(read=read)
import publish

flip=publish.flip
fabric=['cape1','cape2','skirtF','skirtB']
def original_mesh(src,surf,mat):
    ob=model.mesh(src,surf.name)
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free();me.update()
    # Restore the exact published UVs without touching the island layout.
    kd=KDTree(len(me.vertices))
    for p in me.vertices:kd.insert(p.co,p.index)
    kd.balance()
    lut=[]
    for p in surf.P:
        _,i,error=kd.find(Vector(flip@p))
        assert error<2e-6,(surf.name,error)
        lut.append(i)
    F=np.asarray(lut)[surf.F]
    assert len(set(lut))==len(me.vertices) and len(F)==len(me.polygons)
    face_uv={tuple(sorted(int(i) for i in tri)):dict(zip(tri,uv)) for tri,uv in zip(F,surf.U[surf.F])}
    for p in me.polygons:
        uvs=face_uv[tuple(sorted(p.vertices))]
        for i,j in zip(p.loop_indices,p.vertices):me.uv_layers[0].data[i].uv=uvs[j]
    me.materials.append(mat)
    return ob

def build_rest():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs=bpy.context.preferences.filepaths
    prefs.save_version=0
    if hasattr(prefs,'file_preview_type'):
        prefs.file_preview_type='NONE'
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    with open('tmp/field.jpg','wb') as fp:fp.write(base.texture())
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
    tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    objects=[original_mesh(model.build(),body,mat),original_mesh(model.steel(),sword,mat)]
    # align_roll expects a vector in the local YZ plane, pointing towards local Z.
    # For the four cloth links the unrolled Blender X axis stays at world +X.
    for n in fabric:
        parent,h,t=bones[n]
        rest[n]=(h,axes(t-h,np.cross(-X,t-h)))
    arm=publish.skeleton(objects)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n in fabric:
        b=arm.data.edit_bones[n]
        assert abs(b.roll)<.00001, (n,b.roll)
        b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.frame_end=18
    bpy.context.scene.view_settings.view_transform='Standard'
    return arm

def times():
    # Sample at 30 fps, with 1/5-frame keys through the arcs, 1/10 on the
    # ground, and finer keys for touch, release and matched seam derivatives.
    a=np.r_[np.arange(0,9,.2),np.arange(0,5.41,.1),np.arange(0,.51,.05),
            np.arange(4.7,5.61,.05),np.arange(8.5,9,.05)]
    return np.unique(np.round(np.r_[a,a+9,18],6))

class Writer:
    def __init__(self):
        # Only the geometry, skin and JPEG prefix is retained. All old animation
        # accessors and byte ranges are removed, including the old 'ready'.
        g=self.g=copy.deepcopy(base.g)
        end=g['accessors'][min(s['input'] for a in g['animations'] for s in a['samplers'])]['bufferView']
        self.buf=bytearray(base.bin[:g['bufferViews'][end]['byteOffset']])
        g['bufferViews']=g['bufferViews'][:end]
        g['accessors']=[x for x in g['accessors'] if x['bufferView']<end]
        g['animations']=[]
        self.nodes=g['nodes']
        self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.cache={}
        # The game file already contains the rest nodes of the four sockets,
        # with identical joint order and identical original inverse binds.
        for n in fabric:
            i=hero.ids[n]
            assert i==len(self.nodes)
            self.ids[n]=i
            self.nodes.append(copy.deepcopy(hero.nodes[i]))
        for n in ['chest','hips']:
            self.nodes[self.ids[n]]['children']=hero.nodes[self.ids[n]]['children'].copy()
        skin=g['skins'][0]
        assert skin['joints']==hero.joints[:-4]
        skin['joints']=hero.joints.copy()
        # Enlarge the inverse bind view in place, adjusting subsequent offsets.
        i=skin['inverseBindMatrices'];acc=g['accessors'][i]
        view=g['bufferViews'][acc['bufferView']]
        start=view['byteOffset']+view['byteLength']
        add=np.array([hero.bind[j].T for j in hero.joints[-4:]],dtype='<f4').tobytes()
        self.buf[start:start]=add
        acc['count']+=4;view['byteLength']+=len(add)
        for b in g['bufferViews']:
            if b.get('byteOffset',0)>=start:b['byteOffset']+=len(add)
    def accessor(self,array,kind):
        x=np.asarray(array,dtype='<f4')
        data=x.tobytes()
        if (kind,data) in self.cache:return self.cache[kind,data]
        self.buf+=b'\0'*(-len(self.buf)%4)
        g=self.g
        a=dict(bufferView=len(g['bufferViews']),type=kind,count=len(x),componentType=5126)
        if kind=='SCALAR':a.update(min=[float(x.min())],max=[float(x.max())])
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(data)))
        self.buf+=data
        g['accessors'].append(a)
        j=len(g['accessors'])-1
        self.cache[kind,data]=j
        return j
    def channel(self,action,n,path,ts,values):
        kind='VEC4' if path=='rotation' else 'VEC3'
        data=np.array(values)
        if np.max(abs(data-data[:1]))<1e-7:
            ts=ts[[0,-1]];data=np.tile(data[0],(2,1))
        action['channels'].append(dict(sampler=len(action['samplers']),target=dict(node=self.ids[n],path=path)))
        action['samplers'].append(dict(input=self.accessor(ts/30,'SCALAR'),output=self.accessor(data,kind),interpolation='LINEAR'))
    def save(self):
        publish.pack(self.g,self.buf,output)

def bake(arm):
    wr=Writer()
    ts=times()
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    def add_fcurves(bag,n,path,values):
        values=np.asarray(values)
        for i,v in enumerate(values.T):
            fc=bag.fcurves.new('pose.bones["'+n+'"].'+path,index=i)
            fc.keyframe_points.add(len(ts))
            fc.keyframe_points.foreach_set('co',np.column_stack([ts,v]).astype('f').ravel())
            for key in fc.keyframe_points:key.interpolation='LINEAR'
            fc.update()
    for w in weapons:
        for d in dirs:
            name=w+d
            poses=[animate.pose(w,d,t) for t in ts]
            maxerr=max((err,bone,i) for i,f in enumerate(poses) for bone,err in f.errors.items())
            assert maxerr[0]<1e-5,(name,maxerr)
            a=bpy.data.actions.new(name)
            a.use_fake_user=True
            slot=a.slots.new('OBJECT',arm.name)
            layer=a.layers.new('Baked IK')
            bag=layer.strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
            action=dict(name=name,channels=[],samplers=[])
            wr.g['animations'].append(action)
            for n,(parent,_,_) in bones.items():
                arm.pose.bones[n].rotation_mode='QUATERNION'
                node=wr.nodes[wr.ids[n]]
                x,y,z,w0=node.get('rotation',[0,0,0,1])
                basis=Quaternion((w0,x,y,z)).normalized()
                quats=[]
                for f in poses:
                    rel=f.rot(parent).T@f.rot(n) if parent else I
                    q=Matrix(R[n].T@flip@rel@flip@R[n]).to_quaternion().normalized()
                    if quats and q.dot(quats[-1])<0:q.negate()
                    quats.append(q)
                # Symmetric tangent in quaternion space, as in refs/publish.py.
                q=quats[0];quats[-1]=q.copy()
                step=q.rotation_difference(quats[1]).slerp(quats[-2].rotation_difference(q),.5)
                quats[1]=q@step;quats[-2]=q@step.inverted()
                add_fcurves(bag,n,'rotation_quaternion',[tuple(q) for q in quats])
                rots=[(r.x,r.y,r.z,r.w) for r in ((basis@q).normalized() for q in quats)]
                wr.channel(action,n,'rotation',ts,rots)
                if n=='hips':
                    locs=[R[n].T@flip@(p.pos(n)-rest[n][0]) for p in poses]
                    delta=(locs[1]-locs[-2])*.5
                    locs[1]=locs[0]+delta;locs[-2]=locs[0]-delta
                    add_fcurves(bag,n,'location',locs)
                    t0=Vector(node.get('translation',(0,0,0)))
                    wr.channel(action,n,'translation',ts,[tuple(t0+basis@Vector(l)) for l in locs])
            print('Baked',name,'keys',len(ts),flush=True)
    arm.animation_data.action=bpy.data.actions['jogL']
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    wr.save()
    gl=ClipFile(output)
    for w in weapons:
        for d in dirs:
            err=max((norm(f.pos(n)-p.pos(n)),n,t) for t in (0,1,5,11.2,16.2)
                for f,p in [(gl.pose(w+d,t),animate.pose(w,d,t))] for n in bones)
            print('FK error',w+d,err)
            assert err[0]<.000025

def build(args):
    if not args or 'bake' in args:
        bake(build_rest())
    gl=ClipFile(output)
    if not args or 'camera' in args:review.in_game(gl)
    if not args or 'final' in args:
        review.strips('tmp/final',lambda w,d,t:gl.pose(w+d,t))
    if not args or 'sheet' in args:
        review.sheet(gl)
    if not args or 'check' in args:
        import checks
        checks.report(gl)
