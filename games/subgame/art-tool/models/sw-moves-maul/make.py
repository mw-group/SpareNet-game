"""Build with node blender.mjs make.py. Additional switch -- check for a quick blocking audit."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(sys.path[0])
import bpy,bmesh,subprocess
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from motion import *
from balance import solveclip
import model
from collections import Counter
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
path='out/sw-moves-maul.glb'
cloth=['cape1','cape2','skirtF','skirtB']
def skeleton():
    # Same edit-bone convention as refs/publish.py. Roll zero on the unused cloth chains.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob=model.mesh(model.build(),'body')
    assert sum(len(p.vertices)-2 for p in ob.data.polygons)==3754
    pos=np.array([q.co[:] for q in ob.data.vertices])@flip
    assert {tuple(p.round(5)) for p in pos}=={tuple(p.round(5)) for p in body.geo[0]['P']}
    bpy.data.objects.remove(ob,do_unlink=True)
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name);b.head=flip@head;b.tail=flip@tail
        if name not in cloth:b.align_roll(Vector(flip@rest[name][1][:,1]))
        else:b.roll=0
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.scene.render.fps=30;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=56
    bpy.context.view_layer.update()
    return arm

def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def audit(n,ts,fs,objects=None):
    m=body.geo[0];faces=m['F'].tolist();prop=weapon.geo[0]['F'].tolist()
    labels=np.array(body.names)[m['W'][m['F']].mean(1).argmax(1)]
    data={};clothhit={};low=100;limbs={}
    ia=[i for i,k in enumerate(labels) if k in ('handL','fingersL','foreL','armL')]
    ib=[i for i,k in enumerate(labels) if k in ('hips','legL','shinL','legR','shinR','head','neck','spine','chest','foreR','fingersR','handR','armR')]
    la=[faces[i] for i in ia];lb=[faces[i] for i in ib]
    for t,f in zip(ts,fs):
        p,q=([skin(m,body.names,f),mallet(f)] if objects is None else [skin(m,objects.names,f) for m in objects.geo])
        low=min(low,p[:,2].min(),q[:,2].min())
        bt=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
        wt=BVHTree.FromPolygons(q.tolist(),prop,all_triangles=True)
        left=BVHTree.FromPolygons(p.tolist(),la,all_triangles=True)
        obstacle=BVHTree.FromPolygons(p.tolist(),lb,all_triangles=True)
        for k in set(str(labels[ia[i]])+'/'+str(labels[ib[j]]) for i,j in left.overlap(obstacle) if not (set(la[i])&set(lb[j]))):
            limbs.setdefault(k,[]).append(t)
        for k in set(labels[i] for i,j in bt.overlap(wt))-{'fingersR','handR'}:
            data.setdefault(str(k),[]).append(float(t))
        for k in cloth:
            a=f.pos(k);D=f.rot(k)@(bones[k][2]-bones[k][1])
            direction=unit(D);exclude=.02 if k!='cape2' else 0
            p,_,idx,_=bt.ray_cast(Vector(a+exclude*direction),Vector(direction),norm(D)-exclude)
            if p is not None:clothhit.setdefault(k+'/'+str(labels[idx]),[]).append(float(t))
    def group(vals):
        result={}
        for k,vv in vals.items():
            result[k]=['%.3f-%.3f'%(s[0],s[-1]) for s in np.split(np.array(vv),np.flatnonzero(np.diff(vv)>.025)+1)]
        return result
    print(n,'floor',round(low,5),'shaft',group(data),'cloth',group(clothhit),'arm',group(limbs),flush=True)
    return group(data),group(clothhit),group(limbs)
def publish(arm):
    # Copy original accessors without a trip through an importer. Discard the original
    # weapon, its buffer views and every old motion stream.
    template=Asset('refs/sw-moves-sword.glb')
    g=template.g;ids=template.ids;sk=g['skins'][0]
    g['bufferViews']=[];g['accessors']=[];g['animations']=[];buf=bytearray()
    def rawview(data,target=None):
        buf.extend(b'\x00'*(-len(buf)%4))
        spec=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:spec['target']=target
        g['bufferViews'].append(spec);buf.extend(data)
        return len(g['bufferViews'])-1
    def access(array,kind,ctype=5126,target=None,bounds=False):
        a=np.asarray(array,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
        spec=dict(bufferView=rawview(a.tobytes(),target),type=kind,count=len(a),componentType=ctype)
        if bounds:spec.update(min=a.min(0).reshape(-1).tolist(),max=a.max(0).reshape(-1).tolist())
        g['accessors'].append(spec);return len(g['accessors'])-1
    g['images'][0].update(bufferView=rawview(open('tmp/shared.jpg','rb').read()),name='field')
    g['nodes'][29].update(name='sw-maul',extras={'mass_kg':25})
    g['meshes'][1]['name']='sw-maul'
    sk['inverseBindMatrices']=access(template.inv.transpose(0,2,1),'MAT4')
    for index,m in enumerate([body.geo[0],weapon.geo[0]]):
        streams=m.copy()
        if index:
            streams['POSITION']=m['POSITION']@gripbase[:3,:3].T+gripbase[:3,3]
            streams['NORMAL']=m['NORMAL']@gripbase[:3,:3].T
            streams['TEXCOORD_0']=np.load('tmp/uv.npy')
            streams['JOINTS_0']=np.tile([template.names.index('gripR'),0,0,0],(len(m['POSITION']),1))
            streams['WEIGHTS_0']=np.tile([1,0,0,0],(len(m['POSITION']),1))
        pr=g['meshes'][index]['primitives'][0]
        for tag,kind in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'],['VEC3','VEC3','VEC2','VEC4','VEC4']):
            pr['attributes'][tag]=access(streams[tag],kind,5121 if tag=='JOINTS_0' else 5126,34962,tag=='POSITION')
        pr['indices']=access(m['F'].ravel(),'SCALAR',5123,34963)
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    for n in template.names:
        Q=np.linalg.inv(template.inv[template.names.index(n)])[:3,:3]
        assert np.max(abs(C@Q-flip@R[n]))<.00002,n
        R[n]=flip@C@Q
    arm.animation_data_create()
    for name in durations:
        ts=times(name);fs=[animate(name,t)for t in ts]
        label='maul-'+name
        anim=dict(name=label,channels=[],samplers=[]);g['animations'].append(anim)
        source=access(ts,'SCALAR',bounds=True)
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        act=bpy.data.actions.new(label);act.use_fake_user=True;arm.animation_data.action=act
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1]);basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for t,p in zip(ts,fs):
                q=Matrix(R[n].T@flip@(p.rot(parent).T if parent else I)@p.rot(n)@flip@R[n]).to_quaternion()
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t*30),group=n)
                qnode=basis@q;rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if n=='hips':
                    loc=R[n].T@flip@(p.pos(n)-rest[n][0])
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t*30),group=n)
                    locations.append(Vector(node['translation'])+basis@Vector(loc))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',label,act.frame_range[:],flush=True)
        arm.animation_data.action=None
    pack(g,buf,path)
def check():
    gl=Asset(path);allresults={}
    for n in durations:
        ts=np.unique(np.round(np.r_[gl.clips['maul-'+n][0],np.arange(0,durations[n],1/120)],6));fs=[gl.pose('maul-'+n,t) for t in ts]
        allresults[n]=audit(n,ts,fs,gl)
    json.dump(allresults,open('tmp/audit.json','w'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    print('Reimported',len(bpy.data.objects['sw-human'].data.bones),[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    assert len(bpy.data.actions)==8 and len(bpy.data.objects['sw-human'].data.bones)==32
if __name__=='__main__':
    if 'check' in sys.argv:
        for n in durations:
            ts=times(n)
            audit(n,ts,[animate(n,t) for t in ts])
    else:
        import shutil
        py=shutil.which('python3',path='/opt/homebrew/bin:'+os.environ.get('PATH',''))
        subprocess.run([py,'atlas.py'],check=True)
        bankdata.clear()
        for n in durations:bankdata[n]=solveclip(n)
        json.dump(bankdata,open('bank.json','w'))
        publish(skeleton());check()
        subprocess.run([py,'report.py'],check=True)
        subprocess.run([py,'sheet.py'],check=True)
