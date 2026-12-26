"""node blender.mjs make.py    followed by python3 review.py for GLB playback and publication."""
import sys,os,json,struct,copy
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
import bpy
from mathutils import Quaternion,Matrix,Vector
from mathutils.bvhtree import BVHTree
from choreography import *
from collections import defaultdict,Counter
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=93
mirror=np.diag([1.,-1.,1.])
def blender(v):return mirror@v*.001
def skeleton():
    ob=bpy.data.objects.new('sw-paving',bpy.data.armatures.new('sw-paving'))
    sc.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,h,t) in bones.items():
        b=ob.data.edit_bones.new(n)
        b.head=blender(h);b.tail=blender(t)
        if parent:b.parent=ob.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    ob.animation_data_create()
    return ob
def write(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=bytes(-len(buf)%4)
    with open('out/sw-moves-paving.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake(arm,allposes):
    g=copy.deepcopy(src.g)
    # Preserve the complete model prefix. None of the original actions survive.
    assert g['accessors'][13]['bufferView']==14
    buf=bytearray(src.buf[:g['bufferViews'][14]['byteOffset']])
    g['accessors']=g['accessors'][:13];g['bufferViews']=g['bufferViews'][:14];g['animations']=[]
    basis={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    def access(values,kind):
        arr=np.ascontiguousarray(values,dtype='<f4')
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,count=len(arr),componentType=5126,type=kind)
        if kind=='SCALAR':a.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    for name,poses in allposes.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        ts=frames(name);time=access(ts/30,'SCALAR')
        def channel(n,path,data):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.ids[n],path=path)))
            anim['samplers'].append(dict(input=time,output=access(data,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,h,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][src.ids[n]];x,y,z,w=node['rotation']
            base=Quaternion((w,x,y,z))
            pv=Vector(node.get('translation',[0,0,0]))
            vals=[];tr=[];last=None
            for t,p in zip(ts,poses):
                q=Quaternion();loc=Vector((0,0,0))
                if parent:
                    q=Matrix(basis[n].T@mirror@p.r[parent].T@p.r[n]@mirror@basis[n]).to_quaternion()
                    dp=p.r[parent].T@(p.p[n]-p.p[parent])-(h-rest(parent))
                    loc=Vector(basis[n].T@blender(dp))
                if last is not None and last.dot(q)<0:q.negate()
                last=q.copy()
                pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                d=(base@pb.rotation_quaternion).normalized()
                # Use the original endpoint samples verbatim, modulo quaternion sign.
                ref='stoops' if p is idle else 'lies' if p is flat else None
                xyzw=[d.x,d.y,d.z,d.w]
                if ref:
                    orig=src.tracks[ref][src.ids[n],'rotation'][1][0]
                    xyzw=orig if orig@xyzw>0 else -orig
                if n=='root':xyzw=node['rotation']
                vals.append(xyzw)
                if n in ('hips','slab'):
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                    tr.append(src.tracks[ref][src.ids[n],'translation'][1][0] if ref else pv+base@pb.location)
            channel(n,'rotation',vals)
            if tr:channel(n,'translation',tr)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
        arm.animation_data.action=None
        print('baked',name,len(ts),action.frame_range[:])
    write(g,buf)
def audit(allposes):
    # Welded triangle IDs in the source scripts exclude the duplicate UV seam vertices.
    log={}
    for name,poses in allposes.items():
        hits=[]
        for t,p in zip(frames(name),poses):
            v=p.skin(B);w=p.skin(S)
            mb=BVHTree.FromPolygons(v.tolist(),B.f.tolist(),all_triangles=True)
            ms=BVHTree.FromPolygons(w.tolist(),S.f.tolist(),all_triangles=True)
            folds=Counter()
            for a,c in mb.overlap(mb):
                if a>=c or set(B.f[a])&set(B.f[c]):continue
                pair='/'.join(sorted([B.zone[a],B.zone[c]]))
                folds[pair]+=1
            for a,c in mb.overlap(ms):folds[B.zone[a]+'/stone']+=1
            if folds or max(p.errors.values(),default=0)>.1:
                hits.append([float(t),dict(folds),{n:round(float(v),2) for n,v in p.errors.items() if v>.1}])
        log[name]=hits
        print(name,len(hits),'contact keys',sum((Counter(r[1]) for r in hits),Counter()).most_common())
    json.dump(log,open('tmp/bvh.json','w'))
def proof(allposes):
    # CPU emission proof, no light or colour correction. One projection per film strip.
    sc.view_settings.view_transform='Standard'
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=1;sc.cycles.use_denoising=False
    sc.world=bpy.data.worlds.new('Paper');sc.world.color=(.60,.60,.60)
    sc.render.resolution_percentage=100;sc.render.resolution_x=2400;sc.render.resolution_y=2600
    sc.render.image_settings.file_format='PNG'
    open('tmp/accepted.jpg','wb').write(src.raw(src.g['images'][0]['bufferView']))
    mat=bpy.data.materials.new('Ink');mat.use_nodes=True;nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/accepted.jpg'))
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    emission=nt.nodes.new('ShaderNodeEmission');nt.links.new(tex.outputs[0],emission.inputs[0]);nt.links.new(emission.outputs[0],out.inputs[0])
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'));sc.collection.objects.link(cam)
    cam.location=(6,-20,6.5);cam.rotation_euler=(pi/2,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=13;sc.camera=cam
    for j,n in enumerate(duration):
        P=[take(n,t) for t in np.linspace(0,duration[n],12)]
        vs=[];fs=[];uv=[];off=0
        rot=pitch(14)@yaw(-38)
        for i,p in enumerate(P):
            pts=np.vstack([p.skin(B),p.skin(S)])@rot.T
            cn=.5*(pts.min(0)+pts.max(0))
            fac=.93/max(np.ptp(pts[:,0]),np.ptp(pts[:,2]))
            vs.append(((pts-cn)*fac+V(i+.5,0,12.5-j))@mirror)
            fs.extend((B.f+off,S.f+off+len(B.v)));off+=len(pts)
            uv.extend((B.uv,S.uv))
        data=bpy.data.meshes.new(n);data.from_pydata(np.vstack(vs).tolist(),[],np.vstack(fs).tolist());data.update()
        data.materials.append(mat)
        layer=data.uv_layers.new(name='Ink')
        layer.data.foreach_set('uv',np.ascontiguousarray(np.vstack(uv)/1024*V(1,-1)+V(0,1),np.float32).ravel())
        ob=bpy.data.objects.new(n,data);sc.collection.objects.link(ob)
    sc.render.filepath=os.path.abspath('tmp/emission.png')
    bpy.ops.render.render(write_still=True)
arm=skeleton()
allposes={n:[take(n,t) for t in frames(n)] for n in duration}
bake(arm,allposes)
audit(allposes)
proof(allposes)
