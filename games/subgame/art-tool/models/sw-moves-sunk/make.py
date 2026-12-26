"""Full rebuild from the project directory:
node blender.mjs make.py -- 4 && python3 review.py 4 && python3 report.py 4 && python3 plate.py 4

Rebuild each take from the original GLB and control rig. No re-encoding of
geometry, skin, materials, image data or inverse binds at any stage.
"""
import os,sys
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here);sys.path.insert(0,str(here))
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from packet import *
from raster import render
run=sys.argv[-1] if '--' in sys.argv else '4'
print('motion pass',run,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=102
scene.unit_settings.system='METRIC'
g,data=parse(here/'refs/sw-sunk.glb');models=unpack(g,data)
first={ (j,p):value[0] for j,p,_,value in channels(g,data,'still') }
joints=g['skins'][0]['joints'];ids={g['nodes'][j]['name']:j for j in joints}
assert set(ids)==set(bones)
# Only the animation accessors and their views follow this boundary.
start=min(s['input'] for an in g['animations'] for s in an['samplers'])
base=g['accessors'][start]['bufferView']
buf=bytearray(data[:g['bufferViews'][base]['byteOffset']])
g['accessors']=g['accessors'][:start];g['bufferViews']=g['bufferViews'][:base];g['animations']=[]
file=tmp/'riverbed.jpg';file.write_bytes(view(g,data,g['images'][0]['bufferView']))
img=bpy.data.images.load(str(file));img.pack()
px=np.empty(512*512*4,dtype='f');img.pixels.foreach_get(px)
tex=px.reshape(512,512,4)[::-1,:,0].astype(float)*255
mat=bpy.data.materials.new(g['materials'][0]['name'])
if not mat.node_tree:mat.use_nodes=True
node=mat.node_tree.nodes;link=mat.node_tree.links
im=node.new('ShaderNodeTexImage');im.image=img
em=node.new('ShaderNodeEmission');link.new(im.outputs[0],em.inputs[0]);link.new(em.outputs[0],node.get('Material Output').inputs[0])
arm=bpy.data.objects.new('sw-sunk',bpy.data.armatures.new('sw-sunk'))
bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(par,a,b) in bones.items():
    bn=arm.data.edit_bones.new(n);bn.head=a;bn.tail=b
    if par:bn.parent=arm.data.edit_bones[par]
    bn.align_roll(Vector((0,1,0)) if abs(unit(b-a)[1])<.9 else Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
arm.data.display_type='STICK';arm.show_in_front=False
B={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
obs={}
for name,m in models.items():
    me=bpy.data.meshes.new(name);me.from_pydata(m.xyz.tolist(),[],m.f.tolist());me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);obs[name]=ob
    ob.parent=arm;ob.modifiers.new('sw-sunk','ARMATURE').object=arm
    for n in m.names:ob.vertex_groups.new(name=n)
    for i,j in zip(*np.nonzero(m.W)):ob.vertex_groups[j].add([int(i)],float(m.W[i,j]),'REPLACE')
    for p in me.polygons:p.use_smooth=True
    me.materials.append(mat)
    uv=me.uv_layers.new(name='Wash')
    uv.data.foreach_set('uv',(m.uv/512*v(1,-1)+v(0,1)).astype('f').ravel())
arm.animation_data_create()
def accessor(arr,kind):
    a=np.ascontiguousarray(arr,dtype='<f4')
    assert np.isfinite(a).all()
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
    spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
    if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
    g['accessors'].append(spec)
    return len(g['accessors'])-1
def bake(name,frames):
    act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
    anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
    times=accessor(np.arange(len(frames))/30,'SCALAR')
    def channel(n,path,values):
        j=ids[n]
        if (j,path) in first:
            for i,f in enumerate(frames):
                if f is idle:
                    z=first[j,path]
                    values[i]=-z if path=='rotation' and np.dot(z,values[i])<0 else z
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=j,path=path)))
        anim['samplers'].append(dict(input=times,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
    for n,(par,a,b) in bones.items():
        pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
        node=g['nodes'][ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1])
        basis=Quaternion((w,x,y,z));loc=Vector(node.get('translation',(0.,0.,0.)))
        r=[];l=[];s=[];prev=None
        for t,f in enumerate(frames):
            pr=f.R[par].T if par else I
            q=Matrix(B[n].T@pr@f.R[n]@B[n]).to_quaternion()
            if prev is not None and q.dot(prev)<0:q.negate()
            prev=q
            delta=pr@(f.P[n]-f.P[par])-(a-bones[par][1]) if par else O
            p=Vector(B[n].T@delta)
            sc=Vector(np.diag(B[n].T@np.diag(f.sc[n])@B[n]) if n in ('wave','wake') else (1,1,1))
            pb.rotation_quaternion=q;pb.location=p;pb.scale=sc
            for prop in ('rotation_quaternion','location','scale'):pb.keyframe_insert(prop,frame=t,group=n)
            turn=basis@q;turn.normalize()
            r.append([turn.x,turn.y,turn.z,turn.w]);l.append(tuple(loc+basis@p));s.append(tuple(sc))
        channel(n,'rotation',r)
        if n in ('all','armL','armR','wave','wake'):channel(n,'translation',l)
        if n in ('wave','wake'):channel(n,'scale',s)
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
m=models['body'];tag=regions(m)
_,ix,inv=np.unique(m.xyz,axis=0,return_index=True,return_inverse=True)
tri=inv.ravel()[m.f];tri_list=tri.tolist();adj=[set(q) for q in tri_list]
def collide(p):
    tree=BVHTree.FromPolygons(p[ix].tolist(),tri_list,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and not adj[i]&adj[j]]
def evaluate():
    deps=bpy.context.evaluated_depsgraph_get()
    pred={}
    for key,ob in obs.items():
        obj=ob.evaluated_get(deps)
        pts=np.empty(models[key].xyz.shape,dtype='f')
        obj.data.vertices.foreach_get('co',pts.ravel())
        pred[key]=pts.astype(float)
    return pred
def proof(key,poses):
    # Flat unlit texture samples from Blender's evaluated armature modifier.
    # 3 views per strip, standard lead plane is the lower clipping boundary.
    y,z,span={'hauled':(.35,.36,2.75),'open':(-.16,.36,2.6),'killed':(-.17,.26,2.48),'rise':(-.13,.26,2.48),'peep':(-.47,.077,1.21),
        'reach':(0,.204,1.98),'pull':(.016,.244,1.86),'hurt':(.0,.22,1.67),'die':(0,.233,1.42)}[key]
    runs=[]
    for az,el in [(0,8),(90,8),(5,38)]:
        runs.append(np.stack([render([(models[n],p[n]) for n in ('wave','wake','body')],tex,240,174,226/span,(0,y,z),az,el,bg=101,ground=-.00001,aa=1) for p in poses]))
    return np.array(runs)
films={};cross={};interkeys={};worst=0;scene.view_settings.view_transform='Standard'
for name,duration in lengths.items():
    frames=[sample(name,t) for t in range(duration+1)]
    bake(name,frames)
    poses=[];cross[name]=[];counts=Counter()
    for t,f in enumerate(frames):
        scene.frame_set(t)
        pred=evaluate();P=skin(f,models)
        worst=max(worst,max(norm(p-pred[n]).max() for n,p in P.items()))
        hits=collide(pred['body']);cross[name].append(hits)
        counts.update(tuple(sorted([tag[i],tag[j]])) for i,j in hits)
        if t in np.rint(np.linspace(0,duration,12)):poses.append(pred)
    print('baked',name,len(frames),'deviation',worst,'intersections',counts.most_common(12),flush=True)
    interkeys[name]=[]
    for j in range(4*duration):
        if j%4:
            scene.frame_set(j//4,subframe=(j%4)/4.)
            mid=evaluate()
            hits=collide(mid['body'])
            if hits:interkeys[name].append((j/4.,hits))
    print('between keys',name,len(interkeys[name]),flush=True)
    films[name]=proof(name,poses)
    arm.animation_data.action=None
(tmp/('interkeys'+run+'.json')).write_text(json.dumps(interkeys))
(tmp/('cross'+run+'.json')).write_text(json.dumps(cross))
np.savez_compressed(tmp/('films'+run+'.npz'),**films)
save(g,buf)
arm.animation_data.action=bpy.data.actions['hauled'];scene.frame_set(50)
if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(tmp/'sunk.blend'))
print('Baked all takes. Largest Blender deviation',worst)
