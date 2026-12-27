"""Run with node blender.mjs make.py. Extra options: bake, plate, check."""
import bpy
import os,sys,json,struct,subprocess,shutil
from pathlib import Path
from mathutils import Quaternion,Matrix,Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parent
os.chdir(here)
sys.dont_write_bytecode=True
sys.path.insert(0,str(here))
from steps import *

for directory in ['tmp','out']:Path(directory).mkdir(exist_ok=True)
TARGET='out/sw-side-ladler.glb'
REF='refs/sw-ladler.glb'
flip=np.diag([1.,-1.,1.])

def outside(*args):
    python=shutil.which('python3')
    if not python or 'Blender' in python or '/usr/bin' in python:python='/opt/homebrew/bin/python3'
    subprocess.run([python,'-B',*args],cwd=here,check=True)

class Package:
    def __init__(self,path):
        raw=Path(path).read_bytes()
        n=struct.unpack_from('<I',raw,12)[0]
        self.g=json.loads(raw[20:20+n])
        self.data=bytearray(raw[28+n:])
    def view(self,index):
        rec=self.g['bufferViews'][index]
        a=rec.get('byteOffset',0)
        return self.data[a:a+rec['byteLength']]
    def access(self,index):
        a=self.g['accessors'][index]
        return np.frombuffer(self.view(a['bufferView']),dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    def strip(self):
        # Source has an unbroken prefix with the original skins, geometry and JPEG.
        g=self.g
        count=min(s['input'] for a in g['animations'] for s in a['samplers'])
        first=g['accessors'][count]['bufferView']
        del self.data[g['bufferViews'][first]['byteOffset']:]
        del g['accessors'][count:]
        del g['bufferViews'][first:]
        g['animations']=[]
    def add(self,values,kind):
        g=self.g
        arr=np.asarray(values,'<f4')
        self.data.extend(b'\0'*(-len(self.data)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.data),byteLength=arr.nbytes))
        self.data.extend(arr.tobytes())
        acc=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(arr),componentType=5126)
        if kind=='SCALAR':acc.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(acc)
        return len(g['accessors'])-1
    def save(self):
        self.g['buffers'][0]['byteLength']=len(self.data)
        raw=json.dumps(self.g,separators=(',',':')).encode()
        raw+=b' '*(-len(raw)%4)
        head=struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(self.data),len(raw),b'JSON')
        Path(TARGET).write_bytes(head+raw+struct.pack('<I4s',len(self.data),b'BIN\0')+self.data)

def geometry(name,P,T,UV):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(P.tolist(),[],T.tolist())
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    layer=mesh.uv_layers.new()
    layer.data.foreach_set('uv',UV.astype('f').ravel())
    mesh.update()
    return obj

def shader(name,tex):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_backface_culling=True
    nodes=mat.node_tree.nodes
    img=nodes.new('ShaderNodeTexImage');img.image=tex
    em=nodes.new('ShaderNodeEmission')
    mat.node_tree.links.new(img.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs['Surface'])
    return mat

