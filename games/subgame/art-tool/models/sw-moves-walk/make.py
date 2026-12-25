"""From the project directory run node blender.mjs make.py
Optional stages after -- are bake, check, sheet and review.
"""
import sys,os,json,struct,subprocess,shutil
sys.dont_write_bytecode=True
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path[:0]=[here,here+'/refs']
import bpy,model
from mathutils import Matrix,Vector,Quaternion
from film import Game,C
from steps import *
from tails import drape
from pathlib import Path
flip=np.diag([-1.,-1.,1.])
outfile='out/sw-moves-walk.glb'
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)

def mannequin(src):
    # Build the accepted surfaces and transfer the approved triangle and
    # corner order, UVs and weights. The game file retains the original bytes.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=Path('tmp/field.jpg');path.write_bytes(src.jpeg)
    tex=bpy.data.images.load(str(path.absolute()))
    tex.pack()
    mat=bpy.data.materials.new('Porcelain')
    mat.use_nodes=True
    texnode=mat.node_tree.nodes.new('ShaderNodeTexImage');texnode.image=tex
    mat.node_tree.links.new(texnode.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    objects=[]
    for i,(n,builder) in enumerate([('body',model.build),('sword',model.steel)]):
        P,W,uv,F=src.meshes[i]
        ob=model.mesh(builder(),n)
        me=ob.data
        points=np.array([a.co[:] for a in me.vertices])@flip
        ids=[]
        for x in P:
            diff=np.sum((points-x)**2,axis=1)
            j=diff.argmin()
            assert diff[j]<1.e-10,(n,x,points[j])
            ids.append(j)
        assert len(set(ids))==len(points)
        ids=np.array(ids)
        points[ids]=P
        me.clear_geometry()
        me.from_pydata((points@flip).tolist(),[],ids[F].tolist())
        for joint in src.names:
            if joint not in ob.vertex_groups:ob.vertex_groups.new(name=joint)
        layer=me.uv_layers.new(name='UVMap')
        layer.data.foreach_set('uv',((uv[F]*[1,-1]+[0,1]).astype('f').ravel()))
        for r,j in enumerate(ids):
            for c in np.where(W[r]>0)[0]:
                ob.vertex_groups[src.names[c]].add([int(j)],float(W[r,c]),'REPLACE')
        for poly in me.polygons:poly.use_smooth=True
        me.materials.append(mat);me.update()
        objects.append(ob)
    objects[1]['mass_kg']=1.2
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=flip@head;b.tail=flip@tail
        if n in cloth:b.roll=0
        else:b.align_roll(Vector(flip@rest[n][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=120
    sc.view_settings.view_transform='Standard'
    bpy.context.view_layer.update()
    return arm

def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def stations(n):
    T=period[n]
    dt={'run':.125,'jog':.2,'walk':.25,'guard-walk':.2,'back':.2,'strafeL':.2,'strafeR':.2}.get(n,1.)
    return np.unique(np.round(np.r_[np.arange(0,T,dt),np.arange(0,T),.05,T-.05,T],6))
def xyzw(q):
    return [q.x,q.y,q.z,q.w]
def qmath(v):
    return Quaternion((v[3],*v[:3]))
def seam(a,times,rotation):
    # Match logarithmic slopes of the glTF SLERPs at the wrap. Time is
    # taken from the final float accessor to account for fractional frames.
    a=np.asarray(a,dtype=float)
    h0=times[1]-times[0];h1=times[-1]-times[-2]
    a[-1]=a[0]
    if rotation:
        q=a[0]/norm(a[0])
        def log(b):
            b=b/norm(b)
            c=b@q
            return unit(b-c*q)*acos(np.clip(c,-1,1))
        tangent=.5*(log(a[1])/h0-log(a[-2])/h1)
        for i,h in [(1,h0),(-2,-h1)]:
            a[i]=q*cos(h*norm(tangent))+unit(tangent)*sin(h*norm(tangent))
    else:
        tangent=(a[1]-a[-2])/(h0+h1)
        a[1]=a[0]+h0*tangent;a[-2]=a[0]-h1*tangent
    return a

def bake():
    src=Game()
    arm=mannequin(src)
    # Same adjacent transforms and basis convention as refs/publish.py.
    # Discard the old animation accessors and their binary payload completely.
    import copy
    g=copy.deepcopy(src.g)
    first=min(s['input'] for a in g['animations'] for s in a['samplers'])
    view=g['accessors'][first]['bufferView']
    buf=bytearray(src.bin[:g['bufferViews'][view]['byteOffset']])
    g['animations']=[];g['accessors']=g['accessors'][:first];g['bufferViews']=g['bufferViews'][:view]
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    ids=src.ids.copy()
    skin=g['skins'][0]
    ibm=src.arr(skin['inverseBindMatrices']).tolist()
    for n in src.names:
        assert np.max(abs(np.linalg.inv(src.bind[ids[n]])[:3,:3]-C@flip@R[n]))<.00001
    for n in cloth:
        parent,p,_=bones[n]
        local=R[parent].T@flip@(p-rest[parent][0])
        q=Matrix(R[parent].T@R[n]).to_quaternion()
        ids[n]=len(g['nodes'])
        g['nodes'][ids[parent]].setdefault('children',[]).append(ids[n])
        g['nodes'].append(dict(name=n,translation=list(local),rotation=xyzw(q)))
        M=np.eye(4);M[:3,:3]=C@flip@R[n];M[:3,3]=C@p
        ibm.append(np.linalg.inv(M).T.ravel())
        skin['joints'].append(ids[n])
    # Replace the original IBM view, leaving its 28 existing matrices intact.
    acc=g['accessors'][skin['inverseBindMatrices']]
    oldview=g['bufferViews'][acc['bufferView']]
    oldview.update(byteOffset=len(buf),byteLength=64*len(ibm))
    buf.extend(np.array(ibm,dtype='<f4').tobytes())
    acc['count']=len(ibm)
    arm.animation_data_create()
    for name,T in period.items():
        times=stations(name)
        clock=np.asarray(times/30,dtype='f')
        if name=='ready':
            clock=np.asarray(src.clips[name][0]/30,dtype='f')
            assert np.max(abs(clock*30-times))<.00002
        poses=[pose(name,t) for t in times]
        drape(name,times,poses)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(clock,'SCALAR')
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        def channel(n,path,vals):
            original=src.clips['ready'][1].get((ids[n],path)) if name=='ready' else None
            if original is not None:
                vals=original
            else:
                vals=seam(vals,clock.astype(float),path=='rotation')
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(vals,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            return vals
        for n,(par,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            basis=qmath(node.get('rotation',[0,0,0,1]))
            qprev=None;rotations=[]
            for p in poses:
                if par is None or n.startswith(('grip','fingers','belt','back')) or (name=='ready' and n.startswith('toe')):
                    q=basis.copy()
                else:
                    q=basis@Matrix(R[n].T@flip@p.rot(par).T@p.rot(n)@flip@R[n]).to_quaternion()
                    q.normalize()
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                rotations.append(xyzw(q))
            values=channel(n,'rotation',rotations)
            if n in ('hips','root'):
                offset=Vector(node.get('translation',(0,0,0)))
                locs=channel(n,'translation',[offset+basis@Vector(R[n].T@flip@(p.pos(n)-rest[n][0])) for p in poses])
            for i,t in enumerate(times):
                pb.rotation_quaternion=basis.inverted()@qmath(values[i])
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                if n in ('hips','root'):
                    pb.location=basis.inverted()@(Vector(locs[i])-offset)
                    pb.keyframe_insert('location',frame=float(t),group=n)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print(name,len(times),a.frame_range[:])
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['ready']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,outfile)

def sheet():
    # The workstation Python has Pillow. Keep all generated files in this directory.
    python=shutil.which('python3')
    print('layout',python)
    subprocess.run([python,'-B','review.py','sheet',outfile],check=True)
if __name__=='__main__':
    args=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--']
    stage=args[0] if args else 'all'
    if stage in ('bake','all'):bake()
    if stage in ('check','all'):
        import audit
        audit.check(outfile)
    if stage in ('import','all'):
        import replay
        replay.reimport(outfile,stage=='import')
    if stage in ('sheet','all'):sheet()
    if stage=='review':
        subprocess.run([shutil.which('python3'),'-B','review.py',args[1] if len(args)>1 else 'review',outfile],check=True)