def rig(pkg):
    # Reuse the exact edit bone axes of refs/make.py. This scene is for
    # authoring and rendering only. No skin data gets re-exported by Blender.
    g=pkg.g
    arm=bpy.data.objects.new('sw-ladler',bpy.data.armatures.new('sw-ladler'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,h,t) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=flip@h;b.tail=flip@t
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    src=here/'tmp/accepted.jpg'
    src.write_bytes(pkg.view(g['images'][0]['bufferView']))
    tex=bpy.data.images.load(str(src));tex.pack()
    for rec in g['meshes']:
        prim,=rec['primitives']
        attr=prim['attributes']
        p,u,j,w=[pkg.access(attr[k]) for k in ('POSITION','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
        t=pkg.access(prim['indices']).reshape(-1,3)
        o=geometry(rec['name'],p[:,[0,2,1]]@flip,t,u[t]*[1,-1]+[0,1])
        o.data.materials.append(shader(g['materials'][prim['material']]['name'],tex))
        o.parent=arm
        for i in g['skins'][0]['joints']:o.vertex_groups.new(name=g['nodes'][i]['name'])
        for a,(idx,weight) in enumerate(zip(j,w)):
            for b,value in zip(idx,weight):
                if value:o.vertex_groups[int(b)].add([a],float(value),'REPLACE')
        o.modifiers.new('sw-ladler','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm

def sample_times(w):
    # Contact breaks get their own samples. Increase sampling rate on the quick
    # arcs and around the seam to preserve the world locks under glTF slerp.
    times=set(np.arange(0,w.T+.001,.125 if w.fast else .25))
    for legs in w.route.values():
        for _,_,a,b,_,_ in legs:
            times.update([a,b])
    times.update([.0625,w.T-.0625])
    return np.array(sorted(times))

def bake(arm,pkg):
    pkg.strip()
    g=pkg.g
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    assert set(ids)==set(bones)
    U={n:np.array(b.matrix_local.to_3x3()).T@flip for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,T in lengths.items():
        w=Walk(name)
        times=sample_times(w)
        poses=[w.pose(t) for t in times]
        worst=max((abs(err),t,k) for t,p in zip(times,poses) for k,err in p.excess.items())
        print(name,'maximum IK excess',worst)
        assert worst[0]<.00001
        action=bpy.data.actions.new(name)
        action.use_fake_user=True;arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        timeID=pkg.add(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=timeID,output=pkg.add(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,tail) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,qw=node.get('rotation',[0,0,0,1])
            basis=Quaternion((qw,x,y,z))
            ref=Vector(node.get('translation',(0,0,0)))
            def local(p):
                frame=p.r(parent).T if parent else I
                q=Matrix(U[n]@frame@p.r(n)@U[n].T).to_quaternion()
                loc=Vector(U[n]@frame@(p.p(n)-(p.parent(n) if parent else head)))
                return q,loc
            rot,pos=map(list,zip(*(local(p) for p in poses)))
            # Equal angular and linear velocity on either side of the cut.
            q0=rot[0]
            dq=rot[-2].rotation_difference(rot[1])
            half=Quaternion((1.,0.,0.,0.)).slerp(dq,.5)
            rot[1]=q0@half;rot[-2]=q0@half.inverted()
            offset=(pos[1]-pos[-2])*.5
            pos[1]=pos[0]+offset;pos[-2]=pos[0]-offset
            keys=n in ('hips','root','handle1','bowl','footL','footR')
            prev=None;R=[];P=[];S=[]
            for t,q,loc,p in zip(times,rot,pos,poses):
                if prev is not None and q.dot(prev)<0:q.negate()
                prev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qr=basis@q;qr.normalize()
                R.append([qr.x,qr.y,qr.z,qr.w])
                if keys:
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    P.append(ref+basis@loc)
                if n=='lead':
                    scale=[float(p.fill)]*3
                    pb.scale=scale;pb.keyframe_insert('scale',frame=float(t),group=n)
                    S.append(scale)
            channel(n,'rotation',R)
            if P:channel(n,'translation',P)
            if S:channel(n,'scale',S)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        arm.animation_data.action=None
        print('Baked',name,action.frame_range[:],len(times),'samples')
    pkg.save()
    arm.animation_data.action=bpy.data.actions['shuffle-left']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    try:bpy.context.preferences.filepaths.file_preview_type='NONE'
    except (AttributeError,TypeError):pass
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'tmp/side.blend'))

def collisions():
    stats=json.loads(Path('tmp/measurements.json').read_text())
    for name in lengths:
        data=np.load('tmp/'+name+'.npz')
        faces=data['T'].tolist();idx=list(map(set,faces))
        bad=[]
        for t,P in zip(data['times'],data['P']):
            tree=BVHTree.FromPolygons(P.tolist(),faces,all_triangles=True)
            err=[(i,j) for i,j in tree.overlap(tree) if i<j and idx[i].isdisjoint(idx[j])]
            if err:bad.append((float(t),err[:4],P[faces[err[0][0]]].mean(0).round(3)))
        print(name,'BVH',len(data['times']),'exposures, intersections',len(bad),bad[:4])
        assert not bad
    from report import write_notes
    write_notes(stats)

def render_plate():
    # The proof uses the Blender actions and the original skin. Every camera
    # samples a separate exposure of the armature modifier in the dependency graph.
    from layout import WIDTH,HEIGHT,layout
    sc=bpy.context.scene
    arm=bpy.data.objects['sw-ladler']
    models=[bpy.data.objects[n] for n in ('body','lead')]
    src=Package(REF)
    faces=[];uv=[];start=0
    for mesh in src.g['meshes']:
        prim,=mesh['primitives']
        t=src.access(prim['indices']).reshape(-1,3).astype(int)
        u=src.access(prim['attributes']['TEXCOORD_0'])
        faces.append(t+start);uv.append(u[t]*[1,-1]+[0,1]);start+=len(u)
    frames={}
    def fetch(n,t):
        if (n,t) not in frames:
            arm.animation_data.action=bpy.data.actions[n]
            sc.frame_set(int(t),subframe=float(t-int(t)))
            bpy.context.view_layer.update()
            dg=bpy.context.evaluated_depsgraph_get()
            arrays=[]
            for o in models:
                mesh=o.evaluated_get(dg).data
                co=np.empty(len(mesh.vertices)*3,dtype='f')
                mesh.vertices.foreach_get('co',co)
                arrays.append(co.reshape(-1,3)@flip)
            Q=np.vstack(arrays)
            assert abs(Q[:1742,2].min())<.001
            if n.startswith('hurries'):assert np.ptp(Q[1742:],axis=0).max()<1.e-4
            frames[n,t]=Q
        return frames[n,t]
    film=list(layout(fetch))
    for ob in list(sc.objects):ob.hide_render=True
    T=np.vstack(faces)
    obj=geometry('proofs',np.vstack(film),np.vstack([T+i*start for i in range(len(film))]),np.tile(np.vstack(uv),(len(film),1,1)))
    obj.data.materials.append(models[0].data.materials[0])
    cam=bpy.data.objects.new('proofCamera',bpy.data.cameras.new('contact sheet'))
    bpy.context.collection.objects.link(cam)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(WIDTH,HEIGHT)
    cam.data.clip_end=3200
    cam.location=(WIDTH/2,HEIGHT/2,1200)
    sc.camera=cam
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=4;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_x=WIDTH*2;sc.render.resolution_y=HEIGHT*2;sc.render.resolution_percentage=100
    sc.render.filepath=str(here/'tmp/film.png')
    bpy.ops.render.render(write_still=True)
    outside('layout.py')

def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    mode=next((x for x in args if x in ('bake','plate','check','all')),'all')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=48
    if mode in ('bake','all'):
        src=Package(REF)
        arm=rig(src)
        bake(arm,src)
    if mode in ('check','all'):
        outside('measure.py')
        collisions()
    if mode in ('plate','all'):
        if mode=='plate':bpy.ops.wm.open_mainfile(filepath=str(here/'tmp/side.blend'))
        render_plate()

if __name__=='__main__':main()
